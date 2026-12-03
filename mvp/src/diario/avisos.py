"""Puerta de envío de avisos al agricultor (SPEC §7). La regla la impone el código, no el prompt."""
from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from typing import Callable

from .almacen import Almacen
from .modelo import Parcela

DISCLAIMER = "(Mensaje preparado con IA y revisado por tu técnico)"
VALIDEZ_APROBACION = timedelta(hours=48)


class AvisoBloqueado(Exception):
    """El aviso no puede enviarse/aprobarse/editarse: el mensaje dice por qué."""


def _hash(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _con_disclaimer(texto: str) -> str:
    texto = texto.strip()
    return texto if texto.endswith(DISCLAIMER) else f"{texto}\n\n{DISCLAIMER}"


def crear_borrador(alm: Almacen, *, tecnico_id: str, parcela: Parcela, texto: str, ahora: datetime) -> int:
    texto = _con_disclaimer(texto)
    cur = alm.con.execute(
        "INSERT INTO borradores (tecnico_id, socio_id, telefono, texto, hash, creado_en) VALUES (?,?,?,?,?,?)",
        (tecnico_id, parcela.socio_id, parcela.telefono, texto, _hash(texto), ahora.isoformat()))
    return cur.lastrowid


def editar_borrador(alm: Almacen, borrador_id: int, texto: str, *, ahora: datetime) -> str:
    """Cambia el texto. Cualquier aprobación anterior deja de valer porque cambia el hash."""
    b = alm.borrador(borrador_id)
    if b["estado"] != "pendiente":
        raise AvisoBloqueado(f"aviso {borrador_id}: no se puede editar en estado {b['estado']}")
    texto = _con_disclaimer(texto)
    h = _hash(texto)
    alm.con.execute("UPDATE borradores SET texto=?, hash=? WHERE id=? AND estado='pendiente'", (texto, h, borrador_id))
    return h


def aprobar(alm: Almacen, borrador_id: int, *, tecnico_id: str, hash_visto: str, ahora: datetime) -> None:
    b = alm.borrador(borrador_id)
    if b["tecnico_id"] != tecnico_id:
        raise AvisoBloqueado(f"aviso {borrador_id}: solo lo aprueba su técnico ({b['tecnico_id']}), no {tecnico_id}")
    if b["hash"] != hash_visto:
        raise AvisoBloqueado(f"aviso {borrador_id}: el texto cambió desde que lo viste; vuelve a leerlo")
    if b["estado"] != "pendiente":
        raise AvisoBloqueado(f"aviso {borrador_id}: ya está {b['estado']}")
    alm.con.execute("INSERT INTO aprobaciones (borrador_id, tecnico_id, hash, aprobado_en) VALUES (?,?,?,?)",
                    (borrador_id, tecnico_id, hash_visto, ahora.isoformat()))


def enviar(alm: Almacen, borrador_id: int, *, emisor: Callable[[str, str], None], ahora: datetime) -> None:
    """Envía como máximo una vez, solo con aprobación vigente (≤ 48 h) del texto actual.

    Estados: pendiente → enviando (reserva atómica) → enviado. Si el emisor falla, vuelve a pendiente.
    """
    b = alm.borrador(borrador_id)
    if b["estado"] == "enviado":
        raise AvisoBloqueado(f"aviso {borrador_id}: ya fue enviado el {b['enviado_en']}")
    aprobaciones = alm.con.execute(
        "SELECT aprobado_en FROM aprobaciones WHERE borrador_id=? AND hash=? AND tecnico_id=?",
        (borrador_id, b["hash"], b["tecnico_id"])).fetchall()
    if not aprobaciones:
        raise AvisoBloqueado(f"aviso {borrador_id}: falta la aprobación del técnico para este texto")
    vigentes = [a for a in aprobaciones
                if timedelta(0) <= ahora - datetime.fromisoformat(a["aprobado_en"]) <= VALIDEZ_APROBACION]
    if not vigentes:
        raise AvisoBloqueado(f"aviso {borrador_id}: la aprobación está caducada (> 48 h) o es posterior a ahora")

    reservado = alm.con.execute(
        "UPDATE borradores SET estado='enviando' WHERE id=? AND estado='pendiente' AND hash=?",
        (borrador_id, b["hash"])).rowcount
    if reservado != 1:
        raise AvisoBloqueado(f"aviso {borrador_id}: otro proceso lo está enviando o ya se envió")
    try:
        emisor(b["telefono"], b["texto"])
    except BaseException:
        alm.con.execute("UPDATE borradores SET estado='pendiente' WHERE id=? AND estado='enviando'", (borrador_id,))
        raise
    alm.con.execute("UPDATE borradores SET estado='enviado', enviado_en=? WHERE id=?", (ahora.isoformat(), borrador_id))
