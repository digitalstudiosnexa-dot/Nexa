from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import wheel
from ..common import DARK_WOOD, WOOD

DESCRIPTION = "a donkey pulling a cart"

SIZE = 1.5            # next to a grown-up
LENGTH = 800


def draw(p, x, ground, t):
    grey, step = (140, 128, 124), 18 if int(t * 7) % 2 else -18
    p.box(x - 340, ground - 260, x - 70, ground - 130, WOOD, 14)
    for i in range(3):
        p.oval(x - 285 + i * 80, ground - 290, 52, 42, (214, 190, 140))
    p.line([(x - 70, ground - 170), (x + 90, ground - 180)], 16, DARK_WOOD)
    for dx, side in ((110, 1), (160, -1), (250, -1), (300, 1)):
        p.limb([(x + dx, ground - 160), (x + dx + side * step, ground - 8)], 24, grey)
    p.oval(x + 205, ground - 185, 130, 72, grey)
    p.limb([(x + 290, ground - 215), (x + 345, ground - 300)], 56, grey)
    for side in (-1, 1):
        p.oval(x + 335 + side * 28, ground - 400, 14, 52, grey, 8, side * 0.3)
    p.oval(x + 368, ground - 305, 66, 46, grey, 9, 0.35)
    p.oval(x + 408, ground - 286, 30, 25, (224, 214, 204))
    p.oval(x + 360, ground - 322, 8, 10, INK, 0)
    wheel(p, x - 205, ground, 84, t)
