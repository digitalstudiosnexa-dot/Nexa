
DESCRIPTION = "covers the face in disbelief"
FRONT = True
MOOD = "shut"

def arms(sx, sy, side, inward, t):
    if side == -inward:
        return [(sx, sy), (sx + side * 70, sy + 30), (sx - side * 55, sy - 170)]
    return [(sx, sy), (sx + side * 46, sy + 105), (sx + side * 40, sy + 215)]
