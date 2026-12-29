from ..common import BLUE, INK, METAL, WHITE, WOOD, room, window

DESCRIPTION = "an office with a desk, a computer and a wall clock"



def draw(p):
    room(p, (202, 216, 228), (120, 128, 148), (102, 110, 128))
    window(p, 90, 420, 470, 800)
    p.oval(780, 520, 90, 90, WHITE)
    p.line([(780, 520), (780, 460)], 11)
    p.line([(780, 520), (825, 535)], 11)
    p.box(640, 960, 940, 1140, INK, 14)
    p.box(660, 980, 920, 1118, BLUE, 8, 0)
    p.line([(790, 1140), (790, 1180)], 24)
    p.box(580, 1180, 1100, 1215, WOOD, 10)
    p.box(40, 900, 220, 1250, METAL, 12)
    for y in (990, 1080, 1170):
        p.line([(100, y), (160, y)], 12)
