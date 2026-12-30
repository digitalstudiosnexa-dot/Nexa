from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "a red family car"


def draw(p, x, ground, t):
    p.poly([(x - 170, ground - 210), (x - 100, ground - 360), (x + 110, ground - 360), (x + 200, ground - 210)], RED)
    p.box(x - 290, ground - 230, x + 290, ground - 70, RED, 66)
    for a, b in ((-125, -5), (25, 135)):
        p.box(x + a, ground - 332, x + b, ground - 232, (176, 222, 248), 20, 7)
    p.oval(x + 270, ground - 160, 16, 24, YELLOW, 6)
    for dx in (-175, 180):
        wheel(p, x + dx, ground, 68, t)
