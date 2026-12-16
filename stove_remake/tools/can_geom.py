"""Fit a screen-space cylinder to every soda can in frames 1-57.

For each can we fit, per frame:
  xc, r   : horizontal centre / radius of the silhouette (px)
  yt, bt  : top shoulder ellipse  y(x) = yt + bt*sqrt(1-((x-xc)/r)^2)   (lower edge of the lid)
  yb, bb  : bottom ellipse        y(x) = yb + bb*sqrt(1-((x-xc)/r)^2)   (base or cut line)
  top_ok  : shoulder visible (False when the can leaves the top of frame)
usage: can_geom.py FRAMES_DIR OUT.json
"""
import sys, glob, json, cv2, numpy as np

src, out = sys.argv[1:3]
files = sorted(glob.glob(src + '/*.png'))
LAST = 57


def red_body(im):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); H, S, V = h[..., 0], h[..., 1], h[..., 2]
    red = (((H <= 8) | (H >= 170)) & (S > 110) & (V > 50)).astype(np.uint8)
    red = cv2.morphologyEx(red, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(red, 8)
    keep = np.zeros(red.shape, bool)
    for i in range(1, k):
        x, y, w, hh, a = st[i]
        if a > 15000 and (hh > 0.75 * w or y == 0):
            keep |= lab == i
    # close logo holes column-wise (logo is enclosed by red above and below)
    return keep


def arcs(top, valid, jump=12):
    xs = np.where(valid)[0]
    segs, cur = [], [xs[0]] if len(xs) else []
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a > 2 or abs(int(top[b]) - int(top[a])) > jump:
            segs.append(cur); cur = [b]
        else:
            cur.append(b)
    if cur: segs.append(cur)
    return [np.array(s) for s in segs if len(s) > 30]


def fit_ellipse_arc(xs, ys, xl=None, xr=None):
    """y = y0 + b*sqrt(1-((x-xc)/r)^2); search xc,r on a grid, solve y0,b linearly."""
    best = None
    lo, hi = xs.min(), xs.max()
    span = hi - lo
    if xl is not None and xr is not None:
        cands = [((xl + xr) / 2, (xr - xl) / 2)]
    else:
        cands = []
        for left in ([lo] if xl is not None else np.linspace(lo - span, lo, 12)):
            for right in np.linspace(hi, hi + span * 1.2, 16):
                cands.append(((left + right) / 2, (right - left) / 2))
    for xc, r in cands:
        u = np.clip((xs - xc) / r, -1, 1)
        A = np.stack([np.ones_like(u), np.sqrt(1 - u ** 2)], 1)
        sol, res, *_ = np.linalg.lstsq(A, ys, rcond=None)
        e = float(np.mean((A @ sol - ys) ** 2))
        if sol[1] < 0: e += 1e3
        if best is None or e < best[0]:
            best = (e, xc, r, sol[0], sol[1])
    return best


result = {}
for n in range(1, LAST + 1):
    im = cv2.imread(files[n - 1])
    B = red_body(im)
    Hh, W = B.shape
    valid = B.any(0)
    top = np.where(valid, B.argmax(0), 0)
    bot = np.where(valid, Hh - 1 - B[::-1].argmax(0), 0)
    cans = []
    for seg in arcs(top, valid):
        xl, xr = seg.min(), seg.max()
        t = top[seg].astype(float); b = bot[seg].astype(float)
        touches = (t <= 1).mean() > 0.5
        # silhouette fully visible if the arc ends where neighbouring columns are empty
        full = (xl == 0 or not valid[xl - 1]) and (xr == W - 1 or not valid[xr + 1])
        leftfree = xl == 0 or not valid[xl - 1]
        c = {'xl': int(xl), 'xr': int(xr), 'top_ok': bool(not touches), 'full': bool(full)}
        if not touches:
            f = fit_ellipse_arc(seg.astype(float), t, xl if leftfree else None, xr if full else None)
            c.update(xc=f[1], r=f[2], yt=f[3], bt=f[4], err_t=f[0])
        # bottom arc: use columns where the bottom is a smooth curve
        fb = fit_ellipse_arc(seg.astype(float), b, xl if leftfree else None, xr if full else None)
        c.update(yb=fb[3], bb=fb[4], err_b=fb[0])
        if 'xc' not in c:
            c.update(xc=fb[1], r=fb[2])
        cans.append(c)
    result[n] = cans
    print(n, [(round(c['xc']), round(c['r']), c['top_ok'], c['full'], round(c.get('yt', -1)), round(c.get('bt', -1), 1), round(c['yb']), round(c['bb'], 1)) for c in cans], flush=True)
json.dump(result, open(out, 'w'), default=float)
