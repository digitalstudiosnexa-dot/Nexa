"""Wheels shared by the vehicles."""
import math

from .common import INK, METAL


def wheel(p, x, ground, r, t):
    p.oval(x, ground - r, r, r, INK)
    p.oval(x, ground - r, r * 0.45, r * 0.45, METAL, 0)
    for i in range(3):
        a = t * 14 + i * math.tau / 3
        p.line([(x, ground - r), (x + r * 0.42 * math.cos(a), ground - r + r * 0.42 * math.sin(a))], 6)
