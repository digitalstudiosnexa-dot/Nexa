from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "a full blue and white minibus"


def draw(p, x, ground, t):
    p.box(x - 310, ground - 470, x + 310, ground - 70, BLUE, 90)
    p.box(x - 310, ground - 470, x + 310, ground - 250, WHITE, 90)
    for i in range(4):
        wx = x - 270 + i * 138
        p.box(wx, ground - 430, wx + 112, ground - 285, (176, 222, 248), 20, 7)
        p.oval(wx + 56, ground - 335, 30, 34, (150, 100, 70), 6)
    for dx in (-195, 195):
        wheel(p, x + dx, ground, 70, t)
