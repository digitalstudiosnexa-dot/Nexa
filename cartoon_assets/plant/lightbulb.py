from ..common import METAL, YELLOW

DESCRIPTION = "the plant has an idea, a light bulb appears"

def extra(p, x, base, t, size):
    cx, cy = x, base - 510 * size
    p.oval(cx, cy, 55, 55, YELLOW)
    p.box(cx - 25, cy + 45, cx + 25, cy + 90, METAL, 8)
    if t % 0.5 < 0.35:
        for dx, dy in ((-92, 0), (-66, -66), (0, -92), (66, -66), (92, 0)):
            p.line([(cx + dx * 0.85, cy + dy * 0.85), (cx + dx * 1.2, cy + dy * 1.2)], 9)
