# game.py

import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BG_COLOR,
    DISPLAY_WIDTH, DISPLAY_HEIGHT, FULLSCREEN, SMOOTH_SCALE
)
from player import Player
from level import Level
from levels.level_manager import LevelManager
from ui.map_screen import draw_map
from ui.screens import draw_start_screen, draw_game_over_screen, draw_end_screen


GAME_START = "start"
GAME_MAP = "map"
GAME_LEVEL = "level"
GAME_OVER = "game_over"
GAME_END = "end"


class Game:
    def __init__(self):
        pygame.init()
        flags = pygame.FULLSCREEN if FULLSCREEN else 0
        self.display = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT), flags)
        # Everything is drawn onto this 768x512 canvas, then scaled to the display.
        # Use the size we actually got (fullscreen may differ from what we asked)
        # and fit it keeping the 3:2 shape, with black bars if needed.
        dw, dh = self.display.get_size()
        k = min(dw / SCREEN_WIDTH, dh / SCREEN_HEIGHT)
        self.out_size = (round(SCREEN_WIDTH * k), round(SCREEN_HEIGHT * k))
        self.out_pos = ((dw - self.out_size[0]) // 2, (dh - self.out_size[1]) // 2)
        self.scaled = self.out_size != (SCREEN_WIDTH, SCREEN_HEIGHT)
        if self.scaled:
            self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
            self.out_frame = pygame.Surface(self.out_size).convert()
        else:
            self.screen = self.display
        if FULLSCREEN:
            pygame.mouse.set_visible(False)
        pygame.display.set_caption("Interrail Bros.")
        self.clock = pygame.time.Clock()
        self.running = True

        self.level_manager = LevelManager()
        self.player = Player()
        self.level = None
        self.game_state = GAME_START
        self.heart_image = pygame.image.load("ui/lives.png").convert_alpha()

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()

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
        # spawn_x/y are world coordinates; convert to screen with world_shift
        self.player.rect.topleft = (
            self.level.spawn_x - self.level.world_shift,
            self.level.spawn_y
        )
        self.player.velocity_y = 0
        self.player.prev_x = self.player.rect.x
        self.last_safe_world_x = self.level.spawn_x
        self.player_last_bottom = self.player.rect.bottom

    def respawn_at_last_safe_ground(self):
        """After a fall, put the player back on the last ground they stood on."""
        screen_x = self.last_safe_world_x - self.level.world_shift
        ground_y = self.level.find_ground_below(screen_x + self.player.rect.width // 2,
                                                self.player_last_bottom)
        if ground_y is None:
            self.reset_player_position()
            return
        self.player.rect.x = screen_x
        self.player.rect.bottom = ground_y
        self.player.velocity_y = 0
        self.player.prev_x = self.player.rect.x

    # ------------------------------------------------------------------
    # Loop
    # ------------------------------------------------------------------
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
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
                elif event.key == pygame.K_RETURN:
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

        # Remember where the player last stood safely (world coords),
        # stepping back a tile so we don't respawn right on the edge of a gap
        if self.player.on_ground:
            back = -40 if self.player.facing_right else 40
            candidate_x = self.player.rect.x + back
            if self.level.is_solid_at(candidate_x + self.player.rect.width // 2,
                                      self.player.rect.bottom + 1):
                self.last_safe_world_x = candidate_x + self.level.world_shift
                self.player_last_bottom = self.player.rect.bottom

        # Falling into the void: lose a life, respawn on the last safe ground
        if self.player.rect.top > SCREEN_HEIGHT + 50:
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
        spacing = 6
        x_start = 20
        y = 20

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
            self.player.draw(self.screen)
            self.draw_lives()

        elif self.game_state == GAME_OVER:
            draw_game_over_screen(self.screen)

        elif self.game_state == GAME_END:
            draw_end_screen(self.screen)

        if self.scaled:
            scale = pygame.transform.smoothscale if SMOOTH_SCALE else pygame.transform.scale
            scale(self.screen, self.out_size, self.out_frame)
            self.display.blit(self.out_frame, self.out_pos)

        pygame.display.flip()
