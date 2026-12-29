from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a mischievous monkey"
VOICE = ("Puck", "like a fast, mischievous monkey")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (132, 88, 60), (232, 196, 154)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for side in (-1, 1):
        p.oval(hx + side * 112, hy - 10, 42, 46, coat)
        p.oval(hx + side * 112, hy - 10, 22, 26, light, 0)
    p.oval(hx, hy, 108, 106, coat)
    for side in (-1, 1):
        p.oval(hx - 8 + side * 36, hy - 20, 48, 52, light, 0)
    p.oval(hx - 8, hy + 40, 78, 52, light, 0)
    eyes(p, hx - 8, hy - 22, mood, 34)
    for side in (-1, 1):
        p.oval(hx - 8 + side * 14, hy + 20, 6, 8, INK, 0)
    mouth(p, hx - 8, hy + 52, mouth_open, mood, 34)
