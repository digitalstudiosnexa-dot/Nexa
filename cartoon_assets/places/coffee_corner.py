from ..common import GREEN, INK, WHITE, WOOD, room

DESCRIPTION = "a home coffee corner with a jebena on a low table and grass on the floor"



def draw(p):
    room(p, (236, 205, 160), (163, 110, 78), (138, 90, 62))
    p.box(-600, 930, 1700, 990, (190, 70, 62), 0, 7)
    for x in range(-560, 1700, 90):
        p.poly([(x, 990), (x + 45, 1040), (x + 90, 990)], (250, 200, 61), 6)
    p.box(300, 470, 780, 500, WOOD, 10)
    p.oval(540, 415, 55, 58, INK)
    p.line([(540, 362), (540, 300)], 24)
    p.line([(585, 402), (642, 352)], 16)
    for x in (370, 440, 650, 720):
        p.oval(x, 440, 30, 28, WHITE, 7)
    for i in range(60):
        x, y = -300 + (i * 311) % 1700, 1300 + (i * 97) % 500
        p.line([(x, y), (x + 34, y - 12)], 6, GREEN)
