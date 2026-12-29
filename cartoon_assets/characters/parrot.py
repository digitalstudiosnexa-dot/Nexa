import math

from ..common import BLUE, DARK_WOOD, GREEN, INK, RED, YELLOW
from ..critters import eyes

DESCRIPTION = "a parrot that repeats secrets"
VOICE = ("Laomedeia", "like a squawking parrot")


def draw(p, x, floor, mouth_open, mood, t):
    p.line([(x, floor), (x, floor - 190)], 34)
    p.line([(x, floor), (x, floor - 190)], 18, DARK_WOOD)
    p.limb([(x - 110, floor - 190), (x + 110, floor - 190)], 20, DARK_WOOD)
    p.poly([(x + 20, floor - 210), (x + 110, floor - 80), (x + 40, floor - 190)], BLUE)
    p.oval(x, floor - 285, 80, 112, GREEN)
    p.oval(x + 34, floor - 275, 42, 74, BLUE, 8, -0.25)
    hy = floor - 400 + 7 * math.sin(t * 3)
    p.poly([(x - 20, hy - 70), (x + 25, hy - 140), (x + 36, hy - 66)], RED)
    p.oval(x - 8, hy, 86, 84, RED)
    eyes(p, x - 22, hy - 14, mood, 30, 0.9)
    drop = 36 * mouth_open + (18 if mood == "shocked" else 0)
    p.poly([(x - 44, hy + 16), (x - 6, hy + 16), (x - 30, hy + 58 + drop)], (88, 70, 60), 7)
    p.poly([(x - 76, hy + 30), (x - 50, hy + 2), (x - 2, hy + 14), (x - 44, hy + 50)], YELLOW, 7)
