import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "a flock of birds flies past"
OUTDOOR_ONLY = True


def draw(p, t):
    for i in range(7):
        x = -200 + t * 420 + (i % 4) * 110
        y = 330 + (i * 97) % 260
        flap = 30 * math.sin(t * 12 + i)
        p.line([(x - 48, y - flap), (x, y + 8), (x + 48, y - flap)], 12)
