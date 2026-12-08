#!/usr/bin/env bash
# UnsiGame: instalación por primera vez (Linux / macOS).
set -euo pipefail

# Siempre trabaja en la carpeta donde vive este script.
ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON="${PYTHON:-python3}"
VENV_DIR="${VENV_DIR:-.venv}"
LOCAL_DEPS_DIR="${LOCAL_DEPS_DIR:-.deps}"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "ERROR: no se encontró '$PYTHON'. Instala Python 3.10 o superior." >&2
    exit 1
fi

echo "UnsiGame · instalación por primera vez"
echo "Carpeta: $ROOT_DIR"

if [[ -x "$VENV_DIR/bin/python" ]]; then
    # Reutiliza un entorno virtual existente.
    echo "Reutilizando entorno virtual: $VENV_DIR"
    # shellcheck disable=SC1091
    source "$VENV_DIR/bin/activate"
    python -m pip install -r requirements.txt
elif "$PYTHON" -m venv "$VENV_DIR"; then
    echo "Entorno virtual creado: $VENV_DIR"
    # shellcheck disable=SC1091
    source "$VENV_DIR/bin/activate"
    python -m pip install -r requirements.txt
else
    # Algunas instalaciones de Ubuntu/Debian no incluyen ensurepip.
    # No usa sudo ni toca paquetes del sistema: instala solo en .deps.
    echo
    echo "No se pudo crear un entorno virtual."
    echo "Se intentará instalar 'pygame' en la carpeta local: $LOCAL_DEPS_DIR"
    echo "Si prefieres usar venv, instala el paquete python3-venv de tu sistema."
    echo

    mkdir -p "$LOCAL_DEPS_DIR"
    "$PYTHON" -m pip install --target "$LOCAL_DEPS_DIR" -r requirements.txt
fi

echo
echo "Instalación terminada."
echo "Para jugar, ejecuta:"
echo "  ./ejecutar.sh"
