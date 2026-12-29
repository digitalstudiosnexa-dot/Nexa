from ..common import YELLOW

DESCRIPTION = "a large key"



def draw(p, x, y):
    p.oval(x, y - 150, 46, 46, YELLOW)
    p.oval(x, y - 150, 17, 17, (255, 255, 255), 7)
    p.line([(x, y - 104), (x, y - 4)], 34)
    p.line([(x, y - 104), (x, y - 4)], 16, YELLOW)
    for dy in (-12, -46):
        p.box(x + 6, y + dy - 10, x + 48, y + dy + 10, YELLOW, 4, 7)
