#!/usr/bin/env bash
# Demo de la historia de Juan (PDF, sección 5) con datos SINTÉTICOS y sin llamar a la API (--salida-ia).
# Uso: bash ejemplo/demo_juan.sh   (desde mvp/, con el entorno instalado)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=$(mktemp -d)
BIN=$([ -x .venv/bin/diario ] && echo .venv/bin/diario || echo diario)  # local: .venv; CI: instalado en el PATH
D=("$BIN" --db "$OUT/demo.sqlite" --tecnico T1 --catalogo ejemplo/catalogo.csv --config ejemplo/config.toml)
echo "== Miércoles: llega el audio del técnico (ya extraído por la IA) =="
"${D[@]}" procesar --mensaje-id wamid.demo1 --fecha-grabacion 2026-10-07T09:30:00+02:00 --salida-ia ejemplo/ia_juan.json --ahora 2026-10-07T11:00:00+02:00
echo "== El técnico confirma la ficha =="
"${D[@]}" confirmar --ficha 1
echo "== Semáforo por finca (zona AMARILLO del lunes + conteo + 24 °C) =="
"${D[@]}" semaforo --zonas ejemplo/zonas.csv --temp 24 --hoy 2026-10-07
echo "== Aviso a Juan: crear → aprobar → enviar =="
SALIDA=$("${D[@]}" aviso crear --socio S1 --texto "Juan, tu técnico Ana dice: revisa tus olivos de la parcela 12 esta semana. Te llama mañana." --ahora 2026-10-07T12:00:00+02:00)
echo "$SALIDA"
HASH=$(echo "$SALIDA" | sed -n 's/.*hash=\([0-9a-f]*\).*/\1/p')
"${D[@]}" aviso enviar --id 1 --ahora 2026-10-07T12:01:00+02:00 || echo "   (bloqueado sin aprobación, como debe)"
"${D[@]}" aviso aprobar --id 1 --hash "$HASH" --ahora 2026-10-07T12:01:00+02:00
"${D[@]}" aviso enviar --id 1 --ahora 2026-10-07T12:02:00+02:00
echo "== Borrador de la memoria anual (anexo VII) =="
"${D[@]}" memoria --anio 2026 --salida "$OUT/memoria_2026.xlsx" --hoy 2026-12-01
echo "== Exportar libro de visitas y CSV para RIFEX =="
"${D[@]}" exportar --libro "$OUT/libro_visitas.xlsx" --rifex "$OUT/rifex.csv"
