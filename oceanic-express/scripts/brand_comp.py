"""Paint the Just KnowIt signs into rendered frames.  brand_comp.py FRAMES_DIR MASK_DIR OUT_DIR SHOT...   (frames without a visible sign are linked unchanged)
The light on each sign is read from the tram's own paint underneath it: median-smoothed so old lettering and coach lines vanish but shade, water light and fog remain."""
import cv2, numpy as np, sys, os, glob
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
lin = lambda x: np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4); enc = lambda x: np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055)
AIR = (1.00, .93, .84); WATER = (.80, 1.0, .90)        # RGB tint of the light
RED = np.array([.56, .010, .016]); INK = np.array([.86, .84, .80])
def paint(im, m, sea, gain):
    """im BGR uint8, m = (lettering, sign, clearness of the water) 0..1"""
    L = lin(im[..., ::-1].astype(np.float32)/255); a, ink, T = m[..., 1], m[..., 2]/np.maximum(m[..., 1], 1e-3), m[..., 0]; ink = np.clip(ink, 0, 1); lum = L@np.array([.2126, .7152, .0722]); out = L.copy(); tint = np.array(WATER if sea else AIR)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .02).astype(np.uint8))
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if ar < 12: continue
        k = max(3, int(min(h, w)*.30)); p = 2*k; ys, xs = slice(max(y-p, 0), y+h+p), slice(max(x-p, 0), x+w+p); q = (lab[ys, xs] == i); c = lum[ys, xs]; good = (q & (a[ys, xs] > .6)).astype(np.float32)
        if good.sum() < 6: good = q.astype(np.float32)
        med = float(np.median(c[good > 0])); c = np.clip(c, 0, med*2.2); s = cv2.GaussianBlur(c*good, (0, 0), k)/np.maximum(cv2.GaussianBlur(good, (0, 0), k), 1e-3); s = np.where(good.any(), s, med)
        A = (a[ys, xs]*q)[..., None]; I = ink[ys, xs][..., None]; t = T[ys, xs][..., None]; sh = np.clip(s*gain, .02, 1.15)[..., None]; col = (RED*(1-I)+INK*I)*sh*tint; fogc = np.array([.03, .22, .22])*np.clip(med*gain, .1, 1); col = col*t+fogc*(1-t); O = out[ys, xs]; out[ys, xs] = O*(1-A)+col*A
    g = np.random.default_rng(int(im[0, 0, 0])+im.shape[0]).normal(0, .006, im.shape[:2])[..., None]*(a[..., None] > .02); return (np.clip(enc(np.clip(out, 0, 1))+g, 0, 1)*255+.5).astype(np.uint8)[..., ::-1]
GAIN = dict(s00a=4.2, s00b=4.2, s01a=5., s05=5., s03=5., s04=4.2); SEA = {'s01b', 's06', 's07', 's08', 's11'}
def one(j):
    src, mk, dst, s, f = j; p = f"{src}/{s}/f_{f:05d}.jpg"; q = f"{dst}/{s}/f_{f:05d}.jpg"; m = cv2.imread(f"{mk}/{s}/m_{f:05d}.png", -1)
    if os.path.lexists(q): os.remove(q)
    if m is None or m.max() == 0: os.symlink(os.path.abspath(p), q); return 0
    im = cv2.imread(p)
    if im.shape[:2] != m.shape[:2]: im = cv2.resize(im, m.shape[1::-1], interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(q, paint(im, m.astype(np.float32)/65535, s in SEA, GAIN.get(s, 3.6)), [cv2.IMWRITE_JPEG_QUALITY, 95]); return 1
if __name__ == "__main__":
    src, mk, dst = sys.argv[1:4]
    for s in sys.argv[4:]:
        os.makedirs(f"{dst}/{s}", exist_ok=True); F = sorted(int(os.path.basename(p)[2:7]) for p in glob.glob(f"{src}/{s}/f_?????.jpg"))
        with ThreadPoolExecutor(4) as e: print(s, len(F), "frames,", sum(e.map(one, [(src, mk, dst, s, f) for f in F])), "with a sign", flush=True)
