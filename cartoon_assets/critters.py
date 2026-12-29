"""Shared shapes for animal characters. They face left, toward the others."""
import math

from .common import INK, WHITE

MOUTH = (111, 30, 46)


def eyes(p, x, y, mood, gap=40, size=1.0):
    big = 1.35 if mood == "shocked" else 1.0
    for side in (-1, 1):
        ex = x + side * gap
        p.oval(ex, y, 22 * size * big, 27 * size * big, WHITE, 7)
        p.oval(ex - 7 * size, y + 3, 9 * size, 11 * size, INK, 0)


def mouth(p, x, y, opening, mood, width=28):
    if opening > 0.15:
        p.oval(x, y + 4, width, 7 + 26 * opening, MOUTH, 7)
    elif mood == "shocked":
        p.oval(x, y + 8, width * 0.7, 24, MOUTH, 7)
    else:
        p.line([(x - width, y), (x - 6, y + 10), (x + width, y - 2)], 9)


def sitting(p, x, floor, coat, belly, t, tail=True):
    """Body of a sitting animal. Returns the middle of the head."""
    if tail:
        wag = 22 * math.sin(t * 5)
        p.limb([(x + 80, floor - 60), (x + 150, floor - 100), (x + 165 + wag, floor - 185)], 24, coat)
    p.oval(x, floor - 125, 105, 122, coat)
    p.oval(x - 8, floor - 105, 58, 80, belly, 0)
    for side in (-1, 1):
        p.limb([(x + side * 42, floor - 115), (x + side * 44, floor - 24)], 34, coat)
        p.oval(x + side * 44 - 8, floor - 10, 34, 20, belly)
    return x - 8, floor - 300 + 5 * math.sin(t * 2.6)
