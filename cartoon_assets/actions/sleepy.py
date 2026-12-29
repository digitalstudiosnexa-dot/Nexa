import math

DESCRIPTION = "half asleep, with floating sleep marks"
MOOD = "shut"

def arms(sx, sy, side, inward, t):
    return [(sx, sy), (sx + side * 34, sy + 110), (sx + side * 22, sy + 225)]


def bob(t):
    return 12 * math.sin(t * 1.6)


def extra(p, x, y, t):
    for i in range(3):
        rise = (t * 0.6 + i / 3) % 1
        zx, zy, k = x + 130 + rise * 80, y - 130 - rise * 170, 16 + rise * 18
        p.line([(zx - k, zy - k), (zx + k, zy - k), (zx - k, zy + k), (zx + k, zy + k)], 9)
