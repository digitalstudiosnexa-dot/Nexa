"""The pig. Faces left. (x, ground) is under its belly."""
import math

from ..kit import INK, WHITE, mix

PINK, DEEP, MUD = (233, 156, 146), (204, 112, 112), (112, 80, 56)


def draw(p, x, ground, t, k=1.0, grunt=0.0, eyes="open", muddy=1.0, shake=0.0, lying=False):
    x += shake * 20 * math.sin(t * 50)
    skin = mix(PINK, MUD, 0.25 * muddy)

    def at(dx, dy):
        return x + dx * k, ground + dy * k

    legs = 34 if lying else 92
    body = -legs - 108
    for dx in (-112, -46, 72, 138):
        p.limb([at(dx, body + 70), at(dx, -20)], 46 * k, mix(skin, INK, 0.12 if dx in (-46, 72) else 0))
        p.box(*at(dx - 28, -34), *at(dx + 28, 2), (86, 58, 58), 10 * k)
    curl = [at(196 + 26 * math.sin(a * 1.6) + a * 7, body - 20 - a * 9 + 20 * math.cos(a * 1.6)) for a in
            [i * 0.4 for i in range(12)]]
    p.line(curl, 15 * k, skin)
    p.oval(*at(20, body), 202 * k, 132 * k, skin)
    if muddy > 0.3:
        for dx, dy, rx, ry in ((70, -40, 58, 34), (130, 42, 40, 28), (-10, 66, 48, 24), (20, -86, 30, 16)):
            p.oval(*at(dx, body + dy), rx * k, ry * k, MUD, 0)
    hx, hy = at(-160, body - 58)
    for side in (-1, 1):
        ex = hx + side * 74 * k
        p.poly([(ex - 36 * k, hy - 66 * k), (ex + side * 48 * k, hy - 160 * k), (ex + 36 * k, hy - 56 * k)], skin)
        p.poly([(ex - 14 * k, hy - 76 * k), (ex + side * 30 * k, hy - 128 * k), (ex + 16 * k, hy - 70 * k)], DEEP, 0)
    p.oval(hx, hy, 118 * k, 110 * k, skin)
    for side in (-1, 1):
        ex, ey = hx + side * 46 * k, hy - 30 * k
        if eyes == "happy":
            p.line([(ex - 18 * k, ey + 6 * k), (ex, ey - 12 * k), (ex + 18 * k, ey + 6 * k)], 10 * k)
        elif eyes == "shut":
            p.line([(ex - 18 * k, ey), (ex + 18 * k, ey)], 10 * k)
        else:
            p.oval(ex, ey, 20 * k, 23 * k, WHITE, 6)
            p.oval(ex - 4 * k, ey + 3 * k, 10 * k, 12 * k, INK, 0)
    if grunt > 0.12:
        p.oval(hx - 6 * k, hy + 90 * k, 34 * k, (8 + 30 * grunt) * k, (111, 30, 46), 8)
    p.oval(hx - 6 * k, hy + 34 * k, 66 * k, 46 * k, DEEP)
    for side in (-1, 1):
        p.oval(hx - 6 * k + side * 24 * k, hy + 34 * k, 10 * k, 18 * k, (112, 50, 62), 0)
    if muddy > 0.6:
        p.oval(*at(-190, body - 148), 34 * k, 16 * k, MUD, 0)
    if shake:                                                # flying mud
        for i in range(16):
            a = i * 0.79
            d = 190 + ((t * 420 + i * 57) % 150)
            p.oval(*at(math.cos(a) * d * 1.2, body + math.sin(a) * d * 0.8), 13 * k, 10 * k, MUD, 4)


def bundle(p, x, y, t, k=1.0):
    """What Tebeje thinks is a woman: a muddy heap, trailing grass and a scrap of white cloth."""
    cloth = [(x - 60 * k, y - 60 * k), (x - 190 * k, y - 50 * k + 16 * math.sin(t * 6)),
             (x - 250 * k, y + 20 * k), (x - 150 * k, y + 4 * k), (x - 60 * k, y + 20 * k)]
    p.poly(cloth, (238, 234, 222), 8)
    p.line([cloth[1], (x - 90 * k, y - 20 * k)], 10 * k, (188, 60, 70))
    p.oval(x, y - 34 * k, 150 * k, 80 * k, MUD)
    p.oval(x - 66 * k, y - 80 * k, 70 * k, 52 * k, mix(MUD, INK, 0.2))
    for i in range(11):                                      # weeds, like long hair
        sx = x - 110 * k + i * 17 * k
        sway = 14 * math.sin(t * 5 + i)
        p.line([(sx, y - 120 * k + abs(i - 3) * 8 * k), (sx - 30 * k + sway, y - 52 * k),
                (sx - 46 * k + sway, y + 6 * k)], 11 * k, (66, 96, 58))
