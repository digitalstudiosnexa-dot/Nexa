from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a doctor with surprising advice"
VOICE = ("Erinome", "like a calm, serious doctor")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.box(x - 146, hy - 164, x + 146, hy - 82, (47, 31, 38), 56)

    neck, hy = human(p, x, floor, mouth_open, mood, t, (176, 122, 86), WHITE, (90, 110, 150), 1.0, False, hair)
    p.line([(x, neck + 6), (x, floor - 170)], 8)
    p.line([(x - 48, neck + 8), (x - 40, neck + 120), (x, neck + 150), (x + 40, neck + 120), (x + 48, neck + 8)], 11, (70, 76, 90))
    p.oval(x, neck + 160, 22, 22, (178, 190, 205))
