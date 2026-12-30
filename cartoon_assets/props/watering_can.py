from ..common import INK, METAL

DESCRIPTION = "a watering can"



def draw(p, x, y):
    d = -1 if x < 540 else 1                                  # spout away from the face
    p.box(min(x - d * 66, x + d * 46), y - 112, max(x - d * 66, x + d * 46), y - 6, (88, 170, 180), 24)
    p.line([(x - d * 50, y - 112), (x - d * 10, y - 160), (x + d * 30, y - 112)], 15)
    p.line([(x + d * 40, y - 40), (x + d * 112, y - 112)], 30)
    p.line([(x + d * 40, y - 40), (x + d * 112, y - 112)], 13, (88, 170, 180))
    p.oval(x + d * 118, y - 120, 24, 15, METAL, 7, -d * 0.8)
