"""Semáforo por parcela: reglas deterministas y explicables (SPEC §6).

El código no trae umbrales agronómicos: todos vienen de ConfigSemaforo, que fija el técnico.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from .modelo import Nivel, Parcela, normalizar


@dataclass(frozen=True)
class ConfigSemaforo:
    umbral_amarillo: float  # capturas por trampa y día
    umbral_naranja: float
    umbral_rojo: float
    temp_fav_min: float  # temperatura media favorable a la plaga (°C), límites incluidos
    temp_fav_max: float
    max_edad_zona_dias: int
    max_edad_conteo_dias: int
    nivel_aviso: Nivel

    def __post_init__(self):
        if not (0 <= self.umbral_amarillo < self.umbral_naranja < self.umbral_rojo):
            raise ValueError("config semáforo: los umbrales deben cumplir 0 <= amarillo < naranja < rojo, "
                             f"recibido {self.umbral_amarillo}, {self.umbral_naranja}, {self.umbral_rojo}")
        if self.temp_fav_min > self.temp_fav_max:
            raise ValueError(f"config semáforo: temp_fav_min ({self.temp_fav_min}) > temp_fav_max ({self.temp_fav_max})")
        if self.max_edad_zona_dias < 0 or self.max_edad_conteo_dias < 0:
            raise ValueError("config semáforo: las edades máximas no pueden ser negativas")


@dataclass(frozen=True)
class Zona:
    """Nivel de la zona apuntado a mano desde el visor/boletín de RIFEX (SPEC §5.3)."""
    municipio: str
    fecha: date
    nivel: Nivel


@dataclass(frozen=True)
class Conteo:
    parcela: tuple  # Parcela.clave
    fecha: date  # fecha de GRABACIÓN del audio, no de recepción
    capturas: int
    dias_exposicion: int | None
    confirmada: bool


@dataclass
class ResultadoSemaforo:
    nivel: Nivel | None  # None = SIN_DATOS
    motivos: list[str] = field(default_factory=list)

    @property
    def sin_datos(self) -> bool:
        return self.nivel is None

    def requiere_aviso(self, config: ConfigSemaforo) -> bool:
        return self.nivel is not None and self.nivel >= config.nivel_aviso


def _vigente(fecha: date, hoy: date, max_dias: int) -> bool:
    """Ni futura ni más antigua que max_dias (límite incluido)."""
    return 0 <= (hoy - fecha).days <= max_dias


def _nivel_por_tasa(tasa: float, cfg: ConfigSemaforo) -> Nivel:
    if tasa >= cfg.umbral_rojo:
        return Nivel.ROJO
    if tasa >= cfg.umbral_naranja:
        return Nivel.NARANJA
    if tasa >= cfg.umbral_amarillo:
        return Nivel.AMARILLO
    return Nivel.VERDE


def calcular_nivel(parcela: Parcela, *, zonas: list[Zona], conteos: list[Conteo], temp_media: float | None,
                   config: ConfigSemaforo, hoy: date) -> ResultadoSemaforo:
    motivos: list[str] = []
    presentes: list[Nivel] = []

    # R1 Zona: la más reciente del municipio, si está vigente.
    mun = normalizar(parcela.municipio)
    zonas_validas = [z for z in zonas if normalizar(z.municipio) == mun and _vigente(z.fecha, hoy, config.max_edad_zona_dias)]
    if zonas_validas:
        z = max(zonas_validas, key=lambda z: z.fecha)
        presentes.append(z.nivel)
        motivos.append(f"zona {z.nivel.name} ({z.fecha.isoformat()})")
    else:
        motivos.append("zona: sin datos vigentes")

    # R2 Conteo: el más reciente confirmado de ESTA parcela, si está vigente y tiene días de exposición.
    propios = [c for c in conteos if c.parcela == parcela.clave and c.confirmada
               and _vigente(c.fecha, hoy, config.max_edad_conteo_dias)]
    if propios:
        c = max(propios, key=lambda c: c.fecha)
        if c.dias_exposicion and c.dias_exposicion > 0:
            tasa = c.capturas / c.dias_exposicion
            nivel = _nivel_por_tasa(tasa, config)
            presentes.append(nivel)
            motivos.append(f"{tasa:.2f} capturas/trampa/día ({c.fecha.isoformat()}) → {nivel.name}")
        else:
            motivos.append(f"conteo del {c.fecha.isoformat()} sin días de exposición: no se usa")
    else:
        motivos.append("conteo: sin datos vigentes")

    # R3 Base.
    if not presentes:
        return ResultadoSemaforo(nivel=None, motivos=motivos)
    base = max(presentes)

    # R4 Clima: sube un nivel si es favorable (nunca por encima de ROJO).
    if temp_media is None:
        motivos.append("clima: sin datos")
    elif config.temp_fav_min <= temp_media <= config.temp_fav_max:
        if base < Nivel.ROJO:
            base = Nivel(base + 1)
        motivos.append(f"clima favorable ({temp_media:.1f} °C) +1")
    else:
        motivos.append(f"clima no favorable ({temp_media:.1f} °C)")

    return ResultadoSemaforo(nivel=base, motivos=motivos)


def conteos_desde_fichas(fichas: list[dict]) -> list[Conteo]:
    """Fichas del almacén → conteos para el semáforo. Las que no tienen capturas no son conteos."""
    conteos = []
    for f in fichas:
        if f.get("capturas") is None or not f.get("fecha_grabacion") or f.get("municipio") is None:
            continue
        conteos.append(Conteo(
            parcela=(normalizar(f["municipio"]), f["poligono"], f["parcela"], f["recinto"]),
            fecha=datetime.fromisoformat(f["fecha_grabacion"]).date(),
            capturas=f["capturas"], dias_exposicion=f.get("dias_exposicion"),
            confirmada=f.get("estado") == "confirmada"))
    return conteos
