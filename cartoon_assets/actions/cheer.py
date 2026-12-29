import math

DESCRIPTION = "raises both arms in victory"
MOOD = "laugh"

def arms(sx, sy, side, inward, t):
    return [(sx, sy), (sx + side * 115, sy - 45), (sx + side * 135, sy - 205 + 14 * math.sin(t * 14))]


def bob(t):
    return 30 * abs(math.sin(t * 7))
