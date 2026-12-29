import math

DESCRIPTION = "the plant trembles with rage while speaking"

def motion(t):
    return 14 * math.sin(t * 55), 0


def extra(p, x, base, t, size):
    for side in (-1, 1):
        for dy in (-90, -50):
            p.line([(x + side * 135 * size, base + dy * size), (x + side * 178 * size, base + (dy - 14) * size)], 9)
