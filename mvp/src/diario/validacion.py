"""Validación de la ficha que devuelve la IA (SPEC §5.2). Los datos del socio salen del catálogo, nunca de la IA."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .catalogo import buscar_parcela
from .modelo import FALTA, Parcela

# Campos de texto que dicta el técnico (anexo V 2, 9, 10, 11) + datos de plaga
_TEXTOS = ("actividad", "motivo", "diagnostico", "recomendacion", "plaga", "trampa_id")
_DEL_CATALOGO = ("socio_id", "nombre", "nif", "sexo", "telefono", "municipio", "poligono", "parcela",
                 "recinto", "cultivo", "variedad", "superficie_ha")


@dataclass(frozen=True)
class ConfigValidacion:
    max_capturas: int


@dataclass
class ResultadoValidacion:
    ficha: dict
    problemas: list[str] = field(default_factory=list)
    opciones: dict[str, list[str]] = field(default_factory=dict)
    bloqueantes: list[str] = field(default_factory=list)

    @property
    def confirmable(self) -> bool:
        return not self.bloqueantes

    @property
    def faltan(self) -> list[str]:
        return [k for k, v in self.ficha.items() if v is FALTA]


def _texto(v):
    if v is None or (isinstance(v, str) and not v.strip()):
        return FALTA
    return str(v).strip()


def _entero_estricto(v):
    """int de verdad: rechaza 2.5, 'muchas', True."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str) and v.strip().lstrip("-").isdigit():
        return int(v.strip())
    return None


def validar_ficha(datos: dict, catalogo: list[Parcela], cfg: ConfigValidacion, *, ahora: datetime) -> ResultadoValidacion:
    r = ResultadoValidacion(ficha={})
    f = r.ficha

    for k in _TEXTOS:
        f[k] = _texto(datos.get(k))

    # Fecha de grabación: obligatoria, con zona horaria y no futura.
    fg = datos.get("fecha_grabacion")
    try:
        fecha = datetime.fromisoformat(fg) if isinstance(fg, str) else None
    except ValueError:
        fecha = None
    if fecha is None or fecha.tzinfo is None:
        f["fecha_grabacion"] = FALTA
        r.bloqueantes.append(f"fecha_grabacion ilegible o sin zona horaria: {fg!r}")
    elif fecha > ahora:
        f["fecha_grabacion"] = FALTA
        r.bloqueantes.append(f"fecha_grabacion futura: {fg}")
    else:
        f["fecha_grabacion"] = fecha.isoformat()

    # Parcela: SIGPAC si lo hay; si no, alias o nombre del socio. 0 → falta, >1 → opciones.
    # Identifica: el recinto SIGPAC completo, o un alias/nombre. El municipio solo, nunca.
    sigpac = {k: datos.get(k) for k in ("municipio", "poligono", "parcela", "recinto") if datos.get(k) not in (None, "")}
    completo = all(k in sigpac for k in ("poligono", "parcela", "recinto"))
    texto = None if completo else (datos.get("texto_parcela") or datos.get("nombre_socio"))
    try:
        candidatos = buscar_parcela(catalogo, texto=texto, **sigpac) if (completo or texto) else []
    except ValueError as e:
        candidatos = []
        r.problemas.append(f"parcela: datos SIGPAC ilegibles ({e})")
    if len(candidatos) == 1:
        p = candidatos[0]
        for k in _DEL_CATALOGO:
            f[k] = getattr(p, k)
    else:
        for k in _DEL_CATALOGO:
            f[k] = FALTA
        if candidatos:
            r.opciones["parcela"] = [p.socio_id for p in candidatos]
            r.bloqueantes.append(f"parcela ambigua: {len(candidatos)} coincidencias, hay que elegir")
        else:
            r.bloqueantes.append("parcela no identificada en el catálogo: hay que decirla")

    # Tiempo empleado (anexo V 12)
    t = _entero_estricto(datos.get("tiempo_min"))
    f["tiempo_min"] = t if t is not None and t >= 0 else FALTA
    f["requiere_firma"] = bool(datos.get("requiere_firma", False))

    # Capturas y días de exposición
    raw = datos.get("capturas")
    if raw is None:
        f["capturas"] = FALTA
    else:
        c = _entero_estricto(raw)
        if c is None or not 0 <= c <= cfg.max_capturas:
            f["capturas"] = FALTA
            r.bloqueantes.append(f"capturas imposibles: {raw!r} (0..{cfg.max_capturas})")
        else:
            f["capturas"] = c
    d = _entero_estricto(datos.get("dias_exposicion"))
    if d is None or d < 1:
        f["dias_exposicion"] = FALTA
        if f["capturas"] is not FALTA:
            r.problemas.append("dias_exposicion: falta; el conteo no se usará en el semáforo")
        elif datos.get("dias_exposicion") is not None:
            r.problemas.append(f"dias_exposicion inválido: {datos.get('dias_exposicion')!r}")
    else:
        f["dias_exposicion"] = d
    if f["dias_exposicion"] is FALTA and not any("dias_exposicion" in p for p in r.problemas):
        r.problemas.append("dias_exposicion: falta")

    r.problemas.extend(r.bloqueantes)
    f["faltan"] = [k for k, v in f.items() if v is FALTA]
    return r
