"""Second pass over the caption removal.

The temporal fill (decaption.py) restores real texture on static backgrounds, but
where a moving object (pin, table leg, stove) crosses the caption it can paste in a
copy of that object from another frame.  Here each frame also gets a spatial
inpaint of only the glyphs and their soft shadow (xphoto FSR), which cannot invent
objects.  Where the temporal result's local mean colour disagrees with the spatial
one, the spatial result is used; elsewhere the textured temporal fill stays.
Fine grain is added back to the spatial parts so they don't look smeared.

usage: decap_fix.py FRAMES_DIR MASK_DIR TEMPORAL_DIR OUT_DIR FIRST LAST   (1-based, inclusive)"""
import os, sys
import cv2
import numpy as np

src, mdir, tdir, dst = sys.argv[1:5]
F0, F1 = int(sys.argv[5]), int(sys.argv[6])
os.makedirs(dst, exist_ok=True)
cv2.setNumThreads(1)
Y0, Y1 = 760, 1160
rng = np.random.default_rng(7)


def sm(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


for n in range(F0, F1 + 1):
    name = f'{n:04d}.png'
    orig = cv2.imread(os.path.join(src, name))
    temp = cv2.imread(os.path.join(tdir, name))
    mp = os.path.join(mdir, name)
    m = cv2.imread(mp, 0) if os.path.exists(mp) else None
    if m is None or not m.any():
        cv2.imwrite(os.path.join(dst, name), temp)
        continue
    o, t = orig[Y0:Y1], temp[Y0:Y1]
    g = (m[Y0:Y1] > 0).astype(np.uint8)
    tight = cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    sp = o.copy()
    ys_, xs_ = np.nonzero(tight)
    a0, a1 = max(0, ys_.min() - 40), min(o.shape[0], ys_.max() + 41)
    b0, b1 = max(0, xs_.min() - 40), min(o.shape[1], xs_.max() + 41)
    crop = o[a0:a1, b0:b1].copy(); res = crop.copy()
    alg = cv2.xphoto.INPAINT_FSR_BEST if os.environ.get('FSR') == 'best' else cv2.xphoto.INPAINT_FSR_FAST
    cv2.xphoto.inpaint(crop, ((1 - tight[a0:a1, b0:b1]) * 255).astype(np.uint8), res, alg)
    sp[a0:a1, b0:b1] = res
    # grain for the spatially filled pixels, matched to the local texture strength
    of = o.astype(np.float32)
    hp = of - cv2.GaussianBlur(of, (0, 0), 2)
    known = (1 - cv2.dilate(tight, np.ones((9, 9), np.uint8))).astype(np.float32)
    var = cv2.GaussianBlur(hp.var(axis=2) * known, (0, 0), 25) / np.maximum(cv2.GaussianBlur(known, (0, 0), 25), 1e-3)
    sd = np.sqrt(np.maximum(var, 0))[..., None]
    noise = cv2.GaussianBlur(rng.standard_normal(o.shape).astype(np.float32), (0, 0), 0.8) * 1.6
    spf = sp.astype(np.float32) + noise * sd * 0.8 * tight[..., None]
    # where does the temporal fill disagree with the spatial one?
    tf = t.astype(np.float32)
    d = np.abs(cv2.GaussianBlur(tf, (0, 0), 4) - cv2.GaussianBlur(spf, (0, 0), 4)).max(axis=2)
    w = sm(d, 18, 34)
    w = cv2.dilate(w, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    w = cv2.GaussianBlur(w, (0, 0), 3)[..., None]
    out = tf * (1 - w) + spf * w
    full = temp.copy()
    full[Y0:Y1] = np.clip(out, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(dst, name), full)
    print(n, round(float(w.mean()), 4), flush=True)
