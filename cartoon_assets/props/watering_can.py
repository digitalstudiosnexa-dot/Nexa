from ..common import INK, METAL

DESCRIPTION = "a watering can"



def draw(p, x, y):
    p.box(x - 66, y - 112, x + 46, y - 6, (88, 170, 180), 24)
    p.line([(x - 50, y - 112), (x - 10, y - 160), (x + 30, y - 112)], 15)
    p.line([(x + 40, y - 40), (x + 118, y - 118)], 30)
    p.line([(x + 40, y - 40), (x + 118, y - 118)], 13, (88, 170, 180))
    p.oval(x + 124, y - 126, 24, 15, METAL, 7, -0.8)
