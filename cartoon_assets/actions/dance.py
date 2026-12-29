import math

DESCRIPTION = "dances happily"
MOOD = "laugh"

def arms(sx, sy, side, inward, t):
    swing = math.sin(t * 9 + side)
    return [(sx, sy), (sx + side * 100, sy + 20 - swing * 50), (sx + side * 115, sy - 90 - swing * 75)]


def bob(t):
    return 22 * abs(math.sin(t * 9))
