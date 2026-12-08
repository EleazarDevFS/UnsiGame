"""Carga y renderizado de spritesheets horizontales."""
from __future__ import annotations

from pathlib import Path

import pygame

_IMAGE_CACHE: dict[str, pygame.Surface | None] = {}
_FRAME_CACHE: dict[tuple[str, int, int, int], list[pygame.Surface]] = {}


def load_image(path: str | Path) -> pygame.Surface | None:
    key = str(Path(path))
    if key in _IMAGE_CACHE:
        return _IMAGE_CACHE[key]
    image: pygame.Surface | None = None
    try:
        image = pygame.image.load(key)
        try:
            image = image.convert_alpha()
        except pygame.error:
            # La PNG conserva su transparencia aunque no haya display inicializado.
            pass
    except (pygame.error, OSError, ValueError):
        image = None
    _IMAGE_CACHE[key] = image
    return image


def horizontal_frames(path: str | Path, frames: int, frame_w: int, frame_h: int) -> list[pygame.Surface]:
    key = (str(Path(path)), frames, frame_w, frame_h)
    if key in _FRAME_CACHE:
        return _FRAME_CACHE[key]
    source = load_image(path)
    result: list[pygame.Surface] = []
    if source is not None and frames > 0:
        for index in range(frames):
            source_rect = pygame.Rect(index * frame_w, 0, frame_w, frame_h)
            if source_rect.right <= source.get_width() and source_rect.bottom <= source.get_height():
                result.append(source.subsurface(source_rect).copy())
    _FRAME_CACHE[key] = result
    return result


def draw_sprite_frame(
    surface: pygame.Surface,
    path: str | Path,
    center: tuple[int, int],
    output_size: tuple[int, int],
    *,
    frames: int = 1,
    frame_w: int,
    frame_h: int,
    frame: int = 0,
    angle: float = 0.0,
) -> bool:
    """Dibuja un frame; devuelve False para permitir un fallback procedural."""
    available = horizontal_frames(path, frames, frame_w, frame_h)
    if not available:
        return False
    image = available[frame % len(available)]
    width = max(1, int(output_size[0]))
    height = max(1, int(output_size[1]))
    scaled = pygame.transform.scale(image, (width, height))
    if angle:
        scaled = pygame.transform.rotate(scaled, angle)
    surface.blit(scaled, scaled.get_rect(center=center))
    return True
