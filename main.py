import os
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")   # no pygame banner
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from game import Game

if __name__ == "__main__":
    game = Game()
    game.run()