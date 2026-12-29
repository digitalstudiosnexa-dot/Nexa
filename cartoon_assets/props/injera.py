from ..common import BLUE, PAPER, RED

DESCRIPTION = "a plate of injera"



def draw(p, x, y):
    p.oval(x, y - 40, 108, 34, BLUE)
    p.oval(x, y - 56, 88, 28, (216, 194, 160), 7)
    p.oval(x, y - 62, 40, 14, RED, 5)
    for dx, dy in ((-58, -56), (-34, -44), (52, -52), (30, -70), (-20, -72)):
        p.oval(x + dx, y + dy, 5, 4, (158, 130, 100), 0)
