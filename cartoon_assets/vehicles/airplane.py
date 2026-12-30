from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel

DESCRIPTION = "an airplane flying over"
SKY = True

SIZE = 1.4            # next to a grown-up
LENGTH = 600


def draw(p, x, ground, t):
    y = ground + 10 * __import__("math").sin(t * 2)
    p.poly([(x - 20, y), (x - 160, y - 130), (x - 90, y - 135), (x + 90, y)], METAL)
    p.poly([(x - 250, y - 20), (x - 320, y - 120), (x - 260, y - 122), (x - 180, y - 30)], RED)
    p.box(x - 270, y - 50, x + 260, y + 50, WHITE, 50)
    for i in range(6):
        p.oval(x - 150 + i * 62, y - 8, 17, 19, (176, 222, 248), 6)
    p.poly([(x - 40, y + 20), (x - 180, y + 150), (x - 105, y + 155), (x + 100, y + 20)], METAL)
