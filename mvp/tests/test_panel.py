"""Panel HTML del técnico: semáforo de todas sus fincas, archivo real."""
from datetime import date, datetime, timezone

from diario.almacen import Almacen
from diario.avisos import aprobar, crear_borrador, enviar
from diario.modelo import Nivel
from diario.panel import generar_panel_html
from diario.semaforo import ConfigSemaforo, Zona

CFG = ConfigSemaforo(umbral_amarillo=1, umbral_naranja=5, umbral_rojo=10, temp_fav_min=20, temp_fav_max=30,
                     max_edad_zona_dias=7, max_edad_conteo_dias=10, nivel_aviso=Nivel.NARANJA)
HOY = date(2026, 10, 7)
T0 = datetime(2026, 10, 7, 9, tzinfo=timezone.utc)


def _ficha(alm, capturas):
    f = {"fecha_grabacion": "2026-10-07T09:30:00+00:00", "municipio": "Don Benito", "poligono": 5, "parcela": 12,
         "recinto": 1, "capturas": capturas, "dias_exposicion": 1, "plaga": "mosca del olivo", "nombre": "Juan Pérez"}
    alm.confirmar_ficha(alm.guardar_ficha("T1", f, mensaje_id="m1", ahora=T0), "T1")


def generar(tmp_path, catalogo, alm, **kw):
    ruta = generar_panel_html(alm, "T1", catalogo, zonas=[Zona("Don Benito", HOY, Nivel.AMARILLO)],
                              temp_media=lambda m: 24.0 if m == "Don Benito" else None, config=CFG, hoy=HOY,
                              ruta=tmp_path / "panel.html", **kw)
    return ruta.read_text(encoding="utf-8")


def test_panel_muestra_cada_finca_con_su_nivel(tmp_path, catalogo_juan):
    alm = Almacen(tmp_path / "d.sqlite"); _ficha(alm, 8)
    html = generar(tmp_path, catalogo_juan, alm)
    assert html.startswith("<!DOCTYPE html>")
    assert 'data-socio="S1" data-nivel="ROJO"' in html          # zona AMARILLO + 8/día → NARANJA + clima → ROJO
    assert 'data-socio="S2" data-nivel="NARANJA"' in html       # zona AMARILLO + clima
    assert 'data-socio="S3" data-nivel="SIN_DATOS"' in html     # otro municipio: sin datos, NUNCA verde
    assert "8 capturas" in html and "clima favorable" in html


def test_resumen_por_nivel(tmp_path, catalogo_juan):
    alm = Almacen(tmp_path / "d.sqlite"); _ficha(alm, 8)
    html = generar(tmp_path, catalogo_juan, alm)
    assert 'data-resumen="ROJO">1<' in html and 'data-resumen="SIN_DATOS">1<' in html


def test_estado_del_aviso_por_socio(tmp_path, catalogo_juan):
    alm = Almacen(tmp_path / "d.sqlite"); _ficha(alm, 8)
    bid = crear_borrador(alm, tecnico_id="T1", parcela=catalogo_juan[0], texto="revisa", ahora=T0)
    assert "pendiente de tu Sí" in generar(tmp_path, catalogo_juan, alm)
    aprobar(alm, bid, tecnico_id="T1", hash_visto=alm.borrador(bid)["hash"], ahora=T0)
    enviar(alm, bid, emisor=lambda t, x: None, ahora=T0)
    assert "enviado" in generar(tmp_path, catalogo_juan, alm)


def test_escapa_html_de_los_datos(tmp_path, escribir_catalogo):
    # KILLS: un nombre o alias con HTML se ejecuta en el navegador del técnico
    from diario.catalogo import cargar_catalogo
    cat = cargar_catalogo(escribir_catalogo('S9,<script>alert(1)</script>,X,6,H,Don Benito,5,99,1,olivar,picual,1,'))
    html = generar(tmp_path, cat, Almacen(tmp_path / "d.sqlite"))
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html


def test_banner_de_simulacion(tmp_path, catalogo_juan):
    html = generar(tmp_path, catalogo_juan, Almacen(tmp_path / "d.sqlite"), simulado=True)
    assert "SIMULADO" in html
    assert "SIMULADO" not in generar(tmp_path, catalogo_juan, Almacen(tmp_path / "d2.sqlite"))


def test_catalogo_vacio_lo_dice(tmp_path):
    html = generar(tmp_path, [], Almacen(tmp_path / "d.sqlite"))
    assert "Sin fincas en el catálogo" in html


def test_riesgo_sin_aviso_preparado_se_senala(tmp_path, catalogo_juan):
    # KILLS: una finca que ya pide aviso (≥ nivel_aviso) se ve igual que una tranquila: "—"
    alm = Almacen(tmp_path / "d.sqlite"); _ficha(alm, 8)
    html = generar(tmp_path, catalogo_juan, alm)
    fila_maria = html.split('data-socio="S2"')[1].split("</tr>")[0]
    fila_pedro = html.split('data-socio="S3"')[1].split("</tr>")[0]
    assert "sin aviso preparado" in fila_maria and "sin aviso preparado" not in fila_pedro


def test_muestra_el_aviso_mas_reciente(tmp_path, catalogo_juan):
    # KILLS: enseñar "enviado" del aviso de la semana pasada cuando hay uno nuevo esperando el Sí
    alm = Almacen(tmp_path / "d.sqlite")
    viejo = crear_borrador(alm, tecnico_id="T1", parcela=catalogo_juan[0], texto="viejo", ahora=T0)
    aprobar(alm, viejo, tecnico_id="T1", hash_visto=alm.borrador(viejo)["hash"], ahora=T0)
    enviar(alm, viejo, emisor=lambda t, x: None, ahora=T0)
    crear_borrador(alm, tecnico_id="T1", parcela=catalogo_juan[0], texto="nuevo", ahora=T0)
    fila = generar(tmp_path, catalogo_juan, alm).split('data-socio="S1"')[1].split("</tr>")[0]
    assert "pendiente de tu Sí" in fila and "enviado" not in fila
