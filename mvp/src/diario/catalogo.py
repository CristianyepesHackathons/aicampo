"""Catálogo de socios y parcelas de un técnico (SPEC §5.1)."""
from __future__ import annotations

import csv
from pathlib import Path

from .modelo import Parcela, normalizar

COLUMNAS = ("socio_id", "nombre", "nif", "telefono", "sexo", "municipio", "poligono",
            "parcela", "recinto", "cultivo", "variedad", "superficie_ha", "alias")
_ENTEROS = ("poligono", "parcela", "recinto")


def cargar_catalogo(ruta: str | Path) -> list[Parcela]:
    """Lee el CSV del catálogo. Falla con un mensaje que nombra archivo, fila y columna."""
    ruta = Path(ruta)
    with ruta.open(encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        faltan = [c for c in COLUMNAS if c not in (lector.fieldnames or [])]
        if faltan:
            raise ValueError(f"{ruta}: faltan columnas en el catálogo: {', '.join(faltan)}")
        parcelas: list[Parcela] = []
        vistas: dict[tuple, int] = {}
        for n_fila, fila in enumerate(lector, start=2):  # la fila 1 es la cabecera
            parcela = _a_parcela(fila, ruta, n_fila)
            if parcela.clave in vistas:
                raise ValueError(f"{ruta}: recinto duplicado en filas {vistas[parcela.clave]} y {n_fila}: {parcela.clave}")
            vistas[parcela.clave] = n_fila
            parcelas.append(parcela)
    return parcelas


def _a_parcela(fila: dict, ruta: Path, n_fila: int) -> Parcela:
    numeros = {}
    for col in _ENTEROS:
        numeros[col] = _entero(fila[col], f"{ruta}: fila {n_fila}, columna {col}")
    try:
        superficie = float(fila["superficie_ha"])
    except ValueError:
        raise ValueError(f"{ruta}: fila {n_fila}, columna superficie_ha: no es un número: {fila['superficie_ha']!r}") from None
    alias = tuple(a.strip() for a in (fila["alias"] or "").split("|") if a.strip())
    return Parcela(
        socio_id=fila["socio_id"].strip(), nombre=fila["nombre"].strip(), nif=fila["nif"].strip(),
        telefono=fila["telefono"].strip(), sexo=fila["sexo"].strip(), municipio=fila["municipio"].strip(),
        cultivo=fila["cultivo"].strip(), variedad=fila["variedad"].strip(), superficie_ha=superficie,
        alias=alias, **numeros,
    )


def _entero(valor, donde: str) -> int:
    try:
        return int(str(valor).strip())
    except ValueError:
        raise ValueError(f"{donde}: no es un número entero: {valor!r}") from None


def buscar_parcela(catalogo: list[Parcela], *, municipio=None, poligono=None, parcela=None,
                   recinto=None, texto: str | None = None) -> list[Parcela]:
    """Devuelve TODAS las parcelas que encajan. 0 = no existe, >1 = hay que preguntar (nunca se elige sola).

    Sin ningún criterio devuelve [] para no 'encontrar' todo el catálogo.
    """
    criterios_sigpac = {"poligono": poligono, "parcela": parcela, "recinto": recinto}
    if municipio is None and texto is None and all(v is None for v in criterios_sigpac.values()):
        return []
    buscados = {k: _entero(v, f"búsqueda, {k}") for k, v in criterios_sigpac.items() if v is not None}
    mun = normalizar(municipio) if municipio is not None else None
    txt = normalizar(texto) if texto is not None else None

    resultado = []
    for p in catalogo:
        if mun is not None and normalizar(p.municipio) != mun:
            continue
        if any(getattr(p, k) != v for k, v in buscados.items()):
            continue
        if txt is not None and txt not in {normalizar(a) for a in p.alias} and txt != normalizar(p.nombre):
            continue
        resultado.append(p)
    return resultado
