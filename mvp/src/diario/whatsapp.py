"""WhatsApp Cloud API: verificación del webhook, firma, parseo de mensajes y cliente Graph API.

Fuente: documentación oficial de Meta (consultada 3 dic 2026):
- webhooks/create-webhook-endpoint: GET hub.mode/hub.verify_token/hub.challenge; POST firmado con
  X-Hub-Signature-256 = "sha256=" + HMAC-SHA256(cuerpo crudo, app secret).
- webhooks/reference/messages/{text,audio}: messages[].{from?, from_user_id, id, timestamp, type, text.body | audio.id}.
  'timestamp' es cuándo se disparó el webhook, NO cuándo se grabó el audio.
- business-phone-numbers/media: GET /{media_id}?phone_number_id= → url (caduca a los 5 min) → GET url con token.
- messages/send-messages: texto libre solo dentro de la ventana de 24 h; fuera, plantilla aprobada.
Los secretos (token, app secret, verify token) llegan por entorno y nunca se imprimen.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

GRAPH = "https://graph.facebook.com/v27.0"
TIMEOUT_S = 30


class ErrorWhatsApp(Exception):
    """Fallo hablando con Graph API. El mensaje nunca contiene el token."""


def verificar_suscripcion(query: dict, *, verify_token: str) -> tuple[int, str]:
    recibido = query.get("hub.verify_token") or ""
    if (verify_token and query.get("hub.mode") == "subscribe"
            and hmac.compare_digest(recibido.encode(), verify_token.encode())):
        return 200, str(query.get("hub.challenge", ""))
    return 403, "forbidden"


def firma_valida(cuerpo: bytes, cabecera: str | None, app_secret: str) -> bool:
    if not app_secret or not cabecera or not cabecera.startswith("sha256="):
        return False
    esperado = hmac.new(app_secret.encode(), cuerpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, cabecera[len("sha256="):])


@dataclass(frozen=True)
class MensajeEntrante:
    id: str
    usuario: str  # from_user_id (BSUID) si viene; si no, el teléfono
    telefono: str | None
    recibido: datetime  # momento del webhook (no de la grabación)
    tipo: str
    texto: str | None = None
    media_id: str | None = None


def extraer_mensajes(payload) -> list[MensajeEntrante]:
    """Mensajes válidos del payload. Ignora estados, entradas mal formadas y mensajes sin id/usuario."""
    salida = []
    entradas = payload.get("entry") if isinstance(payload, dict) else None
    for entrada in entradas if isinstance(entradas, list) else []:
        for cambio in (entrada.get("changes") or []) if isinstance(entrada, dict) else []:
            valor = cambio.get("value") if isinstance(cambio, dict) else None
            mensajes = valor.get("messages") if isinstance(valor, dict) else None
            for m in mensajes if isinstance(mensajes, list) else []:
                if not isinstance(m, dict) or not m.get("id"):
                    continue
                usuario = m.get("from_user_id") or m.get("from")
                if not usuario:
                    continue
                try:
                    recibido = datetime.fromtimestamp(int(m.get("timestamp")), tz=timezone.utc)
                except (TypeError, ValueError):
                    continue
                tipo = m.get("type") or "desconocido"
                texto = (m.get("text") or {}).get("body") if tipo == "text" else None
                media = (m.get(tipo) or {}).get("id") if tipo in ("audio", "image", "video", "document") else None
                salida.append(MensajeEntrante(id=m["id"], usuario=usuario, telefono=m.get("from"),
                                              recibido=recibido, tipo=tipo, texto=texto, media_id=media))
    return salida


def _http(metodo: str, url: str, cabeceras: dict, cuerpo: dict | None = None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo, headers=cabeceras)
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:  # noqa: S310 (URLs de Graph API)
        bruto = r.read()
        tipo = r.headers.get("Content-Type", "")
    return json.loads(bruto) if "json" in tipo else bruto


class ClienteWhatsApp:
    def __init__(self, *, token: str, phone_number_id: str, http: Callable | None = None):
        if not token or not phone_number_id:
            raise ErrorWhatsApp("faltan WHATSAPP_TOKEN o WHATSAPP_PHONE_NUMBER_ID")
        self._token, self._pnid, self._http = token, phone_number_id, http or _http

    def _llamar(self, metodo, url, cuerpo=None, que=""):
        cab = {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}
        try:
            return self._http(metodo, url, cab, cuerpo)
        except Exception as e:  # noqa: BLE001 — red, HTTP o JSON: mismo tratamiento, sin el token
            raise ErrorWhatsApp(f"Graph API falló ({que}): {str(e).replace(self._token, '***')}") from None

    def _enviar(self, cuerpo: dict, que: str) -> str:
        r = self._llamar("POST", f"{GRAPH}/{self._pnid}/messages", cuerpo, que)
        try:
            return r["messages"][0]["id"]
        except (KeyError, IndexError, TypeError):
            raise ErrorWhatsApp(f"Graph API no aceptó el mensaje ({que}): {str(r)[:300]}") from None

    def enviar_texto(self, destino: str, texto: str) -> str:
        """Texto libre: solo válido dentro de la ventana de 24 h del usuario (técnico que nos acaba de escribir)."""
        return self._enviar({"messaging_product": "whatsapp", "recipient_type": "individual", "to": destino,
                             "type": "text", "text": {"preview_url": False, "body": texto}}, "texto")

    def enviar_plantilla(self, destino: str, nombre: str, idioma: str, parametros: dict[str, str]) -> str:
        """Plantilla aprobada por Meta: necesaria fuera de la ventana de 24 h (avisos a agricultores)."""
        comps = [{"type": "body", "parameters": [{"type": "text", "parameter_name": k, "text": v}
                                                 for k, v in parametros.items()]}] if parametros else []
        return self._enviar({"messaging_product": "whatsapp", "recipient_type": "individual", "to": destino,
                             "type": "template",
                             "template": {"name": nombre, "language": {"code": idioma}, "components": comps}},
                            f"plantilla {nombre}")

    def descargar_media(self, media_id: str) -> bytes:
        info = self._llamar("GET", f"{GRAPH}/{media_id}?phone_number_id={self._pnid}", que=f"media {media_id}")
        url = info.get("url") if isinstance(info, dict) else None
        if not url:
            raise ErrorWhatsApp(f"Graph API no devolvió URL para el media {media_id}")
        datos = self._llamar("GET", url, que=f"descarga media {media_id}")
        if not isinstance(datos, (bytes, bytearray)):
            raise ErrorWhatsApp(f"la descarga del media {media_id} no devolvió bytes")
        return bytes(datos)
