from ..common import PAPER, WOOD, YELLOW, room, window

DESCRIPTION = "a dark room lit by one candle during a power cut"



def draw(p):
    room(p, (74, 66, 92), (66, 50, 56), (54, 40, 46))
    window(p, 120, 440, 420, 760, (30, 34, 70))
    p.oval(640, 560, 210, 210, (112, 92, 96), 0)
    p.oval(640, 560, 120, 120, (156, 122, 96), 0)
    p.box(540, 690, 740, 725, WOOD, 10)
    p.box(616, 590, 664, 690, PAPER, 10, 7)
    p.poly([(640, 505), (666, 558), (640, 586), (614, 558)], YELLOW, 6)
