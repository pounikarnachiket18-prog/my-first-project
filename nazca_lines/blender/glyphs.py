"""The figures on the pampa as one continuous line each, traced from aerial photographs (bird: Diego Delso, CC BY-SA). Writes textures/lines.png.
usage: glyphs.py (python with numpy and OpenCV)"""
import os, numpy as np, cv2
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIRD = [(38,346),(300,352),(533,358),(545,345),(560,338),(590,345),(612,348),(612,335),(509,112),(512,104),(522,104),(527,112),(632,340),(645,342),(650,332),(577,180),(583,172),(595,172),(602,182),(672,330),(684,336),(689,326),(643,222),(650,214),(660,217),(706,330),(720,336),(730,326),(724,262),(730,255),(737,260),(736,308),(743,313),(751,308),(747,262),(753,257),(760,262),(760,310),(768,317),(776,312),(774,266),(781,260),(789,266),(791,312),(780,326),(762,331),(766,338),(810,343),(925,330),(931,337),(925,343),(815,352),(811,360),(820,367),(990,350),(1000,355),(994,362),(830,378),(820,384),(826,391),(1140,358),(1150,366),(1140,373),(830,403),(823,409),(830,415),(1018,395),(1027,401),(1018,407),(840,424),(833,430),(842,436),(958,421),(967,428),(958,436),(835,446),(795,454),(793,461),(803,464),(845,480),(851,490),(843,500),(808,474),(802,481),(836,507),(834,516),(822,514),(804,495),(794,500),(818,522),(816,535),(806,535),(772,505),(764,485),(753,440),(722,437),(717,445),(736,530),(735,540),(722,540),(697,420),(690,414),(683,420),(716,600),(712,611),(702,608),(668,425),(662,421),(658,428),(707,695),(703,704),(697,698),(644,420),(636,410),(545,378),(533,373),(300,370),(38,360)]
def smooth(p, n=3, closed=False):
    p = np.array(p, float)
    for _ in range(n): a, b = p[:-1], p[1:]; q = np.empty((2 * len(a), 2)); q[0::2] = a * .78 + b * .22; q[1::2] = a * .22 + b * .78; p = np.vstack([p[:1], q, p[-1:]])
    return p
def place(p, mpp, at, rot):
    """photo pixels -> metres on the ground: centre at `at`, turned by rot degrees."""
    p = np.array(p, float); c = (p.min(0) + p.max(0)) / 2; q = (p - c) * mpp * [1, -1]; a = np.radians(rot); return q @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + at
def split(a): a = np.asarray(a, float); k = np.isnan(a[:, 0]); return [q for q in np.split(a, np.flatnonzero(k)) for q in [q[~np.isnan(q[:, 0])]] if len(q) > 1]
def lay(L, mpp, at, rot):
    """several strokes in photo pixels (y down) -> metres on the ground."""
    A = np.vstack(L); c = (A.min(0) + A.max(0)) / 2; a = np.radians(rot); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); return [((q - c) * mpp * [1, -1]) @ R + at for q in L]
def finger(a, b, w):
    """there and back along a finger from a to b, w wide."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w / 2; return [a + n, b + n - d * w * .4, b + d * .1 * w, b - n - d * w * .4, a - n]
def ring(x, y, r, n=26): t = np.linspace(0, 2 * np.pi, n); return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)
def condor():
    h = [(.5, -62), (.7, -33), (3.6, -31), (4.4, -27), (2.8, -22.5), (2.6, -13), (7, -13.5), (30, -20), (55, -23), (58, -20)]
    for i, x in enumerate(np.linspace(54, 11, 8)): L = 25 - 1.1 * i; h += finger((x, -17 + (54 - x) * .10), (x + 3.5 - i * .3, -17 + L + (54 - x) * .10), 3.3)[::-1]
    h += [(6, 6), (6, 16), (12, 19)] + finger((14, 20), (21, 18), 2.2)[3:0:-1] + [(15, 21.5)] + finger((15, 23), (22, 25), 2.2)[3:0:-1] + [(13, 24)] + finger((12, 25), (15, 32), 2.2)[3:0:-1] + [(9, 23.5), (4.5, 21), (4, 27)]
    for x in (10., 5., 0.): h += finger((x * .8, 31), (x * 1.5, 56 - x * .5), 3.4)[::-1] if x else [(1.7, 31), (1.7, 55), (0, 56.5)]
    h = np.array([np.array(q, float) for q in h]); return [np.vstack([h, (h * [-1, 1])[::-1]])]
def dog():
    o = [(-24, -9)] + finger((-24, -9), (-31, -27), 2.4)[3:0:-1] + [(-21, -10), (6, -10), (9, -14), (11, -21), (13, -15), (15, -21), (17, -15), (27, -12.5), (28, -10.5), (19, -9.5), (27, -8), (26, -6), (15, -5), (12, -1)]
    for x, d in ((9, 2), (3, 0), (-15, 1), (-21, -1)): o += [(x + 1.3, 0), (x + d + 1.3, 17)] + finger((x + d + 1, 18), (x + d + 6, 19.5), 1.5)[3:0:-1] + finger((x + d + .4, 20), (x + d + 4, 23.5), 1.5)[3:0:-1] + finger((x + d - .8, 20), (x + d - .4, 25), 1.5)[3:0:-1] + [(x + d - 1.4, 17), (x - 1.4, 0)]
    return [np.array(o + [(-24, -2), (-24, -9)], float)]
def astronaut():
    o = [(-1.6, -8.6), (-4.2, -9.5), (-5.6, -13), (-4.2, -16.6), (0, -18), (4.2, -16.6), (5.6, -13), (4.2, -9.5), (1.6, -8.6), (2.2, -7.6), (5, -7), (6.6, -4), (7.2, 3), (8.2, 5), (6.6, 6), (5.2, 4), (4.6, -2), (4.4, 6), (4.2, 15.5), (7.6, 17), (7.4, 18.6), (.9, 18.4), (.7, 8), (-.7, 8), (-.9, 18.4), (-7.4, 18.6), (-7.6, 17), (-4.2, 15.5), (-4.4, 6), (-4.6, -2), (-7.5, -7.5), (-9.6, -14), (-10.6, -16.5), (-8.8, -17), (-7.8, -14.5), (-6, -9), (-4, -6.6), (-2.2, -7.6), (-1.6, -8.6)]
    return [np.array(o, float), ring(-2.1, -13.2, 1.3), ring(2.1, -13.2, 1.3), np.array([(-1.4, -10.4), (1.4, -10.4)], float)]
TR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/textures/"
F = {n: split(np.load(TR + n + ".npy")) for n in ("spider", "monkey")}
FIG = dict(bird=(lay([smooth(BIRD)], .135, (0, 0), 90), .62), monkey=(lay(F["monkey"], .098, (-265, 190), -8), .72), spider=(lay(F["spider"], .082, (225, 215), 0), .60), condor=(lay([smooth(q, 2) for q in condor()], 1.08, (-20, 420), 14), .58), dog=(lay([smooth(q, 2) for q in dog()], 1.25, (250, -60), -18), .50), mark=([ring(110, 740, 80, 160)], 1.1), astronaut=(lay([smooth(q, 2) for q in astronaut()], 1.7, (-230, -70), 6), .60))     # metres; a little over life size so they read on a phone
BOX, PXF = 170., 4096                                                       # each figure has its own fine drawing, BOX metres square
SIZE, PX = 2400., 8192                                                       # the square of ground the straight lines cover
def centre(L): A = np.vstack(L); return (A.min(0) + A.max(0)) / 2
def drawing(L, w, seed, name=''):
    """R how far the stones are cleared, G height of the ground (.5 = level): a shallow furrow between two low banks of thrown-out stones, worn away in places."""
    from scipy.ndimage import zoom
    q = PXF; c = centre(L); m = q / BOX; im = np.full((q, q), 255, np.uint8)
    for p in L: u = np.stack([((p[:, 0] - c[0]) / BOX + .5) * q, (.5 - (p[:, 1] - c[1]) / BOX) * q], 1); cv2.polylines(im, [np.round(u * 16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4)
    d = cv2.distanceTransform(im, cv2.DIST_L2, 5) / m
    if name == "mark":                                                         # the stacked logo, its solid shapes cleared of stones, inside the ring
        g = cv2.imread(os.path.dirname(H) + "/konkan_aviation/assets/brand/jki_logo_white.png", -1)[..., 3]; y, x = np.where(g > 40); g = g[y.min():y.max() + 1, x.min():x.max() + 1]; W = round(140 * m); g = cv2.resize(g, (W, round(W * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_CUBIC); b = np.zeros((q, q), np.uint8); y0, x0 = (q - g.shape[0]) // 2 - round(4 * m), (q - W) // 2; b[y0:y0 + g.shape[0], x0:x0 + W] = g; b = (b > 128).astype(np.uint8); sd = (cv2.distanceTransform(1 - b, cv2.DIST_L2, 5) - cv2.distanceTransform(b, cv2.DIST_L2, 5)) / m; d = np.minimum(d, np.maximum(sd + w / 2, 0))
    r = np.random.default_rng(seed); nz = lambda k: zoom(r.normal(0, 1, (k, k)), q / k, order=1).astype(np.float32); near = nz(256); wear = np.clip(.80 + .22 * nz(28) + .12 * nz(110), .28, 1.); hw = w / 2 * (1 + .16 * nz(170)) + .035 * near; e = d + .05 * nz(1024); clear = np.clip((hw - e) / .10 + .5, 0, 1) * wear; bank = np.exp(-((e - hw - .13) / .15) ** 2) * wear * (1 + .35 * near); z = .5 - .30 * np.clip((hw - d) / .15 + .5, 0, 1) * wear + .42 * bank; return np.stack([np.zeros_like(d), np.clip(z, 0, 1), clear], -1)
def main():
    im = np.zeros((PX, PX), np.uint8); s = PX / SIZE; T = lambda p: np.round(np.stack([(p[:, 0] / SIZE + .5) * PX, (.5 - p[:, 1] / SIZE) * PX], 1) * 16).astype(np.int32); r = np.random.default_rng(3)
    line = lambda p, w, v: cv2.polylines(im, [T(np.asarray(p, float))], False, int(v), max(1, round(w * s)), cv2.LINE_AA, 4)
    for a, b, w, v in (((-1200, -330), (1200, 420), 1.5, 165), ((-1200, 640), (1200, -520), 1.2, 140), ((-700, -1200), (330, 1200), 1.4, 150), ((560, -1200), (150, 1200), 1.2, 135), ((-1200, 130), (1200, 235), 1., 115), ((-300, 1200), (-1200, -60), 1.3, 140), ((-1200, -820), (1200, -610), 1.5, 140)): line([a, b], w, v)
    for q in (((-560, -290), (420, 330), (408, 346), (-600, -215)), ((330, -760), (930, 260), (918, 268), (262, -720)), ((-1010, 520), (-340, 800), (-344, 811), (-1035, 600))): l = np.zeros_like(im); cv2.fillPoly(l, [T(np.array(q, float))], 95, cv2.LINE_AA, 4); im = np.maximum(im, l)
    for _ in range(80):                                                        # faint old footpaths and wheel tracks, wandering and in pairs
        a = r.uniform(-1200, 1200, 2); h = r.uniform(0, 6.28); n = 60; h = h + np.cumsum(r.normal(0, .045, n)); q = a + np.cumsum(np.stack([np.cos(h), np.sin(h)], 1) * r.uniform(8, 20), 0); v = r.uniform(55, 115); line(q, .35, v)
        if r.random() < .55: line(q + np.stack([-np.sin(h), np.cos(h)], 1) * 1.9, .35, v)
    keep = np.zeros_like(im)
    for L, w in FIG.values(): cv2.fillPoly(keep, [cv2.convexHull(T(np.vstack(L)))], 255, cv2.LINE_AA, 4)
    own = np.zeros_like(im); cv2.circle(own, tuple(T(np.array([[110., 740.]]))[0].tolist()), round(86 * s * 16), 255, -1, cv2.LINE_AA, 4); own = cv2.GaussianBlur(own, (0, 0), 5).astype(np.float32) / 255
    k = np.clip(cv2.GaussianBlur(keep, (0, 0), 34).astype(np.float32) / 255 * 1.7, 0, 1); wear = cv2.resize(np.clip(r.normal(.8, .25, (300, 300)), .25, 1).astype(np.float32), (PX, PX), interpolation=cv2.INTER_CUBIC); cv2.imwrite(H + "/textures/lines.png", (im * wear * (1 - .45 * k) * (1 - own)).clip(0, 255).astype(np.uint8))
    for i, (n, (L, w)) in enumerate(FIG.items()): cv2.imwrite(H + f"/textures/fig_{n}.png", (drawing(L, w, i, n) * 255).astype(np.uint8))
    v = np.full((900, 1000), 60, np.uint8); [cv2.polylines(v, [np.round(np.stack([(p[:, 0] + 380) * 1.25, (520 - p[:, 1]) * 1.25], 1) * 16).astype(np.int32)], False, 255, 1, cv2.LINE_AA, 4) for L, w in FIG.values() for p in L]; cv2.imwrite(os.environ.get("PLAN", "/dev/null.png"), v)
if __name__ == "__main__": main()
