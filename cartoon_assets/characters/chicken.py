import math

from ..common import INK, RED, WHITE, YELLOW
from ..critters import MOUTH, eyes

DESCRIPTION = "a gossiping chicken"
VOICE = ("Aoede", "like a gossiping, clucking chicken")


def draw(p, x, floor, mouth_open, mood, t):
    hy = floor - 270 + 8 * abs(math.sin(t * 4))
    for side in (-1, 1):
        p.limb([(x + side * 34, floor - 80), (x + side * 34, floor - 8)], 13, YELLOW)
        p.line([(x + side * 34 - 34, floor), (x + side * 34, floor - 10), (x + side * 34 + 20, floor)], 10, YELLOW)
    p.poly([(x + 60, floor - 170), (x + 180, floor - 250), (x + 160, floor - 110)], (232, 232, 224))
    p.oval(x, floor - 140, 118, 98, WHITE)
    p.oval(x + 32, floor - 138, 62, 44, (232, 232, 224), 8, -0.3)
    for dx, r in ((-34, 25), (2, 32), (38, 25)):
        p.oval(x - 30 + dx, hy - 72, r, r, RED)
    p.oval(x - 30, hy, 82, 82, WHITE)
    eyes(p, x - 40, hy - 14, mood, 30, 0.9)
    drop = 34 * mouth_open + (16 if mood == "shocked" else 0)
    p.poly([(x - 90, hy + 14), (x - 40, hy + 10), (x - 42, hy + 34)], YELLOW, 7)
    p.poly([(x - 82, hy + 34 + drop), (x - 40, hy + 34), (x - 44, hy + 50)], YELLOW, 7)
    p.oval(x - 46, hy + 68 + drop, 13, 22, RED, 6)
