from ..common import INK, RED

DESCRIPTION = "a TV remote"



def draw(p, x, y):
    p.box(x - 36, y - 180, x + 36, y + 8, (80, 82, 96), 24)
    p.oval(x, y - 150, 13, 13, RED, 5)
    for row in range(3):
        for dx in (-15, 15):
            p.oval(x + dx, y - 108 + row * 32, 9, 9, (222, 224, 232), 4)
