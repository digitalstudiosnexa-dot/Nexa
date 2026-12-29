from ..common import BLUE

DESCRIPTION = "the plant cries"

def extra(p, x, base, t, size):
    for side in (-1, 1):
        for i in range(3):
            fall = (t * 1.5 + i / 3) % 1
            p.oval(x + side * (64 + fall * 50) * size, base - (70 - fall * 130) * size, 11, 17, (110, 196, 255), 5)
