"""Jugadores cooperativos, estadísticas temporales y ataques básicos."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import pygame

from .characters import Career, career_by_id, draw_health_bar, draw_sprite
from .config import COLORS
from .effects import draw_text
from .projectiles import Projectile


@dataclass
class Player:
    career: Career
    gender: str = "h"
    pos: pygame.Vector2 = field(default_factory=lambda: pygame.Vector2(640, 360))
    name: str = "J1"
    hp: float = 10
    max_hp: int = 10
    speed: float = 235.0
    base_speed: float = 235.0
    radius: float = 17.0
    attack_cooldown: float = 0.34
    attack_timer: float = 0.0
    special_cooldown: float = 18.0
    special_timer: float = 0.0
    invuln_timer: float = 0.0
    speed_timer: float = 0.0
    damage_timer: float = 0.0
    points_timer: float = 0.0
    shield: bool = False
    revive_available: bool = False
    revived_once: bool = False
    keyboard_only: bool = True
    facing: pygame.Vector2 = field(default_factory=lambda: pygame.Vector2(1, 0))
    phase: float = 0.0
    hurt_flash: float = 0.0
    death_source: str = ""
    death_message: str = ""

    @classmethod
    def create(
        cls,
        career_id: str,
        gender: str = "h",
        pos: pygame.Vector2 | None = None,
        name: str = "J1",
    ) -> "Player":
        career = career_by_id(career_id)
        return cls(
            career=career,
            gender="m" if gender == "m" else "h",
            pos=(pos or pygame.Vector2(640, 360)).copy(),
            name=name,
            hp=career.max_hp,
            max_hp=career.max_hp,
            speed=career.speed,
            base_speed=career.speed,
            attack_cooldown=career.attack_cooldown,
            special_cooldown=career.special_cooldown,
            revive_available=career.id == "medicina" or career.id == "maestria_salud_publica",
        )

    @property
    def alive(self) -> bool:
        return self.hp > 0

    @property
    def invulnerable(self) -> bool:
        return self.invuln_timer > 0 or self.shield

    @property
    def special_ready(self) -> bool:
        return self.alive and self.special_timer <= 0

    @property
    def damage_multiplier(self) -> float:
        multiplier = 1.0
        if self.damage_timer > 0:
            multiplier *= 2.0
        if self.career.id == "nutricion" and self.speed_timer > 0:
            multiplier *= 1.35
        return multiplier

    @property
    def points_multiplier(self) -> float:
        return 2.0 if self.points_timer > 0 else 1.0

    @property
    def display_name(self) -> str:
        return f"{self.name} · {self.career.name}"

    def update_timers(self, dt: float) -> None:
        self.attack_timer = max(0.0, self.attack_timer - dt)
        self.special_timer = max(0.0, self.special_timer - dt)
        self.invuln_timer = max(0.0, self.invuln_timer - dt)
        self.speed_timer = max(0.0, self.speed_timer - dt)
        self.damage_timer = max(0.0, self.damage_timer - dt)
        self.points_timer = max(0.0, self.points_timer - dt)
        self.hurt_flash = max(0.0, self.hurt_flash - dt)
        self.phase += dt
        self.speed = self.base_speed * (1.35 if self.speed_timer > 0 else 1.0)

    def heal(self, amount: int | float = 1) -> bool:
        if self.hp >= self.max_hp:
            return False
        self.hp = min(self.max_hp, self.hp + amount)
        return True

    def hurt(self, amount: int | float = 1) -> bool:
        """Devuelve True si perdió vida. Shield e invulnerable bloquean."""
        if amount <= 0 or not self.alive or self.invuln_timer > 0:
            return False
        if self.shield:
            self.shield = False
            self.hurt_flash = 0.18
            return False
        self.hp = max(0, self.hp - amount)
        self.hurt_flash = 0.2
        return True

    def revive(self, amount: int | None = None) -> None:
        self.hp = max(1, min(self.max_hp, amount or max(1, self.max_hp // 2)))
        self.invuln_timer = max(self.invuln_timer, 3.0)
        self.shield = True
        self.hurt_flash = 0.3
        self.death_source = ""
        self.death_message = ""

    def _aim_vector(self, target_pos: pygame.Vector2) -> pygame.Vector2:
        direction = target_pos - self.pos
        if direction.length_squared() < 1:
            return self.facing.copy() if self.facing.length_squared() else pygame.Vector2(1, 0)
        direction = direction.normalize()
        self.facing = direction
        return direction

    def try_basic_attack(self, target_pos: pygame.Vector2) -> list[Projectile]:
        """Crea proyectiles si está listo. Medicina ataca en área por separado."""
        if not self.alive or self.attack_timer > 0:
            return []
        self.attack_timer = self.attack_cooldown
        direction = self._aim_vector(target_pos)
        angle = math.atan2(direction.y, direction.x)
        speed = 430.0
        kind = "sello"
        projectile_damage = self.career.damage * self.damage_multiplier
        color = self.career.color
        radius = 5.0
        life = 2.4

        if self.career.attack in {"sellos_oficiales", "formatos"}:
            kind = "formato" if self.career.attack == "formatos" else "sello"
            speed = 430
            radius = 6
        elif self.career.attack == "probetas":
            kind = "probeta"
            speed = 330
            radius = 5
            color = self.career.color
        elif self.career.attack == "monedas":
            kind = "moneda"
            speed = 395
            radius = 5
            color = self.career.accent
        elif self.career.attack == "jeringas":
            kind = "jeringa"
            speed = 425
            radius = 4
        elif self.career.attack == "boletas":
            kind = "boleta"
            speed = 380
            radius = 6
            color = self.career.accent
        elif self.career.attack == "codigo":
            kind = "codigo"
            speed = 575
            radius = 3
            color = self.career.color
        elif self.career.attack == "estetoscopio":
            return []
        elif self.career.attack == "frutas":
            kind = "fruta"
            speed = 390
            radius = 6
            color = self.career.accent
        elif self.career.attack == "pasta_dental":
            kind = "pasta"
            speed = 420
            radius = 4
            color = self.career.accent
            fan_angles = [-24, -12, 0, 12, 24]
            projectiles: list[Projectile] = []
            for offset in fan_angles:
                shot_angle = angle + math.radians(offset)
                vel = pygame.Vector2(math.cos(shot_angle), math.sin(shot_angle)) * speed
                projectiles.append(
                    Projectile(
                        pos=self.pos + pygame.Vector2(math.cos(shot_angle), math.sin(shot_angle)) * (self.radius + 5),
                        vel=vel,
                        kind=kind,
                        damage=projectile_damage * 0.62,
                        owner="player",
                        radius=radius,
                        color=color,
                        life=life,
                    )
                )
            return projectiles

        vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        return [
            Projectile(
                pos=self.pos + direction * (self.radius + 5),
                vel=vel,
                kind=kind,
                damage=projectile_damage,
                owner="player",
                radius=radius,
                color=color,
                life=life,
                sprite_variant=int(self.phase * 7) % 3,
            )
        ]

    def melee_targets_radius(self) -> float:
        base_radius = 82.0 + (12.0 if self.damage_timer > 0 else 0.0)
        if self.career.id == "medicina":
            # Estetoscopio con alcance ampliado sin perder el ataque en área.
            return base_radius + 48.0
        return base_radius

    def draw(
        self,
        surface: pygame.Surface,
        offset: tuple[int, int] = (0, 0),
        shake: bool = False,
    ) -> None:
        center = (int(self.pos.x + offset[0]), int(self.pos.y + offset[1]))
        if not self.alive:
            pygame.draw.circle(surface, (90, 95, 115), center, int(self.radius), 1)
            pygame.draw.line(surface, COLORS["peligro"], (center[0] - 7, center[1] - 7), (center[0] + 7, center[1] + 7), 2)
            pygame.draw.line(surface, COLORS["peligro"], (center[0] - 7, center[1] + 7), (center[0] + 7, center[1] - 7), 2)
            message = self.death_message or f"{self.name} murió por causa desconocida"
            draw_text(surface, message, (center[0], center[1] - int(self.radius) - 24), 14, COLORS["peligro"], center=True, bold=True)
            return
        draw_sprite(
            surface,
            self.career,
            self.gender,
            center,
            int(self.radius * 2.5),
            phase=self.phase,
            invulnerable=self.invuln_timer > 0,
            shield=self.shield,
            speed=self.speed_timer > 0,
            damage=self.damage_timer > 0 or self.points_timer > 0,
            confused=False,
            slowed=False,
            use_ship=True,
        )
        # Barra de vida individual compacta, con marco por carrera y género cuando existe.
        ratio = max(0.0, min(1.0, self.hp / self.max_hp))
        bar_w = 52
        bar_h = 16
        bar_x = center[0] - bar_w // 2
        bar_y = center[1] - int(self.radius * 1.55) - bar_h + 4
        hp_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
        if not draw_health_bar(
            surface,
            hp_rect,
            self.career.id,
            self.gender,
            ratio,
            phase=self.phase,
            shield=self.shield,
            damage=self.hurt_flash > 0,
        ):
            bar_w = 38
            bar_x = center[0] - bar_w // 2
            bar_y = center[1] - int(self.radius * 1.55) - 8
            pygame.draw.rect(surface, (12, 14, 24), pygame.Rect(bar_x, bar_y, bar_w, 4))
            hp_color = (255, 92, 112) if ratio < 0.3 else (126, 232, 155)
            pygame.draw.rect(surface, hp_color, pygame.Rect(bar_x, bar_y, int(bar_w * ratio), 4))
        _ = shake


def make_player(career_id: str, gender: str, name: str, pos: pygame.Vector2) -> Player:
    return Player.create(career_id=career_id, gender=gender, name=name, pos=pos)
