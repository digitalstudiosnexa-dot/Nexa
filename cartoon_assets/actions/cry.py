import math

DESCRIPTION = "bursts into tears"
FRONT = True
MOOD = "sad"

def arms(sx, sy, side, inward, t):
    return [(sx, sy), (sx + side * 95, sy + 70), (sx + side * 40, sy - 40)]


def extra(p, x, y, t):
    for side in (-1, 1):
        for i in range(3):
            fall = (t * 1.6 + i / 3) % 1
            p.oval(x + side * (78 + fall * 40), y + 10 + fall * 180, 11, 17, (110, 196, 255), 5)
