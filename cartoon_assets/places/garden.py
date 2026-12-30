from ..common import GREEN, RED, WHITE, WOOD, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "a flower garden with a wooden fence"


def draw(p):
    sky(p, (148, 210, 248), (112, 176, 84))
    cloud(p, 300, 280)
    cloud(p, 900, 430, 0.75)
    for x in range(-560, 1700, 120):
        p.poly([(x, 1180), (x, 920), (x + 35, 880), (x + 70, 920), (x + 70, 1180)], (222, 178, 122))
    p.line([(-600, 1000), (1700, 1000)], 22, WOOD)
    for i in range(34):
        x, y = -300 + (i * 271) % 1700, 1250 + (i * 113) % 520
        p.line([(x, y), (x, y - 46)], 8, (62, 128, 60))
        p.oval(x, y - 56, 24, 24, (RED, YELLOW, WHITE, (238, 120, 160))[i % 4], 6)
