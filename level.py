# level.py
# Everything here lives in WORLD coordinates (pixels from the level's top-left
# corner on the 240x160 canvas). Nothing moves when the screen scrolls: the
# camera (self.camera_x) just says which slice of the world is on screen, and
# every draw subtracts it.

import math
import pygame

from assets import load_image
from settings import (
    SCREEN_WIDTH, TILE_SIZE, ROWS, GRAVITY, STOMP_BOUNCE,
    CAMERA_LEFT_THRESHOLD, CAMERA_RIGHT_THRESHOLD,
)
from levels.level_data import LEVELS
from player import PLAYER_H
from ui.text import draw_text, get_font

T = TILE_SIZE
GROUND_ROWS = (ROWS - 2, ROWS - 1)  # the level ends at the last column with ground in these rows

# Sizes in canvas pixels (old 40px-tile values x 0.4)
REVISOR_W, REVISOR_H = 12, 20
MONSTER_SIZE = 13
TRAIN_W, TRAIN_H = 48, 32
TRAIN_SINK = 29          # the train sprite's bottom sits this far below the ground top

REVISOR_SPEED = 0.48
REVISOR_GRAVITY = 0.18
REVISOR_HOP = -4         # jump over holes
REVISOR_HOP_PUSH = 8     # extra push forward when hopping
CHASE_DISTANCE = 15 * T  # about one screen
STOP_DISTANCE = 8

MONSTER_SWAY_X = 8
MONSTER_SWAY_Y = 2.4


def tiles(v):
    """Level data positions are in tiles -> pixels."""
    return round(v * T)


class Level:
    def __init__(self, config=None):
        if config is None:
            config = LEVELS[0]

        self.config = config
        # Pad ragged rows so every row has the same width
        width_tiles = max(len(row) for row in config["layout"])
        self.layout = [row.ljust(width_tiles, ".") for row in config["layout"]]

        self.platforms = []
        self.revisor_spawns = []

        self.ui_font = get_font(8)

        self.platform_tiles = {
            "#": load_image("visuals/platform1.png"),
            "W": load_image("visuals/plataformas/rock1.png"),
            "T": load_image("visuals/plataformas/terra0.png"),
            "R": load_image("visuals/plataformas/relva0.png"),
            "w": load_image("visuals/plataformas/rock2.png"),
            "M": load_image("visuals/plataformas/marble1.png"),
            "m": load_image("visuals/plataformas/marble2.png"),
            "S": load_image("visuals/plataformas/stone3.png"),
            "s": load_image("visuals/plataformas/stone2.png"),
            "A": load_image("visuals/plataformas/sand1.png"),
            "a": load_image("visuals/plataformas/sand2.png"),
        }

        self.load_level(self.layout)
        self.platform_rects = [p["rect"] for p in self.platforms]

        # Tiles grouped by column, so collision checks only look at the few
        # columns around a character instead of every tile in the level
        # (big speed-up on the Pi Zero).
        self.cols = {}
        for rect in self.platform_rects:
            self.cols.setdefault(rect.x // T, []).append(rect)

        self.camera_x = 0

        # The level ends at the last column that has ground under it.
        last_ground_col = self.find_last_ground_col()
        self.level_width = max((last_ground_col + 1) * T, SCREEN_WIDTH)

        # --- Country-specific decoration, all from config (tiles -> pixels) ---
        self.background_images = [
            {"img": load_image(bg["path"]), "x": tiles(bg["x"]), "y": tiles(bg["y"]),
             "parallax": bg["parallax"]}
            for bg in config.get("backgrounds", [])
        ]
        self.background_signs = [
            {"img": load_image(s["path"]), "x": tiles(s["x"]), "y": tiles(s["y"])}
            for s in config.get("signs", [])
        ]
        self.background_texts = [
            dict(t, x=tiles(t["x"]), y=tiles(t["y"])) for t in config.get("texts", [])
        ]
        intro = config.get("intro")
        self.intro_text = (
            dict(intro, x=tiles(intro["x"]), y=tiles(intro["y"]), width=tiles(intro["width"]))
            if intro else None
        )

        self.sleep_monsters = []
        for (x, y) in config.get("sleep_monsters", []):
            px, py = tiles(x), tiles(y)
            self.sleep_monsters.append({
                "rect": pygame.Rect(px, py, MONSTER_SIZE, MONSTER_SIZE),
                "base_x": px,
                "base_y": py,
                "phase": 0,
                "alive": True,
            })

        self.revisors = []
        for spawn_x in self.revisor_spawns:
            ground_y = self.find_ground_y(spawn_x)
            if ground_y is None:
                continue  # invalid spawn, skip safely
            x = spawn_x - REVISOR_W // 2
            y = ground_y - REVISOR_H
            self.revisors.append({
                "rect": pygame.Rect(x, y, REVISOR_W, REVISOR_H),
                "base_x": float(x),
                "y": float(y),
                "direction": -1,
                "speed": REVISOR_SPEED,
                "walk_timer": 0,
                "frame_index": 0,
                "alive": True,
                "velocity_y": 0,
            })

        self.state = "intro"
        self.finished = False

        self.intro_duration = 2500
        self.intro_start_time = pygame.time.get_ticks()
        self.intro_walk_distance = 2 * T
        self.intro_start_x = None

        # Arrival train on the left, on the first ground column
        first_ground = self.ground_top_at_col(0)
        if first_ground is None:
            first_ground = GROUND_ROWS[0] * T
        self.train_rect = pygame.Rect(T, first_ground + TRAIN_SINK - TRAIN_H, TRAIN_W, TRAIN_H)
        self.spawn_x = self.train_rect.left + TRAIN_W // 2
        self.spawn_y = first_ground - PLAYER_H - 2   # just above the ground; the player drops onto it

        # Exit train sits on the last stretch of ground, not over the void
        exit_ground = self.ground_top_at_col(last_ground_col)
        if exit_ground is None:
            exit_ground = GROUND_ROWS[0] * T
        self.exit_train_rect = pygame.Rect(self.level_width - 4 * T,
                                           exit_ground + TRAIN_SINK - TRAIN_H,
                                           TRAIN_W, TRAIN_H)

        self.transport_type = "train"
        self.train_tile = load_image("visuals/train1.png")
        self.exit_train_tile = load_image("visuals/train1.png")   # TODO: own exit-train sprite
        self.sleep_monster_image = load_image("visuals/mobs/sleep_monster.png")
        self.revisor_frames = [
            load_image("visuals/mobs/train_rev_walk1.png"),
            load_image("visuals/mobs/train_rev_walk2.png"),
        ]

    # ------------------------------------------------------------------
    # Building
    # ------------------------------------------------------------------
    def find_last_ground_col(self):
        for col in range(len(self.layout[0]) - 1, -1, -1):
            if any(self.layout[r][col] in self.platform_tiles for r in GROUND_ROWS):
                return col
        return len(self.layout[0]) - 1

    def ground_top_at_col(self, col):
        tops = [r * T for r in GROUND_ROWS if self.layout[r][col] in self.platform_tiles]
        return min(tops) if tops else None

    def load_level(self, layout):
        for row_index, row in enumerate(layout):
            for col_index, tile in enumerate(row):
                x = col_index * T
                y = row_index * T
                if tile in self.platform_tiles:
                    self.platforms.append({
                        "rect": pygame.Rect(x, y, T, T),
                        "type": tile,
                    })
                elif tile == "P":
                    # store spawn X at tile center
                    self.revisor_spawns.append(x + T // 2)

    # ------------------------------------------------------------------
    # Camera
    # ------------------------------------------------------------------
    def scroll(self, player):
        """Move the camera so the player stays inside the dead zone."""
        screen_x = player.rect.x - self.camera_x
        if screen_x > CAMERA_RIGHT_THRESHOLD:
            self.camera_x = player.rect.x - CAMERA_RIGHT_THRESHOLD
        elif screen_x < CAMERA_LEFT_THRESHOLD:
            self.camera_x = player.rect.x - CAMERA_LEFT_THRESHOLD
        self.camera_x = max(0, min(self.camera_x, self.level_width - SCREEN_WIDTH))

    @property
    def world_shift(self):
        # old name, kept so nothing outside breaks
        return self.camera_x

    def rects_near(self, rect, margin=2):
        """Tiles in the columns overlapping `rect`, plus `margin` columns each side."""
        out = []
        cols = self.cols
        for col in range(rect.left // T - margin, rect.right // T + margin + 1):
            out.extend(cols.get(col, ()))
        return out

    def rects_in_col(self, x):
        return self.cols.get(int(x) // T, ())

    def get_colliders(self, player=None):
        if player is None:
            return self.platform_rects
        return self.rects_near(player.rect)

    # ------------------------------------------------------------------
    # Drawing (world -> screen: subtract camera_x)
    # ------------------------------------------------------------------
    def draw_platforms(self, screen):
        cam = self.camera_x
        first_col = cam // T - 1
        last_col = (cam + SCREEN_WIDTH) // T + 1
        for platform in self.platforms:
            rect = platform["rect"]
            col = rect.x // T
            if col < first_col or col > last_col:
                continue        # off screen
            tile = self.platform_tiles[platform["type"]]
            # Tiles bigger than the 16px cell (e.g. 18x18 with a 1px outline)
            # are centred sideways, so neighbouring outlines overlap; extra
            # height goes upwards (grass tufts etc. stick out on top).
            over = (tile.get_width() - T) // 2
            screen.blit(tile, (rect.x - cam - over, rect.bottom - tile.get_height() + over))

    def _draw_train(self, screen, image, rect):
        x = rect.centerx - image.get_width() // 2 - self.camera_x
        y = rect.bottom - image.get_height()       # anchored to the ground
        screen.blit(image, (x, y))

    def draw_background_signs(self, screen):
        for sign in self.background_signs:
            screen.blit(sign["img"], (sign["x"] - self.camera_x, sign["y"]))

    def draw_background_images(self, screen):
        for bg in self.background_images:
            draw_x = bg["x"] - self.camera_x * bg["parallax"]
            screen.blit(bg["img"], (round(draw_x), bg["y"]))

    def draw_background_texts(self, screen):
        for t in self.background_texts:
            draw_text(screen, t["text"], t["size"], t["x"] - self.camera_x, t["y"], t["color"])

    def draw_text_block(self, surface, text, x, y, width, font, color, line_spacing=1):
        words = []
        for line in text.split("\n"):
            words.append(line.split(" "))
            words.append(["\n"])
        words.pop()  # remove last extra newline

        y_offset = 0
        line = ""

        def emit(line_text):
            nonlocal y_offset
            surface.blit(font.render(line_text, False, color), (x, y + y_offset))
            y_offset += font.get_height() + line_spacing

        for word_group in words:
            if word_group == ["\n"]:
                emit(line)
                line = ""
                continue
            for word in word_group:
                test_line = line + word + " "
                if font.size(test_line)[0] <= width:
                    line = test_line
                else:
                    emit(line)
                    line = word + " "
        if line:
            emit(line)

    def draw_progress_bar(self, screen, player):
        progress = max(0.0, min(player.rect.centerx / self.level_width, 1.0))
        bar_width, bar_height = 80, 4
        x = SCREEN_WIDTH - bar_width - 4
        y = 4
        pygame.draw.rect(screen, (180, 180, 180), (x, y, bar_width, bar_height))
        pygame.draw.rect(screen, (200, 50, 50), (x, y, int(bar_width * progress), bar_height))

    def draw(self, screen, player):
        cam = self.camera_x

        self.draw_background_images(screen)
        self.draw_platforms(screen)
        self.draw_background_signs(screen)
        self.draw_background_texts(screen)

        if self.intro_text:
            self.draw_text_block(
                screen,
                self.intro_text["text"],
                self.intro_text["x"] - cam,
                self.intro_text["y"],
                self.intro_text["width"],
                self.ui_font,
                self.intro_text["color"],
            )

        if self.state == "intro":
            draw_text(screen, "Arrival by train", 8, SCREEN_WIDTH // 2, 7)
            self._draw_train(screen, self.train_tile, self.train_rect)
        elif self.state == "exiting":
            draw_text(screen, "Next stop...", 8, SCREEN_WIDTH // 2, 7)

        self._draw_train(screen, self.exit_train_tile, self.exit_train_rect)
        self.draw_progress_bar(screen, player)

        for monster in self.sleep_monsters:
            if not monster["alive"]:
                continue
            rect = monster["rect"]
            img = self.sleep_monster_image
            screen.blit(img, (rect.centerx - img.get_width() // 2 - cam,
                              rect.bottom - img.get_height()))

        for revisor in self.revisors:
            if not revisor["alive"]:
                continue
            image = self.revisor_frames[revisor["frame_index"]]
            if revisor["direction"] < 0:
                image = pygame.transform.flip(image, True, False)
            screen.blit(image, (revisor["rect"].centerx - image.get_width() // 2 - cam,
                                revisor["rect"].bottom - image.get_height()))

    # ------------------------------------------------------------------
    # Level flow
    # ------------------------------------------------------------------
    def update_state(self, player):
        if self.state == "intro":
            if self.intro_start_x is None:
                self.intro_start_x = player.rect.x

            player.can_move = False
            player.scripted_velocity_x = 0.8  # walking right

            walked_enough = player.rect.x >= self.intro_start_x + self.intro_walk_distance
            # Safety: if something blocks the walk, don't stay stuck in the intro
            timed_out = pygame.time.get_ticks() - self.intro_start_time > self.intro_duration
            if walked_enough or timed_out:
                player.scripted_velocity_x = 0
                player.can_move = True
                self.state = "playing"

        elif self.state == "exiting":
            player.scripted_velocity_x = 0.8
            boarded = player.rect.left > self.exit_train_rect.right
            # Safety: if a wall blocks the walk-off, finish anyway
            timed_out = pygame.time.get_ticks() - self.exit_start_time > 1500
            if boarded or timed_out:
                player.scripted_velocity_x = 0
                self.finished = True

    def check_exit(self, player):
        if self.state == "playing" and player.rect.colliderect(self.exit_train_rect):
            self.state = "exiting"
            self.exit_start_time = pygame.time.get_ticks()
            player.can_move = False
            player.scripted_velocity_x = 0.8

    def respawn_player(self, player):
        player.set_position(self.spawn_x, self.spawn_y)
        player.velocity_y = 0

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def is_solid_at(self, x, y):
        for rect in self.rects_in_col(x):
            if rect.collidepoint(x, y):
                return True
        return False

    def is_on_ground(self, rect):
        return self.is_solid_at(rect.centerx, rect.bottom + 1)

    def resolve_monster_horizontal_collision(self, monster):
        for rect in self.rects_near(monster["rect"]):
            if monster["rect"].colliderect(rect):
                if monster["direction"] > 0:
                    monster["rect"].right = rect.left   # moving right -> hit left side
                else:
                    monster["rect"].left = rect.right   # moving left -> hit right side
                monster["base_x"] = float(monster["rect"].x)
                monster["direction"] *= -1              # turn around

    def find_ground_y(self, x):
        ground_y = None
        for rect in self.platform_rects if x % T == 0 else self.rects_in_col(x):
            if rect.left <= x <= rect.right:
                if ground_y is None or rect.top < ground_y:
                    ground_y = rect.top
        return ground_y

    def find_ground_below(self, x, y):
        """Top of the closest platform at column x whose top is at or below y."""
        best = None
        for rect in self.rects_in_col(x):
            if rect.left <= x < rect.right and rect.top >= y - 1:
                if best is None or rect.top < best:
                    best = rect.top
        return best

    # ------------------------------------------------------------------
    # Enemies
    # ------------------------------------------------------------------
    def update(self, player):
        # --- Sleep monsters: float around their spot ---
        for monster in self.sleep_monsters:
            if not monster["alive"]:
                continue
            monster["phase"] += 0.05
            monster["rect"].x = monster["base_x"] + round(math.sin(monster["phase"]) * MONSTER_SWAY_X)
            monster["rect"].y = monster["base_y"] + round(math.cos(monster["phase"] * 2) * MONSTER_SWAY_Y)

        # (Falling into the void is handled once, in game.py)

        for monster in self.sleep_monsters:
            if not monster["alive"]:
                continue
            if player.rect.colliderect(monster["rect"]):
                if player.velocity_y > 0 and player.rect.bottom - monster["rect"].top < 5:
                    monster["alive"] = False          # STOMP!
                    player.velocity_y = STOMP_BOUNCE
                else:
                    player.take_damage()

        # --- Revisors: chase the player, hop over holes ---
        for revisor in self.revisors:
            if not revisor["alive"]:
                continue

            dx = player.rect.centerx - revisor["rect"].centerx
            if STOP_DISTANCE < abs(dx) < CHASE_DISTANCE:
                revisor["direction"] = 1 if dx > 0 else -1
                revisor["base_x"] += revisor["direction"] * revisor["speed"]

            revisor["rect"].x = round(revisor["base_x"])
            self.resolve_monster_horizontal_collision(revisor)

            # hole ahead? hop
            probe_x = revisor["rect"].centerx + revisor["direction"] * 6
            probe_y = revisor["rect"].bottom + 1
            if self.is_on_ground(revisor["rect"]) and not self.is_solid_at(probe_x, probe_y):
                revisor["velocity_y"] = REVISOR_HOP
                revisor["base_x"] += revisor["direction"] * REVISOR_HOP_PUSH

            # gravity
            revisor["velocity_y"] += REVISOR_GRAVITY
            revisor["y"] += revisor["velocity_y"]
            revisor["rect"].y = round(revisor["y"])

            for rect in self.rects_near(revisor["rect"]):
                if revisor["rect"].colliderect(rect):
                    if revisor["velocity_y"] > 0:       # falling
                        revisor["rect"].bottom = rect.top
                    elif revisor["velocity_y"] < 0:     # jumping
                        revisor["rect"].top = rect.bottom
                    revisor["velocity_y"] = 0
                    revisor["y"] = float(revisor["rect"].y)

            # walk animation
            revisor["walk_timer"] += 1
            if revisor["walk_timer"] > 15:
                revisor["walk_timer"] = 0
                revisor["frame_index"] = (revisor["frame_index"] + 1) % 2

        for revisor in self.revisors:
            if revisor["alive"] and player.rect.colliderect(revisor["rect"]):
                player.take_damage()      # revisors can't be stomped
