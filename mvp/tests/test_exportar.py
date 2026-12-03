"""T6: exportación real a .xlsx y .csv (caso 6)."""
import csv
from datetime import datetime, timezone

from openpyxl import load_workbook
from diario.almacen import Almacen
from diario.exportar import COLUMNAS_LIBRO, exportar_libro_xlsx, exportar_rifex_csv

T0 = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)
FICHA = {"actividad": "visita", "fecha_grabacion": "2026-10-07T10:00:00+00:00", "nombre": "Juan Pérez",
         "nif": "00000000T", "sexo": "H", "telefono": "600000001", "municipio": "Don Benito", "poligono": 5,
         "parcela": 12, "recinto": 1, "cultivo": "olivar", "variedad": "picual", "superficie_ha": 3.5,
         "motivo": "trampas", "diagnostico": "mosca", "recomendacion": "vigilar", "tiempo_min": 20,
         "requiere_firma": False, "plaga": "mosca del olivo", "trampa_id": "MP-1", "capturas": 8, "dias_exposicion": 1}


def _alm(tmp_path):
    return Almacen(tmp_path / "d.sqlite")


def test_libro_xlsx_real_con_solo_confirmadas(tmp_path):
    a = _alm(tmp_path)
    f = a.guardar_ficha("T1", FICHA, mensaje_id="m1", ahora=T0)
    a.guardar_ficha("T1", dict(FICHA, nombre="BORRADOR"), mensaje_id="m2", ahora=T0)
    a.confirmar_ficha(f, "T1")
    ruta = exportar_libro_xlsx(a, "T1", tmp_path / "libro.xlsx")
    ws = load_workbook(ruta).active
    filas = list(ws.iter_rows(values_only=True))
    assert list(filas[0]) == COLUMNAS_LIBRO
    assert len(filas) == 2  # cabecera + 1 confirmada; el borrador no sale (A7)
    fila = dict(zip(filas[0], filas[1]))
    assert fila["1 Orden"] == 1 and fila["4 Persona asesorada"].startswith("Juan Pérez")
    assert fila["6 Parcela (mun-pol-par-rec)"] == "Don Benito 5-12-1" and fila["12 Tiempo (min)"] == 20
    a.cerrar()


def test_libro_sin_confirmadas_lo_dice(tmp_path):
    a = _alm(tmp_path)
    ws = load_workbook(exportar_libro_xlsx(a, "T1", tmp_path / "l.xlsx")).active
    filas = list(ws.iter_rows(values_only=True))
    assert len(filas) == 2 and "Sin fichas confirmadas" in str(filas[1][0])
    a.cerrar()


def test_falta_se_exporta_como_falta(tmp_path):
    a = _alm(tmp_path)
    f = a.guardar_ficha("T1", dict(FICHA, diagnostico=None, faltan=["diagnostico"]), mensaje_id="m1", ahora=T0)
    a.confirmar_ficha(f, "T1")
    ws = load_workbook(exportar_libro_xlsx(a, "T1", tmp_path / "l.xlsx")).active
    fila = dict(zip(*list(ws.iter_rows(values_only=True))[:2]))
    assert fila["10 Diagnóstico"] == "FALTA"
    a.cerrar()


def test_rifex_csv_solo_con_capturas(tmp_path):
    a = _alm(tmp_path)
    f1 = a.guardar_ficha("T1", FICHA, mensaje_id="m1", ahora=T0)
    f2 = a.guardar_ficha("T1", dict(FICHA, capturas=None, dias_exposicion=None), mensaje_id="m2", ahora=T0)
    a.confirmar_ficha(f1, "T1"); a.confirmar_ficha(f2, "T1")
    ruta = exportar_rifex_csv(a, "T1", tmp_path / "rifex.csv")
    filas = list(csv.DictReader(ruta.open(encoding="utf-8")))
    assert len(filas) == 1 and filas[0]["capturas"] == "8" and filas[0]["recinto"] == "1"
    a.cerrar()
