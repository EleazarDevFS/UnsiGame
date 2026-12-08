"""Oleadas, colisiones, poderes especiales, puntos, aliados y efectos."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any

import pygame

from .allies import Ally, ally_help_description, spawn_ally
from .animated_gif import draw_animated_gif
from .bosses import BossDialog, draw_ally_dialog, draw_boss_dialog, draw_boss_health, make_boss
from .characters import draw_sprite
from .config import BASE_DIR, COLORS, SCREEN_HEIGHT, SCREEN_WIDTH
from .effects import draw_panel, draw_text, shift_color
from .enemies import Enemy, choose_enemy_type, make_enemy, spawn_position, steer_enemy
from .player import Player
from .powerups import PowerUp, random_powerup
from .projectiles import PROJECTILE_IMPACT_CAREERS, DamageZone, MovingWall, Projectile
from .ranking import update_wave_progress
from .sound import play

RNG = random.Random()
FINAL_WAVE = 20
POWERUP_DROP_CHANCE = 0.13
ALLY_SPAWN_RANGE = (18.0, 32.0)
BACKGROUND_GIF_PATH = BASE_DIR / "assets" / "sprites" / "fondo" / "unsis_fondo_preview.gif"
KILL_COUNTER_ORDER = [
    "examen_sorpresa",
    "tarea_ultima_hora",
    "bug",
    "tramite_burocratico",
    "sueno_7am",
    "platica_larga",
    "fila",
    "proyector_dañado",
    "jefe",
]
KILL_COUNTER_LABELS = {
    "examen_sorpresa": "Examen",
    "tarea_ultima_hora": "Tarea",
    "bug": "Bug",
    "tramite_burocratico": "Trámite",
    "sueno_7am": "Sueño",
    "platica_larga": "Plática",
    "fila": "Fila",
    "proyector_dañado": "Proyector",
    "jefe": "Jefe",
}


@dataclass
class PlayerSpec:
    career_id: str
    gender: str
    name: str


class WaveGame:
    def __init__(self, specs: list[PlayerSpec], *, two_player: bool = False, arena: pygame.Rect | None = None):
        self.arena = arena or pygame.Rect(24, 88, SCREEN_WIDTH - 48, SCREEN_HEIGHT - 116)
        self.two_player = two_player or len(specs) > 1
        self.players = self._create_players(specs)
        self.enemies: list[Enemy] = []
        self.boss = None
        self.player_projectiles: list[Projectile] = []
        self.enemy_projectiles: list[Projectile] = []
        self.zones: list[DamageZone] = []
        self.walls: list[MovingWall] = []
        self.powerups: list[PowerUp] = []
        self.allies: list[Ally] = []
        self.score = 0
        self.wave = 0
        self.combo = 0
        self.combo_timer = 0.0
        self.combo_best = 0
        self.game_over = False
        self.victory = False
        self.won = False
        self.wave_spawn_queue: list[str] = []
        self.spawn_timer = 0.0
        self.spawn_interval = 0.45
        self.wave_delay = 0.0
        self.wave_message = ""
        self.wave_banner_timer = 0.0
        self.boss_dialog: BossDialog | None = None
        self.victory_banner_timer = 0.0
        self.victory_banner_name = ""
        self.ally_dialog: BossDialog | None = None
        self.ally_timer = RNG.uniform(*ALLY_SPAWN_RANGE)
        self.effects = __import__("game.effects", fromlist=["Effects"]).Effects(rng=RNG)
        self.shake_offset = (0, 0)
        self.elapsed = 0.0
        self.total_kills = 0
        self.kills_by_type: dict[str, int] = {}
        self.last_scorer = 0
        self.keyboard_only = True
        self.mouse_pos = pygame.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        # Progresión académica.
        self.path_stage = "licenciatura"  # licenciatura | maestria | doctorado
        self.milestone: str | None = None  # career_complete | maestria_complete | job_complete
        self.ending_kind = ""  # "" | "chambear" | "victory"
        base_ids = {spec.career_id for spec in specs}
        self.medicine_run = bool(base_ids) and base_ids.issubset({"medicina"})
        self.starts_as_master = bool(base_ids) and all(str(cid).startswith("maestria_") for cid in base_ids)
        self.starts_as_doctorate = bool(base_ids) and all(str(cid).startswith("doctorado_") for cid in base_ids)
        if self.starts_as_master:
            self.path_stage = "maestria"
        elif self.starts_as_doctorate:
            self.path_stage = "doctorado"
        if self.medicine_run:
            self.career_target_wave = 12
        elif self.starts_as_doctorate:
            self.career_target_wave = FINAL_WAVE
        elif self.starts_as_master:
            self.career_target_wave = 15
        else:
            self.career_target_wave = 10
        self._start_wave(1)

    def _create_players(self, specs: list[PlayerSpec]) -> list[Player]:
        if not specs:
            specs = [PlayerSpec("informatica", "h", "J1")]
        players: list[Player] = []
        center = pygame.Vector2(self.arena.centerx, self.arena.centery)
        for index, spec in enumerate(specs[:2]):
            offset = pygame.Vector2(-55 if index == 0 else 55, 0) if len(specs) > 1 else pygame.Vector2()
            players.append(Player.create(spec.career_id, spec.gender, pos=center + offset, name=spec.name or f"J{index + 1}"))
        return players

    # ---------- Oleadas ----------
    def _stage_difficulty_bonus(self) -> tuple[float, float, int]:
        """(hp_bonus, speed_bonus, extra_enemies) según etapa académica."""
        if self.path_stage == "maestria":
            return 0.55, 0.12, 6
        if self.path_stage == "doctorado":
            return 1.1, 0.20, 12
        return 0.0, 0.0, 0

    def _start_wave(self, wave: int) -> None:
        self.wave = wave
        stage_label = {
            "licenciatura": "SEMESTRE",
            "maestria": "MAESTRÍA",
            "doctorado": "DOCTORADO",
        }.get(self.path_stage, "OLEADA")
        self.wave_message = f"{stage_label} {wave}"
        self.wave_banner_timer = 1.65
        self.spawn_timer = 0.0
        self.wave_spawn_queue = []
        self.boss = None
        try:
            update_wave_progress(wave)
        except Exception:
            # El progreso nunca debe impedir jugar; score/progress es opcional.
            pass

        hp_bonus, speed_bonus, extra = self._stage_difficulty_bonus()

        if wave % 5 == 0:
            self.boss = make_boss(wave, self.arena)
            # Posgrado: jefes más duros.
            if self.boss is not None and (hp_bonus or speed_bonus):
                self.boss.max_hp = int(self.boss.max_hp * (1.0 + hp_bonus * 0.7))
                self.boss.hp = self.boss.max_hp
                self.boss.speed *= (1.0 + speed_bonus * 0.5)
                self.boss.contact_damage = max(self.boss.contact_damage, 1) + (1 if self.path_stage == "doctorado" else 0)
            name = self.boss.display_name() if self.boss else "Jefe"
            phrase = self.boss.phrase if self.boss else "..."
            self.boss_dialog = BossDialog(name=name, phrase=phrase, timer=4.0, max_timer=4.0, kind="boss")
            self.wave_message = f"JEFE: {name}"
            play("boss")
        else:
            enemy_count = min(72, 7 + wave * 3 + extra)
            hp_scale = 1.0 + min(2.4, (wave - 1) * 0.075 + hp_bonus)
            speed_scale = 1.0 + min(0.75, (wave - 1) * 0.018 + speed_bonus)
            self.spawn_interval = max(0.12, 0.55 - wave * 0.012 - (0.04 if self.path_stage != "licenciatura" else 0.0))
            # Guardar escala en atributos para usarla al sacar de la cola.
            self._wave_hp_scale = hp_scale
            self._wave_speed_scale = speed_scale
            for _ in range(enemy_count):
                self.wave_spawn_queue.append(choose_enemy_type(wave, RNG))
            play("wave")

        self.effects.spawn_floating(pygame.Vector2(self.arena.centerx, self.arena.top + 45), self.wave_message, COLORS["acento"], size=28)

    def _spawn_queued_enemy(self) -> None:
        if not self.wave_spawn_queue:
            return
        type_id = self.wave_spawn_queue.pop(0)
        pos = spawn_position(self.arena, RNG)
        enemy = make_enemy(
            type_id,
            pos,
            wave_scale_hp=getattr(self, "_wave_hp_scale", 1.0),
            wave_scale_speed=getattr(self, "_wave_speed_scale", 1.0),
        )
        self.enemies.append(enemy)

    def _wave_clear(self) -> bool:
        return not self.wave_spawn_queue and not self.enemies and self.boss is None

    def _finish_wave(self) -> None:
        # Medicina: carrera completa en 12 semestres.
        if self.medicine_run and self.wave >= 12:
            self._win()
            return

        # No medicina: hitos de progresión académica.
        if not self.medicine_run:
            if self.path_stage == "licenciatura" and self.wave >= 10:
                self._trigger_milestone("career_complete", "¡Carrera terminada!")
                return
            if self.path_stage == "maestria" and self.wave >= 15:
                self._trigger_milestone("maestria_complete", "¡Maestría terminada!")
                return
            if self.path_stage == "doctorado" and self.wave >= FINAL_WAVE and self._wave_was_boss:
                self._win()
                return

        cleared_wave = self.wave
        self.victory_banner_timer = max(self.victory_banner_timer, 0.01)
        self.wave_delay = 1.45
        self.wave_message = f"¡Semestre {cleared_wave} superado!"
        self.effects.spawn_floating(pygame.Vector2(self.arena.centerx, self.arena.centery), self.wave_message, COLORS["curacion"], size=30)
        if self.wave % 5 == 0:
            self.victory_banner_name = self.victory_banner_name or "Jefe"
            self.victory_banner_timer = 3.0
            self.effects.spawn_floating(pygame.Vector2(self.arena.centerx, self.arena.centery + 40), "¡Aprobado con 6!", COLORS["acento"], size=34)

    @property
    def _wave_was_boss(self) -> bool:
        return (self.wave % 5) == 0

    def _trigger_milestone(self, milestone: str, message: str) -> None:
        self.milestone = milestone
        self.wave_delay = 0.0
        self.wave_message = message
        self.victory_banner_name = message
        self.victory_banner_timer = 2.4
        self.effects.spawn_floating(pygame.Vector2(self.arena.centerx, self.arena.centery), message, COLORS["acento"], size=30)
        self.effects.spawn_burst(pygame.Vector2(self.arena.centerx, self.arena.centery), COLORS["acento"], 45, 240, 0.8)
        play("victory")

    def continue_after_choice(self, *, stage: str, career_id: str | None = None, gender: str | None = None) -> None:
        """Continúa la partida tras elegir maestría/doctorado."""
        if career_id:
            from .characters import career_by_id
            new_career = career_by_id(career_id)
            for player in self.players:
                player.career = new_career
                if gender:
                    player.gender = gender
                # Mantener progreso de vida pero ajustar máximo al nuevo personaje.
                old_ratio = player.hp / player.max_hp if player.max_hp else 1.0
                player.max_hp = new_career.max_hp
                player.hp = max(1, min(player.max_hp, math.ceil(player.max_hp * max(0.45, old_ratio))))
                player.base_speed = new_career.speed
                player.speed = new_career.speed
                player.attack_cooldown = new_career.attack_cooldown
                player.special_cooldown = new_career.special_cooldown
                player.special_timer = min(player.special_timer, player.special_cooldown)
                # Revive disponible si el nuevo personaje lo soporta.
                if new_career.special_id == "reanimacion" and not player.revived_once:
                    player.revive_available = True
        self.path_stage = stage
        self.milestone = None
        self.wave_delay = 0.8
        # Ajustar objetivo visual; la siguiente oleada avanza desde la actual.
        next_wave = self.wave + 1
        self.wave_message = "¡Nuevo camino!"
        self.effects.spawn_floating(pygame.Vector2(self.arena.centerx, self.arena.centery), self.wave_message, COLORS["acento2"], size=28)
        # Arrancar siguiente oleada tras delay.
        self._pending_next_wave = next_wave
        play("confirm")

    def _advance_wave(self) -> None:
        # Determinar si la oleada terminada era jefe antes de reiniciar boss.
        if self.medicine_run and self.wave >= 12:
            self._win()
            return
        if (not self.medicine_run) and self.path_stage == "doctorado" and self.wave >= FINAL_WAVE and self.wave % 5 == 0:
            self._win()
            return
        pending = getattr(self, "_pending_next_wave", None)
        if pending is not None:
            self._pending_next_wave = None
            self._start_wave(pending)
            return
        next_wave = self.wave + 1
        self._start_wave(next_wave)

    def _win(self) -> None:
        self.victory = True
        self.won = True
        self.game_over = True
        self.victory_banner_timer = 4.0
        self.victory_banner_name = self.victory_banner_name or "El Sinodal Implacable"
        self.effects.spawn_burst(pygame.Vector2(self.arena.centerx, self.arena.centery), COLORS["acento"], 80, 300, 1.0)
        self.effects.add_shake(4)
        play("victory")

    # ---------- Daño y puntuación ----------
    @property
    def combo_multiplier(self) -> int:
        return max(1, min(4, 1 + self.combo // 5))

    @property
    def points_multiplier(self) -> float:
        return max((player.points_multiplier for player in self.players if player.alive), default=1.0)

    def _register_kill(self, scorer: Player | None, enemy: Enemy | None = None, base_score: int = 10, pos: pygame.Vector2 | None = None) -> None:
        self.combo += 1
        self.combo_timer = 3.0
        self.combo_best = max(self.combo_best, self.combo)
        self.total_kills += 1
        multiplier = self.combo_multiplier
        if scorer is not None:
            multiplier = int(multiplier * scorer.points_multiplier)
        earned = max(1, int(base_score * multiplier))
        self.score += earned
        kill_pos = (pos or (enemy.pos if enemy else pygame.Vector2(self.arena.centerx, self.arena.centery))).copy()
        self.effects.spawn_floating(kill_pos, f"+{earned}", COLORS["acento"], size=20)
        if self.combo % 5 == 0:
            self.effects.spawn_floating(kill_pos + pygame.Vector2(0, -22), f"COMBO ×{self.combo_multiplier}", COLORS["acento2"], size=18)
            play("combo", 0.7)
        color = enemy.color if enemy else COLORS["acento"]
        self.effects.spawn_burst(kill_pos, color, 14, 170)
        self.effects.add_shake(0.8)
        play("hit")

    def _kill_enemy(self, enemy: Enemy, scorer: Player | None = None) -> None:
        if enemy not in self.enemies:
            return
        self.kills_by_type[enemy.type_id] = self.kills_by_type.get(enemy.type_id, 0) + 1
        self.enemies.remove(enemy)
        self._register_kill(scorer, enemy, enemy.score, enemy.pos)
        if RNG.random() < POWERUP_DROP_CHANCE:
            self.powerups.append(random_powerup(enemy.pos, RNG))
        # Bug que se multiplica: una versión pequeña al caer, nunca en cascada.
        if enemy.type_id == "bug" and enemy.can_split and not enemy.mini:
            for offset in (pygame.Vector2(-12, 0), pygame.Vector2(12, 0)):
                child = make_enemy("bug", enemy.pos + offset, mini=True)
                child.hp *= 0.8
                child.max_hp *= 0.8
                child.speed *= 1.1
                self.enemies.append(child)
        if RNG.random() < 0.012:
            ally = spawn_ally(self.arena, RNG)
            if ally:
                ally.pos = enemy.pos.copy()
                self.allies.append(ally)

    def _damage_enemy(self, enemy: Enemy, amount: float, scorer: Player | None = None) -> None:
        if amount <= 0 or enemy.killed:
            return
        was_alive = enemy.hp > 0
        enemy.hp -= amount
        if was_alive and enemy.hp <= 0:
            self._kill_enemy(enemy, scorer)
        else:
            self.effects.spawn_burst(enemy.pos, enemy.color, 2, 50, 0.18)
            play("hit", 0.35)

    def _damage_boss(self, amount: float, scorer: Player | None = None) -> None:
        if self.boss is None or amount <= 0:
            return
        self.boss.hp -= amount
        self.effects.spawn_burst(self.boss.pos, self.boss.color, 3, 55, 0.22)
        play("hit", 0.35)
        if self.boss.hp <= 0:
            boss = self.boss
            boss_name = boss.display_name()
            # Partidas cortas: el jefe cae con puntaje y cartel, no con una derrota real.
            scorer_points = int(boss.score * (scorer.points_multiplier if scorer else 1))
            self.score += scorer_points
            self.effects.spawn_floating(boss.pos, f"+{scorer_points}", COLORS["acento"], size=30)
            self.effects.spawn_floating(boss.pos + pygame.Vector2(0, -35), "¡Aprobado con 6!", COLORS["acento2"], size=32)
            self.effects.spawn_burst(boss.pos, boss.color, 55, 280, 0.85)
            self.effects.add_shake(5)
            self.boss_dialog = BossDialog(name=boss_name, phrase="¡Aprobado con 6!", timer=3.2, max_timer=3.2, kind="victory")
            self.victory_banner_name = boss_name
            self.victory_banner_timer = 3.0
            self.total_kills += 1
            self.kills_by_type["jefe"] = self.kills_by_type.get("jefe", 0) + 1
            self.boss = None
            play("boss_defeat")

    def _area_damage(self, center: pygame.Vector2, radius: float, amount: float, scorer: Player | None, *, slow: float = 0.0, confused: float = 0.0) -> None:
        for enemy in list(self.enemies):
            if enemy not in self.enemies:
                continue
            distance = (enemy.pos - center).length()
            if distance <= radius + enemy.radius:
                self._damage_enemy(enemy, amount, scorer)
                if enemy in self.enemies:
                    enemy.slow_timer = max(enemy.slow_timer, slow)
                    enemy.confused_timer = max(enemy.confused_timer, confused)
        if self.boss is not None and (self.boss.pos - center).length() <= radius + self.boss.radius:
            self.boss.slow_timer = max(self.boss.slow_timer, slow)
            self.boss.confused_timer = max(self.boss.confused_timer, confused)
            self._damage_boss(amount, scorer)

    def hurt_player(self, player: Player, amount: float = 1, source: str = "", *, non_lethal: bool = False) -> None:
        if not player.alive or amount <= 0:
            return
        if non_lethal:
            # P-Valor puede hacerte perder vida, pero no dejarte en cero por sí solo.
            if player.hp <= 1.0:
                return
            amount = min(amount, max(0.0, player.hp - 1.0))
            if amount <= 0:
                return
        was_invulnerable = player.invuln_timer > 0
        had_shield = player.shield
        if was_invulnerable:
            return
        hurt = player.hurt(amount)
        if hurt:
            self.effects.spawn_burst(player.pos, COLORS["peligro"], 12, 150, 0.45)
            self.effects.add_shake(1.5)
            play("hurt")
        elif had_shield:
            self.effects.spawn_burst(player.pos, (150, 235, 255), 14, 140, 0.45)
            self.effects.spawn_floating(player.pos, "¡Escudo!", (150, 235, 255))
            play("powerup", 0.5)
        if not player.alive:
            self._handle_death(player, source)

    def _handle_death(self, player: Player, source: str = "") -> None:
        killer = (source or "causa desconocida").strip() or "causa desconocida"
        # Reanimación de Medicina / Salud Pública: una sola vez por partida.
        if player.revive_available:
            player.revive_available = False
            player.revived_once = True
            player.revive()
            self.effects.spawn_burst(player.pos, player.career.color, 45, 240, 0.7)
            self.effects.spawn_floating(player.pos + pygame.Vector2(0, -35), "¡Reanimación!", COLORS["curacion"], size=28)
            play("ally")
            return
        player.death_source = killer
        player.death_message = f"{player.name} murió por {killer}"
        self.effects.spawn_floating(player.pos, player.death_message, COLORS["peligro"], size=18)
        if not any(other.alive for other in self.players):
            self.game_over = True
            self.won = False
            play("gameover")

    # ---------- Poderes especiales ----------
    def trigger_special(self, player_index: int = 0) -> bool:
        if player_index < 0 or player_index >= len(self.players):
            return False
        player = self.players[player_index]
        if not player.alive or player.special_timer > 0 or self.game_over:
            return False
        player.special_timer = player.special_cooldown
        special = player.career.special_id
        color = player.career.color
        center = player.pos.copy()
        scorer = player
        play("special")
        self.effects.add_shake(1.0)
        self.effects.spawn_floating(center, player.career.special_name, COLORS["acento"], size=24)

        if special == "oficio_urgente":
            for enemy in self.enemies:
                enemy.slow_timer = max(enemy.slow_timer, 3.0)
            if self.boss:
                self.boss.slow_timer = max(self.boss.slow_timer, 3.0)
            self.effects.spawn_burst(center, color, 30, 180)
        elif special == "cultivo":
            self.zones.append(DamageZone(center, radius=108, duration=5.5, dps=23, affects="enemies", color=color, kind="cultivo"))
            self.effects.spawn_burst(center, color, 30, 170)
        elif special == "inversion":
            player.points_timer = max(player.points_timer, 8.0)
            self.effects.spawn_floating(center + pygame.Vector2(0, -30), "PUNTOS ×2", COLORS["acento"], size=24)
        elif special == "botiquin":
            player.heal(4)
            for teammate in self.players:
                if teammate is not player and teammate.alive and (teammate.pos - center).length() < 150:
                    teammate.heal(1)
            self.effects.spawn_burst(center, COLORS["curacion"], 30, 160)
        elif special == "mitin":
            radius = 260.0
            for enemy in self.enemies:
                if (enemy.pos - center).length() <= radius + enemy.radius:
                    enemy.confused_timer = max(enemy.confused_timer, 4.0)
            if self.boss and (self.boss.pos - center).length() <= radius + self.boss.radius:
                self.boss.confused_timer = max(self.boss.confused_timer, 4.0)
            self.effects.spawn_burst(center, color, 35, 230)
        elif special == "ctrl_z":
            self.enemy_projectiles.clear()
            self.zones = [zone for zone in self.zones if zone.affects != "players"]
            player.invuln_timer = max(player.invuln_timer, 2.0)
            self.effects.spawn_burst(center, color, 35, 210)
        elif special == "reanimacion":
            player.heal(3)
            player.invuln_timer = max(player.invuln_timer, 1.2)
            player.shield = True
            if not player.revive_available and not player.revived_once:
                player.revive_available = True
            self.effects.spawn_burst(center, color, 30, 180)
        elif special == "dieta_balanceada":
            player.speed_timer = max(player.speed_timer, 6.0)
            player.damage_timer = max(player.damage_timer, 6.0)
            self.effects.spawn_burst(center, color, 32, 200)
        elif special == "limpieza_profunda":
            self._area_damage(center, 135, player.career.damage * 2.3 * player.damage_multiplier, scorer)
            self.effects.spawn_burst(center, color, 45, 240)
        elif special == "auditoria_total":
            self._area_damage(center, self.arena.width, player.career.damage * 2.8 * player.damage_multiplier, scorer, slow=3.0)
            player.heal(1)
            player.points_timer = max(player.points_timer, 4.0)
            self.effects.spawn_burst(center, color, 55, 300)
        elif special == "expediente_electronico":
            self.enemy_projectiles.clear()
            self.zones = [zone for zone in self.zones if zone.affects != "players"]
            for enemy in self.enemies:
                direction = center - enemy.pos
                if direction.length_squared():
                    enemy.pos += direction.normalize() * min(85, direction.length())
            self._area_damage(center, 240, player.career.damage * 2.4 * player.damage_multiplier, scorer, slow=2.0)
            player.shield = True
            self.effects.spawn_burst(center, color, 50, 260)
        elif special == "plan_maestro":
            for offset in (pygame.Vector2(-95, 0), pygame.Vector2(0, -65), pygame.Vector2(95, 0)):
                pos = center + offset
                pos.x = max(self.arena.left + 30, min(self.arena.right - 30, pos.x))
                pos.y = max(self.arena.top + 30, min(self.arena.bottom - 30, pos.y))
                self.zones.append(DamageZone(pos, radius=82, duration=5.0, dps=24, affects="enemies", color=color, kind="plan_maestro"))
            self._area_damage(center, 180, player.career.damage * player.damage_multiplier, scorer, slow=2.0)
            self.effects.spawn_burst(center, color, 45, 250)
        elif special == "vacunacion":
            player.hp = player.max_hp
            player.shield = True
            player.invuln_timer = max(player.invuln_timer, 1.5)
            player.slow_timer = 0.0
            for teammate in self.players:
                if teammate.alive:
                    teammate.heal(3)
                    teammate.shield = True
            for enemy in self.enemies:
                enemy.confused_timer = 0.0
            self._area_damage(center, 190, player.career.damage * 1.8 * player.damage_multiplier, scorer, slow=1.5)
            self.effects.spawn_burst(center, color, 50, 250)
        elif special == "gobierno_360":
            self.enemy_projectiles.clear()
            self.zones = [zone for zone in self.zones if zone.affects != "players"]
            self._area_damage(center, max(self.arena.width, self.arena.height), player.career.damage * 5.0 * player.damage_multiplier, scorer, slow=3.0, confused=2.0)
            for player_other in self.players:
                if player_other.alive:
                    player_other.hp = player_other.max_hp
                    player_other.shield = True
                    player_other.invuln_timer = max(player_other.invuln_timer, 3.0)
                    player_other.speed_timer = max(player_other.speed_timer, 8.0)
                    player_other.damage_timer = max(player_other.damage_timer, 8.0)
                    player_other.points_timer = max(player_other.points_timer, 8.0)
            self.effects.spawn_burst(center, color, 90, 350, 1.0)
            self.effects.add_shake(5)
        elif special == "descubrimiento_doctoral":
            self._area_damage(center, 260, player.career.damage * 2.6 * player.damage_multiplier, scorer, slow=2.5)
            self.zones.append(DamageZone(center, radius=150, duration=6.0, dps=30, affects="enemies", color=color, kind="descubrimiento"))
            player.heal(2)
            player.invuln_timer = max(player.invuln_timer, 1.0)
            self.effects.spawn_burst(center, color, 60, 280)
        elif special == "protocolo_cero":
            self.enemy_projectiles.clear()
            for teammate in self.players:
                if teammate.alive:
                    teammate.hp = teammate.max_hp
                    teammate.shield = True
                    teammate.invuln_timer = max(teammate.invuln_timer, 2.0)
            self._area_damage(center, 240, player.career.damage * 2.8 * player.damage_multiplier, scorer, slow=2.0, confused=1.5)
            self.effects.spawn_burst(center, color, 70, 300)
        else:  # Crecimiento seguro para poderes personalizados.
            self._area_damage(center, 120, player.career.damage * player.damage_multiplier, scorer)
        return True

    # ---------- Aliados y power-ups ----------
    def _apply_ally(self, player: Player, ally: Ally) -> None:
        effect = ally.effect
        duration = ally.duration
        name = ally.display_name()
        phrase = ally.phrase
        color = ally.color
        if effect == "invulnerable":
            player.invuln_timer = max(player.invuln_timer, duration or 5.0)
        elif effect == "curacion_velocidad":
            player.heal(ally.value or 1)
            player.speed_timer = max(player.speed_timer, duration)
        elif effect == "curacion_total":
            player.hp = player.max_hp
            for teammate in self.players:
                if teammate.alive:
                    teammate.heal(1)
        elif effect == "doble_dano":
            player.damage_timer = max(player.damage_timer, duration or 10.0)
        elif effect == "escudo":
            player.shield = True
            player.invuln_timer = max(player.invuln_timer, 0.0)
        self.effects.spawn_burst(player.pos, color, 30, 180)
        self.effects.spawn_floating(player.pos, name, color, size=22)
        self.ally_dialog = BossDialog(
            name=name,
            phrase=phrase,
            timer=3.0,
            max_timer=3.0,
            kind="ally",
            detail=ally_help_description(ally),
        )
        play("ally")

    def _apply_powerup(self, player: Player, powerup: PowerUp) -> None:
        if powerup.kind == "speed":
            player.speed_timer = max(player.speed_timer, 7.0)
            self.effects.spawn_floating(player.pos, "CAFÉ · velocidad", (197, 138, 75))
        elif powerup.kind == "health":
            player.heal(3)
            self.effects.spawn_floating(player.pos, "TORTA · vida", (255, 143, 171))
        elif powerup.kind == "invulnerable":
            player.invuln_timer = max(player.invuln_timer, 4.0)
            self.effects.spawn_floating(player.pos, "10 · invulnerable", COLORS["acento"])
        self.effects.spawn_burst(player.pos, powerup.color, 24, 170)
        play("powerup")

    # ---------- Entrada / movimiento ----------
    def _keyboard_vector(self, player_index: int) -> pygame.Vector2:
        keys = pygame.key.get_pressed()
        vector = pygame.Vector2(0, 0)
        if not keys:
            return vector
        if player_index == 0:
            if keys[pygame.K_w]:
                vector.y -= 1
            if keys[pygame.K_s]:
                vector.y += 1
            if keys[pygame.K_a]:
                vector.x -= 1
            if keys[pygame.K_d]:
                vector.x += 1
            if not self.two_player:
                if keys[pygame.K_UP]:
                    vector.y -= 1
                if keys[pygame.K_DOWN]:
                    vector.y += 1
                if keys[pygame.K_LEFT]:
                    vector.x -= 1
                if keys[pygame.K_RIGHT]:
                    vector.x += 1
        else:
            if keys[pygame.K_UP]:
                vector.y -= 1
            if keys[pygame.K_DOWN]:
                vector.y += 1
            if keys[pygame.K_LEFT]:
                vector.x -= 1
            if keys[pygame.K_RIGHT]:
                vector.x += 1
        if vector.length_squared():
            vector = vector.normalize()
        return vector

    def _joystick_vector(self, player_index: int) -> pygame.Vector2:
        vector = pygame.Vector2(0, 0)
        try:
            joysticks = pygame.joystick.get_init() and pygame.joystick.get_count()
        except pygame.error:
            joysticks = 0
        if not joysticks:
            return vector
        joystick_id = min(player_index, pygame.joystick.get_count() - 1)
        try:
            joystick = pygame.joystick.Joystick(joystick_id)
            if not joystick.get_init():
                joystick.init()
            x = joystick.get_axis(0) if joystick.get_numaxes() > 0 else 0.0
            y = joystick.get_axis(1) if joystick.get_numaxes() > 1 else 0.0
            deadzone = 0.24
            if abs(x) < deadzone:
                x = 0.0
            if abs(y) < deadzone:
                y = 0.0
            vector.x += x
            vector.y += y
            if joystick.get_numhats() > 0:
                hat_x, hat_y = joystick.get_hat(0)
                vector.x += hat_x
                vector.y -= hat_y
        except (pygame.error, ValueError):
            return pygame.Vector2(0, 0)
        if vector.length_squared() > 1:
            vector = vector.normalize()
        return vector

    def _nearest_enemy_pos(self, player: Player) -> pygame.Vector2 | None:
        candidates: list[pygame.Vector2] = [enemy.pos for enemy in self.enemies if enemy.hp > 0]
        if self.boss is not None and self.boss.hp > 0:
            candidates.append(self.boss.pos)
        if not candidates:
            return None
        return min(candidates, key=lambda pos: (pos - player.pos).length_squared())

    def _target_for(self, player: Player, player_index: int) -> pygame.Vector2:
        nearest = self._nearest_enemy_pos(player)
        if self.two_player or player.keyboard_only or self.keyboard_only or player_index != 0:
            if nearest is not None:
                return nearest
        elif player_index == 0:
            return self.mouse_pos.copy()
        if nearest is not None:
            return nearest
        if player.facing.length_squared():
            return player.pos + player.facing * 100
        return player.pos + pygame.Vector2(100, 0)

    def _melee_attack(self, player: Player) -> None:
        if not player.alive or player.attack_timer > 0:
            return
        player.attack_timer = player.attack_cooldown
        target = self._nearest_enemy_pos(player)
        if target is not None:
            direction = target - player.pos
            if direction.length_squared():
                player.facing = direction.normalize()
        is_medicina = player.career.id == "medicina"
        amount = player.career.damage * player.damage_multiplier
        if is_medicina:
            amount *= 0.55
        radius = player.melee_targets_radius()
        self._area_damage(player.pos, radius, amount, player)

        if is_medicina:
            thrown_damage = player.career.damage * player.damage_multiplier * 0.70
            direction_for_shot = player.facing.copy() if player.facing.length_squared() else pygame.Vector2(1, 0)
            if direction_for_shot.length_squared():
                direction_for_shot = direction_for_shot.normalize()
            source_index = self.players.index(player) if player in self.players else -1
            self.player_projectiles.append(
                Projectile(
                    pos=player.pos + direction_for_shot * (player.radius + 5),
                    vel=direction_for_shot * 430.0,
                    kind="medicina_estetoscopio",
                    damage=thrown_damage,
                    owner="player",
                    radius=5,
                    color=player.career.color,
                    life=1.6,
                    source_index=source_index,
                )
            )

        ring = pygame.Vector2(math.cos(player.phase * 8), math.sin(player.phase * 8)) * 12
        self.effects.spawn_burst(player.pos + ring, player.career.color, 8, 90, 0.25)
        animation_size = max(32, int(radius * 1.5))
        self.effects.spawn_sprite_animation(
            sprite="efectos/medicina_tajo.png",
            pos=player.pos,
            frames=3,
            frame_w=128,
            frame_h=128,
            life=0.24,
            size=(animation_size, animation_size),
        )
        play("shoot", 0.45)

    def _spawn_projectile_impact(self, projectile: Projectile, pos: pygame.Vector2 | None = None) -> None:
        kind = projectile.kind.lower()
        career = PROJECTILE_IMPACT_CAREERS.get(kind)
        if career is None:
            return
        self.effects.spawn_sprite_animation(
            sprite=f"impactos/{career}_impacto.png",
            pos=(pos if pos is not None else projectile.pos).copy(),
            frames=3,
            frame_w=64,
            frame_h=64,
            life=0.24,
            size=(32, 32),
        )

    def _probeta_spawn_zone(self, projectile: Projectile) -> None:
        pos = projectile.pos
        if (pos - self.arena.center).length() > max(self.arena.width, self.arena.height):
            return
        self.zones.append(DamageZone(pos.copy(), radius=38, duration=2.4, dps=13, affects="enemies", color=projectile.color, kind="probeta"))
    # ---------- Update ----------
    def update(self, dt: float) -> None:
        if self.game_over:
            self.shake_offset = self.effects.update(dt)
            self._update_dialogs(dt)
            return
        dt = max(0.0, min(0.05, dt))
        self.elapsed += dt
        self.shake_offset = self.effects.update(dt)
        self._update_dialogs(dt)
        if self.milestone is not None:
            # Pausa suave mientras el menú de elección aparece en main.
            return

        for player in self.players:
            player.update_timers(dt)
            player.keyboard_only = self.keyboard_only
            if not player.alive:
                continue
            keyboard = self._keyboard_vector(self.players.index(player))
            joystick = self._joystick_vector(self.players.index(player))
            movement = keyboard + joystick
            if movement.length_squared() > 1:
                movement = movement.normalize()
            if movement.length_squared() > 0.01:
                player.pos += movement * player.speed * dt
                player.facing = movement.normalize()
                player.pos.x = max(self.arena.left + player.radius, min(self.arena.right - player.radius, player.pos.x))
                player.pos.y = max(self.arena.top + player.radius, min(self.arena.bottom - player.radius, player.pos.y))

            target = self._target_for(player, self.players.index(player))
            if player.career.attack == "estetoscopio":
                self._melee_attack(player)
            else:
                projectiles = player.try_basic_attack(target)
                if projectiles:
                    player_index = self.players.index(player)
                    for projectile in projectiles:
                        projectile.source_index = player_index
                    self.player_projectiles.extend(projectiles)
                    play("shoot", 0.55)

        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo = 0

        # Oleada intermedia entre limpiezas.
        if self.wave_delay > 0:
            self.wave_delay -= dt
            if self.wave_delay <= 0:
                self._advance_wave()
            return

        # Spawn progresivo.
        if self.wave_spawn_queue:
            self.spawn_timer -= dt
            while self.wave_spawn_queue and self.spawn_timer <= 0:
                self._spawn_queued_enemy()
                self.spawn_timer += self.spawn_interval
            if not self.wave_spawn_queue:
                self.spawn_timer = 0.0

        living_targets = [player.pos for player in self.players if player.alive]
        if not living_targets:
            self.game_over = True
            return

        for enemy in list(self.enemies):
            if enemy not in self.enemies:
                continue
            enemy.update_timers(dt)
            steer_enemy(enemy, living_targets, dt, self.arena)
            if enemy.type_id == "proyector_dañado" and enemy.attack_timer <= 0:
                target_pos = min(living_targets, key=lambda pos: (pos - enemy.pos).length_squared())
                direction = target_pos - enemy.pos
                direction = direction.normalize() if direction.length_squared() else pygame.Vector2(1, 0)
                self.enemy_projectiles.append(
                    Projectile(
                        pos=enemy.pos + direction * (enemy.radius + 4),
                        vel=direction * (175 if not enemy.slow_timer else 95),
                        kind="formato",
                        damage=1,
                        owner="enemy",
                        radius=5,
                        color=enemy.color,
                        life=3.0,
                        source_name=enemy.name,
                    )
                )
                enemy.attack_timer = 1.65 if not enemy.confused_timer else 2.5
            if enemy.type_id == "bug" and enemy.attack_timer <= 0:
                enemy.attack_timer = 5.0
            for player in self.players:
                if not player.alive:
                    continue
                if (player.pos - enemy.pos).length() < player.radius + enemy.radius:
                    if enemy.touch_timer <= 0:
                        self.hurt_player(player, enemy.damage, source=enemy.name)
                        enemy.touch_timer = enemy.type.touch_cooldown
                        enemy.attack_timer = max(enemy.attack_timer, enemy.type.touch_cooldown)

        if self.boss is not None:
            self.boss.update(dt, self)

        for projectile in list(self.player_projectiles):
            if not projectile.update(dt, self.arena):
                self.player_projectiles.remove(projectile)
                if projectile.kind == "probeta":
                    self._probeta_spawn_zone(projectile)
                continue
            hit = False
            # Los proyectiles pueden salir de arena; vida útil los limpia.
            for enemy in list(self.enemies):
                if enemy not in self.enemies:
                    continue
                if (enemy.pos - projectile.pos).length() <= enemy.radius + projectile.radius:
                    self._damage_enemy(enemy, projectile.damage, self._scorer_for_projectile(projectile))
                    self._spawn_projectile_impact(projectile, enemy.pos)
                    if projectile.kind == "probeta":
                        self._probeta_spawn_zone(projectile)
                    if not projectile.piercing:
                        if projectile in self.player_projectiles:
                            self.player_projectiles.remove(projectile)
                        hit = True
                        break
            if hit:
                continue
            if self.boss is not None and (self.boss.pos - projectile.pos).length() <= self.boss.radius + projectile.radius:
                boss_pos = self.boss.pos.copy()
                self._damage_boss(projectile.damage, self._scorer_for_projectile(projectile))
                self._spawn_projectile_impact(projectile, boss_pos)
                if projectile.kind == "probeta":
                    self._probeta_spawn_zone(projectile)
                if projectile in self.player_projectiles:
                    self.player_projectiles.remove(projectile)

        for projectile in list(self.enemy_projectiles):
            if not projectile.update(dt, self.arena):
                self.enemy_projectiles.remove(projectile)
                continue
            for player in self.players:
                if not player.alive:
                    continue
                if (player.pos - projectile.pos).length() <= player.radius + projectile.radius:
                    killer = projectile.source_name or "Proyectil enemigo"
                    attack = projectile.kind.replace("_", " ") if projectile.kind else ""
                    source = f"{killer} · {attack}" if attack else killer
                    self.hurt_player(player, projectile.damage, source=source)
                    if projectile in self.enemy_projectiles:
                        self.enemy_projectiles.remove(projectile)
                    break

        for zone in list(self.zones):
            zone_alive = zone.update(dt)
            if zone.active:
                if zone.tick_timer <= 0:
                    amount = zone.dps * zone.tick_interval
                    if zone.affects == "players":
                        for player in self.players:
                            if player.alive and (player.pos - zone.pos).length() <= zone.radius + player.radius:
                                kind_label = zone.kind.replace("_", " ")
                                killer = zone.source_name or kind_label or "trampa"
                                source = f"{killer} · {kind_label}" if zone.source_name and kind_label else killer
                                self.hurt_player(player, amount, source=source, non_lethal=zone.non_lethal)
                    else:
                        scorer = self.players[0] if self.players else None
                        for enemy in list(self.enemies):
                            if enemy in self.enemies and (enemy.pos - zone.pos).length() <= zone.radius + enemy.radius:
                                self._damage_enemy(enemy, amount, scorer)
                        if self.boss is not None and (self.boss.pos - zone.pos).length() <= zone.radius + self.boss.radius:
                            self._damage_boss(amount, scorer)
                    zone.tick_timer += zone.tick_interval
            if not zone_alive:
                self.zones.remove(zone)

        for wall in list(self.walls):
            if not wall.update(dt, self.arena):
                self.walls.remove(wall)
                continue
            for player in self.players:
                if player.alive and wall.rect.colliderect(player.pos.x - player.radius, player.pos.y - player.radius, player.radius * 2, player.radius * 2):
                    if wall.kind == "fila":
                        kind_label = wall.kind.replace("_", " ")
                        killer = wall.source_name or kind_label or "fila"
                        source = f"{killer} · {kind_label}" if wall.source_name and kind_label else killer
                        self.hurt_player(player, 1, source=source)
                        # Empuje leve para esquivar muros móviles.
                        center = pygame.Vector2(wall.rect.center)
                        direction = player.pos - center
                        if direction.length_squared():
                            player.pos += direction.normalize() * 18

        for powerup in list(self.powerups):
            if not powerup.update(dt):
                self.powerups.remove(powerup)
                continue
            for player in self.players:
                if player.alive and (player.pos - powerup.pos).length() <= player.radius + powerup.radius:
                    self._apply_powerup(player, powerup)
                    if powerup in self.powerups:
                        self.powerups.remove(powerup)
                    break

        for ally in list(self.allies):
            if not ally.update(dt):
                self.allies.remove(ally)
                continue
            for player in self.players:
                if player.alive and (player.pos - ally.pos).length() <= player.radius + ally.radius:
                    self._apply_ally(player, ally)
                    if ally in self.allies:
                        self.allies.remove(ally)
                    break

        # Aliados aleatorios independientes de kills.
        self.ally_timer -= dt
        if self.ally_timer <= 0:
            ally = spawn_ally(self.arena, RNG)
            if ally:
                self.allies.append(ally)
            self.ally_timer = RNG.uniform(*ALLY_SPAWN_RANGE)

        if self.milestone is None and self._wave_clear() and self.wave_delay <= 0:
            if self.wave % 5 == 0:
                self.victory_banner_name = self.victory_banner_name or "Jefe"
                self.victory_banner_timer = max(self.victory_banner_timer, 0.1)
            self._finish_wave()

    def _scorer_for_projectile(self, projectile: Projectile) -> Player | None:
        if not self.players:
            return None
        source_index = max(0, min(len(self.players) - 1, projectile.source_index)) if projectile.source_index >= 0 else 0
        return self.players[source_index]

    def _update_dialogs(self, dt: float) -> None:
        if self.boss_dialog:
            self.boss_dialog.timer -= dt
            if self.boss_dialog.timer <= 0:
                self.boss_dialog = None
        if self.victory_banner_timer > 0:
            self.victory_banner_timer -= dt
        if self.ally_dialog:
            self.ally_dialog.timer -= dt
            if self.ally_dialog.timer <= 0:
                self.ally_dialog = None
        if self.wave_banner_timer > 0:
            self.wave_banner_timer -= dt

    # ---------- Dibujo ----------
    def draw(self, surface: pygame.Surface, offset: tuple[int, int] | None = None) -> None:
        shake = offset if offset is not None else self.shake_offset
        # Fondo retro por oleada.
        surface.fill(COLORS["fondo"])
        arena_shifted = self.arena.move(shake)
        background_drawn = draw_animated_gif(surface, BACKGROUND_GIF_PATH, arena_shifted, self.elapsed, dim_alpha=45)
        if not background_drawn:
            pygame.draw.rect(surface, COLORS["fondo2"], arena_shifted, border_radius=10)
            grid_color = shift_color(COLORS["fondo2"], 12)
            grid_spacing = 48
            for x in range(self.arena.left, self.arena.right, grid_spacing):
                pygame.draw.line(surface, grid_color, (x + shake[0], self.arena.top + shake[1]), (x + shake[0], self.arena.bottom + shake[1]), 1)
            for y in range(self.arena.top, self.arena.bottom, grid_spacing):
                pygame.draw.line(surface, grid_color, (self.arena.left + shake[0], y + shake[1]), (self.arena.right + shake[0], y + shake[1]), 1)
        pygame.draw.rect(surface, COLORS["panel_claro"], arena_shifted, 2, border_radius=10)

        for zone in self.zones:
            zone.draw(surface, shake)
        for powerup in self.powerups:
            powerup.draw(surface, shake)
        for ally in self.allies:
            ally.draw(surface, shake)
        for enemy in self.enemies:
            enemy.draw(surface, shake)
        if self.boss is not None:
            self.boss.draw(surface, shake)
        for projectile in self.player_projectiles:
            projectile.draw(surface, shake)
        for projectile in self.enemy_projectiles:
            projectile.draw(surface, shake)
        for wall in self.walls:
            wall.draw(surface, shake)
        for player in self.players:
            player.draw(surface, shake)
        self.effects.draw(surface, shake)

        # HUD superior. 
        hud = pygame.Rect(24, 12, SCREEN_WIDTH - 48, 104)
        draw_panel(surface, hud, COLORS["panel"], COLORS["panel_claro"], radius=8)
        stage_label = {"licenciatura": "SEM", "maestria": "MAESTRÍA", "doctorado": "DOCTORADO"}.get(self.path_stage, "OLEADA")
        draw_text(surface, f"{stage_label} {self.wave}", (hud.left + 14, hud.top + 13), 22, COLORS["acento"], bold=True)
        draw_text(surface, f"PUNTAJE {int(self.score)}", (hud.centerx, hud.top + 14), 23, COLORS["texto"], center=True, bold=True)
        if self.combo > 1:
            draw_text(surface, f"COMBO {self.combo} ×{self.combo_multiplier}", (hud.right - 14, hud.top + 10), 19, COLORS["acento2"], right=True, bold=True)
        else:
            draw_text(surface, "R reinicio", (hud.right - 14, hud.top + 17), 16, COLORS["texto_dim"], right=True)

        self._draw_kill_counters(surface, hud)

        # Barras individuales + cooldown especial. 
        self._draw_player_status(surface, hud)

        if self.boss is not None:
            boss_rect = pygame.Rect(SCREEN_WIDTH // 2 - 360, SCREEN_HEIGHT - 58, 720, 48)
            draw_boss_health(surface, self.boss, boss_rect)
        elif self.wave_banner_timer > 0:
            banner_rect = pygame.Rect(SCREEN_WIDTH // 2 - 250, self.arena.top + 18, 500, 52)
            draw_panel(surface, banner_rect, COLORS["panel"], COLORS["acento"], radius=8)
            draw_text(surface, self.wave_message, banner_rect.center, 24, COLORS["acento"], center=True, bold=True)

        if self.boss_dialog:
            draw_boss_dialog(surface, self.boss_dialog, self.arena)
        if self.victory_banner_timer > 0:
            banner = pygame.Rect(0, 0, min(760, SCREEN_WIDTH - 80), 92)
            banner.center = self.arena.center
            draw_panel(surface, banner, COLORS["panel"], COLORS["acento"], radius=10, width=3)
            draw_text(surface, "¡Aprobado con 6!", (banner.centerx, banner.top + 22), 32, COLORS["acento"], center=True, bold=True)
            draw_text(surface, self.victory_banner_name, (banner.centerx, banner.top + 58), 21, COLORS["texto"], center=True)
        if self.ally_dialog:
            draw_ally_dialog(surface, self.ally_dialog, self.arena)

    def _draw_kill_counters(self, surface: pygame.Surface, hud: pygame.Rect) -> None:
        """Contadores acumulados por tipo de enemigo + total de bajas."""
        kills_by_type = getattr(self, "kills_by_type", {})
        total_kills = max(self.total_kills, sum(kills_by_type.values()))
        draw_text(surface, f"BAJAS {total_kills}", (hud.left + 14, hud.top + 42), 13, COLORS["peligro"], bold=True)
        cell_w = (hud.width - 28) // 4
        # Rejilla compacta de 4×3 para los 8 enemigos + jefe, con nombre corto + contador.
        for index, type_id in enumerate(KILL_COUNTER_ORDER):
            column = index % 4
            row = index // 4
            x = hud.left + 14 + column * cell_w
            y = hud.top + 58 + row * 14
            label = KILL_COUNTER_LABELS.get(type_id, type_id)
            count = kills_by_type.get(type_id, 0)
            draw_text(surface, f"{label} {count}", (x, y), 12, COLORS["texto"] if count else COLORS["texto_dim"])

    def _draw_player_status(self, surface: pygame.Surface, hud: pygame.Rect) -> None:
        """Barras de vida + especial compactas dentro del HUD superior."""
        count = len(self.players)
        if not count:
            return
        # Las barras van en una segunda pantalla de HUD inferior para no tapar el juego.
        panel = pygame.Rect(24, SCREEN_HEIGHT - 54, SCREEN_WIDTH - 48, 44)
        draw_panel(surface, panel, COLORS["panel"], COLORS["panel_claro"], radius=8)
        slot_w = panel.width // count
        for index, player in enumerate(self.players):
            x = panel.left + index * slot_w + 10
            y = panel.top + 8
            name = f"{player.name} {player.career.name[:18]}"
            draw_text(surface, name, (x, y - 1), 14, player.career.color, bold=True)
            hp_ratio = max(0.0, min(1.0, player.hp / player.max_hp))
            hp_bar = pygame.Rect(x, y + 15, min(150, slot_w - 175), 8)
            pygame.draw.rect(surface, COLORS["sombra"], hp_bar)
            hp_color = COLORS["peligro"] if hp_ratio < 0.3 else COLORS["curacion"]
            pygame.draw.rect(surface, hp_color, pygame.Rect(hp_bar.left, hp_bar.top, int(hp_bar.width * hp_ratio), hp_bar.height))
            pygame.draw.rect(surface, COLORS["texto_dim"], hp_bar, 1)
            draw_text(surface, f"{max(0, math.ceil(player.hp))}/{player.max_hp}", (hp_bar.right + 5, hp_bar.top - 4), 13, COLORS["texto"])
            cooldown_ratio = 1.0 - max(0.0, min(1.0, player.special_timer / player.special_cooldown if player.special_cooldown else 1.0))
            cooldown_bar = pygame.Rect(hp_bar.right + 38, hp_bar.top, min(95, slot_w - 240), 8)
            if cooldown_bar.width > 12:
                pygame.draw.rect(surface, COLORS["sombra"], cooldown_bar)
                pygame.draw.rect(surface, player.career.color if cooldown_ratio >= 1 else COLORS["panel_claro"], pygame.Rect(cooldown_bar.left, cooldown_bar.top, int(cooldown_bar.width * cooldown_ratio), cooldown_bar.height))
                draw_text(surface, "ESPACIO" if index == 0 else "ENTER", (cooldown_bar.left, cooldown_bar.top + 10), 10, COLORS["texto_dim"])
            if player.shield:
                draw_text(surface, "ESCUDO", (x + slot_w - 90, y - 1), 12, (150, 235, 255), bold=True)
            elif player.damage_timer > 0:
                draw_text(surface, "DAÑO ×2", (x + slot_w - 90, y - 1), 12, COLORS["acento"], bold=True)
            elif player.points_timer > 0:
                draw_text(surface, "PUNTOS ×2", (x + slot_w - 90, y - 1), 12, COLORS["acento"], bold=True)
        _ = hud


def create_player_specs(selections: list[dict[str, str]], two_player: bool = False) -> list[PlayerSpec]:
    specs = [PlayerSpec(career_id=item.get("career_id", "informatica"), gender=item.get("gender", "h"), name=item.get("name", f"J{i + 1}")) for i, item in enumerate(selections)]
    if not specs:
        specs = [PlayerSpec("informatica", "h", "J1")]
    return specs[:2] if two_player else specs[:1]


def draw_career_preview(surface: pygame.Surface, career_id: str, gender: str, center: tuple[int, int], size: int = 52) -> None:
    from .characters import career_by_id

    draw_sprite(surface, career_by_id(career_id), gender, center, size, phase=0.3)
