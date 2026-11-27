# ui/text.py

import pygame

FONT_PATH = "ui/LowresPixel-Regular.otf"
_FONT_CACHE = {}


def get_font(size):
    # Loading a font from disk every frame is slow (very noticeable on the Pi),
    # so each size is loaded once and reused.
    # The pixel font is crisp at sizes 8 and 16 (multiples of 8).
    if size not in _FONT_CACHE:
        _FONT_CACHE[size] = pygame.font.Font(FONT_PATH, size)
    return _FONT_CACHE[size]


def draw_text(
    screen,
    text,
    size,
    x,
    y,
    color=(0, 0, 0),
    center=True
):
    font = get_font(size)
    # antialias off: on a tiny canvas smoothing just blurs the pixel font
    text_surface = font.render(text, False, color)
    text_rect = text_surface.get_rect()

    if center:
        text_rect.center = (round(x), round(y))
    else:
        text_rect.topleft = (round(x), round(y))

    screen.blit(text_surface, text_rect)
