from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a nervous rabbit"
VOICE = ("Achernar", "like a quick, nervous rabbit")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (236, 230, 232), (252, 250, 250)
    hx, hy = sitting(p, x, floor, coat, light, t, tail=False)
    p.oval(x + 108, floor - 70, 40, 40, light)
    for side in (-1, 1):
        p.oval(hx + side * 46, hy - 170, 32, 105, coat, 9, side * 0.15)
        p.oval(hx + side * 46, hy - 170, 13, 72, (244, 170, 184), 0, side * 0.15)
    p.oval(hx, hy, 104, 96, coat)
    eyes(p, hx - 8, hy - 20, mood)
    p.oval(hx - 12, hy + 20, 17, 12, (232, 112, 130), 6)
    mouth(p, hx - 12, hy + 46, mouth_open, mood, 22)
    if mouth_open <= 0.15:
        p.box(hx - 26, hy + 56, hx + 2, hy + 84, WHITE, 4, 6)
