from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "a blue and white taxi"

SIZE = 1.55            # next to a grown-up
LENGTH = 670


def draw(p, x, ground, t):
    p.poly([(x - 170, ground - 210), (x - 100, ground - 360), (x + 110, ground - 360), (x + 200, ground - 210)], WHITE)
    p.box(x - 335, ground - 230, x + 335, ground - 70, BLUE, 66)
    for a, b in ((-125, -5), (25, 135)):
        p.box(x + a, ground - 332, x + b, ground - 232, (176, 222, 248), 20, 7)
    rider(p, x + 78, ground - 275, 38)
    rider(p, x - 68, ground - 275, 36, (190, 134, 95))
    p.box(x - 45, ground - 405, x + 55, ground - 362, YELLOW, 14)
    p.line([(x - 325, ground - 150), (x + 325, ground - 150)], 18, WHITE)
    for dx in (-205, 210):
        wheel(p, x + dx, ground, 66, t)
