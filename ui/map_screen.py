import pygame

MAP_IMAGE = None

SELECTED_COLOR = (255, 180, 0)
HOVER_COLOR = (255, 255, 255)
DONE_COLOR = (80, 200, 80)


def draw_map(screen, level_manager, mouse_pos=None):
    global MAP_IMAGE

    if MAP_IMAGE is None:
        MAP_IMAGE = pygame.image.load("visuals/map1.png").convert()

    screen.blit(MAP_IMAGE, (0, 0))

    if mouse_pos is None:
        mouse_pos = pygame.mouse.get_pos()

    for i, level in enumerate(level_manager.levels):
        rect = level["rect"]

        # Completed levels get a green outline
        if i < level_manager.current_index:
            pygame.draw.rect(screen, DONE_COLOR, rect, 2, border_radius=4)

        if rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, HOVER_COLOR, rect, 2, border_radius=4)

        if i == level_manager.selected_index:
            pygame.draw.rect(screen, SELECTED_COLOR, rect, 2, border_radius=4)
