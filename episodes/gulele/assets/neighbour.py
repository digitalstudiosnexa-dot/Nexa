"""The neighbour: white habesha dress with a woven border, netela over her head, a lantern."""
from ..kit import INK, person

SKIN = (178, 122, 86)
NETELA, BORDER = (246, 241, 230), (188, 60, 70)


def _behind(p, x, y, k):
    p.poly([(x - 150 * k, y - 60 * k), (x, y - 185 * k), (x + 150 * k, y - 60 * k),
            (x + 178 * k, y + 250 * k), (x - 178 * k, y + 250 * k)], NETELA)
    for side in (-1, 1):
        p.line([(x + side * 172 * k, y + 225 * k), (x + side * 90 * k, y + 225 * k)], 18 * k, BORDER)


def _hair(p, x, y, k):
    p.poly([(x - 132 * k, y - 70 * k), (x - 96 * k, y - 140 * k), (x, y - 158 * k),
            (x + 96 * k, y - 140 * k), (x + 132 * k, y - 70 * k), (x, y - 108 * k)], (32, 22, 26), 7)
    p.line([(x - 140 * k, y - 62 * k), (x - 70 * k, y - 160 * k), (x, y - 180 * k),
            (x + 70 * k, y - 160 * k), (x + 140 * k, y - 62 * k)], 30 * k, NETELA)
    for side in (-1, 1):
        p.oval(x + side * 140 * k, y + 62 * k, 12 * k, 12 * k, (250, 200, 61), 5)


LOOK = {"skin": SKIN, "shirt": NETELA, "pants": SKIN, "skirt": True, "border": BORDER,
        "shoes": (90, 62, 50), "behind": _behind, "hair": _hair}


def lantern(p, x, y, k=1.0):
    p.line([(x - 26 * k, y + 44 * k), (x, y), (x + 26 * k, y + 44 * k)], 8 * k)
    p.box(x - 36 * k, y + 42 * k, x + 36 * k, y + 128 * k, (255, 214, 110), 20 * k)
    p.oval(x, y + 92 * k, 13 * k, 24 * k, (255, 148, 60), 0)
    p.box(x - 44 * k, y + 30 * k, x + 44 * k, y + 52 * k, (70, 62, 70), 8)
    p.box(x - 44 * k, y + 122 * k, x + 44 * k, y + 144 * k, (70, 62, 70), 8)


def draw(p, x, floor, **pose):
    return person(p, x, floor, LOOK, **pose)
