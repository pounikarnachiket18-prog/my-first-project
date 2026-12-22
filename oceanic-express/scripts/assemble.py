"""Rendered scene frames → one continuous plate sequence (cuts, dissolve, rising-water wipe).  usage: assemble.py FRAMES_DIR PLATES_DIR WIDTH HEIGHT [FRAME_COUNT]"""
import cv2, numpy as np, os, sys, glob, bisect
from concurrent.futures import ThreadPoolExecutor
src, dst, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dst, exist_ok=True); N = int(sys.argv[5]) if len(sys.argv) > 5 else 2136
CUTS = [(0, "s00a"), (52, "s00b"), (96, "s01a"), (148, "s01b"), (351, "s02"), (540, "s03"), (689, "s04"), (881, "s05"), (1035, "s06"), (1246, "s07"), (1577, "s08"), (1870, "s10a"), (2020, "s10b"), (2062, "s11")]
IDX = {s: sorted(int(os.path.basename(p)[2:7]) for p in glob.glob(f"{src}/{s}/f_?????.jpg")) for _, s in CUTS}
def get(s, f):
    L = IDX[s]; i = max(bisect.bisect_right(L, f)-1, 0); im = cv2.imread(f"{src}/{s}/f_{L[i]:05d}.jpg"); return cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4 if W > im.shape[1] else cv2.INTER_AREA).astype(np.float32)
sm = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1))
def wipe(a, b, f):
    """Sea water fills the carriage from the floor up: moving waterline, meniscus, tint below, foam and drops."""
    t = f/30; k = float(sm(1995, 2024, f)); y, x = np.mgrid[0:H, 0:W].astype(np.float32); u = x/W; line = H*(1.08-1.20*k) + H*(.016*np.sin(u*7+t*7)+.010*np.sin(u*15-t*9.5)+.006*np.sin(u*31+t*13)); d = (y-line)/H
    m = np.clip(d*H/3+.5, 0, 1)[..., None]; out = a*(1-m)+b*m; men = np.exp(-(d/.0035)**2)[..., None]; out = out*(1-.35*np.exp(-((d-.012)/.012)**2)[..., None])+men*np.array([235, 245, 225])*.75
    r = np.random.default_rng(f//2); n = np.zeros((H//4, W//4), np.float32); X = r.random(1500); Y = np.interp(X, u[0], line[0])/H + r.exponential(.018, 1500)*r.choice([1, 1, 1, -1], 1500); g = (Y > 0) & (Y < 1); np.add.at(n, ((Y[g]*(H//4)).astype(int), (X[g]*(W//4)).astype(int)), r.random(g.sum())); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.1), (W, H)); return out+np.clip(n*1.5, 0, .85)[..., None]*(np.array([240, 246, 236])-out)*float(np.sin(np.pi*np.clip((f-1993)/33, 0, 1)))
def one(f):
    s = CUTS[bisect.bisect_right([c for c, _ in CUTS], f)-1][1]
    if 1230 <= f <= 1262: k = float(sm(1230, 1262, f)); im = get("s06", f)*(1-k)+get("s07", f)*k
    elif 1995 <= f <= 2025: im = wipe(get("s10a", f), get("s10b", f), f)
    else: im = get(s, f)
    if 144 <= f < 148: k = (f-143)/5; im = im*(1-k*.55)+np.array([225, 222, 215])*k*.55
    cv2.imwrite(f"{dst}/p_{f:05d}.jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
if __name__ == "__main__":
    miss = [s for c, s in CUTS if c < N and not IDX[s]]; assert not miss, f"no frames for {miss}"
    with ThreadPoolExecutor(4) as e: list(e.map(one, range(N)))
    print("plates", len(glob.glob(dst+"/p_*.jpg")))
