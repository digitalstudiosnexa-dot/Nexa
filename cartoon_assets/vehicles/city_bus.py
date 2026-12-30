from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "a long yellow city bus"

SIZE = 2.0            # next to a grown-up
LENGTH = 1300


def draw(p, x, ground, t):
    p.box(x - 650, ground - 530, x + 650, ground - 70, YELLOW, 50)
    for i in range(8):
        wx = x - 620 + i * 128
        p.box(wx, ground - 480, wx + 108, ground - 300, (176, 222, 248), 16, 7)
        if i % 3 != 2:                                          # passengers
            p.oval(wx + 54, ground - 348, 34, 40, ((150, 100, 70), (190, 134, 95))[i % 2], 6)
    p.box(x + 425, ground - 480, x + 525, ground - 95, (176, 222, 248), 12, 7)      # door
    p.line([(x + 475, ground - 470), (x + 475, ground - 100)], 7)
    p.box(x + 545, ground - 480, x + 630, ground - 270, (176, 222, 248), 16, 7)     # driver
    p.oval(x + 585, ground - 340, 32, 40, (150, 100, 70), 6)
    p.line([(x - 645, ground - 245), (x + 415, ground - 245)], 24, RED)
    p.oval(x + 630, ground - 150, 14, 26, WHITE, 6)
    for dx in (-430, 300):
        wheel(p, x + dx, ground, 80, t)
