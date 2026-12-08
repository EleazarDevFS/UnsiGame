"""Jefes por oleadas, fases, ataques temáticos y configuración profesores.json."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any

import pygame

from .config import COLORS, display_name, load_profesores, safe_color, safe_float, safe_int
from .effects import draw_panel, draw_text, shift_color
from .enemies import Enemy, make_enemy
from .projectiles import DamageZone, MovingWall, Projectile

RNG = random.Random()

BOSS_ATTACK_ALIASES = {
    "punteros_nulos": "punteros_nulos",
    "punteros_nulos_": "punteros_nulos",
    "puntero_nulo": "punteros_nulos",
    "punteros": "punteros_nulos",
    "ciclos_infinitos": "ciclos_infinitos",
    "formulas_espiral": "formulas_espiral",
    "formulas_en_espiral": "formulas_espiral",
    "fórmulas_espiral": "formulas_espiral",
    "formula_espiral": "formulas_espiral",
    "examen": "examen_sorpresa",
    "examen_sorpresa": "examen_sorpresa",
    "filas": "filas",
    "formatos": "formatos",
    "sellos": "sellos",
    "gauss": "gauss",
    "desviacion": "desviacion",
    "tabla": "tabla",
    "bugs": "bugs",
}


def _configs() -> list[dict[str, Any]]:
    return load_profesores().get("jefes", [])


def boss_config(boss_id: str) -> dict[str, Any]:
    for item in _configs():
        if item.get("id") == boss_id:
            return item
    return _configs()[0] if _configs() else {"id": "pvalor", "nombre": "Dr. P-Valor", "frase": "", "color": "#7ED6A5"}


def normalize_attack(name: Any) -> str:
    key = str(name or "").strip().lower().replace(" ", "_")
    key = key.replace("fórmulas", "formulas").replace("punteros_nulos", "punteros_nulos")
    return BOSS_ATTACK_ALIASES.get(key, key)


def shown_name(entry: dict[str, Any]) -> str:
    return display_name(entry)


@dataclass
class BossDialog:
    name: str
    phrase: str
    timer: float = 4.0
    max_timer: float = 4.0
    kind: str = "boss"  # boss / victory / ally
    detail: str = ""


@dataclass
class Boss:
    config: dict[str, Any]
    pos: pygame.Vector2
    hp: float
    max_hp: float
    radius: float = 44.0
    speed: float = 60.0
    attack_rate: float = 1.5
    color: tuple[int, int, int] = COLORS["peligro"]
    phase_count: int = 3
    attacks: list[str] = None  # type: ignore[assignment]
    slow_timer: float = 0.0
    confused_timer: float = 0.0
    attack_timer: float = 1.2
    spiral_angle: float = 0.0
    touch_timer: float = 0.0
    phase: int = 1
    pattern_counter: int = 0
    render_phase: float = 0.0
    id: str = "pvalor"

    def __post_init__(self) -> None:
        if self.attacks is None:
            self.attacks = ["gauss"]
        self.attacks = [normalize_attack(attack) for attack in self.attacks] or ["gauss"]
        self.phase_count = max(1, int(self.phase_count))

    @property
    def name(self) -> str:
        return shown_name(self.config)

    @property
    def nombre(self) -> str:
        return self.name

    @property
    def phrase(self) -> str:
        return str(self.config.get("frase", "") or "")

    @property
    def score(self) -> int:
        return safe_int(self.config.get("valor", self.config.get("puntos", 500)), 500, 1)

    @property
    def slowed(self) -> bool:
        return self.slow_timer > 0

    @property
    def confused(self) -> bool:
        return self.confused_timer > 0

    def display_name(self) -> str:
        return shown_name(self.config)

    def hp_ratio(self) -> float:
        return max(0.0, min(1.0, self.hp / self.max_hp if self.max_hp else 0.0))

    def update_phase(self) -> None:
        progress = 1.0 - self.hp_ratio()
        self.phase = max(1, min(self.phase_count, 1 + int(progress * self.phase_count)))
        # En la última fase el jefe se vuelve más insistente.
        if self.hp_ratio() <= 0.33:
            self.phase = self.phase_count

    @property
    def effective_attack_rate(self) -> float:
        return max(0.42, self.attack_rate * (1.0 - (self.phase - 1) * 0.16))

    def update(self, dt: float, game: Any) -> None:
        self.render_phase += dt
        self.slow_timer = max(0.0, self.slow_timer - dt)
        self.confused_timer = max(0.0, self.confused_timer - dt)
        self.touch_timer = max(0.0, self.touch_timer - dt)
        self.attack_timer -= dt
        self.update_phase()

        players = [player for player in game.players if player.alive]
        if not players:
            return

        target = min(players, key=lambda player: (player.pos - self.pos).length_squared()).pos
        direction = target - self.pos
        if direction.length_squared() > 1:
            direction = direction.normalize()
        else:
            direction = pygame.Vector2(1, 0)
        if self.confused_timer > 0:
            direction = direction.rotate(100)
        speed_factor = 0.45 if self.slow_timer > 0 else 1.0
        if self.confused_timer > 0:
            speed_factor *= 0.55
        # Los jefes orbitan suavemente en lugar de quedarse plantados.
        sideways = pygame.Vector2(-direction.y, direction.x) * math.sin(self.render_phase * 0.8) * 0.25
        movement = (direction + sideways).normalize() * self.speed * speed_factor * dt if (direction + sideways).length_squared() else pygame.Vector2()
        self.pos += movement
        arena = game.arena
        padding = 50
        self.pos.x = max(arena.left + padding, min(arena.right - padding, self.pos.x))
        self.pos.y = max(arena.top + padding, min(arena.bottom - padding, self.pos.y))

        if self.touch_timer <= 0:
            for player in players:
                if (player.pos - self.pos).length() < player.radius + self.radius:
                    game.hurt_player(player, 1, source=self.display_name())
                    game.effects.add_shake(1.2)
                    self.touch_timer = 0.75
            if self.touch_timer <= 0:
                self.touch_timer = 0.2

        if self.attack_timer <= 0:
            attack = self.choose_attack()
            self.fire(attack, game)
            self.pattern_counter += 1
            self.attack_timer = self.effective_attack_rate * (1.0 + 0.12 * math.sin(self.render_phase))

    def choose_attack(self) -> str:
        if not self.attacks:
            return "gauss"
        if self.id == "sinodal":
            # La última fase mezcla ataques de todos los jefes.
            if self.phase >= self.phase_count:
                pool = list(self.attacks)
            elif self.phase == 2:
                pool = list(self.attacks[len(self.attacks) // 2 :])
            else:
                pool = list(self.attacks[: max(1, len(self.attacks) // 3)])
        else:
            pool = list(self.attacks)
            if self.phase > 1:
                pool = pool + pool[-min(len(pool), self.phase - 1) :]
        return pool[self.pattern_counter % len(pool)]

    def _player_target(self, game: Any) -> pygame.Vector2:
        players = [player for player in game.players if player.alive]
        if not players:
            return self.pos + pygame.Vector2(1, 0)
        return min(players, key=lambda player: (player.pos - self.pos).length_squared()).pos

    def _spawn(
        self,
        game: Any,
        kind: str,
        vel: pygame.Vector2,
        *,
        damage: float = 1,
        radius: float = 6,
        life: float = 4.0,
        pos: pygame.Vector2 | None = None,
        color: tuple[int, int, int] | None = None,
        bounces: int = 0,
    ) -> None:
        game.enemy_projectiles.append(
            Projectile(
                pos=(pos or self.pos).copy(),
                vel=vel,
                kind=kind,
                damage=damage,
                owner="enemy",
                radius=radius,
                color=color or self.color,
                life=life,
                bounces=bounces,
                source_name=self.display_name(),
            )
        )

    def _radial(self, game: Any, kind: str, count: int, speed: float, offset: float = 0.0, damage: float = 1) -> None:
        for index in range(count):
            angle = offset + index * math.tau / count
            vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
            self._spawn(game, kind, vel, damage=damage, radius=5 if kind != "formato" else 7)

    def _spiral(self, game: Any, kind: str = "formula", count: int = 5, speed: float = 175.0) -> None:
        self.spiral_angle += 0.38 + self.phase * 0.03
        for index in range(count):
            angle = self.spiral_angle + index * math.tau / count
            vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
            self._spawn(game, kind, vel, damage=1, radius=5)

    def fire(self, attack: str, game: Any) -> None:
        attack = normalize_attack(attack)
        target = self._player_target(game)
        aim = target - self.pos
        aim = aim.normalize() if aim.length_squared() else pygame.Vector2(1, 0)
        phase_bonus = max(0, self.phase - 1)
        arena = game.arena

        if attack == "gauss":
            count = 12 + phase_bonus * 4
            # Onda tipo campana: densidad mayor cerca del objetivo.
            base_angle = math.atan2(aim.y, aim.x)
            for index in range(count):
                offset = (index - count // 2) * (0.12 + 0.02 * phase_bonus)
                angle = base_angle + offset
                speed = 175 + 90 * math.exp(-((offset / 0.45) ** 2))
                vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
                self._spawn(game, "gauss", vel, radius=5)
        elif attack == "desviacion":
            count = 5 + phase_bonus
            for index in range(count):
                angle = math.atan2(aim.y, aim.x) + (index - count // 2) * 0.16
                vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * 190
                self._spawn(game, "desviacion", vel, radius=6, bounces=3 + phase_bonus)
        elif attack == "tabla":
            zones = 3 + phase_bonus
            for _ in range(zones):
                pos = pygame.Vector2(
                    RNG.uniform(arena.left + 70, arena.right - 70),
                    RNG.uniform(arena.top + 70, arena.bottom - 70),
                )
                game.zones.append(
                    DamageZone(
                        pos=pos,
                        radius=64 + 8 * phase_bonus,
                        duration=1.35,
                        dps=22 + phase_bonus * 3,
                        affects="players",
                        color=self.color,
                        kind="tabla",
                        active_after=0.72,
                        source_index=-1,
                        source_name=self.display_name(),
                        non_lethal=self.id == "pvalor",
                    )
                )
        elif attack == "bugs":
            count = 2 + phase_bonus
            for index in range(count):
                angle = index * math.tau / count
                pos = self.pos + pygame.Vector2(math.cos(angle), math.sin(angle)) * (self.radius + 12)
                bug = make_enemy("bug", pos, wave_scale_hp=1 + phase_bonus * 0.12, mini=self.phase < 3 and index > 1)
                bug.speed *= 1 + phase_bonus * 0.08
                game.enemies.append(bug)
            self._radial(game, "bug", 6 + phase_bonus * 2, 150, damage=1)
        elif attack == "punteros_nulos":
            players = [player for player in game.players if player.alive]
            if players:
                victim = RNG.choice(players)
                old_pos = victim.pos.copy()
                victim.pos = pygame.Vector2(
                    RNG.uniform(arena.left + 50, arena.right - 50),
                    RNG.uniform(arena.top + 50, arena.bottom - 50),
                )
                game.effects.spawn_burst(old_pos, self.color, 10, 120)
                game.effects.spawn_burst(victim.pos, self.color, 10, 120)
                game.effects.spawn_floating(victim.pos, "NULL", self.color)
            self._radial(game, "puntero_nulo", 8 + phase_bonus * 3, 145)
        elif attack == "ciclos_infinitos":
            self._spiral(game, "bug", count=4 + phase_bonus * 2, speed=170 + phase_bonus * 15)
            self._spiral(game, "formula", count=3 + phase_bonus, speed=130 + phase_bonus * 12)
        elif attack in {"formulas_espiral", "formula_espiral", "formulas_en_espiral"}:
            self._spiral(game, "formula", count=5 + phase_bonus * 2, speed=180 + phase_bonus * 12)
        elif attack == "examen_sorpresa":
            count = 4 + phase_bonus * 2
            for _ in range(count):
                pos = pygame.Vector2(
                    RNG.uniform(arena.left, arena.right),
                    RNG.uniform(arena.top, arena.bottom),
                )
                shot_target = self._player_target(game)
                direction = shot_target - pos
                direction = direction.normalize() if direction.length_squared() else pygame.Vector2(1, 0)
                self._spawn(game, "examen", direction * (190 + phase_bonus * 20), pos=pos, radius=7, life=3.5)
            game.effects.spawn_floating(self.pos, "¡Examen sorpresa!", self.color)
        elif attack in {"formatos", "formato"}:
            count = 6 + phase_bonus * 3
            for index in range(count):
                angle = index * math.tau / count + self.render_phase * 0.2
                vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * (160 + phase_bonus * 15)
                self._spawn(game, "formato", vel, radius=7)
        elif attack in {"sellos", "sello"}:
            count = 8 + phase_bonus * 2
            base_angle = math.atan2(aim.y, aim.x)
            for index in range(count):
                angle = base_angle + (index - count // 2) * 0.14
                vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * 210
                self._spawn(game, "sello", vel, radius=6)
        elif attack == "filas":
            orientation = self.pattern_counter % 2
            if orientation == 0:
                # Muro horizontal con hueco; avanza hacia abajo/arriba.
                gap_x = RNG.uniform(arena.left + 80, arena.right - 80)
                y = arena.top - 30 if self.pattern_counter % 4 < 2 else arena.bottom + 30
                x_positions = [arena.left + i * (arena.width / 5) for i in range(1, 5)]
                for x in x_positions:
                    if abs(x - gap_x) < 10:
                        continue
                    game.walls.append(
                        MovingWall(
                            pos=pygame.Vector2(x, y),
                            size=(54, 34),
                            vel=pygame.Vector2(0, 105 + phase_bonus * 18 if y < arena.top else -(105 + phase_bonus * 18)),
                            life=4.5,
                            color=self.color,
                            kind="fila",
                            source_name=self.display_name(),
                        )
                    )
            else:
                x = arena.left - 30 if self.pattern_counter % 4 < 2 else arena.right + 30
                y_positions = [arena.top + i * (arena.height / 5) for i in range(1, 5)]
                for y in y_positions:
                    game.walls.append(
                        MovingWall(
                            pos=pygame.Vector2(x, y),
                            size=(34, 54),
                            vel=pygame.Vector2(105 + phase_bonus * 18 if x < arena.left else -(105 + phase_bonus * 18), 0),
                            life=4.5,
                            color=self.color,
                            kind="fila",
                            source_name=self.display_name(),
                        )
                    )
        else:
            # Alias robustos para configuraciones personalizadas.
            self._radial(game, "formato", 8, 170)

    def draw(self, surface: pygame.Surface, offset: tuple[int, int] = (0, 0)) -> None:
        x = int(self.pos.x + offset[0])
        y = int(self.pos.y + offset[1])
        radius = int(self.radius)
        color = self.color
        dark = shift_color(color, -45)
        light = shift_color(color, 50)
        phase = self.render_phase
        pulse = int(math.sin(phase * 4) * 3)

        shadow = pygame.Rect(0, 0, radius * 2, radius // 2)
        shadow.center = (x, y + radius - 3)
        pygame.draw.ellipse(surface, COLORS["sombra"], shadow)

        # Cuerpo grande de jefe, silueta por id; todo abstracto y sin assets.
        if self.id == "segfault":
            rect = pygame.Rect(0, 0, radius * 2 + pulse, radius * 2 + pulse)
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=8)
            pygame.draw.rect(surface, dark, rect, 3, border_radius=8)
            for row in range(3):
                pygame.draw.line(surface, light, (rect.left + 8, rect.top + 12 + row * 12), (rect.right - 8, rect.top + 12 + row * 12), 2)
            draw_text(surface, "</>", rect.center, 22, COLORS["sombra"], center=True, shadow=False)
        elif self.id == "formula":
            points = [(x, y - radius - pulse), (x + radius, y), (x, y + radius + pulse), (x - radius, y)]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, dark, points, 3)
            draw_text(surface, "Σ", (x, y - 3), 32, COLORS["sombra"], center=True, shadow=False)
        elif self.id == "burocracia":
            rect = pygame.Rect(0, 0, radius * 2, int(radius * 2.1))
            rect.center = (x, y)
            pygame.draw.rect(surface, color, rect, border_radius=5)
            pygame.draw.rect(surface, dark, rect, 3, border_radius=5)
            for row in range(4):
                pygame.draw.line(surface, shift_color(color, -30), (rect.left + 9, rect.top + 18 + row * 12), (rect.right - 9, rect.top + 18 + row * 12), 1)
            pygame.draw.circle(surface, light, (rect.right - 14, rect.top + 12), 7)
            pygame.draw.line(surface, dark, (rect.right - 17, rect.top + 12), (rect.right - 12, rect.top + 17), 2)
        elif self.id == "sinodal":
            outer = radius + 8 + pulse
            pygame.draw.circle(surface, shift_color(color, -25), (x, y), outer)
            pygame.draw.circle(surface, color, (x, y), radius)
            pygame.draw.circle(surface, dark, (x, y), radius, 3)
            for angle in range(0, 360, 45):
                rad = math.radians(angle) + phase * 0.15
                p1 = (x + int(math.cos(rad) * radius), y + int(math.sin(rad) * radius))
                p2 = (x + int(math.cos(rad) * (radius + 10)), y + int(math.sin(rad) * (radius + 10)))
                pygame.draw.line(surface, light, p1, p2, 2)
            draw_text(surface, "FINAL", (x, y - 3), 18, COLORS["sombra"], center=True, shadow=False)
        else:  # pvalor
            rect = pygame.Rect(0, 0, radius * 2 + pulse, radius * 2 + pulse)
            rect.center = (x, y)
            pygame.draw.ellipse(surface, color, rect)
            pygame.draw.ellipse(surface, dark, rect, 3)
            for curve in (-1, 0, 1):
                points = []
                for step in range(24):
                    px = rect.left + step * rect.width / 23
                    py = rect.centery + curve * 8 + math.sin(step * 0.45 + phase) * 5
                    points.append((int(px), int(py)))
                if len(points) > 1:
                    pygame.draw.lines(surface, shift_color(color, -55), False, points, 1)
            draw_text(surface, "p", (x, y - 3), 30, COLORS["sombra"], center=True, shadow=False)

        if self.slowed:
            pygame.draw.circle(surface, (150, 195, 255), (x, y), radius + 8, 2)
        if self.confused:
            draw_text(surface, "¿?", (x + radius + 8, y - radius), 20, COLORS["acento"], center=True)


def make_boss(wave: int, bounds: pygame.Rect | None = None) -> Boss:
    """Crea el jefe para una oleada múltiplo de cinco; rota cada aparición."""
    configs = _configs()
    if not configs:
        configs = [{"id": "pvalor", "nombre": "Dr. P-Valor", "frase": "", "color": "#FFFFFF", "vida": 300}]
    arena = bounds or pygame.Rect(20, 90, 1240, 590)
    final = wave >= 20 and any(item.get("id") == "sinodal" for item in configs)

    if final:
        config = next(item for item in configs if item.get("id") == "sinodal")
    else:
        boss_number = max(1, wave // 5)
        # En la oleada 20 entra el jefe final; antes rota sin repetirlo antes.
        rotation = [item for item in configs if item.get("id") != "sinodal"] or configs
        config = rotation[(boss_number - 1) % len(rotation)]
        if wave == 20 and any(item.get("id") == "sinodal" for item in configs):
            config = next(item for item in configs if item.get("id") == "sinodal")

    base_hp = safe_float(config.get("vida", config.get("hp", 300)), 300, 50)
    occurrence = max(1, wave // 5)
    scale = 1.0 if final or wave == 20 else 1.0 + min(0.45, occurrence * 0.035)
    if wave == 20:
        scale = 1.15
    max_hp = base_hp * scale
    if final:
        max_hp *= 1.12
    speed = safe_float(config.get("velocidad", config.get("speed", 60)), 60, 5, 180)
    attack_rate = safe_float(config.get("ataque_velocidad", config.get("ataque", 1.5)), 1.5, 0.35, 5)
    color = safe_color(config.get("color"), COLORS["peligro"])
    raw_attacks = config.get("ataques", config.get("attacks", ["gauss"]))
    if isinstance(raw_attacks, str):
        raw_attacks = [raw_attacks]
    if not isinstance(raw_attacks, list):
        raw_attacks = ["gauss"]
    attacks = [normalize_attack(attack) for attack in raw_attacks if str(attack).strip()] or ["gauss"]
    phase_count = safe_int(config.get("fases", 2 if config.get("id") == "burocracia" else 3), 3, 1, 3)

    # Dificultad alta/altísima reflejada en vida y velocidad de ataque por id.
    if config.get("id") in {"pvalor", "formula"}:
        attack_rate *= 0.88
    if config.get("id") == "segfault":
        speed *= 1.08
    if config.get("id") == "sinodal":
        attack_rate *= 0.82

    return Boss(
        config=config,
        id=str(config.get("id", "pvalor")),
        pos=pygame.Vector2(arena.centerx, arena.top + 75),
        hp=max_hp,
        max_hp=max_hp,
        speed=speed,
        attack_rate=attack_rate,
        color=color,
        phase_count=phase_count,
        attacks=attacks,
        radius=48 if config.get("id") == "sinodal" else 42,
    )


def draw_boss_health(surface: pygame.Surface, boss: Boss, rect: pygame.Rect) -> None:
    """Barra de vida retro con nombre efectivo y fase."""
    name = boss.display_name()
    draw_panel(surface, rect, COLORS["panel"], boss.color, radius=6)
    draw_text(surface, name, (rect.left + 12, rect.top + 5), 20, boss.color, bold=True)
    draw_text(surface, f"Fase {boss.phase}/{boss.phase_count}", (rect.right - 12, rect.top + 8), 16, COLORS["texto_dim"], right=True)
    bar = pygame.Rect(rect.left + 12, rect.top + 30, rect.width - 24, 12)
    pygame.draw.rect(surface, COLORS["sombra"], bar)
    fill = pygame.Rect(bar.left, bar.top, int(bar.width * boss.hp_ratio()), bar.height)
    pygame.draw.rect(surface, boss.color, fill)
    pygame.draw.rect(surface, COLORS["texto"], bar, 1)


def draw_ally_dialog(surface: pygame.Surface, dialog: BossDialog, arena: pygame.Rect) -> None:
    """Aviso compacto y discreto de ayuda de aliado, sin tapar el centro del arena."""
    if dialog.timer <= 0:
        return
    ratio = max(0.0, min(1.0, dialog.timer / dialog.max_timer)) if dialog.max_timer else 0.0
    box_width = min(420, arena.width - 48)
    box = pygame.Rect(0, 0, box_width, 52)
    box.centerx = arena.centerx
    box.top = arena.top + 8
    draw_panel(surface, box, COLORS["panel"], COLORS["panel_claro"], radius=5, width=1)

    tag_x = box.left + 10
    name_x = box.left + 74
    draw_text(surface, "ALIADO", (tag_x, box.top + 7), 12, COLORS["acento"], bold=True)
    draw_text(surface, dialog.name, (name_x, box.top + 4), 15, COLORS["texto"], bold=True)
    help_detail = dialog.detail or dialog.phrase or "Recibirás ayuda"
    if not help_detail.lower().startswith(("recibirás", "recibiras", "te ayudará", "te ayudara")):
        help_detail = f"Recibirás ayuda · {help_detail}"
    if len(help_detail) > 62:
        help_detail = help_detail[:59].rstrip() + "..."
    draw_text(surface, help_detail, (name_x, box.top + 24), 12, COLORS["texto_dim"])

    timer_track = pygame.Rect(box.left + 10, box.bottom - 7, box.width - 20, 3)
    pygame.draw.rect(surface, COLORS["sombra"], timer_track)
    pygame.draw.rect(surface, COLORS["acento2"], pygame.Rect(timer_track.left, timer_track.top, int(timer_track.width * ratio), timer_track.height))


def draw_boss_dialog(surface: pygame.Surface, dialog: BossDialog, arena: pygame.Rect) -> None:
    """Cuadro de diálogo retro al aparecer; incluye apodo efectivo."""
    if dialog.timer <= 0:
        return
    ratio = max(0.0, min(1.0, dialog.timer / dialog.max_timer))
    box_width = min(880, arena.width - 60)
    box = pygame.Rect(0, 0, box_width, 112)
    box.center = arena.center
    box.top = arena.top + 24
    draw_panel(surface, box, COLORS["panel"], COLORS["acento"], radius=8, width=3)
    tag = {"boss": "JEFE", "victory": "¡APROBADO!", "ally": "ALIADO"}.get(dialog.kind, "JEFE")
    draw_text(surface, tag, (box.left + 18, box.top + 10), 18, COLORS["acento"], bold=True)
    draw_text(surface, dialog.name, (box.left + 105, box.top + 8), 23, COLORS["texto"], bold=True)
    draw_text(surface, dialog.phrase, (box.left + 18, box.top + 42), 22, COLORS["texto_dim"])
    # Barra de tiempo del diálogo, estilo caja de texto retro.
    pygame.draw.rect(surface, COLORS["sombra"], pygame.Rect(box.left + 18, box.bottom - 15, box.width - 36, 5))
    pygame.draw.rect(surface, COLORS["acento2"], pygame.Rect(box.left + 18, box.bottom - 15, int((box.width - 36) * ratio), 5))
    pygame.draw.rect(surface, COLORS["panel_claro"], pygame.Rect(box.right - 24, box.top + 12, 8, 8))
