import math

from ..common import INK, RED, WHITE, YELLOW

DESCRIPTION = "butterflies flutter around"
OUTDOOR_ONLY = True


def draw(p, t):
    for i, colour in enumerate((RED, YELLOW, (126, 87, 194), (80, 160, 230), (238, 120, 160))):
        x = 120 + i * 220 + 60 * math.sin(t * 2.3 + i)
        y = 520 + (i * 131) % 300 + 50 * math.sin(t * 3.1 + i * 2)
        wide = 16 + 16 * abs(math.sin(t * 11 + i))
        for side in (-1, 1):
            p.oval(x + side * wide, y, wide, 30, colour, 6, side * 0.4)
        p.line([(x, y - 20), (x, y + 24)], 9)
