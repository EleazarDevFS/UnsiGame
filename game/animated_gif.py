"""Fondos GIF animados con caché y respaldo de primer frame."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pygame

try:
    from PIL import Image, ImageSequence
except ImportError:  # pragma: no cover - respaldo para instalaciones mínimas
    Image = None  # type: ignore[assignment]
    ImageSequence = None  # type: ignore[assignment]

_GIF_CACHE: dict[tuple[str, int, int], AnimatedGIF] = {}


@dataclass
class AnimatedGIF:
    frames: list[pygame.Surface]
    durations: list[float]

    @property
    def duration(self) -> float:
        return sum(self.durations)

    def frame_at(self, time: float) -> pygame.Surface | None:
        if not self.frames:
            return None
        if len(self.frames) == 1:
            return self.frames[0]
        total_duration = self.duration
        if total_duration <= 0:
            return self.frames[0]
        position = max(0.0, time) % total_duration
        for frame, duration in zip(self.frames, self.durations):
            if position < duration:
                return frame
            position -= duration
        return self.frames[-1]


def _surface_from_pillow(image: Any) -> pygame.Surface:
    rgba = image.convert("RGBA")
    return pygame.image.fromstring(rgba.tobytes(), rgba.size, "RGBA")


def _load_with_pillow(path: Path, output_size: tuple[int, int]) -> AnimatedGIF | None:
    if Image is None or ImageSequence is None:
        return None
    frames: list[pygame.Surface] = []
    durations: list[float] = []
    try:
        with Image.open(path) as source:
            default_duration = float(source.info.get("duration", 120) or 120)
            resampling = Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR
            for frame in ImageSequence.Iterator(source):
                duration_ms = float(frame.info.get("duration", default_duration) or default_duration)
                duration_ms = max(20.0, duration_ms)
                resized = frame.convert("RGBA").resize(output_size, resampling)
                frames.append(_surface_from_pillow(resized))
                durations.append(duration_ms / 1000.0)
    except (OSError, ValueError, RuntimeError):
        return None
    if not frames:
        return None
    return AnimatedGIF(frames=frames, durations=durations)


def _load_with_pygame(path: Path, output_size: tuple[int, int]) -> AnimatedGIF | None:
    try:
        image = pygame.image.load(str(path))
        try:
            image = image.convert_alpha()
        except pygame.error:
            pass
        scaled = pygame.transform.scale(image, output_size)
    except (pygame.error, OSError, ValueError):
        return None
    return AnimatedGIF(frames=[scaled], durations=[0.12])


def load_animated_gif(path: str | Path, output_size: tuple[int, int]) -> AnimatedGIF:
    gif_path = Path(path)
    size = (max(1, int(output_size[0])), max(1, int(output_size[1])))
    key = (str(gif_path), size[0], size[1])
    if key in _GIF_CACHE:
        return _GIF_CACHE[key]
    animation = _load_with_pillow(gif_path, size) or _load_with_pygame(gif_path, size) or AnimatedGIF([], [])
    _GIF_CACHE[key] = animation
    return animation


def draw_animated_gif(
    surface: pygame.Surface,
    path: str | Path,
    rect: pygame.Rect,
    time: float,
    *,
    dim_alpha: int = 45,
) -> bool:
    """Dibuja un GIF escalado al rectángulo; devuelve False si no puede cargarlo."""
    output_rect = pygame.Rect(rect)
    if output_rect.width <= 0 or output_rect.height <= 0:
        return False
    animation = load_animated_gif(path, output_rect.size)
    frame = animation.frame_at(time)
    if frame is None:
        return False

    surface.blit(frame, output_rect.topleft)
    if dim_alpha > 0:
        overlay = pygame.Surface(output_rect.size, pygame.SRCALPHA)
        overlay.fill((12, 14, 24, min(255, dim_alpha)))
        surface.blit(overlay, output_rect.topleft)
    return True
