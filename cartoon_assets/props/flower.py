from ..common import GREEN, RED, YELLOW

DESCRIPTION = "a flower"



def draw(p, x, y):
    p.line([(x, y + 4), (x + 4, y - 130)], 24)
    p.line([(x, y + 4), (x + 4, y - 130)], 10, GREEN)
    p.oval(x + 30, y - 60, 30, 14, GREEN, 6, -0.6)
    for dx, dy in ((0, -44), (42, -14), (26, 36), (-26, 36), (-42, -14)):
        p.oval(x + 4 + dx, y - 150 + dy, 32, 32, RED, 7)
    p.oval(x + 4, y - 150, 24, 24, YELLOW, 7)
