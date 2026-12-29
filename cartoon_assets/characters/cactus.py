import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a prickly, rude cactus"
VOICE = ("Fenrir", "like a prickly, rude character")


def draw(p, x, floor, mouth_open, mood, t):
    green = (70, 140, 96)
    for side in (-1, 1):
        p.limb([(x, floor - 250), (x + side * 130, floor - 260), (x + side * 134, floor - 370 - side * 30)], 56, green)
    p.box(x - 92, floor - 450, x + 92, floor - 170, green, 90)
    for i in range(14):
        sx, sy = x - 70 + (i * 53) % 140, floor - 420 + (i * 71) % 230
        p.line([(sx, sy), (sx - 12, sy - 9)], 5, WHITE)
    face(p, x, floor - 330 + 4 * math.sin(t * 2), mouth_open, mood, 0.8)
    pot(p, x, floor, (196, 92, 60), (222, 118, 78))
