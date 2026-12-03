"""Exportación del libro de visitas (anexo V) y del CSV de conteos para copiar a RIFEX (SPEC §3)."""
from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook

from .almacen import Almacen

COLUMNAS_LIBRO = ["1 Orden", "2 Actividad", "3 Fecha", "4 Persona asesorada", "5 Contacto",
                  "6 Parcela (mun-pol-par-rec)", "7 Cultivo y variedad", "8 Superficie (ha)", "9 Motivo",
                  "10 Diagnóstico", "11 Recomendación", "12 Tiempo (min)", "13 Requiere firma"]
COLUMNAS_RIFEX = ["fecha", "municipio", "poligono", "parcela", "recinto", "plaga", "trampa_id",
                  "capturas", "dias_exposicion"]


def _v(f: dict, k: str):
    """None en la base de datos = FALTA en el documento, para que el técnico lo vea."""
    v = f.get(k)
    return "FALTA" if v is None or v == "" else v


def _fila_libro(f: dict) -> list:
    return [f["orden"], _v(f, "actividad"), _v(f, "fecha_grabacion"),
            f"{_v(f, 'nombre')} · {_v(f, 'nif')} · {_v(f, 'sexo')}", _v(f, "telefono"),
            f"{_v(f, 'municipio')} {_v(f, 'poligono')}-{_v(f, 'parcela')}-{_v(f, 'recinto')}",
            f"{_v(f, 'cultivo')} {_v(f, 'variedad')}", _v(f, "superficie_ha"), _v(f, "motivo"),
            _v(f, "diagnostico"), _v(f, "recomendacion"), _v(f, "tiempo_min"),
            "Sí" if f.get("requiere_firma") else "No"]


def exportar_libro_xlsx(alm: Almacen, tecnico_id: str, ruta: str | Path) -> Path:
    ruta = Path(ruta)
    wb = Workbook()
    ws = wb.active
    ws.title = "Libro de visitas"
    ws.append(COLUMNAS_LIBRO)
    fichas = alm.fichas_confirmadas(tecnico_id)
    if not fichas:
        ws.append([f"Sin fichas confirmadas para {tecnico_id}"])
    for f in fichas:
        ws.append(_fila_libro(f))
    wb.save(ruta)
    return ruta


def exportar_rifex_csv(alm: Almacen, tecnico_id: str, ruta: str | Path) -> Path:
    """Formato propio: el formato oficial de RIFEX está ABIERTO (SPEC §10.3)."""
    ruta = Path(ruta)
    with ruta.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNAS_RIFEX)
        w.writeheader()
        for f in alm.fichas_confirmadas(tecnico_id):
            if f.get("capturas") is None:
                continue
            w.writerow({"fecha": f.get("fecha_grabacion"), **{k: f.get(k) for k in COLUMNAS_RIFEX[1:]}})
    return ruta
