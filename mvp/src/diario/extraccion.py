"""Transcripción del técnico → fichas estructuradas con Claude (SPEC §4, T8).

La API de Claude no acepta audio: la transcripción llega como texto (otra pieza, ABIERTA en SPEC §10.1).
El modelo solo extrae lo que el técnico DIJO; fecha y datos del socio NO los decide el modelo.
"""
from __future__ import annotations

import json

import anthropic

MODELO_POR_DEFECTO = "claude-opus-5-5"


def modelo_configurado() -> str:
    """DIARIO_MODELO si tiene valor; vacío o ausente → el modelo por defecto (el .env.example lo trae vacío)."""
    import os
    return (os.environ.get("DIARIO_MODELO") or "").strip() or MODELO_POR_DEFECTO

_CADENA = {"type": ["string", "null"]}
_ENTERO = {"type": ["integer", "null"]}
_CAMPOS = {
    "actividad": {"type": ["string", "null"],
                  "enum": ["visita", "consulta", "aviso", "reunion", "charla", "formacion", "analitica", "otra", None]},
    "municipio": _CADENA, "poligono": _ENTERO, "parcela": _ENTERO, "recinto": _ENTERO,
    "texto_parcela": _CADENA, "nombre_socio": _CADENA,
    "motivo": _CADENA, "diagnostico": _CADENA, "recomendacion": _CADENA, "tiempo_min": _ENTERO,
    "plaga": _CADENA, "capturas": _ENTERO, "trampa_id": _CADENA, "dias_exposicion": _ENTERO,
    "requiere_firma": {"type": "boolean"},
}
ESQUEMA = {
    "type": "object",
    "properties": {"fichas": {"type": "array", "items": {
        "type": "object", "properties": _CAMPOS, "required": list(_CAMPOS), "additionalProperties": False}}},
    "required": ["fichas"],
    "additionalProperties": False,
}

SISTEMA = """Eres el asistente de un técnico agrícola de sanidad vegetal en Extremadura (olivar).
Recibes la transcripción de un audio que el técnico grabó en el campo. Tu trabajo es rellenar fichas del
libro de visitas con lo que el técnico DIJO, para que él las revise.

Reglas:
- Una ficha por cada parcela mencionada. Si no menciona ninguna parcela, una sola ficha.
- Si un dato no se dice en la transcripción, ponlo a null. No lo deduzcas ni lo inventes: un null hace que
  el técnico lo complete; un dato inventado acaba en un documento oficial.
- poligono/parcela/recinto solo si se dicen como números del SIGPAC. Si el técnico usa un nombre
  ("la del pozo", "parcela 12 de Juan"), cópialo en texto_parcela tal cual, y el nombre del agricultor en nombre_socio.
- capturas: número de insectos contados en la trampa; dias_exposicion: días que lleva la trampa desde la
  última revisión, solo si lo dice.
- recomendacion: copia lo que recomienda el técnico con sus palabras. Nunca añadas una recomendación propia:
  la recomendación fitosanitaria la decide y firma el técnico.
- tiempo_min: minutos empleados, solo si lo dice. requiere_firma: true solo si dice que es un agricultor no
  socio o una consulta en oficina."""


class ExtraccionFallida(Exception):
    """La extracción no produjo fichas fiables. El mensaje dice por qué; nunca se devuelve una lista vacía."""


def extraer_fichas(transcripcion: str, *, cliente, modelo: str, fecha_grabacion: str) -> list[dict]:
    if not transcripcion or not transcripcion.strip():
        raise ExtraccionFallida("transcripción vacía: no hay nada que extraer")
    try:
        respuesta = cliente.beta.messages.create(
            model=modelo,
            max_tokens=16000,
            system=SISTEMA,
            messages=[{"role": "user", "content": f"<transcripcion>\n{transcripcion.strip()}\n</transcripcion>"}],
            output_config={"format": {"type": "json_schema", "schema": ESQUEMA}, "effort": "medium"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.APIConnectionError as e:
        raise ExtraccionFallida(f"error de conexión con la API de Claude (modelo {modelo}): {e}") from e
    except anthropic.RateLimitError as e:
        raise ExtraccionFallida(f"límite de uso de la API alcanzado (modelo {modelo}); reintentar más tarde") from e
    except anthropic.APIStatusError as e:
        raise ExtraccionFallida(f"la API de Claude respondió {e.status_code} (modelo {modelo}): {e.message}") from e
    return fichas_desde_respuesta(respuesta, fecha_grabacion=fecha_grabacion)


def fichas_desde_respuesta(respuesta, *, fecha_grabacion: str) -> list[dict]:
    if respuesta.stop_reason != "end_turn":
        raise ExtraccionFallida(f"respuesta incompleta del modelo (stop_reason={respuesta.stop_reason})")
    textos = [b.text for b in respuesta.content if getattr(b, "type", None) == "text"]
    if not textos:
        raise ExtraccionFallida("la respuesta no trae ningún bloque de texto")
    try:
        datos = json.loads(textos[0])
    except json.JSONDecodeError as e:
        raise ExtraccionFallida(f"la respuesta no es JSON válido: {e}") from e
    return fichas_desde_json(datos, fecha_grabacion=fecha_grabacion)


def fichas_desde_json(datos, *, fecha_grabacion: str) -> list[dict]:
    """Comprueba la forma (también para --salida-ia) y añade la fecha del MENSAJE."""
    if not isinstance(datos, dict) or not isinstance(datos.get("fichas"), list):
        raise ExtraccionFallida("forma inesperada: falta la lista 'fichas'")
    if not datos["fichas"]:
        raise ExtraccionFallida("el modelo no devolvió ninguna ficha")
    fichas = []
    for i, f in enumerate(datos["fichas"], start=1):
        if not isinstance(f, dict) or set(_CAMPOS) - set(f):
            faltan = sorted(set(_CAMPOS) - set(f)) if isinstance(f, dict) else "todo"
            raise ExtraccionFallida(f"ficha {i}: faltan campos {faltan}")
        fichas.append({**{k: f[k] for k in _CAMPOS}, "fecha_grabacion": fecha_grabacion})
    return fichas
