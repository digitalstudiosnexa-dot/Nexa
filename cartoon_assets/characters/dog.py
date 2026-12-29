from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a loyal dog"
VOICE = ("Fenrir", "like an excited dog who can talk")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (196, 134, 80), (242, 214, 170)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for side in (-1, 1):
        p.oval(hx + side * 112, hy + 5, 38, 82, (128, 80, 52), 9, -side * 0.35)
    p.oval(hx, hy, 115, 108, coat)
    p.oval(hx - 12, hy + 45, 68, 50, light)
    eyes(p, hx - 8, hy - 30, mood)
    p.oval(hx - 18, hy + 22, 24, 17, INK, 0)
    mouth(p, hx - 16, hy + 58, mouth_open, mood)
