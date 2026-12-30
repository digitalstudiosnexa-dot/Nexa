from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "a red family car"

SIZE = 1.55            # next to a grown-up
LENGTH = 690


def draw(p, x, ground, t):
    p.poly([(x - 170, ground - 210), (x - 100, ground - 360), (x + 110, ground - 360), (x + 200, ground - 210)], RED)
    p.box(x - 345, ground - 230, x + 345, ground - 70, RED, 70)
    for a, b in ((-125, -5), (25, 135)):
        p.box(x + a, ground - 332, x + b, ground - 232, (176, 222, 248), 20, 7)
    rider(p, x + 78, ground - 275, 38)
    p.oval(x + 325, ground - 160, 16, 24, YELLOW, 6)
    for dx in (-215, 220):
        wheel(p, x + dx, ground, 68, t)
