# game.py

import os
import pygame
from options import SHOW_FPS, OUTPUT
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BG_COLOR,
    DISPLAY_WIDTH, DISPLAY_HEIGHT, FULLSCREEN, TILE_SIZE,
    HANDHELD, UPDATES_PER_SECOND, START_AT
)
from assets import load_image
from player import Player
from level import Level
from levels.level_manager import LevelManager
from ui.map_screen import draw_map
from ui.screens import draw_start_screen, draw_game_over_screen, draw_end_screen


# Keys that "confirm" in menus: Enter on a keyboard, the Attack button (X) on the handheld
CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_x)

GAME_START = "start"
GAME_MAP = "map"
GAME_LEVEL = "level"
GAME_OVER = "game_over"
GAME_END = "end"


class Game:
    def __init__(self):
        # Where frames go:
        #   "window" - PC
        #   "hdmi"   - handheld with a TV/monitor plugged in: GPU, 60 fps
        #   "panel"  - handheld built-in SPI screen
        # `hdmi` / `panel` options force one (see options.py).
        self.output = "window"
        if HANDHELD:
            from handheld.hdmi import find_connected_hdmi, find_any_hdmi
            hdmi_card = None
            if OUTPUT == "auto":
                hdmi_card = find_connected_hdmi()
            elif OUTPUT == "hdmi":
                hdmi_card = find_connected_hdmi()
                if hdmi_card is None:
                    print("[hdmi] no HDMI screen detected as connected; trying anyway")
                    hdmi_card = find_any_hdmi()
                    if hdmi_card is None:
                        print("[hdmi] this Pi has no HDMI output enabled; using the built-in screen")
            if hdmi_card is not None:
                os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
                os.environ["SDL_KMSDRM_DEVICE_INDEX"] = str(hdmi_card)
                os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "0")   # sharp pixels
                # The Pi's GPU speaks OpenGL ES, not desktop OpenGL: without this
                # SDL picks its desktop-GL renderer and every frame upload fails.
                os.environ.setdefault("SDL_RENDER_DRIVER", "opengles2")
                self.output = "hdmi"
            else:
                # SDL can't drive the SPI panel; render off-screen, Panel copies frames over
                os.environ["SDL_VIDEODRIVER"] = "dummy"
                self.output = "panel"
        pygame.init()

        self.display = None
        if self.output == "hdmi":
            try:
                # The GPU scales the 240x160 canvas up to the TV (fast, sharp).
                self.display = pygame.display.set_mode(
                    (SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED, vsync=1)
                print(f"[hdmi] playing on the HDMI screen (card{os.environ['SDL_KMSDRM_DEVICE_INDEX']})")
            except pygame.error as e:
                print(f"[hdmi] HDMI screen found but could not open it ({e}); using the built-in screen")
                pygame.display.quit()
                os.environ["SDL_VIDEODRIVER"] = "dummy"
                pygame.display.init()
                self.output = "panel"
        if self.display is None:
            flags = pygame.FULLSCREEN if FULLSCREEN else 0
            self.display = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT), flags)
        # Everything is drawn onto this 240x160 canvas, then blown up by a whole
        # number (nearest-neighbour, so pixels stay sharp) to fit the display,
        # with black bars if the display isn't an exact multiple.
        dw, dh = self.display.get_size()
        k = max(1, int(min(dw / SCREEN_WIDTH, dh / SCREEN_HEIGHT)))
        self.out_size = (round(SCREEN_WIDTH * k), round(SCREEN_HEIGHT * k))
        self.out_pos = ((dw - self.out_size[0]) // 2, (dh - self.out_size[1]) // 2)
        self.scaled = self.out_size != (SCREEN_WIDTH, SCREEN_HEIGHT)
        if self.scaled:
            self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
            self.out_frame = pygame.Surface(self.out_size).convert()
        else:
            self.screen = self.display
        if FULLSCREEN or self.output == "hdmi":
            pygame.mouse.set_visible(False)

        self.panel = None
        self.keys = None
        if self.output == "panel":
            from handheld.panel import Panel
            self.panel = Panel()
        if HANDHELD:
            from handheld.keys import KeyReader
            self.keys = KeyReader()
        pygame.display.set_caption("Interrail Bros.")
        self.clock = pygame.time.Clock()
        self.running = True

        self.level_manager = LevelManager()
        self.player = Player()
        self.level = None
        self.game_state = GAME_START
        self.heart_image = load_image("ui/lives.png")

        self.apply_start_option()

    def run(self):
        # Fixed-timestep loop: the game logic always advances 60 steps per real
        # second; drawing happens once per loop, as fast as the screen allows.
        step_ms = 1000 / UPDATES_PER_SECOND
        lag = 0.0
        last = pygame.time.get_ticks()
        frames, fps_t0 = 0, last

        while self.running:
            if self.output != "panel":
                self.clock.tick(FPS)       # PC: cap at 60 fps, don't burn CPU

            now = pygame.time.get_ticks()
            lag += min(now - last, 250)    # cap so a long hiccup doesn't explode
            last = now

            self.handle_events()
            steps = 0
            while lag >= step_ms and steps < 15:
                self.update()
                lag -= step_ms
                steps += 1

            self.draw()

            # INTERRAIL_FPS=1 prints the real frames per second every 2 s
            if SHOW_FPS:
                frames += 1
                if now - fps_t0 >= 2000:
                    print(f"[fps] {frames * 1000 / (now - fps_t0):.1f}")
                    frames, fps_t0 = 0, now

        pygame.quit()

    # ------------------------------------------------------------------
    # State changes
    # ------------------------------------------------------------------
    def start_selected_level(self):
        """Load the level under the map cursor. Lives carry over between levels."""
        lives = self.player.lives
        self.level = Level(self.level_manager.get_selected_config())
        self.player = Player()
        self.player.lives = lives
        self.reset_player_position()
        self.game_state = GAME_LEVEL

    def apply_start_option(self):
        """INTERRAIL_START=map skips the title; INTERRAIL_START=<1-9> opens that level."""
        if START_AT == "map":
            self.game_state = GAME_MAP
        elif START_AT.isdigit():
            n = int(START_AT)
            if 1 <= n <= len(self.level_manager.levels):
                self.level_manager.selected_index = n - 1
                self.start_selected_level()
            else:
                print(f"INTERRAIL_START={START_AT}: pick a level from 1 to {len(self.level_manager.levels)}")

    def new_game(self):
        self.level_manager.reset_progress()
        self.player = Player()  # back to full lives
        self.game_state = GAME_MAP

    def to_game_pos(self, pos):
        """Convert a display (mouse/touch) position to game coordinates."""
        if not self.scaled:
            return pos
        return (
            (pos[0] - self.out_pos[0]) * SCREEN_WIDTH // self.out_size[0],
            (pos[1] - self.out_pos[1]) * SCREEN_HEIGHT // self.out_size[1],
        )

    def reset_player_position(self):
        # everything is in world coordinates now; the camera follows by itself
        self.player.set_position(self.level.spawn_x, self.level.spawn_y)
        self.player.velocity_y = 0
        self.last_safe_world_x = self.level.spawn_x
        self.player_last_bottom = self.player.rect.bottom

    def respawn_at_last_safe_ground(self):
        """After a fall, put the player back on the last ground they stood on."""
        x = self.last_safe_world_x
        ground_y = self.level.find_ground_below(x + self.player.rect.width // 2,
                                                self.player_last_bottom)
        if ground_y is None:
            self.reset_player_position()
            return
        self.player.set_position(x, ground_y - self.player.rect.height)
        self.player.velocity_y = 0

    # ------------------------------------------------------------------
    # Loop
    # ------------------------------------------------------------------
    def handle_events(self):
        if self.keys:
            self.keys.poll()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            # ESC: leave the level and go back to the map (never quits the game)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.game_state == GAME_LEVEL:
                    self.game_state = GAME_MAP
                continue

            if event.type == pygame.KEYDOWN and event.key in CONFIRM_KEYS:
                if self.game_state == GAME_START:
                    self.game_state = GAME_MAP
                    continue
                if self.game_state in (GAME_OVER, GAME_END):
                    self.new_game()
                    continue

            if self.game_state != GAME_MAP:
                continue

            # --- Keyboard navigation ---
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    self.level_manager.move_selection(1)
                elif event.key == pygame.K_LEFT:
                    self.level_manager.move_selection(-1)
                elif event.key in CONFIRM_KEYS:
                    self.start_selected_level()

            # --- Mouse selection ---
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i, level in enumerate(self.level_manager.levels):
                    if level["rect"].collidepoint(self.to_game_pos(event.pos)):
                        self.level_manager.selected_index = i

    def update(self):
        if self.game_state != GAME_LEVEL:
            return

        self.player.update(self.level.get_colliders(self.player))
        self.level.update(self.player)
        self.level.update_state(self.player)
        self.level.check_exit(self.player)
        self.level.scroll(self.player)

        # Remember where the player last stood safely,
        # stepping back a tile so we don't respawn right on the edge of a gap
        if self.player.on_ground:
            back = -TILE_SIZE if self.player.facing_right else TILE_SIZE
            candidate_x = self.player.rect.x + back
            if self.level.is_solid_at(candidate_x + self.player.rect.width // 2,
                                      self.player.rect.bottom + 1):
                self.last_safe_world_x = candidate_x
                self.player_last_bottom = self.player.rect.bottom

        # Falling into the void: lose a life, respawn on the last safe ground
        if self.player.rect.top > SCREEN_HEIGHT + 20:
            self.player.take_damage()
            self.respawn_at_last_safe_ground()

        if self.player.lives <= 0:
            self.game_state = GAME_OVER
            return

        if self.level.finished:
            if self.level_manager.advance():
                self.game_state = GAME_MAP
            else:
                self.game_state = GAME_END

    def draw_lives(self):
        spacing = 2
        x_start = 4
        y = 4

        for i in range(self.player.lives):
            x = x_start + i * (self.heart_image.get_width() + spacing)
            self.screen.blit(self.heart_image, (x, y))

    def draw(self):
        if self.game_state == GAME_START:
            draw_start_screen(self.screen)

        elif self.game_state == GAME_MAP:
            draw_map(self.screen, self.level_manager,
                     self.to_game_pos(pygame.mouse.get_pos()))

        elif self.game_state == GAME_LEVEL:
            self.screen.fill(BG_COLOR)
            self.level.draw(self.screen, self.player)
            self.player.draw(self.screen, self.level.camera_x)
            self.draw_lives()

        elif self.game_state == GAME_OVER:
            draw_game_over_screen(self.screen)

        elif self.game_state == GAME_END:
            draw_end_screen(self.screen)

        if self.scaled:
            pygame.transform.scale(self.screen, self.out_size, self.out_frame)
            self.display.blit(self.out_frame, self.out_pos)

        if self.panel:
            self.panel.show(self.display)
        else:
            pygame.display.flip()
