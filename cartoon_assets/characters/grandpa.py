from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a grandfather who has seen everything"
VOICE = ("Rasalgethi", "like a slow old grandfather")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        for side in (-1, 1):
            p.oval(x + side * 118, hy - 98, 40, 44, (226, 226, 230))
        p.poly([(x - 92, hy + 92), (x - 12, hy + 74), (x + 72, hy + 92), (x + 46, hy + 172), (x - 66, hy + 172)],
               (226, 226, 230))

    human(p, x, floor, mouth_open, mood, t, (150, 100, 70), (128, 104, 82), (84, 84, 96), 0.95, False, hair)
    p.line([(x - 150, floor - 250), (x - 158, floor)], 18, (121, 76, 52))
