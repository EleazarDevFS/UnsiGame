#!/usr/bin/env bash
# UnsiGame: ejecutar el juego.
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON="${PYTHON:-python3}"
VENV_DIR="${VENV_DIR:-.venv}"
LOCAL_DEPS_DIR="${LOCAL_DEPS_DIR:-.deps}"

# Prioridad: entorno virtual; luego dependencias locales; luego paquetes globales.
if [[ -x "$VENV_DIR/bin/python" ]] && "$VENV_DIR/bin/python" -c 'import pygame, PIL' >/dev/null 2>&1; then
    exec "$VENV_DIR/bin/python" "$ROOT_DIR/main.py" "$@"
fi

if [[ -d "$LOCAL_DEPS_DIR" ]]; then
    if [[ -n "${PYTHONPATH:-}" ]]; then
        export PYTHONPATH="$ROOT_DIR/$LOCAL_DEPS_DIR:$PYTHONPATH"
    else
        export PYTHONPATH="$ROOT_DIR/$LOCAL_DEPS_DIR"
    fi
fi

if ! "$PYTHON" -c 'import pygame, PIL' >/dev/null 2>&1; then
    echo "ERROR: pygame o Pillow no están instalados." >&2
    echo "Ejecuta primero: ./instalar.sh" >&2
    exit 1
fi

exec "$PYTHON" "$ROOT_DIR/main.py" "$@"
