"""Fase B: servidor del webhook de WhatsApp (WSGI, sin dependencias).

Flujo del técnico por WhatsApp:
  texto o audio      → fichas en borrador + respuesta "Responde OK <n> para confirmar"
  "OK <n>"           → confirma la ficha n (si es confirmable y es suya)
  "SI <n>-<código>"  → aprueba el aviso n SOLO si <código> = primeros 8 caracteres del hash del texto que se le
                       propuso, y lo envía al agricultor con la plantilla aprobada por Meta.
Mensajes de remitentes que no son técnicos configurados: se ignoran.
Códigos HTTP: 200 procesado (o error ya comunicado al técnico), 401 firma, 400 JSON, 500 error inesperado
(Meta reintenta; las escrituras son atómicas por mensaje, así que el reintento no duplica).
"""
from __future__ import annotations

import json
import re
import sys
import urllib.parse
from datetime import datetime
from typing import Callable

from .almacen import Almacen
from .avisos import AvisoBloqueado, aprobar, enviar
from .extraccion import ExtraccionFallida
from .validacion import ConfigValidacion, validar_ficha
from .whatsapp import ErrorWhatsApp, MensajeEntrante, extraer_mensajes, firma_valida, verificar_suscripcion

_SI = re.compile(r"^s[ií]\s+(\d+)-([0-9a-f]{8})$")
_OK = re.compile(r"^ok\s+(\d+)$")


def _resp(start_response, codigo: int, cuerpo: str = ""):
    estados = {200: "200 OK", 400: "400 Bad Request", 401: "401 Unauthorized", 403: "403 Forbidden",
               404: "404 Not Found", 405: "405 Method Not Allowed", 500: "500 Internal Server Error"}
    start_response(estados[codigo], [("Content-Type", "text/plain; charset=utf-8")])
    return [cuerpo.encode()]


def crear_app(*, db: str, catalogo, cfg_val: ConfigValidacion, tecnicos: dict[str, str], verify_token: str,
              app_secret: str, cliente_wa, extraer: Callable[[str, str], list[dict]],
              transcribir: Callable[[bytes], str] | None, plantilla: tuple[str, str],
              ahora: Callable[[], datetime]):

    def responder(m: MensajeEntrante, texto: str):
        try:
            cliente_wa.enviar_texto(m.telefono or m.usuario, texto)
        except ErrorWhatsApp as e:  # el estado ya está guardado; solo falla la respuesta
            print(f"aviso (servidor): no se pudo responder a {m.usuario}: {e}", file=sys.stderr)

    def procesar_texto(alm: Almacen, m: MensajeEntrante, tecnico: str, texto: str):
        try:
            entradas = extraer(texto, m.recibido.isoformat())
        except ExtraccionFallida as e:
            responder(m, f"No he podido procesar tu mensaje ({e}). Reenvíalo en unos minutos.")
            return
        datos = []
        for e in entradas:
            r = validar_ficha(e, catalogo, cfg_val, ahora=ahora())
            datos.append({**r.ficha, "entrada_ia": e, "problemas": r.problemas, "opciones": r.opciones,
                          "confirmable": r.confirmable})
        ids = alm.guardar_fichas_de_mensaje(tecnico, m.id, datos, ahora=ahora())
        if ids is None:
            return  # otro reintento llegó antes
        lineas = []
        for fid, d in zip(ids, datos):
            if d["confirmable"]:
                lineas.append(f"Ficha {fid}: {d.get('nombre')} · {d.get('plaga')} · {d.get('capturas')} capturas. "
                              f"Responde OK {fid} para confirmar.")
            else:
                lineas.append(f"Ficha {fid}: falta información: " + "; ".join(d["problemas"]))
        responder(m, "\n".join(lineas))

    def procesar_ok(alm: Almacen, m: MensajeEntrante, tecnico: str, fid: int):
        try:
            f = alm.ficha(fid)
        except KeyError:
            responder(m, f"No existe la ficha {fid}.")
            return
        if f["tecnico_id"] != tecnico:
            responder(m, f"La ficha {fid} no es tuya.")
            return
        if not f.get("confirmable"):
            responder(m, f"La ficha {fid} no se puede confirmar: " + "; ".join(f.get("problemas", [])))
            return
        responder(m, f"Ficha {fid} confirmada (orden {alm.confirmar_ficha(fid, tecnico)}).")

    def procesar_si(alm: Almacen, m: MensajeEntrante, tecnico: str, bid: int, codigo: str):
        try:
            b = alm.borrador(bid)
        except KeyError:
            responder(m, f"No existe el aviso {bid}.")
            return
        if not b["hash"].startswith(codigo):
            responder(m, f"El texto del aviso {bid} cambió desde que lo viste. Pide que te lo vuelvan a enviar.")
            return
        nombre, idioma = plantilla
        try:
            if b["estado"] == "pendiente":
                aprobar(alm, bid, tecnico_id=tecnico, hash_visto=b["hash"], ahora=ahora())
            enviar(alm, bid, ahora=ahora(),
                   emisor=lambda tel, txt: cliente_wa.enviar_plantilla(tel, nombre, idioma, {"mensaje": txt}))
        except AvisoBloqueado as e:
            responder(m, f"Aviso {bid} no enviado: {e}")
            return
        except ErrorWhatsApp as e:
            responder(m, f"No se pudo enviar el aviso {bid} al agricultor: {e}. Sigue pendiente.")
            return
        responder(m, f"Aviso {bid} enviado.")

    def procesar(alm: Almacen, m: MensajeEntrante):
        tecnico = tecnicos.get(m.usuario) or (tecnicos.get(m.telefono) if m.telefono else None)
        if tecnico is None or alm.mensaje_visto(m.id):
            return
        if m.tipo == "text" and m.texto:
            orden = " ".join(m.texto.strip().lower().split())
            if (r := _SI.match(orden)) or (r2 := _OK.match(orden)):
                if not alm.registrar_mensaje(m.id, ahora()):
                    return
                if r:
                    procesar_si(alm, m, tecnico, int(r.group(1)), r.group(2))
                else:
                    procesar_ok(alm, m, tecnico, int(r2.group(1)))
                return
            procesar_texto(alm, m, tecnico, m.texto)
        elif m.tipo == "audio" and m.media_id:
            if transcribir is None:
                if alm.registrar_mensaje(m.id, ahora()):
                    responder(m, "Audio recibido. La transcripción automática aún no está activada: envía el texto.")
                return
            procesar_texto(alm, m, tecnico, transcribir(cliente_wa.descargar_media(m.media_id)))
        elif alm.registrar_mensaje(m.id, ahora()):
            responder(m, "Solo entiendo texto o audios de voz.")

    def app(environ, start_response):
        if environ.get("PATH_INFO") == "/salud" and environ.get("REQUEST_METHOD") == "GET":
            return _resp(start_response, 200, "ok")  # healthcheck: sin firma ni base de datos
        if environ.get("PATH_INFO") != "/webhook":
            return _resp(start_response, 404)
        metodo = environ.get("REQUEST_METHOD")
        if metodo == "GET":
            q = dict(urllib.parse.parse_qsl(environ.get("QUERY_STRING", "")))
            return _resp(start_response, *verificar_suscripcion(q, verify_token=verify_token))
        if metodo != "POST":
            return _resp(start_response, 405)
        largo = int(environ.get("CONTENT_LENGTH") or 0)
        cuerpo = environ["wsgi.input"].read(largo) if largo > 0 else b""
        if not firma_valida(cuerpo, environ.get("HTTP_X_HUB_SIGNATURE_256"), app_secret):
            return _resp(start_response, 401)
        try:
            payload = json.loads(cuerpo)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return _resp(start_response, 400)
        alm = Almacen(db)
        try:
            for m in extraer_mensajes(payload):
                procesar(alm, m)
        except Exception as e:  # noqa: BLE001 — Meta reintentará; nada quedó a medias
            print(f"error (servidor): {type(e).__name__}: {e}", file=sys.stderr)
            return _resp(start_response, 500)
        finally:
            alm.cerrar()
        return _resp(start_response, 200, "ok")

    return app


def _linea_log(linea_peticion: str, codigo: str) -> str:
    """Línea de log sin query string: el GET de verificación de Meta lleva el verify_token en la URL."""
    partes = linea_peticion.split()
    if len(partes) < 2:
        return f"? ? {codigo}"
    return f"{partes[0]} {partes[1].split('?', 1)[0]} {codigo}"


_SECRETOS = ("WHATSAPP_TOKEN", "WHATSAPP_PHONE_NUMBER_ID", "WHATSAPP_APP_SECRET", "WHATSAPP_VERIFY_TOKEN",
             "ANTHROPIC_API_KEY")


def main(argv: list[str] | None = None) -> int:
    """Arranca el webhook. Escucha en 127.0.0.1 por defecto: exponerlo a Meta con HTTPS (proxy o túnel)."""
    import argparse
    import os
    import tomllib
    from wsgiref.simple_server import WSGIRequestHandler, make_server

    class _HandlerSinSecretos(WSGIRequestHandler):
        def log_request(self, code="-", size="-"):
            print(_linea_log(getattr(self, "requestline", ""), str(code)), file=sys.stderr)

    from .catalogo import cargar_catalogo
    from .cli import cargar_config
    from .extraccion import extraer_fichas, modelo_configurado
    from .whatsapp import ClienteWhatsApp

    p = argparse.ArgumentParser(prog="diario-servidor", description="Webhook de WhatsApp (fase B)")
    p.add_argument("--db", required=True)
    p.add_argument("--catalogo", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=8080)
    p.add_argument("--modelo", default=modelo_configurado())
    args = p.parse_args(argv)

    faltan = [v for v in _SECRETOS if not os.environ.get(v)]
    if faltan:
        print(f"error (servidor): faltan variables de entorno: {', '.join(faltan)}", file=sys.stderr)
        return 2
    try:
        _, cfg_val = cargar_config(args.config)
        with open(args.config, "rb") as f:
            wa = tomllib.load(f).get("whatsapp", {})
        tecnicos, plantilla = wa["tecnicos"], (wa["plantilla_aviso"], wa.get("idioma", "es"))
        catalogo = cargar_catalogo(args.catalogo)
    except (KeyError, ValueError, OSError) as e:
        print(f"error (servidor): configuración: {e}", file=sys.stderr)
        return 2

    import anthropic
    claude = anthropic.Anthropic()
    app = crear_app(
        db=args.db, catalogo=catalogo, cfg_val=cfg_val, tecnicos=tecnicos,
        verify_token=os.environ["WHATSAPP_VERIFY_TOKEN"], app_secret=os.environ["WHATSAPP_APP_SECRET"],
        cliente_wa=ClienteWhatsApp(token=os.environ["WHATSAPP_TOKEN"],
                                   phone_number_id=os.environ["WHATSAPP_PHONE_NUMBER_ID"]),
        extraer=lambda texto, fecha: extraer_fichas(texto, cliente=claude, modelo=args.modelo, fecha_grabacion=fecha),
        transcribir=None,  # ABIERTO (SPEC §10.1): hasta decidir el proveedor, los audios piden el texto
        plantilla=plantilla, ahora=lambda: datetime.now().astimezone())
    print(f"webhook escuchando en http://{args.host}:{args.puerto}/webhook", file=sys.stderr)
    make_server(args.host, args.puerto, app, handler_class=_HandlerSinSecretos).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
