import pygame
from levels.level_data import LEVELS

class LevelManager:
    def __init__(self):
        # Rects sit on the country labels of the 240x160 map
        self.levels = [
            {"name": "POL", "rect": pygame.Rect(23, 66, 16, 8)},
            {"name": "AUS", "rect": pygame.Rect(64, 66, 14, 8)},
            {"name": "SVK", "rect": pygame.Rect(93, 77, 14, 8)},
            {"name": "HUN", "rect": pygame.Rect(125, 83, 15, 8)},
            {"name": "SER", "rect": pygame.Rect(167, 83, 15, 8)},
            {"name": "MON", "rect": pygame.Rect(212, 96, 16, 8)},
            {"name": "BHZ", "rect": pygame.Rect(142, 105, 14, 8)},
            {"name": "CRO", "rect": pygame.Rect(111, 101, 15, 8)},
            {"name": "SVN", "rect": pygame.Rect(65, 95, 15, 8)},
        ]

        self.current_index = 0      # progress
        self.selected_index = 0     # cursor

    def move_selection(self, direction):
        self.selected_index += direction
        self.selected_index = max(0, min(self.selected_index, len(self.levels) - 1))

    def get_selected_level(self):
        return self.levels[self.selected_index]

    def get_selected_config(self):
        """Return the full config (layout, texts, backgrounds...) of the selected level."""
        return LEVELS[self.selected_index]

    def advance(self):
        """Mark current level complete and move on. Returns True if more levels remain."""
        self.current_index = self.selected_index + 1
        if self.current_index < len(self.levels):
            self.selected_index = self.current_index
            return True
        return False

    def reset_progress(self):
        self.current_index = 0
        self.selected_index = 0
