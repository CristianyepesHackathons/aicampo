"""T5: validación de la ficha que devuelve la IA (SPEC §5.2, caso 2)."""
from datetime import datetime, timedelta, timezone

import pytest
from diario.modelo import FALTA
from diario.validacion import ConfigValidacion, validar_ficha

AHORA = datetime(2026, 10, 7, 12, 0, tzinfo=timezone.utc)
CFG = ConfigValidacion(max_capturas=500)


def base(**cambios):
    d = {"actividad": "visita", "fecha_grabacion": "2026-10-07T10:00:00+00:00",
         "municipio": "Don Benito", "poligono": 5, "parcela": 12, "recinto": 1, "texto_parcela": None,
         "nombre_socio": "Juan", "motivo": "revisión trampas", "diagnostico": "mosca en vuelo",
         "recomendacion": "vigilar", "tiempo_min": 20, "plaga": "mosca del olivo",
         "capturas": 8, "trampa_id": "MP-1", "dias_exposicion": 1,
         # campos que la IA NO debe decidir; si vienen, se ignoran y se toman del catálogo
         "nif": "INVENTADO", "variedad": "arbequina"}
    d.update(cambios)
    return d


def v(catalogo, **cambios):
    return validar_ficha(base(**cambios), catalogo, CFG, ahora=AHORA)


def test_ficha_correcta_rellena_datos_del_catalogo_no_de_la_ia(catalogo_juan):
    # KILLS: copiar un NIF o una variedad inventados por la IA
    r = v(catalogo_juan)
    assert r.confirmable, r.problemas
    assert r.ficha["socio_id"] == "S1" and r.ficha["nif"] == "00000000T" and r.ficha["variedad"] == "picual"
    assert r.ficha["telefono"] == "600000001" and r.ficha["superficie_ha"] == 3.5


def test_sin_parcela_queda_falta_y_no_confirmable(catalogo_juan):
    r = v(catalogo_juan, municipio=None, poligono=None, parcela=None, recinto=None, nombre_socio=None)
    assert r.ficha["parcela"] is FALTA and not r.confirmable
    assert any("parcela" in p for p in r.problemas)


def test_parcela_inexistente_no_se_asigna(catalogo_juan):
    r = v(catalogo_juan, parcela=99)
    assert not r.confirmable and r.ficha["socio_id"] is FALTA


def test_alias_ambiguo_ofrece_opciones(catalogo_juan):
    # KILLS: elegir sola entre dos socios
    r = v(catalogo_juan, municipio=None, poligono=None, parcela=None, recinto=None,
          texto_parcela="la del pozo", nombre_socio=None)
    assert not r.confirmable and sorted(r.opciones["parcela"]) == ["S2", "S3"]


def test_alias_unico_resuelve(catalogo_juan):
    r = v(catalogo_juan, municipio=None, poligono=None, parcela=None, recinto=None,
          texto_parcela="la de la carretera", nombre_socio=None)
    assert r.confirmable and r.ficha["socio_id"] == "S1"


@pytest.mark.parametrize("capturas", [-1, 501, "muchas", 2.5])
def test_capturas_imposibles(catalogo_juan, capturas):
    r = v(catalogo_juan, capturas=capturas)
    assert not r.confirmable and any("capturas" in p for p in r.problemas)


def test_capturas_limite_validas(catalogo_juan):
    assert v(catalogo_juan, capturas=500).confirmable and v(catalogo_juan, capturas=0).confirmable


def test_capturas_ausentes_es_falta_pero_confirmable(catalogo_juan):
    # una visita sin trampa (p. ej. consulta) es válida; simplemente no alimenta el semáforo
    r = v(catalogo_juan, capturas=None, dias_exposicion=None, trampa_id=None)
    assert r.confirmable and r.ficha["capturas"] is FALTA


@pytest.mark.parametrize("dias", [0, -2, None])
def test_dias_exposicion_invalidos_son_falta(catalogo_juan, dias):
    r = v(catalogo_juan, dias_exposicion=dias)
    assert r.ficha["dias_exposicion"] is FALTA
    assert any("dias_exposicion" in p for p in r.problemas)


def test_fecha_futura_no_confirmable(catalogo_juan):
    r = v(catalogo_juan, fecha_grabacion=(AHORA + timedelta(hours=2)).isoformat())
    assert not r.confirmable and any("futur" in p for p in r.problemas)


def test_fecha_sin_zona_horaria_o_ilegible(catalogo_juan):
    assert not v(catalogo_juan, fecha_grabacion="2026-10-07T10:00:00").confirmable
    assert not v(catalogo_juan, fecha_grabacion="ayer").confirmable
    assert not v(catalogo_juan, fecha_grabacion=None).confirmable


def test_campos_vacios_de_la_ia_son_falta_no_texto_vacio(catalogo_juan):
    r = v(catalogo_juan, diagnostico="", recomendacion="   ")
    assert r.ficha["diagnostico"] is FALTA and r.ficha["recomendacion"] is FALTA


def test_campo_desconocido_no_rompe(catalogo_juan):
    assert v(catalogo_juan, inventado="x").confirmable


def test_solo_municipio_no_identifica_parcela(catalogo_juan):
    # KILLS: "Villanueva" tiene una sola parcela en el catálogo y se asignaría sin que nadie la nombre
    r = v(catalogo_juan, municipio="Villanueva de la Serena", poligono=None, parcela=None, recinto=None,
          nombre_socio=None, texto_parcela=None)
    assert not r.confirmable and r.ficha["socio_id"] is FALTA


def test_sigpac_incompleto_sin_texto_no_identifica(catalogo_juan):
    r = v(catalogo_juan, poligono=7, parcela=None, recinto=None, municipio=None, nombre_socio=None)
    assert not r.confirmable


@pytest.mark.parametrize("valor", [True, False])
def test_booleano_no_es_un_numero_de_capturas(catalogo_juan, valor):
    # KILLS: Python trata True como 1; la IA devolviendo "true" sumaría una captura fantasma
    assert not v(catalogo_juan, capturas=valor).confirmable
