from ..common import INK, WHITE

DESCRIPTION = "a football"



def draw(p, x, y):
    p.oval(x, y - 78, 78, 78, WHITE)
    p.poly([(x, y - 108), (x + 29, y - 87), (x + 18, y - 53), (x - 18, y - 53), (x - 29, y - 87)], INK, 0)
    for a, b in (((0, -108), (0, -154)), ((29, -87), (72, -102)), ((18, -53), (44, -16)),
                 ((-18, -53), (-44, -16)), ((-29, -87), (-72, -102))):
        p.line([(x + a[0], y + a[1]), (x + b[0], y + b[1])], 8)
