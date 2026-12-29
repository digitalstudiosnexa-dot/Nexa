from ..common import BLUE, INK

DESCRIPTION = "a mobile phone"



def draw(p, x, y):
    p.box(x - 48, y - 170, x + 48, y + 6, INK, 20)
    p.box(x - 36, y - 154, x + 36, y - 18, BLUE, 8, 0)
    p.oval(x, y - 6, 9, 9, (90, 90, 104), 0)
