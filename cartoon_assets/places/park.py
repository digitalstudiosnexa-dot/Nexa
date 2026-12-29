from ..common import WHITE

OUTDOOR = True
DESCRIPTION = "a green park under a blue sky"


def draw(p):
    p.box(-600, -600, 1700, 1150, (116, 195, 244), 0, 0)
    for x, y in ((170, 430), (820, 300), (1120, 640)):
        for dx, dy, r in ((-90, 10, 70), (0, -35, 100), (95, 5, 75)):
            p.oval(x + dx, y + dy, r, r * 0.75, WHITE, 0)
    p.oval(140, 1270, 620, 290, (133, 190, 96))
    p.oval(980, 1280, 640, 250, (148, 204, 102))
    p.box(-600, 1210, 1700, 2500, (107, 172, 79), 0, 0)
    for i in range(40):
        x, y = -400 + (i * 397) % 1900, 1260 + (i * 173) % 640
        p.line([(x, y), (x + 12, y - 26), (x + 22, y)], 7, (73, 134, 58))
