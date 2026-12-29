from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a calm cow"
VOICE = ("Orus", "like a very calm, deep-voiced cow")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (248, 244, 236), (248, 244, 236)
    hx, hy = sitting(p, x, floor, coat, light, t)
    p.oval(x + 45, floor - 150, 42, 52, (70, 54, 52), 0, 0.5)
    for side in (-1, 1):
        p.limb([(hx + side * 65, hy - 80), (hx + side * 105, hy - 115), (hx + side * 100, hy - 160)], 18, (240, 220, 170))
        p.oval(hx + side * 128, hy - 40, 52, 26, (70, 54, 52), 9, side * 0.2)
    p.oval(hx, hy - 5, 112, 108, coat)
    p.oval(hx + 45, hy - 55, 40, 48, (70, 54, 52), 0, 0.4)
    eyes(p, hx - 8, hy - 30, mood, 44)
    p.oval(hx - 10, hy + 52, 105, 62, (240, 178, 176))
    for side in (-1, 1):
        p.oval(hx - 10 + side * 42, hy + 34, 11, 14, INK, 0)
    mouth(p, hx - 10, hy + 68, mouth_open, mood, 36)
