from ..common import GREEN, INK, RED, WHITE, YELLOW, sky

OUTDOOR = True
DESCRIPTION = "a football stadium full of fans"


def draw(p):
    sky(p, (132, 198, 246), (92, 164, 80))
    p.box(-600, 560, 1700, 1090, (128, 128, 148), 0, 9)
    colours = (RED, YELLOW, WHITE, (80, 160, 230), (83, 171, 82))
    for row in range(5):
        for i in range(30):
            p.oval(-380 + i * 68 + (row % 2) * 34, 630 + row * 95, 25, 28, colours[(i * 3 + row) % 5], 6)
    p.box(-600, 1085, 1700, 1180, (60, 96, 170), 0, 9)
    for x in (-60, 1140):
        p.line([(x, 560), (x, 200)], 22)
        p.box(x - 90, 140, x + 90, 240, YELLOW, 16)
    p.line([(-600, 1560), (1700, 1560)], 14, WHITE)
