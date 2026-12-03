"""Temperatura media de los últimos días desde la Web API de SiAR (MAPA).

Fuente: Manual Técnico Web API SiAR (servicio.mapa.gob.es/siarweb/documentos/manuales/ManualTecnico_WEB_API_SIAR.pdf):
  GET {base}/API/V1/Datos/Diarios/ESTACION?token=…&Id={estacion}&FechaInicial=YYYY-MM-DD&FechaFinal=YYYY-MM-DD
  respuesta {"datos": [{"Fecha", "Estacion", "TempMedia", …}], "MensajeRespuesta": …}
El token es personal (usuario REGEUS del MAPA) y llega por la variable de entorno SIAR_TOKEN; nunca se imprime.
SIN PROBAR contra el servicio real: no hay token en este equipo.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import date, timedelta
from typing import Callable

BASE_URL = "https://servicio.mapa.gob.es/siarapi"
TIMEOUT_S = 20


class ErrorClima(Exception):
    """No se pudo obtener el clima. El mensaje nunca contiene el token."""


def _http_get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=TIMEOUT_S) as r:  # noqa: S310 (URL fija de SiAR)
        return json.loads(r.read().decode("utf-8"))


def temp_media_siar(estacion: str, *, dias: int, hoy: date, token: str,
                    http_get: Callable[[str], dict] | None = None) -> float | None:
    """Media de TempMedia de los `dias` días COMPLETOS anteriores a `hoy` (el día en curso no está validado).

    None si menos de la mitad de los días tienen dato: mejor "sin datos" que un clima inventado.
    """
    if dias < 1:
        raise ValueError(f"clima: dias debe ser ≥ 1, recibido {dias}")
    if not token:
        raise ErrorClima("falta el token de SiAR: define la variable de entorno SIAR_TOKEN")
    http_get = http_get or _http_get_json
    desde, hasta = hoy - timedelta(days=dias), hoy - timedelta(days=1)
    consulta = urllib.parse.urlencode({"token": token, "Id": estacion, "FechaInicial": desde.isoformat(),
                                       "FechaFinal": hasta.isoformat()})
    try:
        datos = http_get(f"{BASE_URL}/API/V1/Datos/Diarios/ESTACION?{consulta}")
    except Exception as e:  # noqa: BLE001 — cualquier fallo de red/JSON se reporta igual, sin el token
        detalle = str(e).replace(token, "***")
        raise ErrorClima(f"SiAR no respondió para la estación {estacion} ({desde}..{hasta}): {detalle}") from None
    if not isinstance(datos, dict) or not isinstance(datos.get("datos"), list):
        mensaje = datos.get("MensajeRespuesta") if isinstance(datos, dict) else None
        raise ErrorClima(f"SiAR devolvió una forma inesperada para {estacion} (sin 'datos'): {mensaje!r}")
    temps = [d["TempMedia"] for d in datos["datos"]
             if isinstance(d, dict) and isinstance(d.get("TempMedia"), (int, float)) and not isinstance(d.get("TempMedia"), bool)]
    if len(temps) * 2 < dias:
        return None
    return sum(temps) / len(temps)


def clima_mensual_siar(estacion: str, anio: int, *, hoy: date, token: str,
                       http_get: Callable[[str], dict] | None = None) -> dict[int, dict]:
    """Clima mensual del año para la memoria (anexo VII, apartado 3), desde datos DIARIOS de SiAR.

    Rango: 1 de enero → min(31 dic, ayer). Por mes: temp_media (None si menos de la mitad de los días
    transcurridos tienen dato), precip (suma de los días con dato; None si ninguno) y dias (días con temperatura).
    Los meses sin ningún dato no aparecen.
    """
    inicio, fin = date(anio, 1, 1), min(date(anio, 12, 31), hoy - timedelta(days=1))
    if fin < inicio:
        raise ValueError(f"clima: el año {anio} aún no tiene días completos (hoy {hoy})")
    if not token:
        raise ErrorClima("falta el token de SiAR: define la variable de entorno SIAR_TOKEN")
    http_get = http_get or _http_get_json
    consulta = urllib.parse.urlencode({"token": token, "Id": estacion, "FechaInicial": inicio.isoformat(),
                                       "FechaFinal": fin.isoformat()})
    try:
        datos = http_get(f"{BASE_URL}/API/V1/Datos/Diarios/ESTACION?{consulta}")
    except Exception as e:  # noqa: BLE001
        raise ErrorClima(f"SiAR no respondió para la estación {estacion} ({anio}): {str(e).replace(token, '***')}") from None
    if not isinstance(datos, dict) or not isinstance(datos.get("datos"), list):
        raise ErrorClima(f"SiAR devolvió una forma inesperada para {estacion} (sin 'datos')")

    def numero(v):
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None

    por_mes: dict[int, dict] = {}
    for d in datos["datos"]:
        try:
            f = date.fromisoformat(str(d.get("Fecha", ""))[:10])
        except ValueError:
            continue
        if f.year != anio or not inicio <= f <= fin:
            continue
        m = por_mes.setdefault(f.month, {"temps": [], "precs": []})
        if (t := numero(d.get("TempMedia"))) is not None:
            m["temps"].append(t)
        if (p := numero(d.get("Precipitacion"))) is not None:
            m["precs"].append(p)

    salida = {}
    for mes, m in sorted(por_mes.items()):
        primero = date(anio, mes, 1)
        siguiente = date(anio + (mes == 12), mes % 12 + 1, 1)
        transcurridos = (min(siguiente - timedelta(days=1), fin) - primero).days + 1
        temps, precs = m["temps"], m["precs"]
        if not temps and not precs:
            continue
        salida[mes] = {"temp_media": round(sum(temps) / len(temps), 2) if temps and len(temps) * 2 >= transcurridos else None,
                       "precip": round(sum(precs), 2) if precs else None, "dias": len(temps)}
    return salida
