from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "a full blue and white minibus"

SIZE = 1.8            # next to a grown-up
LENGTH = 760


def draw(p, x, ground, t):
    p.box(x - 380, ground - 470, x + 380, ground - 70, BLUE, 90)
    p.box(x - 380, ground - 470, x + 380, ground - 250, WHITE, 90)
    for i in range(5):
        wx = x - 340 + i * 138
        p.box(wx, ground - 430, wx + 112, ground - 285, (176, 222, 248), 20, 7)
        rider(p, wx + 52, ground - 340, 36, ((150, 100, 70), (190, 134, 95))[i % 2])
    for dx in (-240, 240):
        wheel(p, x + dx, ground, 70, t)
