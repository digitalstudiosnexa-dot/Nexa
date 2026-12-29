from ..common import INK, WHITE, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "a city street with buildings and a road"



def draw(p):
    sky(p, (142, 204, 244), (120, 118, 128))
    cloud(p, 800, 260)
    for x, top, colour in ((-300, 620, (224, 134, 108)), (20, 460, (244, 196, 112)), (340, 700, (122, 178, 170)),
                           (660, 520, (170, 146, 208)), (980, 660, (224, 134, 108))):
        p.box(x, top, x + 300, 1180, colour, 14)
        for wy in range(top + 60, 1060, 130):
            for wx in (x + 45, x + 175):
                p.box(wx, wy, wx + 80, wy + 74, (196, 230, 248), 8, 6)
    p.box(-600, 1180, 1700, 1250, (182, 180, 188), 0, 7)
    for x in range(-560, 1700, 260):
        p.box(x, 1600, x + 150, 1634, YELLOW, 8, 0)
