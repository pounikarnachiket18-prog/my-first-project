"""Remove the burned-in captions from the reference frames (v2).

Per frame the caption area (a smooth blob around each caption line) is filled with
  1. real background revealed in nearby frames, aligned with a homography fitted to SIFT
     matches in the band around the caption (ground / cutting mat are planar, so this is exact),
     taking the per-pixel median of up to 3 sources;
  2. the already-cleaned previous frame, warped the same way (keeps static shots stable);
  3. exemplar patch synthesis for anything left.
The fill is Poisson-blended into the frame so no seam or brightness step outlines the words.

usage: decaption.py FRAMES_DIR MASK_DIR OUT_DIR START END     (frame indices, 0-based, END exclusive)
"""
import sys, os, glob, numpy as np, cv2

src, mdir, dst = sys.argv[1:4]
A, B = int(sys.argv[4]), int(sys.argv[5])
cv2.setNumThreads(1)
os.makedirs(dst, exist_ok=True)
Y0, Y1 = int(os.environ.get('FILL_Y0', 760)), int(os.environ.get('FILL_Y1', 1160))
allf = sorted(glob.glob(src + '/*.png'))
PAD = int(os.environ.get('FILL_PAD', 40))
lo, hi = max(0, A - PAD), min(len(allf), B + PAD)
files = allf[lo:hi]
N = len(files)
full = [cv2.imread(f) for f in files]
band = [f[Y0:Y1].copy() for f in full]
H, W = band[0].shape[:2]


def blob(m):
    m = (m > 0).astype(np.uint8)
    if os.environ.get('NO_BLOB'):
        return m > 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 21)))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return m > 0


def readmask(f):
    p = os.path.join(mdir, os.path.basename(f))
    if not os.path.exists(p):
        return np.zeros((Y1 - Y0, full[0].shape[1]), bool)
    return blob(cv2.imread(p, 0)[Y0:Y1])


mask = [readmask(f) for f in files]
sift = cv2.SIFT_create(1500)
bf = cv2.BFMatcher(cv2.NORM_L2)
feat = []
for b, m in zip(band, mask):
    keep = (~cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)).astype(np.uint8) * 255
    g = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    feat.append(sift.detectAndCompute(g, keep))
RING = [((cv2.dilate(m.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0) & ~m) for m in mask]
ONES = np.full((H, W), 255, np.uint8)


def homog(t, s):
    k1, d1 = feat[t]; k2, d2 = feat[s]
    if d1 is None or d2 is None or len(k1) < 12 or len(k2) < 12:
        return None
    ms = bf.knnMatch(d1, d2, k=2)
    good = [a for a, b2 in (x for x in ms if len(x) == 2) if a.distance < 0.75 * b2.distance]
    if len(good) < 12:
        return None
    p1 = np.float32([k1[g.queryIdx].pt for g in good]); p2 = np.float32([k2[g.trainIdx].pt for g in good])
    Hm, inl = cv2.findHomography(p2, p1, cv2.RANSAC, 2.0)     # maps s -> t
    if Hm is None or inl.sum() < 10:
        return None
    return Hm


def warp(img, Hm, interp=cv2.INTER_CUBIC):
    return cv2.warpPerspective(img, Hm, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT)


def ring_err(t, w, valid):
    r = RING[t] & valid
    if r.sum() < 300:
        return 1e9
    return float(np.abs(band[t].astype(np.int16) - w.astype(np.int16)).mean(2)[r].mean())


def synth(img, hole, search=90, ps=11):
    img = img.copy(); hole = hole.copy()
    r = ps // 2; Hh, Ww = hole.shape; K3 = np.ones((3, 3), np.uint8)
    it = 0
    while hole.any() and it < 6000:
        it += 1
        conf = cv2.boxFilter((~hole).astype(np.float32), -1, (ps, ps))
        edge = hole & (cv2.dilate((~hole).astype(np.uint8), K3) > 0)
        if not edge.any(): edge = hole
        y, x = np.unravel_index(np.argmax(np.where(edge, conf, -1)), hole.shape)
        y = int(np.clip(y, r, Hh - r - 1)); x = int(np.clip(x, r, Ww - r - 1))
        tpl = img[y - r:y + r + 1, x - r:x + r + 1]
        tm = (~hole[y - r:y + r + 1, x - r:x + r + 1]).astype(np.uint8)
        sy0, sy1 = max(0, y - search), min(Hh, y + search + 1); sx0, sx1 = max(0, x - 2 * search), min(Ww, x + 2 * search + 1)
        reg = img[sy0:sy1, sx0:sx1]
        res = cv2.matchTemplate(reg, tpl, cv2.TM_SQDIFF, mask=cv2.merge([tm, tm, tm]))
        hin = cv2.boxFilter(hole[sy0:sy1, sx0:sx1].astype(np.float32), -1, (ps, ps), normalize=False)[r:r + res.shape[0], r:r + res.shape[1]]
        res = np.where(hin > 0.5, np.inf, res)
        hp = hole[y - r:y + r + 1, x - r:x + r + 1]
        if not np.isfinite(res).any():
            fill = cv2.inpaint(img, hole.astype(np.uint8), 5, cv2.INPAINT_TELEA)
            img[y - r:y + r + 1, x - r:x + r + 1][hp] = fill[y - r:y + r + 1, x - r:x + r + 1][hp]
        else:
            by, bx = np.unravel_index(np.argmin(res), res.shape)
            img[y - r:y + r + 1, x - r:x + r + 1][hp] = reg[by:by + ps, bx:bx + ps][hp]
        hole[y - r:y + r + 1, x - r:x + r + 1] = False
    return img


ORDER = [k * sgn for k in [int(x) for x in os.environ.get('FILL_KS', '2,4,6,9,12,16,20,25,30,36').split(',')] for sgn in (1, -1)]
out_band = [None] * N
for t in range(N):
    if not (A <= lo + t < B):
        continue
    m = mask[t]
    res = band[t].copy()
    if m.any():
        stack = []; lerr = []
        cover = np.zeros((H, W), np.uint8)
        for k in ORDER:
            s = t + k
            if s < 0 or s >= N or (cover[m] >= 3).all():
                continue
            Hm = homog(t, s)
            if Hm is None:
                continue
            w = warp(band[s], Hm)
            inb = warp(ONES, Hm, cv2.INTER_NEAREST) > 128
            wm = warp((~mask[s]).astype(np.uint8) * 255, Hm, cv2.INTER_NEAREST) > 128
            wm = cv2.erode(wm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            if ring_err(t, w, inb) > 12:
                continue
            # local alignment error, spread from the ring into the hole
            rv = (RING[t] & inb).astype(np.float32)
            e = np.abs(band[t].astype(np.int16) - w.astype(np.int16)).mean(2).astype(np.float32) * rv
            le = cv2.GaussianBlur(e, (0, 0), 14) / np.maximum(cv2.GaussianBlur(rv, (0, 0), 14), 1e-3)
            ok = m & wm & inb & (cover < 3) & (le < 10)
            if ok.sum() < 30:
                continue
            layer = np.full((H, W, 3), np.nan, np.float32); layer[ok] = w[ok]
            stack.append(layer); cover[ok] += 1
            lerr.append(np.where(ok, le, np.inf))
        todo = m.copy()
        if stack:
            st_ = np.stack(stack)
            med = np.nanmedian(st_, 0)
            sb = np.stack([cv2.GaussianBlur(np.nan_to_num(l, nan=0.0), (0, 0), 1.5) for l in stack])
            sb[np.isnan(st_)] = np.nan
            spread = (np.nanmax(sb, 0) - np.nanmin(sb, 0)).mean(2)
            best_le = np.min(np.stack(lerr), 0)
            # several sources must agree; a lone source must be very well aligned locally
            got = m & (((cover >= 2) & (spread < 28)) | ((cover == 1) & (best_le < 6)))
            got = cv2.morphologyEx(got.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
            res[got] = np.clip(med[got], 0, 255).astype(np.uint8); todo &= ~got
        if todo.any() and t > 0 and out_band[t - 1] is not None:
            Hm = homog(t, t - 1)
            if Hm is not None:
                w = warp(out_band[t - 1], Hm); inb = warp(ONES, Hm, cv2.INTER_NEAREST) > 128
                if ring_err(t, w, inb) < 8:
                    ok = todo & inb; res[ok] = w[ok]; todo &= ~ok
        if os.environ.get('DBG'):
            print('frame', lo + t, 'mask', int(m.sum()), 'sources', len(stack), 'got', int((m & ~todo).sum()), flush=True)
        if todo.any() and os.environ.get('DBG'):
            cv2.imwrite(os.path.join(dst, 'dbg_%04d.png' % (lo + t)), np.where(todo[..., None], 255, res))
        if todo.any():
            res = synth(res, todo)
        # Poisson blend the filled blob back in (hides brightness seams)
        mm = (cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) * 255)
        mm[:2] = 0; mm[-2:] = 0; mm[:, :2] = 0; mm[:, -2:] = 0
        ys, xs = np.where(mm > 0)
        if len(xs):
            ctr = (int((xs.min() + xs.max()) // 2), int((ys.min() + ys.max()) // 2))
            try:
                res = cv2.seamlessClone(res, band[t], mm, ctr, cv2.NORMAL_CLONE)
            except cv2.error:
                pass
    out_band[t] = res
    o = full[t].copy(); o[Y0:Y1] = res
    cv2.imwrite(os.path.join(dst, os.path.basename(files[t])), o)
    if t % 25 == 0:
        print(lo + t, len(stack) if m.any() else 0, flush=True)
