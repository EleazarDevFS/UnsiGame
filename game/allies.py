"""Aliados NPC aleatorios: profesores ficticios con ayudas breves."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any

import pygame

from .config import COLORS, display_name, load_profesores, safe_color, safe_float
from .effects import draw_text, shift_color

RNG = random.Random()

DEFAULT_DURATIONS = {
    "invulnerable": 5.0,
    "curacion_velocidad": 6.0,
    "curacion_total": 0.0,
    "doble_dano": 10.0,
    "escudo": 8.0,
}

EFFECT_ALIASES = {
    "invulnerabilidad": "invulnerable",
    "invulnerable": "invulnerable",
    "curacion": "curacion_velocidad",
    "curación": "curacion_velocidad",
    "velocidad": "curacion_velocidad",
    "curacion_velocidad": "curacion_velocidad",
    "curacion_total": "curacion_total",
    "curación_total": "curacion_total",
    "heal_full": "curacion_total",
    "doble_dano": "doble_dano",
    "doble_daño": "doble_dano",
    "dano_doble": "doble_dano",
    "daño_doble": "doble_dano",
    "escudo": "escudo",
    "shield": "escudo",
}


def load_allies() -> list[dict[str, Any]]:
    try:
        return list(load_profesores().get("aliados", []))
    except (TypeError, ValueError):
        return []


def shown_name(entry: dict[str, Any]) -> str:
    return display_name(entry)


def normalize_effect(effect: Any) -> str:
    key = str(effect or "").strip().lower().replace(" ", "_")
    return EFFECT_ALIASES.get(key, key or "invulnerable")


@dataclass
class Ally:
    config: dict[str, Any]
    pos: pygame.Vector2
    radius: float = 20.0
    life: float = 12.0
    max_life: float = 12.0
    phase: float = 0.0
    target_index: int = 0

    @property
    def name(self) -> str:
        return shown_name(self.config)

    @property
    def phrase(self) -> str:
        return str(self.config.get("frase", "") or "")

    @property
    def effect(self) -> str:
        return normalize_effect(self.config.get("efecto", "invulnerable"))

    @property
    def duration(self) -> float:
        default = DEFAULT_DURATIONS.get(self.effect, 5.0)
        return safe_float(self.config.get("duracion", default), default, 0.0, 60.0)

    @property
    def value(self) -> float:
        return safe_float(self.config.get("valor", 1), 1, 0.0)

    @property
    def color(self) -> tuple[int, int, int]:
        return safe_color(self.config.get("color"), COLORS["acento"])

    def display_name(self) -> str:
        return shown_name(self.config)

    def update(self, dt: float) -> bool:
        self.life -= dt
        self.phase += dt
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1] - math.sin(self.phase * 3) * 4)
        radius = int(self.radius)
        color = self.color
        glow = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, 55), (radius * 2, radius * 2), radius + 5)
        surface.blit(glow, (x - radius * 2, y - radius * 2))

        pygame.draw.circle(surface, COLORS["sombra"], (x + 2, y + 3), radius)
        pygame.draw.circle(surface, color, (x, y), radius)
        pygame.draw.circle(surface, shift_color(color, -45), (x, y), radius, 2)
        pygame.draw.rect(surface, shift_color(color, -35), pygame.Rect(x - 9, y + 5, 18, 12), border_radius=4)
        pygame.draw.rect(surface, shift_color(color, 30), pygame.Rect(x - 12, y - 4, 24, 4), border_radius=2)
        pygame.draw.circle(surface, shift_color(color, 35), (x, y - 5), 7)
        pygame.draw.line(surface, shift_color(color, -50), (x - 5, y + 15), (x - 5, y + 21), 1)
        pygame.draw.line(surface, shift_color(color, -50), (x + 5, y + 15), (x + 5, y + 21), 1)
        # Signo flotante por efecto, no por características personales.
        symbol = {"invulnerable": "+", "curacion_velocidad": "+", "curacion_total": "✓", "doble_dano": "×2", "escudo": "◇"}.get(self.effect, "!")
        draw_text(surface, symbol, (x + radius + 4, y - radius - 2), 14, color, bold=True)
        if self.life < 3:
            pygame.draw.circle(surface, COLORS["texto"], (x, y), radius + 3, 1)


def spawn_ally(bounds: pygame.Rect, rng: random.Random | None = None) -> Ally | None:
    chooser = rng or RNG
    configs = load_allies()
    if not configs:
        return None
    config = chooser.choice(configs)
    pos = pygame.Vector2(
        chooser.uniform(bounds.left + 80, bounds.right - 80),
        chooser.uniform(bounds.top + 80, bounds.bottom - 80),
    )
    return Ally(config=config, pos=pos)


def ally_help_description(ally: Ally) -> str:
    """Explica de forma breve qué recibe el jugador y cómo ayuda el aliado."""
    effect = ally.effect
    duration = ally.duration
    value = ally.value
    if effect == "invulnerable":
        return f"Invulnerabilidad {duration or 5.0:g} s."
    if effect == "curacion_velocidad":
        return f"Cura {value or 1:g} vida + velocidad {duration:g} s."
    if effect == "curacion_total":
        return "Vida completa; también cura +1 a aliados."
    if effect == "doble_dano":
        return f"Daño ×2 durante {duration or 10.0:g} s."
    if effect == "escudo":
        return "Escudo: bloquea el próximo golpe."
    return ally.phrase or "Ayuda temporal."


def choose_ally() -> dict[str, Any] | None:
    configs = load_allies()
    return RNG.choice(configs) if configs else None
