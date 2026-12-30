from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "a long yellow city bus"


def draw(p, x, ground, t):
    p.box(x - 430, ground - 520, x + 430, ground - 70, YELLOW, 50)
    for i in range(6):
        wx = x - 395 + i * 128
        p.box(wx, ground - 460, wx + 105, ground - 300, (176, 222, 248), 16, 7)
    p.line([(x - 425, ground - 240), (x + 425, ground - 240)], 24, RED)
    for dx in (-280, 260):
        wheel(p, x + dx, ground, 76, t)
