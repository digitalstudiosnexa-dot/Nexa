import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a relaxed aloe who gives free advice"
VOICE = ("Despina", "like a relaxed, soothing character")


def draw(p, x, floor, mouth_open, mood, t):
    green = (110, 170, 130)
    for dx, top in ((-165, -360), (165, -370), (-105, -470), (108, -478), (0, -530)):
        p.poly([(x + dx * 0.25 - 42, floor - 170), (x + dx + 8 * math.sin(t * 1.3), floor + top),
                (x + dx * 0.25 + 42, floor - 170)], green)
    p.oval(x, floor - 255, 100, 92, (136, 192, 150))
    face(p, x, floor - 258, mouth_open, mood, 0.7)
    pot(p, x, floor, (214, 106, 62), (233, 127, 76))
