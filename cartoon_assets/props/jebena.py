from ..common import INK

DESCRIPTION = "a clay coffee pot"



def draw(p, x, y):
    d = -1 if x < 540 else 1                                  # spout away from the face
    p.oval(x, y - 62, 68, 64, (70, 46, 42))
    p.box(x - 20, y - 182, x + 20, y - 112, (70, 46, 42), 10)
    p.oval(x, y - 186, 28, 12, (70, 46, 42), 7)
    p.line([(x + d * 55, y - 75), (x + d * 95, y - 135)], 30)
    p.line([(x + d * 55, y - 75), (x + d * 95, y - 135)], 13, (70, 46, 42))
    p.line([(x - d * 16, y - 165), (x - d * 75, y - 140), (x - d * 58, y - 90)], 15)
