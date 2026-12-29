import math

from ..common import INK
from ..critters import eyes, mouth

DESCRIPTION = "a very slow, wise tortoise"
VOICE = ("Enceladus", "like a very slow, wise old tortoise")


def draw(p, x, floor, mouth_open, mood, t):
    skin, shell = (148, 184, 96), (112, 128, 70)
    for dx in (-80, 95):
        p.limb([(x + dx, floor - 70), (x + dx - 8, floor - 14)], 46, skin)
    p.poly([(x - 100, floor - 55), (x - 75, floor - 190), (x + 20, floor - 248), (x + 115, floor - 190),
            (x + 148, floor - 55)], shell)
    for dx, dy in ((20, -180), (-40, -115), (75, -115)):
        p.oval(x + dx, floor + dy, 38, 32, (150, 164, 92), 7)
    hy = floor - 235 + 3 * math.sin(t * 1.4)
    p.limb([(x - 80, floor - 80), (x - 112, hy + 30)], 56, skin)
    p.oval(x - 118, hy, 76, 70, skin)
    eyes(p, x - 130, hy - 20, mood, 27, 0.85)
    mouth(p, x - 132, hy + 30, mouth_open, mood, 22)
