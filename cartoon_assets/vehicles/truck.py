from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "a big cargo truck"

SIZE = 2.3            # next to a grown-up
LENGTH = 780


def draw(p, x, ground, t):
    p.box(x - 390, ground - 460, x + 90, ground - 110, (122, 170, 110), 20)
    for i in range(1, 4):
        p.line([(x - 390 + i * 120, ground - 450), (x - 390 + i * 120, ground - 120)], 9)
    p.box(x + 110, ground - 390, x + 350, ground - 100, RED, 56)
    p.box(x + 190, ground - 350, x + 320, ground - 250, (176, 222, 248), 20, 7)
    rider(p, x + 265, ground - 293, 38)
    for dx in (-290, -130, 250):
        wheel(p, x + dx, ground, 72, t)
