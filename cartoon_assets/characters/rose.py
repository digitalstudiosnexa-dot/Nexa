import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a dramatic, romantic rose"
VOICE = ("Vindemiatrix", "like a dramatic, romantic character")


def draw(p, x, floor, mouth_open, mood, t):
    sway = 10 * math.sin(t * 2)
    cy = floor - 420
    p.line([(x, floor - 180), (x + sway, cy)], 26, (60, 130, 66))
    for side in (-1, 1):
        p.oval(x + side * 68, floor - 260, 62, 26, GREEN, 8, -side * 0.45)
        p.line([(x + side * 6, floor - 310), (x + side * 40, floor - 330)], 9, (60, 130, 66))
    for dx, dy, r in ((-90, -20, 70), (90, -20, 70), (-55, -85, 72), (55, -85, 72), (-55, 60, 70), (55, 60, 70)):
        p.oval(x + sway + dx, cy + dy, r, r, (214, 62, 88))
    p.oval(x + sway, cy - 4, 100, 96, (236, 92, 112))
    face(p, x + sway, cy - 8, mouth_open, mood, 0.72)
    pot(p, x, floor, (126, 87, 194), (152, 114, 214))
