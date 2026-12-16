"""Estimate the old squeeze bottle's pose per frame (244-295) and write clean-plate masks.

pose = spout tip (x, y), 'up' angle (deg, 0 = upright, bottle bottom->spout), body width W (px)
usage: bottle_pose.py FRAMES_DIR OUT_JSON MASK_OUT_DIR
"""
import sys, os, json, glob, cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import masks

src, out, mdir = sys.argv[1:4]
os.makedirs(mdir, exist_ok=True)
files = sorted(glob.glob(src + '/*.png'))
F0, F1 = 244, 295
TRANS = (267, 271)        # bottle swung upright: masks unreliable, interpolate pose
raw = {}
stove = {}
for n in range(F0, F1 + 1):
    im = cv2.imread(files[n - 1])
    m = masks.bottle_mask(im, n)
    # stove = largest red blob (target of the pour)
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    red = (((h[..., 0] <= 8) | (h[..., 0] >= 170)) & (h[..., 1] > 120) & (h[..., 2] > 60)).astype(np.uint8)
    k, lab, st, c = cv2.connectedComponentsWithStats(red, 8)
    if k > 1:
        i = 1 + int(np.argmax(st[1:, 4])); x, y, w, hh, _ = st[i]
        stove[n] = (float(x + w / 2), float(y))      # top-centre of the red can wall
    if not m.any() or (TRANS[0] <= n <= TRANS[1]):
        continue
    ys, xs = np.where(m); P = np.stack([xs, ys], 1).astype(float)
    c0 = P.mean(0); w_, v = np.linalg.eigh(np.cov((P - c0).T)); ax = v[:, 1]
    if ax[1] > 0: ax = -ax
    ang = np.degrees(np.arctan2(ax[0], -ax[1]))
    up = ang if ang < 25 else ang - 180          # pouring: spout points down-left
    u = np.array([np.sin(np.radians(up)), -np.cos(np.radians(up))])
    proj = (P - c0) @ u
    tipcand = P[proj > np.percentile(proj, 99.7)]
    tip = tipcand.mean(0)
    perp = (P - c0) @ np.array([-u[1], u[0]])
    W = float(np.percentile(perp, 98) - np.percentile(perp, 2))
    raw[n] = dict(tip=tip.tolist(), up=float(up), W=W)

frames = list(range(F0, F1 + 1))
known = sorted(raw)
def interp(key, n, idx=None):
    xs = np.array(known); vals = np.array([raw[k][key] if idx is None else raw[k][key][idx] for k in known])
    return float(np.interp(n, xs, vals))
pose = {}
for n in frames:
    pose[n] = dict(tip=[interp('tip', n, 0), interp('tip', n, 1)], up=interp('up', n), W=interp('W', n))
# smooth (separately on each side of the swing)
def smooth(seg):
    out = {}
    for n in seg:
        win = [k for k in seg if abs(k - n) <= 3]
        out[n] = dict(tip=list(np.mean([pose[k]['tip'] for k in win], 0)), up=float(np.mean([pose[k]['up'] for k in win])),
                      W=float(np.median([pose[k]['W'] for k in win])))
    return out
sm = {}
sm.update(smooth([n for n in frames if n < TRANS[0]]))
sm.update(smooth([n for n in frames if n > TRANS[1]]))
for n in range(TRANS[0], TRANS[1] + 1):
    a, b = TRANS[0] - 1, TRANS[1] + 1
    t = (n - a) / (b - a); t = t * t * (3 - 2 * t)
    sm[n] = dict(tip=list((1 - t) * np.array(sm[a]['tip']) + t * np.array(sm[b]['tip'])),
                 up=(1 - t) * sm[a]['up'] + t * sm[b]['up'], W=(1 - t) * sm[a]['W'] + t * sm[b]['W'])
for n in frames:
    sm[n]['stove'] = stove.get(n)
    sm[n]['pour'] = bool(sm[n]['up'] < -60)
json.dump({str(k): v for k, v in sm.items()}, open(out, 'w'), indent=0)

# clean-plate masks: old bottle (dilated) + old pour stream
for n in frames:
    im = cv2.imread(files[n - 1])
    m = masks.bottle_mask(im, n).astype(np.uint8)
    if TRANS[0] - 1 <= n <= TRANS[1] + 1:
        # swing frames: union of neighbours' masks, generously grown
        for k in (n - 2, n + 2):
            m |= masks.bottle_mask(cv2.imread(files[k - 1]), k).astype(np.uint8)
        m = cv2.dilate(m, np.ones((41, 41), np.uint8))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    p = sm[n]
    if p['pour'] and p['stove'] is not None:
        tip = tuple(int(v) for v in p['tip']); tgt = (int(p['stove'][0]), int(p['stove'][1]) + 20)
        cv2.line(m, tip, tgt, 1, 16)
    cv2.imwrite(os.path.join(mdir, '%04d.png' % n), m * 255)
print({n: (np.round(sm[n]['tip']).astype(int).tolist(), round(sm[n]['up']), round(sm[n]['W'])) for n in frames[::3]})
