from ..common import RED, YELLOW

DESCRIPTION = "the plant declares itself king and wears a crown"

def extra(p, x, base, t, size):
    top = base - 390 * size
    p.poly([(x - 80, top + 40), (x - 92, top - 58), (x - 40, top - 12), (x, top - 80), (x + 40, top - 12),
            (x + 92, top - 58), (x + 80, top + 40)], YELLOW)
    p.oval(x, top + 10, 14, 14, RED, 6)
