EYES_SHUT = True
DESCRIPTION = "the plant falls asleep while speaking"

def extra(p, x, base, t, size):
    for i in range(3):
        rise = (t * 0.6 + i / 3) % 1
        zx, zy, k = x + 110 + rise * 90, base - (300 + rise * 190) * size, 16 + rise * 18
        p.line([(zx - k, zy - k), (zx + k, zy - k), (zx - k, zy + k), (zx + k, zy + k)], 9)
