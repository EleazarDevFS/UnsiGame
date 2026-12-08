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
    echo "Entorno virtual encontrado: $VENV_DIR"
    VENV_CREATED=0
elif "$PYTHON" -m venv "$VENV_DIR"; then
    echo "Entorno virtual creado: $VENV_DIR"
    VENV_CREATED=1
elif [[ -x "$VENV_DIR/bin/python" ]]; then
    # `python -m venv` devuelve error si ensurepip falla, pero puede haber creado el venv.
    echo "Entorno virtual creado sin pip interno: $VENV_DIR"
    VENV_CREATED=1
else
    VENV_CREATED=-1
fi

if [[ "$VENV_CREATED" -ge 0 ]]; then
    VENV_PYTHON="$VENV_DIR/bin/python"
    echo "Instalando dependencias en: $VENV_DIR"

    if "$VENV_PYTHON" -m pip --version >/dev/null 2>&1; then
        "$VENV_PYTHON" -m pip install -r requirements.txt
    elif "$VENV_PYTHON" -m ensurepip --upgrade && "$VENV_PYTHON" -m pip --version >/dev/null 2>&1; then
        "$VENV_PYTHON" -m pip install -r requirements.txt
    elif "$PYTHON" -m pip --version >/dev/null 2>&1; then
        # Debian/Ubuntu sin python3-venv: pip externo instala *dentro* del venv.
        echo "Usando pip externo con --python para poblar el entorno virtual."
        "$PYTHON" -m pip --python "$VENV_PYTHON" install -r requirements.txt
    else
        # Sin venv pip ni pip externo, conservar respaldo local sin usar sudo.
        echo
        echo "No se pudo instalar pip en el entorno virtual."
        echo "Se intentará instalar las dependencias en la carpeta local: $LOCAL_DEPS_DIR"
        echo

        mkdir -p "$LOCAL_DEPS_DIR"
        "$PYTHON" -m pip install --target "$LOCAL_DEPS_DIR" -r requirements.txt
    fi
else
    # Algunas instalaciones de Ubuntu/Debian no incluyen venv.
    # No usa sudo ni toca paquetes del sistema: instala solo en .deps.
    echo
    echo "No se pudo crear un entorno virtual."
    echo "Se intentará instalar las dependencias en la carpeta local: $LOCAL_DEPS_DIR"
    echo "Si prefieres usar venv, instala el paquete python3-venv de tu sistema."
    echo

    mkdir -p "$LOCAL_DEPS_DIR"
    "$PYTHON" -m pip install --target "$LOCAL_DEPS_DIR" -r requirements.txt
fi

echo
echo "Instalación terminada."
echo "Para jugar, ejecuta:"
echo "  ./ejecutar.sh"
