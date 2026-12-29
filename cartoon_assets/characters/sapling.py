import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a tiny baby tree with big plans"
VOICE = ("Achird", "like a tiny, hopeful character")


def draw(p, x, floor, mouth_open, mood, t):
    bounce = 8 * abs(math.sin(t * 4))
    p.line([(x, floor - 180), (x, floor - 280 - bounce)], 22, (140, 98, 62))
    for side in (-1, 1):
        p.oval(x + side * 96, floor - 372 - bounce, 70, 36, GREEN, 8, side * -0.6)
    p.oval(x, floor - 310 - bounce, 92, 82, (140, 196, 96))
    face(p, x, floor - 312 - bounce, mouth_open, mood, 0.66)
    pot(p, x, floor, (240, 164, 52), (250, 190, 86))
