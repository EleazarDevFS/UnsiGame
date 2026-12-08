"""Enemigos temáticos universitarios; sin violencia gráfica."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

import pygame

from .config import COLORS
from .effects import draw_text, shift_color

RNG = random.Random()


@dataclass(frozen=True)
class EnemyType:
    id: str
    name: str
    color: tuple[int, int, int]
    hp: float
    speed: float
    damage: int
    radius: float
    score: int
    touch_cooldown: float = 0.9
    shape: str = "square"
    ranged: bool = False
    hint: str = ""


ENEMY_TYPES: dict[str, EnemyType] = {
    "examen_sorpresa": EnemyType(
        id="examen_sorpresa",
        name="Examen Sorpresa",
        color=(255, 212, 96),
        hp=18,
        speed=82,
        damage=1,
        radius=18,
        score=15,
        shape="paper",
        hint="Aparece sin aviso; respira.",
    ),
    "tarea_ultima_hora": EnemyType(
        id="tarea_ultima_hora",
        name="Tarea de Última Hora",
        color=(255, 139, 116),
        hp=28,
        speed=105,
        damage=1,
        radius=17,
        score=22,
        shape="clipboard",
        hint="Corre; no te alcanza si planeas.",
    ),
    "bug": EnemyType(
        id="bug",
        name="Bug",
        color=(115, 222, 150),
        hp=12,
        speed=132,
        damage=1,
        radius=13,
        score=18,
        shape="bug",
        hint="Pequeño, rápido y multiplicable.",
    ),
    "tramite_burocratico": EnemyType(
        id="tramite_burocratico",
        name="Trámite Burocrático",
        color=(174, 153, 235),
        hp=55,
        speed=48,
        damage=1,
        radius=23,
        score=30,
        touch_cooldown=1.25,
        shape="form",
        hint="Lento pero resistente.",
    ),
    "sueno_7am": EnemyType(
        id="sueno_7am",
        name="Sueño de las 7am",
        color=(141, 169, 255),
        hp=24,
        speed=76,
        damage=1,
        radius=19,
        score=20,
        shape="cloud",
        hint="Nubes dormilonas.",
    ),
    "platica_larga": EnemyType(
        id="platica_larga",
        name="Plática Larga",
        color=(255, 177, 138),
        hp=42,
        speed=58,
        damage=1,
        radius=20,
        score=24,
        shape="speech",
        hint="Tarda, pero no se rinde.",
    ),
    "fila": EnemyType(
        id="fila",
        name="Fila",
        color=(190, 196, 225),
        hp=34,
        speed=72,
        damage=1,
        radius=18,
        score=22,
        shape="queue",
        hint="Avanza junto con sus amigos.",
    ),
    "proyector_dañado": EnemyType(
        id="proyector_dañado",
        name="Proyector Dañado",
        color=(235, 235, 255),
        hp=32,
        speed=64,
        damage=1,
        radius=18,
        score=28,
        ranged=True,
        shape="projector",
        hint="Lanza formatos; esquiva.",
    ),
}

ENEMY_ALIASES = {
    "tarea_de_ultima_hora": "tarea_ultima_hora",
    "tarea_última_hora": "tarea_ultima_hora",
    "tramite": "tramite_burocratico",
    "sueño_7am": "sueno_7am",
    "sueno_de_las_7am": "sueno_7am",
}


@dataclass
class Enemy:
    type_id: str
    pos: pygame.Vector2
    hp: float
    max_hp: float
    speed: float
    damage: int = 1
    radius: float = 17.0
    score: int = 15
    color: tuple[int, int, int] = COLORS["peligro"]
    name: str = "Enemigo"
    shape: str = "square"
    slow_timer: float = 0.0
    confused_timer: float = 0.0
    touch_timer: float = 0.0
    attack_timer: float = 0.8
    phase: float = 0.0
    mini: bool = False
    can_split: bool = False
    contact_damage_cooldown: float = 0.0
    knockback: pygame.Vector2 = field(default_factory=lambda: pygame.Vector2(0, 0))

    @property
    def type(self) -> EnemyType:
        return ENEMY_TYPES.get(self.type_id, ENEMY_TYPES["examen_sorpresa"])

    @property
    def ranged(self) -> bool:
        return self.type.ranged

    @property
    def slowed(self) -> bool:
        return self.slow_timer > 0

    @property
    def confused(self) -> bool:
        return self.confused_timer > 0

    @property
    def killed(self) -> bool:
        return self.hp <= 0

    def update_timers(self, dt: float) -> None:
        self.slow_timer = max(0.0, self.slow_timer - dt)
        self.confused_timer = max(0.0, self.confused_timer - dt)
        self.touch_timer = max(0.0, self.touch_timer - dt)
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.phase += dt

    def take_damage(self, amount: float) -> bool:
        self.hp -= amount
        return self.hp <= 0

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1])
        radius = int(self.radius * (0.65 if self.mini else 1.0))
        color = shift_color(self.color, -35 if self.slowed else 0)
        if self.confused:
            color = mix(color, (255, 150, 230), 0.35)
        dark = shift_color(color, -48)
        light = shift_color(color, 42)
        phase = self.phase

        if self.shape == "bug":
            rect = pygame.Rect(0, 0, radius * 2, radius + 4)
            rect.center = (x, y)
            pygame.draw.ellipse(surface, color, rect)
            pygame.draw.circle(surface, dark, (rect.left - 2, rect.centery - 3), 3)
            pygame.draw.circle(surface, dark, (rect.left - 2, rect.centery + 3), 3)
            pygame.draw.line(surface, dark, (x, rect.top + 2), (x, rect.top - 4), 1)
            pygame.draw.line(surface, dark, (x - 4, rect.top + 1), (x - 7, rect.top - 4), 1)
            pygame.draw.line(surface, dark, (x + 4, rect.top + 1), (x + 7, rect.top - 4), 1)
        elif self.shape in {"paper", "clipboard", "form"}:
            rect = pygame.Rect(0, 0, int(radius * 1.55), int(radius * 1.85))
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=2)
            pygame.draw.rect(surface, dark, rect, 1, border_radius=2)
            for line in range(3):
                pygame.draw.line(surface, dark, (rect.left + 4, rect.top + 7 + line * 5), (rect.right - 4, rect.top + 7 + line * 5), 1)
            if self.shape == "clipboard":
                pygame.draw.rect(surface, light, pygame.Rect(rect.centerx - 5, rect.top - 3, 10, 5), border_radius=1)
        elif self.shape == "cloud":
            pygame.draw.circle(surface, color, (x - radius // 3, y + 2), max(4, radius // 2))
            pygame.draw.circle(surface, color, (x + radius // 3, y + 2), max(4, radius // 2))
            pygame.draw.circle(surface, color, (x, y - radius // 4), max(4, radius // 2))
            pygame.draw.arc(surface, dark, pygame.Rect(x - radius, y - radius, radius * 2, radius * 2), 0, 3.14, 1)
            draw_text(surface, "z", (x + radius, y - radius - int(phase * 3) % 4), 14, COLORS["texto"], shadow=False)
        elif self.shape == "speech":
            rect = pygame.Rect(0, 0, radius * 2, int(radius * 1.45))
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=6)
            _draw_polygon(surface, color, [(x - 4, rect.bottom - 1), (x - 8, rect.bottom + 5), (x + 2, rect.bottom - 1)])
            pygame.draw.line(surface, dark, (rect.left + 5, rect.top + 7), (rect.right - 5, rect.top + 7), 1)
        elif self.shape == "queue":
            for index in range(3):
                px = x - radius + index * radius
                pygame.draw.circle(surface, shift_color(color, index * 10 - 8), (px, y + 5), max(4, radius // 2))
                pygame.draw.rect(surface, shift_color(color, index * 8 - 10), pygame.Rect(px - 4, y + 7, 8, 9))
        elif self.shape == "projector":
            rect = pygame.Rect(0, 0, radius * 2, int(radius * 1.3))
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=3)
            pygame.draw.circle(surface, dark, rect.center, max(3, radius // 3))
            pygame.draw.circle(surface, light, rect.center, max(1, radius // 5))
            pygame.draw.line(surface, dark, (rect.left + 4, rect.bottom), (rect.left + 1, rect.bottom + 5), 1)
            pygame.draw.line(surface, dark, (rect.right - 4, rect.bottom), (rect.right - 1, rect.bottom + 5), 1)
        else:
            rect = pygame.Rect(0, 0, radius * 2, radius * 2)
            rect.center = (x, y)
            _draw_polygon(surface, color, [(rect.left, rect.top + 4), (rect.right, rect.top), (rect.right - 3, rect.bottom), (rect.left + 3, rect.bottom - 2)])

        if self.slowed:
            pygame.draw.circle(surface, (150, 195, 255), (x, y), radius + 4, 1)
        if self.confused:
            draw_text(surface, "?", (x + radius, y - radius), 14, COLORS["acento"], center=True, shadow=False)

        # Resalte pulsante rojo + contorno oscuro para que enemigos no se pierdan sobre el GIF.
        danger_red = (255, 48, 68)
        pulse = int(math.sin(phase * 5) * 1.5)
        pygame.draw.circle(surface, COLORS["sombra"], (x, y), radius + 5 + pulse, 1)
        pygame.draw.circle(surface, danger_red, (x, y), radius + 3 + pulse, 1)

        bar_width = max(20, radius * 2)
        bar_y = y - radius - 10
        bar_rect = pygame.Rect(x - bar_width // 2, bar_y, bar_width, 4)
        ratio = max(0.0, min(1.0, self.hp / self.max_hp))
        pygame.draw.rect(surface, (12, 14, 24), bar_rect)
        pygame.draw.rect(surface, danger_red, pygame.Rect(bar_rect.left, bar_rect.top, int(bar_rect.width * ratio), bar_rect.height))
        pygame.draw.rect(surface, COLORS["texto"], bar_rect, 1)


def _draw_polygon(surface: pygame.Surface, color: tuple[int, int, int], points: list[tuple[int, int]]) -> None:
    pygame.draw.polygon(surface, color, points)


def mix(a: tuple[int, int, int], b: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return tuple(int(x + (y - x) * factor) for x, y in zip(a, b))  # type: ignore[return-value]


def make_enemy(
    type_id: str,
    pos: pygame.Vector2,
    *,
    wave_scale_hp: float = 1.0,
    wave_scale_speed: float = 1.0,
    mini: bool = False,
) -> Enemy:
    type_id = ENEMY_ALIASES.get(type_id, type_id)
    enemy_type = ENEMY_TYPES.get(type_id, ENEMY_TYPES["examen_sorpresa"])
    scale = 0.5 if mini else 1.0
    hp = enemy_type.hp * wave_scale_hp * scale
    speed = enemy_type.speed * wave_scale_speed * (1.15 if mini else 1.0)
    return Enemy(
        type_id=enemy_type.id,
        pos=pos.copy(),
        hp=hp,
        max_hp=hp,
        speed=speed,
        damage=enemy_type.damage,
        radius=enemy_type.radius * (0.62 if mini else 1.0),
        score=max(1, int(enemy_type.score * (0.5 if mini else 1.0))),
        color=enemy_type.color,
        name=enemy_type.name + (" pequeño" if mini else ""),
        shape=enemy_type.shape,
        attack_timer=RNG.uniform(0.4, 1.4),
        can_split=enemy_type.id == "bug" and not mini,
    )


def spawn_position(bounds: pygame.Rect, rng: random.Random | None = None) -> pygame.Vector2:
    chooser = rng or RNG
    side = chooser.randrange(4)
    margin = 30
    if side == 0:
        return pygame.Vector2(chooser.uniform(bounds.left, bounds.right), bounds.top - margin)
    if side == 1:
        return pygame.Vector2(bounds.right + margin, chooser.uniform(bounds.top, bounds.bottom))
    if side == 2:
        return pygame.Vector2(chooser.uniform(bounds.left, bounds.right), bounds.bottom + margin)
    return pygame.Vector2(bounds.left - margin, chooser.uniform(bounds.top, bounds.bottom))


def choose_enemy_type(wave: int, rng: random.Random | None = None) -> str:
    chooser = rng or RNG
    pool = ["examen_sorpresa", "tarea_ultima_hora", "bug"]
    if wave >= 3:
        pool += ["tramite_burocratico", "sueno_7am"]
    if wave >= 4:
        pool += ["fila", "platica_larga"]
    if wave >= 6:
        pool += ["proyector_dañado"]
    if wave >= 8:
        pool += ["examen_sorpresa", "bug", "tarea_ultima_hora", "tramite_burocratico"]
    return chooser.choice(pool)


def steer_enemy(enemy: Enemy, targets: list[pygame.Vector2], dt: float, bounds: pygame.Rect) -> None:
    if not targets:
        return
    target = min(targets, key=lambda pos: (pos - enemy.pos).length_squared())
    direction = target - enemy.pos
    if direction.length_squared() > 1:
        direction = direction.normalize()
    else:
        direction = pygame.Vector2(1, 0)

    if enemy.confused_timer > 0:
        # Confundido no significa invencible: cambia de rumbo y se frena.
        direction = direction.rotate(115 if int(enemy.phase * 2) % 2 else -115)
        speed_factor = 0.62
    else:
        speed_factor = 1.0
    if enemy.slow_timer > 0:
        speed_factor *= 0.45

    # Fila avanza en pequeños bloques; Sueño de las 7am se mece.
    if enemy.type_id == "sueno_7am":
        direction = direction.rotate(math.sin(enemy.phase * 2.2) * 18)
    elif enemy.type_id == "fila":
        direction = direction.rotate(max(-8.0, min(8.0, math.sin(enemy.phase) * 8.0)))
    elif enemy.type_id == "proyector_dañado" and direction.length_squared():
        # Se acerca hasta distancia de disparo y entonces se estabiliza.
        distance = (target - enemy.pos).length()
        if distance < 250:
            direction *= 0.25

    movement = direction * enemy.speed * speed_factor * dt
    enemy.pos += movement
    if enemy.knockback.length_squared():
        enemy.pos += enemy.knockback * dt
        enemy.knockback *= max(0.0, 1.0 - dt * 4.0)

    # No permitir que se pierdan infinitamente fuera; rebote suave de bordes.
    padding = 8
    if enemy.pos.x < bounds.left - 120:
        enemy.pos.x = bounds.left - 120
    if enemy.pos.x > bounds.right + 120:
        enemy.pos.x = bounds.right + 120
    if enemy.pos.y < bounds.top - 120:
        enemy.pos.y = bounds.top - 120
    if enemy.pos.y > bounds.bottom + 120:
        enemy.pos.y = bounds.bottom + 120
