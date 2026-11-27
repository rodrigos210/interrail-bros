#!/usr/bin/env python3
"""
Which way of drawing to the HDMI monitor works on this Pi?
Run ON THE PI, monitor plugged in:   sudo python3 handheld/display/hdmi_test.py
Each test fills the screen with its own colour plus a moving white square
for 4 seconds. Note which colours you actually SEE on the monitor.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from handheld.hdmi import find_connected_hdmi

if os.geteuid() != 0:
    sys.exit("Run with sudo")

card = find_connected_hdmi()
if card is None:
    sys.exit("No HDMI screen detected as connected. Plug it in (and reboot) first.")

os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ["SDL_KMSDRM_DEVICE_INDEX"] = str(card)
os.environ["SDL_RENDER_SCALE_QUALITY"] = "0"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame

RED, GREEN, BLUE, YELLOW = (220, 40, 40), (40, 200, 60), (50, 90, 230), (240, 210, 40)
TESTS = [
    ("A", "RED",    RED,    "opengles2", lambda: pygame.display.set_mode((0, 0), pygame.FULLSCREEN)),
    ("B", "GREEN",  GREEN,  "opengles2", lambda: pygame.display.set_mode((240, 160), pygame.FULLSCREEN | pygame.SCALED)),
    ("C", "BLUE",   BLUE,   "opengles2", lambda: pygame.display.set_mode((240, 160), pygame.FULLSCREEN | pygame.SCALED, vsync=1)),
    ("D", "YELLOW", YELLOW, "software",  lambda: pygame.display.set_mode((240, 160), pygame.FULLSCREEN | pygame.SCALED)),
]
DESC = {"A": "plain fullscreen", "B": "GPU-scaled", "C": "GPU-scaled + vsync", "D": "software-scaled"}

print(f"HDMI on card{card}. Watch the monitor.\n")
for tid, cname, colour, renderer, make in TESTS:
    os.environ["SDL_RENDER_DRIVER"] = renderer
    pygame.display.init()
    try:
        screen = make()
    except pygame.error as e:
        print(f"Test {tid} ({DESC[tid]}): FAILED to open: {e}")
        pygame.display.quit()
        continue
    w, h = screen.get_size()
    print(f"Test {tid} ({DESC[tid]}): should show {cname} now  [surface {w}x{h}]")
    frames, t0 = 0, time.time()
    while time.time() - t0 < 4:
        pygame.event.pump()
        screen.fill(colour)
        x = int((time.time() - t0) / 4 * (w - w // 8))
        pygame.draw.rect(screen, (255, 255, 255), (x, h // 2 - h // 16, w // 8, h // 8))
        pygame.display.flip()
        frames += 1
    print(f"         ran at {frames / (time.time() - t0):.0f} fps")
    pygame.display.quit()

# ---- Test E: the real game, started exactly like `main.py hdmi lvl=map`
print("Test E (the actual game): should show the MAP for 6 seconds")
os.environ["SDL_RENDER_DRIVER"] = "opengles2"
os.chdir(ROOT)
sys.argv = ["main.py", "hdmi", "lvl=map"]
from game import Game
g = Game()
print(f"         output={g.output}  display={g.display.get_size()}  state={g.game_state}")
frames, t0 = 0, time.time()
while time.time() - t0 < 6:
    g.handle_events()
    g.update()
    g.draw()
    g.clock.tick(60)
    frames += 1
print(f"         ran at {frames / (time.time() - t0):.0f} fps")
pygame.quit()

print("\nDone. Tell Claude which you saw: RED (A), GREEN (B), BLUE (C), YELLOW (D), MAP (E).")
