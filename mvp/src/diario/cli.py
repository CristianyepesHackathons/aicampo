"""CLI de la fase A (SPEC §4): el equipo procesa a mano los audios/textos que mandan los técnicos.

Ejemplo:
  diario --db d.sqlite --tecnico T1 --catalogo catalogo.csv --config config.toml \\
         procesar --mensaje-id wamid.1 --fecha-grabacion 2026-10-07T09:30:00+02:00 --texto "Parcela 12 de Juan, 8 moscas"
Códigos de salida: 0 = bien, 2 = bloqueado o error de entrada (el mensaje dice por qué).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import tomllib
from datetime import date, datetime, timezone
from pathlib import Path

from .almacen import Almacen
from .avisos import AvisoBloqueado, aprobar, crear_borrador, enviar
from .catalogo import cargar_catalogo
from .exportar import exportar_libro_xlsx, exportar_rifex_csv
from .extraccion import _CAMPOS, MODELO_POR_DEFECTO, ExtraccionFallida, extraer_fichas, fichas_desde_json
from .clima import ErrorClima, temp_media_siar
from .modelo import Nivel, normalizar
from .semaforo import ConfigSemaforo, Zona, calcular_nivel, conteos_desde_fichas
from .validacion import ConfigValidacion, validar_ficha
from .whatsapp import ErrorWhatsApp


class ErrorEntrada(Exception):
    pass


def _ahora(valor: str | None) -> datetime:
    if valor is None:
        return datetime.now(timezone.utc)
    d = datetime.fromisoformat(valor)
    if d.tzinfo is None:
        raise ErrorEntrada(f"--ahora sin zona horaria: {valor}")
    return d


def _requerir(args, *nombres):
    for n in nombres:
        if getattr(args, n) is None:
            raise ErrorEntrada(f"falta --{n} para el comando {args.comando}")


def cargar_config(ruta: str) -> tuple[ConfigSemaforo, ConfigValidacion]:
    with open(ruta, "rb") as f:
        c = tomllib.load(f)
    try:
        s = dict(c["semaforo"])
        s["nivel_aviso"] = Nivel[s["nivel_aviso"]]
        return ConfigSemaforo(**s), ConfigValidacion(**c["validacion"])
    except KeyError as e:
        raise ErrorEntrada(f"{ruta}: falta la clave {e} en la configuración") from None
    except TypeError as e:
        raise ErrorEntrada(f"{ruta}: configuración incorrecta: {e}") from None


def cargar_zonas(ruta: str) -> list[Zona]:
    zonas = []
    with open(ruta, encoding="utf-8", newline="") as f:
        for n, fila in enumerate(csv.DictReader(f), start=2):
            try:
                zonas.append(Zona(fila["municipio"], date.fromisoformat(fila["fecha"]), Nivel[fila["nivel"].strip().upper()]))
            except (KeyError, ValueError) as e:
                raise ErrorEntrada(f"{ruta}: fila {n} inválida ({e}); se espera municipio,fecha,nivel") from None
    return zonas


def _guardar_validada(entrada: dict, catalogo, cfg_val, ahora) -> dict:
    r = validar_ficha(entrada, catalogo, cfg_val, ahora=ahora)
    return {**r.ficha, "entrada_ia": entrada, "problemas": r.problemas, "opciones": r.opciones,
            "confirmable": r.confirmable}


def _resumen(fid: int, datos: dict) -> str:
    estado = "confirmable" if datos["confirmable"] else "NO confirmable"
    lineas = [f"ficha {fid}: {estado}"]
    lineas += [f"  - {p}" for p in datos["problemas"]]
    lineas += [f"  · opciones {k}: {', '.join(v)}" for k, v in datos["opciones"].items()]
    return "\n".join(lineas)


def cmd_procesar(args, alm):
    _requerir(args, "catalogo", "config")
    _, cfg_val = cargar_config(args.config)
    catalogo = cargar_catalogo(args.catalogo)
    ahora = _ahora(args.ahora)
    if alm.mensaje_visto(args.mensaje_id):
        print(f"mensaje {args.mensaje_id} ya procesado: no se crea otra ficha")
        return 0
    if args.salida_ia:
        entradas = fichas_desde_json(json.loads(Path(args.salida_ia).read_text(encoding="utf-8")),
                                     fecha_grabacion=args.fecha_grabacion)
    else:
        texto = args.texto if args.texto is not None else (
            Path(args.archivo_texto).read_text(encoding="utf-8") if args.archivo_texto else None)
        if texto is None:
            raise ErrorEntrada("procesar necesita --texto, --archivo-texto o --salida-ia")
        import anthropic
        entradas = extraer_fichas(texto, cliente=anthropic.Anthropic(), modelo=args.modelo,
                                  fecha_grabacion=args.fecha_grabacion)
    datos = [_guardar_validada(e, catalogo, cfg_val, ahora) for e in entradas]
    ids = alm.guardar_fichas_de_mensaje(args.tecnico, args.mensaje_id, datos, ahora=ahora)
    if ids is None:
        print(f"mensaje {args.mensaje_id} ya procesado: no se crea otra ficha")
        return 0
    for fid, d in zip(ids, datos):
        print(_resumen(fid, d))
    return 0


def cmd_corregir(args, alm):
    _requerir(args, "catalogo", "config")
    if args.campo not in _CAMPOS:
        raise ErrorEntrada(f"campo no corregible: {args.campo}. Válidos: {', '.join(_CAMPOS)}")
    _, cfg_val = cargar_config(args.config)
    f = alm.ficha(args.ficha)
    entrada = dict(f["entrada_ia"])
    valor = args.valor
    if _CAMPOS[args.campo].get("type") in (["integer", "null"],) and valor not in ("", "null"):
        valor = int(valor)
    entrada[args.campo] = None if valor in ("", "null") else valor
    datos = _guardar_validada(entrada, cargar_catalogo(args.catalogo), cfg_val, _ahora(args.ahora))
    alm.actualizar_ficha(args.ficha, args.tecnico, datos)
    print(_resumen(args.ficha, datos))
    return 0


def cmd_confirmar(args, alm):
    f = alm.ficha(args.ficha)
    if not f.get("confirmable"):
        print(f"ficha {args.ficha} no se puede confirmar: " + "; ".join(f.get("problemas", [])), file=sys.stderr)
        return 2
    print(f"ficha {args.ficha} confirmada con orden {alm.confirmar_ficha(args.ficha, args.tecnico)}")
    return 0


def cmd_semaforo(args, alm):
    _requerir(args, "catalogo", "config")
    cfg_sem, _ = cargar_config(args.config)
    zonas = cargar_zonas(args.zonas) if args.zonas else []
    hoy = date.fromisoformat(args.hoy) if args.hoy else date.today()
    conteos = conteos_desde_fichas(alm.fichas_confirmadas(args.tecnico))
    temp_de = _temperaturas(args, hoy)
    for p in cargar_catalogo(args.catalogo):
        r = calcular_nivel(p, zonas=zonas, conteos=conteos, temp_media=temp_de(p.municipio), config=cfg_sem, hoy=hoy)
        nivel = "SIN_DATOS" if r.sin_datos else r.nivel.name
        aviso = "  ⚠ AVISO" if r.requiere_aviso(cfg_sem) else ""
        print(f"{p.socio_id} {p.nombre} ({p.municipio} {p.poligono}-{p.parcela}-{p.recinto}): {nivel}{aviso}")
        print("    " + " | ".join(r.motivos))
    return 0


def _temperaturas(args, hoy: date):
    """--temp manda. Si no, SiAR por municipio según [clima.estaciones] del config (una llamada por municipio).
    Si SiAR falla, se avisa por stderr y ese municipio queda sin clima (el semáforo lo dice)."""
    if args.temp is not None:
        return lambda municipio: args.temp
    with open(args.config, "rb") as f:
        clima = tomllib.load(f).get("clima", {})
    estaciones = {normalizar(m): e for m, e in clima.get("estaciones", {}).items()}
    cache: dict[str, float | None] = {}

    def temp(municipio: str):
        clave = normalizar(municipio)
        if clave not in estaciones:
            return None
        if clave not in cache:
            try:
                cache[clave] = temp_media_siar(estaciones[clave], dias=int(clima.get("dias", 7)), hoy=hoy,
                                               token=os.environ.get("SIAR_TOKEN", ""))
            except ErrorClima as e:
                print(f"aviso (semaforo): clima SiAR no disponible para {municipio}: {e}", file=sys.stderr)
                cache[clave] = None
        return cache[clave]
    return temp


def cmd_memoria(args, alm):
    """Borrador de la memoria anual (anexo VII). Clima de SiAR: --estacion, o la primera de [clima.estaciones]."""
    _requerir(args, "catalogo", "config")
    from .clima import clima_mensual_siar
    from .memoria import generar_memoria_xlsx
    with open(args.config, "rb") as f:
        estaciones = list(tomllib.load(f).get("clima", {}).get("estaciones", {}).values())
    estacion = args.estacion or (estaciones[0] if estaciones else None)
    hoy = date.fromisoformat(args.hoy) if args.hoy else date.today()
    clima, motivo = None, None
    if estacion is None:
        motivo = "no hay estación SiAR configurada ([clima.estaciones] o --estacion)"
    else:
        try:
            clima = clima_mensual_siar(estacion, args.anio, hoy=hoy, token=os.environ.get("SIAR_TOKEN", ""))
        except (ErrorClima, ValueError) as e:
            motivo = str(e)
            print(f"aviso (memoria): clima no disponible: {e}", file=sys.stderr)
    ruta = generar_memoria_xlsx(alm, args.tecnico, cargar_catalogo(args.catalogo), args.anio, args.salida,
                                clima=clima, motivo_sin_clima=motivo)
    print(f"memoria (BORRADOR): {ruta}")
    return 0


def cmd_panel(args, alm):
    """Panel HTML con el semáforo de todas las fincas del técnico."""
    _requerir(args, "catalogo", "config")
    from .panel import generar_panel_html
    cfg_sem, _ = cargar_config(args.config)
    hoy = date.fromisoformat(args.hoy) if args.hoy else date.today()
    ruta = generar_panel_html(alm, args.tecnico, cargar_catalogo(args.catalogo),
                              zonas=cargar_zonas(args.zonas) if args.zonas else [], temp_media=_temperaturas(args, hoy),
                              config=cfg_sem, hoy=hoy, ruta=args.salida)
    print(f"panel: {ruta}")
    return 0


def cmd_exportar(args, alm):
    if args.libro:
        print(f"libro: {exportar_libro_xlsx(alm, args.tecnico, args.libro)}")
    if args.rifex:
        print(f"rifex: {exportar_rifex_csv(alm, args.tecnico, args.rifex)}")
    return 0


def _emisor_manual(telefono: str, texto: str) -> None:
    """Fase A: no hay WhatsApp automático; el técnico copia el texto aprobado y lo envía él."""
    print(f"ENVIAR POR WHATSAPP a {telefono}:\n{texto}")


def cmd_aviso(args, alm):
    ahora = _ahora(args.ahora)
    if args.accion == "crear":
        _requerir(args, "catalogo")
        parcelas = [p for p in cargar_catalogo(args.catalogo) if p.socio_id == args.socio]
        if not parcelas:
            raise ErrorEntrada(f"socio {args.socio} no está en el catálogo")
        bid = crear_borrador(alm, tecnico_id=args.tecnico, parcela=parcelas[0], texto=args.texto, ahora=ahora)
        b = alm.borrador(bid)
        print(f"aviso {bid} hash={b['hash']}\n{b['texto']}")
    elif args.accion == "aprobar":
        aprobar(alm, args.id, tecnico_id=args.tecnico, hash_visto=args.hash, ahora=ahora)
        print(f"aviso {args.id} aprobado")
    elif args.accion == "proponer":
        _requerir(args, "config", "id")
        with open(args.config, "rb") as f:
            destinos = {t: u for u, t in tomllib.load(f).get("whatsapp", {}).get("tecnicos", {}).items()}
        if args.tecnico not in destinos:
            raise ErrorEntrada(f"el técnico {args.tecnico} no tiene WhatsApp en [whatsapp.tecnicos] del config")
        b = alm.borrador(args.id)
        if b["estado"] != "pendiente":
            raise ErrorEntrada(f"el aviso {args.id} está {b['estado']}")
        _cliente_wa().enviar_texto(destinos[args.tecnico],
                                   f"Aviso {args.id} para el socio {b['socio_id']}:\n«{b['texto']}»\n"
                                   f"Responde SI {args.id}-{b['hash'][:8]} para enviarlo.")
        print(f"aviso {args.id} propuesto al técnico {args.tecnico} por WhatsApp")
    else:
        enviar(alm, args.id, emisor=_emisor_manual, ahora=ahora)
        print(f"aviso {args.id} marcado como enviado")
    return 0


def _cliente_wa():
    from .whatsapp import ClienteWhatsApp
    return ClienteWhatsApp(token=os.environ.get("WHATSAPP_TOKEN", ""),
                           phone_number_id=os.environ.get("WHATSAPP_PHONE_NUMBER_ID", ""))


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="diario", description="Diario de visitas por voz + semáforo (fase A)")
    p.add_argument("--db", required=True)
    p.add_argument("--tecnico", required=True)
    p.add_argument("--catalogo")
    p.add_argument("--config")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("procesar")
    s.add_argument("--mensaje-id", required=True)
    s.add_argument("--fecha-grabacion", required=True, help="ISO con zona horaria")
    s.add_argument("--texto")
    s.add_argument("--archivo-texto")
    s.add_argument("--salida-ia", help="JSON ya extraído (sin llamar a la API)")
    s.add_argument("--modelo", default=os.environ.get("DIARIO_MODELO", MODELO_POR_DEFECTO))
    s.add_argument("--ahora")

    s = sub.add_parser("corregir")
    s.add_argument("--ficha", type=int, required=True)
    s.add_argument("--campo", required=True)
    s.add_argument("--valor", required=True)
    s.add_argument("--ahora")

    s = sub.add_parser("confirmar")
    s.add_argument("--ficha", type=int, required=True)

    s = sub.add_parser("semaforo")
    s.add_argument("--zonas")
    s.add_argument("--temp", type=float, help="temperatura media de los últimos días (°C)")
    s.add_argument("--hoy")

    s = sub.add_parser("memoria")
    s.add_argument("--anio", type=int, required=True)
    s.add_argument("--salida", required=True)
    s.add_argument("--estacion")
    s.add_argument("--hoy")

    s = sub.add_parser("panel")
    s.add_argument("--salida", required=True)
    s.add_argument("--zonas")
    s.add_argument("--temp", type=float)
    s.add_argument("--hoy")

    s = sub.add_parser("exportar")
    s.add_argument("--libro")
    s.add_argument("--rifex")

    s = sub.add_parser("aviso")
    s.add_argument("accion", choices=["crear", "aprobar", "enviar", "proponer"])
    s.add_argument("--socio")
    s.add_argument("--texto")
    s.add_argument("--id", type=int)
    s.add_argument("--hash")
    s.add_argument("--ahora")
    return p


COMANDOS = {"procesar": cmd_procesar, "corregir": cmd_corregir, "confirmar": cmd_confirmar,
            "semaforo": cmd_semaforo, "exportar": cmd_exportar, "memoria": cmd_memoria, "panel": cmd_panel, "aviso": cmd_aviso}


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    alm = Almacen(args.db)
    try:
        return COMANDOS[args.comando](args, alm)
    except (ErrorEntrada, ExtraccionFallida, AvisoBloqueado, ValueError, KeyError, PermissionError,
            FileNotFoundError, ErrorWhatsApp) as e:
        print(f"error ({args.comando}): {e}", file=sys.stderr)
        return 2
    finally:
        alm.cerrar()


if __name__ == "__main__":
    sys.exit(main())
