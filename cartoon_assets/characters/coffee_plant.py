import math

from ..common import GREEN, INK, RED, WHITE, YELLOW
from ..folks import face, pot

DESCRIPTION = "a coffee plant full of energy"
VOICE = ("Sulafat", "like a very fast, energetic character")


def draw(p, x, floor, mouth_open, mood, t):
    jit = 4 * math.sin(t * 34)
    p.line([(x, floor - 180), (x + jit, floor - 500)], 20, (121, 76, 52))
    for i, (dx, dy) in enumerate(((-105, -270), (105, -280), (-118, -385), (118, -390), (-70, -480), (72, -488), (0, -530))):
        p.oval(x + dx + jit, floor + dy, 78, 42, (54, 140, 80), 8, 0.5 if dx < 0 else -0.5)
    for dx, dy in ((-60, -300), (-30, -318), (68, -430), (95, -340), (-95, -445)):
        p.oval(x + dx + jit, floor + dy, 20, 20, RED, 6)
    p.oval(x + jit, floor - 370, 96, 88, (104, 176, 84))
    face(p, x + jit, floor - 372, mouth_open, mood, 0.68)
    pot(p, x, floor, (90, 150, 140), (116, 176, 166))
