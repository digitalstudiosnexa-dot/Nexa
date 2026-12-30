from ..common import BLUE, INK, METAL, PAPER, RED, WHITE, YELLOW
from ..wheels import rider, wheel

DESCRIPTION = "an ambulance with a flashing light"

SIZE = 1.85            # next to a grown-up
LENGTH = 640


def draw(p, x, ground, t):
    p.box(x - 320, ground - 420, x + 130, ground - 80, WHITE, 30)
    p.box(x + 110, ground - 340, x + 320, ground - 80, WHITE, 50)
    p.box(x + 170, ground - 305, x + 290, ground - 215, (176, 222, 248), 20, 7)
    rider(p, x + 240, ground - 253, 34, (190, 134, 95))
    p.box(x - 140, ground - 360, x - 80, ground - 180, RED, 8, 0)
    p.box(x - 200, ground - 300, x - 20, ground - 240, RED, 8, 0)
    p.box(x - 10, ground - 465, x + 80, ground - 418, RED if int(t * 6) % 2 else BLUE, 18)
    for dx in (-200, 220):
        wheel(p, x + dx, ground, 68, t)
