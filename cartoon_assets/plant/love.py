
DESCRIPTION = "the plant is in love, hearts float up"

def extra(p, x, base, t, size):
    for i in range(4):
        rise = (t * 0.55 + i / 4) % 1
        cx, cy, k = x + (-150, 140, -100, 170)[i], base - (60 + rise * 330) * size, 24
        p.poly([(cx, cy + k), (cx - k, cy), (cx - k, cy - k * 0.6), (cx - k * 0.5, cy - k),
                (cx, cy - k * 0.45), (cx + k * 0.5, cy - k), (cx + k, cy - k * 0.6), (cx + k, cy)],
               (232, 76, 110), 7)
