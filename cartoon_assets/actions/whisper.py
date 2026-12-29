
DESCRIPTION = "whispers a secret behind a hand"
FRONT = True
MOOD = "shrug"

def arms(sx, sy, side, inward, t):
    if side == inward:
        return [(sx, sy), (sx + side * 115, sy + 40), (sx + side * 50, sy - 65)]
    return [(sx, sy), (sx + side * 46, sy + 105), (sx + side * 40, sy + 215)]
