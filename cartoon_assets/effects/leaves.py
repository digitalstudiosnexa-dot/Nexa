import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "a strong wind blows leaves"
OUTDOOR_ONLY = True


def draw(p, t):
    for i in range(22):
        x = -200 + (i * 211 + t * 900) % 1650
        y = 250 + (i * 137) % 1100 + 45 * math.sin(t * 5 + i)
        p.oval(x, y, 30, 13, (214, 140, 52) if i % 2 else (132, 168, 70), 6, t * 6 + i)
