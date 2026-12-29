"""Colours and shapes shared by the assets."""
import math

INK = (24, 20, 28)
WHITE = (255, 255, 255)
WOOD = (170, 112, 70)
DARK_WOOD = (121, 76, 52)
METAL = (178, 190, 205)
RED = (222, 82, 70)
YELLOW = (250, 200, 61)
GREEN = (83, 171, 82)
BLUE = (80, 140, 214)
PAPER = (250, 244, 228)


def room(p, wall, floor, line=None):
    """A wall down to y=1250 and a floor below it."""
    p.box(-600, -600, 1700, 1250, wall, 0, 0)
    p.box(-600, 1250, 1700, 2500, floor, 0, 0)
    p.line([(-600, 1250), (1700, 1250)], 14)
    if line:
        for y in (1370, 1530, 1730):
            p.line([(-600, y), (1700, y)], 6, line)


def sky(p, colour, ground, horizon=1180):
    p.box(-600, -600, 1700, horizon, colour, 0, 0)
    p.box(-600, horizon, 1700, 2500, ground, 0, 0)
    p.line([(-600, horizon), (1700, horizon)], 10)


def cloud(p, x, y, size=1.0, colour=WHITE):
    for dx, dy, r in ((-90, 10, 70), (0, -35, 100), (95, 5, 75)):
        p.oval(x + dx * size, y + dy * size, r * size, r * 0.75 * size, colour, 0)


def window(p, x0, y0, x1, y1, glass=(139, 205, 240)):
    p.box(x0, y0, x1, y1, glass, 22)
    p.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 12)
    p.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], 12)


def star(p, x, y, r, colour=YELLOW, edge=6):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        k = r if i % 2 == 0 else r * 0.45
        pts.append((x + k * math.cos(a), y + k * math.sin(a)))
    p.poly(pts, colour, edge)
