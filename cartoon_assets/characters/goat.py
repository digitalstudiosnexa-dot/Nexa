from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a cheeky goat"
VOICE = ("Zephyr", "like a cheeky, bleating goat")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (226, 208, 178), (250, 244, 232)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for side in (-1, 1):
        p.limb([(hx + side * 40, hy - 85), (hx + side * 72, hy - 165), (hx + side * 128, hy - 180)], 20, (132, 100, 70))
        p.oval(hx + side * 115, hy - 20, 55, 22, coat, 9, side * 0.3)
    p.oval(hx, hy, 86, 108, coat)
    p.poly([(hx - 36, hy + 100), (hx + 8, hy + 100), (hx - 18, hy + 168)], light)
    eyes(p, hx - 6, hy - 28, mood, 34)
    p.oval(hx - 10, hy + 48, 52, 40, light)
    mouth(p, hx - 12, hy + 56, mouth_open, mood, 24)
