from ..common import DARK_WOOD, PAPER, WHITE, WOOD, YELLOW, room

DESCRIPTION = "a cafe with hanging lamps and a counter"



def draw(p):
    room(p, (190, 112, 88), (108, 82, 72), (92, 68, 60))
    for x in (200, 540, 880):
        p.line([(x, -600), (x, 400)], 8)
        p.poly([(x - 80, 480), (x + 80, 480), (x + 36, 395), (x - 36, 395)], (60, 130, 120))
        p.oval(x, 495, 30, 24, YELLOW, 6)
    p.box(330, 580, 750, 830, (56, 60, 66), 16)
    for y, w in ((650, 300), (710, 240), (770, 280)):
        p.line([(390, y), (390 + w, y)], 9, PAPER)
    p.box(-600, 1020, 1700, 1250, DARK_WOOD, 0)
    p.box(-600, 990, 1700, 1040, WOOD, 12)
    for x in (80, 180, 900, 1000):
        p.box(x, 920, x + 66, 990, WHITE, 16)
