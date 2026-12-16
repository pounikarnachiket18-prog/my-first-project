"""Hand-measured pose of the original squeeze bottle (frames 243-294), read off
zoomed, gridded frames.  pose = spout tip (x, y) in pixels, 'up' angle in degrees
(0 = upright, direction bottom -> spout is (sin up, -cos up)), body width W px.
Frames between keyframes are interpolated linearly."""
import numpy as np
import cv2

KEYS = {
    243: ((460, 155), -65, 175),
    244: ((365, 338), -92, 150),
    246: ((360, 525), -115, 150),
    248: ((375, 545), -119, 160),
    250: ((385, 540), -119, 165),
    254: ((405, 535), -123, 175),
    258: ((415, 540), -118, 185),
    262: ((435, 535), -120, 185),
    266: ((425, 500), -110, 190),
    268: ((325, 375), -91, 195),
    270: ((330, 240), -85, 200),
    272: ((605, 210), -2, 184),
    276: ((600, 300), 0, 200),
    282: ((602, 295), 0, 197),
    288: ((602, 320), 0, 190),
    291: ((600, 315), 0, 192),
    293: ((603, 318), 0, 192),
    294: ((703, 265), 6, 190),
}
FIRST, LAST = min(KEYS), max(KEYS)

# pour stream: frames and where it lands (stove centre), measured
STREAM_END = {247: (292, 648), 248: (295, 645), 250: (300, 640), 254: (315, 635),
              258: (330, 625), 259: (330, 625), 260: (335, 625)}
STREAM_SPAN = {247: (0.0, 0.35), 260: (0.72, 1.0)}     # partial stream (start / detached tail)


def _interp(table, n):
    ks = sorted(table)
    if n in table:
        return table[n]
    for a, b in zip(ks, ks[1:]):
        if a < n < b:
            t = (n - a) / (b - a)
            A, B = table[a], table[b]
            if isinstance(A[0], tuple):
                return tuple((tuple(p + (q - p) * t for p, q in zip(A[0], B[0])),) +
                             tuple(p + (q - p) * t for p, q in zip(A[1:], B[1:])))
            return tuple(p + (q - p) * t for p, q in zip(A, B))
    return None


def pose(n):
    if not FIRST <= n <= LAST:
        return None
    (tip, up, W) = _interp(KEYS, n)
    return dict(tip=list(tip), up=float(up), W=float(W))


def stream(n):
    """(p0, direction, p1, width, t, span) for bottle.draw_stream or None."""
    if n not in range(247, 261):
        return None
    p = pose(n)
    a = np.radians(p['up'])
    d = np.array([np.sin(a), -np.cos(a)])
    end = _interp(STREAM_END, n)
    return p['tip'], d, end, 3.0, n, STREAM_SPAN.get(n, (0.0, 1.0))
