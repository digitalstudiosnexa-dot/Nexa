"""The townspeople who come to look, and laugh."""
import math

from ..kit import INK, REST, person


def _netela(colour):
    def behind(p, x, y, k):
        p.poly([(x - 148 * k, y - 50 * k), (x, y - 180 * k), (x + 148 * k, y - 50 * k),
                (x + 170 * k, y + 210 * k), (x - 170 * k, y + 210 * k)], colour)

    def hair(p, x, y, k):
        p.line([(x - 136 * k, y - 60 * k), (x - 66 * k, y - 152 * k), (x, y - 172 * k),
                (x + 66 * k, y - 152 * k), (x + 136 * k, y - 60 * k)], 30 * k, colour)
    return {"behind": behind, "hair": hair}


def _cap(colour):
    def hair(p, x, y, k):
        p.box(x - 118 * k, y - 186 * k, x + 118 * k, y - 112 * k, colour, 66 * k)
        p.oval(x - 70 * k, y - 112 * k, 112 * k, 22 * k, colour)
    return {"hair": hair}


def _crop():
    def hair(p, x, y, k):
        p.box(x - 126 * k, y - 172 * k, x + 126 * k, y - 100 * k, (30, 22, 24), 50 * k)
    return {"hair": hair}


FOLK = [
    {"skin": (164, 108, 76), "shirt": (78, 140, 122), "pants": (60, 56, 80), "skirt": True,
     "border": (250, 200, 61), "shoes": (90, 62, 50), **_netela((236, 190, 110)), "k": 0.9},
    {"skin": (132, 86, 60), "shirt": (196, 88, 70), "pants": (62, 72, 104), "shoes": (70, 50, 44),
     **_cap((72, 100, 90)), "k": 0.96},
    {"skin": (184, 130, 92), "shirt": (240, 200, 90), "pants": (90, 100, 70), "shorts": True,
     **_crop(), "k": 0.66},
    {"skin": (148, 96, 68), "shirt": (236, 232, 222), "pants": (108, 90, 70), "skirt": True,
     "border": (80, 120, 180), "shoes": (90, 62, 50), **_netela((160, 196, 224)), "k": 0.88},
]


def draw(p, i, x, floor, t, laughing=False, talk=0.0, gaze=0.0):
    look = FOLK[i % len(FOLK)]
    k = look["k"]
    if laughing:
        floor -= 22 * abs(math.sin(t * 11 + i * 1.3))
        belly = ((88, 88), (-22, 148))
        arms = (belly, belly) if i % 2 == 0 else (belly, ((130, -10), (205, -95)))
        return person(p, x, floor, look, "laugh", 0.0, arms, k=k, gaze=gaze)
    return person(p, x, floor, look, "blank", talk, (REST, REST), k=k, gaze=gaze)
