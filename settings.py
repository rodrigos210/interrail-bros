# settings.py

import os

# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------
# The game is drawn on a small 240x160 canvas (Game Boy Advance size) and then
# blown up by a whole number with nearest-neighbour scaling, so every art pixel
# becomes a crisp square block:
#   handheld panel 480x320 -> x2     PC window -> x4 (960x640)
SCREEN_WIDTH = 240
SCREEN_HEIGHT = 160

TILE_SIZE = 16                 # one grid cell, in canvas pixels
ROWS = SCREEN_HEIGHT // TILE_SIZE   # 10 rows visible

# Old art was drawn for 40px tiles. Until an asset is redrawn (put the new file
# under art/, see assets.py) it is shrunk by this factor so the game still runs.
LEGACY_ART_SCALE = TILE_SIZE / 40   # 0.4

# Physical output. Run options (hh, hdmi, pv, lvl=..., fps...) are read in
# options.py -- see `python3 main.py help`.
from options import HANDHELD, PREVIEW, START_AT, SCALE as _SCALE_OPT

if HANDHELD or PREVIEW:
    SCALE = 2
else:
    SCALE = _SCALE_OPT or 4
DISPLAY_WIDTH, DISPLAY_HEIGHT = SCREEN_WIDTH * SCALE, SCREEN_HEIGHT * SCALE
FULLSCREEN = False   # the handheld draws to the panel itself, not via a window

# Game logic always runs at this rate, however many frames the screen can show
# (the SPI panel manages ~6-10 fps; the game must not go slow-motion).
UPDATES_PER_SECOND = 60

# Where the game starts (START_AT, from options.py):
#   lvl=map -> skip the title, open the map;  lvl=3 -> straight into level 3

FPS = 60

# ---------------------------------------------------------------------------
# Physics (canvas pixels per frame). Old 40px-tile values x 0.4, same feel.
# Jump height = JUMP_FORCE^2 / (2*GRAVITY) = 56px = 3.5 tiles.
# ---------------------------------------------------------------------------
GRAVITY = 0.32
PLAYER_SPEED = 2
JUMP_FORCE = -6
STOMP_BOUNCE = -3.2

BG_COLOR = (135, 206, 235)  # céu

# Camera dead zone: the camera only moves when the player leaves this band
CAMERA_LEFT_THRESHOLD = 64
CAMERA_RIGHT_THRESHOLD = 120
