from ..common import DARK_WOOD, WHITE

DESCRIPTION = "a small cup of coffee"



def draw(p, x, y):
    p.oval(x, y - 30, 80, 20, WHITE)
    p.poly([(x - 50, y - 115), (x + 50, y - 115), (x + 34, y - 36), (x - 34, y - 36)], WHITE)
    p.oval(x, y - 115, 50, 14, DARK_WOOD, 7)
    for dx in (-18, 20):
        p.line([(x + dx, y - 142), (x + dx + 14, y - 166), (x + dx, y - 190), (x + dx + 12, y - 212)], 7, WHITE)
