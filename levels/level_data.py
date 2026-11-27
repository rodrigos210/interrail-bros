# level_data.py
# Grid: 10 rows tall, variable width. Tile size = 16px (settings.TILE_SIZE).
# Screen = 240x160 (15 tiles wide, 10 tall). Levels scroll horizontally.
#
# Tile key:
#   .  = empty
#   P  = revisor spawn (enemy)
#   #  = generic platform
#   W  = wall tall (dark)       w = wall short (dark)
#   T  = earth/soil             R = grass top
#   M  = wood plank (light)     m = wood plank (dark)
#   S  = stone (light)          s = stone (dark)
#   A  = sand (light)           a = sand (dark)
#
# Row 0    = headroom (keep empty, the player's head goes here)
# Row 1-4  = upper play area (platform tiers on rows 1 and 3 work well:
#            each tier is a 2-row jump from the one below)
# Row 5-7  = main play zone (obstacles, enemies)
# Row 8    = ground top layer
# Row 9    = ground base layer
# Jump height is 3.5 tiles: from the ground you can reach row 5 tops.
#
# (Converted from the old 13-row grid: old rows 0, 1 and 12 were removed,
#  so old row 3 is now row 1. The original is in _backup_pre_rescale/.)
#
# Each level starts with a train on the left, ends with an exit train on the right.
# The player spawns just right of the left train.

# ---------------------------------------------------------------------------
# LEVEL 1 — POLAND (POL)
# Stone city. Flat, introductory. 1 revisor spawn. Small gaps.
# ---------------------------------------------------------------------------
LEVEL_1 = [
    # 0
    "........................................................................................................................................",
    # 1
    ".................................................RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR........................................",
    # 2
    "........................................................................................................................................",
    # 3
    "......................................................RRRRR...............................................RRRRR.......................",
    # 4
    "........................................................................................................................................",
    # 5
    ".W.................................................................................................................................W..",
    # 6
    ".w........WWW.........................................................WWW............................................................",
    # 7
    "Pw........www.........................................................www............................................................",
    # 8
    "SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS...............................................................................................................",
    # 9
    "ssssssssssssssssssssssssssssssSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS",
]

# ---------------------------------------------------------------------------
# LEVEL 2 — AUSTRIA (AUS)
# Alpine wooden platforms. Small gaps introduced. 1 revisor.
# Theme: M/m wood planks, R grass accents. Slightly more vertical.
# ---------------------------------------------------------------------------
LEVEL_2 = [
    # 0
    "...........................................................................................................",
    # 1
    "................RRRRR.......................................RRRRR.......................................",
    # 2
    "...........................................................................................................",
    # 3
    ".....................MMMMMM..............MMMMMM................................MMMMMM...................",
    # 4
    "...........................................................................................................",
    # 5
    ".W.....MMMM.............MMMM..............MMMM.............MMMM...............................W......",
    # 6
    ".w.....mmmm.............mmmm..............mmmm.............mmmm...............................w......",
    # 7
    "Pw.....mmmm....P.......mmmm..............mmmm.............mmmm...............................w......",
    # 8
    "MMMMMMMMMMMM.......MMMMMMMMMMMM....MMMMMMMMMMMM.....MMMMMMMMMM....MMMMMMMMMMMMMMMMMMMMMMMMMMM......",
    # 9
    "mmmmmmmmmmmmMMMMMMMmmmmmmmmmmmmMMMMmmmmmmmmmmmmmMMMMmmmmmmmmmmmMMMmmmmmmmmmmmmmmmmmmmmmmmmmmmm......",
]

# ---------------------------------------------------------------------------
# LEVEL 3 — SLOVAKIA (SVK)
# Rolling hills, earth+grass. First real gaps over the void. 2 revisors.
# Theme: R/T grass and earth, W walls as rocky outcrops.
# ---------------------------------------------------------------------------
LEVEL_3 = [
    # 0
    ".............................................................................................................",
    # 1
    "....................RRRRRR...............................RRRRRR...................................RRRRRR...",
    # 2
    ".............................................................................................................",
    # 3
    ".................TTTTTTTTTT....................TTTTTTTTTT................................TTTTTTTTTT.......",
    # 4
    ".............................................................................................................",
    # 5
    ".W.....RRRR.............................RRRR...............................RRRR.......................W..",
    # 6
    ".w.....TTTT.............................TTTT...............................TTTT.......................w..",
    # 7
    "Pw.....TTTT......P......................TTTT.......P.......................TTTT.......................w..",
    # 8
    "RRRRRRRRRRRRR.........RRRRRRRRRRRR.............RRRRRRRRRRRR.........RRRRRRRRRRR.........RRRRRRRRRRRR.",
    # 9
    "TTTTTTTTTTTTTRRRRRRRRTTTTTTTTTTTTRRRRRRRRRRRRTTTTTTTTTTTTRRRRRRRRRTTTTTTTTTTTRRRRRRRTTTTTTTTTTTT.",
]

# ---------------------------------------------------------------------------
# LEVEL 4 — HUNGARY (HUN)
# Stone ruins + sand. Wider gaps, platforms at varied heights. 2 revisors.
# Theme: S/s stone + A/a sand, mix of heights.
# ---------------------------------------------------------------------------
LEVEL_4 = [
    # 0
    "...................................................................................................................",
    # 1
    "...............AAAAA.......................................AAAAA......................................AAAAA...",
    # 2
    "...................................................................................................................",
    # 3
    "..................SSSSSS.......................SSSSSS...............................SSSSSS...................",
    # 4
    "...................................................................................................................",
    # 5
    ".W.....AAAA.......SSSS........AAAA.......SSSS.......AAAA.......SSSS.......AAAA.......................W.....",
    # 6
    ".w.....aaaa.......ssss........aaaa.......ssss.......aaaa.......ssss.......aaaa.......................w.....",
    # 7
    "Pw.....aaaa......P.ssss.......aaaa.......ssss......Paaaa.......ssss.......aaaa.......................w.....",
    # 8
    "SSSSSSSSSSSS..........SSSSSSSSSS.........SSSSSSSSSS..........SSSSSSSSSSS.........SSSSSSSSSSSSSSSSSS.....",
    # 9
    "ssssssssssssSSSSSSSSSSssssssssssSSSSSSSSSSssssssssssSSSSSSSSSSsssssssssssSSSSSSSSsssssssssssssssssss.....",
]

# ---------------------------------------------------------------------------
# LEVEL 5 — SERBIA (SER)
# Urban grunge. Tighter corridors with walls, more revisors. 3 revisor spawns.
# Theme: W/w walls + S/s stone. Narrower passages.
# ---------------------------------------------------------------------------
LEVEL_5 = [
    # 0
    "......................................................................................................................",
    # 1
    "..........WWWW.....................................WWWW.....................................WWWW.................",
    # 2
    "......................................................................................................................",
    # 3
    ".................SSSS..................................SSSS..................................SSSS...............",
    # 4
    "......................................................................................................................",
    # 5
    ".W..SSSS....WWWW.....SSSS....WWWW....SSSS....WWWW....SSSS....WWWW....SSSS....WWWW....SSSS...............W....",
    # 6
    ".w..ssss....wwww.....ssss....wwww....ssss....wwww....ssss....wwww....ssss....wwww....ssss...............w....",
    # 7
    "Pw..ssss....wwww..P..ssss....wwww..P.ssss....wwww....ssss....wwww..P.ssss....wwww....ssss...............w....",
    # 8
    "SSSSSSSSSSSSSSSS......SSSSSSSSSSSSSS......SSSSSSSSSSSSSS......SSSSSSSSSSSSSS......SSSSSSSSSSSSSSSSSSSSSS....",
    # 9
    "ssssssssssssssssSSSSSSssssssssssssssSSSSSSssssssssssssssSSSSSSssssssssssssssSSSSSSssssssssssssssssssssss....",
]

# ---------------------------------------------------------------------------
# LEVEL 6 — MONTENEGRO (MON)
# Coastal cliffs. Big jumps, tall drops, 3 revisor spawns.
# Theme: A/a sand + S/s stone. Dramatic height changes.
# ---------------------------------------------------------------------------
LEVEL_6 = [
    # 0
    "...............................................................................................................................",
    # 1
    "............SSSSS.......................................SSSSS.........................................SSSSS...",
    # 2
    "...............................................................................................................................",
    # 3
    ".........................AAAAA..............AAAAA...............................AAAAA.......AAAAA.........",
    # 4
    "...............................................................................................................................",
    # 5
    ".W...AAAA...........SSSS.........AAAA.............SSSS.........AAAA..............SSSS................W....",
    # 6
    ".w...aaaa...........ssss.........aaaa.............ssss.........aaaa..............ssss................w....",
    # 7
    "Pw...aaaa.....P.....ssss.........aaaa....P........ssss.........aaaa....P.........ssss................w....",
    # 8
    "AAAAAAAAAA..........SSSSSSSSS..........AAAAAAAAAA..........SSSSSSSSSS.........AAAAAAAAAAAAAAAAAAAAAA....",
    # 9
    "aaaaaaaaaaaSSSSSSSSAsssssssssAAAAAAAAAAAAaaaaaaaaaaaSSSSSSSSSSsssssssssAAAAAAAAAAaaaaaaaaaaaaaaaaaaaa....",
]

# ---------------------------------------------------------------------------
# LEVEL 7 — BOSNIA & HERZEGOVINA (BHZ)
# Forest/bridge theme. Wooden platforms over void, gaps over nothing. 3 revisors.
# Theme: M/m wood. Many floating platforms, gaps over void.
# ---------------------------------------------------------------------------
LEVEL_7 = [
    # 0
    "...............................................................................................................................",
    # 1
    "..........MMMMMMM..................MMMMMMM..........................MMMMMMM..................................",
    # 2
    "...............................................................................................................................",
    # 3
    ".....MMMMMM.....................................MMMMMM.....................................MMMMMM..........",
    # 4
    "...............................................................................................................................",
    # 5
    ".W...MMMM..........MMMM.........MMMM.........MMMM.........MMMM..........MMMM.................W............",
    # 6
    ".w...mmmm..........mmmm.........mmmm.........mmmm.........mmmm..........mmmm.................w............",
    # 7
    "Pw...mmmm....P.....mmmm.....P...mmmm.....P...mmmm.........mmmm....P.....mmmm.................w............",
    # 8
    "MMMMMMMMMM.........MMMMMMMMMM.......MMMMMMMMMM.......MMMMMMMMMM.......MMMMMMMMMMMMMMMMMMMMMMMM............",
    # 9
    "mmmmmmmmmmMMMMMMMMMmmmmmmmmmmMMMMMMMmmmmmmmmmmMMMMMMMmmmmmmmmmmMMMMMMMmmmmmmmmmmmmmmmmmmmmmmmm............",
]

# ---------------------------------------------------------------------------
# LEVEL 8 — CROATIA (CRO)
# Island hopping. Widest gaps, sand and grass. 4 revisor spawns.
# Theme: A/a sand + R grass. Large gaps between island platforms.
# ---------------------------------------------------------------------------
LEVEL_8 = [
    # 0
    "...................................................................................................................................",
    # 1
    ".................AAAAA...........................................AAAAA.........................................AAAAA..",
    # 2
    "...................................................................................................................................",
    # 3
    "..............................RRRRRR................RRRRRR..........................RRRRRR....................",
    # 4
    "...................................................................................................................................",
    # 5
    ".W....AAAA.............RRRR..............AAAA..............RRRR.............AAAA.......................W....",
    # 6
    ".w....aaaa.............TTTT..............aaaa..............TTTT.............aaaa.......................w....",
    # 7
    "Pw....aaaa....P........TTTT.........P...aaaa.....P.........TTTT.....P......aaaa.......................w....",
    # 8
    "AAAAAAAAAAA.............RRRRRRRRRR.............AAAAAAAAAA..............RRRRRRRRR.........AAAAAAAAAAAAA....",
    # 9
    "aaaaaaaaaaaaAAAAAAAAAAAATTTTTTTTTTAAAAAAAAAAAAaaaaaaaaaaaARRRRRRRRRRRRTTTTTTTTTAAAAAAAAAaaaaaaaaaaaaaaa..",
]

# ---------------------------------------------------------------------------
# LEVEL 9 — SLOVENIA (SVN)
# Alpine finale. Mixed terrain, hardest layout. 4 revisor spawns.
# Theme: S/s stone + M/m wood + R grass. Alternating platforms, tight jumps.
# ---------------------------------------------------------------------------
LEVEL_9 = [
    # 0
    "...............................................................................................................................",
    # 1
    "......RRRRRR...............................MMMMM.......RRRRRR...............................SSSSS...........",
    # 2
    "...............................................................................................................................",
    # 3
    "..............SSSSS.....MMMMM.................................SSSSS.....MMMMM.............................S..",
    # 4
    "...............................................................................................................................",
    # 5
    ".W...RRRR....SSSS...MMMM....RRRR....SSSS....MMMM....RRRR....SSSS....MMMM....RRRR....SSSS..........W......",
    # 6
    ".w...TTTT....ssss...mmmm....TTTT....ssss....mmmm....TTTT....ssss....mmmm....TTTT....ssss..........w......",
    # 7
    "Pw...TTTT..P.ssss...mmmm.P..TTTT....ssss..P.mmmm....TTTT..P.ssss...mmmm.P..TTTT....ssss..........w......",
    # 8
    "RRRRRRRRRR.....SSSSSSSSSS.....MMMMMMMMMM.....RRRRRRRRRR.....SSSSSSSSSS.....MMMMMMMMMMMMMMMMMMMMMM......",
    # 9
    "TTTTTTTTTTRRRRRssssssssssMMMMMMmmmmmmmmmmRRRRRRRRRRRSSSSSSSSSSRRRRRmmmmmmmmmmTTTTTTTTTTTmmmmmmmmmm......",
]


# ===========================================================================
# LEVEL CONFIG
# Everything country-specific lives here, so a new level = new data, no code.
# All x/y positions are in TILES from the level's top-left corner
# (1 tile = 16px; fractions are fine, e.g. 4.5). Text sizes are in pixels:
# the pixel font is crisp at 8 and 16.
#
#   name         short code shown on the map
#   layout       tile grid above (rows may have different lengths; they are
#                padded with "." automatically)
#   backgrounds  list of {"path", "x", "y", "parallax"}  (parallax 0 = fixed)
#   signs        list of {"path", "x", "y"}
#   texts        list of {"text", "x", "y", "size", "color"}   (x, y = centre)
#   intro        {"text", "x", "y", "width", "color"} or None   (x, y = top-left)
#   sleep_monsters  list of (x, y) positions
# ===========================================================================

CITY_Y = 5.8          # city names, just above the obstacles
CITY_SIZE = 16
CITY_COLOR = (40, 40, 40)

LEVELS = [
    {
        "name": "POL",
        "layout": LEVEL_1,
        "backgrounds": [
            {"path": "visuals/backgrounds/pol_bg_5.png", "x": 0, "y": -4.5, "parallax": 0.05},
        ],
        "signs": [
            {"path": "visuals/placas/warsaw_placa.png", "x": 4.25, "y": 7.05},
        ],
        "texts": [
            {"text": "Pica",     "x": 0.5,  "y": 6.05,   "size": 8,  "color": "white"},
            {"text": "KRAKÓW",   "x": 32.5, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR},
            {"text": "OŚWIĘCIM", "x": 62.5, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR},
        ],
        "intro": {
            "text": (
                "Olá, amigo! Bem vindo à Polónia.\n"
                "Os controlos são muito simples,\n"
                "é tudo nas setas por isso tu safas-te\n"
                "Neste nível, para te ajudar, prendi o pica.\n"
                "Mas nos próximos ele vai te logicamente perseguir \n"
                "e não há como te livrares dele."
            ),
            "x": 2.5, "y": 1.25, "width": 12.5, "color": (255, 255, 255),
        },
        "sleep_monsters": [(15, 7.2)],
    },
    # --- Placeholders: replace texts/backgrounds/signs as you make the art ---
    {"name": "AUS", "layout": LEVEL_2, "backgrounds": [], "signs": [],
     "texts": [{"text": "WIEN", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "SVK", "layout": LEVEL_3, "backgrounds": [], "signs": [],
     "texts": [{"text": "BRATISLAVA", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "HUN", "layout": LEVEL_4, "backgrounds": [], "signs": [],
     "texts": [{"text": "BUDAPEST", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "SER", "layout": LEVEL_5, "backgrounds": [], "signs": [],
     "texts": [{"text": "BEOGRAD", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "MON", "layout": LEVEL_6, "backgrounds": [], "signs": [],
     "texts": [{"text": "MONTENEGRO", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "BHZ", "layout": LEVEL_7, "backgrounds": [], "signs": [],
     "texts": [{"text": "SARAJEVO", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "CRO", "layout": LEVEL_8, "backgrounds": [], "signs": [],
     "texts": [{"text": "ZAGREB", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
    {"name": "SVN", "layout": LEVEL_9, "backgrounds": [], "signs": [],
     "texts": [{"text": "LJUBLJANA", "x": 15, "y": CITY_Y, "size": CITY_SIZE, "color": CITY_COLOR}],
     "intro": None, "sleep_monsters": []},
]
