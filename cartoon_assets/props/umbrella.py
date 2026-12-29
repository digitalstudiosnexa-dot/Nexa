from ..common import BLUE, INK

DESCRIPTION = "an open umbrella"



def draw(p, x, y):
    p.line([(x, y + 6), (x, y - 200)], 14)
    p.poly([(x - 150, y - 195), (x - 118, y - 272), (x - 60, y - 318), (x, y - 334), (x + 60, y - 318),
            (x + 118, y - 272), (x + 150, y - 195), (x + 100, y - 218), (x + 50, y - 195), (x, y - 218),
            (x - 50, y - 195), (x - 100, y - 218)], BLUE)
    p.line([(x, y - 332), (x, y - 354)], 12)
