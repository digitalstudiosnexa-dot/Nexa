from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a proud cat"
VOICE = ("Leda", "like a bored, superior cat")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (150, 150, 166), (232, 232, 238)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for side in (-1, 1):
        p.poly([(hx + side * 40, hy - 85), (hx + side * 105, hy - 165), (hx + side * 118, hy - 40)], coat)
    p.oval(hx, hy, 118, 102, coat)
    eyes(p, hx - 8, hy - 18, mood, 44)
    p.poly([(hx - 26, hy + 18), (hx + 4, hy + 18), (hx - 11, hy + 36)], (232, 112, 130), 6)
    mouth(p, hx - 11, hy + 52, mouth_open, mood, 24)
    for side in (-1, 1):
        for dy in (14, 40):
            p.line([(hx - 10 + side * 55, hy + dy + 8), (hx - 10 + side * 160, hy + dy - 6)], 5)
