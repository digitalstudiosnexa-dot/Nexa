from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a laughing hyena"
VOICE = ("Sadachbia", "like a giggling, sneaky hyena")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (188, 160, 108), (230, 212, 170)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for dx, dy in ((40, -185), (62, -120), (-55, -160)):
        p.oval(x + dx, floor + dy, 17, 15, (104, 82, 58), 0)
    for side in (-1, 1):
        p.oval(hx + side * 82, hy - 100, 42, 52, coat, 9, side * 0.3)
    p.poly([(hx - 50, hy - 90), (hx - 12, hy - 150), (hx + 8, hy - 100), (hx + 40, hy - 142), (hx + 52, hy - 88)], (104, 82, 58))
    p.oval(hx, hy, 112, 102, coat)
    p.oval(hx - 16, hy + 46, 74, 52, (110, 88, 72))
    eyes(p, hx - 8, hy - 28, mood)
    p.oval(hx - 24, hy + 20, 22, 16, INK, 0)
    mouth(p, hx - 18, hy + 58, mouth_open, mood, 40)
