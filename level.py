# level.py

import pygame
from settings import SCREEN_HEIGHT, CAMERA_LEFT_THRESHOLD, CAMERA_RIGHT_THRESHOLD, SCREEN_WIDTH
from levels.level_data import LEVELS
from ui.text import draw_text
import math


TILE_SIZE = 40
GROUND_ROWS = (10, 11, 12)  # the level ends at the last column with ground in these rows

# Images are loaded once and shared by every Level instance (matters on the Pi).
_IMAGE_CACHE = {}

def load_image(path):
    if path not in _IMAGE_CACHE:
        _IMAGE_CACHE[path] = pygame.image.load(path).convert_alpha()
    return _IMAGE_CACHE[path]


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

        self.ui_font = pygame.font.Font("ui/LowresPixel-Regular.otf", 18)

        self.platform_tiles = {
            "#": load_image("visuals/platform1.png"),
            "W": load_image("visuals/plataformas/parede_teste.png"),
            "T": load_image("visuals/plataformas/terra1.png"),
            "R": load_image("visuals/plataformas/relva1.png"),
            "w": load_image("visuals/plataformas/parede_teste3.png"),
            "M": load_image("visuals/plataformas/madeira1.png"),
            "m": load_image("visuals/plataformas/madeira2.png"),
            "S": load_image("visuals/plataformas/stone_c3.png"),
            "s": load_image("visuals/plataformas/stone_c2.png"),
            "A": load_image("visuals/plataformas/sand.png"),
            "a": load_image("visuals/plataformas/sand2.png"),
        }
        self.load_level(self.layout)

        self.world_shift = 0

        # The level ends at the last column that has ground under it.
        last_ground_col = self.find_last_ground_col()
        self.level_width = max((last_ground_col + 1) * TILE_SIZE, SCREEN_WIDTH)

        # --- Country-specific decoration, all from config ---
        self.background_images = [
            {"img": load_image(bg["path"]), "x": bg["x"], "y": bg["y"], "parallax": bg["parallax"]}
            for bg in config.get("backgrounds", [])
        ]
        self.background_signs = [
            {"img": load_image(s["path"]), "x": s["x"], "y": s["y"]}
            for s in config.get("signs", [])
        ]
        self.background_texts = [dict(t) for t in config.get("texts", [])]
        self.intro_text = dict(config["intro"]) if config.get("intro") else None

        self.sleep_monsters = [
            {
                "rect": pygame.Rect(x, y, 32, 32),
                "base_x": x,
                "base_y": y,
                "phase": 0,
                "alive": True
            }
            for (x, y) in config.get("sleep_monsters", [])
        ]

        self.revisors = []

        REVISOR_WIDTH = 30
        REVISOR_HEIGHT = 50

        for spawn_x in self.revisor_spawns:
            ground_y = self.find_ground_y(spawn_x)

            if ground_y is None:
                continue  # invalid spawn, skip safely

            self.revisors.append({
                "rect": pygame.Rect(
                    spawn_x - REVISOR_WIDTH // 2,
                    ground_y - REVISOR_HEIGHT,
                    REVISOR_WIDTH,
                    REVISOR_HEIGHT
                ),
                "base_x": spawn_x - REVISOR_WIDTH // 2,
                "base_y": ground_y - REVISOR_HEIGHT,
                "direction": -1,
                "speed": 1.2,
                "walk_timer": 0,
                "frame_index": 0,
                "alive": True,
                "velocity_y": 0
            })

        self.state = "intro"
        self.finished = False
        self.intro_duration = 2500
        self.intro_start_time = pygame.time.get_ticks()
        self.intro_walk_distance = 80
        self.intro_start_x = None
        # Exit train sits on the last stretch of ground, not over the void
        # (bottom sits 72px below the ground top, same as the arrival train)
        exit_x = self.level_width - 160
        exit_ground = min(
            r * TILE_SIZE for r in GROUND_ROWS
            if self.layout[r][last_ground_col] in self.platform_tiles
        )
        self.exit_train_rect = pygame.Rect(exit_x, exit_ground + 72 - 80, 120, 80)
        self.transport_type = "train"
        self.train_rect = pygame.Rect(40, SCREEN_HEIGHT-120, 120,80)
        self.spawn_x = self.train_rect.left + 60
        self.spawn_y = self.train_rect.bottom - 60
        self.platform_tile = load_image("visuals/platform1.png")
        self.train_tile = load_image("visuals/train1.png")
        self.exit_train_tile = load_image("visuals/train1.png")
        self.sleep_monster_image = load_image("visuals/mobs/sleep_monster.png")

        self.revisor_frames = [
            load_image("visuals/mobs/train_rev_walk1.png"),
            load_image("visuals/mobs/train_rev_walk2.png")
        ]

    def find_last_ground_col(self):
        for col in range(len(self.layout[0]) - 1, -1, -1):
            if any(self.layout[r][col] in self.platform_tiles for r in GROUND_ROWS):
                return col
        return len(self.layout[0]) - 1

    def load_level(self, layout):
        for row_index, row in enumerate(layout):
            for col_index, tile in enumerate(row):
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE

                if tile in self.platform_tiles:
                    rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
                    self.platforms.append({
                        "rect": rect,
                        "type": tile
                    })

                elif tile == "P":
                    # store spawn X at tile center
                    self.revisor_spawns.append(x + TILE_SIZE // 2)


    def scroll(self, player):
        # Scroll right
        if player.rect.x > CAMERA_RIGHT_THRESHOLD:
            shift = player.rect.x - CAMERA_RIGHT_THRESHOLD

            if self.world_shift + shift > self.level_width - SCREEN_WIDTH:
                shift = self.level_width - SCREEN_WIDTH - self.world_shift

            if shift > 0:
                player.rect.x -= shift
                self.world_shift += shift

                for platform in self.platforms:
                    platform["rect"].x -= shift
                for monster in self.sleep_monsters:
                    monster["base_x"] -= shift
                # for hole in self.floor_holes:
                #     hole.x -= shift
                for revisor in self.revisors:
                    revisor["base_x"] -= shift
                for sign in self.background_signs:
                    sign["x"] -= shift
                # for image in self.background_images:
                #     image["x"] -= shift
                for text in self.background_texts:
                    text["x"] -= shift
                # self.floor.x -= shift
                self.exit_train_rect.x -= shift   
                if self.intro_text:
                    self.intro_text["x"] -= shift




        # Scroll left
        elif player.rect.x < CAMERA_LEFT_THRESHOLD:
            shift = CAMERA_LEFT_THRESHOLD - player.rect.x

            if self.world_shift - shift < 0:
                shift = self.world_shift

            if shift > 0:
                player.rect.x += shift
                self.world_shift -= shift

                for platform in self.platforms:
                    platform["rect"].x += shift
                for monster in self.sleep_monsters:
                    monster["base_x"] += shift
                # for hole in self.floor_holes:
                #     hole.x += shift
                for revisor in self.revisors:
                    revisor["base_x"] += shift
                for sign in self.background_signs:
                    sign["x"] += shift
                for text in self.background_texts:
                    text["x"] += shift
                # for image in self.background_images:
                #     image["x"] += shift
                # self.floor.x += shift
                self.exit_train_rect.x += shift   
                if self.intro_text:
                    self.intro_text["x"] += shift


    
    def get_colliders(self, player=None):
        return [p["rect"] for p in self.platforms]

    def draw_platforms(self, screen):
        for platform in self.platforms:
            rect = platform["rect"]
            tile = self.platform_tiles[platform["type"]]

            y = rect.top - (tile.get_height() - rect.height)

            screen.blit(tile, (rect.x, y))


    def draw_train(self, screen):
        img_w = self.train_tile.get_width()
        img_h = self.train_tile.get_height()

        # Anchor train to the ground using the rect
        x = self.train_rect.centerx - img_w // 2
        y = self.train_rect.bottom - img_h

        screen.blit(self.train_tile, (x, y))

    def draw_exit_train(self, screen):
        img_w = self.train_tile.get_width()
        img_h = self.train_tile.get_height()

        # Anchor train to the ground using the rect
        x = self.exit_train_rect.centerx - img_w // 2
        y = self.exit_train_rect.bottom - img_h

        screen.blit(self.exit_train_tile, (x, y))

    def draw_background_signs(self, screen):
        for sign in self.background_signs:
            screen.blit(sign["img"], (sign["x"], sign["y"]))

    def draw_background_images(self, screen):
        for bg in self.background_images:
            draw_x = bg["x"] - self.world_shift * bg["parallax"]

            screen.blit(
                bg["img"],
                (draw_x, bg["y"])
            )



    def draw_background_texts(self, screen):
        for t in self.background_texts:
            draw_text(
                screen,
                t["text"],
                t["size"],
                t["x"],
                t["y"],
                t["color"]
            )

    def draw_text_block(self, surface, text, x, y, width, font, color, line_spacing=4):
        words = []
        for line in text.split("\n"):
            words.append(line.split(" "))
            words.append(["\n"])
        words.pop()  # remove last extra newline

        x_start = x
        y_offset = 0
        line = ""

        for word_group in words:
            if word_group == ["\n"]:
                rendered = font.render(line, True, color)
                surface.blit(rendered, (x_start, y + y_offset))
                y_offset += font.get_height() + line_spacing
                line = ""
                continue

            for word in word_group:
                test_line = line + word + " "
                if font.size(test_line)[0] <= width:
                    line = test_line
                else:
                    rendered = font.render(line, True, color)
                    surface.blit(rendered, (x_start, y + y_offset))
                    y_offset += font.get_height() + line_spacing
                    line = word + " "

        if line:
            rendered = font.render(line, True, color)
            surface.blit(rendered, (x_start, y + y_offset))



    def draw(self, screen, player):
        # draw floor
        #pygame.draw.rect(screen, (50, 200, 50), self.floor)
        self.draw_background_images(screen)
        # self.draw_floor(screen)
        self.draw_platforms(screen)
        pygame.draw.rect(screen, (20,20,20), self.exit_train_rect)

        
        self.draw_background_signs(screen)
        self.draw_background_texts(screen)
        if self.intro_text:
            self.draw_text_block(
                screen,
                self.intro_text["text"],
                self.intro_text["x"],
                self.intro_text["y"],
                self.intro_text["width"],
                self.ui_font,
                self.intro_text["color"]
            )
        
        



        # draw platforms
        # for platform in self.platforms:
        #     pygame.draw.rect(screen, (60, 60, 60), platform)

        if self.state == "intro":
            draw_text(screen, "Arrival by train", 24, SCREEN_WIDTH // 2, 80)
            self.draw_train(screen)

        elif self.state == "exiting":
            draw_text(screen, "Next stop...", 24, SCREEN_WIDTH // 2, 80)

        self.draw_exit_train(screen)

        progress = min(
            player.distance_travelled / self.level_width,
            1.0
        )
        bar_width = 200
        bar_height = 10
        x = SCREEN_WIDTH - bar_width - 20
        y = 20

        pygame.draw.rect(
            screen,
            (180, 180, 180),
            (x, y, bar_width, bar_height)
        )

        fill_width = int(bar_width * progress)

        pygame.draw.rect(
            screen,
            (200, 50, 50),
            (x, y, fill_width, bar_height)
        )
        for monster in self.sleep_monsters:
            if not monster["alive"]:
                continue

            rect = monster["rect"]
            screen.blit(
                self.sleep_monster_image,
                (
                    rect.centerx - self.sleep_monster_image.get_width() // 2,
                    rect.bottom - self.sleep_monster_image.get_height()
                )
            )


        for revisor in self.revisors:
            if not revisor["alive"]:
                continue

            image = self.revisor_frames[revisor["frame_index"]]

            if revisor["direction"] < 0:
                image = pygame.transform.flip(image, True, False)

            screen.blit(
                image,
                (
                    revisor["rect"].centerx - image.get_width() // 2,
                    revisor["rect"].bottom - image.get_height()
                )
            )

    def update_state(self, player):
        if self.state == "intro":
            if self.intro_start_x == None:
                self.intro_start_x = player.rect.x

            player.can_move = False
            player.scripted_velocity_x = 2  # walking right

            walked_enough = player.rect.x >= self.intro_start_x + self.intro_walk_distance
            # Safety: if something blocks the walk, don't stay stuck in the intro
            timed_out = pygame.time.get_ticks() - self.intro_start_time > self.intro_duration
            if walked_enough or timed_out:
                player.scripted_velocity_x = 0
                player.can_move = True
                self.state = "playing"
        elif self.state == "exiting":
            player.scripted_velocity_x = 2

            boarded = player.rect.left > self.exit_train_rect.right
            # Safety: if a wall blocks the walk-off, finish anyway
            timed_out = pygame.time.get_ticks() - self.exit_start_time > 1500
            if boarded or timed_out:
                player.scripted_velocity_x = 0
                self.finished = True

    def respawn_player(self, player):
        player.rect.topleft = (self.spawn_x, self.spawn_y)
        player.velocity_y = 0

    def is_solid_at(self, x, y):
        for platform in self.platforms:
            if platform["rect"].collidepoint(x, y):
                return True
        return False


    def is_on_ground(self, rect):
        return self.is_solid_at(rect.centerx, rect.bottom + 1)

    
    def resolve_monster_horizontal_collision(self, monster):
        for platform in self.platforms:
            if monster["rect"].colliderect(platform["rect"]):
                if monster["direction"] > 0:
                    # Moving right → hit left side of platform
                    monster["rect"].right = platform["rect"].left
                else:
                    # Moving left → hit right side of platform
                    monster["rect"].left = platform["rect"].right

                monster["base_x"] = monster["rect"].x
                monster["direction"] *= -1  # turn around

    # def find_ground_y(self, x):
    #         for platform in self.platforms:
    #             if platform["rect"].left <= x <= platform["rect"].right:
    #                 return platform["rect"].top
    #         return None
    
    def find_ground_y(self, x):
        ground_y = None

        for platform in self.platforms:
            rect = platform["rect"]
            if rect.left <= x <= rect.right:
                if ground_y is None or rect.top < ground_y:
                    ground_y = rect.top

        return ground_y


    def find_ground_below(self, x, y):
        """Top of the closest platform at column x whose top is at or below y."""
        best = None
        for platform in self.platforms:
            rect = platform["rect"]
            if rect.left <= x < rect.right and rect.top >= y - 1:
                if best is None or rect.top < best:
                    best = rect.top
        return best

    def update(self, player):


        # --- Monster motion ---
        for monster in self.sleep_monsters:
            if not monster["alive"]:
                continue

            monster["phase"] += 0.05

            x_offset = math.sin(monster["phase"]) * 20
            y_offset = math.cos(monster["phase"] * 2) * 6

            monster["rect"].x = monster["base_x"] + int(x_offset)
            monster["rect"].y = monster["base_y"] + int(y_offset)

        # (Falling into the void is handled once, in game.py)

        # --- Monster collisions ---
        for monster in self.sleep_monsters:
            if not monster["alive"]:
                continue

            if player.rect.colliderect(monster["rect"]):
                player_bottom = player.rect.bottom
                monster_top = monster["rect"].top

                if player.velocity_y > 0 and player_bottom - monster_top < 12:
                    # STOMP!
                    monster["alive"] = False
                    player.velocity_y = -8
                else:
                    player.take_damage()

        for revisor in self.revisors:
            if not revisor["alive"]:
                continue

            # --- CHASE PLAYER ---
            dx = player.rect.centerx - revisor["rect"].centerx

            CHASE_DISTANCE = 600
            STOP_DISTANCE = 20

            if abs(dx) < CHASE_DISTANCE and abs(dx) > STOP_DISTANCE:
                revisor["direction"] = 1 if dx > 0 else -1
                revisor["base_x"] += revisor["direction"] * revisor["speed"]

            # --- APPLY X POSITION ---
            revisor["rect"].x = int(revisor["base_x"])
            self.resolve_monster_horizontal_collision(revisor)

            # --- HOLE DETECTION ---
            probe_x = revisor["rect"].centerx + revisor["direction"] * 16
            probe_y = revisor["rect"].bottom + 2

            on_ground = self.is_on_ground(revisor["rect"])

            floor_ahead = self.is_solid_at(probe_x, probe_y)

            if on_ground and not floor_ahead:
                revisor["velocity_y"] = -10
                revisor["base_x"] += revisor["direction"] * 20

            # --- GRAVITY ---
            revisor["velocity_y"] += 0.45
            revisor["rect"].y += revisor["velocity_y"]

            # --- VERTICAL COLLISION WITH TILES ---
            for platform in self.platforms:
                tile_rect = platform["rect"]
                if revisor["rect"].colliderect(tile_rect):
                    if revisor["velocity_y"] > 0:  # falling
                        revisor["rect"].bottom = tile_rect.top
                        revisor["velocity_y"] = 0
                    elif revisor["velocity_y"] < 0:  # jumping
                        revisor["rect"].top = tile_rect.bottom
                        revisor["velocity_y"] = 0

            # --- FLOOR COLLISION ---

            # --- WALK ANIMATION ---
            revisor["walk_timer"] += 1
            if revisor["walk_timer"] > 15:
                revisor["walk_timer"] = 0
                revisor["frame_index"] = (revisor["frame_index"] + 1) % 2



        

        for revisor in self.revisors:
            if not revisor["alive"]:
                continue

            if player.rect.colliderect(revisor["rect"]):
                # Revisor cannot be stomped
                player.take_damage()









    def check_exit(self, player):
        if self.state == "playing" and player.rect.colliderect(self.exit_train_rect):
            self.state = "exiting"
            self.exit_start_time = pygame.time.get_ticks()
            player.can_move = False
            player.scripted_velocity_x = 2



