from ..common import GREEN, RED, WHITE, WOOD, YELLOW, cloud, sky

OUTDOOR = True
DESCRIPTION = "an open market with stalls of vegetables"



def draw(p):
    sky(p, (130, 200, 244), (201, 164, 118))
    cloud(p, 540, 330)
    for x0, colour in ((-160, RED), (330, YELLOW), (820, GREEN)):
        for side in (20, 400):
            p.line([(x0 + side, 560), (x0 + side, 1180)], 18)
        p.poly([(x0 - 10, 580), (x0 + 60, 450), (x0 + 360, 450), (x0 + 430, 580)], colour)
        for i in range(1, 6):
            p.oval(x0 - 10 + i * 73, 585, 36, 26, colour, 7)
        p.box(x0, 1030, x0 + 420, 1180, WOOD, 12)
        for i in range(7):
            p.oval(x0 + 45 + i * 55, 1005, 30, 28, RED if i % 3 == 0 else GREEN if i % 3 == 1 else (240, 140, 50), 6)
