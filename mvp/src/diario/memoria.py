"""T10: borrador de la memoria anual del técnico (anexo VII, Orden de 17 oct 2023) en .xlsx.

Cubre lo que sale de los datos: resumen (1.2, 1.3.2), clima (3), conteos semanales con gráfica (4.4, 9.2) y
libro de visitas (7). El resto lo redacta el técnico: la hoja Resumen lo lista. Cada hoja sin datos lo dice.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference

from .almacen import Almacen
from .exportar import COLUMNAS_LIBRO, _fila_libro
from .modelo import Parcela

APARTADOS_DEL_TECNICO = [
    "1.1 Localización · 1.3.1 Evolución de integrantes · 1.3.3 Producción · 1.4 Descripción medioambiental",
    "2. Resumen de la campaña: incidencias meteorológicas, fenología, cosecha, incidencias fitopatológicas",
    "4.1–4.3 Protocolo, calendario y estaciones de control (tratamientos y prácticas culturales)",
    "4.4.1–4.4.2 Fotos e importancia histórica · 4.5 Estrategia de control y su eficacia",
    "5. Medidas y técnicas para potenciar la fauna auxiliar",
    "6. Trabajos de investigación o ensayos (anexo IX), si los hay",
    "8. Otras actividades: reuniones, boletines, charlas (con asistentes por sexo), formación, analíticas",
    "9.1 Croquis de estaciones y trampas · 9.3 Análisis del consumo de fitosanitarios",
]


def _anio(f: dict) -> int | None:
    try:
        return datetime.fromisoformat(f["fecha_grabacion"]).year
    except (KeyError, TypeError, ValueError):
        return None


def generar_memoria_xlsx(alm: Almacen, tecnico_id: str, catalogo: list[Parcela], anio: int, ruta: str | Path, *,
                         clima: dict[int, dict] | None, motivo_sin_clima: str | None) -> Path:
    ruta = Path(ruta)
    fichas = [f for f in alm.fichas_confirmadas(tecnico_id) if _anio(f) == anio]
    con_conteo = [f for f in fichas if f.get("capturas") is not None and f.get("dias_exposicion")]
    wb = Workbook()

    # Resumen (1.2 integrantes por sexo, 1.3.2 superficie)
    ws = wb.active
    ws.title = "Resumen"
    socios = {}
    for p in catalogo:
        socios.setdefault(p.socio_id, p.sexo.upper())
    ws.append([f"BORRADOR de memoria de actividad {anio} — técnico {tecnico_id}. Revisar y completar antes de entregar."])
    for fila in (["Socios (total)", len(socios)],
                 ["Socios hombres", sum(1 for s in socios.values() if s == "H")],
                 ["Socios mujeres", sum(1 for s in socios.values() if s == "M")],
                 ["Superficie total (ha)", round(sum(p.superficie_ha for p in catalogo), 2)],
                 ["Visitas confirmadas", len(fichas)],
                 ["Visitas con conteo", len(con_conteo)],
                 ["Plagas registradas", ", ".join(sorted({f["plaga"] for f in fichas if f.get("plaga")})) or "ninguna"]):
        ws.append(fila)
    ws.append([])
    ws.append(["Apartados del anexo VII que completa el técnico:"])
    for a in APARTADOS_DEL_TECNICO:
        ws.append([a])

    # 3 Clima
    ws = wb.create_sheet("3 Clima")
    if clima is None:
        ws.append([f"Sin datos de clima: {motivo_sin_clima or 'no solicitados'}"])
    else:
        ws.append(["Mes", "Temperatura media (°C)", "Precipitación (mm)", "Días con dato"])
        for mes, c in sorted(clima.items()):
            ws.append([mes, c["temp_media"] if c["temp_media"] is not None else "sin datos",
                       c["precip"] if c["precip"] is not None else "sin datos", c["dias"]])

    # 4.4 Conteos semanales (+ 9.2 gráfica)
    ws = wb.create_sheet("4.4 Conteos")
    ws.append(["Semana ISO", "Plaga", "Nº conteos", "Media capturas/trampa/día"])
    tasas = defaultdict(list)
    for f in con_conteo:
        iso = datetime.fromisoformat(f["fecha_grabacion"]).isocalendar()
        tasas[(f"{iso.year}-W{iso.week:02d}", f.get("plaga") or "sin plaga")].append(f["capturas"] / f["dias_exposicion"])
    for (semana, plaga), ts in sorted(tasas.items()):
        ws.append([semana, plaga, len(ts), round(sum(ts) / len(ts), 2)])
    if tasas:
        # Tabla semana × plaga (columnas G…) que alimenta la gráfica: una serie por plaga, sin mezclarlas.
        semanas = sorted({s for s, _ in tasas})
        plagas = sorted({p for _, p in tasas})
        ws.cell(row=1, column=7, value="Semana ISO")
        for j, p in enumerate(plagas):
            ws.cell(row=1, column=8 + j, value=p)
        for i, s in enumerate(semanas, start=2):
            ws.cell(row=i, column=7, value=s)
            for j, p in enumerate(plagas):
                if (s, p) in tasas:
                    ts = tasas[(s, p)]
                    ws.cell(row=i, column=8 + j, value=round(sum(ts) / len(ts), 2))
        grafica = LineChart()
        grafica.title = f"Capturas por trampa y día ({anio})"
        grafica.y_axis.title = "capturas/trampa/día"
        ultima = 1 + len(semanas)
        grafica.add_data(Reference(ws, min_col=8, max_col=7 + len(plagas), min_row=1, max_row=ultima),
                         titles_from_data=True)
        grafica.set_categories(Reference(ws, min_col=7, min_row=2, max_row=ultima))
        ws.add_chart(grafica, f"G{ultima + 2}")
    else:
        ws.append([f"Sin conteos confirmados en {anio}"])

    # 7 Libro de visitas del año
    ws = wb.create_sheet("7 Libro de visitas")
    ws.append(COLUMNAS_LIBRO)
    if not fichas:
        ws.append([f"Sin fichas confirmadas en {anio}"])
    for f in fichas:
        ws.append(_fila_libro(f))

    wb.save(ruta)
    return ruta
