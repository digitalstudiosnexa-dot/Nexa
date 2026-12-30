from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "a motorcycle with a rider"

SIZE = 1.45            # next to a grown-up
LENGTH = 400


def draw(p, x, ground, t):
    for dx in (-130, 130):
        wheel(p, x + dx, ground, 68, t)
    p.limb([(x - 130, ground - 70), (x - 40, ground - 160), (x + 60, ground - 150), (x + 130, ground - 70)], 30, RED)
    p.limb([(x + 130, ground - 70), (x + 90, ground - 240), (x + 130, ground - 250)], 14, METAL)
    p.limb([(x - 40, ground - 190), (x + 10, ground - 300)], 66, (60, 140, 120))
    p.limb([(x - 40, ground - 180), (x + 50, ground - 160), (x + 60, ground - 90)], 30, (52, 66, 112))
    p.limb([(x + 5, ground - 280), (x + 105, ground - 245)], 26, (60, 140, 120))
    p.oval(x + 25, ground - 375, 82, 82, (150, 100, 70))
    p.oval(x + 72, ground - 372, 10, 13, INK, 0)
    p.poly([(x - 60, ground - 395), (x - 36, ground - 468), (x + 56, ground - 480), (x + 112, ground - 405)], YELLOW)
