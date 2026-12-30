import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "a blazing hot sun comes out"
OUTDOOR_ONLY = True


def draw(p, t):
    for i in range(10):
        a = i * math.tau / 10 + t * 0.8
        p.line([(850 + 145 * math.cos(a), 420 + 145 * math.sin(a)), (850 + 210 * math.cos(a), 420 + 210 * math.sin(a))], 20, YELLOW)
    p.oval(850, 420, 112, 112, YELLOW)
