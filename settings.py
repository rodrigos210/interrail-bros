# settings.py

import os

# Internal game resolution: all game logic, levels and art use this.
SCREEN_WIDTH = 768
SCREEN_HEIGHT = 512

# Physical output. On the PC the window is the game resolution.
# On the handheld, run with:  INTERRAIL_HANDHELD=1 python3 main.py
# and every frame is scaled down to the 480x320 TFT (same 3:2 shape, factor 0.625).
HANDHELD = os.environ.get("INTERRAIL_HANDHELD") == "1"

if HANDHELD:
    DISPLAY_WIDTH, DISPLAY_HEIGHT = 480, 320
    FULLSCREEN = True
else:
    DISPLAY_WIDTH, DISPLAY_HEIGHT = SCREEN_WIDTH, SCREEN_HEIGHT
    FULLSCREEN = False

# Smooth scaling looks nicer at 0.625x but costs more CPU.
# If the Pi Zero can't hold 60 FPS, set this to False (nearest-neighbour).
SMOOTH_SCALE = True

FPS = 60

GRAVITY = 0.8
PLAYER_SPEED = 5
JUMP_FORCE = -15

BG_COLOR = (135, 206, 235)  # céu

CAMERA_LEFT_THRESHOLD = 200
CAMERA_RIGHT_THRESHOLD = 400

