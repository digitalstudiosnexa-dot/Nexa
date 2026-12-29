from ..common import INK, WHITE

DESCRIPTION = "the plant puts on sunglasses, very cool"

def extra(p, x, base, t, size):
    y = base - min(82, 20 + t * 200) * size                 # they slide up into place
    for side in (-1, 1):
        cx = x + side * 36 * size
        p.box(cx - 32 * size, y - 24 * size, cx + 32 * size, y + 22 * size, INK, 14)
        p.line([(cx - 14 * size, y - 10 * size), (cx + 2 * size, y - 16 * size)], 7, WHITE)
    p.line([(x - 6 * size, y - 12 * size), (x + 6 * size, y - 12 * size)], 10)
