from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "a slow green tractor"

SIZE = 1.9            # next to a grown-up
LENGTH = 560


def draw(p, x, ground, t):
    green = (78, 156, 84)
    p.limb([(x - 70, ground - 200), (x - 60, ground - 268)], 66, (222, 120, 60))
    p.box(x - 40, ground - 270, x + 250, ground - 110, green, 30)
    p.line([(x - 170, ground - 200), (x - 170, ground - 420), (x - 10, ground - 420), (x - 10, ground - 250)], 18)
    p.box(x - 200, ground - 450, x + 20, ground - 410, green, 16)
    p.line([(x + 160, ground - 270), (x + 160, ground - 370)], 22)
    rider(p, x - 60, ground - 315, 60)
    p.limb([(x - 45, ground - 250), (x + 30, ground - 285)], 24, (222, 120, 60))
    p.line([(x + 20, ground - 310), (x + 55, ground - 265)], 14)
    wheel(p, x - 140, ground, 130, t)
    wheel(p, x + 190, ground, 72, t)
