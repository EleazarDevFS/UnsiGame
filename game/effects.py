"""Partículas, textos flotantes, sacudida y dibujo retro compartido."""
from __future__ import annotations

import random
from dataclasses import dataclass, field

import pygame

from .config import BASE_DIR, COLORS
from .sprite_sheets import draw_sprite_frame

UNSI_GAME_SPRITES_DIR = BASE_DIR / "assets" / "UnsiGame_sprites"

_FONT_CACHE: dict[tuple[int, bool], pygame.font.Font] = {}


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    key = (size, bold)
    if key not in _FONT_CACHE:
        try:
            font = pygame.font.SysFont("DejaVu Sans Mono", size, bold=bold)
        except pygame.error:
            font = pygame.font.Font(None, size)
        _FONT_CACHE[key] = font
    return _FONT_CACHE[key]


def draw_text(
    surface: pygame.Surface,
    text: str,
    pos: tuple[int, int],
    size: int = 24,
    color: tuple[int, int, int] | None = None,
    *,
    center: bool = False,
    right: bool = False,
    bold: bool = False,
    shadow: bool = True,
) -> pygame.Rect:
    """Dibuja texto con sombra. Pygame puede renderizar tildes y ñ."""
    font = get_font(size, bold)
    rendered = font.render(str(text), True, color or COLORS["texto"])
    rect = rendered.get_rect()
    if center:
        rect.center = pos
    elif right:
        rect.topright = pos
    else:
        rect.topleft = pos
    if shadow:
        shadow_surface = font.render(str(text), True, COLORS["sombra"])
        surface.blit(shadow_surface, rect.move(2, 2))
    surface.blit(rendered, rect)
    return rect


def draw_wrapped(
    surface: pygame.Surface,
    text: str,
    rect: pygame.Rect,
    size: int = 22,
    color: tuple[int, int, int] | None = None,
    *,
    center: bool = False,
    line_spacing: int = 4,
) -> int:
    """Texto con ajuste de líneas; devuelve la altura usada."""
    font = get_font(size)
    words = str(text).split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= rect.width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    y = rect.top
    for line in lines:
        if y + font.get_height() > rect.bottom:
            break
        x = rect.centerx if center else rect.left
        draw_text(surface, line, (x, y), size, color, center=center)
        y += font.get_height() + line_spacing
    return y - rect.top


def draw_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    color: tuple[int, int, int] | None = None,
    border: tuple[int, int, int] | None = None,
    *,
    radius: int = 10,
    width: int = 2,
) -> None:
    pygame.draw.rect(surface, COLORS["sombra"], rect.move(3, 4), border_radius=radius)
    pygame.draw.rect(surface, color or COLORS["panel"], rect, border_radius=radius)
    pygame.draw.rect(surface, border or COLORS["panel_claro"], rect, width, border_radius=radius)


def shift_color(color: tuple[int, int, int], amount: int) -> tuple[int, int, int]:
    return tuple(max(0, min(255, channel + amount)) for channel in color)  # type: ignore[return-value]


def mix_color(a: tuple[int, int, int], b: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(x + (y - x) * factor))) for x, y in zip(a, b))  # type: ignore[return-value]


@dataclass
class Particle:
    pos: pygame.Vector2
    vel: pygame.Vector2
    color: tuple[int, int, int]
    life: float
    max_life: float
    size: float
    kind: str = "square"

    def update(self, dt: float) -> bool:
        self.life -= dt
        self.pos += self.vel * dt
        self.vel *= max(0.0, 1.0 - dt * 2.4)
        self.size = max(1.0, self.size - dt * 3.0)
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        ratio = max(0.0, min(1.0, self.life / self.max_life))
        color = shift_color(self.color, int((1.0 - ratio) * 30))
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1])
        size = max(1, int(self.size * ratio + 1))
        if self.kind == "circle":
            pygame.draw.circle(surface, color, (x, y), size)
        else:
            pygame.draw.rect(surface, color, pygame.Rect(x, y, size, size))


@dataclass
class FloatingText:
    pos: pygame.Vector2
    text: str
    color: tuple[int, int, int]
    life: float = 0.9
    max_life: float = 0.9
    vy: float = -42.0
    size: int = 22

    def update(self, dt: float) -> bool:
        self.life -= dt
        self.pos.y += self.vy * dt
        self.vy *= max(0.0, 1.0 - dt * 1.5)
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1])
        draw_text(surface, self.text, (x, y), self.size, self.color, center=True, bold=True)


@dataclass
class SpriteAnimation:
    pos: pygame.Vector2
    sprite: str
    frames: int
    frame_w: int
    frame_h: int
    life: float
    max_life: float
    size: tuple[int, int]

    def update(self, dt: float) -> bool:
        self.life -= dt
        return self.life > 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        elapsed = max(0.0, self.max_life - self.life)
        frame = min(self.frames - 1, int(elapsed / max(0.001, self.max_life) * self.frames))
        center = (int(self.pos.x + offset[0]), int(self.pos.y + offset[1]))
        draw_sprite_frame(
            surface,
            UNSI_GAME_SPRITES_DIR / self.sprite,
            center,
            self.size,
            frames=self.frames,
            frame_w=self.frame_w,
            frame_h=self.frame_h,
            frame=frame,
        )


@dataclass
class Effects:
    particles: list[Particle] = field(default_factory=list)
    floating: list[FloatingText] = field(default_factory=list)
    shake_amount: float = 0.0
    shake_decay: float = 18.0
    rng: random.Random = field(default_factory=random.Random)
    animations: list[SpriteAnimation] = field(default_factory=list)

    def spawn_sprite_animation(
        self,
        sprite: str,
        pos: pygame.Vector2,
        *,
        frames: int,
        frame_w: int,
        frame_h: int,
        life: float,
        size: tuple[int, int],
    ) -> None:
        self.animations.append(
            SpriteAnimation(
                pos=pos.copy(),
                sprite=sprite,
                frames=frames,
                frame_w=frame_w,
                frame_h=frame_h,
                life=life,
                max_life=life,
                size=size,
            )
        )

    def spawn_burst(
        self,
        pos: pygame.Vector2,
        color: tuple[int, int, int],
        count: int = 12,
        speed: float = 150.0,
        life: float = 0.45,
        kind: str = "square",
    ) -> None:
        for _ in range(count):
            angle = self.rng.random() * 6.283185
            velocity = pygame.Vector2(1, 0).rotate_rad(angle) * self.rng.uniform(speed * 0.25, speed)
            self.particles.append(
                Particle(pos.copy(), velocity, color, life * self.rng.uniform(0.6, 1.2), life, self.rng.uniform(2, 5), kind)
            )

    def spawn_floating(
        self,
        pos: pygame.Vector2,
        text: str,
        color: tuple[int, int, int] | None = None,
        size: int = 22,
    ) -> None:
        self.floating.append(FloatingText(pos.copy(), text, color or COLORS["acento"], size=size))

    def add_shake(self, amount: float) -> None:
        self.shake_amount = min(14.0, self.shake_amount + amount)

    def update(self, dt: float) -> tuple[int, int]:
        self.particles = [particle for particle in self.particles if particle.update(dt)]
        self.floating = [text for text in self.floating if text.update(dt)]
        self.animations = [animation for animation in self.animations if animation.update(dt)]
        self.shake_amount = max(0.0, self.shake_amount - self.shake_decay * dt)
        if self.shake_amount < 0.05:
            return (0, 0)
        return (
            self.rng.randint(-int(self.shake_amount), int(self.shake_amount)),
            self.rng.randint(-int(self.shake_amount), int(self.shake_amount)),
        )

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        for animation in self.animations:
            animation.draw(surface, offset)
        for particle in self.particles:
            particle.draw(surface, offset)
        for text in self.floating:
            text.draw(surface, offset)


def draw_sparkles(surface: pygame.Surface, rect: pygame.Rect, color: tuple[int, int, int], phase: float = 0.0) -> None:
    """Pequeños destellos retro sin salir de pygame.draw."""
    for index in range(5):
        angle = phase + index * 1.256
        x = rect.centerx + int(rect.width * 0.52 * random.Random(index).uniform(0.3, 0.8) * (1 if index % 2 else -1))
        y = rect.top + int((index * 17 + phase * 12) % max(1, rect.height))
        pygame.draw.rect(surface, color, pygame.Rect(x, y, 2, 2))
        _ = angle
