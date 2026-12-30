from ..common import BLUE, DARK_WOOD, METAL, RED, WHITE, room

DESCRIPTION = "a barber shop with a big mirror"


def draw(p):
    room(p, (180, 214, 210), (196, 196, 204), (170, 170, 180))
    p.box(260, 420, 820, 900, DARK_WOOD, 30)
    p.box(290, 450, 790, 870, (206, 232, 244), 20, 7)
    p.line([(340, 640), (470, 500)], 16, WHITE)
    p.box(200, 920, 880, 970, DARK_WOOD, 10)
    for i, x in enumerate((260, 340, 700, 790)):
        p.box(x, 850 - i % 2 * 30, x + 46, 920, (RED, BLUE, METAL, RED)[i], 14, 7)
    p.box(40, 440, 130, 860, WHITE, 40)
    for y in range(470, 820, 110):
        p.line([(46, y + 60), (124, y)], 30, RED)
        p.line([(46, y + 105), (124, y + 45)], 22, BLUE)
