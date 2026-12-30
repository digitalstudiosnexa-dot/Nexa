"""The man who points out the pig: older, grey beard, gabi over one shoulder, felt hat, stick."""
from ..kit import INK, person

SKIN = (120, 78, 56)
GABI, GREY = (240, 232, 214), (190, 188, 190)


def _cheeks(p, x, y, k):
    p.poly([(x - 122 * k, y + 30 * k), (x - 80 * k, y + 140 * k), (x, y + 190 * k),
            (x + 80 * k, y + 140 * k), (x + 122 * k, y + 30 * k), (x, y + 108 * k)], GREY, 8)


def _hair(p, x, y, k):
    felt = (104, 84, 62)
    p.box(x - 96 * k, y - 230 * k, x + 96 * k, y - 118 * k, felt, 60 * k)
    p.line([(x - 94 * k, y - 146 * k), (x + 94 * k, y - 146 * k)], 24 * k, (70, 50, 40))
    p.oval(x, y - 120 * k, 178 * k, 30 * k, felt)
    p.line([(x - 56 * k, y + 50 * k), (x, y + 38 * k), (x + 56 * k, y + 50 * k)], 20 * k, GREY)


def _gabi(p, x, neck, hip, k):
    p.poly([(x - 104 * k, neck + 6), (x - 30 * k, neck), (x + 118 * k, hip + 40 * k),
            (x + 40 * k, hip + 130 * k), (x - 118 * k, hip + 80 * k)], GABI)
    p.line([(x - 30 * k, neck + 30 * k), (x + 96 * k, hip + 40 * k)], 10 * k, (188, 60, 70))


LOOK = {"skin": SKIN, "shirt": (94, 118, 140), "pants": (222, 214, 196), "shoes": (80, 54, 44),
        "cheeks": _cheeks, "hair": _hair, "body": _gabi}


def draw(p, x, floor, stick=True, **pose):
    at = person(p, x, floor, LOOK, **pose)
    if stick:
        hx, hy = at["hands"][1]
        p.line([(hx, hy - 30), (hx + 30, floor + 6)], 17, (121, 76, 52))
    return at
