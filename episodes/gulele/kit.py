"""Shared drawing tools for the episode: a pen that can tilt things, faces and a posable person."""
import contextlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from cartoon_render import INK, SS, WHITE, Pen, smooth  # noqa: E402

MOUTH = (111, 30, 46)


class Stage(Pen):
    """A Pen that can also rotate or mirror whatever is drawn inside a with-block."""

    def __init__(self, cam):
        super().__init__(cam)
        self.turns = []

    def pt(self, p):
        x, y = p
        for c, s, px, py, flip in reversed(self.turns):
            dx, dy = (x - px) * flip, y - py
            x, y = px + dx * c - dy * s, py + dx * s + dy * c
        return super().pt((x, y))

    @contextlib.contextmanager
    def turned(self, angle, x, y, flip=1):
        self.turns.append((math.cos(angle), math.sin(angle), x, y, flip))
        try:
            yield
        finally:
            self.turns.pop()


def mix(a, b, u):
    return tuple(int(i + (j - i) * u) for i, j in zip(a, b))


def along(a, b, u):
    return a + (b - a) * u


def face(p, x, y, skin, mood="calm", talk=0.0, look=0.0, k=1.0):
    """mood: calm, asleep, groggy, shocked, brave, strain, glad, blank, laugh, sorry, urgent."""
    lid = mix(skin, INK, 0.12)
    for side in (-1, 1):
        ex, ey = x + side * 48 * k, y - 14 * k
        if mood in ("asleep", "laugh", "strain"):
            bend = {"asleep": 12, "laugh": -20, "strain": 0}[mood] * k
            tip = side * 12 * k if mood == "strain" else 0
            p.line([(ex - 25 * k, ey + tip), (ex, ey + bend), (ex + 25 * k, ey - tip)], 11 * k)
        else:
            wide = 1.3 if mood in ("shocked", "urgent") else 1.0
            p.oval(ex, ey, 28 * k * wide, 33 * k * wide, WHITE, 7)
            small = 8 if mood in ("shocked", "blank") else 13
            p.oval(ex + look * 12 * k, ey + 3 * k, small * k, small * 1.15 * k, INK, 0)
            if mood == "groggy":
                lids = [(ex + 33 * k * math.cos(math.radians(d)), ey + 38 * k * math.sin(math.radians(d)))
                        for d in range(180, 361, 15)]
                p.poly(lids, lid, 0)
                p.line([lids[0], lids[-1]], 9 * k)
        brow = y - (86 if mood in ("shocked", "urgent") else 66) * k
        tilt = {"brave": -side * 18, "strain": -side * 14, "sorry": side * 16, "urgent": side * 16,
                "groggy": -side * 3, "blank": side * 6}.get(mood, 0) * k
        p.line([(ex - 27 * k, brow - tilt), (ex + 27 * k, brow + tilt)], 12 * k)
    my = y + 70 * k
    if talk > 0.12:
        p.oval(x, my + 4 * k, 33 * k, (8 + 34 * talk) * k, MOUTH, 8)
    elif mood == "shocked":
        p.oval(x, my + 16 * k, 27 * k, 36 * k, MOUTH, 8)
    elif mood == "laugh":
        p.poly([(x - 52 * k, my - 8 * k), (x + 52 * k, my - 8 * k), (x + 28 * k, my + 40 * k),
                (x - 28 * k, my + 40 * k)], MOUTH, 8)
    elif mood in ("glad", "brave"):
        p.line([(x - 38 * k, my - 4 * k), (x - 14 * k, my + 18 * k), (x + 14 * k, my + 18 * k),
                (x + 38 * k, my - 4 * k)], 10 * k)
    elif mood in ("sorry", "strain", "urgent"):
        p.line([(x - 34 * k, my + 18 * k), (x, my + 2 * k), (x + 34 * k, my + 18 * k)], 10 * k)
    elif mood == "asleep":
        p.oval(x + 6 * k, my + 10 * k, 13 * k, 15 * k, MOUTH, 6)
    else:
        p.line([(x - 30 * k, my + 8 * k), (x + 30 * k, my + 8 * k)], 10 * k)
    p.line([(x - 6 * k + look * 8, y + 14 * k), (x + 16 * k + look * 14, y + 36 * k),
            (x - 2 * k + look * 8, y + 42 * k)], 8 * k)


# arms and legs as (elbow, hand) or (knee, foot), measured from the shoulder or hip.
# x points away from the body, y points down.
REST = ((46, 108), (40, 215))
UP = ((110, -40), (100, -185))
OUT = ((105, 45), (195, 0))
REACH = ((95, 90), (150, 45))
STAND = ((10, 100), (14, 212))


def person(p, x, floor, look, mood="calm", talk=0.0, arms=(REST, REST), legs=(STAND, STAND),
           gaze=0.0, k=1.0, nod=0.0):
    """A posable person, feet on floor. look is a dict of colours and extras (see assets/)."""
    skin, shirt, pants = look["skin"], look["shirt"], look["pants"]
    hip, neck = floor - 225 * k, floor - 470 * k
    skirt = look.get("skirt")
    for side, ((kx, ky), (fx, fy)) in zip((-1, 1), legs):
        hx = x + side * 46 * k
        foot = (hx + side * fx * k, hip + fy * k)
        p.limb([(hx, hip), (hx + side * kx * k, hip + ky * k), foot], 44 * k, skin if look.get("shorts") else pants)
        if look.get("shorts"):
            p.limb([(hx, hip), (hx + side * kx * 0.75 * k, hip + ky * 0.75 * k)], 56 * k, pants)
        p.oval(foot[0] + side * 14 * k, foot[1] + 8 * k, 52 * k, 26 * k, look.get("shoes", skin))
    if skirt:
        p.poly([(x - 72 * k, neck), (x + 72 * k, neck), (x + 128 * k, floor - 55 * k),
                (x - 128 * k, floor - 55 * k)], shirt)
        p.line([(x - 120 * k, floor - 90 * k), (x + 120 * k, floor - 90 * k)], 24 * k, look.get("border", INK))
    else:
        p.box(x - 100 * k, neck, x + 100 * k, hip + 34 * k, shirt, 55 * k)
    if look.get("body"):
        look["body"](p, x, neck, hip, k)
    hands = []
    for side, ((ex, ey), (hx, hy)) in zip((-1, 1), arms):
        sx, sy = x + side * 80 * k, neck + 52 * k
        arm = [(sx, sy), (sx + side * ex * k, sy + ey * k), (sx + side * hx * k, sy + hy * k)]
        hands.append(arm)
    front = [a for a in hands if a[-1][1] < neck + 10 * k]      # raised hands go over the head
    for arm in hands:
        if arm not in front:
            p.limb(arm, 38 * k, shirt)
            p.oval(*arm[-1], 30 * k, 30 * k, skin)
    head = neck - 128 * k + nod
    if look.get("behind"):
        look["behind"](p, x, head, k)
    for side in (-1, 1):
        p.oval(x + side * 134 * k, head + 8 * k, 25 * k, 33 * k, skin)
    p.box(x - 134 * k, head - 138 * k, x + 134 * k, head + 146 * k, skin, 106 * k)
    if look.get("cheeks"):
        look["cheeks"](p, x, head, k)
    face(p, x + gaze * 10, head + 6 * k, skin, mood, talk, gaze, k)
    if look.get("hair"):
        look["hair"](p, x, head, k)
    for arm in front:
        p.limb(arm, 38 * k, shirt)
        p.oval(*arm[-1], 30 * k, 30 * k, skin)
    return {"hands": [a[-1] for a in hands], "head": (x, head), "neck": neck, "hip": hip}
