from ..common import INK, PAPER, RED, WHITE, YELLOW
from ..folks import human

DESCRIPTION = "a little boy full of questions"
VOICE = ("Zubenelgenubi", "like a curious little boy")


def draw(p, x, floor, mouth_open, mood, t):
    def hair(p, x, hy, k):
        p.box(x - 92 * k, hy - 180 * k, x + 92 * k, hy - 108 * k, (38, 28, 30), 36 * k)

    human(p, x, floor, mouth_open, mood, t, (164, 110, 78), YELLOW, (70, 106, 180), 0.68, False, hair)
