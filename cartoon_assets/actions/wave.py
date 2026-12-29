import math

DESCRIPTION = "waves hello"
MOOD = "laugh"

def arms(sx, sy, side, inward, t):
    if side == -inward:
        return [(sx, sy), (sx + side * 105, sy + 20), (sx + side * (100 + 40 * math.sin(t * 12)), sy - 125)]
    return [(sx, sy), (sx + side * 46, sy + 105), (sx + side * 40, sy + 215)]
