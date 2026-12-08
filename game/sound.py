"""Sonidos arcade generados en memoria; nunca requiere archivos de audio."""
from __future__ import annotations

import math
import random
import struct
from array import array

import pygame

_SOUNDS: dict[str, pygame.mixer.Sound | None] = {}
_MIXER_READY = False
_SAMPLE_RATE = 44100


def _sample_wave(kind: str, frequency: float, duration: float, volume: float = 0.35, sweep: float = 0.0) -> bytes:
    sample_count = max(1, int(_SAMPLE_RATE * duration))
    output = array("h")
    noise = random.Random(42)
    for index in range(sample_count):
        t = index / _SAMPLE_RATE
        progress = index / sample_count
        current_frequency = max(20.0, frequency + sweep * progress)
        if kind == "noise":
            value = noise.uniform(-1.0, 1.0)
        elif kind == "square":
            value = 1.0 if math.sin(2 * math.pi * current_frequency * t) >= 0 else -1.0
        elif kind == "saw":
            value = 2.0 * ((current_frequency * t) % 1.0) - 1.0
        else:
            value = math.sin(2 * math.pi * current_frequency * t)
        envelope = min(1.0, progress * 12.0) * max(0.0, 1.0 - progress)
        sample = int(max(-1.0, min(1.0, value * envelope * volume)) * 32767)
        output.append(sample)
    if struct.pack("=h", 1) != struct.pack("<h", 1):  # pragma: no cover - plataformas poco comunes
        output.byteswap()
    return output.tobytes()


def _make_sound(kind: str, frequency: float, duration: float, volume: float = 0.35, sweep: float = 0.0) -> pygame.mixer.Sound | None:
    try:
        return pygame.mixer.Sound(buffer=_sample_wave(kind, frequency, duration, volume, sweep))
    except (pygame.error, ValueError, TypeError):
        return None


def init_sound() -> None:
    global _MIXER_READY
    if _MIXER_READY:
        return
    try:
        pygame.mixer.init(frequency=_SAMPLE_RATE, size=-16, channels=1)
        _MIXER_READY = True
    except pygame.error:
        _MIXER_READY = False
        return

    specs = {
        "select": ("square", 440, 0.07, 0.18, 80),
        "confirm": ("square", 660, 0.12, 0.24, 220),
        "shoot": ("square", 520, 0.055, 0.12, -120),
        "hit": ("noise", 180, 0.07, 0.14, -80),
        "hurt": ("saw", 130, 0.18, 0.28, -50),
        "powerup": ("sine", 523, 0.28, 0.3, 400),
        "ally": ("sine", 392, 0.34, 0.28, 260),
        "special": ("saw", 300, 0.24, 0.28, 420),
        "wave": ("square", 330, 0.18, 0.22, 120),
        "boss": ("saw", 110, 0.55, 0.32, -35),
        "boss_defeat": ("square", 523, 0.5, 0.3, 420),
        "combo": ("sine", 740, 0.08, 0.18, 180),
        "victory": ("square", 523, 0.55, 0.3, 440),
        "gameover": ("sine", 220, 0.45, 0.28, -120),
    }
    for name, (kind, frequency, duration, volume, sweep) in specs.items():
        _SOUNDS[name] = _make_sound(kind, frequency, duration, volume, sweep)


def play(name: str, volume: float = 1.0) -> None:
    """Reproduce si el mixer existe; cualquier problema de audio se ignora."""
    if not _MIXER_READY:
        return
    sound = _SOUNDS.get(name)
    if sound is None:
        return
    try:
        sound.set_volume(max(0.0, min(1.0, volume)))
        sound.play()
    except pygame.error:
        pass
