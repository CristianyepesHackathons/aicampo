"""Fase B: webhook de WhatsApp Cloud API. Formas tomadas de la documentación oficial de Meta
(create-webhook-endpoint, webhooks/reference/messages/{text,audio}, business-phone-numbers/media)."""
import hashlib
import hmac
import json
from datetime import datetime, timezone

import pytest
from diario.whatsapp import ClienteWhatsApp, ErrorWhatsApp, extraer_mensajes, firma_valida, verificar_suscripcion

SECRETO = "app-secret-de-prueba"


def firmar(body: bytes, secreto=SECRETO):
    return "sha256=" + hmac.new(secreto.encode(), body, hashlib.sha256).hexdigest()


def payload(*mensajes):
    return {"object": "whatsapp_business_account", "entry": [{"id": "1", "changes": [{"field": "messages", "value": {
        "messaging_product": "whatsapp", "metadata": {"phone_number_id": "106540352242922"},
        "messages": list(mensajes)}}]}]}


TEXTO = {"from": "34600000009", "from_user_id": "ES.111", "id": "wamid.T1", "timestamp": "1744344496",
         "type": "text", "text": {"body": "Parcela 12 de Juan, 8 moscas"}}
AUDIO = {"from": "34600000009", "from_user_id": "ES.111", "id": "wamid.A1", "timestamp": "1744344496",
         "type": "audio", "audio": {"mime_type": "audio/ogg; codecs=opus", "id": "1908647269898587", "voice": True}}


# --- verificación GET ---
def test_suscripcion_correcta_devuelve_challenge():
    assert verificar_suscripcion({"hub.mode": "subscribe", "hub.verify_token": "vt", "hub.challenge": "1158201444"},
                                 verify_token="vt") == (200, "1158201444")


@pytest.mark.parametrize("q", [{"hub.mode": "subscribe", "hub.verify_token": "otro", "hub.challenge": "1"},
                               {"hub.mode": "unsubscribe", "hub.verify_token": "vt", "hub.challenge": "1"},
                               {"hub.mode": "subscribe", "hub.challenge": "1"}, {}])
def test_suscripcion_incorrecta_403(q):
    assert verificar_suscripcion(q, verify_token="vt")[0] == 403


def test_sin_verify_token_configurado_rechaza():
    # KILLS: verify_token vacío en el servidor y petición sin token → "coinciden" y cualquiera suscribe
    assert verificar_suscripcion({"hub.mode": "subscribe", "hub.verify_token": "", "hub.challenge": "1"},
                                 verify_token="")[0] == 403


# --- firma POST ---
def test_firma_valida_sobre_bytes_crudos():
    body = json.dumps(payload(TEXTO)).encode()
    assert firma_valida(body, firmar(body), SECRETO)


@pytest.mark.parametrize("cabecera", [None, "", "sha256=", "md5=abc", "sha256=00", "sha256=zz"])
def test_firma_ausente_o_mal_formada(cabecera):
    assert not firma_valida(b"{}", cabecera, SECRETO)


def test_firma_de_otro_cuerpo_o_secreto():
    # KILLS: firmar el JSON re-serializado en vez de los bytes recibidos, o aceptar otro secreto
    body = json.dumps(payload(TEXTO)).encode()
    assert not firma_valida(body + b" ", firmar(body), SECRETO)
    assert not firma_valida(body, firmar(body, "otro"), SECRETO)


def test_sin_app_secret_rechaza_todo():
    assert not firma_valida(b"{}", firmar(b"{}", ""), "")


# --- parseo ---
def test_extrae_texto_y_audio():
    msgs = extraer_mensajes(payload(TEXTO, AUDIO))
    assert [m.id for m in msgs] == ["wamid.T1", "wamid.A1"]
    t, a = msgs
    assert t.tipo == "text" and t.texto == "Parcela 12 de Juan, 8 moscas" and t.usuario == "ES.111"
    assert t.telefono == "34600000009" and t.recibido == datetime.fromtimestamp(1744344496, tz=timezone.utc)
    assert a.tipo == "audio" and a.media_id == "1908647269898587" and a.texto is None


def test_usuario_sin_telefono_usa_bsuid():
    # Meta: 'from' se omite si el usuario adoptó un nombre de usuario; identificar por from_user_id
    m = extraer_mensajes(payload({k: v for k, v in TEXTO.items() if k != "from"}))[0]
    assert m.usuario == "ES.111" and m.telefono is None


def test_ignora_estados_y_mensajes_sin_id():
    p = payload(dict(TEXTO, id=None))
    p["entry"][0]["changes"].append({"field": "messages", "value": {"statuses": [{"id": "wamid.X", "status": "read"}]}})
    assert extraer_mensajes(p) == []


@pytest.mark.parametrize("raro", [{}, {"entry": "x"}, {"entry": [{"changes": [{"value": None}]}]}, [], "texto"])
def test_payload_raro_no_rompe(raro):
    assert extraer_mensajes(raro) == []


# --- cliente Graph API (frontera HTTP sustituida) ---
class Http:
    def __init__(self, respuestas=None, error=None):
        self.llamadas, self.respuestas, self.error = [], list(respuestas or []), error

    def __call__(self, metodo, url, cabeceras, cuerpo=None):
        self.llamadas.append((metodo, url, cabeceras, cuerpo))
        if self.error:
            raise self.error
        return self.respuestas.pop(0) if self.respuestas else {}


def test_enviar_texto_forma_oficial():
    http = Http([{"messages": [{"id": "wamid.out"}]}])
    c = ClienteWhatsApp(token="EAAJB-secreto", phone_number_id="106540352242922", http=http)
    assert c.enviar_texto("34600000001", "hola") == "wamid.out"
    metodo, url, cab, cuerpo = http.llamadas[0]
    assert metodo == "POST" and url == "https://graph.facebook.com/v27.0/106540352242922/messages"
    assert cab["Authorization"] == "Bearer EAAJB-secreto"
    assert cuerpo == {"messaging_product": "whatsapp", "recipient_type": "individual", "to": "34600000001",
                      "type": "text", "text": {"preview_url": False, "body": "hola"}}


def test_enviar_plantilla_con_parametros_con_nombre():
    http = Http([{"messages": [{"id": "wamid.tpl"}]}])
    c = ClienteWhatsApp(token="t", phone_number_id="1", http=http)
    c.enviar_plantilla("34600000001", "aviso_plaga", "es", {"mensaje": "revisa la parcela 12"})
    cuerpo = http.llamadas[0][3]
    assert cuerpo["type"] == "template" and cuerpo["template"]["name"] == "aviso_plaga"
    assert cuerpo["template"]["language"] == {"code": "es"}
    assert cuerpo["template"]["components"] == [{"type": "body", "parameters": [
        {"type": "text", "parameter_name": "mensaje", "text": "revisa la parcela 12"}]}]


def test_descargar_media_dos_pasos_con_token():
    http = Http([{"url": "https://lookaside.fbsbx.com/x", "id": "190"}, b"OGG..."])
    c = ClienteWhatsApp(token="t", phone_number_id="106", http=http)
    assert c.descargar_media("190") == b"OGG..."
    assert http.llamadas[0][1] == "https://graph.facebook.com/v27.0/190?phone_number_id=106"
    assert http.llamadas[1][1] == "https://lookaside.fbsbx.com/x" and http.llamadas[1][2]["Authorization"] == "Bearer t"


def test_respuesta_sin_id_de_mensaje_es_error():
    # KILLS: dar por enviado un aviso que Meta no aceptó
    c = ClienteWhatsApp(token="t", phone_number_id="1", http=Http([{"error": {"message": "x"}}]))
    with pytest.raises(ErrorWhatsApp):
        c.enviar_texto("346", "hola")


def test_error_no_filtra_el_token():
    c = ClienteWhatsApp(token="EAAJB-secreto", phone_number_id="1", http=Http(error=OSError("Bearer EAAJB-secreto falló")))
    with pytest.raises(ErrorWhatsApp) as e:
        c.enviar_texto("346", "hola")
    assert "EAAJB-secreto" not in str(e.value)
