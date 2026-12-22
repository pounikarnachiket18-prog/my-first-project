"""Estimate missing in-between frames by optical flow, so a partly rendered shot plays at 30 fps.
usage: interpolate.py FRAMES_DIR OUT_DIR FIRST LAST SHOT...   (real frames are linked, never altered)
Do not use on s01a or s05: the falling cars move too far between frames and smear; those play from real frames only."""
import cv2, numpy as np, os, sys, glob, bisect
from concurrent.futures import ThreadPoolExecutor
src, dst, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); cv2.setNumThreads(1); SOFT = bool(os.environ.get('SOFT'))
def flow(a, b):
    s = lambda i: cv2.cvtColor(cv2.resize(i, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(s(a), s(b), None); return cv2.resize(cv2.GaussianBlur(f, (0, 0), 1.5), (a.shape[1], a.shape[0]))*2
def tidy(F, G):
    """Where forward and backward motion disagree (smooth water, light shafts), use the surrounding reliable motion instead."""
    H, W = F.shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32); B = cv2.remap(G, x+F[..., 0], y+F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ok = (np.linalg.norm(F+B, axis=-1) < 1.5+.05*np.linalg.norm(F, axis=-1)).astype(np.float32); s = lambda a: cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W//8, H//8), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H))
    m = s(F*ok[..., None])/(s(ok)[..., None]+1e-3); k = cv2.GaussianBlur(cv2.erode(ok, np.ones((5, 5))), (0, 0), 4)[..., None]; return F*k+m*(1-k)
def pair(s, i, j):
    p = lambda f: f"{src}/{s}/f_{f:05d}.jpg"; o = lambda f: f"{dst}/{s}/f_{f:05d}.jpg"; need = [f for f in range(i+1, j) if not os.path.exists(o(f))]
    if not need: return
    a, b = cv2.imread(p(i)), cv2.imread(p(j)); F, G = flow(a, b), flow(b, a); F, G = tidy(F, G), tidy(G, F); H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    for f in need:
        t = (f-i)/(j-i); u = cv2.remap(a, x-t*F[..., 0], y-t*F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); v = cv2.remap(b, x-(1-t)*G[..., 0], y-(1-t)*G[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        d = np.clip(cv2.GaussianBlur(np.abs(u-v).mean(-1), (0, 0), 2)/40, 0, 1)[..., None]; w = t if SOFT else t*(1-d)+(t > .5)*d if t != .5 else t      # where the two disagree, trust the nearer real frame (or cross-fade, for soft water shots)
        cv2.imwrite(o(f), np.clip(u*(1-w)+v*w, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
jobs = []
for s in sys.argv[5:]:
    os.makedirs(f"{dst}/{s}", exist_ok=True); L = sorted(int(os.path.basename(p)[2:7]) for p in glob.glob(f"{src}/{s}/f_?????.jpg"))
    L = [f for f in L if A <= f <= B]
    for f in L:
        q = f"{dst}/{s}/f_{f:05d}.jpg"
        if not os.path.islink(q):
            if os.path.exists(q): os.remove(q)
            os.symlink(os.path.abspath(f"{src}/{s}/f_{f:05d}.jpg"), q)
    jobs += [(s, i, j) for i, j in zip(L, L[1:]) if j-i > 1]
with ThreadPoolExecutor(4) as e: list(e.map(lambda k: pair(*k), jobs))
print("interpolated", len(jobs), "gaps")
