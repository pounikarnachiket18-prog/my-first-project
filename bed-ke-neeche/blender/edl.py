"""order of the finished film in source frames (24 fps). Source numbers are the ones film.py renders."""
SEG = [(14400, 14443), (14640, 14718), (14880, 14904), (15120, 15168), (0, 546), (9600, 9678), (9840, 9906), (10080, 10128), (10320, 10416), (10560, 10644), (10800, 10890), (11040, 11082), (606, 1488), (2400, 2460), (7200, 7260), (1488, 1685)]
SPLIT = (2400, 2460)      # top half; the bottom half is 2400 frames later
TOTAL = sum(b-a for a, b in SEG)
def out(t):
    """source seconds -> film seconds"""
    n = 0; f = t*24
    for a, b in SEG:
        if a-1e-6 <= f < b: return (n+f-a)/24
        n += b-a
    return None if f < 1685 or f > 1686 else TOTAL/24
