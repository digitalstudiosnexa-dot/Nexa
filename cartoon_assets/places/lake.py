from ..common import GREEN, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "the shore of a calm blue lake"


def draw(p):
    sky(p, (146, 208, 246), (106, 166, 196), 640)
    cloud(p, 250, 280)
    p.oval(960, 640, 420, 150, (108, 158, 112))
    p.box(-600, 640, 1700, 1180, (90, 164, 206), 0, 9)
    for i in range(22):
        x, y = -250 + (i * 331) % 1600, 680 + (i * 47) % 460
        p.line([(x, y), (x + 80, y)], 8, (190, 228, 246))
    p.box(-600, 1180, 1700, 2500, (222, 198, 140), 0, 9)
    p.poly([(410, 655), (610, 655), (575, 708), (445, 708)], (170, 112, 70))     # boat between the heads
    p.line([(495, 655), (495, 500)], 10)
    p.poly([(501, 505), (594, 630), (501, 630)], WHITE)
