from ..common import PAPER, RED, YELLOW

DESCRIPTION = "a thick book"



def draw(p, x, y):
    p.box(x - 66, y - 165, x + 66, y - 6, RED, 12)
    p.box(x - 66, y - 28, x + 66, y - 6, PAPER, 6, 6)
    p.box(x - 40, y - 132, x + 40, y - 96, YELLOW, 8, 6)
