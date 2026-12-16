"""Re-label the two soda cans (frames 1-57) with an original energy-drink design.

Each can gets a hand-measured cylinder on one keyframe; the can is then tracked through the
shot with SIFT + RANSAC homographies (falling back to optical-flow chaining), the design is
warped onto it, and lit with the original can's own shading.

Only the can wall between the shoulder and the cut line changes; lids and the cut-off bottom
rings (which become the stove) keep their original look.
"""
import cv2, numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont

FONTS = os.environ.get('FONTS', '/tmp/claude-0/s/938365207597/scratchpad/fonts')

# keyframe cylinders: level 0 = shoulder (lid edge), level 1 = cut line
#   curve(level) : x = xc + r*u,  y = ye + b*sqrt(1-u^2)
#   theta0 : rotation of the design so both keyframes of the same can agree
#   kmask_x: x-range of the can's visible pixels on its keyframe (to keep SIFT off the other can)
CANS = {
    'backA': dict(key=10, frames=(1, 38), theta0=0.0, kmask_x=(40, 186),
                  sh=dict(xc=150, r=80, ye=417, b=30), cut=dict(xc=165, r=68, ye=644, b=27)),
    'backB': dict(key=46, frames=(39, 57), theta0=-0.76, kmask_x=(0, 720),
                  sh=dict(xc=298, r=116, ye=278, b=24), cut=dict(xc=306, r=103, ye=548, b=34)),
    'frontA': dict(key=4, frames=(1, 13), theta0=0.41, kmask_x=(185, 720),
                   sh=dict(xc=323, r=128, ye=405, b=27), cut=dict(xc=335, r=105, ye=685, b=36)),
    'front': dict(key=22, frames=(14, 42), theta0=-0.3, kmask_x=(0, 720),
                  sh=dict(xc=362, r=192, ye=292, b=105), cut=dict(xc=358, r=154, ye=658, b=92)),
}
ORDER = ['backA', 'backB', 'frontA', 'front']   # paint far can first


def level_maps(shape, sh, cut):
    """Per-pixel (u, level) for a perspective-tapered cylinder."""
    H, W = shape
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (y - sh['ye']) / (cut['ye'] - sh['ye'])
    for _ in range(8):
        tc = np.clip(t, -0.5, 1.5)
        xc = sh['xc'] + tc * (cut['xc'] - sh['xc']); r = sh['r'] + tc * (cut['r'] - sh['r'])
        u = (x - xc) / r
        s = np.sqrt(np.clip(1 - u ** 2, 0, 1))
        t = (y - sh['ye'] - sh['b'] * s) / ((cut['ye'] - sh['ye']) + (cut['b'] - sh['b']) * s)
    return u, t


def design(w=2620, h=1000):
    """Original 'TOOFAN' energy-drink label. x spans theta -pi..pi (full wrap), y spans level 0..1."""
    img = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(img)
    for yy in range(h):                       # deep violet gradient
        k = yy / h
        d.line([(0, yy), (w, yy)], fill=(int(58 - 18 * k), int(22 - 8 * k), int(112 - 30 * k)))
    # diagonal speed streaks
    for i in range(-8, 32):
        x0 = i * 90
        d.polygon([(x0, h), (x0 + 30, h), (x0 + 330, 0), (x0 + 300, 0)], fill=(70, 30, 132))
    gold = (247, 184, 28)
    d.rectangle([0, 34, w, 46], fill=gold); d.rectangle([0, h - 52, w, h - 40], fill=gold)
    cx = w // 2
    # lightning bolt
    bolt = [(cx + 60, 150), (cx - 120, 520), (cx - 10, 520), (cx - 90, 860), (cx + 150, 430), (cx + 30, 430), (cx + 120, 150)]
    d.polygon(bolt, fill=gold)
    # name
    f = ImageFont.truetype(f'{FONTS}/Anton-Regular.ttf', 205)
    txt = 'TOOFAN'
    bb = d.textbbox((0, 0), txt, font=f)
    tx, ty = cx - (bb[2] - bb[0]) // 2 - bb[0], 360 - bb[1]
    for dx in range(-8, 9, 4):
        for dy in range(-8, 9, 4):
            d.text((tx + dx, ty + dy), txt, font=f, fill=(30, 10, 60))
    d.text((tx, ty), txt, font=f, fill=(255, 255, 255))
    fh = ImageFont.truetype(f'{FONTS}/NotoSansDevanagari.ttf', 110)
    try:
        fh.set_variation_by_name('Bold')
    except Exception:
        pass
    ht = 'तूफ़ान'
    bb = d.textbbox((0, 0), ht, font=fh)
    d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], 165 - bb[1]), ht, font=fh, fill=gold)
    fs = ImageFont.truetype(f'{FONTS}/Anton-Regular.ttf', 74)
    st = 'ENERGY DRINK'
    bb = d.textbbox((0, 0), st, font=fs)
    d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], 700 - bb[1]), st, font=fs, fill=gold)
    return np.asarray(img)[..., ::-1].astype(np.float32) / 255.0


def keyframe_assets(shape, can):
    u, t = level_maps(shape, can['sh'], can['cut'])
    region = (np.abs(u) <= 1.12) & (t >= -0.04) & (t <= 1)
    tex = design()
    th, tw = tex.shape[:2]
    theta = np.arcsin(np.clip(u, -1, 1)) + can.get('theta0', 0.0)
    theta = (theta + np.pi) % (2 * np.pi) - np.pi
    mx = ((theta / (2 * np.pi) + 0.5) * (tw - 1)).astype(np.float32)
    my = (np.clip(t, 0, 1) * (th - 1)).astype(np.float32)
    alb = cv2.remap(tex, mx, my, cv2.INTER_LINEAR)
    alb[~region] = 0
    return alb, region.astype(np.float32)


class Tracker:
    def __init__(self, files):
        self.files = files
        self.sift = cv2.SIFT_create(4000)
        self.bf = cv2.BFMatcher(cv2.NORM_L2)
        self.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def gray(self, n):
        return cv2.cvtColor(cv2.imread(self.files[n - 1]), cv2.COLOR_BGR2GRAY)

    def track(self, can):
        K = can['key']; a, b = can['frames']
        g0 = self.gray(K)
        u, tl = level_maps(g0.shape, can['sh'], can['cut'])
        kmask = ((np.abs(u) <= 0.95) & (tl >= 0.03) & (tl <= 0.93)).astype(np.uint8) * 255
        x0, x1 = can['kmask_x']; kmask[:, :x0] = 0; kmask[:, x1:] = 0
        kp0, des0 = self.sift.detectAndCompute(g0, kmask)
        Hs = {K: np.eye(3)}
        info = {}
        for direction in (1, -1):
            prev = K
            n = K + direction
            while a <= n <= b:
                g = self.gray(n)
                pred = Hs[prev]
                pm = cv2.warpPerspective(kmask, pred, g.shape[::-1])
                pm = cv2.dilate(pm, np.ones((61, 61), np.uint8))
                H = None; ninl = 0
                kp, des = self.sift.detectAndCompute(g, pm)
                if des is not None and len(kp) > 10:
                    ms = self.bf.knnMatch(des0, des, k=2)
                    good = [m for m, m2 in (x for x in ms if len(x) == 2) if m.distance < 0.75 * m2.distance]
                    if len(good) >= 12:
                        src = np.float32([kp0[m.queryIdx].pt for m in good]); dst = np.float32([kp[m.trainIdx].pt for m in good])
                        H, inl = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
                        ninl = int(inl.sum()) if inl is not None else 0
                        if ninl < 15: H = None
                # flow-chained prediction from the previous frame
                gp = self.gray(prev)
                F = self.dis.calc(gp, g, None)
                pmp = cv2.warpPerspective(kmask, Hs[prev], g.shape[::-1]) > 0
                ys, xs = np.where(pmp)
                Hflow = Hs[prev]
                if len(xs) > 50:
                    idx = np.random.default_rng(0).choice(len(xs), min(3000, len(xs)), replace=False)
                    src = np.float32(np.stack([xs[idx], ys[idx]], 1))
                    dst = src + F[ys[idx], xs[idx]]
                    Hf, _ = cv2.findHomography(src, dst, cv2.RANSAC, 2.0)
                    if Hf is not None: Hflow = Hf @ Hs[prev]
                if H is not None:
                    reg_pts = np.float32(np.stack(np.where(kmask > 0)[::-1], 1)[::97]).reshape(-1, 1, 2)
                    d = np.linalg.norm(cv2.perspectiveTransform(reg_pts, H) - cv2.perspectiveTransform(reg_pts, Hflow), axis=2).mean()
                    if d > 18:          # SIFT jumped (e.g. onto the other, identical can)
                        H = None; ninl = -int(d)
                if H is None:
                    H = Hflow
                Hs[n] = H / H[2, 2]; info[n] = ninl
                prev = n; n += direction
        # temporal smoothing of the projected corners
        h, w = g0.shape
        pts = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
        frames = sorted(Hs)
        C = np.array([cv2.perspectiveTransform(pts, Hs[f]).reshape(-1) for f in frames])
        Cs = C.copy()
        for i in range(len(frames)):
            lo, hi = max(0, i - 2), min(len(frames), i + 3)
            Cs[i] = C[lo:hi].mean(0)
        out = {}
        for i, f in enumerate(frames):
            out[f] = cv2.getPerspectiveTransform(pts.reshape(-1, 2), Cs[i].reshape(-1, 2).astype(np.float32))
        return out, info


def apply(im, assets, H):
    """Composite one can's new label onto frame im (BGR uint8) in place, using homography H."""
    alb, reg = assets
    Hh, W = im.shape[:2]
    a = cv2.warpPerspective(alb, H, (W, Hh), flags=cv2.INTER_LINEAR)
    r = cv2.warpPerspective(reg, H, (W, Hh), flags=cv2.INTER_LINEAR)
    if r.max() < 0.5:
        return im
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.int16)
    Hu, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    redp = ((Hu <= 10) | (Hu >= 165)) & (S > 70) & (V > 30)
    whitep = (S < 95) & (V > 120)
    r8 = redp.astype(np.uint8)
    L = 41
    def side(kshape, anchor):
        return cv2.dilate(r8, np.ones(kshape, np.uint8), anchor=anchor) > 0
    lft = side((1, L), (L - 1, 0)); rgt = side((1, L), (0, 0))
    up = side((L, 1), (0, L - 1)); dn = side((L, 1), (0, 0))
    enclosed = (lft & rgt) | (up & dn)
    whitep = whitep & enclosed
    paint = (redp | whitep) & (r > 0.5)
    paint = cv2.morphologyEx(paint.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    if paint.sum() < 50:
        return im
    f = im.astype(np.float32)
    Rch = f[..., 2]; spec = np.minimum(f[..., 0], f[..., 1])
    logo = (whitep & paint).astype(np.uint8)
    # shading from the red channel with the old logo painted out
    R8 = np.clip(Rch, 0, 255).astype(np.uint8)
    Rin = cv2.inpaint(R8, logo, 7, cv2.INPAINT_TELEA).astype(np.float32)
    spin = cv2.inpaint(np.clip(spec, 0, 255).astype(np.uint8), logo, 7, cv2.INPAINT_TELEA).astype(np.float32)
    shade = np.clip(Rin / 200.0, 0, 1.7)[..., None]
    gloss = np.clip(spin - 55, 0, 255)[..., None] * 0.9
    new = a * shade * 255 + gloss
    m = cv2.GaussianBlur(paint.astype(np.float32), (3, 3), 0)[..., None] * np.clip(r, 0, 1)[..., None]
    out = f * (1 - m) + new * m
    im[:] = np.clip(out, 0, 255).astype(np.uint8)
    return im


if __name__ == '__main__':
    import sys, glob, pickle
    src, out = sys.argv[1:3]
    files = sorted(glob.glob(src + '/*.png'))
    tr = Tracker(files)
    res = {}
    for name in ORDER:
        Hs, info = tr.track(CANS[name])
        res[name] = Hs
        print(name, 'sift inliers per frame:', {k: info[k] for k in sorted(info)})
    pickle.dump(res, open(out, 'wb'))
