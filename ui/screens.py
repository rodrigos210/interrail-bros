# ui/screens.py
# Simple full-screen messages. Edit the texts freely.
# Canvas is 240x160; the pixel font is crisp at sizes 8 and 16.

from ui.text import draw_text

BG = (20, 24, 40)
WHITE = (255, 255, 255)
ACCENT = (255, 180, 0)


def draw_start_screen(screen):
    screen.fill(BG)
    w, h = screen.get_size()
    draw_text(screen, "INTERRAIL BROS.", 24, w // 2, h // 2 - 24, ACCENT)
    draw_text(screen, "Carrega ENTER para começar", 8, w // 2, h // 2 + 16, WHITE)


def draw_game_over_screen(screen):
    screen.fill(BG)
    w, h = screen.get_size()
    draw_text(screen, "O pica apanhou-te!", 16, w // 2, h // 2 - 16, ACCENT)
    draw_text(screen, "Carrega ENTER para recomeçar a viagem", 8, w // 2, h // 2 + 16, WHITE)


def draw_end_screen(screen):
    screen.fill(BG)
    w, h = screen.get_size()
    draw_text(screen, "Fim da viagem!", 24, w // 2, h // 2 - 28, ACCENT)
    draw_text(screen, "Feliz Natal!", 16, w // 2, h // 2 + 6, WHITE)
    draw_text(screen, "Carrega ENTER para voltar ao início", 8, w // 2, h // 2 + 30, WHITE)
