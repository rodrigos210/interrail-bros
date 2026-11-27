import pygame

from assets import load_image
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

MAP_IMAGE = None

SELECTED_COLOR = (255, 180, 0)
HOVER_COLOR = (255, 255, 255)
DONE_COLOR = (80, 200, 80)


def draw_map(screen, level_manager, mouse_pos=None):
    global MAP_IMAGE

    if MAP_IMAGE is None:
        # old 768x512 map is squeezed to the canvas until art/map1.png exists
        MAP_IMAGE = load_image("visuals/map1.png", legacy_size=(SCREEN_WIDTH, SCREEN_HEIGHT), alpha=False)

    screen.blit(MAP_IMAGE, (0, 0))

    if mouse_pos is None:
        mouse_pos = pygame.mouse.get_pos()

    for i, level in enumerate(level_manager.levels):
        rect = level["rect"]

        # Completed levels get a green outline
        if i < level_manager.current_index:
            pygame.draw.rect(screen, DONE_COLOR, rect, 1, border_radius=1)

        if rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, HOVER_COLOR, rect, 1, border_radius=1)

        if i == level_manager.selected_index:
            pygame.draw.rect(screen, SELECTED_COLOR, rect, 1, border_radius=1)
