import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a big, wise false banana plant"
VOICE = ("Sadaltager", "like a deep, wise elder")


def draw(p, x, floor, mouth_open, mood, t):
    sway = 8 * math.sin(t * 1.5)
    for dx, dy, tilt in ((-112, -430, -0.55), (112, -440, 0.55), (-80, -520, -0.25), (85, -525, 0.25), (0, -560, 0.0)):
        p.line([(x, floor - 260), (x + dx + sway, floor + dy)], 16, (84, 130, 70))
        p.oval(x + dx + sway, floor + dy, 56, 160, (104, 176, 84), 8, tilt)
        p.line([(x + dx * 0.55 + sway, floor + dy + 110), (x + dx + sway, floor + dy - 100)], 7, (190, 210, 120))
    p.box(x - 74, floor - 330, x + 74, floor - 150, (168, 196, 108), 50)
    face(p, x, floor - 250, mouth_open, mood, 0.66)
    pot(p, x, floor, (121, 76, 52), (150, 96, 66))
