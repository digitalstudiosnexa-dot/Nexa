from ..common import GREEN, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "the shore of a calm blue lake"


def draw(p):
    sky(p, (146, 208, 246), (106, 166, 196), 960)
    cloud(p, 250, 320)
    p.oval(960, 960, 420, 190, (108, 158, 112))
    p.box(-600, 960, 1700, 1180, (90, 164, 206), 0, 9)
    for i in range(14):
        x, y = -250 + (i * 331) % 1600, 990 + (i * 47) % 160
        p.line([(x, y), (x + 80, y)], 8, (190, 228, 246))
    p.box(-600, 1180, 1700, 2500, (222, 198, 140), 0, 9)
    p.poly([(520, 1080), (760, 1080), (720, 1140), (560, 1140)], (170, 112, 70))
    p.line([(640, 1080), (640, 930)], 10)
    p.poly([(646, 935), (740, 1050), (646, 1050)], WHITE)
