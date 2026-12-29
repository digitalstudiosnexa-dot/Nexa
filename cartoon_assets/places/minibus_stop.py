from ..common import BLUE, INK, METAL, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "a taxi stop with a blue and white minibus"



def draw(p):
    sky(p, (142, 204, 244), (150, 146, 150))
    cloud(p, 240, 350)
    cloud(p, 900, 500, 0.8)
    p.box(230, 480, 900, 1130, BLUE, 90)
    p.box(230, 480, 900, 800, WHITE, 90)
    for x in (280, 435, 590, 745):
        p.box(x, 540, x + 125, 740, (176, 222, 248), 18, 7)
    p.line([(235, 880), (895, 880)], 16, WHITE)
    for x in (370, 760):
        p.oval(x, 1135, 80, 80, INK)
        p.oval(x, 1135, 32, 32, METAL, 0)
    p.line([(60, 1180), (60, 700)], 20)
    p.box(0, 640, 140, 740, YELLOW, 16)
