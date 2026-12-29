from ..common import BLUE, INK, METAL

DESCRIPTION = "an open laptop"



def draw(p, x, y):
    p.box(x - 84, y - 158, x + 84, y - 46, INK, 12)
    p.box(x - 70, y - 146, x + 70, y - 58, BLUE, 6, 0)
    p.poly([(x - 84, y - 46), (x + 84, y - 46), (x + 108, y - 8), (x - 108, y - 8)], METAL)
