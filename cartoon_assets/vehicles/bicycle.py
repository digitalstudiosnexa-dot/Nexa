import math

from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "a bicycle with a rider"

SIZE = 1.45            # next to a grown-up
LENGTH = 450


def draw(p, x, ground, t):
    for dx in (-140, 140):
        p.oval(x + dx, ground - 80, 80, 80, None, 14)
        for i in range(3):                                      # turning spokes
            a = t * 14 + i * math.pi / 3
            p.line([(x + dx - 74 * math.cos(a), ground - 80 - 74 * math.sin(a)),
                    (x + dx + 74 * math.cos(a), ground - 80 + 74 * math.sin(a))], 5)
    p.line([(x - 140, ground - 80), (x - 40, ground - 190), (x + 70, ground - 190), (x + 10, ground - 80),
            (x - 140, ground - 80)], 16, RED)
    p.line([(x + 140, ground - 80), (x + 60, ground - 240), (x + 105, ground - 250)], 14)
    p.limb([(x - 40, ground - 200), (x + 10, ground - 340)], 62, YELLOW)
    p.limb([(x - 40, ground - 200), (x + 35, ground - 170), (x + 10, ground - 80)], 28, (52, 66, 112))
    p.limb([(x + 10, ground - 320), (x + 90, ground - 245)], 24, YELLOW)
    p.oval(x + 30, ground - 420, 80, 80, (168, 116, 82))
    p.oval(x + 68, ground - 432, 10, 13, INK, 0)
