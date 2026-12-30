"""Draws the flat cartoon frames from plan.json.

python cartoon_render.py --shard 0 --shards 4 --out out [--stills]
"""
import argparse
import contextlib
import json
import math
import os

from PIL import Image, ImageDraw

from cartoon_assets import ACTIONS, CHARACTERS, EFFECTS, PLACES, PLANT, PROPS, VEHICLES

W, H, SS = 1080, 1920, 2
INK = (24, 20, 28)
WHITE = (255, 255, 255)
FLOOR = 1390            # where feet stand
ROAD = 2080             # where passing vehicles drive, in front of everyone
MAN_X, WOMAN_X, PLANT_X = 245, 835, 540


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Pen:
    """Draws in world coordinates through a camera (centre x, centre y, zoom)."""

    def __init__(self, cam):
        self.cx, self.cy, self.z = cam
        self.ink = 1.0                                       # outline thickness, lower for scaled shapes
        self.im = Image.new("RGB", (W * SS, H * SS), WHITE)
        self.d = ImageDraw.Draw(self.im)

    def pt(self, p):
        return (((p[0] - self.cx) * self.z + W / 2) * SS, ((p[1] - self.cy) * self.z + H / 2) * SS)

    @contextlib.contextmanager
    def scaled(self, k, x, y):
        """Draw k times bigger, growing from the point (x, y)."""
        saved = self.cx, self.cy, self.z, self.ink
        self.cx, self.cy = x + (self.cx - x) / k, y + (self.cy - y) / k
        self.z, self.ink = self.z * k, k ** -0.6
        try:
            yield
        finally:
            self.cx, self.cy, self.z, self.ink = saved

    def line(self, pts, width, color=INK, fixed=False):
        if color == INK and not fixed:
            width *= self.ink
        q = [self.pt(p) for p in pts]
        w = max(1, int(width * self.z * SS))
        self.d.line(q, fill=color, width=w, joint="curve")
        for x, y in (q[0], q[-1]):
            self.d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=color)

    def poly(self, pts, fill, edge=9):
        if fill is not None:
            self.d.polygon([self.pt(p) for p in pts], fill=fill)
        if edge:
            self.line(list(pts) + [pts[0], pts[1]], edge)

    def oval(self, x, y, rx, ry, fill, edge=9, tilt=0.0):
        c, s = math.cos(tilt), math.sin(tilt)
        pts = []
        for i in range(48):
            a = i * math.tau / 48
            u, v = rx * math.cos(a), ry * math.sin(a)
            pts.append((x + u * c - v * s, y + u * s + v * c))
        self.poly(pts, fill, edge)

    def box(self, x0, y0, x1, y1, fill, r=20, edge=9):
        pts = []
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for k in range(7):
                a = math.radians(a0 + k * 15)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, fill, edge)

    def limb(self, pts, width, color):
        self.line(pts, width + 17 * self.ink, fixed=True)
        self.line(pts, width, color)

    def frame(self):
        return self.im.resize((W, H), Image.LANCZOS)


# ---------------- people ----------------

def face(p, x, y, mood, mouth, look, skin):
    wide = mood == "shocked"
    for side in (-1, 1):
        ex = x + side * 48
        if mood == "shut":
            p.line([(ex - 26, y - 14), (ex + 26, y - 14)], 11)
            continue
        if mood == "laugh":
            p.line([(ex - 26, y - 8), (ex, y - 30), (ex + 26, y - 8)], 11)
            continue
        ry = 46 if wide else 36
        p.oval(ex, y - 15, 31 if wide else 29, ry, WHITE, 7)
        p.oval(ex + look * 12, y - 12, 10 if wide else 13, 10 if wide else 15, INK, 0)
        if mood == "proud":                                  # relaxed lids
            lid = [(ex + 33 * math.cos(math.radians(d)), y - 15 + 40 * math.sin(math.radians(d)))
                   for d in range(205, 336, 10)]
            p.poly(lid, skin, 0)
            p.line([lid[0], lid[-1]], 10)
        brow = y - 72 - (12 if wide else 0)
        tilt = side * 14 if mood == "sad" else (6 * side if mood == "shrug" else 0)
        if mood == "angry":
            tilt = side * -18
        p.line([(ex - 28, brow - tilt), (ex + 28, brow + tilt)], 12)
    my = y + 72
    if mouth > 0.15:
        p.oval(x, my + 4, 34, 8 + 34 * mouth, (111, 30, 46), 8)
    elif mood == "shocked":
        p.oval(x, my + 14, 26, 34, (111, 30, 46), 8)
    elif mood == "shut":
        p.line([(x - 26, my + 8), (x + 26, my + 8)], 10)
    elif mood == "laugh":
        p.poly([(x - 52, my - 8), (x + 52, my - 8), (x + 28, my + 36), (x - 28, my + 36)], (111, 30, 46), 8)
    elif mood in ("sad", "angry"):
        p.line([(x - 34, my + 18), (x, my), (x + 34, my + 18)], 10)
    else:
        p.line([(x - 36, my), (x - 12, my + 16), (x + 16, my + 16), (x + 40, my - 4)], 10)
    p.line([(x - 6 + look * 8, y + 16), (x + 14 + look * 14, y + 36), (x - 4 + look * 8, y + 42)], 8)


def arms(action, sx, sy, side, inward, t):
    """Elbow and hand for one arm. side: -1 left, 1 right; inward: side facing the other person."""
    rest = [(sx, sy), (sx + side * 46, sy + 105), (sx + side * 40, sy + 215)]
    if action == "proud":
        return [(sx, sy), (sx + side * 110, sy + 80), (sx + side * 18, sy + 155)]
    if action == "point" and side == inward:
        return [(sx, sy), (sx + side * 100, sy + 40), (sx + side * 190, sy - 10)]
    if action == "laugh":
        jig = 10 * math.sin(t * 22)
        return [(sx, sy), (sx + side * 90, sy + 90 + jig), (sx - side * 25, sy + 140 + jig)]
    if action == "shocked":
        return [(sx, sy), (sx + side * 120, sy - 10), (sx + side * 105, sy - 140)]
    if action == "shrug":
        return [(sx, sy), (sx + side * 100, sy + 75), (sx + side * 180, sy + 10)]
    if action == "talk" and side == inward:
        return [(sx, sy), (sx + side * 95, sy + 90), (sx + side * 140, sy + 5 + 18 * math.sin(t * 5))]
    return rest


def person(p, who, action, mouth, look, t, prop=None):
    man = who == "man"
    x = MAN_X if man else WOMAN_X
    inward = 1 if man else -1
    bob = 5 * math.sin(t * 2.4 + (0 if man else 1.7))
    if action == "laugh":
        bob = 12 * abs(math.sin(t * 11))
    custom = ACTIONS.get(action)
    if custom and hasattr(custom, "bob"):
        bob = custom.bob(t)
    hip, neck = FLOOR - 190, FLOOR - 440 + bob
    skin = (150, 98, 68) if man else (190, 134, 95)
    shirt = (38, 160, 152) if man else (126, 87, 194)
    pants = (52, 66, 112) if man else (240, 164, 52)
    p.oval(x, FLOOR + 14, 140, 26, (92, 70, 66), 0)
    for side in (-1, 1):
        p.limb([(x + side * 42, hip), (x + side * 54, FLOOR - 18)], 44, pants)
        p.oval(x + side * 54 + inward * 18, FLOOR - 4, 58, 30, (236, 82, 72) if man else (60, 52, 74))
    if man:
        p.box(x - 100, neck, x + 100, hip + 30, shirt, 55)
        p.box(x - 60, hip - 90, x + 60, hip - 22, (30, 137, 131), 18, 7)
    else:
        p.poly([(x - 66, neck), (x + 66, neck), (x + 122, hip + 60), (x - 122, hip + 60)], shirt)
    front = []                                               # drawn again over the head
    for side in (-1, 1):
        sx, sy = x + side * (82 if man else 62), neck + 55
        holding = prop and side == -inward                   # the hand away from the plant
        if holding:
            arm = [(sx, sy), (sx + side * 86, sy + 100), (sx + side * 120, sy + 12)]
        elif custom:
            arm = custom.arms(sx, sy, side, inward, t)
        else:
            arm = arms(action, sx, sy, side, inward, t)
        p.limb(arm, 38, shirt)
        p.oval(*arm[-1], 30, 30, skin)
        if holding or getattr(custom, "FRONT", False):
            front.append((arm, holding))
    hy = neck - 130
    if not man:                                              # two hair puffs
        for side in (-1, 1):
            p.oval(x + side * 138, hy - 108, 74, 74, (47, 31, 38))
    for side in (-1, 1):
        p.oval(x + side * 140, hy + 8, 26, 34, skin)
    p.box(x - 140, hy - 140, x + 140, hy + 150, skin, 112)
    if man:                                                  # flat top
        p.box(x - 122, hy - 208, x + 122, hy - 108, (38, 28, 30), 34)
    else:                                                    # head wrap
        p.box(x - 138, hy - 158, x + 138, hy - 92, (250, 200, 61), 30)
        for side in (-1, 1):
            p.oval(x + side * 176, hy + 62, 13, 13, (250, 200, 61), 6)
    face(p, x + look * 10, hy + 6, custom.MOOD if custom else action, mouth, look, skin)
    for arm, holding in front:
        p.limb(arm, 38, shirt)
        if holding:
            PROPS[prop].draw(p, *arm[-1])
        p.oval(*arm[-1], 30, 30, skin)
    if custom and hasattr(custom, "extra"):
        custom.extra(p, x, hy, t)


# ---------------- the plant ----------------

def plant(p, x, base, state, mouth, t, step=None, size=1.0, shut=False):
    """state: still, alive (has a face), leaving (legs and suitcase). base = bottom of the pot."""
    if state == "leaving":
        swing = math.sin(step) if step is not None else 0
        hop = 10 * abs(math.cos(step)) if step is not None else 0
        for side in (-1, 1):
            foot = (x + side * 40 + side * swing * 38, base + 92 - max(0, side * swing) * 26)
            p.limb([(x + side * 40, base - 6), foot], 16, (92, 70, 60))
            p.oval(foot[0] + 16, foot[1] + 6, 30, 16, INK, 0)
        base -= hop

    def at(dx, dy):
        return x + dx * size, base + dy * size

    sway = 7 * math.sin(t * 2)
    for dx, dy, tilt, r in ((-84, -250, 0.75, 76), (84, -262, -0.75, 80), (-38, -322, 0.3, 82),
                            (42, -336, -0.28, 74), (0, -250, 0.0, 70)):
        p.line([at(0, -140), at(dx + sway, dy)], 13 * size, (54, 112, 62))
        p.oval(*at(dx + sway, dy), r * 0.55 * size, r * size, (83, 171, 82), 8, tilt)
        p.line([at(dx * 0.75 + sway, dy + 34), at(dx + sway, dy - 20)], 6 * size, (54, 126, 62))
    p.poly([at(-98, -140), at(98, -140), at(72, 0), at(-72, 0)], (214, 106, 62))
    p.box(*at(-112, -172), *at(112, -130), (233, 127, 76), 12)
    if state != "still":
        fy = base - 82 * size
        for side in (-1, 1):
            ex = x + side * 36 * size
            if shut:
                p.line([(ex - 20 * size, fy), (ex + 20 * size, fy)], 9)
                continue
            p.oval(ex, fy, 23 * size, 28 * size, WHITE, 7)
            p.oval(ex + 3, fy + 3, 9 * size, 11 * size, INK, 0)
            p.line([(ex - 22 * size, fy - (44 - side * 9) * size), (ex + 22 * size, fy - (44 + side * 9) * size)], 10)
        if mouth > 0.15:
            p.oval(x, fy + 48 * size, 22 * size, (6 + 20 * mouth) * size, (111, 30, 46), 7)
        else:
            p.line([(x - 24 * size, fy + 52 * size), (x + 24 * size, fy + 52 * size)], 9)
    if state == "leaving":
        sx = x + 148
        p.limb([(x + 82, base - 75), (sx, base - 36)], 15, (92, 70, 60))
        p.line([(sx - 24, base - 24), (sx - 24, base - 52), (sx + 24, base - 52), (sx + 24, base - 24)], 12)
        p.box(sx - 66, base - 28, sx + 66, base + 62, (176, 82, 56), 16)
        p.line([(sx - 30, base - 24), (sx - 30, base + 58)], 9, (246, 204, 98))
        p.line([(sx + 30, base - 24), (sx + 30, base + 58)], 9, (246, 204, 98))


def stool(p):
    top = 1180
    for side in (-1, 1):
        p.limb([(PLANT_X + side * 80, top + 20), (PLANT_X + side * 104, FLOOR)], 24, (170, 112, 70))
    p.box(PLANT_X - 135, top, PLANT_X + 135, top + 44, (196, 135, 86), 18)


# ---------------- staging ----------------

WIDE = (540, 1010, 1.0)
GUEST_X = 1150
ROAD_CAM = (1080, 0.68)                                      # pulled back so big vehicles fit
GUEST_WIDE = (690, 1040, 0.76)                               # room for a fourth character
GUEST_CLOSE = (GUEST_X - 40, 1010, 1.75)
CLOSE = {"man": (MAN_X + 70, 930, 1.62), "woman": (WOMAN_X - 70, 930, 1.62), "plant": (540, 1020, 2.05)}


def walk_out(tb):
    """Where the plant is and what it does, tb seconds into its exit."""
    if tb < 0.45:                                            # hops off the stool
        u = smooth(tb / 0.45)
        return PLANT_X, 1180 + (FLOOR - 95 - 1180) * u - 150 * math.sin(math.pi * u), None
    start = 2.3                                              # says the line, then walks
    if tb < start:
        return PLANT_X, FLOOR - 95, None
    d = (tb - start) * 310
    return PLANT_X + d, FLOOR - 95, d / 34


def draw(plan, index, tb):
    beat = plan["beats"][index]
    speaker, action = beat["speaker"], beat["action"]
    mouth = beat["mouth"][min(int(tb * plan["fps"]), len(beat["mouth"]) - 1)]
    heard = plan["beats"][:index + 1]
    woke = any(b["speaker"] == "plant" for b in heard)
    grown = [i for i, b in enumerate(heard) if b["action"] == "grow"]
    leaving = action == "leave"

    guest = next((b["speaker"] for b in heard if b["speaker"] in CHARACTERS), None)
    wide = GUEST_WIDE if guest else WIDE
    vehicle = beat.get("vehicle")

    size = 1.0
    if grown:
        size = 1.0 + 0.4 * (smooth(tb / 0.9) if grown[0] == index else 1.0)

    if leaving:
        cam = wide if guest else (540, 1070, 1.12)
        if tb > beat["frames"] / plan["fps"] - 1.5:          # their faces say it all
            cam = wide
    elif vehicle:
        cam = (wide[0], *ROAD_CAM)
    elif beat.get("effect"):                                 # wide, to see all of it
        cam = wide
    elif action == "grow":
        cam = wide if guest else (540, 940, 1.25)
    elif speaker in CHARACTERS:
        cam = (GUEST_CLOSE[0], GUEST_CLOSE[1], GUEST_CLOSE[2] * (1 + 0.012 * tb))
    else:
        cx, cy, z = CLOSE[speaker]
        if speaker == "plant" and size > 1:
            cy, z = 940, 1.5
        if beat.get("prop"):
            cx += -80 if speaker == "man" else 80            # keep the prop in frame
        cam = (cx, cy, z * (1 + 0.012 * tb))
    p = Pen(cam)
    PLACES[plan["setting"]].draw(p)
    t = beat["start"] / plan["fps"] + tb
    drive = VEHICLES.get(vehicle)
    sky_high = getattr(drive, "SKY", False)
    if drive:                                                # from off screen left to off screen right
        size_up, half = getattr(drive, "SIZE", 1.0), getattr(drive, "LENGTH", 800) / 2
        left, right = cam[0] - W / 2 / cam[2], cam[0] + W / 2 / cam[2]
        u = min(1.0, tb / min(3.2, beat["frames"] / plan["fps"]))
        drive_x = left - half * size_up + (right - left + 2 * half * size_up) * u
        drive_y = 420 if sky_high else ROAD
    if drive and sky_high:
        with p.scaled(size_up, drive_x, drive_y):
            drive.draw(p, drive_x, drive_y, t)
    def people():
        for who in ("man", "woman"):
            look = 1 if who == "man" else -1
            if leaving:
                person(p, who, "shocked" if tb > 0.3 else "talk", 0, look, t)
            elif action == "grow":
                person(p, who, "shocked", 0, look, t)
            elif who == speaker:
                person(p, who, action, mouth, look, t, beat.get("prop"))
            else:
                person(p, who, "listen", 0, look, t)

    if leaving:                                              # walks out in front of them
        people()
        stool(p)
        x, base, step = walk_out(tb)
        plant(p, x, base, "leaving", mouth, t, step)
    else:                                                    # behind them, so no arm disappears
        stool(p)
        hop = 90 * abs(math.sin(tb * 6)) if action == "jump" else 0
        custom = PLANT.get(action) if speaker == "plant" else None
        dx, dy = custom.motion(tb) if hasattr(custom, "motion") else (0, 0)
        x, base = PLANT_X + dx, 1180 - hop + dy
        plant(p, x, base, "alive" if woke else "still", mouth if speaker == "plant" else 0, t,
              size=size, shut=getattr(custom, "EYES_SHUT", False))
        people()
        if hasattr(custom, "extra"):                         # crown, hearts and so on stay on top
            custom.extra(p, x, base, tb, size)
    if guest:
        first = next(i for i, b in enumerate(plan["beats"]) if b["speaker"] == guest)
        enter = smooth(tb / 0.5) if first == index else 1.0  # slides in at the first line
        x = GUEST_X + 560 * (1 - enter)
        talking = speaker == guest
        mood = "shocked" if leaving or action == "shocked" or (action == "grow") else "normal"
        hop = 70 * abs(math.sin(tb * 7)) if talking and action == "jump" else 0
        p.oval(x, FLOOR + 14, 140, 26, (92, 70, 66), 0)
        CHARACTERS[guest].draw(p, x, FLOOR - hop, mouth if talking else 0, mood, t)
    if drive and not sky_high:                               # passes in front, fully visible
        with p.scaled(size_up, drive_x, drive_y):
            drive.draw(p, drive_x, drive_y, t)
    if beat.get("effect"):
        EFFECTS[beat["effect"]].draw(p, tb)
    return p.frame()


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--shard", type=int, default=0)
    args.add_argument("--shards", type=int, default=1)
    args.add_argument("--out", default="out")
    args.add_argument("--stills", action="store_true")
    a = args.parse_args()
    with open("plan.json", encoding="utf-8") as f:
        plan = json.load(f)
    os.makedirs(a.out, exist_ok=True)
    fps = plan["fps"]
    for i, beat in enumerate(plan["beats"]):
        if a.stills:
            if i % a.shards == a.shard:
                tb = 1.8 if beat["action"] == "leave" else beat["frames"] / fps * 0.4   # leaving: before the walk
                draw(plan, i, tb).save(f"{a.out}/beat_{i:02d}.jpg", quality=90)
            continue
        for n in range(beat["start"], beat["start"] + beat["frames"]):
            if n % a.shards == a.shard:
                draw(plan, i, (n - beat["start"]) / fps).save(f"{a.out}/{n:05d}.jpg", quality=92)


if __name__ == "__main__":
    main()
