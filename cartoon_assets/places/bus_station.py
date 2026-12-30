from ..common import BLUE, DARK_WOOD, METAL, RED, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "a busy bus station"


def draw(p):
    sky(p, (142, 204, 244), (150, 146, 150))
    cloud(p, 860, 260)
    for x0, colour in ((-420, RED), (270, BLUE), (960, (78, 156, 84))):
        p.box(x0, 640, x0 + 620, 1150, colour, 60)
        for i in range(4):
            p.box(x0 + 40 + i * 140, 700, x0 + 150 + i * 140, 860, (176, 222, 248), 18, 7)
    p.box(-600, 400, 1700, 470, METAL, 8)
    for x in (100, 980):
        p.line([(x, 470), (x, 1180)], 20)
    p.box(420, 480, 660, 570, YELLOW, 16)
