import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a very cheerful sunflower"
VOICE = ("Autonoe", "like a bubbly, cheerful character")


def draw(p, x, floor, mouth_open, mood, t):
    sway = 14 * math.sin(t * 2.2)
    cy = floor - 420
    p.line([(x, floor - 180), (x + sway, cy)], 30, (60, 130, 66))
    for side in (-1, 1):
        p.oval(x + side * 70, floor - 250, 66, 28, GREEN, 8, -side * 0.5)
    for i in range(14):
        a = i * math.tau / 14
        p.oval(x + sway + 132 * math.cos(a), cy + 132 * math.sin(a), 56, 27, YELLOW, 7, a)
    p.oval(x + sway, cy, 108, 108, (150, 100, 60))
    face(p, x + sway, cy - 4, mouth_open, mood, 0.78)
    pot(p, x, floor, (80, 140, 214), (112, 170, 232))
