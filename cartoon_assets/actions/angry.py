import math

DESCRIPTION = "angry, fists shaking"
MOOD = "angry"

def arms(sx, sy, side, inward, t):
    shake = 12 * math.sin(t * 30)
    return [(sx, sy), (sx + side * 105, sy + 65), (sx + side * 96 + shake, sy - 55)]


def bob(t):
    return 5 * math.sin(t * 30)
