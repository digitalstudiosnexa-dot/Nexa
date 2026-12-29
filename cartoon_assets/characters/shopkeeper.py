from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a shopkeeper who never gives credit"
VOICE = ("Iapetus", "like a careful shopkeeper")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.box(x - 120, hy - 170, x + 120, hy - 108, (58, 96, 80), 40)
        p.line([(x - 68, hy + 46), (x - 10, hy + 34), (x + 48, hy + 46)], 18, (38, 28, 30))

    neck, hy = human(p, x, floor, mouth_open, mood, t, (156, 104, 72), (214, 92, 72), (70, 70, 86), 1.0, False, hair)
    p.box(x - 70, neck + 110, x + 70, floor - 110, (90, 150, 140), 20)
