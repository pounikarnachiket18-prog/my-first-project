"""Clean background ("plate") behind the original squeeze bottle, frames 242-294.

For each frame the area the old bottle (and its pour stream) covers is filled with
real background from other frames of the same shot where that area is visible:
each source is aligned with a homography fitted to SIFT matches in a ring around
the hole, and the hole is filled from the nearest-in-time sources first.  What no
source sees is inpainted.

usage: bottle_plate.py FRAMES_DIR OUT_DIR [FIRST LAST]
Writes OUT_DIR/NNNN.png (plate) and OUT_DIR/mask_NNNN.png (filled area)."""
import os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bottle, bottle_track as bt, masks

src, dst = sys.argv[1:3]
F0, F1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (242, 294)
os.makedirs(dst, exist_ok=True)
cv2.setNumThreads(2)
POOLS = [range(241, 272), range(272, 307)]     # pour shot (camera dollies in), upright shot
# frame 242: only a motion-blurred corner of the bottle sweeping in
POLY242 = np.array([(655, 0), (720, 0), (720, 160), (676, 150), (652, 70)], np.int32)


def load(n):
    return cv2.imread(os.path.join(src, f'{n:04d}.png'))


def hole(n, im):
    """Area to replace in frame n (bool)."""
    m = np.zeros(im.shape[:2], np.uint8)
    if n == 242:
        cv2.fillPoly(m, [POLY242], 1)
        return cv2.dilate(m, np.ones((15, 15), np.uint8)) > 0
    p = bt.pose(n)
    if p is None:
        return m > 0
    sil = (bottle.silhouette(p, im.shape) > 0.05).astype(np.uint8)
    body = masks.bottle_mask(im, n).astype(np.uint8) if 241 <= n <= 300 else np.zeros_like(m)
    # the old bottle is short-necked and wider near the cap than the new one: widen generously
    m = cv2.dilate(sil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))) | \
        cv2.dilate(body, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    # bits of white plastic next to it (cap, the nozzle folded sideways in the upright shot)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 1] < 35) & (hsv[..., 2] > 215)).astype(np.uint8)
    near = cv2.dilate(sil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (201, 201))) > 0
    k, lab, st, _ = cv2.connectedComponentsWithStats(white & near.astype(np.uint8), 8)
    for i in range(1, k):
        comp = lab == i
        if (m[comp] > 0).any():               # touching the bottle area
            m |= cv2.dilate(comp.astype(np.uint8), np.ones((15, 15), np.uint8))
    st = bt.stream(n)
    if st is not None:
        p0, d, p1 = np.array(st[0]), np.array(st[1]), np.array(st[2])
        c = p0 + d * 0.35 * np.linalg.norm(p1 - p0)
        ts = np.linspace(0, 1, 60)[:, None]
        pts = (1 - ts) ** 2 * p0 + 2 * (1 - ts) * ts * c + ts ** 2 * p1
        # stop short of the landing point: the stove is a near 3D object that the
        # background sources cannot rebuild, and the new stream covers that end anyway
        k = int(0.72 * len(pts))
        cv2.polylines(m, [pts[:k].astype(np.int32)], False, 1, 22)
        # the old stream does not follow the new curve exactly: cover the straight line too
        q1 = p0 + 0.72 * (p1 - p0)
        cv2.line(m, tuple(int(v) for v in p0), tuple(int(v) for v in q1), 1, 22)
    return m > 0


sift = cv2.SIFT_create(4000)
_feat = {}


def feats(n):
    if n not in _feat:
        im = load(n)
        if im is None:
            _feat[n] = None
        else:
            k, d = sift.detectAndCompute(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), None)
            pts = np.float32([x.pt for x in k]) if k else np.zeros((0, 2), np.float32)
            _feat[n] = (im, pts, d, hole(n, im))
    return _feat[n]


bf = cv2.BFMatcher(cv2.NORM_L2)


def align(t, s, ring):
    """Homography source s -> target t from matches around the hole."""
    imt, pt, dt, mt = feats(t)
    ims, ps, ds, ms = feats(s)
    if dt is None or ds is None:
        return None
    selt = ring[np.clip(pt[:, 1].astype(int), 0, ring.shape[0] - 1), np.clip(pt[:, 0].astype(int), 0, ring.shape[1] - 1)]
    keep_s = ~cv2.dilate(ms.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
    sels = keep_s[np.clip(ps[:, 1].astype(int), 0, ms.shape[0] - 1), np.clip(ps[:, 0].astype(int), 0, ms.shape[1] - 1)]
    it, is_ = np.where(selt)[0], np.where(sels)[0]
    if len(it) < 20 or len(is_) < 20:
        return None
    mm = bf.knnMatch(dt[it], ds[is_], k=2)
    good = [(it[a.queryIdx], is_[a.trainIdx]) for a, b in (x for x in mm if len(x) == 2) if a.distance < 0.75 * b.distance]
    if len(good) < 20:
        return None
    A = np.float32([ps[j] for _, j in good]); B = np.float32([pt[i] for i, _ in good])
    H, inl = cv2.findHomography(A, B, cv2.RANSAC, 2.5)
    if H is None or inl.sum() < 18:
        return None
    err = np.linalg.norm(cv2.perspectiveTransform(A[inl.ravel() > 0][None], H)[0] - B[inl.ravel() > 0], axis=1)
    return H, int(inl.sum()), float(np.median(err))


for n in range(F0, F1 + 1):
    imt, _, _, mt = feats(n)
    if not mt.any():
        cv2.imwrite(os.path.join(dst, f'{n:04d}.png'), imt)
        cv2.imwrite(os.path.join(dst, f'mask_{n:04d}.png'), mt.astype(np.uint8) * 255)
        continue
    pool = next(p for p in POOLS if n in p)
    ring = (cv2.dilate(mt.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (301, 301))) > 0) & \
           ~(cv2.dilate(mt.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0)
    H_, W_ = mt.shape
    fill = imt.astype(np.float32).copy()
    todo = mt.copy()
    used = []
    other = [s for s in range(241, 307) if s not in pool]
    cands = sorted((s for s in pool if s != n), key=lambda s: (abs(s - n), s)) + \
            sorted(other, key=lambda s: (abs(s - n), s))
    for s in cands:
        if not todo.any() or len(used) >= 40:
            break
        if feats(s) is None:
            continue
        r = align(n, s, ring)
        if r is None or r[2] > 1.6:
            continue
        H, ninl, err = r
        ims, _, _, ms = feats(s)
        w = cv2.warpPerspective(ims, H, (W_, H_), flags=cv2.INTER_LINEAR)
        okm = cv2.warpPerspective((~cv2.dilate(ms.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).astype(np.uint8),
                                  H, (W_, H_), flags=cv2.INTER_NEAREST, borderValue=0) > 0
        okm = cv2.erode(okm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        take = todo & okm
        if take.sum() < 50:
            continue
        fill[take] = w[take]
        todo &= ~take
        used.append((s, ninl, round(err, 2), int(take.sum())))
    left = int(todo.sum())
    out = fill.astype(np.uint8)
    if left:
        out = cv2.inpaint(out, todo.astype(np.uint8), 7, cv2.INPAINT_TELEA)
    # feather the filled area into the frame
    a = cv2.GaussianBlur(mt.astype(np.float32), (0, 0), 3)[..., None]
    a = np.maximum(a, mt[..., None].astype(np.float32))
    out = (imt * (1 - a) + out * a).astype(np.uint8)
    cv2.imwrite(os.path.join(dst, f'{n:04d}.png'), out)
    cv2.imwrite(os.path.join(dst, f'mask_{n:04d}.png'), mt.astype(np.uint8) * 255)
    print(n, 'hole', int(mt.sum()), 'left', left, used, flush=True)
