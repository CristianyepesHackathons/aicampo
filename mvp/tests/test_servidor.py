"""Fase B: servidor del webhook (WSGI) con SQLite real. Fronteras sustituidas: Graph API (envíos/descargas),
Claude (extracción) y transcripción."""
import hashlib
import hmac
import io
import json
from datetime import datetime, timezone

import pytest
from diario.almacen import Almacen
from diario.avisos import crear_borrador
from diario.servidor import crear_app
from diario.validacion import ConfigValidacion
from diario.whatsapp import ErrorWhatsApp

SECRETO, VT = "app-secret", "verify-token"
AHORA = datetime(2026, 10, 7, 11, 0, tzinfo=timezone.utc)
FICHA = {"actividad": "visita", "municipio": None, "poligono": None, "parcela": None, "recinto": None,
         "texto_parcela": "parcela 12", "nombre_socio": None, "motivo": "trampa", "diagnostico": "mosca",
         "recomendacion": "vigilar", "tiempo_min": 15, "plaga": "mosca del olivo", "capturas": 8,
         "trampa_id": "MP-1", "dias_exposicion": 1, "requiere_firma": False}


class WA:
    def __init__(self, falla_plantilla=False):
        self.textos, self.plantillas, self.falla_plantilla = [], [], falla_plantilla

    def enviar_texto(self, destino, texto):
        self.textos.append((destino, texto)); return "wamid.out"

    def enviar_plantilla(self, destino, nombre, idioma, parametros):
        if self.falla_plantilla:
            raise ErrorWhatsApp("plantilla no aprobada")
        self.plantillas.append((destino, nombre, idioma, parametros)); return "wamid.tpl"

    def descargar_media(self, media_id):
        return b"OGG" + media_id.encode()


@pytest.fixture
def mundo(tmp_path, catalogo_juan):
    db = tmp_path / "d.sqlite"
    estado = {"wa": WA(), "extraer": lambda texto, fecha: [dict(FICHA, fecha_grabacion=fecha)], "transcribir": None}

    def app(**cambios):
        estado.update(cambios)
        return crear_app(db=str(db), catalogo=catalogo_juan, cfg_val=ConfigValidacion(max_capturas=500),
                         tecnicos={"ES.111": "T1", "ES.222": "T2"}, verify_token=VT, app_secret=SECRETO,
                         cliente_wa=estado["wa"], extraer=lambda t, f: estado["extraer"](t, f),
                         transcribir=estado["transcribir"], plantilla=("aviso_plaga", "es"), ahora=lambda: AHORA)
    return app, db, estado


def llamar(app, metodo="POST", cuerpo=b"", query="", firma=None):
    entorno = {"REQUEST_METHOD": metodo, "PATH_INFO": "/webhook", "QUERY_STRING": query,
               "CONTENT_LENGTH": str(len(cuerpo)), "wsgi.input": io.BytesIO(cuerpo)}
    if firma is not False:
        entorno["HTTP_X_HUB_SIGNATURE_256"] = firma or "sha256=" + hmac.new(SECRETO.encode(), cuerpo, hashlib.sha256).hexdigest()
    estado = {}
    cuerpo_resp = b"".join(app(entorno, lambda s, h: estado.update(status=s)))
    return int(estado["status"].split()[0]), cuerpo_resp.decode()


def mensaje(texto=None, usuario="ES.111", mid="wamid.1", tipo="text", media=None):
    m = {"from": "34600000009", "from_user_id": usuario, "id": mid, "timestamp": "1791370800", "type": tipo}
    if tipo == "text":
        m["text"] = {"body": texto}
    else:
        m[tipo] = {"id": media, "mime_type": "audio/ogg; codecs=opus", "voice": True}
    return json.dumps({"entry": [{"changes": [{"value": {"messages": [m]}}]}]}).encode()


def fichas(db, tec="T1"):
    a = Almacen(db); r = a.fichas_borrador(tec) + a.fichas_confirmadas(tec); a.cerrar(); return r


# --- GET ---
def test_get_verificacion(mundo):
    app, *_ = mundo
    assert llamar(app(), "GET", query="hub.mode=subscribe&hub.verify_token=verify-token&hub.challenge=42", firma=False) == (200, "42")
    assert llamar(app(), "GET", query="hub.mode=subscribe&hub.verify_token=x&hub.challenge=42", firma=False)[0] == 403


# --- seguridad ---
def test_firma_invalida_401_y_no_guarda(mundo):
    app, db, estado = mundo
    assert llamar(app(), cuerpo=mensaje("Parcela 12"), firma="sha256=00")[0] == 401
    assert llamar(app(), cuerpo=mensaje("Parcela 12"), firma=False)[0] == 401
    assert fichas(db) == [] and estado["wa"].textos == []


def test_json_invalido_400(mundo):
    app, *_ = mundo
    assert llamar(app(), cuerpo=b"no json")[0] == 400


def test_remitente_desconocido_se_ignora(mundo):
    # KILLS: procesar mensajes de cualquiera (p. ej. un agricultor) como si fueran del técnico
    app, db, estado = mundo
    assert llamar(app(), cuerpo=mensaje("Parcela 12", usuario="ES.999"))[0] == 200
    assert fichas(db) == [] and estado["wa"].textos == []


# --- texto → ficha ---
def test_texto_crea_ficha_y_responde_con_instruccion(mundo):
    app, db, estado = mundo
    assert llamar(app(), cuerpo=mensaje("Parcela 12 de Juan, 8 moscas"))[0] == 200
    [f] = fichas(db)
    assert f["socio_id"] == "S1" and f["fecha_grabacion"] == "2026-10-07T11:00:00+00:00"  # = timestamp 1791370800
    destino, texto = estado["wa"].textos[0]
    assert destino == "34600000009" and "OK 1" in texto


def test_reintento_de_meta_no_duplica_ni_responde_dos_veces(mundo):
    # KILLS: Meta reintenta durante 7 días; cada reintento crearía otra ficha y pagaría otra llamada a Claude
    app, db, estado = mundo
    llamadas = []
    estado["extraer"] = lambda t, f: llamadas.append(t) or [dict(FICHA, fecha_grabacion=f)]
    llamar(app(), cuerpo=mensaje("Parcela 12")); llamar(app(), cuerpo=mensaje("Parcela 12"))
    assert len(fichas(db)) == 1 and len(estado["wa"].textos) == 1 and len(llamadas) == 1


def test_ok_confirma(mundo):
    app, db, estado = mundo
    llamar(app(), cuerpo=mensaje("Parcela 12"))
    llamar(app(), cuerpo=mensaje("ok 1", mid="wamid.2"))
    assert fichas(db)[0]["estado"] == "confirmada" and "confirmada" in estado["wa"].textos[-1][1]


def test_ok_de_ficha_no_confirmable_no_confirma(mundo):
    app, db, estado = mundo
    estado["extraer"] = lambda t, f: [dict(FICHA, texto_parcela="la del molino", fecha_grabacion=f)]
    llamar(app(), cuerpo=mensaje("La del molino"))
    llamar(app(), cuerpo=mensaje("OK 1", mid="wamid.2"))
    assert fichas(db)[0]["estado"] == "borrador" and "no se puede confirmar" in estado["wa"].textos[-1][1]


def test_ok_de_ficha_de_otro_tecnico(mundo):
    app, db, estado = mundo
    llamar(app(), cuerpo=mensaje("Parcela 12"))
    # KILLS: PermissionError sin capturar → 500 → Meta reintenta el mismo mensaje durante 7 días
    assert llamar(app(), cuerpo=mensaje("OK 1", usuario="ES.222", mid="wamid.2"))[0] == 200
    assert fichas(db)[0]["estado"] == "borrador" and "no es tuya" in estado["wa"].textos[-1][1]


def test_fallo_de_extraccion_avisa_y_no_marca_el_mensaje(mundo):
    from diario.extraccion import ExtraccionFallida
    app, db, estado = mundo
    def falla(t, f):
        raise ExtraccionFallida("límite de uso")
    estado["extraer"] = falla
    assert llamar(app(), cuerpo=mensaje("Parcela 12"))[0] == 200
    assert fichas(db) == [] and "No he podido" in estado["wa"].textos[-1][1]
    a = Almacen(db); assert a.mensaje_visto("wamid.1") is False; a.cerrar()


def test_error_inesperado_500_para_que_meta_reintente(mundo):
    app, db, estado = mundo
    def revienta(t, f):
        raise RuntimeError("bug")
    estado["extraer"] = revienta
    assert llamar(app(), cuerpo=mensaje("Parcela 12"))[0] == 500
    assert fichas(db) == []


# --- audio ---
def test_audio_sin_transcriptor_avisa_una_vez(mundo):
    app, db, estado = mundo
    llamar(app(), cuerpo=mensaje(tipo="audio", media="190", mid="wamid.a"))
    llamar(app(), cuerpo=mensaje(tipo="audio", media="190", mid="wamid.a"))
    assert fichas(db) == [] and len(estado["wa"].textos) == 1 and "transcripción" in estado["wa"].textos[0][1]


def test_audio_con_transcriptor_crea_ficha(mundo):
    app, db, estado = mundo
    vistos = []
    estado["transcribir"] = lambda audio: vistos.append(audio) or "Parcela 12 de Juan, 8 moscas"
    llamar(app(), cuerpo=mensaje(tipo="audio", media="190", mid="wamid.a"))
    assert vistos == [b"OGG190"] and len(fichas(db)) == 1


# --- aprobación de avisos por WhatsApp ---
def _aviso(db, catalogo):
    a = Almacen(db)
    bid = crear_borrador(a, tecnico_id="T1", parcela=catalogo[0], texto="Juan, revisa la parcela 12.", ahora=AHORA)
    h = a.borrador(bid)["hash"]; a.cerrar(); return bid, h


def test_si_con_codigo_correcto_envia_plantilla_al_agricultor(mundo, catalogo_juan):
    app, db, estado = mundo
    bid, h = _aviso(db, catalogo_juan)
    llamar(app(), cuerpo=mensaje(f"Sí {bid}-{h[:8]}", mid="wamid.s"))
    [(destino, nombre, idioma, params)] = estado["wa"].plantillas
    assert destino == "600000001" and nombre == "aviso_plaga" and idioma == "es"
    assert "parcela 12" in params["mensaje"] and "IA" in params["mensaje"]
    a = Almacen(db); assert a.borrador(bid)["estado"] == "enviado"; a.cerrar()


def test_si_con_codigo_de_otro_texto_no_envia(mundo, catalogo_juan):
    # KILLS: el técnico aprueba un texto y se envía otro (editado después de proponérselo)
    app, db, estado = mundo
    bid, h = _aviso(db, catalogo_juan)
    llamar(app(), cuerpo=mensaje(f"SI {bid}-00000000", mid="wamid.s"))
    assert estado["wa"].plantillas == [] and "cambió" in estado["wa"].textos[-1][1]


def test_si_sin_codigo_no_envia(mundo, catalogo_juan):
    app, db, estado = mundo
    bid, _ = _aviso(db, catalogo_juan)
    llamar(app(), cuerpo=mensaje(f"SI {bid}", mid="wamid.s"))
    assert estado["wa"].plantillas == []


def test_si_dos_veces_un_solo_envio(mundo, catalogo_juan):
    app, db, estado = mundo
    bid, h = _aviso(db, catalogo_juan)
    llamar(app(), cuerpo=mensaje(f"SI {bid}-{h[:8]}", mid="wamid.s1"))
    llamar(app(), cuerpo=mensaje(f"SI {bid}-{h[:8]}", mid="wamid.s2"))
    assert len(estado["wa"].plantillas) == 1 and "ya fue enviado" in estado["wa"].textos[-1][1]


def test_si_de_otro_tecnico_no_envia(mundo, catalogo_juan):
    app, db, estado = mundo
    bid, h = _aviso(db, catalogo_juan)
    llamar(app(), cuerpo=mensaje(f"SI {bid}-{h[:8]}", usuario="ES.222", mid="wamid.s"))
    assert estado["wa"].plantillas == []


def test_fallo_de_plantilla_deja_pendiente_y_avisa(mundo, catalogo_juan):
    app, db, estado = mundo
    estado["wa"] = WA(falla_plantilla=True)
    bid, h = _aviso(db, catalogo_juan)
    assert llamar(app(), cuerpo=mensaje(f"SI {bid}-{h[:8]}", mid="wamid.s"))[0] == 200
    a = Almacen(db); assert a.borrador(bid)["estado"] == "pendiente"; a.cerrar()
    assert "No se pudo enviar" in estado["wa"].textos[-1][1]


def test_log_de_acceso_no_incluye_query_string():
    # KILLS: el verify_token de Meta (va en la query del GET) acaba en el log del servidor
    from diario.servidor import _linea_log
    assert _linea_log('GET /webhook?hub.mode=subscribe&hub.verify_token=SECRETO&hub.challenge=1 HTTP/1.1', "200") \
        == "GET /webhook 200"
    assert _linea_log("POST /webhook HTTP/1.1", "401") == "POST /webhook 401"
    assert _linea_log("basura", "400") == "? ? 400"


def test_salud_responde_200_sin_tocar_datos(mundo):
    # para el healthcheck de Docker: no debe requerir firma ni abrir la base de datos
    app, db, _ = mundo
    entorno = {"REQUEST_METHOD": "GET", "PATH_INFO": "/salud", "QUERY_STRING": ""}
    estado = {}
    cuerpo = b"".join(app()(entorno, lambda s, h: estado.update(s=s)))
    assert estado["s"].startswith("200") and cuerpo == b"ok" and not db.exists()
