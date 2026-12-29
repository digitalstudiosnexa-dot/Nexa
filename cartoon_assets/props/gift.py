from ..common import BLUE, RED, YELLOW

DESCRIPTION = "a wrapped gift box"



def draw(p, x, y):
    p.box(x - 70, y - 112, x + 70, y - 4, RED, 12)
    p.box(x - 80, y - 140, x + 80, y - 104, RED, 10)
    p.box(x - 14, y - 140, x + 14, y - 4, YELLOW, 2, 6)
    for side in (-1, 1):
        p.oval(x + side * 32, y - 160, 32, 18, YELLOW, 7, side * 0.5)
