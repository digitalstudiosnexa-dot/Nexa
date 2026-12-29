
DESCRIPTION = "holds a finger to the chin, thinking"
FRONT = True
MOOD = "shrug"

def arms(sx, sy, side, inward, t):
    if side == -inward:
        return [(sx, sy), (sx + side * 88, sy + 92), (sx - side * 62, sy - 55)]
    return [(sx, sy), (sx + side * 46, sy + 105), (sx + side * 40, sy + 215)]
