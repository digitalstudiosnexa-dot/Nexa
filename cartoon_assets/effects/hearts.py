import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "hearts fill the air"


def draw(p, t):
    for i in range(14):
        x = -40 + (i * 241) % 1350 + 25 * math.sin(t * 2 + i)
        y = 1300 - (i * 157 + t * 330) % 1200
        k = 26 + (i % 3) * 10
        p.poly([(x, y + k), (x - k, y), (x - k, y - k * 0.6), (x - k * 0.5, y - k), (x, y - k * 0.45),
                (x + k * 0.5, y - k), (x + k, y - k * 0.6), (x + k, y)], (232, 76, 110), 7)
