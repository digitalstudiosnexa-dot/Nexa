
DESCRIPTION = "holds up a hand: stop right there"
MOOD = "angry"

def arms(sx, sy, side, inward, t):
    if side == inward:
        return [(sx, sy), (sx + side * 105, sy + 45), (sx + side * 135, sy - 80)]
    return [(sx, sy), (sx + side * 110, sy + 80), (sx + side * 18, sy + 155)]
