import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "balloons float up"


def draw(p, t):
    colours = (RED, YELLOW, (80, 160, 230), (83, 171, 82), (126, 87, 194))
    for i in range(9):
        x = -40 + i * 148
        y = 1150 - t * 300 + (i * 173) % 420
        p.line([(x, y + 62), (x + 14 * math.sin(t * 3 + i), y + 190)], 5)
        p.oval(x, y, 52, 66, colours[i % 5])
