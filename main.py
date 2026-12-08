"""UnsiGame · Sobrevive el Semestre.

Arcade retro universitario para kermés UNSIS. Sprites v2 incluidos.
Ejecuta: python main.py
"""
from __future__ import annotations

import random
import sys

import pygame

from game.characters import BASE_CAREERS, Career, visible_careers
from game.config import (
    CONSEJOS_SEMESTRE,
    COLORS,
    FPS,
    KONAMI_SEQUENCE,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SUBTITLE,
    TITLE,
)
from game.game import PlayerSpec, WaveGame
from game.ranking import (
    add_score,
    grant_achievement,
    load_progress,
    load_scores,
    secrets_unlocked,
    unlock_konami,
)
from game.screens import (
    draw_attract,
    draw_career,
    draw_game_over,
    draw_gender,
    draw_loading,
    draw_scanlines,
    draw_title,
)
from game.sound import init_sound, play

LOADING = "loading"
TITLE_STATE = "title"
GENDER = "gender"
CAREER = "career"
GAME = "game"
GAME_OVER = "game_over"
ATTRACT = "attract"

CONFIRM_KEYS = {pygame.K_RETURN, pygame.K_KP_ENTER}
LEFT_KEYS = {pygame.K_LEFT, pygame.K_a}
RIGHT_KEYS = {pygame.K_RIGHT, pygame.K_d}
UP_KEYS = {pygame.K_UP, pygame.K_w}
DOWN_KEYS = {pygame.K_DOWN, pygame.K_s}
MOVE_KEYS = LEFT_KEYS | RIGHT_KEYS | UP_KEYS | DOWN_KEYS

JOY_CONFIRM_BUTTONS = {0, 1, 7, 9}
JOY_BACK_BUTTONS = {6, 8}


class UnsiGame:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(f"{TITLE} — {SUBTITLE}")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.fullscreen = False

        init_sound()
        self._init_joysticks()

        self.state = LOADING
        self.elapsed = 0.0
        self.loading_timer = 0.0
        self.loading_tip = random.choice(CONSEJOS_SEMESTRE)
        self.message = ""
        self.message_timer = 0.0
        self.idle_timer = 0.0
        self.attract_elapsed = 0.0
        self.konami_buffer: list[str] = []
        self.konami_message = ""

        self.two_player = False
        self.player_index = 0
        self.completed_selections: list[dict[str, str]] = []
        self.last_selections: list[dict[str, str]] = []
        self.active_gender = "h"
        self.gender_index = 0
        self.career_index = 0
        self.wave_game: WaveGame | None = None

        # Resultado para Game Over / ranking.
        self.final_score = 0
        self.final_wave = 1
        self.final_career = ""
        self.final_won = False
        self.final_achievement = False
        self.final_two_player = False
        self.initials = ["A", "A", "A"]
        self.active_slot = 0
        self.submitted = False
        self.final_ranking = load_scores()
        self.prior_ranking = list(self.final_ranking)

    # ---------- Infraestructura ----------
    def _init_joysticks(self) -> None:
        try:
            pygame.joystick.init()
            count = pygame.joystick.get_count()
            for joystick_id in range(count):
                try:
                    joystick = pygame.joystick.Joystick(joystick_id)
                    joystick.init()
                except pygame.error:
                    pass
        except pygame.error:
            pass

    def note_activity(self) -> None:
        self.idle_timer = 0.0
        if self.state == ATTRACT:
            self.state = TITLE_STATE
            self.message = ""
            play("select", 0.4)

    def toggle_fullscreen(self) -> None:
        try:
            self.fullscreen = not self.fullscreen
            flags = pygame.FULLSCREEN if self.fullscreen else 0
            pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
        except pygame.error:
            self.fullscreen = not self.fullscreen
            self.message = "No se pudo cambiar pantalla completa."
            self.message_timer = 2.0

    def reset_to_title(self) -> None:
        self.state = TITLE_STATE
        self.idle_timer = 0.0
        self.wave_game = None
        self.message = ""
        self.message_timer = 0.0
        self.konami_buffer.clear()
        self.final_ranking = load_scores()
        play("select", 0.5)

    def shutdown(self) -> None:
        self.running = False

    # ---------- Selección y partida ----------
    def begin_selection(self, two_player: bool = False) -> None:
        self.two_player = two_player
        self.player_index = 0
        self.completed_selections = []
        self.active_gender = "h"
        self.gender_index = 0
        self.career_index = 0
        self.state = GENDER
        self.message = ""
        play("confirm")

    @property
    def player_number(self) -> int:
        return self.player_index + 1

    @property
    def player_name(self) -> str:
        return f"J{self.player_index + 1}"

    @property
    def careers(self) -> list[Career]:
        return visible_careers(secrets_unlocked())

    def choose_gender(self, gender: str) -> None:
        self.active_gender = "m" if gender == "m" else "h"
        self.career_index = 0
        self.state = CAREER
        play("confirm")

    def choose_career(self, career_id: str) -> None:
        selection = {
            "career_id": career_id,
            "gender": self.active_gender,
            "name": self.player_name,
        }
        self.completed_selections.append(selection)
        play("confirm")
        if self.two_player and self.player_index == 0:
            self.player_index = 1
            self.active_gender = "h"
            self.gender_index = 0
            self.career_index = 0
            self.state = GENDER
        else:
            self.start_game(self.completed_selections)

    def start_game(self, selections: list[dict[str, str]]) -> None:
        self.last_selections = [dict(item) for item in selections] or [{"career_id": "informatica", "gender": "h", "name": "J1"}]
        player_specs = [
            PlayerSpec(
                career_id=item.get("career_id", "informatica"),
                gender=item.get("gender", "h"),
                name=item.get("name", f"J{index + 1}"),
            )
            for index, item in enumerate(self.last_selections[:2])
        ]
        self.wave_game = WaveGame(player_specs, two_player=self.two_player)
        self.wave_game.keyboard_only = True
        self.wave_game.mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        self.state = GAME
        self.message = ""
        play("wave")

    def quick_restart(self) -> None:
        """R: reinicio rápido. En menú vuelve al inicio; en partida reusa personajes."""
        play("confirm", 0.6)
        if self.state in {GAME, GAME_OVER} and self.last_selections:
            self.start_game(self.last_selections)
        elif self.state in {GAME, GAME_OVER}:
            self.reset_to_title()
        else:
            self.reset_to_title()

    def _end_game(self) -> None:
        if self.wave_game is None:
            self.reset_to_title()
            return
        game = self.wave_game
        self.final_score = int(game.score)
        self.final_wave = max(1, int(game.wave))
        self.final_won = bool(game.won or game.victory)
        names = [player.career.name for player in game.players]
        self.final_career = " + ".join(dict.fromkeys(names))[:60]
        self.final_two_player = len(game.players) > 1
        # Logro: ganar con exactamente 1 de vida (o menos de 1 con vida interna fraccionaria, sin ser 0).
        self.final_achievement = self.final_won and any(0 < player.hp <= 1 for player in game.players if player.alive)
        if self.final_achievement:
            grant_achievement("aprobado_extraordinario")
        self.initials = ["A", "A", "A"]
        self.active_slot = 0
        self.submitted = False
        self.prior_ranking = load_scores()
        self.final_ranking = list(self.prior_ranking)
        self.state = GAME_OVER
        self.message = "¡Aprobado en extraordinario!" if self.final_achievement else ""

    def submit_score(self) -> None:
        if self.submitted:
            return
        initials = "".join(self.initials[:3]).upper()
        self.final_ranking = add_score(
            initials,
            self.final_score,
            self.final_wave,
            self.final_career,
            two_player=self.final_two_player,
            won=self.final_won,
            achievement=self.final_achievement,
        )
        self.submitted = True
        play("confirm")

    def _type_initial(self, letter: str) -> None:
        if self.submitted:
            return
        letter = letter.upper()
        if len(letter) == 1 and "A" <= letter <= "Z":
            self.initials[self.active_slot] = letter
            self.active_slot = min(2, self.active_slot + 1)
            play("select", 0.4)

    # ---------- Eventos ----------
    def handle_event(self, event: pygame.event.Event) -> None:
        self.note_activity()
        if event.type == pygame.QUIT:
            self.shutdown()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.toggle_fullscreen()
            return
        if event.type == pygame.MOUSEMOTION and self.wave_game is not None:
            self.wave_game.mouse_pos = pygame.Vector2(event.pos)
            self.wave_game.keyboard_only = False
        if event.type == pygame.MOUSEBUTTONDOWN and self.wave_game is not None:
            self.wave_game.mouse_pos = pygame.Vector2(event.pos)
            self.wave_game.keyboard_only = False

        if event.type == pygame.KEYDOWN:
            if self.state == GAME_OVER:
                self._handle_game_over_key(event)
                return
            if event.key == pygame.K_r:
                self.quick_restart()
                return

        if event.type == pygame.JOYBUTTONDOWN:
            self._handle_joystick_button(event)
            return
        if event.type == pygame.JOYHATMOTION:
            self._handle_joystick_hat(event)
            return

        if self.state == LOADING:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.shutdown()
                elif event.key in CONFIRM_KEYS:
                    self.state = TITLE_STATE
                    self.idle_timer = 0.0
                elif event.key == pygame.K_r:
                    self.quick_restart()
            return
        if self.state in {TITLE_STATE, ATTRACT}:
            self._handle_title_key(event)
            return
        if self.state == GENDER:
            self._handle_gender_key(event)
            return
        if self.state == CAREER:
            self._handle_career_key(event)
            return
        if self.state == GAME:
            self._handle_game_key(event)
            return

    def _handle_title_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if self.state == ATTRACT:
            self.state = TITLE_STATE
            self.idle_timer = 0.0
            return
        key = event.key
        if key == pygame.K_ESCAPE:
            self.shutdown()
            return
        if key in CONFIRM_KEYS:
            self.begin_selection(two_player=False)
            return
        if key in {pygame.K_2, pygame.K_c}:
            self.begin_selection(two_player=True)
            return
        if key == pygame.K_r:
            self.quick_restart()
            return

        konami_key = _konami_key(event)
        if konami_key:
            self.konami_buffer.append(konami_key)
            self.konami_buffer = self.konami_buffer[-len(KONAMI_SEQUENCE) :]
            if self.konami_buffer == KONAMI_SEQUENCE:
                unlock_konami()
                self.message = "¡Código Konami! Posgrados desbloqueados."
                self.message_timer = 4.0
                self.konami_message = self.message
                self.konami_buffer.clear()
                play("victory")
            elif KONAMI_SEQUENCE[: len(self.konami_buffer)] == self.konami_buffer:
                pass
            else:
                # Conservar un sufijo que todavía puede completar Konami.
                for start in range(1, len(self.konami_buffer)):
                    suffix = self.konami_buffer[start:]
                    if KONAMI_SEQUENCE[: len(suffix)] == suffix:
                        self.konami_buffer = suffix
                        break
                else:
                    self.konami_buffer.clear()

    def _handle_gender_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.shutdown()
            return
        if event.key in LEFT_KEYS or event.key in UP_KEYS:
            self.gender_index = (self.gender_index - 1) % 2
            play("select", 0.4)
        elif event.key in RIGHT_KEYS or event.key in DOWN_KEYS:
            self.gender_index = (self.gender_index + 1) % 2
            play("select", 0.4)
        elif event.key in CONFIRM_KEYS:
            self.choose_gender("m" if self.gender_index == 1 else "h")
        elif event.key in {pygame.K_h, pygame.K_m}:
            choose_m = event.key == pygame.K_m
            self.gender_index = 1 if choose_m else 0
            self.choose_gender("m" if choose_m else "h")

    def _handle_career_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.shutdown()
            return
        careers = self.careers
        if not careers:
            return
        self.career_index %= len(careers)
        if event.key in LEFT_KEYS or event.key in UP_KEYS:
            self.career_index = (self.career_index - 1) % len(careers)
            play("select", 0.4)
        elif event.key in RIGHT_KEYS or event.key in DOWN_KEYS:
            self.career_index = (self.career_index + 1) % len(careers)
            play("select", 0.4)
        elif event.key in CONFIRM_KEYS:
            self.choose_career(careers[self.career_index].id)
        elif event.key == pygame.K_PAGEUP:
            self.career_index = max(0, self.career_index - 4)
        elif event.key == pygame.K_PAGEDOWN:
            self.career_index = min(len(careers) - 1, self.career_index + 4)

    def _handle_game_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN or self.wave_game is None:
            return
        if event.key == pygame.K_ESCAPE:
            self.reset_to_title()
            return
        if event.key in MOVE_KEYS:
            self.wave_game.keyboard_only = True
        if event.key == pygame.K_SPACE:
            self.wave_game.trigger_special(0)
        elif len(self.wave_game.players) > 1 and event.key in CONFIRM_KEYS:
            self.wave_game.trigger_special(1)
        elif event.key in CONFIRM_KEYS and not self.two_player:
            # ENTER también es ataque/special innecesario; no secuestra el disparo automático.
            pass

    def _handle_game_over_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        key = event.key
        if key == pygame.K_ESCAPE:
            self.reset_to_title()
            return
        if key == pygame.K_r:
            if self.submitted:
                self.quick_restart()
            else:
                self._type_initial("R")
            return
        if self.submitted:
            if key in CONFIRM_KEYS:
                self.reset_to_title()
                return
            return
        if key in CONFIRM_KEYS:
            self.submit_score()
            return
        if key == pygame.K_LEFT:
            self.active_slot = max(0, self.active_slot - 1)
            return
        if key == pygame.K_RIGHT:
            self.active_slot = min(2, self.active_slot + 1)
            return
        if key == pygame.K_UP:
            current = self.initials[self.active_slot]
            self.initials[self.active_slot] = "A" if current == "Z" else chr(ord(current) + 1)
            return
        if key == pygame.K_DOWN:
            current = self.initials[self.active_slot]
            self.initials[self.active_slot] = "Z" if current == "A" else chr(ord(current) - 1)
            return
        if key == pygame.K_BACKSPACE:
            self.active_slot = max(0, self.active_slot - 1)
            self.initials[self.active_slot] = "A"
            return
        if key == pygame.K_SPACE:
            return
        letter = event.unicode.upper() if event.unicode else pygame.key.name(key).upper()
        if letter == "RETURN":
            return
        self._type_initial(letter[:1])

    def _handle_joystick_button(self, event: pygame.event.Event) -> None:
        button = int(getattr(event, "button", -1))
        if self.state == LOADING:
            if button in JOY_CONFIRM_BUTTONS:
                self.state = TITLE_STATE
            elif button in JOY_BACK_BUTTONS:
                self.shutdown()
            return
        if self.state == GAME_OVER:
            if button in JOY_CONFIRM_BUTTONS:
                if self.submitted:
                    self.reset_to_title()
                else:
                    self.submit_score()
            elif button in JOY_BACK_BUTTONS:
                self.reset_to_title()
            return
        if self.state in {TITLE_STATE, ATTRACT}:
            if button in JOY_CONFIRM_BUTTONS:
                if self.state == ATTRACT:
                    self.state = TITLE_STATE
                else:
                    self.begin_selection(two_player=False)
            elif button in JOY_BACK_BUTTONS:
                self.shutdown()
            elif button in {4, 5}:
                self.two_player = not self.two_player
            return
        if self.state == GENDER:
            if button in JOY_CONFIRM_BUTTONS:
                self.choose_gender("m" if self.gender_index == 1 else "h")
            elif button in JOY_BACK_BUTTONS:
                self.shutdown()
            return
        if self.state == CAREER:
            careers = self.careers
            if not careers:
                return
            if button in JOY_CONFIRM_BUTTONS:
                self.career_index %= len(careers)
                self.choose_career(careers[self.career_index].id)
            elif button in JOY_BACK_BUTTONS:
                self.state = GENDER
            return
        if self.state == GAME and self.wave_game is not None:
            if button in {0, 1, 2, 3, 7, 9}:
                player_index = 1 if len(self.wave_game.players) > 1 and button in {3, 9} and self.two_player else 0
                self.wave_game.trigger_special(player_index)
            elif button in JOY_BACK_BUTTONS:
                self.reset_to_title()

    def _handle_joystick_hat(self, event: pygame.event.Event) -> None:
        value = getattr(event, "value", (0, 0))
        hat_x, hat_y = int(value[0]), int(value[1])
        if self.state == GENDER:
            if hat_x or hat_y:
                self.gender_index = (self.gender_index + (1 if hat_x > 0 or hat_y < 0 else -1)) % 2
        elif self.state == CAREER:
            careers = self.careers
            if careers:
                self.career_index %= len(careers)
                if hat_x < 0 or hat_y > 0:
                    self.career_index = (self.career_index - 1) % len(careers)
                elif hat_x > 0 or hat_y < 0:
                    self.career_index = (self.career_index + 1) % len(careers)
        elif self.state in {TITLE_STATE, ATTRACT} and (hat_x or hat_y):
            self.note_activity()

    # ---------- Update / render ----------
    def update(self, dt: float) -> None:
        self.elapsed += dt
        self.message_timer = max(0.0, self.message_timer - dt)
        if self.message_timer <= 0 and self.message and self.state == TITLE_STATE:
            self.message = ""

        if self.state == LOADING:
            self.loading_timer += dt
            if self.loading_timer >= 1.25:
                self.state = TITLE_STATE
                self.idle_timer = 0.0
            return

        if self.state == TITLE_STATE:
            self.idle_timer += dt
            if self.idle_timer >= 30.0:
                self.state = ATTRACT
                self.attract_elapsed = 0.0
                play("select", 0.4)
            return

        if self.state == ATTRACT:
            self.attract_elapsed += dt
            return

        if self.state == GAME:
            if self.wave_game is None:
                self.reset_to_title()
                return
            self.wave_game.update(dt)
            if self.wave_game.game_over:
                self._end_game()
            return

    def render(self) -> None:
        screen = self.screen
        if self.state == LOADING:
            draw_loading(screen, self.loading_timer, self.loading_tip, min(1.0, self.loading_timer / 1.25))
        elif self.state == TITLE_STATE:
            draw_title(
                screen,
                self.elapsed,
                self.final_ranking if self.final_ranking else load_scores(),
                secrets_unlocked=secrets_unlocked(),
                two_player=self.two_player,
                message=self.message or _progress_message(),
                idle_timer=self.idle_timer,
                attract_in=max(0.0, 30.0 - self.idle_timer),
            )
        elif self.state == ATTRACT:
            draw_attract(screen, self.attract_elapsed, load_scores(), secrets_unlocked())
        elif self.state == GENDER:
            draw_gender(
                screen,
                self.elapsed,
                self.gender_index,
                self.player_number,
                player_name=self.player_name,
                message=self.message,
            )
        elif self.state == CAREER:
            draw_career(
                screen,
                self.elapsed,
                self.careers,
                self.career_index,
                self.active_gender,
                secrets_unlocked=secrets_unlocked(),
                player_number=self.player_number,
                message=self.message,
            )
        elif self.state == GAME and self.wave_game is not None:
            self.wave_game.draw(screen, self.wave_game.shake_offset)
            draw_scanlines(screen)
        elif self.state == GAME_OVER:
            draw_game_over(
                screen,
                self.elapsed,
                score=self.final_score,
                wave=self.final_wave,
                initials=self.initials,
                active_slot=self.active_slot,
                career=self.final_career,
                two_player=self.final_two_player,
                won=self.final_won,
                submitted=self.submitted,
                ranking=self.final_ranking if self.submitted else self.prior_ranking,
                achievement=self.final_achievement,
                message=self.message or ("¡Guardado!" if self.submitted else "Escribe tus 3 iniciales."),
            )
        else:
            draw_title(screen, self.elapsed, load_scores(), secrets_unlocked=secrets_unlocked())

        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                self.handle_event(event)
                if not self.running:
                    break
            if self.running:
                self.update(min(dt, 0.05))
                self.render()
        pygame.quit()


def _progress_message() -> str:
    progress = load_progress()
    if progress.get("secrets_unlocked") or progress.get("konami_unlocked") or progress.get("max_wave_reached", 1) >= 10:
        return "Posgrados desbloqueados. ¡Elige tu investigación!"
    return ""


def _konami_key(event: pygame.event.Event) -> str | None:
    if event.type != pygame.KEYDOWN:
        return None
    key = event.key
    mapping = {
        pygame.K_UP: "up",
        pygame.K_DOWN: "down",
        pygame.K_LEFT: "left",
        pygame.K_RIGHT: "right",
        pygame.K_b: "b",
        pygame.K_a: "a",
    }
    return mapping.get(key)


def main() -> None:
    UnsiGame().run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)
