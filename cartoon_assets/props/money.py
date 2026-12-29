from ..common import GREEN, PAPER, YELLOW

DESCRIPTION = "a bundle of banknotes"



def draw(p, x, y):
    for i in (2, 1, 0):
        p.box(x - 78 + i * 12, y - 100 - i * 16, x + 66 + i * 12, y - 26 - i * 16, (116, 188, 120), 8, 7)
    p.oval(x - 6, y - 63, 24, 24, PAPER, 6)
    p.box(x - 58, y - 100, x - 34, y - 26, YELLOW, 4, 5)
