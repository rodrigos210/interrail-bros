# controls.py
# One place to ask "is this key held?" — works with the normal pygame keyboard
# on the PC and with keys/buttons read from Linux input devices on the handheld.

import pygame

_held = set()   # pygame key codes held via the handheld input reader


def set_held(key, down):
    if down:
        _held.add(key)
    else:
        _held.discard(key)


class _Pressed:
    def __init__(self, base):
        self.base = base

    def __getitem__(self, key):
        return self.base[key] or key in _held


def get_pressed():
    """Drop-in replacement for pygame.key.get_pressed()."""
    return _Pressed(pygame.key.get_pressed())
