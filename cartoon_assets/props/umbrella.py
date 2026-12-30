from ..common import BLUE, INK

DESCRIPTION = "an open umbrella"



def draw(p, x, y):
    d = 1 if x < 540 else -1                                  # leans in over the holder's head
    cx = x + d * 120
    p.line([(x, y + 6), (x, y - 500)], 14)
    p.poly([(cx + dx, y + dy) for dx, dy in ((-215, -480), (-170, -575), (-85, -632), (0, -650), (85, -632),
            (170, -575), (215, -480), (143, -508), (72, -480), (0, -508), (-72, -480), (-143, -508))], BLUE)
    p.line([(cx, y - 648), (cx, y - 672)], 12)
