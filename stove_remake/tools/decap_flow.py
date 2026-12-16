"""Caption removal, flow-guided (v3).

Every caption pixel is traced along the scene motion, forward and backward in time,
until it reaches a frame where that point is not under a caption; its colour is
taken from there (nearest frame in time wins; both directions are blended when
equally near).  Optical flow (DIS) is computed on the frames with the captions in
them, so inside the caption (+ margin) the flow is replaced by a smooth completion
from the surrounding flow before tracing.  This keeps moving objects (pin, table
legs, stove) intact where a single homography per frame cannot.  Pixels that no
trajectory reaches keep the fallback frame's value (decaption.py v2 output).

usage: decap_flow.py FRAMES_DIR MASK_DIR FALLBACK_DIR OUT_DIR FIRST LAST  (1-based, inclusive)"""
import os, sys
import cv2
import numpy as np

src, mdir, fdir, dst = sys.argv[1:5]
F0, F1 = int(sys.argv[5]), int(sys.argv[6])
K = int(os.environ.get('TRACE_K', 40))           # max frames to follow a trajectory
NFR = 748
os.makedirs(dst, exist_ok=True)
cv2.setNumThreads(2)
Y0, Y1 = 520, 1280                                 # work area: lower part of the frame
lo, hi = max(1, F0 - K), min(NFR, F1 + K)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

img, gray, mask, fmask = {}, {}, {}, {}
for n in range(lo, hi + 1):
    im = cv2.imread(os.path.join(src, f'{n:04d}.png'))[Y0:Y1]
    img[n] = im
    gray[n] = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    p = os.path.join(mdir, f'{n:04d}.png')
    m = cv2.imread(p, 0) if os.path.exists(p) else None
    m = np.zeros(im.shape[:2], np.uint8) if m is None else (m[Y0:Y1] > 0).astype(np.uint8)
    mask[n] = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0   # glyphs + soft shadow
    fmask[n] = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))       # flow not trusted here


def complete(flow, m):
    if not m.any():
        return flow
    out = np.empty_like(flow)
    for c in range(2):
        out[..., c] = cv2.inpaint(flow[..., c].astype(np.float32), m, 9, cv2.INPAINT_TELEA)
    return out


REJECT_RED = bool(os.environ.get('REJECT_RED'))
red = {}
if REJECT_RED:
    for n_ in img:
        h_ = cv2.cvtColor(img[n_], cv2.COLOR_BGR2HSV).astype(int)
        r_ = (((h_[..., 0] <= 9) | (h_[..., 0] >= 168)) & (h_[..., 1] > 90) & (h_[..., 2] > 40)).astype(np.uint8)
        red[n_] = cv2.dilate(r_, np.ones((7, 7), np.uint8)) > 0

fwd, bwd = {}, {}
for n in range(lo, hi):
    f = dis.calc(gray[n], gray[n + 1], None)
    fwd[n] = complete(f, fmask[n])
    b = dis.calc(gray[n + 1], gray[n], None)
    bwd[n + 1] = complete(b, fmask[n + 1])

Hh, Ww = gray[lo].shape


def sample(a, x, y):
    return cv2.remap(a, x.reshape(1, -1).astype(np.float32), y.reshape(1, -1).astype(np.float32),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(len(x), -1)


for n in range(F0, F1 + 1):
    fb = cv2.imread(os.path.join(fdir, f'{n:04d}.png'))
    m = mask[n]
    if not m.any():
        cv2.imwrite(os.path.join(dst, f'{n:04d}.png'), fb)
        continue
    ys, xs = np.nonzero(m)
    P = len(xs)
    HITS = int(os.environ.get('TRACE_HITS', 3))
    hits = np.full((P, 2 * HITS, 3), np.nan, np.float32)
    nh = np.zeros((P, 2), int)
    kfirst = np.full(P, 10 ** 6)
    for di, d in enumerate((1, -1)):
        x = xs.astype(np.float32).copy(); y = ys.astype(np.float32).copy()
        alive = np.ones(P, bool)
        for k in range(1, K + 1):
            j0 = n + d * (k - 1); j = n + d * k
            if j < lo or j > hi or not alive.any():
                break
            fl = fwd[j0] if d > 0 else bwd[j0]
            idx = np.nonzero(alive)[0]
            v = sample(fl, x[idx], y[idx])
            x[idx] += v[:, 0]; y[idx] += v[:, 1]
            inb = (x[idx] >= 0) & (x[idx] <= Ww - 1) & (y[idx] >= 0) & (y[idx] <= Hh - 1)
            alive[idx[~inb]] = False
            idx = idx[inb]
            xi = np.clip(np.round(x[idx]).astype(int), 0, Ww - 1); yi = np.clip(np.round(y[idx]).astype(int), 0, Hh - 1)
            hit = idx[~mask[j][yi, xi]]
            if REJECT_RED and len(hit):          # background layer only: skip the red pin
                hit = hit[~red[j][np.clip(np.round(y[hit]).astype(int), 0, Hh - 1), np.clip(np.round(x[hit]).astype(int), 0, Ww - 1)]]
            if len(hit):
                col = sample(img[j], x[hit], y[hit])
                slot = di * HITS + nh[hit, di]
                hits[hit, slot] = col
                nh[hit, di] += 1
                kfirst[hit] = np.minimum(kfirst[hit], k)
                alive[hit[nh[hit, di] >= HITS]] = False
    found_k = kfirst
    wsum = (nh.sum(1) > 0).astype(np.float32)
    acc = np.zeros((P, 3), np.float32)
    okk = wsum > 0
    acc[okk] = np.nanmedian(hits[okk], axis=1)
    ok = wsum > 0
    band = fb[Y0:Y1].astype(np.float32)
    fill = band.copy()
    fill[ys[ok], xs[ok]] = acc[ok]
    med = cv2.medianBlur(np.clip(fill, 0, 255).astype(np.uint8), 3).astype(np.float32)
    fill[ys[ok], xs[ok]] = med[ys[ok], xs[ok]]
    # feather the boundary of the filled area
    a = np.zeros((Hh, Ww), np.float32); a[ys[ok], xs[ok]] = 1
    a = np.minimum(cv2.GaussianBlur(a, (0, 0), 1.2) * 1.6, 1)[..., None] * (m[..., None] | (a[..., None] > 0))
    out = band * (1 - a) + fill * a
    res = fb.copy(); res[Y0:Y1] = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(dst, f'{n:04d}.png'), res)
    print(n, 'px', P, 'filled', round(ok.mean(), 3), 'mean k', round(float(found_k[ok].mean()) if ok.any() else -1, 1), flush=True)
