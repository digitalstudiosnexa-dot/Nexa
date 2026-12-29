import math

from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a lion who thinks he is king"
VOICE = ("Algieba", "like a grand, important lion")


def draw(p, x, floor, mouth_open, mood, t):
    coat, light = (232, 172, 76), (248, 218, 150)
    hx, hy = sitting(p, x, floor, coat, light, t)
    for i in range(12):
        a = i * math.tau / 12
        p.oval(hx + 122 * math.cos(a), hy + 112 * math.sin(a), 52, 52, (168, 96, 48))
    p.oval(hx, hy, 132, 122, (168, 96, 48), 0)
    p.oval(hx, hy + 4, 96, 96, coat)
    eyes(p, hx - 8, hy - 22, mood, 36)
    p.oval(hx - 12, hy + 40, 52, 36, light, 7)
    p.poly([(hx - 30, hy + 18), (hx + 6, hy + 18), (hx - 12, hy + 40)], (120, 64, 52), 6)
    mouth(p, hx - 12, hy + 60, mouth_open, mood, 26)
