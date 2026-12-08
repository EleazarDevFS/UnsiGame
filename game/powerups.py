"""Power-ups soltados por enemigos y jefes."""
from __future__ import annotations

import random
from dataclasses import dataclass

import pygame

from .config import COLORS
from .effects import draw_text, shift_color

POWERUP_TYPES = {
    "speed": {
        "label": "Café",
        "short": "CAFÉ",
        "color": (197, 138, 75),
        "description": "Más velocidad",
    },
    "health": {
        "label": "Torta",
        "short": "TORTA",
        "color": (255, 143, 171),
        "description": "Recupera vida",
    },
    "invulnerable": {
        "label": "10 de calificación",
        "short": "10",
        "color": (255, 209, 102),
        "description": "Invulnerable breve",
    },
}

# Nombres en español para que sean fáciles de reusar.
PowerUpKind = str


@dataclass
class PowerUp:
    kind: str
    pos: pygame.Vector2
    radius: float = 15.0
    life: float = 10.0
    phase: float = 0.0
    vel: pygame.Vector2 = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.vel is None:
            self.vel = pygame.Vector2(0, 0)
        self.kind = self.kind if self.kind in POWERUP_TYPES else "health"

    @property
    def label(self) -> str:
        return str(POWERUP_TYPES[self.kind]["label"])

    @property
    def color(self) -> tuple[int, int, int]:
        return POWERUP_TYPES[self.kind]["color"]  # type: ignore[return-value]

    def update(self, dt: float) -> bool:
        self.life -= dt
        self.phase += dt
        self.pos += self.vel * dt
        self.vel *= max(0.0, 1.0 - dt * 2.0)
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        center = (int(self.pos.x + offset[0]), int(self.pos.y + offset[1] - math_sin(self.phase * 4) * 3))
        radius = int(self.radius)
        color = self.color
        glow = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, 55), (radius * 2, radius * 2), radius + 4 + int(math_sin(self.phase * 5) * 2))
        surface.blit(glow, (center[0] - radius * 2, center[1] - radius * 2))
        pygame.draw.rect(surface, COLORS["sombra"], pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2).move(1, 1), border_radius=4)

        if self.kind == "speed":
            # Taza + vapor.
            cup = pygame.Rect(0, 0, radius + 6, radius)
            cup.center = (center[0], center[1] + 2)
            pygame.draw.rect(surface, color, cup, border_radius=3)
            pygame.draw.arc(surface, color, pygame.Rect(cup.right - 3, cup.top + 3, 8, 8), -1.4, 1.4, 2)
            pygame.draw.rect(surface, shift_color(color, -45), pygame.Rect(cup.left, cup.top, cup.width, 3))
            pygame.draw.arc(surface, shift_color(color, 45), pygame.Rect(center[0] - 4, center[1] - radius, 8, 8), 3.3, 5.8, 1)
        elif self.kind == "health":
            # Porción de torta con vela.
            rect = pygame.Rect(0, 0, radius + 5, radius)
            rect.center = center
            pygame.draw.rect(surface, shift_color(color, -30), rect, border_radius=3)
            pygame.draw.rect(surface, color, pygame.Rect(rect.left, rect.top + 4, rect.width, rect.height - 4), border_radius=3)
            pygame.draw.rect(surface, shift_color(color, 45), pygame.Rect(rect.left + 3, rect.top + 5, 4, rect.height - 6))
            pygame.draw.line(surface, COLORS["acento"], (rect.centerx, rect.top - 5), (rect.centerx, rect.top - 1), 1)
        else:
            rect = pygame.Rect(0, 0, radius * 2 - 4, radius * 2 - 4)
            rect.center = center
            pygame.draw.rect(surface, color, rect, border_radius=3)
            draw_text(surface, "10", rect.center, max(14, radius + 2), COLORS["sombra"], center=True, shadow=False, bold=True)

        if self.life < 3:
            pygame.draw.circle(surface, COLORS["texto"], center, radius + 3, 1)


def math_sin(value: float) -> float:
    import math

    return math.sin(value)


def random_powerup(pos: pygame.Vector2, rng: random.Random | None = None) -> PowerUp:
    chooser = rng or random
    kind = chooser.choice(list(POWERUP_TYPES.keys()))
    jitter = pygame.Vector2(chooser.uniform(-30, 30), chooser.uniform(-30, 30))
    return PowerUp(kind=kind, pos=pos + jitter, vel=pygame.Vector2(chooser.uniform(-15, 15), chooser.uniform(-15, 15)))
