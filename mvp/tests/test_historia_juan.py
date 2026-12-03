"""T7 / A8: la historia de Juan del PDF (sección 5), de principio a fin, con SQLite real."""
from datetime import date, datetime, timezone

from diario.almacen import Almacen
from diario.avisos import aprobar, crear_borrador, enviar
from diario.modelo import Nivel
from diario.semaforo import ConfigSemaforo, Conteo, Zona, calcular_nivel
from diario.validacion import ConfigValidacion, validar_ficha

CFG = ConfigSemaforo(umbral_amarillo=1, umbral_naranja=5, umbral_rojo=10, temp_fav_min=20, temp_fav_max=30,
                     max_edad_zona_dias=7, max_edad_conteo_dias=10, nivel_aviso=Nivel.NARANJA)
LUNES, MARTES, MIERCOLES = date(2026, 10, 5), date(2026, 10, 6), date(2026, 10, 7)


def test_historia_de_juan(tmp_path, catalogo_juan):
    juan = catalogo_juan[0]
    alm = Almacen(tmp_path / "d.sqlite")
    zonas = [Zona("Don Benito", LUNES, Nivel.AMARILLO)]  # apuntado a mano desde el visor

    # Lunes: la mosca sube en su zona → AMARILLO
    assert calcular_nivel(juan, zonas=zonas, conteos=[], temp_media=None, config=CFG, hoy=LUNES).nivel == Nivel.AMARILLO
    # Martes: temperaturas favorables → NARANJA
    assert calcular_nivel(juan, zonas=zonas, conteos=[], temp_media=24, config=CFG, hoy=MARTES).nivel == Nivel.NARANJA

    # Miércoles: audio del técnico → la IA devuelve esto → validación → el técnico confirma
    ahora = datetime(2026, 10, 7, 11, 0, tzinfo=timezone.utc)
    assert alm.registrar_mensaje("wamid.juan", ahora)
    salida_ia = {"actividad": "visita", "fecha_grabacion": "2026-10-07T09:30:00+00:00",
                 "texto_parcela": "parcela 12", "nombre_socio": "Juan", "plaga": "mosca del olivo",
                 "capturas": 8, "dias_exposicion": 1, "trampa_id": "MP-1", "tiempo_min": 15,
                 "motivo": "revisión trampa", "diagnostico": "vuelo de mosca", "recomendacion": "vigilar y avisar"}
    r = validar_ficha(salida_ia, catalogo_juan, ConfigValidacion(max_capturas=500), ahora=ahora)
    assert r.confirmable, r.problemas
    fid = alm.guardar_ficha("T1", r.ficha, mensaje_id="wamid.juan", ahora=ahora)
    assert alm.registrar_mensaje("wamid.juan", ahora) is False  # reintento de WhatsApp: no hay segunda ficha
    alm.confirmar_ficha(fid, "T1")

    conteos = [Conteo(parcela=juan.clave, fecha=MIERCOLES, capturas=f["capturas"],
                      dias_exposicion=f["dias_exposicion"], confirmada=True) for f in alm.fichas_confirmadas("T1")]
    res = calcular_nivel(juan, zonas=zonas, conteos=conteos, temp_media=24, config=CFG, hoy=MIERCOLES)
    assert res.nivel == Nivel.ROJO and res.requiere_aviso(CFG)

    # Miércoles tarde: aviso, aprobado por Ana (T1), enviado una vez
    bid = crear_borrador(alm, tecnico_id="T1", parcela=juan, ahora=ahora,
                         texto="Juan, tu técnico Ana dice: revisa tus olivos de la parcela 12 esta semana. Te llama mañana.")
    aprobar(alm, bid, tecnico_id="T1", hash_visto=alm.borrador(bid)["hash"], ahora=ahora)
    enviados = []
    enviar(alm, bid, emisor=lambda tel, txt: enviados.append((tel, txt)), ahora=ahora)
    assert enviados[0][0] == "600000001" and "parcela 12" in enviados[0][1]
    assert alm.borrador(bid)["estado"] == "enviado"
    alm.cerrar()
