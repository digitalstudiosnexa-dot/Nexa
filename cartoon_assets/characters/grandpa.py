from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a grandfather who has seen everything"
VOICE = ("Rasalgethi", "like a slow old grandfather")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        for side in (-1, 1):                                  # white tufts above the ears
            p.oval(x + side * 128, hy - 62, 30, 52, (226, 226, 230))
        p.poly([(x - 100, hy + 88), (x - 52, hy + 118), (x + 30, hy + 118), (x + 80, hy + 88),
                (x + 52, hy + 188), (x - 72, hy + 188)], (226, 226, 230))     # beard under the mouth

    human(p, x, floor, mouth_open, mood, t, (150, 100, 70), (128, 104, 82), (84, 84, 96), 0.95, False, hair)
    p.line([(x - 112, floor - 176), (x - 138, floor)], 18, (121, 76, 52))     # cane in his hand
    p.oval(x - 111, floor - 168, 28, 28, (150, 100, 70))
