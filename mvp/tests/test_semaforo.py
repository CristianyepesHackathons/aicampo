"""Reglas R1–R5 de SPEC §6. Umbrales SINTÉTICOS: no son valores agronómicos."""
from datetime import date, timedelta

import pytest
from diario.modelo import Nivel
from diario.semaforo import ConfigSemaforo, Conteo, Zona, calcular_nivel

HOY = date(2026, 10, 7)
CFG = ConfigSemaforo(umbral_amarillo=1.0, umbral_naranja=5.0, umbral_rojo=10.0,
                     temp_fav_min=20.0, temp_fav_max=30.0,
                     max_edad_zona_dias=7, max_edad_conteo_dias=10, nivel_aviso=Nivel.NARANJA)


@pytest.fixture
def juan(catalogo_juan):
    return catalogo_juan[0]  # Don Benito 5/12/1


@pytest.fixture
def maria(catalogo_juan):
    return catalogo_juan[1]


def zona(nivel, dias_atras=0, municipio="Don Benito"):
    return Zona(municipio=municipio, fecha=HOY - timedelta(days=dias_atras), nivel=nivel)


def conteo(p, capturas, dias_exp=1, dias_atras=0, confirmada=True):
    return Conteo(parcela=p.clave, fecha=HOY - timedelta(days=dias_atras), capturas=capturas,
                  dias_exposicion=dias_exp, confirmada=confirmada)


def calc(p, zonas=(), conteos=(), temp=None):
    return calcular_nivel(p, zonas=list(zonas), conteos=list(conteos), temp_media=temp, config=CFG, hoy=HOY)


def test_sin_zona_ni_conteo_es_sin_datos_no_verde(juan):
    # KILLS: dar VERDE ("todo bien") cuando no sabemos nada (A4)
    r = calc(juan)
    assert r.nivel is None and r.sin_datos


def test_clima_favorable_sin_datos_sigue_sin_datos(juan):
    # KILLS: VERDE implícito + 1 = AMARILLO inventado a partir de nada
    assert calc(juan, temp=25).nivel is None


def test_zona_caducada_no_cuenta(juan):
    # KILLS: un aviso de zona de hace semanas sigue valiendo para siempre
    assert calc(juan, zonas=[zona(Nivel.ROJO, dias_atras=8)]).nivel is None


def test_zona_en_el_limite_de_edad_si_cuenta(juan):
    # KILLS: usar > en vez de >= (o al revés) en el límite de edad
    assert calc(juan, zonas=[zona(Nivel.AMARILLO, dias_atras=7)]).nivel == Nivel.AMARILLO


def test_zona_de_otro_municipio_no_cuenta(juan):
    assert calc(juan, zonas=[zona(Nivel.ROJO, municipio="Mérida")]).nivel is None


def test_zona_municipio_normalizado(juan):
    assert calc(juan, zonas=[zona(Nivel.AMARILLO, municipio="DON BENITO")]).nivel == Nivel.AMARILLO


def test_usa_la_zona_mas_reciente(juan):
    # KILLS: quedarse con el peor nivel histórico en vez del último
    r = calc(juan, zonas=[zona(Nivel.ROJO, dias_atras=5), zona(Nivel.VERDE, dias_atras=1)])
    assert r.nivel == Nivel.VERDE


def test_fecha_futura_se_ignora(juan):
    # KILLS: un dato fechado mañana (error de tecleo) decide el semáforo de hoy
    r = calc(juan, zonas=[zona(Nivel.ROJO, dias_atras=-1)], conteos=[conteo(juan, 50, dias_atras=-1)])
    assert r.nivel is None


def test_umbral_exacto_sube_de_nivel(juan):
    # KILLS: > en vez de >= en los umbrales
    assert calc(juan, conteos=[conteo(juan, 5)]).nivel == Nivel.NARANJA
    assert calc(juan, conteos=[conteo(juan, 4)]).nivel == Nivel.AMARILLO
    assert calc(juan, conteos=[conteo(juan, 10)]).nivel == Nivel.ROJO
    assert calc(juan, conteos=[conteo(juan, 0)]).nivel == Nivel.VERDE


def test_tasa_divide_por_dias_de_exposicion(juan):
    # KILLS: comparar capturas totales con un umbral por día
    assert calc(juan, conteos=[conteo(juan, 20, dias_exp=7)]).nivel == Nivel.AMARILLO  # 2,86/día


@pytest.mark.parametrize("dias_exp", [None, 0])
def test_sin_dias_de_exposicion_el_conteo_no_cuenta(juan, dias_exp):
    # KILLS: adivinar 1 día (o dividir por cero) cuando el técnico no lo dijo
    r = calc(juan, conteos=[conteo(juan, 50, dias_exp=dias_exp)])
    assert r.nivel is None


def test_conteo_caducado_no_cuenta(juan):
    assert calc(juan, conteos=[conteo(juan, 50, dias_atras=11)]).nivel is None


def test_conteo_de_otra_parcela_no_cuenta(juan, maria):
    # KILLS: mezclar trampas de fincas distintas
    assert calc(juan, conteos=[conteo(maria, 50)]).nivel is None


def test_borrador_no_cuenta(juan):
    # KILLS: una ficha sin confirmar por el técnico (posible error de la IA) dispara avisos
    assert calc(juan, conteos=[conteo(juan, 50, confirmada=False)]).nivel is None


def test_usa_el_conteo_mas_reciente_no_el_mayor(juan):
    r = calc(juan, conteos=[conteo(juan, 50, dias_atras=3), conteo(juan, 0, dias_atras=1)])
    assert r.nivel == Nivel.VERDE


def test_base_es_el_maximo_de_zona_y_conteo(juan):
    assert calc(juan, zonas=[zona(Nivel.ROJO)], conteos=[conteo(juan, 0)]).nivel == Nivel.ROJO
    assert calc(juan, zonas=[zona(Nivel.VERDE)], conteos=[conteo(juan, 6)]).nivel == Nivel.NARANJA


@pytest.mark.parametrize("temp", [20.0, 25.0, 30.0])
def test_clima_favorable_sube_un_nivel_limites_incluidos(juan, temp):
    assert calc(juan, zonas=[zona(Nivel.AMARILLO)], temp=temp).nivel == Nivel.NARANJA


@pytest.mark.parametrize("temp", [19.9, 30.1])
def test_clima_no_favorable_no_cambia(juan, temp):
    assert calc(juan, zonas=[zona(Nivel.AMARILLO)], temp=temp).nivel == Nivel.AMARILLO


def test_rojo_no_pasa_de_rojo(juan):
    assert calc(juan, zonas=[zona(Nivel.ROJO)], temp=25).nivel == Nivel.ROJO


def test_clima_ausente_se_explica(juan):
    r = calc(juan, zonas=[zona(Nivel.AMARILLO)])
    assert r.nivel == Nivel.AMARILLO
    assert any("clima: sin datos" in m for m in r.motivos)


def test_motivos_explican_cada_regla(juan):
    # KILLS: semáforo que el técnico no puede justificar
    r = calc(juan, zonas=[zona(Nivel.AMARILLO)], conteos=[conteo(juan, 6)], temp=25)
    texto = " | ".join(r.motivos)
    assert r.nivel == Nivel.ROJO
    assert "zona AMARILLO" in texto and "NARANJA" in texto and "clima favorable" in texto


def test_requiere_aviso(juan):
    assert calc(juan, conteos=[conteo(juan, 5)]).requiere_aviso(CFG) is True
    assert calc(juan, conteos=[conteo(juan, 4)]).requiere_aviso(CFG) is False
    assert calc(juan).requiere_aviso(CFG) is False


@pytest.mark.parametrize("a,n,r", [(5, 5, 10), (5, 1, 10), (-1, 5, 10)])
def test_config_invalida_da_error(a, n, r):
    # KILLS: umbrales desordenados que hacen imposible un nivel
    with pytest.raises(ValueError):
        ConfigSemaforo(umbral_amarillo=a, umbral_naranja=n, umbral_rojo=r, temp_fav_min=20, temp_fav_max=30,
                       max_edad_zona_dias=7, max_edad_conteo_dias=10, nivel_aviso=Nivel.NARANJA)
