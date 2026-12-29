from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a teacher who gives homework to everyone"
VOICE = ("Schedar", "like a strict teacher")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.oval(x, hy - 180, 62, 58, (47, 31, 38))
        p.box(x - 140, hy - 156, x + 140, hy - 96, (47, 31, 38), 34)
        for side in (-1, 1):
            p.box(x + side * 46 - 48, hy - 46, x + side * 46 + 28, hy + 26, None, 16, 8)

    human(p, x, floor, mouth_open, mood, t, (150, 100, 70), (72, 122, 190), (60, 60, 82), 1.0, True, hair)
    p.line([(x - 130, floor - 230), (x - 215, floor - 420)], 12, (121, 76, 52))
