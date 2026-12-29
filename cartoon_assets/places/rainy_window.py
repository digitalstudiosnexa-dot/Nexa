from ..common import DARK_WOOD, WHITE, room, window

DESCRIPTION = "a room with heavy rain outside a big window"



def draw(p):
    room(p, (168, 178, 196), (122, 96, 90), (104, 80, 76))
    window(p, 140, 360, 940, 900, (96, 116, 148))
    for i in range(60):
        x, y = 165 + (i * 137) % 740, 385 + (i * 89) % 450
        p.line([(x, y), (x - 14, y + 46)], 5, (200, 222, 244))
    p.box(110, 900, 970, 945, DARK_WOOD, 12)
    p.poly([(100, 330), (240, 330), (170, 900), (100, 930)], (150, 90, 120))
    p.poly([(840, 330), (980, 330), (980, 930), (910, 900)], (150, 90, 120))
