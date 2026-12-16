"""Detect burned-in captions (white text + black outline) and write a per-frame mask."""
import sys, glob, os, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
Y0, Y1 = 820, 1060
stats = []
for f in sorted(glob.glob(src + '/*.png')):
    im = cv2.imread(f)
    band = im[Y0:Y1].astype(np.int16)
    mn, mx = band.min(2), band.max(2)
    white = ((mn > 185) & (mx - mn < 45)).astype(np.uint8)
    dark = (mx < 70).astype(np.uint8)
    # outline: dark pixels within 4px of white
    ring = cv2.dilate(white, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8)
    keep = np.zeros_like(white)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 12 or h > 70 or w > 400: continue
        comp = (lab[max(0,y-4):y+h+4, max(0,x-4):x+w+4] == i).astype(np.uint8)
        ringc = cv2.dilate(comp, np.ones((7, 7), np.uint8)) - comp
        d = dark[max(0,y-4):y+h+4, max(0,x-4):x+w+4]
        frac = (d * ringc).sum() / max(1, ringc.sum())
        if frac > 0.45: keep[lab == i] = 1
    # merge glyphs into lines; keep rows that hold several glyphs
    m = np.zeros(im.shape[:2], np.uint8)
    if keep.sum() > 150:
        m[Y0:Y1] = keep
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    cv2.imwrite(os.path.join(dst, os.path.basename(f)), m * 255)
    ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
    stats.append((os.path.basename(f), int(m.sum() / 255), (ys.min(), ys.max(), xs.min(), xs.max()) if len(ys) else None))
for s in stats[::15]: print(s)
print('frames without caption:', [s[0] for s in stats if s[1] == 0][:40])
