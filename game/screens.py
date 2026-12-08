"""Pantallas retro: título, selección, ranking, carga, attract mode y fin."""
from __future__ import annotations

import math
from typing import Any

import pygame

from .characters import Career, draw_sprite, visible_careers
from .config import COLORS, SCREEN_HEIGHT, SCREEN_WIDTH, SUBTITLE, TITLE, display_name
from .effects import draw_panel, draw_text, draw_wrapped, shift_color
from .ranking import MAX_SCORES

RETRO_PALETTE = [
    (255, 92, 112),
    (255, 209, 102),
    (126, 222, 204),
    (105, 235, 110),
    (115, 154, 255),
    (190, 132, 255),
]


def draw_scanlines(surface: pygame.Surface) -> None:
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    for y in range(0, surface.get_height(), 4):
        pygame.draw.line(overlay, (0, 0, 0, 28), (0, y), (surface.get_width(), y), 1)
    surface.blit(overlay, (0, 0))


def home_button_rect() -> pygame.Rect:
    return pygame.Rect(SCREEN_WIDTH - 172, 18, 148, 34)


def draw_home_button(surface: pygame.Surface) -> None:
    rect = home_button_rect()
    draw_panel(surface, rect, COLORS["panel"], COLORS["acento"], radius=6, width=1)
    draw_text(surface, "INICIO", rect.center, 14, COLORS["acento"], center=True, bold=True, shadow=False)


def home_confirm_dialog_rect() -> pygame.Rect:
    return pygame.Rect(SCREEN_WIDTH // 2 - 240, SCREEN_HEIGHT // 2 - 82, 480, 164)


def home_confirm_yes_rect() -> pygame.Rect:
    panel = home_confirm_dialog_rect()
    return pygame.Rect(panel.left + 28, panel.bottom - 54, 188, 34)


def home_confirm_no_rect() -> pygame.Rect:
    panel = home_confirm_dialog_rect()
    return pygame.Rect(panel.right - 216, panel.bottom - 54, 188, 34)


def draw_home_confirm(surface: pygame.Surface) -> None:
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    overlay.fill((12, 14, 24, 150))
    surface.blit(overlay, (0, 0))

    panel = home_confirm_dialog_rect()
    draw_panel(surface, panel, COLORS["panel"], COLORS["acento"], radius=10, width=2)
    draw_text(surface, "¿Quieres ir al inicio?", (panel.centerx, panel.top + 32), 28, COLORS["texto"], center=True, bold=True)
    draw_text(surface, "Volverás a la pantalla principal.", (panel.centerx, panel.top + 66), 16, COLORS["texto_dim"], center=True)

    yes_rect = home_confirm_yes_rect()
    no_rect = home_confirm_no_rect()
    draw_panel(surface, yes_rect, COLORS["fondo2"], COLORS["acento"], radius=6, width=2)
    draw_text(surface, "SÍ, IR AL INICIO", yes_rect.center, 14, COLORS["acento"], center=True, bold=True, shadow=False)
    draw_panel(surface, no_rect, COLORS["fondo2"], COLORS["panel_claro"], radius=6, width=1)
    draw_text(surface, "CANCELAR", no_rect.center, 15, COLORS["texto"], center=True, bold=True, shadow=False)
    draw_text(surface, "ENTER sí · ESC cancelar", (panel.centerx, panel.bottom - 10), 12, COLORS["texto_dim"], center=True, shadow=False)


def draw_background(surface: pygame.Surface, elapsed: float = 0.0, accent: tuple[int, int, int] | None = None) -> None:
    accent_color = accent or COLORS["acento"]
    surface.fill(COLORS["fondo"])
    for y in range(0, SCREEN_HEIGHT, 48):
        pygame.draw.line(surface, shift_color(COLORS["fondo"], 5), (0, y), (SCREEN_WIDTH, y), 1)
    for x in range(0, SCREEN_WIDTH, 48):
        pygame.draw.line(surface, shift_color(COLORS["fondo"], 4), (x, 0), (x, SCREEN_HEIGHT), 1)
    # Borde retro pulsante.
    border = pygame.Rect(14, 14, SCREEN_WIDTH - 28, SCREEN_HEIGHT - 28)
    pygame.draw.rect(surface, shift_color(accent_color, -60), border, 2, border_radius=12)
    for index, color in enumerate(RETRO_PALETTE):
        size = 8 + int(math.sin(elapsed * 3 + index) * 2)
        x = 34 + index * 34
        y = SCREEN_HEIGHT - 32
        pygame.draw.rect(surface, color, pygame.Rect(x, y, size, size))


def draw_loading(surface: pygame.Surface, elapsed: float, tip: str, progress: float | None = None) -> None:
    draw_background(surface, elapsed, COLORS["acento2"])
    draw_text(surface, TITLE, (SCREEN_WIDTH // 2, 160), 72, COLORS["acento"], center=True, bold=True)
    draw_text(surface, "Cargando el semestre...", (SCREEN_WIDTH // 2, 240), 28, COLORS["texto"], center=True)
    panel = pygame.Rect(SCREEN_WIDTH // 2 - 430, 320, 860, 142)
    draw_panel(surface, panel, COLORS["panel"], COLORS["panel_claro"], radius=10)
    draw_text(surface, "CONSEJO DEL SEMESTRE", (panel.left + 24, panel.top + 18), 20, COLORS["acento2"], bold=True)
    draw_wrapped(surface, tip, pygame.Rect(panel.left + 24, panel.top + 52, panel.width - 48, 72), 23, COLORS["texto"])
    ratio = progress if progress is not None else min(1.0, elapsed / 1.25)
    bar = pygame.Rect(SCREEN_WIDTH // 2 - 300, 520, 600, 18)
    pygame.draw.rect(surface, COLORS["sombra"], bar, border_radius=4)
    pygame.draw.rect(surface, COLORS["acento"], pygame.Rect(bar.left, bar.top, int(bar.width * max(0.0, min(1.0, ratio))), bar.height), border_radius=4)
    pygame.draw.rect(surface, COLORS["texto"], bar, 1, border_radius=4)
    draw_text(surface, "Puedes presionar ENTER si no quieres esperar.", (SCREEN_WIDTH // 2, 575), 17, COLORS["texto_dim"], center=True)
    draw_scanlines(surface)


def _draw_ranking_table(surface: pygame.Surface, rect: pygame.Rect, scores: list[dict[str, Any]], title: str = "TOP 10") -> None:
    draw_panel(surface, rect, COLORS["panel"], COLORS["panel_claro"], radius=10)
    draw_text(surface, title, (rect.left + 14, rect.top + 12), 23, COLORS["acento"], bold=True)
    draw_text(surface, "JUGADOR / CARRERA", (rect.left + 24, rect.top + 43), 13, COLORS["texto_dim"], bold=True)
    draw_text(surface, "PUNTAJE", (rect.left + rect.width - 150, rect.top + 43), 14, COLORS["texto_dim"], bold=True)
    draw_text(surface, "OL.", (rect.left + rect.width - 68, rect.top + 43), 14, COLORS["texto_dim"], bold=True)
    y = rect.top + 65
    row_height = max(20, (rect.height - 76) // MAX_SCORES)
    if not scores:
        draw_text(surface, "Sin puntuaciones aún.", (rect.centerx, rect.centery + 20), 20, COLORS["texto_dim"], center=True)
    for index in range(MAX_SCORES):
        if y + 18 > rect.bottom:
            break
        if index < len(scores):
            entry = scores[index]
            name = str(entry.get("name", entry.get("iniciales", entry.get("nombre", "Jugador"))) or "Jugador")
            career = str(entry.get("career", entry.get("carrera", "")) or "").strip()
            score = int(entry.get("score", entry.get("puntos", 0)) or 0)
            wave = int(entry.get("wave", entry.get("oleada", 1)) or 1)
            color = COLORS["acento"] if index == 0 else COLORS["texto"]
            player_label = f"{name} · {career}" if career else name
            if len(player_label) > 44:
                player_label = player_label[:41].rstrip() + "..."
        else:
            player_label = "---"
            score = 0
            wave = 0
            color = COLORS["texto_dim"]
        if index % 2 == 0:
            pygame.draw.rect(surface, shift_color(COLORS["panel"], 5), pygame.Rect(rect.left + 8, y - 2, rect.width - 16, row_height - 2), border_radius=3)
        rank_color = RETRO_PALETTE[index % len(RETRO_PALETTE)] if index < len(scores) else COLORS["texto_dim"]
        draw_text(surface, f"{index + 1:02d}", (rect.left + 18, y + 2), 15, rank_color, bold=True)
        draw_text(surface, player_label, (rect.left + 50, y + 1), 15, color, bold=index == 0)
        draw_text(surface, str(score if index < len(scores) else ""), (rect.left + rect.width - 153, y + 1), 17, color, right=False)
        draw_text(surface, str(wave if index < len(scores) else ""), (rect.left + rect.width - 55, y + 1), 16, COLORS["texto_dim"])
        y += row_height


def draw_title(
    surface: pygame.Surface,
    elapsed: float,
    scores: list[dict[str, Any]],
    *,
    secrets_unlocked: bool = False,
    two_player: bool = False,
    message: str = "",
    idle_timer: float = 0.0,
    attract_in: float | None = None,
) -> None:
    draw_background(surface, elapsed, COLORS["acento"])
    title_y = 126
    title_text = TITLE
    total_width = len(title_text) * 48
    for index, character in enumerate(title_text):
        color = shift_color(RETRO_PALETTE[index % len(RETRO_PALETTE)], int(math.sin(elapsed * 4 + index) * 25))
        x = SCREEN_WIDTH // 2 - total_width // 2 + index * 48
        y = title_y + int(math.sin(elapsed * 3.2 + index * 0.55) * 8)
        draw_text(surface, character, (x, y), 72, color, bold=True)
    draw_text(surface, SUBTITLE, (SCREEN_WIDTH // 2, 218), 30, COLORS["acento2"], center=True, bold=True)
    pulse = 0.55 + 0.45 * math.sin(elapsed * 4)
    enter_color = shift_color(COLORS["acento"], int(pulse * 50))
    draw_text(surface, "Presiona ENTER para jugar", (SCREEN_WIDTH // 2, 285), 30, enter_color, center=True, bold=True)
    draw_text(surface, "Sobrevive oleadas cortas, elige tu carrera y marca tu récord.", (SCREEN_WIDTH // 2, 330), 21, COLORS["texto_dim"], center=True)

    left = pygame.Rect(44, 385, 700, 250)
    instructions = pygame.Rect(770, 385, 466, 250)
    _draw_ranking_table(surface, left, scores, "RANKING TOP 10")
    draw_panel(surface, instructions, COLORS["panel"], COLORS["panel_claro"], radius=10)
    draw_text(surface, "CÓMO JUGAR", (instructions.left + 16, instructions.top + 12), 23, COLORS["acento"], bold=True)
    lines = [
        "WASD / flechas mover",
        "ESPACIO especial · mouse o enemigo cercano",
        "ENTER jugar · 2 o C dos jugadores",
        "F11 pantalla completa · R reinicio",
        "ESC salir del menú",
    ]
    for index, line in enumerate(lines):
        draw_text(surface, line, (instructions.left + 18, instructions.top + 48 + index * 29), 17, COLORS["texto"])
    mode = "2 JUGADORES" if two_player else "1 JUGADOR"
    secret = "Posgrados desbloqueados" if secrets_unlocked else "Posgrados: llega a oleada 10 o Konami"
    draw_text(surface, mode, (instructions.left + 18, instructions.top + 201), 17, COLORS["acento2"], bold=True)
    draw_text(surface, secret, (instructions.left + 18, instructions.top + 222), 13, COLORS["texto_dim"])
    if message:
        draw_text(surface, message, (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 24), 18, COLORS["acento"], center=True)
    elif attract_in is not None:
        draw_text(surface, f"Modo atracción en {max(0, int(attract_in))} s", (SCREEN_WIDTH - 30, SCREEN_HEIGHT - 24), 14, COLORS["texto_dim"], right=True)
    _ = idle_timer
    draw_scanlines(surface)


def draw_gender(
    surface: pygame.Surface,
    elapsed: float,
    selected_index: int,
    player_number: int = 1,
    *,
    player_name: str = "J1",
    message: str = "",
) -> None:
    draw_background(surface, elapsed, COLORS["acento2"])
    draw_text(surface, f"JUGADOR {player_number}" if player_number else "JUGADOR", (SCREEN_WIDTH // 2, 86), 24, COLORS["acento2"], center=True, bold=True)
    draw_text(surface, "Elige género", (SCREEN_WIDTH // 2, 142), 48, COLORS["texto"], center=True, bold=True)
    draw_text(surface, "Selecciona tu versión. No cambia las habilidades, solo color y forma.", (SCREEN_WIDTH // 2, 198), 22, COLORS["texto_dim"], center=True)
    options = [("h", "Hombre"), ("m", "Mujer")]
    card_width = 430
    gap = 50
    start_x = SCREEN_WIDTH // 2 - card_width - gap // 2
    for index, (gender, label) in enumerate(options):
        rect = pygame.Rect(start_x + index * (card_width + gap), 270, card_width, 285)
        selected = index == selected_index
        draw_panel(surface, rect, COLORS["panel"], COLORS["acento"] if selected else COLORS["panel_claro"], radius=12, width=3 if selected else 2)
        draw_text(surface, label, (rect.centerx, rect.top + 30), 36, COLORS["acento"] if selected else COLORS["texto"], center=True, bold=True)
        draw_sprite(surface, "informatica", gender, (rect.centerx, rect.centery + 22), 100, phase=elapsed, shield=selected)
        draw_text(surface, "Flechas / WASD + ENTER", (rect.centerx, rect.bottom - 45), 17, COLORS["texto_dim"], center=True)
        draw_text(surface, f"Jugador: {player_name}", (rect.centerx, rect.bottom - 20), 15, COLORS["texto_dim"], center=True)
    draw_text(surface, "ENTER confirmar · ESC / INICIO volver al inicio", (SCREEN_WIDTH // 2, 620), 19, COLORS["texto_dim"], center=True)
    if message:
        draw_text(surface, message, (SCREEN_WIDTH // 2, 665), 18, COLORS["acento"], center=True)
    draw_scanlines(surface)


def draw_level(
    surface: pygame.Surface,
    elapsed: float,
    selected_index: int,
    *,
    player_number: int = 1,
    player_name: str = "J1",
    message: str = "",
) -> None:
    draw_background(surface, elapsed, COLORS["acento2"])
    draw_text(surface, f"JUGADOR {player_number}" if player_number else "JUGADOR", (SCREEN_WIDTH // 2, 86), 24, COLORS["acento2"], center=True, bold=True)
    draw_text(surface, "Elige el nivel de juego", (SCREEN_WIDTH // 2, 142), 48, COLORS["texto"], center=True, bold=True)
    draw_text(surface, "Selecciona la dificultad con la que quieres comenzar.", (SCREEN_WIDTH // 2, 198), 22, COLORS["texto_dim"], center=True)
    options = [("licenciatura", "Licenciatura"), ("maestria", "Maestría"), ("doctorado", "Doctorado")]
    # Tarjetas más pequeñas y centradas - tamaño ajustado
    card_width = 340
    card_height = 240
    gap = 35
    total = len(options) * card_width + max(0, len(options) - 1) * gap
    start_x = SCREEN_WIDTH // 2 - total // 2
    start_y = 220  # Más centrado en la pantalla
    for index, (level, label) in enumerate(options):
        rect = pygame.Rect(start_x + index * (card_width + gap), start_y, card_width, card_height)
        selected = index == selected_index
        border = COLORS["acento"] if selected else COLORS["panel_claro"]
        fill = shift_color(COLORS["panel"], 10) if selected else COLORS["panel"]
        draw_panel(surface, rect, fill, border, radius=12, width=3 if selected else 2)
        color = COLORS["acento"] if selected else COLORS["texto"]
        # Nombre de la dificultad - más arriba
        draw_text(surface, label, (rect.centerx, rect.top + 20), 30, color, center=True, bold=True)
        # Personaje/sprite para cada nivel - tamaño grande y centrado
        sprite_size = 80
        # Centro el sprite horizontalmente con margen izquierdo de 20px
        sprite_x = rect.left + 20
        # Centro verticalmente: top + (card_height - sprite_size) // 2
        sprite_y = rect.top + (card_height - sprite_size) // 2
        if level == "licenciatura":
            # Profe para licenciatura
            draw_sprite(surface, "informatica", "h", (sprite_x, sprite_y), sprite_size, phase=elapsed)
            hint = "Ritmo normal. Semestres 1-10."
        elif level == "maestria":
            # Profe para maestría
            draw_sprite(surface, "buena_onda", "h", (sprite_x, sprite_y), sprite_size, phase=elapsed)
            hint = "Moderado. Sube de nivel tras la maestría."
        else:
            # Profe para doctorado
            draw_sprite(surface, "cafe", "h", (sprite_x, sprite_y), sprite_size, phase=elapsed)
            hint = "Extremo. Solo para los valientes."
        # Pista bajo el sprite - ajustada la posición
        draw_text(surface, hint, (rect.centerx, rect.top + sprite_size + 15), 18, COLORS["texto_dim"], center=True)
        controles_text = "Flechas / WASD + ENTER"
        draw_text(surface, controles_text, (rect.centerx, rect.bottom - 20), 15, COLORS["texto_dim"], center=True)
        # Nombre del jugador abajo - ajustado
        draw_text(surface, f"Jugador: {player_name}", (rect.centerx, rect.bottom - 15), 15, COLORS["texto_dim"], center=True)
    # Botones de navegación inferior - Texto centrado verticalmente en las tarjetas
    # El texto principal está más abajo, estos botones tienen su propio área
    nav_y = SCREEN_HEIGHT - 40
    draw_text(surface, "ENTER confirmar · ESC / INICIO volver al inicio", (SCREEN_WIDTH // 2, nav_y), 17, COLORS["texto_dim"], center=True)
    if message:
        draw_text(surface, message, (SCREEN_WIDTH // 2, nav_y - 30), 18, COLORS["acento"], center=True)
    draw_scanlines(surface)


def draw_mode_selection(
    surface: pygame.Surface,
    elapsed: float,
    selected_index: int,
    *,
    player_number: int = 1,
    player_name: str = "J1",
    message: str = "",
) -> None:
    draw_background(surface, elapsed, COLORS["acento2"])
    draw_text(surface, f"JUGADOR {player_number}" if player_number else "JUGADOR", (SCREEN_WIDTH // 2, 86), 24, COLORS["acento2"], center=True, bold=True)
    draw_text(surface, "Elige el modo de juego", (SCREEN_WIDTH // 2, 142), 48, COLORS["texto"], center=True, bold=True)
    draw_text(surface, "Selecciona cómo quieres jugar.", (SCREEN_WIDTH // 2, 198), 22, COLORS["texto_dim"], center=True)
    options = [("historia", "Historia"), ("nivel", "Escoger nivel")]
    # Tarjetas más pequeñas y centradas
    card_width = 320
    card_height = 200
    gap = 40
    total = len(options) * card_width + max(0, len(options) - 1) * gap
    start_x = SCREEN_WIDTH // 2 - total // 2
    start_y = 230
    for index, (mode, label) in enumerate(options):
        rect = pygame.Rect(start_x + index * (card_width + gap), start_y, card_width, card_height)
        selected = index == selected_index
        border = COLORS["acento"] if selected else COLORS["panel_claro"]
        fill = shift_color(COLORS["panel"], 10) if selected else COLORS["panel"]
        draw_panel(surface, rect, fill, border, radius=10, width=3 if selected else 2)
        color = COLORS["acento"] if selected else COLORS["texto"]
        # Nombre del modo
        draw_text(surface, label, (rect.centerx, rect.top + 18), 28, color, center=True, bold=True)
        # Personaje/sprite para cada modo - tamaño aumentado
        sprite_size = 70
        # Centro horizontalmente con margen de 15px
        sprite_x = rect.left + 15
        # Centro verticalmente: rect.top + (rect.height - sprite_size) // 2
        sprite_y = rect.top + (rect.height - sprite_size) // 2
        if mode == "historia":
            # Profe Buena Onda para el modo historia
            draw_sprite(surface, "buena_onda", "h", (sprite_x, sprite_y), sprite_size, phase=elapsed)
            hint = "Historia completa con tus carreras favoritas."
        else:
            # Profe Café para el modo nivel
            draw_sprite(surface, "cafe", "h", (sprite_x, sprite_y), sprite_size, phase=elapsed)
            hint = "Elige licenciatura, maestría o doctorado."
        # Pista bajo el sprite
        draw_text(surface, hint, (rect.centerx, rect.top + sprite_size + 18), 17, COLORS["texto_dim"], center=True)
        controles_text = "Flechas / WASD + ENTER"
        draw_text(surface, controles_text, (rect.centerx, rect.bottom - 25), 13, COLORS["texto_dim"], center=True)
        # Nombre del jugador
        draw_text(surface, f"Jugador: {player_name}", (rect.centerx, rect.bottom - 12), 13, COLORS["texto_dim"], center=True)
    # Botones de navegación inferior - Texto centrado verticalmente
    button_height = 34
    button_top = SCREEN_HEIGHT - 55
    back_rect = pygame.Rect(50, button_top, 110, button_height)
    forward_rect = pygame.Rect(SCREEN_WIDTH - 160, button_top, 110, button_height)
    draw_panel(surface, back_rect, COLORS["panel"], COLORS["acento"], radius=6, width=2)
    # Centro vertical: button_top + (button_height - text_height) // 2
    draw_text(surface, "ATRÁS", (back_rect.centerx, button_top + 8), 14, COLORS["acento"], center=True, bold=True)
    draw_panel(surface, forward_rect, COLORS["panel"], COLORS["acento"], radius=6, width=2)
    draw_text(surface, "JUGAR", (forward_rect.centerx, button_top + 8), 14, COLORS["acento"], center=True, bold=True)
    draw_text(surface, "Flechas / WASD mover · ENTER seleccionar", (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 28), 15, COLORS["texto_dim"], center=True)
    if message:
        draw_text(surface, message, (SCREEN_WIDTH // 2, 665), 18, COLORS["acento"], center=True)
    draw_scanlines(surface)


def draw_career(
    surface: pygame.Surface,
    elapsed: float,
    careers: list[Career],
    selected_index: int,
    gender: str,
    *,
    secrets_unlocked: bool = False,
    player_number: int = 1,
    message: str = "",
) -> None:
    draw_background(surface, elapsed, COLORS["acento"])
    if not careers:
        careers = visible_careers(secrets_unlocked)
    selected_index = max(0, min(selected_index, len(careers) - 1))
    career = careers[selected_index]
    draw_text(surface, f"JUGADOR {player_number} · SELECCIÓN DE CARRERA", (SCREEN_WIDTH // 2, 38), 25, COLORS["acento2"], center=True, bold=True)
    draw_text(surface, career.name, (SCREEN_WIDTH // 2, 82), 36 if len(career.name) < 34 else 29, career.color, center=True, bold=True)
    tag = "POSGRADO SECRETO" if career.secret else "LICENCIATURA"
    draw_text(surface, tag, (SCREEN_WIDTH // 2, 122), 16, COLORS["acento"] if career.secret else COLORS["texto_dim"], center=True, bold=True)

    sprite_panel = pygame.Rect(58, 164, 350, 395)
    info_panel = pygame.Rect(430, 164, 792, 395)
    draw_panel(surface, sprite_panel, COLORS["panel"], career.color, radius=12)
    draw_sprite(surface, career, gender, (sprite_panel.centerx, sprite_panel.centery - 28), 148, phase=elapsed, shield=career.secret)
    gender_label = "Versión hombre" if gender == "h" else "Versión mujer"
    draw_text(surface, gender_label, (sprite_panel.centerx, sprite_panel.bottom - 58), 20, COLORS["texto"], center=True, bold=True)
    draw_text(surface, "Color + forma propia · sin assets", (sprite_panel.centerx, sprite_panel.bottom - 30), 15, COLORS["texto_dim"], center=True)

    draw_panel(surface, info_panel, COLORS["panel"], COLORS["panel_claro"], radius=12)
    draw_text(surface, "PRESENTACIÓN", (info_panel.left + 22, info_panel.top + 18), 17, COLORS["acento2"], bold=True)
    draw_wrapped(surface, career.description, pygame.Rect(info_panel.left + 22, info_panel.top + 45, info_panel.width - 44, 58), 21, COLORS["texto"])
    attack_rect = pygame.Rect(info_panel.left + 22, info_panel.top + 116, info_panel.width - 44, 88)
    draw_panel(surface, attack_rect, COLORS["fondo2"], COLORS["panel_claro"], radius=8, width=1)
    draw_text(surface, "ATAQUE BÁSICO", (attack_rect.left + 12, attack_rect.top + 9), 15, COLORS["acento"], bold=True)
    draw_text(surface, career.attack_name, (attack_rect.left + 12, attack_rect.top + 32), 22, COLORS["texto"], bold=True)
    draw_text(surface, f"Cadencia {career.attack_cooldown:.2f}s · daño {career.damage:g}", (attack_rect.left + 12, attack_rect.top + 61), 15, COLORS["texto_dim"])

    special_rect = pygame.Rect(info_panel.left + 22, info_panel.top + 218, info_panel.width - 44, 145)
    draw_panel(surface, special_rect, COLORS["fondo2"], career.color, radius=8, width=1)
    draw_text(surface, "ESPECIAL · ESPACIO", (special_rect.left + 12, special_rect.top + 10), 15, career.color, bold=True)
    draw_text(surface, career.special_name, (special_rect.left + 12, special_rect.top + 34), 25, COLORS["acento"], bold=True)
    draw_wrapped(surface, career.special_description, pygame.Rect(special_rect.left + 12, special_rect.top + 68, special_rect.width - 24, 64), 19, COLORS["texto"])
    draw_text(surface, f"Cooldown {career.special_cooldown:.0f}s · vida {career.max_hp} · velocidad {career.speed:.0f}", (special_rect.left + 12, special_rect.bottom - 18), 13, COLORS["texto_dim"])

    draw_text(surface, "Flechas / WASD mover · ENTER elegir · ESC / INICIO volver", (SCREEN_WIDTH // 2, 594), 19, COLORS["texto_dim"], center=True)
    draw_text(surface, f"Carrera {selected_index + 1}/{len(careers)}", (SCREEN_WIDTH - 55, SCREEN_HEIGHT - 32), 15, COLORS["texto_dim"], right=True)
    if not secrets_unlocked:
        draw_text(surface, "Posgrados ocultos: oleada 10 o código Konami", (55, SCREEN_HEIGHT - 32), 14, COLORS["texto_dim"])
    if message:
        draw_text(surface, message, (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 8), 16, COLORS["acento"], center=True)
    draw_scanlines(surface)


def _name_career_editor(
    surface: pygame.Surface,
    rect: pygame.Rect,
    name: str,
    career: str,
    career_options: list[str],
    career_index: int,
    editing_career: bool,
) -> None:
    _ = career_index, career_options
    name_rect = pygame.Rect(rect.left, rect.top, rect.width, 32)
    career_rect = pygame.Rect(rect.left, rect.top + 42, rect.width, 32)

    name_selected = not editing_career
    draw_panel(surface, name_rect, COLORS["fondo2"], COLORS["acento"] if name_selected else COLORS["panel_claro"], radius=6, width=3 if name_selected else 1)
    name_text = name if name else "Escribe tu nombre"
    name_color = COLORS["texto"] if name else COLORS["texto_dim"]
    draw_text(surface, name_text, (name_rect.left + 10, name_rect.top + 6), 18, name_color, bold=bool(name))
    if name_selected:
        cursor_x = min(name_rect.right - 12, name_rect.left + 10 + len(name) * 9)
        pygame.draw.line(surface, COLORS["acento2"], (cursor_x, name_rect.top + 6), (cursor_x, name_rect.bottom - 7), 2)

    career_selected = editing_career
    draw_panel(surface, career_rect, COLORS["fondo2"], COLORS["acento"] if career_selected else COLORS["panel_claro"], radius=6, width=3 if career_selected else 1)
    draw_text(surface, "<", (career_rect.left + 14, career_rect.centery - 9), 18, COLORS["acento"], bold=True)
    draw_text(surface, ">", (career_rect.right - 14, career_rect.centery - 9), 18, COLORS["acento"], bold=True, right=True)
    draw_text(surface, career or "Elige tu carrera", career_rect.center, 17, COLORS["texto"], center=True, bold=True)


def draw_game_over(
    surface: pygame.Surface,
    elapsed: float,
    *,
    score: int,
    wave: int,
    name: str,
    score_career: str,
    career_options: list[str],
    career_index: int,
    editing_career: bool = False,
    career: str = "",
    two_player: bool = False,
    won: bool = False,
    submitted: bool = False,
    ranking: list[dict[str, Any]] | None = None,
    achievement: bool = False,
    death_summary: str = "",
    message: str = "",
) -> None:
    draw_background(surface, elapsed, COLORS["peligro"] if not won else COLORS["acento"])
    headline = "¡Aprobado con 6!" if won else "Game Over"
    subhead = "Sobreviviste el semestre" if won else "El semestre ganó esta vez"
    draw_text(surface, headline, (SCREEN_WIDTH // 2, 72), 58, COLORS["acento"] if won else COLORS["peligro"], center=True, bold=True)
    draw_text(surface, subhead, (SCREEN_WIDTH // 2, 124), 24, COLORS["texto_dim"], center=True)
    if achievement:
        draw_panel(surface, pygame.Rect(SCREEN_WIDTH // 2 - 250, 154, 500, 42), COLORS["panel"], COLORS["acento2"], radius=8)
        draw_text(surface, "LOGRO: Aprobado en extraordinario", (SCREEN_WIDTH // 2, 175), 21, COLORS["acento2"], center=True, bold=True)

    stats = pygame.Rect(80, 215, 520, 205)
    rank_rect = pygame.Rect(650, 215, 550, 365)
    draw_panel(surface, stats, COLORS["panel"], COLORS["panel_claro"], radius=12)
    draw_text(surface, "RESULTADO", (stats.left + 20, stats.top + 16), 22, COLORS["acento"], bold=True)
    draw_text(surface, f"Puntaje: {score}", (stats.left + 22, stats.top + 55), 30, COLORS["texto"], bold=True)
    draw_text(surface, f"Oleada alcanzada: {wave}", (stats.left + 22, stats.top + 95), 24, COLORS["texto"])
    draw_text(surface, f"Carrera: {career or 'Equipo'}", (stats.left + 22, stats.top + 127), 18, COLORS["texto_dim"])
    draw_text(surface, "2 jugadores" if two_player else "1 jugador", (stats.left + 22, stats.top + 154), 17, COLORS["texto_dim"])
    if death_summary:
        draw_text(surface, "QUÉ LOS MATÓ", (stats.left + 22, stats.top + 181), 12, COLORS["peligro"], bold=True)
        draw_wrapped(
            surface,
            death_summary,
            pygame.Rect(stats.left + 22, stats.top + 196, stats.width - 44, 24),
            12,
            COLORS["texto"],
        )

    editor_rect = pygame.Rect(stats.left + 20, stats.bottom + 28, stats.width - 40, 88)
    draw_text(surface, "TU NOMBRE Y CARRERA", (stats.centerx, stats.bottom + 8), 18, COLORS["acento"], center=True, bold=True)
    if not submitted:
        _name_career_editor(surface, editor_rect, name, score_career, career_options, career_index, editing_career)
        draw_text(surface, "TAB cambiar · flechas carrera · ENTER guardar", (stats.centerx, editor_rect.bottom + 7), 13, COLORS["texto_dim"], center=True)
    else:
        saved_name = name or "Jugador"
        saved_career = score_career or career or "Equipo"
        draw_text(surface, saved_name, (stats.centerx, editor_rect.top + 12), 28, COLORS["acento2"], center=True, bold=True)
        draw_text(surface, f"Carrera: {saved_career}", (stats.centerx, editor_rect.top + 45), 17, COLORS["texto"])
        draw_text(surface, "¡Guardado en scores.json!", (stats.centerx, editor_rect.bottom - 8), 14, COLORS["curacion"], center=True)

    _draw_ranking_table(surface, rank_rect, ranking or [], "TOP 10 ACTUALIZADO" if submitted else "TOP 10")
    hint = "ENTER / INICIO volver al inicio" if submitted else "ENTER guardar nombre y carrera"
    draw_text(surface, f"{hint} · R reinicio rápido", (SCREEN_WIDTH // 2, 620), 18, COLORS["acento"], center=True, bold=True)
    draw_text(surface, message or "Gracias por jugar UnsiGame.", (SCREEN_WIDTH // 2, 670), 17, COLORS["texto_dim"], center=True)
    draw_scanlines(surface)


def draw_attract(
    surface: pygame.Surface,
    elapsed: float,
    scores: list[dict[str, Any]],
    secrets_unlocked: bool = False,
) -> None:
    draw_background(surface, elapsed, COLORS["acento2"])
    careers = visible_careers(secrets_unlocked)
    slide = int(elapsed // 4) % (len(careers) + 1)
    draw_text(surface, TITLE, (SCREEN_WIDTH // 2, 48), 48, COLORS["acento"], center=True, bold=True)
    draw_text(surface, "MODO ATRACCIÓN / DEMO · presiona cualquier tecla", (SCREEN_WIDTH // 2, 102), 22, COLORS["acento2"], center=True, bold=True)
    content = pygame.Rect(70, 145, SCREEN_WIDTH - 140, 500)
    if slide == 0:
        _draw_ranking_table(surface, content, scores, "RANKING TOP 10 · mejores puntajes")
        draw_text(surface, "Pronto será tu turno.", (content.centerx, content.bottom + 25), 23, COLORS["texto"], center=True)
    else:
        career = careers[(slide - 1) % len(careers)] if len(careers) > 1 else careers[0]
        # slide ya rota; mostrar también variación de género.
        gender = "m" if slide % 2 else "h"
        left = pygame.Rect(content.left, content.top, 450, content.height)
        right = pygame.Rect(content.left + 480, content.top, content.width - 480, content.height)
        draw_panel(surface, left, COLORS["panel"], career.color, radius=12)
        draw_sprite(surface, career, gender, (left.centerx, left.centery - 15), 180, phase=elapsed, shield=career.secret, speed=slide % 3 == 0, damage=slide % 4 == 0)
        draw_text(surface, "Versión mujer" if gender == "m" else "Versión hombre", (left.centerx, left.bottom - 45), 19, COLORS["texto"], center=True)
        draw_text(surface, career.name, (left.centerx, left.top + 25), 22 if len(career.name) < 28 else 18, career.color, center=True, bold=True)
        draw_panel(surface, right, COLORS["panel"], COLORS["panel_claro"], radius=12)
        draw_text(surface, "PODER ESPECIAL", (right.left + 24, right.top + 25), 20, COLORS["acento"], bold=True)
        draw_text(surface, career.special_name, (right.left + 24, right.top + 62), 32, COLORS["texto"], bold=True)
        draw_wrapped(surface, career.special_description, pygame.Rect(right.left + 24, right.top + 110, right.width - 48, 90), 23, COLORS["texto_dim"])
        draw_text(surface, "ATAQUE", (right.left + 24, right.top + 225), 18, COLORS["acento2"], bold=True)
        draw_text(surface, career.attack_name, (right.left + 24, right.top + 255), 25, COLORS["texto"])
        draw_wrapped(surface, career.description, pygame.Rect(right.left + 24, right.top + 300, right.width - 48, 115), 20, COLORS["texto_dim"])
        draw_text(surface, "POSGRADO" if career.secret else "LICENCIATURA", (right.left + 24, right.bottom - 32), 17, COLORS["acento"], bold=True)
    draw_scanlines(surface)


def draw_victory(surface: pygame.Surface, name: str, phrase: str = "¡Aprobado con 6!") -> None:
    """Ayudante retro para cartel de victoria de jefe; el juego usa overlays."""
    rect = pygame.Rect(SCREEN_WIDTH // 2 - 350, SCREEN_HEIGHT // 2 - 60, 700, 120)
    draw_panel(surface, rect, COLORS["panel"], COLORS["acento"], radius=10, width=3)
    draw_text(surface, phrase, (rect.centerx, rect.top + 25), 32, COLORS["acento"], center=True, bold=True)
    draw_text(surface, name, (rect.centerx, rect.top + 75), 25, COLORS["texto"], center=True)


def professor_display_name(entry: dict[str, Any]) -> str:
    return display_name(entry)

def draw_path_choice(
    surface: pygame.Surface,
    elapsed: float,
    *,
    title: str,
    prompt: str,
    options: list[str],
    selected: int,
    wave: int = 0,
    stage: str = "licenciatura",
) -> None:
    draw_background(surface, elapsed, COLORS["acento"])
    stage_name = {"licenciatura": "Licenciatura", "maestria": "Maestría", "doctorado": "Doctorado"}.get(stage, stage.title())
    draw_text(surface, title, (SCREEN_WIDTH // 2, 110), 54, COLORS["acento"], center=True, bold=True)
    draw_text(surface, prompt, (SCREEN_WIDTH // 2, 175), 26, COLORS["texto"], center=True)
    draw_text(surface, f"Semestre alcanzado: {wave} · Etapa: {stage_name}", (SCREEN_WIDTH // 2, 215), 20, COLORS["texto_dim"], center=True)

    card_w = 420
    gap = 60
    total = len(options) * card_w + max(0, len(options) - 1) * gap
    start_x = SCREEN_WIDTH // 2 - total // 2
    for index, label in enumerate(options):
        rect = pygame.Rect(start_x + index * (card_w + gap), 290, card_w, 220)
        is_selected = index == selected
        border = COLORS["acento"] if is_selected else COLORS["panel_claro"]
        fill = shift_color(COLORS["panel"], 10) if is_selected else COLORS["panel"]
        draw_panel(surface, rect, fill, border, radius=12, width=3 if is_selected else 2)
        color = COLORS["acento"] if is_selected else COLORS["texto"]
        draw_text(surface, label, rect.center, 34, color, center=True, bold=True)
        if "maestr" in label.lower():
            hint = "Sigue estudiando y sube la dificultad."
        elif "doctor" in label.lower():
            hint = "El reto más difícil del campus."
        else:
            hint = "Terminas tu run y te vas a trabajar."
        draw_text(surface, hint, (rect.centerx, rect.bottom - 42), 17, COLORS["texto_dim"], center=True)

    draw_text(surface, "Flechas/WASD para elegir · ENTER confirmar · R reiniciar", (SCREEN_WIDTH // 2, 590), 20, COLORS["texto_dim"], center=True)
    draw_text(surface, "Si sigues estudiando, el nivel se pone más difícil.", (SCREEN_WIDTH // 2, 625), 18, COLORS["peligro"], center=True)
    draw_scanlines(surface)


def draw_postgrad_career(
    surface: pygame.Surface,
    elapsed: float,
    careers: list[Career],
    selected_index: int,
    gender: str,
    *,
    stage: str = "maestria",
) -> None:
    subtitle = "Elige tu maestría (UNSIS). El siguiente nivel será más difícil." if stage == "maestria" else "Elige tu doctorado. Dificultad máxima: solo para valientes."
    draw_career(
        surface,
        elapsed,
        careers,
        selected_index,
        gender,
        secrets_unlocked=True,
        player_number=1,
        message=subtitle,
    )
