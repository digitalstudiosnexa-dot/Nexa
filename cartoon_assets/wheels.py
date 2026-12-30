"""Wheels and riders shared by the vehicles."""
import math

from .common import INK, METAL


def wheel(p, x, ground, r, t):
    p.oval(x, ground - r, r, r, INK)
    p.oval(x, ground - r, r * 0.45, r * 0.45, METAL, 0)
    for i in range(3):
        a = t * 14 + i * math.tau / 3
        p.line([(x, ground - r), (x + r * 0.42 * math.cos(a), ground - r + r * 0.42 * math.sin(a))], 6)


def rider(p, x, y, r, skin=(150, 100, 70)):
    """A driver's or passenger's head, looking the way the vehicle goes (right)."""
    p.oval(x, y, r, r * 1.12, skin, 6)
    p.box(x - r, y - r * 1.2, x + r * 0.8, y - r * 0.55, (38, 28, 30), r * 0.3, 0)
    for dx in (0.05, 0.55):
        p.oval(x + r * dx, y - r * 0.1, r * 0.13, r * 0.18, INK, 0)
    p.line([(x + r * 0.1, y + r * 0.5), (x + r * 0.55, y + r * 0.45)], 5)
