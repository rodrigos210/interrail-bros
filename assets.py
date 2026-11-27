# assets.py
# One place to load images. Each image is loaded once and shared.
#
# Redrawing art for the new 240x160 / 16px-tile scale:
#   save the new file under  art/  with the same sub-path, e.g.
#       visuals/avatar/idle1.png   ->  art/avatar/idle1.png
#       visuals/plataformas/relva1.png -> art/plataformas/relva1.png
#       ui/lives.png               ->  art/ui/lives.png
#   The game picks the art/ version up automatically and uses it as-is.
#   Anything not redrawn yet is loaded from the old place and shrunk
#   (x0.4, or to `legacy_size` for full-screen images), so the game always runs.

import os
import pygame

from settings import LEGACY_ART_SCALE

ART_DIR = "art"
_CACHE = {}


def new_art_path(path):
    """visuals/avatar/idle1.png -> art/avatar/idle1.png ; ui/lives.png -> art/ui/lives.png"""
    rel = path[len("visuals/"):] if path.startswith("visuals/") else path
    return os.path.join(ART_DIR, rel)


def load_image(path, legacy_size=None, alpha=True):
    """Load `path` for the 240x160 canvas.

    legacy_size: (w, h) to stretch an *old* full-screen image to (e.g. the map).
    New art from art/ is never resized.
    """
    key = (path, legacy_size)
    if key in _CACHE:
        return _CACHE[key]

    new_path = new_art_path(path)
    if os.path.exists(new_path):
        img = pygame.image.load(new_path)
        img = img.convert_alpha() if alpha else img.convert()
    else:
        img = pygame.image.load(path)
        img = img.convert_alpha() if alpha else img.convert()
        if legacy_size is None:
            w, h = img.get_size()
            legacy_size = (max(1, round(w * LEGACY_ART_SCALE)),
                           max(1, round(h * LEGACY_ART_SCALE)))
        # smooth shrink: only a stop-gap until the asset is redrawn
        img = pygame.transform.smoothscale(img, legacy_size)

    _CACHE[key] = img
    return img


def is_legacy(path):
    return not os.path.exists(new_art_path(path))
