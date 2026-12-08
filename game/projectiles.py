"""Proyectiles sin violencia gráfica, zonas de daño y muros móviles."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import pygame

from .config import COLORS
from .effects import UNSI_GAME_SPRITES_DIR, draw_text, shift_color
from .sprite_sheets import draw_sprite_frame

PROJECTILE_SPRITE_MAP: dict[str, tuple[str, int]] = {
    "sello": ("proyectiles/administracion_sello.png", 2),
    "formato": ("proyectiles/administracion_sello.png", 2),
    "formatos": ("proyectiles/administracion_sello.png", 2),
    "oficio": ("proyectiles/administracion_sello.png", 2),
    "probeta": ("proyectiles/biomedicas_probeta.png", 2),
    "moneda": ("proyectiles/empresariales_moneda.png", 4),
    "jeringa": ("proyectiles/enfermeria_jeringa.png", 2),
    "boleta": ("proyectiles/gobierno_boleta.png", 2),
    "voto": ("proyectiles/gobierno_boleta.png", 2),
    "carta": ("proyectiles/gobierno_boleta.png", 2),
    "codigo": ("proyectiles/informatica_codigo.png", 2),
    "fruta": ("proyectiles/nutricion_manzana.png", 2),
    "fruta_manzana": ("proyectiles/nutricion_manzana.png", 2),
    "fruta_naranja": ("proyectiles/nutricion_naranja.png", 2),
    "fruta_pera": ("proyectiles/nutricion_pera.png", 2),
    "manzana": ("proyectiles/nutricion_manzana.png", 2),
    "naranja": ("proyectiles/nutricion_naranja.png", 2),
    "pera": ("proyectiles/nutricion_pera.png", 2),
    "pasta": ("proyectiles/odontologia_pasta.png", 2),
    "estetoscopio": ("proyectiles/medicina_estetoscopio.png", 2),
    "medicina_estetoscopio": ("proyectiles/medicina_estetoscopio.png", 2),
}
FRUIT_PROJECTILE_SPRITES = [
    "proyectiles/nutricion_manzana.png",
    "proyectiles/nutricion_naranja.png",
    "proyectiles/nutricion_pera.png",
]
PROJECTILE_IMPACT_CAREERS = {
    "sello": "administracion",
    "formato": "administracion",
    "formatos": "administracion",
    "oficio": "administracion",
    "probeta": "biomedicas",
    "moneda": "empresariales",
    "jeringa": "enfermeria",
    "boleta": "gobierno",
    "voto": "gobierno",
    "carta": "gobierno",
    "codigo": "informatica",
    "fruta": "nutricion",
    "fruta_manzana": "nutricion",
    "fruta_naranja": "nutricion",
    "fruta_pera": "nutricion",
    "manzana": "nutricion",
    "naranja": "nutricion",
    "pera": "nutricion",
    "pasta": "odontologia",
    "estetoscopio": "medicina",
    "medicina_estetoscopio": "medicina",
}


@dataclass
class Projectile:
    pos: pygame.Vector2
    vel: pygame.Vector2
    kind: str
    damage: float
    owner: str = "player"
    radius: float = 5.0
    color: tuple[int, int, int] = COLORS["acento"]
    life: float = 3.0
    max_life: float = 3.0
    bounces: int = 0
    piercing: bool = False
    rotation: float = 0.0
    spin: float = 360.0
    hit_ids: set[int] = field(default_factory=set)
    source_index: int = -1
    sprite_variant: int = 0
    source_name: str = ""

    def __post_init__(self) -> None:
        self.max_life = self.life
        self.rotation = math.degrees(math.atan2(self.vel.y, self.vel.x)) if self.vel.length_squared() else 0.0

    def update(self, dt: float, bounds: pygame.Rect | None = None) -> bool:
        self.life -= dt
        self.rotation += self.spin * dt
        if bounds is not None and self.bounces > 0:
            next_pos = self.pos + self.vel * dt
            if next_pos.x - self.radius < bounds.left or next_pos.x + self.radius > bounds.right:
                self.vel.x *= -1
                self.pos.x = max(bounds.left + self.radius, min(bounds.right - self.radius, self.pos.x))
                self.bounces -= 1
            if next_pos.y - self.radius < bounds.top or next_pos.y + self.radius > bounds.bottom:
                self.vel.y *= -1
                self.pos.y = max(bounds.top + self.radius, min(bounds.bottom - self.radius, self.pos.y))
                self.bounces -= 1
        self.pos += self.vel * dt
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1])
        radius = max(2, int(self.radius))
        color = self.color
        kind = self.kind.lower()

        sprite_entry = PROJECTILE_SPRITE_MAP.get(kind)
        if kind == "fruta":
            sprite_entry = (FRUIT_PROJECTILE_SPRITES[self.sprite_variant % len(FRUIT_PROJECTILE_SPRITES)], 2)
        if sprite_entry is not None:
            sprite_name, frames = sprite_entry
            elapsed = max(0.0, self.max_life - self.life)
            angle = -math.degrees(math.atan2(self.vel.y, self.vel.x)) if self.vel.length_squared() else 0.0
            sprite_size = max(16, radius * 4)
            if draw_sprite_frame(
                surface,
                UNSI_GAME_SPRITES_DIR / sprite_name,
                (x, y),
                (sprite_size, sprite_size),
                frames=frames,
                frame_w=64,
                frame_h=64,
                frame=int(elapsed * 12) % frames,
                angle=angle,
            ):
                return

        if kind in {"sello", "sellos", "oficio", "formato", "formatos", "boleta", "voto", "carta"}:
            rect = pygame.Rect(0, 0, radius * 3, radius * 2)
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=2)
            pygame.draw.rect(surface, shift_color(color, -45), rect, 1, border_radius=2)
            if kind in {"sello", "sellos", "oficio"}:
                pygame.draw.circle(surface, shift_color(color, 35), rect.center, max(2, radius - 1), 1)
            else:
                pygame.draw.line(surface, shift_color(color, -50), (rect.left + 3, rect.centery), (rect.right - 3, rect.centery), 1)
        elif kind in {"probeta", "puddle", "cultivo"}:
            pygame.draw.circle(surface, shift_color(color, -35), (x, y + 1), radius)
            pygame.draw.rect(surface, shift_color(color, 35), pygame.Rect(x - radius // 3, y - radius * 2, max(2, radius // 2), radius))
            pygame.draw.circle(surface, shift_color(color, 45), (x - max(1, radius // 3), y - max(1, radius // 3)), 1)
        elif kind in {"moneda", "coin", "inversion"}:
            pygame.draw.circle(surface, color, (x, y), radius)
            pygame.draw.circle(surface, shift_color(color, -45), (x, y), radius, 1)
            pygame.draw.line(surface, shift_color(color, -55), (x - radius + 2, y), (x + radius - 2, y), 1)
        elif kind in {"jeringa", "syringe"}:
            rect = pygame.Rect(0, 0, radius * 3, max(3, radius))
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=1)
            pygame.draw.line(surface, shift_color(color, -50), (rect.left - 3, y), (rect.left, y), 1)
            pygame.draw.line(surface, shift_color(color, -50), (rect.right, y), (rect.right + 3, y), 1)
        elif kind in {"codigo", "code", "linea_codigo"}:
            pygame.draw.rect(surface, color, pygame.Rect(x - radius * 2, y - 1, radius * 4, 3))
            pygame.draw.rect(surface, shift_color(color, 45), pygame.Rect(x - radius, y + 3, radius * 2, 2))
        elif kind in {"fruta", "fruit"}:
            pygame.draw.circle(surface, color, (x, y), radius)
            pygame.draw.circle(surface, shift_color(color, 50), (x - 1, y - 1), max(1, radius // 3))
            pygame.draw.line(surface, COLORS["curacion"], (x, y - radius), (x + 3, y - radius - 3), 1)
        elif kind in {"pasta", "pasta_dental", "dental"}:
            rect = pygame.Rect(0, 0, max(4, radius), max(5, radius * 2))
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=2)
            pygame.draw.rect(surface, shift_color(color, 40), pygame.Rect(rect.left + 1, rect.top + 1, rect.width - 2, 3), border_radius=1)
        elif kind in {"bug", "bugs", "nulo", "puntero", "puntero_nulo"}:
            pygame.draw.rect(surface, color, pygame.Rect(x - radius, y - radius, radius * 2, radius * 2))
            pygame.draw.line(surface, shift_color(color, 45), (x - radius, y), (x + radius, y), 1)
            pygame.draw.line(surface, shift_color(color, 45), (x, y - radius), (x, y + radius), 1)
        elif kind in {"formula", "formulas", "examen", "examen_sorpresa", "gauss", "desviacion", "tabla"}:
            rect = pygame.Rect(0, 0, radius * 3, radius * 2)
            rect.center = (x, y)
            pygame.draw.rect(surface, shift_color(color, 30), rect, border_radius=2)
            draw_text(surface, {"gauss": "σ", "desviacion": "±", "tabla": "T", "examen": "?", "examen_sorpresa": "?"}.get(kind, "f"), rect.center, max(12, radius * 2), COLORS["sombra"], center=True, shadow=False)
        else:
            pygame.draw.circle(surface, color, (x, y), radius)
            pygame.draw.circle(surface, shift_color(color, 45), (x, y), max(1, radius - 2), 1)


@dataclass
class DamageZone:
    pos: pygame.Vector2
    radius: float
    duration: float
    dps: float
    affects: str = "enemies"  # enemies / players
    color: tuple[int, int, int] = COLORS["acento2"]
    kind: str = "zona"
    active_after: float = 0.0
    elapsed: float = 0.0
    tick_timer: float = 0.0
    tick_interval: float = 0.25
    source_index: int = -1
    source_name: str = ""
    non_lethal: bool = False

    def update(self, dt: float) -> bool:
        self.elapsed += dt
        self.tick_timer -= dt
        return self.elapsed < self.duration

    @property
    def active(self) -> bool:
        return self.elapsed >= self.active_after and self.elapsed <= self.duration

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        center = (int(self.pos.x + offset[0]), int(self.pos.y + offset[1]))
        radius = int(self.radius)
        if self.kind == "tabla" and self.affects == "players":
            danger_red = (255, 38, 55)
            telegraph = self.elapsed < self.active_after
            pulse = int(math.sin(self.elapsed * 9) * 3)
            alpha_surface = pygame.Surface((radius * 2 + 14, radius * 2 + 14), pygame.SRCALPHA)
            local_center = (radius + 7, radius + 7)
            fill_alpha = 55 if telegraph else 105
            ring_alpha = 235 if not telegraph else 180
            pygame.draw.circle(alpha_surface, (*danger_red, fill_alpha), local_center, radius)
            pygame.draw.circle(alpha_surface, (*danger_red, ring_alpha), local_center, radius + pulse, 3 if not telegraph else 2)
            pygame.draw.circle(alpha_surface, (*danger_red, ring_alpha), local_center, max(4, radius - 5), 1)
            # Marcas de peligro y centro para distinguirla del suelo del GIF.
            pygame.draw.line(alpha_surface, (*danger_red, ring_alpha), (local_center[0] - 8, local_center[1]), (local_center[0] + 8, local_center[1]), 2)
            pygame.draw.line(alpha_surface, (*danger_red, ring_alpha), (local_center[0], local_center[1] - 8), (local_center[0], local_center[1] + 8), 2)
            surface.blit(alpha_surface, (center[0] - radius - 7, center[1] - radius - 7))
            if telegraph:
                inner = max(3, int(radius * self.elapsed / max(0.001, self.active_after)))
                pygame.draw.circle(surface, danger_red, center, inner, 1)
            label = "P-VALOR · PELIGRO" if not telegraph else "P-VALOR · PREPARANDO"
            draw_text(surface, label, (center[0], center[1] - 4), 14, danger_red, center=True, shadow=True)
            return
        if self.kind in {"probeta", "cultivo", "biomedicas_charco"}:
            if draw_sprite_frame(
                surface,
                UNSI_GAME_SPRITES_DIR / "efectos" / "biomedicas_charco.png",
                center,
                (max(16, radius * 2), max(8, radius)),
                frames=2,
                frame_w=128,
                frame_h=64,
                frame=int(self.elapsed * 8) % 2,
            ):
                return
        alpha_surface = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
        telegraph = self.elapsed < self.active_after
        alpha = 45 if telegraph else 70
        local_center = (radius + 2, radius + 2)
        pygame.draw.circle(alpha_surface, (*self.color, alpha), local_center, radius)
        pygame.draw.circle(alpha_surface, (*self.color, 145), local_center, radius, 2 if telegraph else 3)
        if telegraph:
            inner = max(3, int(radius * self.elapsed / max(0.001, self.active_after)))
            pygame.draw.circle(alpha_surface, (*self.color, 100), local_center, inner, 1)
        surface.blit(alpha_surface, (center[0] - radius - 2, center[1] - radius - 2))
        if self.kind in {"tabla", "formula", "examen"}:
            draw_text(surface, "?" if self.kind != "tabla" else "TABLA", (center[0], center[1] - 4), 14, self.color, center=True)


@dataclass
class MovingWall:
    pos: pygame.Vector2
    size: tuple[int, int]
    vel: pygame.Vector2
    life: float
    color: tuple[int, int, int]
    kind: str = "fila"
    max_life: float = 5.0
    source_name: str = ""

    def __post_init__(self) -> None:
        self.max_life = self.life

    def update(self, dt: float, bounds: pygame.Rect) -> bool:
        self.life -= dt
        self.pos += self.vel * dt
        rect = self.rect
        if rect.right < bounds.left or rect.left > bounds.right or rect.bottom < bounds.top or rect.top > bounds.bottom:
            return False
        return self.life > 0

    @property
    def rect(self) -> pygame.Rect:
        rect = pygame.Rect(0, 0, int(self.size[0]), int(self.size[1]))
        rect.center = (int(self.pos.x), int(self.pos.y))
        return rect

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        rect = self.rect.move(offset)
        pygame.draw.rect(surface, self.color, rect, border_radius=4)
        pygame.draw.rect(surface, shift_color(self.color, -45), rect, 2, border_radius=4)
        stripe_color = shift_color(self.color, 45)
        for y in range(rect.top + 5, rect.bottom - 3, 12):
            pygame.draw.line(surface, stripe_color, (rect.left + 3, y), (rect.right - 3, y), 1)
        draw_text(surface, "FILA", rect.center, 13, COLORS["sombra"], center=True, shadow=False)
