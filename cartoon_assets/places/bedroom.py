from ..common import BLUE, DARK_WOOD, PAPER, RED, YELLOW, room, window

DESCRIPTION = "a bedroom with a bed, a lamp and a picture"



def draw(p):
    room(p, (184, 170, 220), (146, 104, 82), (122, 84, 66))
    window(p, 120, 440, 420, 760, (70, 90, 150))
    p.box(660, 500, 920, 700, PAPER, 14)
    p.poly([(680, 680), (750, 570), (800, 640), (840, 600), (900, 680)], (96, 160, 110), 6)
    p.box(-200, 1000, 1280, 1250, DARK_WOOD, 30)
    p.box(-160, 1090, 1240, 1250, RED, 40)
    p.box(-120, 1030, 200, 1130, PAPER, 46)
    p.line([(1000, 1000), (1000, 860)], 16)
    p.poly([(940, 860), (1060, 860), (1030, 770), (970, 770)], YELLOW)
