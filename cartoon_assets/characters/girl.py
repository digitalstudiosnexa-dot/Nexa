from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a clever little girl"
VOICE = ("Callirrhoe", "like a clever little girl")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.box(x - 130 * k, hy - 158 * k, x + 130 * k, hy - 100 * k, (47, 31, 38), 30 * k)
        for side in (-1, 1):
            p.oval(x + side * 168 * k, hy - 60 * k, 46 * k, 58 * k, (47, 31, 38))
            p.oval(x + side * 140 * k, hy - 100 * k, 20 * k, 20 * k, RED, 6)

    human(p, x, floor, mouth_open, mood, t, (184, 128, 90), (238, 120, 160), (90, 180, 170), 0.68, True, hair)
