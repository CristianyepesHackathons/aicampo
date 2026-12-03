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

vbin_de() { if [ -d mvp/.venv/Scripts ]; then echo mvp/.venv/Scripts; else echo mvp/.venv/bin; fi; }

ya_instalado() {
  local vbin; vbin="$(vbin_de)"
  [ -x "$vbin/diario-demo" ] || [ -x "$vbin/diario-demo.exe" ] || return 1
  "$vbin/python" -c 'import diario' >/dev/null 2>&1
}

instalar_con() {   # instala con el Python dado; si algo falla, limpia y devuelve error para probar otro
  local py="$1" vbin
  echo "▶ Instalando en mvp/.venv con $py ($("$py" --version 2>&1))…"
  rm -rf mvp/.venv
  if "$py" -m venv mvp/.venv >/dev/null 2>&1 \
     && vbin="$(vbin_de)" \
     && "$vbin/python" -c 'import encodings, ssl' >/dev/null 2>&1 \
     && "$vbin/python" -m pip install -q --upgrade pip >/dev/null 2>&1 \
     && "$vbin/python" -m pip install -q -e mvp; then
    return 0
  fi
  echo "  ⚠ $py no ha servido (instalación de Python dañada o sin red). Pruebo otra opción…"
  rm -rf mvp/.venv
  return 1
}

con_python() {
  local vbin
  if ! ya_instalado; then
    local ok=0
    for c in python3.13 python3.12 python3.14 python3 python; do
      if python_valido "$c" && instalar_con "$c"; then ok=1; break; fi
    done
    [ "$ok" = 1 ] || return 1
  fi
  vbin="$(vbin_de)"
  "$vbin/diario-demo" --salida "$SALIDA_ABS" --pausa "$PAUSA"
}

con_docker() {
  command -v docker >/dev/null 2>&1 || { echo "✖ No hay Python ≥ 3.12 ni Docker. Instala uno de los dos (README §1)."; exit 1; }
  docker info >/dev/null 2>&1 || { echo "✖ Docker está instalado pero no arrancado. Abre Docker Desktop (o 'colima start') y repite."; exit 1; }
  echo "▶ Construyendo la imagen (la primera vez tarda ~1 min)…"
  docker build -q -t aicampo-diario mvp >/dev/null
  # Se ejecuta dentro del contenedor y los resultados se copian fuera con `docker cp`: no depende de qué
  # carpetas comparta Docker con el anfitrión (Docker Desktop, Colima, Linux) ni de los permisos de usuario.
  CID="$(docker create aicampo-diario diario-demo --salida /tmp/salida --pausa "$PAUSA")"
  trap 'docker rm -f "$CID" >/dev/null 2>&1 || true' EXIT   # se borra siempre, también si algo falla
  docker start -a "$CID"
  docker cp "$CID:/tmp/salida/." "$SALIDA_ABS/"
}

if [ "${FORZAR_DOCKER:-0}" = "1" ]; then
  con_docker
else
  if ! con_python; then echo "▶ Sin un Python ≥ 3.12 que funcione: uso Docker."; con_docker; fi
fi

echo
echo "✅ Demo terminada. Resultados en: $SALIDA_ABS"
echo "   Abre el panel:  $SALIDA_ABS/panel.html"
echo "   (macOS: open \"$SALIDA_ABS/panel.html\" · Linux: xdg-open … · Windows: start …)"
