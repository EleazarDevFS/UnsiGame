"""Constantes globales y configuración segura de UnsiGame."""
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
SPRITES_DIR = ASSETS_DIR / "sprites"
SCORES_FILE = BASE_DIR / "scores.json"
PROGRESS_FILE = DATA_DIR / "progress.json"
PROFESORES_FILE = DATA_DIR / "profesores.json"

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "UnsiGame"
SUBTITLE = "Sobrevive el Semestre"
VERSION = "1.0"

COLORS = {
    "fondo": (18, 22, 38),
    "fondo2": (28, 34, 58),
    "panel": (32, 39, 68),
    "panel_claro": (48, 58, 92),
    "texto": (242, 244, 255),
    "texto_dim": (170, 180, 215),
    "acento": (255, 209, 102),
    "acento2": (118, 222, 204),
    "peligro": (255, 92, 112),
    "curacion": (126, 232, 155),
    "sombra": (8, 10, 20),
    "blanco": (255, 255, 255),
}

CAREER_COLORS = {
    "administracion_publica": (90, 145, 255),
    "ciencias_biomedicas": (118, 222, 204),
    "ciencias_empresariales": (255, 209, 102),
    "enfermeria": (255, 137, 174),
    "gobierno_desarrollo_municipal": (174, 132, 255),
    "informatica": (105, 235, 110),
    "medicina": (245, 245, 255),
    "nutricion": (255, 156, 99),
    "odontologia": (153, 226, 255),
}

SECRET_COLORS = {
    "maestria_administracion_universitaria": (255, 193, 86),
    "maestria_gobierno_electronico": (115, 154, 255),
    "maestria_planeacion_estrategica_municipal": (202, 125, 255),
    "maestria_salud_publica": (105, 232, 179),
    "doctorado_gobierno_electronico": (255, 238, 128),
    "doctorado_ciencias_biomedicas": (120, 255, 210),
    "doctorado_salud_publica": (255, 170, 140),
}

# Configuración por defecto. Los valores de jefes y aliados también se entregan
# en data/profesores.json; si el archivo falta o está dañado se usan estos.
DEFAULT_PROFESORES: dict[str, list[dict[str, Any]]] = {
    "jefes": [
        {
            "id": "pvalor",
            "nombre": "Dr. P-Valor",
            "apodo_personalizado": "",
            "frase": "Esto es significativo... para reprobarte.",
            "color": "#7ED6A5",
            "vida": 430,
            "ataques": ["gauss", "desviacion", "tabla"],
            "velocidad": 62,
            "ataque_velocidad": 1.55,
            "fases": 3,
            "valor": 500,
        },
        {
            "id": "segfault",
            "nombre": "Maestro Segfault",
            "apodo_personalizado": "",
            "frase": "Compila a la primera, si puedes.",
            "color": "#7AA2FF",
            "vida": 470,
            "ataques": ["bugs", "punteros_nulos", "ciclos_infinitos"],
            "velocidad": 82,
            "ataque_velocidad": 1.75,
            "fases": 3,
            "valor": 550,
        },
        {
            "id": "formula",
            "nombre": "Prof. Fórmula",
            "apodo_personalizado": "",
            "frase": "Y esto va en el examen.",
            "color": "#FFD166",
            "vida": 520,
            "ataques": ["formulas_espiral", "examen_sorpresa"],
            "velocidad": 58,
            "ataque_velocidad": 1.45,
            "fases": 3,
            "valor": 600,
        },
        {
            "id": "burocracia",
            "nombre": "Directora Burocracia",
            "apodo_personalizado": "",
            "frase": "Falta una copia de su copia.",
            "color": "#C9A0FF",
            "vida": 560,
            "ataques": ["formatos", "sellos", "filas"],
            "velocidad": 54,
            "ataque_velocidad": 1.65,
            "fases": 2,
            "valor": 650,
        },
        {
            "id": "sinodal",
            "nombre": "El Sinodal Implacable",
            "apodo_personalizado": "",
            "frase": "Ya revisé todo. Suspendido.",
            "color": "#FF8FAB",
            "vida": 1100,
            "ataques": [
                "gauss",
                "desviacion",
                "tabla",
                "bugs",
                "punteros_nulos",
                "ciclos_infinitos",
                "formulas_espiral",
                "examen_sorpresa",
                "formatos",
                "sellos",
                "filas",
            ],
            "velocidad": 72,
            "ataque_velocidad": 1.25,
            "fases": 3,
            "valor": 1200,
        },
    ],
    "aliados": [
        {
            "id": "buena_onda",
            "nombre": "Profe Buena Onda",
            "apodo_personalizado": "",
            "frase": "¡Ánimo! Hoy también se aprende.",
            "color": "#FFD166",
            "efecto": "invulnerable",
            "duracion": 5,
            "valor": 1,
        },
        {
            "id": "cafe",
            "nombre": "Profe Café",
            "apodo_personalizado": "",
            "frase": "Café servido; pégale con energía.",
            "color": "#C58A4B",
            "efecto": "curacion_velocidad",
            "duracion": 6,
            "valor": 1,
        },
        {
            "id": "querida",
            "nombre": "Maestra Querida",
            "apodo_personalizado": "",
            "frase": "¡Eres capaz! Un respiro y sigue.",
            "color": "#FF8FAB",
            "efecto": "curacion_total",
            "duracion": 0,
            "valor": 1,
        },
        {
            "id": "chispa",
            "nombre": "Maestra Chispa",
            "apodo_personalizado": "",
            "frase": "¡Chispa! Tu poder se duplica.",
            "color": "#FF9C63",
            "efecto": "doble_dano",
            "duracion": 10,
            "valor": 10,
        },
        {
            "id": "asesor",
            "nombre": "Asesor de Tesis",
            "apodo_personalizado": "",
            "frase": "Un escudo mientras pulimos tu avance.",
            "color": "#76DECC",
            "efecto": "escudo",
            "duracion": 8,
            "valor": 1,
        },
    ],
}

CONSEJOS_SEMESTRE = [
    "Nunca confíes en 'es fácil, solo es un parcial'.",
    "Guarda una copia antes de que el proyector falle.",
    "Leer la convocatoria también es un power-up.",
    "Un café no reemplaza dormir, pero ayuda al sprint final.",
    "Revisa fechas límite antes de confiar en la memoria.",
    "Preguntar en clase no quita puntos; salvarte sí.",
    "Un bug pequeño hoy evita una crisis mañana.",
    "Lee el enunciado completo antes de atacar.",
    "Si algo parece fácil, revisa las condiciones del problema.",
    "Celebra cada oleada superada; el semestre también se corta.",
    "Mantén respaldos, calma y una calculadora de repuesto.",
    "La tarea de última hora llega; tú ya tienes un plan.",
]

TIPS = CONSEJOS_SEMESTRE

KONAMI_SEQUENCE = [
    "up",
    "up",
    "down",
    "down",
    "left",
    "right",
    "left",
    "right",
    "b",
    "a",
]

SECRET_CAREERS_NOTE = (
    "Para usar apodos de personas reales, pide permiso a cada persona "
    "antes de escribirlos aquí. Mantén siempre un tono afectuoso y evita "
    "apodos sobre el físico."
)


def safe_color(value: Any, default: tuple[int, int, int]) -> tuple[int, int, int]:
    """Convierte #RRGGBB o listas RGB a color; nunca propaga errores."""
    try:
        if isinstance(value, str):
            raw = value.strip().lstrip("#")
            if len(raw) == 3:
                raw = "".join(ch * 2 for ch in raw)
            if len(raw) != 6:
                return default
            r = int(raw[0:2], 16)
            g = int(raw[2:4], 16)
            b = int(raw[4:6], 16)
        elif isinstance(value, (list, tuple)) and len(value) >= 3:
            r, g, b = (int(value[0]), int(value[1]), int(value[2]))
        else:
            return default
        return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
    except (ValueError, TypeError, OverflowError):
        return default


def safe_float(value: Any, default: float, minimum: float | None = None, maximum: float | None = None) -> float:
    try:
        number = float(value)
    except (ValueError, TypeError, OverflowError):
        number = default
    if minimum is not None:
        number = max(minimum, number)
    if maximum is not None:
        number = min(maximum, number)
    return number


def safe_int(value: Any, default: int, minimum: int | None = None, maximum: int | None = None) -> int:
    try:
        number = int(value)
    except (ValueError, TypeError, OverflowError):
        number = default
    if minimum is not None:
        number = max(minimum, number)
    if maximum is not None:
        number = min(maximum, number)
    return number


def _merge_by_id(defaults: list[dict[str, Any]], incoming: Any) -> list[dict[str, Any]]:
    """Mezcla listas por id conservando valores por defecto ausentes."""
    merged = {item["id"]: deepcopy(item) for item in defaults}
    if isinstance(incoming, list):
        for item in incoming:
            if not isinstance(item, dict):
                continue
            item_id = str(item.get("id", "")).strip()
            if not item_id:
                continue
            if item_id in merged:
                merged[item_id].update(item)
            else:
                merged[item_id] = item
    return list(merged.values())


def load_profesores(path: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    """Carga profesores.json. Un JSON ausente, vacío o dañado no rompe el juego."""
    source = path or PROFESORES_FILE
    result = deepcopy(DEFAULT_PROFESORES)
    try:
        with source.open("r", encoding="utf-8") as file:
            raw = json.load(file)
        if not isinstance(raw, dict):
            return result
        result["jefes"] = _merge_by_id(DEFAULT_PROFESORES["jefes"], raw.get("jefes", []))
        result["aliados"] = _merge_by_id(DEFAULT_PROFESORES["aliados"], raw.get("aliados", []))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError, ValueError, TypeError):
        return deepcopy(DEFAULT_PROFESORES)
    return result


def read_json(path: Path, default: Any) -> Any:
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError, ValueError, TypeError):
        return deepcopy(default)


def write_json(path: Path, payload: Any) -> None:
    """Escritura atómica pequeña, con fallos silenciosos para modo kermés."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        with temporary.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
        temporary.replace(path)
    except OSError:
        pass


def display_name(entry: dict[str, Any]) -> str:
    """Aplica apodo_personalizado sin obligar a cambiar el nombre ficticio."""
    custom = str(entry.get("apodo_personalizado", "") or "").strip()
    return custom or str(entry.get("nombre", "Sin nombre") or "Sin nombre").strip() or "Sin nombre"
