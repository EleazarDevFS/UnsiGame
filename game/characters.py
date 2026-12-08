"""Carreras, personajes hombre/mujer, sprites seguros y poderes especiales."""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import pygame

from .config import BASE_DIR, CAREER_COLORS, SECRET_COLORS
from .effects import mix_color, shift_color
from .sprite_sheets import draw_sprite_frame, load_image


@dataclass(frozen=True)
class Career:
    id: str
    name: str
    description: str
    color: tuple[int, int, int]
    accent: tuple[int, int, int]
    shape: str
    attack: str
    attack_name: str
    special_name: str
    special_description: str
    special_id: str
    attack_cooldown: float = 0.34
    special_cooldown: float = 18.0
    speed: float = 235.0
    max_hp: int = 10
    damage: float = 12.0
    secret: bool = False
    gender_shapes: bool = True


BASE_CAREERS: list[Career] = [
    Career(
        id="administracion_publica",
        name="Administración Pública",
        description="Resuelve trámites con orden; un sello tras otro.",
        color=CAREER_COLORS["administracion_publica"],
        accent=(235, 244, 255),
        shape="shield",
        attack="sellos_oficiales",
        attack_name="Sellos oficiales",
        special_name="Oficio urgente",
        special_description="Frena a los enemigos 3 s.",
        special_id="oficio_urgente",
        attack_cooldown=0.42,
        special_cooldown=16.0,
        damage=13,
    ),
    Career(
        id="ciencias_biomedicas",
        name="Ciencias Biomédicas",
        description="Probetas que dejan charco dañino para enemigos.",
        color=CAREER_COLORS["ciencias_biomedicas"],
        accent=(225, 255, 245),
        shape="hexagon",
        attack="probetas",
        attack_name="Probetas",
        special_name="Cultivo",
        special_description="Zona de daño continuo alrededor.",
        special_id="cultivo",
        attack_cooldown=0.40,
        special_cooldown=18.0,
        damage=11,
    ),
    Career(
        id="ciencias_empresariales",
        name="Ciencias Empresariales",
        description="Monedas listas; convierte oportunidades en puntos.",
        color=CAREER_COLORS["ciencias_empresariales"],
        accent=(255, 248, 190),
        shape="diamond",
        attack="monedas",
        attack_name="Monedas",
        special_name="Inversión",
        special_description="Duplica puntos 8 s.",
        special_id="inversion",
        attack_cooldown=0.32,
        special_cooldown=20.0,
        damage=10,
    ),
    Career(
        id="enfermeria",
        name="Enfermería",
        description="Jeringas de juguete y cuidado bajo presión.",
        color=CAREER_COLORS["enfermeria"],
        accent=(255, 235, 245),
        shape="cross",
        attack="jeringas",
        attack_name="Jeringas de juguete",
        special_name="Botiquín",
        special_description="Recupera vida.",
        special_id="botiquin",
        attack_cooldown=0.34,
        special_cooldown=17.0,
        damage=12,
        max_hp=11,
    ),
    Career(
        id="gobierno_desarrollo_municipal",
        name="Gobierno y Desarrollo Municipal",
        description="Boletas y votos para decidir el rumbo.",
        color=CAREER_COLORS["gobierno_desarrollo_municipal"],
        accent=(238, 228, 255),
        shape="building",
        attack="boletas",
        attack_name="Boletas / votos",
        special_name="Mitin",
        special_description="Confunde a enemigos cercanos.",
        special_id="mitin",
        attack_cooldown=0.38,
        special_cooldown=18.0,
        damage=12,
    ),
    Career(
        id="informatica",
        name="Informática",
        description="Líneas de código rápidas; puedes deshacer errores.",
        color=CAREER_COLORS["informatica"],
        accent=(215, 255, 215),
        shape="square",
        attack="codigo",
        attack_name="Líneas de código",
        special_name="Ctrl+Z",
        special_description="Borra proyectiles enemigos + invulnerable 2 s.",
        special_id="ctrl_z",
        attack_cooldown=0.24,
        special_cooldown=15.0,
        speed=250.0,
        damage=9,
    ),
    Career(
        id="medicina",
        name="Medicina",
        description="Estetoscopio en área reducido con lanzamiento y alcance ampliado.",
        color=CAREER_COLORS["medicina"],
        accent=(190, 230, 255),
        shape="circle",
        attack="estetoscopio",
        attack_name="Estetoscopio + lanzamiento",
        special_name="Reanimación",
        special_description="Ayuda y permite revivir una vez por partida.",
        special_id="reanimacion",
        attack_cooldown=0.46,
        special_cooldown=19.0,
        damage=14,
        max_hp=12,
    ),
    Career(
        id="nutricion",
        name="Nutrición",
        description="Frutas frescas para un combate equilibrado.",
        color=CAREER_COLORS["nutricion"],
        accent=(255, 242, 210),
        shape="apple",
        attack="frutas",
        attack_name="Frutas",
        special_name="Dieta balanceada",
        special_description="Más velocidad y daño 6 s.",
        special_id="dieta_balanceada",
        attack_cooldown=0.34,
        special_cooldown=17.0,
        damage=11,
        max_hp=11,
    ),
    Career(
        id="odontologia",
        name="Odontología",
        description="Pasta dental en abanico; limpieza a fondo.",
        color=CAREER_COLORS["odontologia"],
        accent=(235, 250, 255),
        shape="tooth",
        attack="pasta_dental",
        attack_name="Pasta dental",
        special_name="Limpieza profunda",
        special_description="Daño en área alrededor del jugador.",
        special_id="limpieza_profunda",
        attack_cooldown=0.38,
        special_cooldown=16.0,
        damage=9,
    ),
]

SECRET_CAREERS: list[Career] = [
    Career(
        id="maestria_administracion_universitaria",
        name="Maestría en Administración Universitaria",
        description="Posgrado. Gestiona recursos con una auditoría amable.",
        color=SECRET_COLORS["maestria_administracion_universitaria"],
        accent=(255, 244, 190),
        shape="scroll",
        attack="formatos",
        attack_name="Sellos oficiales mejorados",
        special_name="Auditoría total",
        special_description="Ralentiza, golpea y recupera energía.",
        special_id="auditoria_total",
        attack_cooldown=0.30,
        special_cooldown=20.0,
        damage=15,
        max_hp=12,
        secret=True,
    ),
    Career(
        id="maestria_gobierno_electronico",
        name="Maestría en Gobierno Electrónico",
        description="Posgrado. Conecta trámites y neutraliza ruido.",
        color=SECRET_COLORS["maestria_gobierno_electronico"],
        accent=(215, 230, 255),
        shape="chip",
        attack="codigo",
        attack_name="Código administrativo",
        special_name="Expediente electrónico",
        special_description="Atrae enemigos, daña y limpia proyectiles.",
        special_id="expediente_electronico",
        attack_cooldown=0.27,
        special_cooldown=18.0,
        speed=245.0,
        damage=14,
        max_hp=11,
        secret=True,
    ),
    Career(
        id="maestria_planeacion_estrategica_municipal",
        name="Maestría en Planeación Estratégica Municipal",
        description="Posgrado. Dibuja un plan y hace que el mapa trabaje.",
        color=SECRET_COLORS["maestria_planeacion_estrategica_municipal"],
        accent=(245, 225, 255),
        shape="map",
        attack="boletas",
        attack_name="Votos de planeación",
        special_name="Plan maestro",
        special_description="Crea zonas de impacto y ralentiza.",
        special_id="plan_maestro",
        attack_cooldown=0.32,
        special_cooldown=19.0,
        damage=14,
        max_hp=11,
        secret=True,
    ),
    Career(
        id="maestria_salud_publica",
        name="Maestría en Salud Pública",
        description="Posgrado. Protege al equipo y previene el caos.",
        color=SECRET_COLORS["maestria_salud_publica"],
        accent=(215, 255, 235),
        shape="cross",
        attack="frutas",
        attack_name="Opciones saludables",
        special_name="Vacunación",
        special_description="Cura, escudo, invulnerable breve y área.",
        special_id="vacunacion",
        attack_cooldown=0.32,
        special_cooldown=20.0,
        damage=13,
        max_hp=12,
        secret=True,
    ),
    Career(
        id="doctorado_gobierno_electronico",
        name="Doctorado en Gobierno Electrónico",
        description="Posgrado máximo. Todo conectado, todo listo.",
        color=SECRET_COLORS["doctorado_gobierno_electronico"],
        accent=(255, 255, 210),
        shape="crown",
        attack="codigo",
        attack_name="Gobierno digital",
        special_name="Gobierno 360°",
        special_description="Mega limpieza, daño total, escudo y bonificaciones.",
        special_id="gobierno_360",
        attack_cooldown=0.22,
        special_cooldown=24.0,
        speed=260.0,
        damage=18,
        max_hp=14,
        secret=True,
    ),
    Career(
        id="doctorado_ciencias_biomedicas",
        name="Doctorado en Ciencias Biomédicas",
        description="Investigación al límite: daño constante y resistencia brutal.",
        color=SECRET_COLORS["doctorado_ciencias_biomedicas"],
        accent=(220, 255, 240),
        shape="hexagon",
        attack="probetas",
        attack_name="Probetas avanzadas",
        special_name="Descubrimiento",
        special_description="Zona masiva de daño y curación breve.",
        special_id="descubrimiento_doctoral",
        attack_cooldown=0.26,
        special_cooldown=22.0,
        speed=245.0,
        damage=17,
        max_hp=15,
        secret=True,
    ),
    Career(
        id="doctorado_salud_publica",
        name="Doctorado en Salud Pública",
        description="La defensa máxima del campus: cura, protege y castiga.",
        color=SECRET_COLORS["doctorado_salud_publica"],
        accent=(255, 235, 225),
        shape="cross",
        attack="frutas",
        attack_name="Protocolo saludable",
        special_name="Protocolo cero",
        special_description="Cura total, escudo largo y daño en área.",
        special_id="protocolo_cero",
        attack_cooldown=0.28,
        special_cooldown=22.0,
        speed=240.0,
        damage=16,
        max_hp=16,
        secret=True,
    ),
]

ALL_CAREERS = BASE_CAREERS + SECRET_CAREERS
CAREER_BY_ID = {career.id: career for career in ALL_CAREERS}


def masters() -> list[Career]:
    return [career for career in SECRET_CAREERS if career.id.startswith("maestria_")]


def doctorates() -> list[Career]:
    return [career for career in SECRET_CAREERS if career.id.startswith("doctorado_")]

GENDERS = [
    ("h", "Hombre"),
    ("m", "Mujer"),
]

# Caché de PNG opcionales. Si no existen o no son imágenes válidas, se dibuja.
_SPRITE_CACHE: dict[str, pygame.Surface | None] = {}
SHIP_SPRITE_PATH = BASE_DIR / "assets" / "sprites" / "ship.png"
V2_SPRITES_DIR = BASE_DIR / "assets" / "UnsiGame_sprites" / "sprites_48px"
HEALTH_BAR_DIR = BASE_DIR / "assets" / "UnsiGame_sprites" / "barras_vida"
MEDICINA_STETHOSCOPE_PATH = V2_SPRITES_DIR.parent / "proyectiles" / "medicina_estetoscopio.png"
V2_CAREER_ALIASES = {
    "administracion_publica": "administracion",
    "ciencias_biomedicas": "biomedicas",
    "ciencias_empresariales": "empresariales",
    "gobierno_desarrollo_municipal": "gobierno",
}


def career_by_id(career_id: str) -> Career:
    return CAREER_BY_ID.get(career_id, BASE_CAREERS[0])


def visible_careers(secrets_unlocked: bool = False) -> list[Career]:
    return list(ALL_CAREERS if secrets_unlocked else BASE_CAREERS)


def sprite_filename(career_id: str, gender: str) -> str:
    return f"{career_id}_{'m' if gender == 'm' else 'h'}.png"


def sprite_path(career_id: str, gender: str) -> Path:
    filename = sprite_filename(career_id, gender)
    local_path = BASE_DIR / "assets" / "sprites" / filename
    if local_path.is_file():
        return local_path
    v2_career_id = V2_CAREER_ALIASES.get(career_id, career_id)
    v2_path = V2_SPRITES_DIR / sprite_filename(v2_career_id, gender)
    return v2_path if v2_path.is_file() else local_path


def _load_optional_sprite(career_id: str, gender: str) -> pygame.Surface | None:
    filename = sprite_filename(career_id, gender)
    if filename in _SPRITE_CACHE:
        return _SPRITE_CACHE[filename]
    image: pygame.Surface | None = None
    path = BASE_DIR / "assets" / "sprites" / filename
    v2_career_id = V2_CAREER_ALIASES.get(career_id, career_id)
    v2_path = V2_SPRITES_DIR / sprite_filename(v2_career_id, gender)
    try:
        if path.is_file():
            image = pygame.image.load(str(path)).convert_alpha()
        elif v2_path.is_file():
            image = pygame.image.load(str(v2_path)).convert_alpha()
    except (pygame.error, OSError, ValueError):
        image = None
    _SPRITE_CACHE[filename] = image
    return image


def _load_ship_sprite() -> pygame.Surface | None:
    key = "__ship__"
    if key in _SPRITE_CACHE:
        return _SPRITE_CACHE[key]
    image: pygame.Surface | None = None
    try:
        if SHIP_SPRITE_PATH.is_file():
            image = pygame.image.load(str(SHIP_SPRITE_PATH))
            try:
                image = image.convert_alpha()
            except pygame.error:
                # La PNG conserva su transparencia aunque no haya display inicializado.
                pass
    except (pygame.error, OSError, ValueError):
        image = None
    _SPRITE_CACHE[key] = image
    return image


def _draw_polygon(surface: pygame.Surface, color: tuple[int, int, int], points: list[tuple[int, int]]) -> None:
    pygame.draw.polygon(surface, color, points)


def draw_health_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    career_id: str,
    gender: str,
    ratio: float,
    *,
    phase: float = 0.0,
    shield: bool = False,
    damage: bool = False,
) -> bool:
    """Dibuja la barra v2 por carrera; devuelve False si el asset no existe."""
    short_id = V2_CAREER_ALIASES.get(career_id, career_id)
    gender_key = "m" if gender == "m" else "h"
    frame = load_image(HEALTH_BAR_DIR / f"{short_id}_{gender_key}_marco.png")
    if frame is None:
        return False

    output_rect = pygame.Rect(rect)
    output_w = max(1, output_rect.width)
    output_h = max(1, output_rect.height)
    ratio = max(0.0, min(1.0, ratio))
    scaled_frame = pygame.transform.scale(frame, (output_w, output_h))
    surface.blit(scaled_frame, output_rect.topleft)

    # Coordenadas documentadas en barras_vida.json sobre una placa nativa de 416×128.
    fill_x = output_rect.left + int(140 / 416 * output_w)
    fill_y = output_rect.top + int(64 / 128 * output_h)
    fill_w = int(256 / 416 * output_w)
    fill_h = int(24 / 128 * output_h)
    if fill_w <= 0 or fill_h <= 0:
        return True

    if shield:
        fill_filename = "relleno_escudo.png"
    elif damage:
        fill_filename = "relleno_dano.png"
    elif ratio <= 0.3:
        fill_filename = "relleno_critico.png"
    else:
        fill_filename = f"{short_id}_relleno.png"

    fill_source = load_image(HEALTH_BAR_DIR / fill_filename)
    if fill_source is None:
        return True

    critical = fill_filename == "relleno_critico.png"
    source_frames = 2 if critical else 1
    source_frame_w = fill_source.get_width() // source_frames
    source_frame_h = fill_source.get_height()
    if source_frame_w <= 0 or source_frame_h <= 0:
        return True
    source_frame_index = int(phase * 8) % source_frames if critical else 0
    source_rect = pygame.Rect(source_frame_index * source_frame_w, 0, source_frame_w, source_frame_h)
    source_frame = fill_source.subsurface(source_rect).copy()
    full_fill = pygame.transform.scale(source_frame, (fill_w, fill_h))
    fill_output_w = max(0, min(fill_w, int(fill_w * ratio)))
    if fill_output_w:
        cropped_fill = full_fill.subsurface(pygame.Rect(0, 0, fill_output_w, fill_h)).copy()
        surface.blit(cropped_fill, (fill_x, fill_y))
    return True


def draw_sprite(
    surface: pygame.Surface,
    career: Career | str,
    gender: str,
    center: tuple[int, int],
    size: int = 42,
    *,
    phase: float = 0.0,
    slowed: bool = False,
    confused: bool = False,
    shield: bool = False,
    invulnerable: bool = False,
    speed: bool = False,
    damage: bool = False,
    use_ship: bool = False,
) -> None:
    """Dibuja sprite propio o PNG opcional, con accesorios no humanos.

    Archivo recomendado: assets/sprites/{career_id}_{h|m}.png. Si no existe,
    se usa el sprite v2 de assets/UnsiGame_sprites/sprites_48px. No se requiere
    ninguna imagen. La diferencia hombre/mujer es de color y forma, no de
    características físicas ni juicios sobre personas reales.
    """
    if isinstance(career, str):
        career = career_by_id(career)
    gender_key = "m" if gender == "m" else "h"
    cx, cy = center
    half = size // 2
    sprite_image = _load_optional_sprite(career.id, gender_key)
    if sprite_image is None and use_ship:
        sprite_image = _load_ship_sprite()
    if sprite_image is not None:
        scaled = pygame.transform.scale(sprite_image, (size, size))
        surface.blit(scaled, scaled.get_rect(center=center))
        if career.id == "medicina":
            stethoscope_size = max(12, size // 3)
            draw_sprite_frame(
                surface,
                MEDICINA_STETHOSCOPE_PATH,
                (int(cx + half - 4), int(cy + 3)),
                (stethoscope_size, stethoscope_size),
                frames=2,
                frame_w=64,
                frame_h=64,
                frame=0,
            )
    else:
        base_color = shift_color(career.color, 18 if gender_key == "m" else -8)
        accent = career.accent
        dark = shift_color(base_color, -48)
        light = shift_color(base_color, 45)
        half = size // 2
        bob = int(math.sin(phase * 4) * 1.5)

        # Sombra y cuerpo retro. Formas alternas por género, sin assets.
        shadow = pygame.Rect(0, 0, int(size * 0.72), max(3, int(size * 0.16)))
        shadow.center = (cx, cy + half - 1)
        pygame.draw.ellipse(surface, (8, 10, 20), shadow)

        body_rect = pygame.Rect(0, 0, int(size * 0.68), int(size * 0.78))
        body_rect.center = (cx, cy + bob + int(size * 0.08))
        if career.shape in {"square", "chip", "shield"}:
            pygame.draw.rect(surface, base_color, body_rect, border_radius=4 if gender_key == "m" else 2)
        elif career.shape in {"diamond", "apple", "circle"}:
            _draw_polygon(surface, base_color, [(cx, body_rect.top), (body_rect.right, cy + bob), (cx, body_rect.bottom), (body_rect.left, cy + bob)]) if career.shape == "diamond" else pygame.draw.ellipse(surface, base_color, body_rect)
        elif career.shape in {"hexagon", "tooth"}:
            points = [
                (body_rect.left + body_rect.width // 4, body_rect.top),
                (body_rect.right - body_rect.width // 4, body_rect.top),
                (body_rect.right, body_rect.centery),
                (body_rect.right - body_rect.width // 4, body_rect.bottom),
                (body_rect.left + body_rect.width // 4, body_rect.bottom),
                (body_rect.left, body_rect.centery),
            ]
            _draw_polygon(surface, base_color, points)
        else:
            pygame.draw.rect(surface, base_color, body_rect, border_radius=5)

        if gender_key == "m":
            accent_rect = pygame.Rect(0, 0, int(size * 0.34), int(size * 0.34))
            accent_rect.midtop = (cx, body_rect.top - 3 + bob)
            _draw_polygon(surface, accent, [(accent_rect.left, accent_rect.top), (accent_rect.centerx, accent_rect.bottom), (accent_rect.right, accent_rect.top)])
        else:
            accent_rect = pygame.Rect(0, 0, int(size * 0.45), max(3, int(size * 0.13)))
            accent_rect.midtop = (cx, body_rect.top - 2 + bob)
            pygame.draw.rect(surface, accent, accent_rect, border_radius=2)

        head_rect = pygame.Rect(0, 0, int(size * 0.36), int(size * 0.32))
        head_rect.center = (cx, body_rect.top - int(size * 0.12) + bob)
        pygame.draw.rect(surface, accent, head_rect, border_radius=4)

        # Accesorio propio de cada carrera. Todo son piezas abstractas.
        if career.id == "administracion_publica":
            pygame.draw.rect(surface, accent, pygame.Rect(body_rect.right - 5, body_rect.top + 5 + bob, max(4, size // 9), max(4, size // 9)))
        elif career.id == "ciencias_biomedicas":
            pygame.draw.line(surface, accent, (body_rect.right + 2, body_rect.top + 4 + bob), (body_rect.right + 2, body_rect.top + 15 + bob), 3)
        elif career.id == "ciencias_empresariales":
            pygame.draw.circle(surface, accent, (body_rect.right + 3, body_rect.centery + bob), max(3, size // 12))
        elif career.id in {"enfermeria", "medicina", "maestria_salud_publica"}:
            cross_x = body_rect.right + 3
            cross_y = body_rect.top + 5 + bob
            pygame.draw.line(surface, accent, (cross_x, cross_y - 3), (cross_x, cross_y + 3), 2)
            pygame.draw.line(surface, accent, (cross_x - 3, cross_y), (cross_x + 3, cross_y), 2)
        elif career.id == "gobierno_desarrollo_municipal":
            pygame.draw.rect(surface, accent, pygame.Rect(body_rect.left + 4, body_rect.bottom - 8 + bob, body_rect.width - 8, 4))
        elif career.id in {"informatica", "maestria_gobierno_electronico", "doctorado_gobierno_electronico"}:
            pygame.draw.rect(surface, accent, pygame.Rect(body_rect.left + 5, body_rect.centery - 2 + bob, body_rect.width - 10, 4))
            pygame.draw.rect(surface, accent, pygame.Rect(cx - 2, body_rect.top + 5 + bob, 4, body_rect.height - 10))
        elif career.id == "nutricion":
            pygame.draw.circle(surface, accent, (body_rect.left - 3, body_rect.centery + bob), max(3, size // 13))
        elif career.id == "odontologia":
            pygame.draw.rect(surface, accent, pygame.Rect(cx - 3, body_rect.bottom - 4 + bob, 6, 5), border_radius=2)
        elif career.secret:
            pygame.draw.circle(surface, accent, (cx, body_rect.top + 6 + bob), max(3, size // 12), 1)

        pygame.draw.rect(surface, dark, body_rect, 1, border_radius=4)
        pygame.draw.rect(surface, light, pygame.Rect(body_rect.left + 3, body_rect.top + 3 + bob, max(2, body_rect.width // 5), max(2, body_rect.height // 7)))

    if shield:
        pygame.draw.circle(surface, (150, 235, 255), center, half + 4 if sprite_image is None else size // 2 + 4, 2)
    if invulnerable:
        pygame.draw.circle(surface, (255, 244, 150), center, half + 7 if sprite_image is None else size // 2 + 7, 1)
    if speed:
        # Poder activo en ambos lados, no solo en el lado izquierdo.
        pygame.draw.line(surface, (255, 209, 102), (cx - half - 5, cy - 5), (cx - half + 3, cy - 5), 2)
        pygame.draw.line(surface, (255, 209, 102), (cx - half - 7, cy + 3), (cx - half + 1, cy + 3), 2)
        pygame.draw.line(surface, (255, 209, 102), (cx + half + 5, cy - 5), (cx + half - 3, cy - 5), 2)
        pygame.draw.line(surface, (255, 209, 102), (cx + half + 7, cy + 3), (cx + half - 1, cy + 3), 2)
    if damage:
        pygame.draw.circle(surface, (255, 156, 99), center, half + 5 if sprite_image is None else size // 2 + 5, 1)
    if slowed:
        pygame.draw.rect(surface, (150, 180, 255), pygame.Rect(cx - half, cy - half, size, size), 1)
    if confused:
        pygame.draw.circle(surface, (255, 150, 230), (cx + half + 3, cy - half), 3)
    _ = mix_color  # Mantiene utilidad disponible para skins PNG futuras.
