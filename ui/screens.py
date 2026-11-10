# ui/screens.py
# Simple full-screen messages. Edit the texts freely.

from ui.text import draw_text

BG = (20, 24, 40)
WHITE = (255, 255, 255)
ACCENT = (255, 180, 0)


def draw_start_screen(screen):
    screen.fill(BG)
    w, h = screen.get_size()
    draw_text(screen, "INTERRAIL BROS.", 56, w // 2, h // 2 - 60, ACCENT)
    draw_text(screen, "Carrega ENTER para começar", 24, w // 2, h // 2 + 30, WHITE)


def draw_game_over_screen(screen):
    screen.fill(BG)
    w, h = screen.get_size()
    draw_text(screen, "O pica apanhou-te!", 44, w // 2, h // 2 - 40, ACCENT)
    draw_text(screen, "Carrega ENTER para recomeçar a viagem", 22, w // 2, h // 2 + 30, WHITE)


def draw_end_screen(screen):
    screen.fill(BG)
    w, h = screen.get_size()
    draw_text(screen, "Fim da viagem!", 56, w // 2, h // 2 - 60, ACCENT)
    draw_text(screen, "Feliz Natal!", 28, w // 2, h // 2 + 20, WHITE)
    draw_text(screen, "Carrega ENTER para voltar ao início", 20, w // 2, h // 2 + 70, WHITE)
