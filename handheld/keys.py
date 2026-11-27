# handheld/keys.py
# Reads keys from Linux input devices (USB keyboard now, GPIO buttons later via
# the gpio-key overlay) and feeds them into pygame, since SDL's dummy video
# driver sees no keyboard.

import pygame

import controls

try:
    import evdev
    from evdev import ecodes
except ImportError:          # python3-evdev not installed
    evdev = None


def _keymap():
    e = ecodes
    return {
        e.KEY_LEFT: pygame.K_LEFT,
        e.KEY_RIGHT: pygame.K_RIGHT,
        e.KEY_UP: pygame.K_UP,
        e.KEY_DOWN: pygame.K_DOWN,
        e.KEY_A: pygame.K_a,
        e.KEY_D: pygame.K_d,
        e.KEY_SPACE: pygame.K_SPACE,
        e.KEY_ENTER: pygame.K_RETURN,
        e.KEY_KPENTER: pygame.K_RETURN,
        e.KEY_X: pygame.K_x,          # Attack button (also confirms in menus)
        e.KEY_ESC: pygame.K_ESCAPE,   # ESC button: back to the map
    }


class KeyReader:
    def __init__(self):
        self.devices = []
        if evdev is None:
            print("[keys] python3-evdev missing: sudo apt-get install -y python3-evdev")
            return
        self.map = _keymap()
        for path in evdev.list_devices():
            dev = evdev.InputDevice(path)
            caps = dev.capabilities().get(ecodes.EV_KEY, [])
            if any(code in self.map for code in caps):
                try:
                    dev.grab()       # keep key presses away from the text console
                except OSError:
                    pass
                self.devices.append(dev)
                print(f"[keys] using {dev.path}: {dev.name}")
        if not self.devices:
            print("[keys] no keyboard/buttons found")

    def poll(self):
        for dev in list(self.devices):
            try:
                for ev in dev.read():
                    self._handle(ev)
            except BlockingIOError:
                pass                 # nothing new
            except OSError:
                self.devices.remove(dev)   # unplugged

    def _handle(self, ev):
        if ev.type != ecodes.EV_KEY:
            return
        key = self.map.get(ev.code)
        if key is None:
            return
        if ev.value == 1:            # pressed
            controls.set_held(key, True)
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
        elif ev.value == 0:          # released (2 = auto-repeat, ignored)
            controls.set_held(key, False)
            pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key))
