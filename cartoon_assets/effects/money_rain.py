import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "money rains from above"


def draw(p, t):
    for i in range(34):
        x = -80 + (i * 197) % 1450 + 30 * math.sin(t * 3 + i)
        y = -120 + (i * 263 + t * 460) % 1650
        tilt = 0.5 * math.sin(t * 4 + i)
        dx, dy = 52 * math.cos(tilt), 52 * math.sin(tilt)
        p.line([(x - dx, y - dy), (x + dx, y + dy)], 56)
        p.line([(x - dx, y - dy), (x + dx, y + dy)], 40, (116, 188, 120))
        p.oval(x, y, 13, 13, (250, 244, 228), 0)
