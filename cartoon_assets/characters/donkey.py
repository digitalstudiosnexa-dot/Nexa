from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a stubborn donkey"
VOICE = ("Algenib", "like a slow, stubborn donkey")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (140, 128, 124), (224, 214, 204)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for side in (-1, 1):
        p.oval(hx + side * 62, hy - 148, 30, 105, coat, 9, side * 0.2)
        p.oval(hx + side * 62, hy - 148, 12, 70, (210, 160, 160), 0, side * 0.2)
    p.oval(hx, hy - 10, 95, 112, coat)
    p.oval(hx - 14, hy + 55, 88, 62, light)
    p.line([(hx - 20, hy - 130), (hx, hy - 85), (hx + 22, hy - 132)], 16, (70, 58, 56))
    eyes(p, hx - 6, hy - 42, mood, 38)
    for side in (-1, 1):
        p.oval(hx - 16 + side * 32, hy + 36, 9, 13, INK, 0)
    mouth(p, hx - 16, hy + 76, mouth_open, mood, 34)
