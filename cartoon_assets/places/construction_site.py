from ..common import INK, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "a building site with a crane"


def draw(p):
    sky(p, (156, 206, 240), (196, 160, 118))
    cloud(p, 260, 250)
    for x in (640, 790, 940):
        p.line([(x, 1180), (x, 620)], 24, (150, 150, 160))
    for y in (620, 800, 990):
        p.box(610, y, 970, y + 40, (190, 190, 196), 6)
    p.line([(150, 1180), (150, 260)], 44)
    p.line([(150, 1180), (150, 260)], 26, YELLOW)
    p.line([(20, 300), (720, 300)], 40)
    p.line([(20, 300), (720, 300)], 22, YELLOW)
    p.line([(560, 300), (560, 470)], 8)
    p.box(490, 470, 630, 540, (200, 96, 70), 8)
    for x in (-200, -90, 20):
        p.box(x, 1120, x + 105, 1180, (200, 96, 70), 6)
