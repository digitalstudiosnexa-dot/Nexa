from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "a three-wheeled bajaj taxi"

SIZE = 1.65            # next to a grown-up
LENGTH = 420


def draw(p, x, ground, t):
    p.poly([(x - 190, ground - 80), (x - 180, ground - 340), (x - 80, ground - 400), (x + 80, ground - 390),
            (x + 210, ground - 190), (x + 200, ground - 80)], BLUE)
    p.box(x - 140, ground - 330, x + 10, ground - 190, (176, 222, 248), 30, 7)
    p.poly([(x + 50, ground - 340), (x + 90, ground - 340), (x + 170, ground - 220), (x + 50, ground - 220)], (176, 222, 248), 7)
    rider(p, x + 100, ground - 270, 34)
    rider(p, x - 70, ground - 250, 44, (190, 134, 95))
    p.line([(x - 185, ground - 160), (x + 205, ground - 160)], 20, WHITE)
    for dx in (-120, 160):
        wheel(p, x + dx, ground, 56, t)
