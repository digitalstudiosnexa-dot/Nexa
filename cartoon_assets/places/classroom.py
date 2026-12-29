from ..common import DARK_WOOD, WHITE, WOOD, room

DESCRIPTION = "a classroom with a blackboard"



def draw(p):
    room(p, (245, 226, 176), (172, 128, 90), (146, 106, 74))
    p.box(150, 380, 930, 830, DARK_WOOD, 16)
    p.box(180, 410, 900, 800, (52, 104, 86), 8, 6)
    for y, w in ((480, 420), (560, 300), (640, 500)):
        p.line([(240, y), (240 + w, y)], 9, (220, 236, 226))
    p.box(520, 800, 620, 822, WHITE, 6, 5)
    for x in (-60, 840):
        p.box(x, 1120, x + 300, 1160, WOOD, 10)
        p.line([(x + 40, 1160), (x + 40, 1250)], 20)
        p.line([(x + 260, 1160), (x + 260, 1250)], 20)
