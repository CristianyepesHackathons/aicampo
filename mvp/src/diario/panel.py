"""Panel HTML del técnico: el semáforo de todas sus fincas en una página (sin dependencias, sin JavaScript).

Cada fila: socio, parcela SIGPAC, variedad, nivel con su porqué, última visita confirmada y estado del aviso.
Sin datos se muestra "SIN DATOS" (gris), nunca verde. Todo dato de entrada se escapa (html.escape).
"""
from __future__ import annotations

import html
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Callable

from .almacen import Almacen
from .modelo import Parcela, normalizar
from .semaforo import ConfigSemaforo, Zona, calcular_nivel, conteos_desde_fichas

_COLOR = {"ROJO": "#dc2626", "NARANJA": "#ea580c", "AMARILLO": "#ca8a04", "VERDE": "#16a34a", "SIN_DATOS": "#6b7280"}
_ORDEN = ["ROJO", "NARANJA", "AMARILLO", "VERDE", "SIN_DATOS"]


def _e(x) -> str:
    return html.escape(str(x), quote=True)


def _aviso(alm: Almacen, tecnico_id: str, socio_id: str) -> str:
    fila = alm.con.execute("SELECT estado, enviado_en FROM borradores WHERE tecnico_id=? AND socio_id=? "
                           "ORDER BY id DESC LIMIT 1", (tecnico_id, socio_id)).fetchone()
    if fila is None:
        return "—"
    if fila["estado"] == "enviado":
        return f"✅ enviado {fila['enviado_en'][:16].replace('T', ' ')}"
    return "⏳ pendiente de tu Sí" if fila["estado"] == "pendiente" else "📤 enviando"


def generar_panel_html(alm: Almacen, tecnico_id: str, catalogo: list[Parcela], *, zonas: list[Zona],
                       temp_media: Callable[[str], float | None], config: ConfigSemaforo, hoy: date,
                       ruta: str | Path, simulado: bool = False) -> Path:
    ruta = Path(ruta)
    fichas = alm.fichas_confirmadas(tecnico_id)
    conteos = conteos_desde_fichas(fichas)
    filas, resumen = [], Counter()
    for p in catalogo:
        r = calcular_nivel(p, zonas=zonas, conteos=conteos, temp_media=temp_media(p.municipio), config=config, hoy=hoy)
        nivel = r.nivel.name if r.nivel is not None else "SIN_DATOS"
        resumen[nivel] += 1
        propias = [f for f in fichas if (normalizar(str(f.get("municipio", ""))), f.get("poligono"), f.get("parcela"),
                                         f.get("recinto")) == p.clave]
        ultima = max(propias, key=lambda f: f.get("fecha_grabacion") or "", default=None)
        visita = "—" if ultima is None else (f"{_e(str(ultima.get('fecha_grabacion'))[:10])} · "
                                             f"{_e(ultima.get('capturas') if ultima.get('capturas') is not None else '?')} capturas")
        estado_aviso = _aviso(alm, tecnico_id, p.socio_id)
        if estado_aviso == "—" and r.requiere_aviso(config):
            estado_aviso = "⚠ sin aviso preparado"
        filas.append((_ORDEN.index(nivel), f"""
<tr data-socio="{_e(p.socio_id)}" data-nivel="{nivel}">
  <td><span class="nivel" style="background:{_COLOR[nivel]}">{nivel.replace('_', ' ')}</span></td>
  <td><b>{_e(p.nombre)}</b><br><small>{_e(p.socio_id)} · {_e(p.cultivo)} {_e(p.variedad)} · {_e(p.superficie_ha)} ha</small></td>
  <td>{_e(p.municipio)}<br><small>pol. {_e(p.poligono)} · parc. {_e(p.parcela)} · rec. {_e(p.recinto)}</small></td>
  <td><small>{'<br>'.join(_e(m) for m in r.motivos)}</small></td>
  <td>{visita}</td>
  <td>{_e(estado_aviso)}</td>
</tr>"""))
    cuerpo = "".join(f for _, f in sorted(filas, key=lambda x: x[0])) or \
        '<tr><td colspan="6">Sin fincas en el catálogo</td></tr>'
    tarjetas = "".join(f'<div class="tarjeta" style="border-color:{_COLOR[n]}"><div class="num" data-resumen="{n}">'
                       f'{resumen.get(n, 0)}</div>{n.replace("_", " ")}</div>' for n in _ORDEN)
    banner = ('<div class="sim">⚠ DEMO [SIMULADO]: agricultores, umbrales, clima y WhatsApp simulados. '
              'El cálculo del semáforo es el código real.</div>') if simulado else ""
    ruta.write_text(f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Semáforo de fincas · {_e(tecnico_id)} · {hoy.isoformat()}</title>
<style>
body{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:24px;color:#1f2937;background:#f9fafb}}
h1{{color:#14532d;margin:0 0 4px}} .sub{{color:#6b7280;margin-bottom:16px}}
.sim{{background:#fef3c7;border:1px solid #f59e0b;padding:8px 12px;border-radius:8px;margin-bottom:16px}}
.tarjetas{{display:flex;gap:12px;margin-bottom:16px;flex-wrap:wrap}}
.tarjeta{{background:#fff;border-left:6px solid;border-radius:8px;padding:10px 16px;min-width:110px;box-shadow:0 1px 2px #0001}}
.num{{font-size:28px;font-weight:700}}
table{{border-collapse:collapse;width:100%;background:#fff;box-shadow:0 1px 2px #0001;border-radius:8px;overflow:hidden}}
th{{background:#14532d;color:#fff;text-align:left;padding:8px}} td{{padding:8px;border-top:1px solid #e5e7eb;vertical-align:top}}
.nivel{{color:#fff;padding:4px 10px;border-radius:999px;font-weight:700;font-size:13px;white-space:nowrap}}
small{{color:#6b7280}} footer{{margin-top:12px;color:#6b7280;font-size:12px}}
</style></head><body>
<h1>🚦 Semáforo de fincas</h1>
<div class="sub">Técnico {_e(tecnico_id)} · día {hoy.isoformat()} · zona (RIFEX) + conteo de trampas + clima. La IA avisa; el técnico decide.</div>
{banner}<div class="tarjetas">{tarjetas}</div>
<table><thead><tr><th>Riesgo</th><th>Agricultor</th><th>Parcela (SIGPAC)</th><th>Por qué</th><th>Última visita</th><th>Aviso</th></tr></thead>
<tbody>{cuerpo}</tbody></table>
<footer>"SIN DATOS" significa que no hay zona ni conteo vigentes: no es "todo bien".</footer>
</body></html>
""", encoding="utf-8")
    return ruta
