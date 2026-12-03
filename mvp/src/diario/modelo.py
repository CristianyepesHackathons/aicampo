"""Tipos compartidos del MVP (SPEC §5)."""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from enum import IntEnum


class Nivel(IntEnum):
    """Niveles ordenados del semáforo. SIN_DATOS no es un Nivel: es nivel=None."""
    VERDE = 0
    AMARILLO = 1
    NARANJA = 2
    ROJO = 3


class _Falta:
    """Marca de un campo que no se oyó en el audio. Nunca se sustituye por un valor inventado."""
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia

    def __repr__(self):
        return "FALTA"

    def __bool__(self):
        return False


FALTA = _Falta()


def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con espacios simples: para comparar lo que dice la gente."""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.lower().split())


@dataclass(frozen=True)
class Parcela:
    socio_id: str
    nombre: str
    nif: str
    telefono: str
    sexo: str
    municipio: str
    poligono: int
    parcela: int
    recinto: int
    cultivo: str
    variedad: str
    superficie_ha: float
    alias: tuple[str, ...] = field(default_factory=tuple)

    @property
    def clave(self) -> tuple[str, int, int, int]:
        """Identidad SIGPAC de la parcela dentro del catálogo."""
        return (normalizar(self.municipio), self.poligono, self.parcela, self.recinto)
