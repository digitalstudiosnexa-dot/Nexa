import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "lightning strikes"
OUTDOOR_ONLY = True


def draw(p, t):
    if t % 0.9 < 0.45:
        for x in (170, 900):
            p.poly([(x, 120), (x + 95, 120), (x + 30, 380), (x + 105, 380), (x - 60, 760), (x - 5, 470),
                    (x - 80, 470)], YELLOW)
