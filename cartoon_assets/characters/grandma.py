from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a sharp-tongued grandmother"
VOICE = ("Gacrux", "like a sharp old grandmother")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.box(x - 152 * k, hy - 170 * k, x + 152 * k, hy - 62 * k, PAPER, 60 * k)
        p.line([(x - 140 * k, hy - 100 * k), (x + 140 * k, hy - 100 * k)], 10, (214, 180, 90))
        for side in (-1, 1):
            p.oval(x + side * 46 - 10, hy - 6, 40, 40, None, 8)

    neck, hy = human(p, x, floor, mouth_open, mood, t, (168, 116, 82), PAPER, (232, 226, 214), 0.95, True, hair)
    p.line([(x - 108, floor - 120), (x + 108, floor - 120)], 16, RED)
