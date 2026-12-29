"""Shared shapes for guest people and guest plants. They face left, toward the others."""
import math

from .common import INK, WHITE

MOUTH = (111, 30, 46)


def face(p, x, y, mouth, mood, k=1.0):
    big = 1.3 if mood == "shocked" else 1.0
    for side in (-1, 1):
        ex = x + side * 46 * k
        p.oval(ex, y - 12 * k, 27 * k * big, 33 * k * big, WHITE, 7)
        p.oval(ex - 9 * k, y - 10 * k, 11 * k, 13 * k, INK, 0)
        p.line([(ex - 26 * k, y - 66 * k * big), (ex + 26 * k, y - 66 * k * big)], 11 * k)
    my = y + 68 * k
    if mouth > 0.15:
        p.oval(x, my, 32 * k, (8 + 30 * mouth) * k, MOUTH, 8)
    elif mood == "shocked":
        p.oval(x, my + 10 * k, 24 * k, 30 * k, MOUTH, 8)
    else:
        p.line([(x - 34 * k, my), (x - 8 * k, my + 14 * k), (x + 34 * k, my - 2 * k)], 9)


def human(p, x, floor, mouth, mood, t, skin, shirt, pants, k=1.0, skirt=False, hair=None):
    """A standing person, k times adult size. hair(p, x, head_y, k) is drawn over the head."""
    bob = 5 * math.sin(t * 2.4 + 3)
    hip, neck = floor - 190 * k, floor - 440 * k + bob
    for side in (-1, 1):
        p.limb([(x + side * 42 * k, hip), (x + side * 52 * k, floor - 18 * k)], 44 * k, pants)
        p.oval(x + side * 52 * k - 16 * k, floor - 4 * k, 56 * k, 29 * k, (60, 52, 74))
    if skirt:
        p.poly([(x - 66 * k, neck), (x + 66 * k, neck), (x + 122 * k, hip + 80 * k),
                (x - 122 * k, hip + 80 * k)], shirt)
    else:
        p.box(x - 100 * k, neck, x + 100 * k, hip + 30 * k, shirt, 55 * k)
    for side in (-1, 1):
        sx, sy = x + side * 76 * k, neck + 55 * k
        arm = [(sx, sy), (sx + side * 46 * k, sy + 105 * k), (sx + side * 40 * k, sy + 212 * k)]
        p.limb(arm, 38 * k, shirt)
        p.oval(*arm[-1], 29 * k, 29 * k, skin)
    hy = neck - 130 * k
    for side in (-1, 1):
        p.oval(x + side * 138 * k, hy + 8 * k, 25 * k, 33 * k, skin)
    p.box(x - 138 * k, hy - 138 * k, x + 138 * k, hy + 148 * k, skin, 110 * k)
    face(p, x - 10 * k, hy + 6 * k, mouth, mood, k)
    p.line([(x - 4 * k, hy + 22 * k), (x - 26 * k, hy + 44 * k), (x - 6 * k, hy + 48 * k)], 8)
    if hair:
        hair(p, x, hy, k)
    return neck, hy


def pot(p, x, floor, colour, rim):
    p.poly([(x - 110, floor - 160), (x + 110, floor - 160), (x + 80, floor), (x - 80, floor)], colour)
    p.box(x - 126, floor - 196, x + 126, floor - 148, rim, 14)
