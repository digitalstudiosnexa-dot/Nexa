from ..common import INK, PAPER, RED

DESCRIPTION = "a long bill in an envelope"



def draw(p, x, y):
    p.box(x - 56, y - 215, x + 56, y - 40, PAPER, 6, 8)
    for dy in (-185, -155, -125, -95):
        p.line([(x - 34, y + dy), (x + 34, y + dy)], 7, (130, 130, 140))
    p.oval(x + 20, y - 72, 22, 22, RED, 5)
    p.box(x - 78, y - 60, x + 78, y + 8, (222, 184, 128), 8)
    p.line([(x - 76, y - 58), (x, y - 20), (x + 76, y - 58)], 7)
