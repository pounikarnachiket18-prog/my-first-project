"""Colour/geometry masks for the objects to be restyled."""
import cv2, numpy as np

def _hsv(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.int16)

def grow(seed, loose, rad):
    """Keep `loose` pixels connected to `seed` and within `rad` px of it."""
    lim = cv2.dilate(seed.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*rad+1, 2*rad+1))) > 0
    cand = (loose & lim).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand, connectivity=8)
    ids = np.unique(lab[seed & (cand > 0)])
    return np.isin(lab, ids[ids > 0])

# knife body (x0, y0, x1, y1) per frame in the pull-back shot, read off zoomed frames
CUTTER_BOXES = {213: (593, 380, 720, 480), 214: (620, 383, 720, 487), 215: (640, 387, 720, 493),
                216: (640, 387, 720, 470), 217: (637, 387, 720, 463), 218: (600, 383, 720, 463),
                219: (583, 380, 720, 457), 220: (583, 380, 720, 450), 221: (587, 373, 720, 443),
                222: (590, 370, 720, 440), 223: (593, 367, 720, 437), 224: (597, 363, 720, 430),
                225: (600, 360, 720, 420), 226: (600, 347, 720, 397), 227: (603, 330, 720, 373),
                228: (613, 317, 720, 337), 229: (640, 300, 720, 308)}


# frames where the original's highlight effect glows the blade: body starts right of x
BLADE_CUT = {75: 440, 76: 455, 77: 470, 78: 490}
# frames where the effect makes the whole knife glow yellow: left as the effect draws it
CUTTER_HIGHLIGHT = range(79, 98)


def _interp_box(boxes, n):
    ks = sorted(boxes)
    if n <= ks[0]: return boxes[ks[0]]
    if n >= ks[-1]: return boxes[ks[-1]]
    for a, b in zip(ks, ks[1:]):
        if a <= n <= b:
            t = (n - a) / (b - a)
            return tuple(int(round(p + (q - p) * t)) for p, q in zip(boxes[a], boxes[b]))


def cutter_mask(im, n):
    """Yellow utility knife. n = 1-based frame number (knife is on screen in frames 1-230)."""
    if n >= 230 or n in CUTTER_HIGHLIGHT:
        return np.zeros(im.shape[:2], bool)
    h = _hsv(im); H, S, V = h[..., 0], h[..., 1], h[..., 2]
    if n <= 212:
        strict = (H >= 18) & (H <= 34) & (S > 120) & (V > 170)
        k, lab, st, _ = cv2.connectedComponentsWithStats(strict.astype(np.uint8), 8)
        seed = np.zeros_like(strict)
        for i in range(1, k):
            mm = lab == i
            medS = np.median(S[mm])
            if (st[i, 4] >= 400 and medS > 160) or (st[i, 4] >= 2000 and medS > 150): seed |= mm
        loose = (H >= 14) & (H <= 38) & (S > 70) & (V > 60)
        m = grow(seed, loose, 16)
        if 75 <= n <= 78:      # blade highlighted (yellow glow effect): keep it, body only
            m[:, :BLADE_CUT[n]] = False
        # yellowish parts enclosed by the knife body (grip insert while the
        # highlight effect tints the whole knife yellow)
        if m.any():
            d = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE,
                                 cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
            cs, _ = cv2.findContours(d, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            fill = np.zeros_like(d); cv2.drawContours(fill, cs, -1, 1, -1)
            m = m | ((fill > 0) & (H >= 14) & (H <= 38) & (S > 60) & (V > 40))
    else:
        # camera pulls back: the knife is small at the far end of the table and the
        # blurred grass behind it has the same hue, so look only inside a hand-placed
        # box (interpolated between keyframes) around the knife
        x0, y0, x1, y1 = _interp_box(CUTTER_BOXES, n)
        roi = np.zeros(H.shape, np.uint8)
        r = max(2, int(0.3 * (y1 - y0)))
        cv2.rectangle(roi, (x0 + r, y0), (x1 + r, y1), 1, -1)       # rounded rectangle
        cv2.rectangle(roi, (x0, y0 + r), (x1 + r, y1 - r), 1, -1)
        cv2.circle(roi, (x0 + r, y0 + r), r, 1, -1); cv2.circle(roi, (x0 + r, y1 - r), r, 1, -1)
        m = (roi > 0) & (H >= 15) & (H <= 32) & (S > 60) & (V > 50)
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    return m > 0


def bottle_mask(im, n):
    """Old white squeeze bottle (frames 241-300): smooth, bright, unsaturated blob."""
    if not (241 <= n <= 300):
        return np.zeros(im.shape[:2], bool)
    h = _hsv(im); S, V = h[..., 1], h[..., 2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    mu = cv2.blur(g, (9, 9)); sd = np.sqrt(np.maximum(cv2.blur(g * g, (9, 9)) - mu * mu, 0))
    cand = ((S < 60) & (V > 120) & (sd < 9)).astype(np.uint8)
    cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    k, lab, st, c = cv2.connectedComponentsWithStats(cand, 8)
    m = np.zeros(cand.shape, bool)
    for i in range(1, k):
        x, y, w, hh, a = st[i]
        # bottle lives in the right half; stove top (also white) sits lower-left/centre
        if a > 2500 and c[i][0] > 430 and y > 40 and hh > 110 and y < 900:
            m |= lab == i
    if m.any():
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)) > 0
    return m
