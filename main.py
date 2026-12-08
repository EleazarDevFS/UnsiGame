"""UnsiGame · Sobrevive el Semestre.

Arcade retro universitario para kermés UNSIS. Sprites v2 incluidos.
Ejecuta: python main.py
"""
from __future__ import annotations

import random
import sys

import pygame

from game.characters import BASE_CAREERS, Career, doctorates, masters, visible_careers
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
    MAX_NAME_LENGTH,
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
    draw_home_button,
    draw_home_confirm,
    draw_loading,
    draw_path_choice,
    draw_postgrad_career,
    draw_scanlines,
    draw_title,
    draw_level,
    draw_mode_selection,
    home_button_rect,
    home_confirm_no_rect,
    home_confirm_yes_rect,
)
from game.sound import init_sound, play

LOADING = "loading"
TITLE_STATE = "title"
GENDER = "gender"
CAREER = "career"
GAME = "game"
GAME_OVER = "game_over"
ATTRACT = "attract"
PATH_CHOICE = "path_choice"
POSTGRAD_CAREER = "postgrad_career"
LEVEL = "level"
MODE_SELECTION = "mode_selection"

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
        # Progresión académica (maestría/doctorado/chambear).
        self.path_choice_index = 0
        self.path_choice_options: list[tuple[str, str]] = []
        self.path_choice_title = ""
        self.path_choice_prompt = ""
        self.postgrad_stage = "maestria"  # maestria | doctorado
        # Nuevo: nivel de juego al inicio.
        self.level_index = 0
        self.level_options: list[tuple[str, str]] = []
        self.level_title = ""
        self.level_prompt = ""
        self.level_stage = "licenciatura"  # licenciatura | maestria | doctorado
        # Modo de juego.
        self.mode_index = 0
        self.mode_options: list[tuple[str, str]] = []
        self.mode_title = ""
        self.mode_prompt = ""

        # Resultado para Game Over / ranking.
        self.final_score = 0
        self.final_wave = 1
        self.final_career = ""
        self.final_won = False
        self.final_achievement = False
        self.final_two_player = False
        self.final_death_summary = ""
        self.score_name = ""
        self.score_career = ""
        self.score_career_index = 0
        self.score_editing_career = False
        self.submitted = False
        self.confirm_home = False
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
        self.confirm_home = False
        self.idle_timer = 0.0
        self.wave_game = None
        self.message = ""
        self.message_timer = 0.0
        self.konami_buffer.clear()
        self.final_ranking = load_scores()
        play("select", 0.5)

    def request_home(self) -> None:
        """Pedir confirmación antes de volver al inicio; ESC y el botón comparten esta ruta."""
        if self.state == TITLE_STATE:
            return
        self.confirm_home = True
        play("select", 0.4)

    def cancel_home(self) -> None:
        self.confirm_home = False
        play("select", 0.4)

    def go_home(self) -> None:
        self.reset_to_title()

    def shutdown(self) -> None:
        self.running = False
        self.confirm_home = False

    # ---------- Selección y partida ----------
    def begin_selection(self, two_player: bool = False) -> None:
        self.two_player = two_player
        self.player_index = 0
        self.completed_selections = []
        self.active_gender = "h"
        self.gender_index = 0
        self.career_index = 0
        self.level_index = 0
        self.level_options = []
        self.level_title = ""
        self.level_prompt = ""
        self.mode_index = 0
        self.mode_options = []
        self.mode_title = ""
        self.mode_prompt = ""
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
        # Aplicar el nivel de juego seleccionado al inicio.
        self.wave_game.path_stage = self.level_stage
        self.state = GAME
        self.message = ""
        play("wave")

    def quick_restart(self) -> None:
        """R: reinicio rápido. En menú vuelve al inicio; en partida reusa personajes."""
        self.confirm_home = False
        play("confirm", 0.6)
        if self.state in {GAME, GAME_OVER, PATH_CHOICE, POSTGRAD_CAREER} and self.last_selections:
            self.start_game(self.last_selections)
        elif self.state in {GAME, GAME_OVER, PATH_CHOICE, POSTGRAD_CAREER}:
            self.reset_to_title()
        else:
            self.reset_to_title()

    def _open_path_choice(self, milestone: str) -> None:
        self.path_choice_index = 0
        if milestone == "career_complete":
            self.path_choice_title = "¡Carrera terminada!"
            self.path_choice_prompt = "Terminaste los 10 semestres. ¿Qué quieres hacer ahora?"
            self.path_choice_options = [
                ("maestria", "Hacer maestría"),
                ("chambear", "Chambear"),
            ]
        elif milestone == "maestria_complete":
            self.path_choice_title = "¡Maestría terminada!"
            self.path_choice_prompt = "Ya acabaste la maestría. ¿Quieres seguir estudiando o ir a trabajar?"
            self.path_choice_options = [
                ("doctorado", "Hacer doctorado"),
                ("chambear", "Chambear"),
            ]
        else:
            # Fallback seguro.
            self.path_choice_title = "Siguiente paso"
            self.path_choice_prompt = "Elige tu siguiente camino."
            self.path_choice_options = [("chambear", "Chambear")]
        self.state = PATH_CHOICE
        play("confirm")

    def _apply_path_choice(self) -> None:
        if not self.path_choice_options:
            return
        choice = self.path_choice_options[self.path_choice_index][0]
        if choice == "chambear":
            self._end_game_job()
            return
        if choice in {"maestria", "doctorado"}:
            self.postgrad_stage = choice
            self.career_index = 0
            self.state = POSTGRAD_CAREER
            self.message = ""
            play("confirm")
            return

    def postgrad_careers(self) -> list[Career]:
        return masters() if self.postgrad_stage == "maestria" else doctorates()

    def choose_postgrad_career(self, career_id: str) -> None:
        if self.wave_game is None:
            self.reset_to_title()
            return
        # Mantener género actual del jugador 1.
        gender = self.active_gender
        self.wave_game.continue_after_choice(stage=self.postgrad_stage, career_id=career_id, gender=gender)
        # Actualizar selección guardada para reinicio rápido.
        if self.last_selections:
            self.last_selections[0]["career_id"] = career_id
            self.last_selections[0]["gender"] = gender
        self.state = GAME
        self.message = ""
        play("wave")

    def _end_game_job(self) -> None:
        """Final alternativo: te vas a chambear."""
        if self.wave_game is None:
            self.reset_to_title()
            return
        game = self.wave_game
        game.milestone = None
        game.game_over = True
        game.won = True
        game.victory = True
        game.ending_kind = "chambear"
        # Bono por terminar carrera/maestría y salir a trabajar.
        game.score += 1500 if game.path_stage == "maestria" else 800
        self.final_score = int(game.score)
        self.final_wave = max(1, int(game.wave))
        self.final_won = True
        names = [player.career.name for player in game.players]
        unique_names = list(dict.fromkeys(names))
        self.final_career = " + ".join(unique_names)[:60]
        self.final_two_player = len(game.players) > 1
        self.final_death_summary = "Te graduaste y te fuiste a chambear. Final estable."
        self.final_achievement = False
        self.score_name = ""
        self.score_career = unique_names[0] if unique_names else (self.final_career or "Equipo")
        self.score_editing_career = False
        options = self.score_career_options()
        self.score_career_index = options.index(self.score_career) if self.score_career in options else 0
        self.submitted = False
        self.prior_ranking = load_scores()
        self.final_ranking = list(self.prior_ranking)
        self.state = GAME_OVER
        self.message = "¡Te fuiste a chambear!"

    def _end_game(self) -> None:
        if self.wave_game is None:
            self.reset_to_title()
            return
        game = self.wave_game
        self.final_score = int(game.score)
        self.final_wave = max(1, int(game.wave))
        self.final_won = bool(game.won or game.victory)
        names = [player.career.name for player in game.players]
        unique_names = list(dict.fromkeys(names))
        self.final_career = " + ".join(unique_names)[:60]
        self.final_two_player = len(game.players) > 1
        deaths = [player.death_message or f"{player.name} murió por causa desconocida" for player in game.players if not player.alive]
        self.final_death_summary = "; ".join(deaths)[:240]
        # Logro: ganar con exactamente 1 de vida (o menos de 1 con vida interna fraccionaria, sin ser 0).
        self.final_achievement = self.final_won and any(0 < player.hp <= 1 for player in game.players if player.alive)
        if self.final_achievement:
            grant_achievement("aprobado_extraordinario")
        self.score_name = ""
        self.score_career = unique_names[0] if unique_names else (self.final_career or "Equipo")
        self.score_editing_career = False
        options = self.score_career_options()
        self.score_career_index = options.index(self.score_career) if self.score_career in options else 0
        self.submitted = False
        self.prior_ranking = load_scores()
        self.final_ranking = list(self.prior_ranking)
        self.state = GAME_OVER
        self.message = "¡Aprobado en extraordinario!" if self.final_achievement else ""

    def score_career_options(self) -> list[str]:
        options = [career.name for career in BASE_CAREERS]
        options.extend(career.name for career in visible_careers(secrets_unlocked()) if career.name not in options)
        if self.score_career and self.score_career not in options:
            options.append(self.score_career)
        return list(dict.fromkeys(options))

    def _cycle_score_career(self, delta: int) -> None:
        options = self.score_career_options()
        if not options:
            return
        current = options.index(self.score_career) if self.score_career in options else self.score_career_index
        self.score_career_index = (current + delta) % len(options)
        self.score_career = options[self.score_career_index]
        play("select", 0.4)

    def submit_score(self) -> None:
        if self.submitted:
            return
        name = self.score_name.strip() or "Jugador"
        score_career = self.score_career.strip() or self.final_career or "Equipo"
        self.score_name = name
        self.score_career = score_career
        self.final_ranking = add_score(
            name,
            self.final_score,
            self.final_wave,
            score_career,
            two_player=self.final_two_player,
            won=self.final_won,
            achievement=self.final_achievement,
        )
        self.submitted = True
        play("confirm")

    def _append_score_name(self, text: str) -> None:
        if self.submitted or self.score_editing_career or not text:
            return
        if len(self.score_name) >= MAX_NAME_LENGTH:
            return
        if text.isprintable():
            self.score_name = (self.score_name + text)[:MAX_NAME_LENGTH]

    # ---------- Eventos ----------
    def handle_event(self, event: pygame.event.Event) -> None:
        # Evaluar ATTRACT antes de note_activity(), que por sí sola vuelve al título.
        if self.state == ATTRACT and not self.confirm_home:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.request_home()
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and home_button_rect().collidepoint(event.pos):
                self.request_home()
                return

        if event.type == pygame.QUIT:
            self.shutdown()
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.toggle_fullscreen()
            return

        if self.confirm_home:
            self._handle_confirm_home_event(event)
            return

        # Solo procesar clics de mouse en pantallas de selección (no durante el juego)
        if self.state != GAME or self.wave_game is None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Primero verificamos los botones de modo/nivel (están al final de la pantalla)
                clicked = False
                
                if self.state == MODE_SELECTION:
                    # Botones de navegación en modo selección - puestos abajo
                    back_rect = pygame.Rect(50, SCREEN_HEIGHT - 60, 120, 38)
                    forward_rect = pygame.Rect(SCREEN_WIDTH - 170, SCREEN_HEIGHT - 60, 120, 38)
                    if back_rect.collidepoint(event.pos):
                        self.state = GENDER
                        play("back")
                        clicked = True
                    elif forward_rect.collidepoint(event.pos):
                        choice = self.mode_options[self.mode_index][0]
                        if choice == "historia":
                            self.state = CAREER
                        else:
                            self.state = LEVEL
                            self._init_level_options()
                        play("confirm")
                        clicked = True
                
                if self.state == LEVEL and not clicked:
                    # Botones de navegación en nivel selection - puestos abajo
                    back_rect = pygame.Rect(50, SCREEN_HEIGHT - 60, 120, 38)
                    forward_rect = pygame.Rect(SCREEN_WIDTH - 170, SCREEN_HEIGHT - 60, 120, 38)
                    if back_rect.collidepoint(event.pos):
                        self.state = MODE_SELECTION
                        play("back")
                        clicked = True
                    elif forward_rect.collidepoint(event.pos):
                        choice = self.level_options[self.level_index][0]
                        self.level_stage = choice
                        self.state = CAREER
                        play("confirm")
                        clicked = True
                
                # Botón de home solo si no fue un clic en modo/nivel
                if not clicked and self.state != TITLE_STATE and home_button_rect().collidepoint(event.pos):
                    self.request_home()
                    clicked = True

        self.note_activity()
        # Durante el juego, el mouse solo mueve la posición pero no controle al jugador
        # (se mantiene keyboard_only = True por defecto)
        if event.type == pygame.MOUSEMOTION and self.wave_game is not None and self.state == GAME:
            self.wave_game.mouse_pos = pygame.Vector2(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and self.wave_game is not None and self.state == GAME:
            # Durante el juego, click del mouse no hace nada paraforzar teclado
            pass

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
                    self.request_home()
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
        if self.state == MODE_SELECTION:
            self._handle_mode_key(event)
            return
        if self.state == CAREER:
            self._handle_career_key(event)
            return
        if self.state == PATH_CHOICE:
            self._handle_path_choice_key(event)
            return
        if self.state == POSTGRAD_CAREER:
            self._handle_postgrad_career_key(event)
            return
        if self.state == LEVEL:
            self._handle_level_key(event)
            return
        if self.state == GAME:
            self._handle_game_key(event)
            return

    def _handle_confirm_home_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if home_confirm_yes_rect().collidepoint(event.pos):
                self.go_home()
            elif home_confirm_no_rect().collidepoint(event.pos):
                self.cancel_home()
            return
        if event.type == pygame.KEYDOWN:
            key = event.key
            if key in CONFIRM_KEYS or key == pygame.K_y:
                self.go_home()
            elif key == pygame.K_ESCAPE or key == pygame.K_n:
                self.cancel_home()
            return
        if event.type == pygame.JOYBUTTONDOWN:
            button = int(getattr(event, "button", -1))
            if button in JOY_CONFIRM_BUTTONS:
                self.go_home()
            elif button in JOY_BACK_BUTTONS:
                self.cancel_home()
            return
        # Mientras hay confirmación, no pasar eventos al juego ni a otras pantallas.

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
            self.request_home()
            return
        if event.key in LEFT_KEYS or event.key in UP_KEYS:
            self.gender_index = (self.gender_index - 1) % 2
            play("select", 0.4)
        elif event.key in RIGHT_KEYS or event.key in DOWN_KEYS:
            self.gender_index = (self.gender_index + 1) % 2
            play("select", 0.4)
        elif event.key in CONFIRM_KEYS:
            self.choose_gender("m" if self.gender_index == 1 else "h")
            self.state = MODE_SELECTION
            self._init_mode_options()
        elif event.key in {pygame.K_h, pygame.K_m}:
            choose_m = event.key == pygame.K_m
            self.gender_index = 1 if choose_m else 0
            self.choose_gender("m" if choose_m else "h")
            self.state = MODE_SELECTION
            self._init_mode_options()

    def _init_level_options(self) -> None:
        self.level_options = [
            ("licenciatura", "Licenciatura"),
            ("maestria", "Maestría"),
            ("doctorado", "Doctorado"),
        ]
        self.level_index = 0
        self.level_title = "¡Elige tu nivel de juego!"
        self.level_prompt = "Selecciona la dificultad con la que quieres comenzar:"

    def _handle_level_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.request_home()
            return
        if event.key in LEFT_KEYS or event.key in UP_KEYS:
            # Mover entre opciones (Doctorado <-> Maestría <-> Licenciatura),
            # pero SIN cambiar de estado con teclado
            self.level_index = (self.level_index - 1) % len(self.level_options)
            play("select", 0.4)
            return
        elif event.key in RIGHT_KEYS or event.key in DOWN_KEYS:
            self.level_index = (self.level_index + 1) % len(self.level_options)
            play("select", 0.4)
        elif event.key in CONFIRM_KEYS:
            choice = self.level_options[self.level_index][0]
            self.level_stage = choice
            self.state = CAREER
            play("confirm")
        elif event.key in {pygame.K_h, pygame.K_m}:
            choose_m = event.key == pygame.K_m
            self.level_index = 1 if choose_m else 0
            # No aplicamos género aquí; el género ya fue elegido.

    def _init_mode_options(self) -> None:
        self.mode_options = [
            ("historia", "Historia"),
            ("nivel", "Escoger nivel"),
        ]
        self.mode_index = 0
        self.mode_title = "¡Elige el modo de juego!"
        self.mode_prompt = "Selecciona cómo quieres jugar:"

    def _handle_mode_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.request_home()
            return
        if event.key in LEFT_KEYS or event.key in UP_KEYS:
            # Mover entre opciones (Historia <-> Nivel), pero SIN volver atrás con teclado
            self.mode_index = (self.mode_index - 1) % len(self.mode_options)
            play("select", 0.4)
            return
        elif event.key in RIGHT_KEYS or event.key in DOWN_KEYS:
            self.mode_index = (self.mode_index + 1) % len(self.mode_options)
            play("select", 0.4)
        elif event.key in CONFIRM_KEYS:
            choice = self.mode_options[self.mode_index][0]
            if choice == "historia":
                self.state = CAREER
                play("confirm")
            elif choice == "nivel":
                self.state = LEVEL
                self._init_level_options()
                play("confirm")
        elif event.key in {pygame.K_h, pygame.K_m}:
            choose_m = event.key == pygame.K_m
            self.mode_index = 1 if choose_m else 0
            # No aplicamos género aquí; el género ya fue elegido.

    def _handle_career_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.request_home()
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

    def _handle_path_choice_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.request_home()
            return
        if event.key == pygame.K_r:
            self.quick_restart()
            return
        if not self.path_choice_options:
            return
        if event.key in LEFT_KEYS or event.key in UP_KEYS:
            self.path_choice_index = (self.path_choice_index - 1) % len(self.path_choice_options)
            play("select", 0.4)
        elif event.key in RIGHT_KEYS or event.key in DOWN_KEYS:
            self.path_choice_index = (self.path_choice_index + 1) % len(self.path_choice_options)
            play("select", 0.4)
        elif event.key in CONFIRM_KEYS:
            self._apply_path_choice()

    def _handle_postgrad_career_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.request_home()
            return
        if event.key == pygame.K_r:
            self.quick_restart()
            return
        careers = self.postgrad_careers()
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
            self.choose_postgrad_career(careers[self.career_index].id)

    def _handle_game_key(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN or self.wave_game is None:
            return
        if event.key == pygame.K_ESCAPE:
            self.request_home()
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
            self.request_home()
            return
        if key == pygame.K_r and self.submitted:
            self.quick_restart()
            return
        if key in CONFIRM_KEYS:
            if self.submitted:
                self.request_home()
            else:
                self.submit_score()
            return
        if self.submitted:
            return
        if key == pygame.K_TAB:
            self.score_editing_career = not self.score_editing_career
            play("select", 0.4)
            return

        if self.score_editing_career:
            if key in {pygame.K_LEFT, pygame.K_UP}:
                self._cycle_score_career(-1)
                return
            if key in {pygame.K_RIGHT, pygame.K_DOWN}:
                self._cycle_score_career(1)
                return
            # En modo carrera no se edita el nombre; TAB vuelve al nombre.
            return

        if key == pygame.K_BACKSPACE:
            self.score_name = self.score_name[:-1]
            return
        if key == pygame.K_SPACE:
            self._append_score_name(event.unicode or " ")
            return
        if event.unicode:
            self._append_score_name(event.unicode[:1])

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
            if self.confirm_home:
                return
            if self.wave_game is None:
                self.reset_to_title()
                return
            self.wave_game.update(dt)
            if self.wave_game.milestone and not self.wave_game.game_over:
                self._open_path_choice(self.wave_game.milestone)
                return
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
        elif self.state == PATH_CHOICE:
            draw_path_choice(
                screen,
                self.elapsed,
                title=self.path_choice_title,
                prompt=self.path_choice_prompt,
                options=[label for _, label in self.path_choice_options],
                selected=self.path_choice_index,
                wave=self.wave_game.wave if self.wave_game else 0,
                stage=self.wave_game.path_stage if self.wave_game else "licenciatura",
            )
        elif self.state == POSTGRAD_CAREER:
            draw_postgrad_career(
                screen,
                self.elapsed,
                careers=self.postgrad_careers(),
                selected_index=self.career_index,
                gender=self.active_gender,
                stage=self.postgrad_stage,
            )
        elif self.state == MODE_SELECTION:
            draw_mode_selection(
                screen,
                self.elapsed,
                self.mode_index,
                player_number=self.player_number,
                player_name=self.player_name,
                message=self.message,
            )
        elif self.state == LEVEL:
            draw_level(
                screen,
                self.elapsed,
                self.level_index,
                player_number=self.player_number,
                player_name=self.player_name,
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
                name=self.score_name,
                score_career=self.score_career,
                career_options=self.score_career_options(),
                career_index=self.score_career_index,
                editing_career=self.score_editing_career,
                career=self.final_career,
                two_player=self.final_two_player,
                won=self.final_won,
                submitted=self.submitted,
                ranking=self.final_ranking if self.submitted else self.prior_ranking,
                achievement=self.final_achievement,
                death_summary=self.final_death_summary,
                message=self.message or ("¡Guardado!" if self.submitted else "Escribe tu nombre y elige tu carrera."),
            )
        else:
            draw_title(screen, self.elapsed, load_scores(), secrets_unlocked=secrets_unlocked())

        if self.state != TITLE_STATE:
            draw_home_button(screen)
        if self.confirm_home:
            draw_home_confirm(screen)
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
