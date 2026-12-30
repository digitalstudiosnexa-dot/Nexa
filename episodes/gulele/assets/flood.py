"""Gulele in the storm: hills, eucalyptus, thatched houses, the river in flood, rain and splashes."""
import math

from ..kit import INK, mix

WATER, FOAM, BANK = (140, 104, 74), (222, 204, 170), (108, 88, 64)


def _gum(p, x, base, h, t):
    sway = 14 * math.sin(t * 1.7 + x)
    p.line([(x, base), (x + sway, base - h)], 20, (100, 84, 76))
    for i in range(6):
        u = i / 6
        p.oval(x + sway * (1 - u) + (34 if i % 2 else -34), base - h + u * h * 0.6, 58 - i * 2, 82,
               (58, 104, 90), 7, 0.3 if i % 2 else -0.3)


def _tukul(p, x, base, k=1.0):
    p.box(x - 120 * k, base - 140 * k, x + 120 * k, base, (170, 128, 92), 12)
    p.box(x - 32 * k, base - 96 * k, x + 32 * k, base, (76, 52, 44), 10)
    p.poly([(x - 168 * k, base - 128 * k), (x, base - 300 * k), (x + 168 * k, base - 128 * k)], (188, 150, 86))
    p.line([(x, base - 300 * k), (x, base - 340 * k)], 12)
    for dx in (-90, -30, 30, 90):
        p.line([(x, base - 270 * k), (x + dx * k, base - 144 * k)], 6, (148, 112, 66))


def sky(p, t, flash=0.0, clear=0.0):
    """clear: 0 the storm, 1 the sky after it."""
    top = mix((70, 84, 122), (146, 176, 206), clear)
    if flash > 0.5:
        top = (214, 222, 246)
    p.box(-900, -700, 2000, 1000, top, 0, 0)
    for i in range(7):
        x = -420 + (i * 377 + t * 26) % 2100
        y = 190 + (i * 131) % 330
        for dx, dy, r in ((-90, 10, 70), (0, -35, 104), (100, 6, 78)):
            p.oval(x + dx, y + dy, r, r * 0.66, mix((96, 108, 140), (226, 232, 240), clear), 0)


def land(p, t):
    p.oval(120, 1010, 620, 250, (74, 112, 96))
    p.oval(980, 1030, 640, 300, (90, 128, 98))
    p.box(-900, 960, 2000, 2500, (112, 138, 90), 0, 0)
    for x, h in ((-120, 380), (40, 300), (890, 420), (1060, 320), (1240, 390)):
        _gum(p, x, 985, h, t)
    _tukul(p, 300, 1020, 0.72)
    _tukul(p, 660, 995, 0.6)


def house(p, x, base, door_open=True):
    """Tebeje's house from outside, its door left open."""
    p.box(x - 230, base - 440, x + 230, base, (176, 132, 96), 12)
    p.box(x - 80, base - 300, x + 80, base, (48, 34, 34), 8)
    if door_open:
        p.poly([(x + 80, base - 300), (x + 176, base - 326), (x + 176, base + 30), (x + 80, base)], (150, 98, 62))
        p.oval(x + 150, base - 140, 11, 11, (60, 50, 50), 4)
    p.poly([(x - 300, base - 410), (x, base - 700), (x + 300, base - 410)], (186, 146, 84))
    for dx in (-190, -96, 0, 96, 190):
        p.line([(x, base - 660), (x + dx, base - 424)], 8, (146, 108, 64))


def _wave(x, y, t, amp, speed):
    return y + amp * math.sin(x / 92.0 + t * speed)


def river(p, t, top, bottom, amp=20, speed=4.0, colour=WATER):
    """The flood between top and bottom (world y)."""
    pts = [(x, _wave(x, top, t, amp, speed)) for x in range(-900, 2001, 46)]
    p.poly(pts + [(2000, bottom), (-900, bottom)], colour, 0)
    p.line(pts, 11)
    for i in range(34):
        x = -800 + (i * 331 + t * (210 + (i % 3) * 70)) % 2700
        y = top + 50 + (i * 83) % max(60, int(bottom - top - 90))
        p.line([(x, y), (x + 46, y - 14), (x + 100, y)], 9, FOAM if i % 3 == 0 else mix(colour, INK, 0.25))
    bx = -500 + (t * 250) % 2100                             # a branch swept along
    by = top + 90 + 14 * math.sin(t * 3)
    p.line([(bx, by), (bx + 180, by - 24)], 22, (100, 70, 48))
    p.line([(bx + 70, by - 9), (bx + 96, by - 68)], 13, (100, 70, 48))


def bank(p, top):
    pts = [(-900, top + 40), (-300, top + 6), (240, top + 30), (700, top - 6), (1200, top + 26), (2000, top)]
    p.poly(pts + [(2000, 2600), (-900, 2600)], BANK, 11)
    for i in range(26):
        x, y = -500 + (i * 397) % 2100, top + 90 + (i * 157) % 520
        p.oval(x, y, 24 + i % 3 * 8, 12, mix(BANK, INK, 0.22), 0)
        if i % 4 == 0:
            for d in (-18, 0, 18):
                p.line([(x + 50, y + 8), (x + 50 + d, y - 34)], 8, (92, 130, 76))


def splash(p, x, y, age, size=1.0):
    """age: seconds since something hit the water."""
    if not 0 <= age < 0.9:
        return
    u = age / 0.9
    ring = mix(FOAM, WATER, u)
    p.line([(x + math.cos(a / 20 * math.tau) * (70 + 190 * u) * size,
             y + math.sin(a / 20 * math.tau) * (18 + 40 * u) * size) for a in range(21)], 12, ring)
    for i in range(15):
        vx = (i - 7) * 62 * size
        vy = -(520 + (i * 137) % 340) * size
        px, py = x + vx * age, y + vy * age + 1250 * age * age
        if py < y + 30:
            p.oval(px, py, 13 * size * (1 - u * 0.5), 20 * size * (1 - u * 0.5), (206, 222, 236), 5)


def rain(p, t, heavy=1.0):
    for i in range(int(130 * heavy)):
        x = -520 + (i * 167) % 2300
        y = -500 + (i * 263 + t * 1900) % 2600
        p.line([(x, y), (x - 20, y + 74)], 6, (186, 208, 244))
