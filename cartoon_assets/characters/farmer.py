from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a hard-working farmer"
VOICE = ("Alnilam", "like a loud, hearty farmer")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.oval(x, hy - 112, 200, 34, (214, 178, 96))
        p.box(x - 102, hy - 200, x + 102, hy - 112, (214, 178, 96), 46)

    human(p, x, floor, mouth_open, mood, t, (132, 88, 62), (96, 140, 84), (130, 100, 76), 1.0, False, hair)
    p.line([(x + 130, floor - 235), (x + 138, floor)], 16, (121, 76, 52))
