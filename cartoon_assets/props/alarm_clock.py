from ..common import INK, METAL, RED, WHITE

DESCRIPTION = "a ringing alarm clock"



def draw(p, x, y):
    for side in (-1, 1):
        p.oval(x + side * 50, y - 152, 30, 24, METAL, 8, side * 0.6)
    p.oval(x, y - 80, 76, 76, RED)
    p.oval(x, y - 80, 56, 56, WHITE, 6)
    p.line([(x, y - 80), (x, y - 120)], 9)
    p.line([(x, y - 80), (x + 28, y - 66)], 9)
    for side in (-1, 1):
        p.line([(x + side * 96, y - 150), (x + side * 122, y - 172)], 9)
