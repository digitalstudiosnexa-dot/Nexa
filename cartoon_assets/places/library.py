from ..common import BLUE, DARK_WOOD, GREEN, PAPER, RED, WOOD, YELLOW, room

DESCRIPTION = "a quiet library"


def draw(p):
    room(p, (206, 180, 150), (126, 92, 70), (106, 76, 58))
    colours = (RED, BLUE, GREEN, YELLOW, PAPER)
    for x0 in (-260, 330, 920):
        p.box(x0, 380, x0 + 480, 1250, DARK_WOOD, 10)
        for row in range(4):
            y = 580 + row * 200
            x, i = x0 + 25, row
            while x < x0 + 420:
                width = 34 + (i * 17) % 34
                p.box(x, y - 120 - (i * 23) % 40, x + width, y, colours[i % 5], 6, 6)
                x, i = x + width + 6, i + 1
            p.box(x0, y, x0 + 480, y + 24, WOOD, 4, 7)
