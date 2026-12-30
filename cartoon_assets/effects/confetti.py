import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "confetti falls in celebration"


def draw(p, t):
    colours = (RED, YELLOW, (80, 160, 230), (83, 171, 82), (238, 120, 160))
    for i in range(70):
        x = -100 + (i * 173) % 1480 + 22 * math.sin(t * 4 + i)
        y = -100 + (i * 241 + t * 420) % 1650
        p.oval(x, y, 17, 9, colours[i % 5], 4, t * 5 + i)
