from ..common import INK, YELLOW, star

OUTDOOR = True
DESCRIPTION = "a rooftop at night with stars and city lights"



def draw(p):
    p.box(-600, -600, 1700, 2500, (38, 42, 92), 0, 0)
    for i in range(36):
        star(p, -200 + (i * 353) % 1500, 80 + (i * 211) % 620, 13, edge=0)
    p.oval(850, 390, 85, 85, (250, 244, 214))
    for x, top in ((-300, 900), (-60, 800), (200, 960), (480, 860), (720, 1000), (960, 780), (1200, 920)):
        p.box(x, top, x + 210, 1250, (58, 56, 104), 8)
        for wy in range(top + 40, 1180, 90):
            for wx in (x + 35, x + 125):
                p.box(wx, wy, wx + 45, wy + 45, YELLOW if (wx + wy) % 3 else (86, 84, 130), 5, 0)
    p.box(-600, 1250, 1700, 2500, (112, 104, 130), 0, 0)
    p.box(-600, 1200, 1700, 1262, (144, 134, 160), 0, 9)
