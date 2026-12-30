from ..common import WHITE, cloud, sky

OUTDOOR = True
DESCRIPTION = "high green mountains"


def draw(p):
    sky(p, (138, 196, 244), (130, 172, 84))
    cloud(p, 830, 260)
    for x, top, colour in ((-80, 520, (112, 138, 170)), (520, 380, (96, 122, 158)), (1120, 560, (112, 138, 170))):
        p.poly([(x - 430, 1180), (x, top), (x + 430, 1180)], colour)
        p.poly([(x - 105, top + 195), (x, top), (x + 105, top + 195), (x + 45, top + 160), (x, top + 215),
                (x - 50, top + 165)], WHITE, 7)
    p.oval(150, 1210, 620, 150, (112, 160, 82))
    p.box(-600, 1180, 1700, 2500, (130, 172, 84), 0, 0)
