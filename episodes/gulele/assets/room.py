"""Tebeje's dark one-room house: mud walls, window onto the storm, door, bed, oil lamp, tella jug."""
import math

from PIL import Image, ImageDraw, ImageFilter

from ..kit import INK, SS

FLOOR = 1390
BED_TOP = 1180
WALL, EARTH, WOOD, DARK = (152, 112, 80), (112, 80, 62), (150, 98, 62), (104, 68, 48)


def draw(p, t, door=0.0, flash=0.0):
    """door: 0 closed, 1 wide open."""
    p.box(-600, -600, 1700, 1290, WALL, 0, 0)
    for i in range(40):                                      # straw in the mud wall
        x, y = -200 + (i * 373) % 1500, 150 + (i * 211) % 1080
        p.line([(x, y), (x + 40, y - 12 + i % 24)], 6, (176, 138, 98))
    p.box(-600, 1290, 1700, 2500, EARTH, 0, 0)
    p.line([(-600, 1290), (1700, 1290)], 14)
    sky = (210, 220, 245) if flash > 0.5 else (52, 66, 106)
    p.box(90, 470, 390, 790, sky, 18)
    for i in range(16):
        x, y = 110 + (i * 89) % 260, 480 + (i * 67 + t * 900) % 250
        p.line([(x, y), (x - 10, y + 44)], 5, (150, 176, 216))
    p.line([(240, 470), (240, 790)], 16, DARK)
    p.line([(90, 630), (390, 630)], 16, DARK)
    p.box(68, 790, 412, 826, DARK, 10)
    # doorway with the night behind it, and the door swinging on its left side
    p.box(770, 500, 1060, 1290, (44, 56, 92), 6)
    if door > 0:
        for i in range(30):
            x, y = 790 + (i * 71) % 250, 520 + (i * 131 + t * 1100) % 710
            p.line([(x, y), (x - 12, y + 52)], 5, (150, 176, 216))
    edge = 1060 - 232 * door
    p.poly([(770, 500), (edge, 500 - 30 * door), (edge, 1290 + 44 * door), (770, 1290)], WOOD)
    for u in (0.33, 0.66):
        x = 770 + (edge - 770) * u
        p.line([(x, 508 - 20 * door * u), (x, 1282 + 28 * door * u)], 7, DARK)
    p.oval(770 + (edge - 770) * 0.84, 920, 14, 14, (60, 50, 50), 5)
    # shelf with the oil lamp
    p.box(470, 700, 690, 730, DARK, 8)
    p.box(548, 640, 612, 702, (150, 156, 168), 18)
    flame = 6 * math.sin(t * 13)
    p.poly([(562, 640), (580 + flame, 576), (598, 640)], (255, 172, 64), 6)
    # jug and cup on the floor
    p.oval(905, 1500, 76, 80, (176, 96, 60))
    p.box(880, 1385, 930, 1446, (176, 96, 60), 12)
    p.box(875, 1376, 935, 1398, (150, 80, 50), 8)
    p.box(1010, 1524, 1056, 1580, (196, 150, 100), 10)


def bed(p):
    for x in (-40, 660):
        p.limb([(x, BED_TOP + 70), (x, FLOOR + 40)], 40, DARK)
    p.box(-90, BED_TOP, 710, BED_TOP + 96, WOOD, 24)
    p.box(-84, BED_TOP - 44, 704, BED_TOP + 16, (188, 160, 112), 30)


def pillow(p):
    p.oval(70, BED_TOP - 70, 160, 62, (226, 216, 190))


def blanket(p, x0, x1, top, breathe=0.0):
    """A gabi drawn over him from x0 to x1."""
    cloth = (206, 190, 160)
    p.poly([(x0, BED_TOP + 40), (x0 + 14, top - breathe), (x0 + 160, top - 40 - breathe),
            (x1 - 120, top - 6), (x1, BED_TOP - 40), (x1 + 8, BED_TOP + 40)], cloth)
    for dy in (44, 76):
        p.line([(x0 + 12, top + dy - breathe * 0.5), (x1 - 40, BED_TOP + 12 - (80 - dy))], 12, (150, 66, 72))


def darken(im, amount, lamp=None, window=None):
    """Night: tint the picture blue, leaving a warm pool round the lamp (screen coordinates)."""
    dark = Image.new("RGB", im.size, (14, 20, 52))
    mask = Image.new("L", (im.width // 4, im.height // 4), int(255 * amount))
    d = ImageDraw.Draw(mask)
    for spot, r, keep in ((lamp, 330, 0.25), (window, 210, 0.45)):
        if spot:
            x, y = spot[0] / SS / 4, spot[1] / SS / 4
            d.ellipse((x - r / 4, y - r / 4, x + r / 4, y + r / 4), fill=int(255 * amount * keep))
    mask = mask.filter(ImageFilter.GaussianBlur(28)).resize(im.size)
    return Image.composite(dark, im, mask)
