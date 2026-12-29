from ..common import INK, WHITE
from ..critters import eyes, mouth, sitting

DESCRIPTION = "a woolly sheep"
VOICE = ("Umbriel", "like a gentle, slow sheep")


def draw(p, x, floor, mouth_open, mood, t):
    wool, skin = (244, 240, 228), (92, 76, 76)
    hx, hy = sitting(p, x, floor, wool, wool, t, tail=False)
    for dx, dy in ((-95, -175), (-105, -90), (100, -170), (108, -85), (0, -225)):
        p.oval(x + dx, floor + dy, 52, 48, wool)
    for side in (-1, 1):
        p.oval(hx + side * 112, hy - 5, 52, 24, skin, 9, side * 0.4)
    p.oval(hx, hy + 8, 84, 102, (214, 186, 170))
    for dx, dy in ((-62, -82), (0, -105), (62, -82)):
        p.oval(hx + dx, hy + dy, 52, 44, wool)
    eyes(p, hx - 6, hy - 14, mood, 34)
    p.line([(hx - 26, hy + 30), (hx - 12, hy + 44), (hx + 2, hy + 30)], 9)
    mouth(p, hx - 12, hy + 68, mouth_open, mood, 24)
