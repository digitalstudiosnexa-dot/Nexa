import math

DESCRIPTION = "the plant sways and dances while speaking"

def motion(t):
    return 46 * math.sin(t * 7), -30 * abs(math.sin(t * 7))
