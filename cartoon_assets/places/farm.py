from ..common import DARK_WOOD, GREEN, WHITE, WOOD, cloud, sky

OUTDOOR = True
DESCRIPTION = "a countryside farm with a round thatched house"



def draw(p):
    sky(p, (135, 200, 245), (132, 176, 76))
    cloud(p, 820, 300)
    p.oval(100, 1190, 640, 250, (112, 162, 92))
    p.box(-600, 1180, 1700, 2500, (132, 176, 76), 0, 0)
    p.box(360, 700, 720, 1180, (214, 170, 120), 20)
    p.box(500, 960, 600, 1180, DARK_WOOD, 14)
    p.poly([(290, 730), (540, 420), (790, 730)], (196, 154, 76))
    for x in (390, 480, 600, 690):
        p.line([(540, 440), (x, 715)], 6, (156, 118, 56))
    for x in range(-300, 500, 110):
        p.line([(x, 1180), (x, 1060)], 22)
        p.line([(x, 1180), (x, 1060)], 10, WOOD)
    p.line([(-320, 1100), (500, 1100)], 14)
