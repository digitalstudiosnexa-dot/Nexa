"""Tebeje: tousled hair, red nose, stubble, old cream shirt, khaki shorts, barefoot."""
from ..kit import INK, mix, person

SKIN = (142, 92, 64)
SHIRT, PANTS = (232, 214, 170), (150, 128, 84)


def _cheeks(p, x, y, k):
    p.box(x - 104 * k, y + 52 * k, x + 104 * k, y + 140 * k, mix(SKIN, INK, 0.2), 60 * k, 0)   # stubble
    for side in (-1, 1):
        p.oval(x + side * 92 * k, y + 40 * k, 28 * k, 17 * k, (178, 92, 72), 0)


def _hair(wet):
    def draw(p, x, y, k):
        hair = (34, 24, 28)
        p.box(x - 130 * k, y - 160 * k, x + 130 * k, y - 100 * k, hair, 40 * k)
        if wet:                                              # flat, dripping strands
            for dx in (-108, -54, 6, 66, 112):
                p.line([(x + dx * k, y - 110 * k), (x + (dx - 10) * k, y - 72 * k)], 20 * k, hair)
        else:
            for dx, h in ((-112, 46), (-62, 72), (-6, 58), (48, 80), (104, 44)):
                p.poly([(x + (dx - 34) * k, y - 148 * k), (x + (dx + 12) * k, y - (158 + h) * k),
                        (x + (dx + 34) * k, y - 148 * k)], hair, 7)
        p.oval(x + 4 * k, y + 32 * k, 23 * k, 19 * k, (196, 82, 68), 6)                      # red nose
    return draw


def _patch(wet):
    def draw(p, x, neck, hip, k):
        dark = mix(SHIRT, INK, 0.25 if not wet else 0.45)
        p.line([(x - 26 * k, neck + 4), (x, neck + 70 * k), (x + 26 * k, neck + 4)], 9 * k)
        p.box(x + 28 * k, neck + 130 * k, x + 80 * k, neck + 180 * k, dark, 8, 6)
    return draw


def look(wet=False):
    water = (58, 74, 96)
    return {"skin": SKIN, "shirt": mix(SHIRT, water, 0.35) if wet else SHIRT,
            "pants": mix(PANTS, water, 0.35) if wet else PANTS, "shorts": True,
            "cheeks": _cheeks, "hair": _hair(wet), "body": _patch(wet)}


def draw(p, x, floor, wet=False, **pose):
    return person(p, x, floor, look(wet), **pose)


def drips(p, x, y, t, spread=150, fall=220):
    for i in range(9):
        dx = -spread + (i * 97) % (2 * spread)
        dy = (i * 61 + t * 330) % fall
        p.oval(x + dx, y + dy, 8, 14, (150, 204, 240), 4)
