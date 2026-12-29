from ..common import INK

DESCRIPTION = "a big round loaf of bread"



def draw(p, x, y):
    p.oval(x, y - 62, 98, 62, (206, 140, 68))
    p.oval(x, y - 76, 68, 30, (232, 172, 92), 0)
    for dx in (-44, 0, 44):
        p.line([(x + dx - 12, y - 92), (x + dx + 12, y - 62)], 8, (150, 92, 44))
