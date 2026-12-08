"""Ranking Top 10 persistente en scores.json, robusto ante JSON dañado."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import SCORES_FILE, read_json, write_json

MAX_SCORES = 10
MAX_NAME_LENGTH = 32
MAX_CAREER_LENGTH = 60


def normalize_name(value: str) -> str:
    """Nombre libre, compacto y seguro para renderizar; no limita a iniciales."""
    text = " ".join(str(value or "").replace("\r", " ").replace("\n", " ").split()).strip()
    return (text or "Jugador")[:MAX_NAME_LENGTH]


def normalize_initials(value: str) -> str:
    """Compatibilidad con llamadas antiguas; ya no trunca a tres iniciales."""
    return normalize_name(value)


def sanitize_entry(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    try:
        score = max(0, int(item.get("score", item.get("puntos", 0)) or 0))
        wave = max(1, int(item.get("wave", item.get("oleada", 1)) or 1))
    except (ValueError, TypeError, OverflowError):
        score = 0
        wave = 1
    name = normalize_name(str(item.get("name", item.get("iniciales", item.get("nombre", "Jugador"))) or "Jugador"))
    career = str(item.get("career", item.get("carrera", "")) or "").strip()[:MAX_CAREER_LENGTH]
    return {
        "name": name,
        "score": score,
        "wave": wave,
        "career": career,
        "two_player": bool(item.get("two_player", item.get("dos_jugadores", False))),
        "won": bool(item.get("won", item.get("ganado", False))),
        "achievement": bool(item.get("achievement", item.get("aprobado_extraordinario", False))),
    }


def load_scores(path: Path | None = None) -> list[dict[str, Any]]:
    source = path or SCORES_FILE
    raw = read_json(source, [])
    if isinstance(raw, dict):
        raw = raw.get("scores", raw.get("ranking", []))
    if not isinstance(raw, list):
        return []
    entries = [entry for item in raw if (entry := sanitize_entry(item)) is not None]
    entries.sort(key=lambda entry: (entry["score"], entry["wave"]), reverse=True)
    return entries[:MAX_SCORES]


def save_scores(entries: list[dict[str, Any]], path: Path | None = None) -> None:
    destination = path or SCORES_FILE
    clean = [entry for item in entries if (entry := sanitize_entry(item)) is not None]
    clean.sort(key=lambda entry: (entry["score"], entry["wave"]), reverse=True)
    write_json(destination, clean[:MAX_SCORES])


def add_score(
    name: str,
    score: int,
    wave: int,
    career: str = "",
    *,
    two_player: bool = False,
    won: bool = False,
    achievement: bool = False,
    path: Path | None = None,
) -> list[dict[str, Any]]:
    destination = path or SCORES_FILE
    entries = load_scores(destination)
    entry = sanitize_entry(
        {
            "name": normalize_name(name),
            "score": max(0, int(score)),
            "wave": max(1, int(wave)),
            "career": career,
            "two_player": two_player,
            "won": won,
            "achievement": achievement,
        }
    )
    if entry is not None:
        entries.append(entry)
    entries.sort(key=lambda item: (item["score"], item["wave"]), reverse=True)
    entries = entries[:MAX_SCORES]
    save_scores(entries, destination)
    return entries


def load_progress() -> dict[str, Any]:
    from .config import PROGRESS_FILE

    defaults = {
        "max_wave_reached": 1,
        "secrets_unlocked": False,
        "konami_unlocked": False,
        "achievements": [],
    }
    raw = read_json(PROGRESS_FILE, defaults)
    if not isinstance(raw, dict):
        return defaults
    result = defaults | raw
    try:
        result["max_wave_reached"] = max(1, int(result.get("max_wave_reached", 1)))
    except (ValueError, TypeError, OverflowError):
        result["max_wave_reached"] = 1
    result["secrets_unlocked"] = bool(result.get("secrets_unlocked", False)) or result["max_wave_reached"] >= 10
    result["konami_unlocked"] = bool(result.get("konami_unlocked", False))
    achievements = result.get("achievements", [])
    result["achievements"] = list(achievements) if isinstance(achievements, list) else []
    return result


def save_progress(progress: dict[str, Any]) -> None:
    from .config import PROGRESS_FILE

    clean = dict(progress)
    if int(clean.get("max_wave_reached", 1) or 1) >= 10:
        clean["secrets_unlocked"] = True
    write_json(PROGRESS_FILE, clean)


def secrets_unlocked() -> bool:
    progress = load_progress()
    return bool(progress.get("secrets_unlocked") or progress.get("konami_unlocked") or progress.get("max_wave_reached", 1) >= 10)


def update_wave_progress(wave: int) -> None:
    progress = load_progress()
    progress["max_wave_reached"] = max(int(progress.get("max_wave_reached", 1) or 1), max(1, int(wave)))
    if progress["max_wave_reached"] >= 10:
        progress["secrets_unlocked"] = True
    save_progress(progress)


def unlock_konami() -> None:
    progress = load_progress()
    progress["konami_unlocked"] = True
    progress["secrets_unlocked"] = True
    save_progress(progress)


def grant_achievement(achievement_id: str) -> None:
    progress = load_progress()
    achievements = set(progress.get("achievements", []))
    achievements.add(achievement_id)
    progress["achievements"] = sorted(achievements)
    save_progress(progress)


def achievement_earned(achievement_id: str) -> bool:
    return achievement_id in load_progress().get("achievements", [])
