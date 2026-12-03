"""T9: mide la extracción contra fichas corregidas por el técnico (criterio A2 de SPEC §2).

Entrada: casos.jsonl  → {"id", "transcripcion", "esperado": {"fichas": [...]}}  (corregidas por el técnico)
         salidas.jsonl → {"id", "fichas": [...]}  (lo que produjo la IA), o se generan llamando a la API.
Métricas:
  - % de campos erróneos (A2: ≤ 10 %)
  - inventados: el técnico dejó null y la IA puso un valor. Cualquier inventado suspende.
Salida: 0 = cumple, 1 = no cumple, 2 = error de entrada.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass, field

from .extraccion import _CAMPOS
from .modelo import normalizar


@dataclass
class Informe:
    campos_totales: int = 0
    campos_erroneos: int = 0
    inventados: int = 0
    errores_por_campo: Counter = field(default_factory=Counter)

    @property
    def porcentaje(self) -> float:
        return 100 * self.campos_erroneos / self.campos_totales if self.campos_totales else 0.0

    @property
    def cumple_a2(self) -> bool:
        return self.campos_totales > 0 and self.inventados == 0 and self.campos_erroneos * 10 <= self.campos_totales


def _igual(a, b) -> bool:
    if isinstance(a, str) and isinstance(b, str):
        return normalizar(a) == normalizar(b)
    return a == b


def comparar(esperadas: list[list[dict]], obtenidas: list[list[dict]]) -> Informe:
    """Compara caso a caso y ficha a ficha (por orden). Fichas que faltan o sobran cuentan todos sus campos."""
    inf = Informe()
    for esp, obt in zip(esperadas, obtenidas, strict=True):
        for i in range(max(len(esp), len(obt))):
            e = esp[i] if i < len(esp) else None
            o = obt[i] if i < len(obt) else None
            for k in _CAMPOS:
                inf.campos_totales += 1
                if e is None or o is None:
                    inf.campos_erroneos += 1
                    inf.errores_por_campo[k] += 1
                    continue
                if not _igual(e.get(k), o.get(k)):
                    inf.campos_erroneos += 1
                    inf.errores_por_campo[k] += 1
                    if e.get(k) is None and o.get(k) is not None:
                        inf.inventados += 1
    return inf


def _leer_jsonl(ruta: str) -> list[dict]:
    with open(ruta, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="diario-evaluar", description=__doc__.splitlines()[0])
    p.add_argument("casos")
    p.add_argument("--salidas", help="salidas ya generadas; sin esto se llama a la API (cuesta dinero)")
    p.add_argument("--modelo")
    args = p.parse_args(argv)

    casos = _leer_jsonl(args.casos)
    if args.salidas:
        salidas = {s["id"]: s["fichas"] for s in _leer_jsonl(args.salidas)}
    else:
        import anthropic
        from .extraccion import extraer_fichas, modelo_configurado
        cliente, modelo = anthropic.Anthropic(), args.modelo or modelo_configurado()
        salidas = {c["id"]: extraer_fichas(c["transcripcion"], cliente=cliente, modelo=modelo,
                                           fecha_grabacion="1970-01-01T00:00:00+00:00") for c in casos}
    sin_salida = [c["id"] for c in casos if c["id"] not in salidas]
    if sin_salida:
        print(f"error: casos sin salida de la IA: {', '.join(sin_salida)}", file=sys.stderr)
        return 2

    inf = comparar([c["esperado"]["fichas"] for c in casos], [salidas[c["id"]] for c in casos])
    print(f"casos: {len(casos)} · campos: {inf.campos_totales} · erróneos: {inf.campos_erroneos} "
          f"({inf.porcentaje:.1f} %) · inventados: {inf.inventados}")
    for k, n in inf.errores_por_campo.most_common():
        print(f"  {k}: {n}")
    print("A2: CUMPLE" if inf.cumple_a2 else "A2: NO CUMPLE (umbral 10 % y 0 inventados)")
    return 0 if inf.cumple_a2 else 1


if __name__ == "__main__":
    sys.exit(main())
