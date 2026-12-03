"""Almacén SQLite: el estado compartido del MVP (SPEC §8)."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from .modelo import FALTA

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS mensajes (mensaje_id TEXT PRIMARY KEY, recibido_en TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS fichas (
    id INTEGER PRIMARY KEY AUTOINCREMENT, tecnico_id TEXT NOT NULL, mensaje_id TEXT,
    estado TEXT NOT NULL DEFAULT 'borrador' CHECK (estado IN ('borrador','confirmada')),
    orden INTEGER, datos TEXT NOT NULL, creada_en TEXT NOT NULL,
    UNIQUE (tecnico_id, orden));
CREATE TABLE IF NOT EXISTS borradores (
    id INTEGER PRIMARY KEY AUTOINCREMENT, tecnico_id TEXT NOT NULL, socio_id TEXT NOT NULL,
    telefono TEXT NOT NULL, texto TEXT NOT NULL, hash TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','enviando','enviado')),
    creado_en TEXT NOT NULL, enviado_en TEXT);
CREATE TABLE IF NOT EXISTS aprobaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT, borrador_id INTEGER NOT NULL REFERENCES borradores(id),
    tecnico_id TEXT NOT NULL, hash TEXT NOT NULL, aprobado_en TEXT NOT NULL);
"""


def _json_default(o):
    if o is FALTA:
        return None
    raise TypeError(f"no serializable: {o!r}")


class Almacen:
    def __init__(self, ruta: str | Path):
        self.con = sqlite3.connect(str(ruta), isolation_level=None)  # autocommit; transacciones explícitas
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.executescript(_ESQUEMA)

    def cerrar(self):
        self.con.close()

    # --- mensajes ---
    def registrar_mensaje(self, mensaje_id: str, ahora: datetime) -> bool:
        """True si es nuevo. Un reintento del mismo mensaje devuelve False (idempotente)."""
        cur = self.con.execute("INSERT OR IGNORE INTO mensajes VALUES (?, ?)", (mensaje_id, ahora.isoformat()))
        return cur.rowcount == 1

    def mensaje_visto(self, mensaje_id: str) -> bool:
        return self.con.execute("SELECT 1 FROM mensajes WHERE mensaje_id=?", (mensaje_id,)).fetchone() is not None

    def guardar_fichas_de_mensaje(self, tecnico_id: str, mensaje_id: str, fichas: list[dict], *,
                                  ahora: datetime) -> list[int] | None:
        """Registra el mensaje y guarda sus fichas en UNA transacción. None si el mensaje ya se procesó.

        Si algo falla, no queda nada: ni fichas a medias ni el mensaje marcado (el reintento funciona).
        """
        self.con.execute("BEGIN IMMEDIATE")
        try:
            nuevo = self.con.execute("INSERT OR IGNORE INTO mensajes VALUES (?, ?)",
                                     (mensaje_id, ahora.isoformat())).rowcount == 1
            if not nuevo:
                self.con.execute("ROLLBACK")
                return None
            ids = [self.guardar_ficha(tecnico_id, f, mensaje_id=mensaje_id, ahora=ahora) for f in fichas]
            self.con.execute("COMMIT")
            return ids
        except BaseException:
            self.con.execute("ROLLBACK")
            raise

    # --- fichas ---
    def guardar_ficha(self, tecnico_id: str, datos: dict, *, mensaje_id: str | None, ahora: datetime) -> int:
        cur = self.con.execute(
            "INSERT INTO fichas (tecnico_id, mensaje_id, datos, creada_en) VALUES (?, ?, ?, ?)",
            (tecnico_id, mensaje_id, json.dumps(datos, default=_json_default, ensure_ascii=False), ahora.isoformat()))
        return cur.lastrowid

    def confirmar_ficha(self, ficha_id: int, tecnico_id: str) -> int:
        """Confirma y asigna el orden correlativo del técnico (anexo V, campo 1). Idempotente."""
        self.con.execute("BEGIN IMMEDIATE")
        try:
            fila = self.con.execute("SELECT tecnico_id, estado, orden FROM fichas WHERE id=?", (ficha_id,)).fetchone()
            if fila is None:
                raise KeyError(f"confirmar_ficha: no existe la ficha {ficha_id}")
            if fila["tecnico_id"] != tecnico_id:
                raise PermissionError(f"confirmar_ficha: la ficha {ficha_id} es de {fila['tecnico_id']}, no de {tecnico_id}")
            if fila["estado"] == "confirmada":
                self.con.execute("COMMIT")
                return fila["orden"]
            orden = self.con.execute("SELECT COALESCE(MAX(orden), 0) + 1 FROM fichas WHERE tecnico_id=?",
                                     (tecnico_id,)).fetchone()[0]
            self.con.execute("UPDATE fichas SET estado='confirmada', orden=? WHERE id=?", (orden, ficha_id))
            self.con.execute("COMMIT")
            return orden
        except BaseException:
            self.con.execute("ROLLBACK")
            raise

    def actualizar_ficha(self, ficha_id: int, tecnico_id: str, datos: dict) -> None:
        """Corrección del técnico; solo sobre borradores."""
        cur = self.con.execute(
            "UPDATE fichas SET datos=? WHERE id=? AND tecnico_id=? AND estado='borrador'",
            (json.dumps(datos, default=_json_default, ensure_ascii=False), ficha_id, tecnico_id))
        if cur.rowcount != 1:
            raise PermissionError(f"actualizar_ficha: la ficha {ficha_id} no es un borrador de {tecnico_id}")

    def ficha(self, ficha_id: int) -> dict:
        fila = self.con.execute("SELECT * FROM fichas WHERE id=?", (ficha_id,)).fetchone()
        if fila is None:
            raise KeyError(f"no existe la ficha {ficha_id}")
        return self._fila_ficha(fila)

    def fichas_confirmadas(self, tecnico_id: str) -> list[dict]:
        filas = self.con.execute("SELECT * FROM fichas WHERE tecnico_id=? AND estado='confirmada' ORDER BY orden",
                                 (tecnico_id,)).fetchall()
        return [self._fila_ficha(f) for f in filas]

    def fichas_borrador(self, tecnico_id: str) -> list[dict]:
        filas = self.con.execute("SELECT * FROM fichas WHERE tecnico_id=? AND estado='borrador' ORDER BY id",
                                 (tecnico_id,)).fetchall()
        return [self._fila_ficha(f) for f in filas]

    @staticmethod
    def _fila_ficha(fila) -> dict:
        return {"id": fila["id"], "tecnico_id": fila["tecnico_id"], "estado": fila["estado"],
                "orden": fila["orden"], "mensaje_id": fila["mensaje_id"], **json.loads(fila["datos"])}

    # --- borradores de aviso ---
    def borrador(self, borrador_id: int) -> dict:
        fila = self.con.execute("SELECT * FROM borradores WHERE id=?", (borrador_id,)).fetchone()
        if fila is None:
            raise KeyError(f"no existe el borrador de aviso {borrador_id}")
        return dict(fila)
