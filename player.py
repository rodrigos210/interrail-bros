# player.py
# Positions are WORLD coordinates (pixels from the level's left edge) on the
# 240x160 canvas. x/y are kept as floats because speeds are now fractions of a
# pixel per frame; self.rect is the rounded hitbox used for collisions.

import pygame
import controls
from assets import load_image, is_legacy
from settings import (
    GRAVITY,
    PLAYER_SPEED,
    JUMP_FORCE
)

PLAYER_W = 10   # hitbox; the sprite (16x32) is drawn centred on it, feet on the bottom
PLAYER_H = 28   # a bit shorter than the sprite so hair/cap can brush ceilings


class Player:
    def __init__(self):
        self.width = PLAYER_W
        self.height = PLAYER_H

        self.rect = pygame.Rect(40, 40, self.width, self.height)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        self.max_lives = 3
        self.lives = self.max_lives

        self.invulnerable = False
        self.inv_start_time = 0
        self.inv_duration = 1500  # ms

        self.velocity_y = 0
        self.velocity_x = 0
        self.on_ground = False
        self.was_on_ground = True
        self.can_move = True
        self.scripted_velocity_x = 0

        self.idle_img = load_image("visuals/avatar/idle1.png")
        new_idle = not is_legacy("visuals/avatar/idle1.png")

        def frame(path):
            # While the new character is being drawn: a frame that only exists
            # as old art would look tiny next to the new idle, so show idle.
            if new_idle and is_legacy(path):
                return self.idle_img
            return load_image(path)

        self.walk_frames = [
            frame("visuals/avatar/walk1.png"),
            frame("visuals/avatar/walk2.png"),
        ]
        self.jump_img = frame("visuals/avatar/jump1.png")
        self.fall_img = frame("visuals/avatar/fall1.png")
        self.land_img = frame("visuals/avatar/land1.png")
        self.crouch_img = frame("visuals/avatar/crouch1.png")   # draw art/avatar/crouch1.png

        self.facing_right = True
        self.crouching = False

        self.state = "idle"
        self.walk_index = 0
        self.animation_speed = 120  # ms per frame
        self.landing_timer = 0
        self.landing_duration = 120
        self.last_update = pygame.time.get_ticks()
        self.current_image = self.idle_img

    # ------------------------------------------------------------------
    def set_position(self, x, y):
        """Teleport (world coords, top-left of the hitbox)."""
        self.x, self.y = float(x), float(y)
        self.rect.topleft = (round(self.x), round(self.y))

    def _sync_x(self):
        self.x = float(self.rect.x)

    def _sync_y(self):
        self.y = float(self.rect.y)

    # ------------------------------------------------------------------
    def handle_input(self):
        if not self.can_move:
            self.velocity_x = self.scripted_velocity_x
            return

        self.velocity_x = 0
        keys = controls.get_pressed()

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.velocity_x = -PLAYER_SPEED
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.velocity_x = PLAYER_SPEED

        if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and self.on_ground:
            self.velocity_y = JUMP_FORCE
            self.on_ground = False

        if keys[pygame.K_DOWN] and self.on_ground:
            self.crouching = True
            self.velocity_x = 0
        else:
            self.crouching = False

    def move_horizontal(self, platforms):
        self.x += self.velocity_x
        self.rect.x = round(self.x)

        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity_x > 0:      # moving right
                    self.rect.right = platform.left
                elif self.velocity_x < 0:    # moving left
                    self.rect.left = platform.right
                self._sync_x()

        if self.velocity_x > 0:
            self.facing_right = True
        elif self.velocity_x < 0:
            self.facing_right = False

    def move_vertical(self, platforms):
        self.velocity_y += GRAVITY
        self.y += self.velocity_y
        self.rect.y = round(self.y)

        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity_y > 0:      # falling
                    self.rect.bottom = platform.top
                    self.velocity_y = 0
                    self.on_ground = True
                elif self.velocity_y < 0:    # jumping up
                    self.rect.top = platform.bottom
                    self.velocity_y = 0
                self._sync_y()

        # Standing still: gravity adds less than a pixel per frame, so the
        # rounded rect may not touch the floor this frame. Check 1px below.
        if not self.on_ground and self.velocity_y >= 0:
            feet = self.rect.move(0, 1)
            if feet.collidelist(platforms) != -1:
                self.on_ground = True
                self.velocity_y = 0
                self._sync_y()

    # ------------------------------------------------------------------
    def update_state(self):
        now = pygame.time.get_ticks()

        # Landing has top priority
        if self.on_ground and (now - self.landing_timer < self.landing_duration):
            self.state = "land"
            return

        if self.crouching and self.on_ground:
            self.state = "crouch"
        elif not self.on_ground:
            self.state = "jump" if self.velocity_y < 0 else "fall"
        elif self.velocity_x != 0:
            self.state = "walk"
        else:
            self.state = "idle"

    def update_animation(self):
        now = pygame.time.get_ticks()

        if self.state == "idle":
            self.current_image = self.idle_img
        elif self.state == "walk":
            if now - self.last_update > self.animation_speed:
                self.walk_index = (self.walk_index + 1) % len(self.walk_frames)
                self.last_update = now
            self.current_image = self.walk_frames[self.walk_index]
        elif self.state == "jump":
            self.current_image = self.jump_img
        elif self.state == "fall":
            self.current_image = self.fall_img
        elif self.state == "crouch":
            self.current_image = self.crouch_img
        elif self.state == "land":
            self.current_image = self.land_img

    def update(self, platforms):
        self.handle_input()
        self.move_horizontal(platforms)
        self.move_vertical(platforms)

        if self.rect.left < 0:
            self.rect.left = 0
            self._sync_x()

        if not self.was_on_ground and self.on_ground:
            self.landing_timer = pygame.time.get_ticks()
        self.was_on_ground = self.on_ground

        self.update_state()
        self.update_animation()

        if self.invulnerable:
            if pygame.time.get_ticks() - self.inv_start_time > self.inv_duration:
                self.invulnerable = False

    def draw(self, screen, camera_x=0):
        # Blink effect: skip drawing every other interval
        if self.invulnerable:
            if (pygame.time.get_ticks() // 100) % 2 == 0:
                return

        image = self.current_image
        if not self.facing_right:
            image = pygame.transform.flip(image, True, False)

        screen.blit(
            image,
            (
                self.rect.centerx - image.get_width() // 2 - camera_x,
                self.rect.bottom - image.get_height()
            )
        )

    def take_damage(self):
        if self.invulnerable:
            return

        self.lives -= 1
        self.invulnerable = True
        self.inv_start_time = pygame.time.get_ticks()

        # small knockback (upwards; sideways is overwritten by input next frame)
        self.velocity_y = -2.4
