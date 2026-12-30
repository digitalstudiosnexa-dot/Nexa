from ..common import GREEN, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "the shore of a calm blue lake"


def draw(p):
    sky(p, (146, 208, 246), (106, 166, 196), 760)
    cloud(p, 250, 320)
    p.oval(960, 760, 420, 190, (108, 158, 112))
    p.box(-600, 760, 1700, 1180, (90, 164, 206), 0, 9)
    for i in range(18):
        x, y = -250 + (i * 331) % 1600, 800 + (i * 47) % 340
        p.line([(x, y), (x + 80, y)], 8, (190, 228, 246))
    p.box(-600, 1180, 1700, 2500, (222, 198, 140), 0, 9)
    p.poly([(440, 780), (680, 780), (640, 840), (480, 840)], (170, 112, 70))     # boat above the heads
    p.line([(560, 780), (560, 610)], 10)
    p.poly([(566, 615), (670, 750), (566, 750)], WHITE)
