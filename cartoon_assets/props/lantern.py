from ..common import INK, METAL, YELLOW

DESCRIPTION = "a lit lantern"



def draw(p, x, y):
    p.line([(x - 34, y - 140), (x, y - 190), (x + 34, y - 140)], 11)
    p.box(x - 52, y - 150, x + 52, y - 122, METAL, 10)
    p.box(x - 42, y - 122, x + 42, y - 32, (255, 228, 140), 20)
    p.poly([(x, y - 104), (x + 17, y - 66), (x, y - 50), (x - 17, y - 66)], (244, 140, 50), 5)
    p.box(x - 56, y - 32, x + 56, y + 2, METAL, 10)
