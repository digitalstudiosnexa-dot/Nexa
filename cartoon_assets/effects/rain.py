import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "it starts to rain"
OUTDOOR_ONLY = True


def draw(p, t):
    for i in range(90):
        x = -120 + (i * 167) % 1500
        y = -100 + (i * 263 + t * 1500) % 1650
        p.line([(x, y), (x - 16, y + 62)], 7, (190, 220, 250))
