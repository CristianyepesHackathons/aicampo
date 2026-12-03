#!/usr/bin/env bash
# Demo completa de aicampo con un solo comando. No necesita claves ni internet tras la primera instalación.
# Usa Python ≥ 3.12 si lo hay; si no, Docker. Forzar Docker: FORZAR_DOCKER=1 ./demo.sh
# Uso: ./demo.sh [carpeta_salida]        (por defecto: demo_salida)   ·   PAUSA=2 ./demo.sh  (para presentar)
set -euo pipefail
cd "$(dirname "$0")"
SALIDA="${1:-demo_salida}"
mkdir -p "$SALIDA"
SALIDA_ABS="$(cd "$SALIDA" && pwd)"
PAUSA="${PAUSA:-0}"

python_valido() {
  command -v "$1" >/dev/null 2>&1 && "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' 2>/dev/null
}

con_python() {
  local py="$1"
  local vbin="mvp/.venv/bin"
  [ -d mvp/.venv/Scripts ] && vbin="mvp/.venv/Scripts"   # Windows (Git Bash)
  if [ ! -x "$vbin/diario-demo" ] && [ ! -x "$vbin/diario-demo.exe" ]; then
    echo "▶ Primera vez: instalando en mvp/.venv con $py ($("$py" --version 2>&1))…"
    "$py" -m venv mvp/.venv
    [ -d mvp/.venv/Scripts ] && vbin="mvp/.venv/Scripts"
    "$vbin/python" -m pip install -q --upgrade pip
    "$vbin/python" -m pip install -q -e mvp
  fi
  "$vbin/diario-demo" --salida "$SALIDA_ABS" --pausa "$PAUSA"
}

con_docker() {
  command -v docker >/dev/null 2>&1 || { echo "✖ No hay Python ≥ 3.12 ni Docker. Instala uno de los dos (README §1)."; exit 1; }
  docker info >/dev/null 2>&1 || { echo "✖ Docker está instalado pero no arrancado. Abre Docker Desktop (o 'colima start') y repite."; exit 1; }
  echo "▶ Construyendo la imagen (la primera vez tarda ~1 min)…"
  docker build -q -t aicampo-diario mvp >/dev/null
  # --user: los archivos de la demo quedan a tu nombre, no al del usuario del contenedor
  docker run --rm --user "$(id -u):$(id -g)" -v "$SALIDA_ABS:/salida" aicampo-diario \
    diario-demo --salida /salida --pausa "$PAUSA"
}

if [ "${FORZAR_DOCKER:-0}" = "1" ]; then
  con_docker
else
  PY=""
  for c in python3.13 python3.12 python3 python; do if python_valido "$c"; then PY="$c"; break; fi; done
  if [ -n "$PY" ]; then con_python "$PY"; else echo "▶ No hay Python ≥ 3.12: uso Docker."; con_docker; fi
fi

echo
echo "✅ Demo terminada. Resultados en: $SALIDA_ABS"
echo "   Abre el panel:  $SALIDA_ABS/panel.html"
echo "   (macOS: open \"$SALIDA_ABS/panel.html\" · Linux: xdg-open … · Windows: start …)"
