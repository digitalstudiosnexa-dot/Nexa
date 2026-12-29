from ..common import BLUE, GREEN, PAPER, RED, WOOD, YELLOW, room

DESCRIPTION = "a small neighbourhood shop with full shelves"



def draw(p):
    room(p, (232, 212, 172), (140, 112, 92), (120, 94, 78))
    colours = (RED, BLUE, GREEN, YELLOW, PAPER)
    for row, y in enumerate((520, 700, 880)):
        p.box(-300, y, 1380, y + 30, WOOD, 6)
        for i, x in enumerate(range(-280, 1340, 105)):
            p.box(x, y - 100 - (i + row) % 3 * 14, x + 70, y, colours[(i + row * 2) % 5], 14, 7)
    p.box(-600, 1080, 1700, 1250, (96, 156, 150), 0)
    p.box(-600, 1050, 1700, 1100, WOOD, 10)
