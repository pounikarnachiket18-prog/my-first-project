"""Carved and embossed surfaces as height maps (metres). Every part returns H on a grid; relief_mesh turns it into geometry with wear and grime taken from its curvature."""
import numpy as np, math
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import cKDTree
class Relief:
    def __init__(s, w, h, step=.002, base=0.):
        s.w, s.h, s.st = w, h, step; s.nx, s.ny = int(round(w / step)) + 1, int(round(h / step)) + 1; s.X, s.Y = np.meshgrid(np.linspace(-w / 2, w / 2, s.nx), np.linspace(0, h, s.ny)); s.H = np.full(s.X.shape, base, float)
    def top(s, z, m=None): s.H = np.where(np.ones_like(s.H, bool) if m is None else m, np.maximum(s.H, z), s.H); return s
    def edge(s, inset=0.): return np.minimum(np.minimum(s.X + s.w / 2, s.w / 2 - s.X), np.minimum(s.Y, s.h - s.Y)) - inset
    @staticmethod
    def roll(d, r, z): return np.where(np.abs(d) < r, z * np.sqrt(np.clip(1 - (d / r)**2, 0, 1)), 0)
    def fillet(s, d, r, z, b=0.): s.H = np.maximum(s.H, np.where(np.abs(d) < r, b + s.roll(d, r, z), -1)); return s
    def dome(s, x, y, r, z, b=0., p=.5, sy=1.):
        i0, i1 = np.searchsorted(s.X[0], [x - r, x + r]); j0, j1 = np.searchsorted(s.Y[:, 0], [y - r * sy, y + r * sy]); q = 1 - ((s.X[j0:j1, i0:i1] - x) / r)**2 - ((s.Y[j0:j1, i0:i1] - y) / (r * sy))**2; s.H[j0:j1, i0:i1] = np.maximum(s.H[j0:j1, i0:i1], np.where(q > 0, b + z * np.clip(q, 0, 1)**p, -1)); return s
    def beads(s, P, r, z, b=0.): [s.dome(x, y, r, z, b) for x, y in P]; return s
    def lotus(s, x, y, R, z, n=12, b=0., rings=3):
        """open lotus seen from the front"""
        dx, dy = s.X - x, s.Y - y; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); m = r < R * 1.02
        for k in range(rings):
            Rk = R * (1 - .24 * k); u = ((a + (k % 2) * math.pi / n) * n / (2 * math.pi)) % 1 - .5; q = r / Rk; wd = .5 * np.clip(np.sin(np.clip(q, 0, 1)**.8 * math.pi)**.55, 0, 1); f = np.clip(1 - (u / (wd + 1e-6))**2, 0, 1); h = b + z * (.35 + .22 * k) + z * .42 * f**.6 * (.55 + .45 * q) + z * .10 * np.exp(-(u / .035)**2); s.H = np.where(m & (q < 1) & (f > 0) & (q > .12), np.maximum(s.H, h), s.H)
        s.dome(x, y, R * .24, z * .55, b + z * .75); [s.dome(x + R * .15 * math.cos(t), y + R * .15 * math.sin(t), R * .035, z * .15, b + z * 1.15) for t in np.arange(8) * math.pi / 4]; return s
    def petals(s, d, t, wd, L, z, b=0.):
        """row of upright lotus petals: t along the row, d across (0..L)"""
        u = (t / wd) % 1 - .5; v = np.clip(d / L, 0, 1); w = .47 * np.clip(1 - np.clip((v - .45) / .55, 0, 1)**2.2, 0, 1); f = 1 - (u / (w + 1e-6))**2; h = b + z * (.25 + .75 * np.clip(f, 0, 1)**.55 * (.7 + .3 * v)) - z * .35 * np.exp(-((np.abs(u) - w * .55) / .045)**2) * (v < .8); s.H = np.where((d > 0) & (d < L) & (f > 0), np.maximum(s.H, h), s.H); return s
    def scroll(s, d, t, per, A, z, b=0.):
        """running vine with leaves in a band: d across centred on 0"""
        ph = 2 * math.pi * t / per; y = A * .55 * np.sin(ph); s.fillet((d - y) / np.sqrt(1 + (A * .55 * 2 * math.pi / per * np.cos(ph))**2), A * .13, z * .6, b)
        for sg in (-1, 1):
            c = ((t / per - .25 * sg) % 1 - .5) * per; e = d + sg * A * .12; r = np.hypot(c, e); a = np.arctan2(e * sg, c); R = A * (.50 + .10 * np.cos(5 * a)); s.H = np.where(r < R, np.maximum(s.H, b + z * (.35 + .65 * np.clip(1 - (r / R)**2, 0, 1)**.5 - .22 * np.exp(-((r - R * .55) / (A * .05))**2) * 1 - .18 * (np.cos(5 * a) < -.8))), s.H)
        return s
    def tube(s, P, r, z0=0., sq=.8, scales=0., belly=0., power=.5, order=None):
        """body of a snake along P (n,2) with radius r(n) and base height z0(n); scales: size of the scale pattern"""
        P = np.asarray(P, float); r = np.broadcast_to(r, len(P)).astype(float); z0 = np.broadcast_to(z0, len(P)).astype(float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, L[-1], int(L[-1] / (s.st * .8))); Q = np.stack([np.interp(u, L, P[:, i]) for i in (0, 1)], 1); rr = np.interp(u, L, r); zz = np.interp(u, L, z0); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        rm = r.max() * 1.02; x0, y0 = Q.min(0) - rm; x1, y1 = Q.max(0) + rm; m = (s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1); pt = np.stack([s.X[m], s.Y[m]], 1); d, i = cKDTree(Q).query(pt); e = pt - Q[i]; sd = e[:, 0] * -T[i, 1] + e[:, 1] * T[i, 0]; q = np.clip(d / rr[i], 0, 1); h = zz[i] + sq * rr[i] * (1 - q * q)**power
        if scales: a = np.arcsin(np.clip(sd / rr[i], -1, 1)) * rr[i] / scales; b = u[i] / scales; A, B = (a + b) * .72, (a - b) * .72; c = np.maximum(np.abs(A - np.round(A)), np.abs(B - np.round(B))) * 2; h += scales * .16 * (1 - c**3) * (q < .93)
        if belly: k = np.abs(sd) < rr[i] * belly; h = np.where(k, zz[i] + sq * rr[i] * (1 - q * q)**power + .0022 * np.abs(np.sin(u[i] * math.pi / .016))**.5 + .0015, h)
        o = s.H[m]; s.H[m] = np.where(d < rr[i], np.maximum(o, h), o); return s
def cobra(R, cx, y0, S=1., m=1., b=0.):
    """rearing hooded cobra on its coils, about 1.25 S tall; m = -1 mirrors it"""
    p = lambda x, y: (cx + m * x * S, y0 + y * S)
    for k, (yy, w) in enumerate(((.085, .212), (.175, .190), (.255, .155))):         # three stacked coils, each an oval ring seen from the front
        t = np.linspace(math.pi * .98, 2.02 * math.pi, 60); R.tube([p(w * math.cos(a), yy + .05 * math.sin(a) * -.2 - .035 * math.sin(a)**2) for a in t], .050 * S, b + (.012 + .018 * k + .0 ) * S, .75, .0125 * S)
    t = np.linspace(0, 1, 50); R.tube([p(.235 + .05 * math.sin(3 * a), .085 + .02 * a - .055 * a * a) if False else p(-.225 - .06 * a, .075 + .16 * a**2) for a in t], np.linspace(.040, .006, 50) * S, b + .008 * S, .75, .0105 * S)
    u = np.linspace(0, 1, 120); x = .075 * np.sin(u * 2 * math.pi * .95 + .2) * (1 - u)**.7; y = .27 + .60 * u; R.tube([p(a, c) for a, c in zip(x, y)], (.054 - .010 * u) * S, b + (.045 + .01 * u) * S, .85, .0125 * S, .42)
    # hood
    cy = y0 + .93 * S; X, Y = (R.X - cx) / S * m, (R.Y - cy) / S; v = (Y + .30) / .46; hw = .205 * np.clip(np.sin(np.clip(v, 0, 1)**.72 * math.pi), 0, 1)**.62 * (1 - .10 * v); q = np.abs(X) / (hw + 1e-6); ins = (v > 0) & (v < 1) & (q < 1); rim = np.exp(-((q - .93) / .07)**2); h = .050 + .030 * np.sqrt(np.clip(1 - q * q, 0, 1)) - .022 * np.exp(-((q - .62) / .22)**2) + .012 * rim; bel = np.abs(X) < .050 * (1 - .25 * v); h = np.where(bel, .078 + .016 * np.sqrt(np.clip(1 - (X / .052)**2, 0, 1)) + .0035 * np.abs(np.sin(Y * math.pi / .021))**.5, h)
    a, c = X / .0165, Y / .0165; A, B = (a + c) * .7, (a - c) * .7; h += np.where(bel, 0, .0030 * (1 - (np.maximum(np.abs(A - np.round(A)), np.abs(B - np.round(B))) * 2)**3))
    for sg in (-1, 1): r = np.hypot(X - sg * .105, (Y + .02) * .85); h += np.where(~bel, .010 * np.exp(-((r - .034) / .008)**2) + .012 * np.clip(1 - (r / .016)**2, 0, 1), 0)
    R.H = np.where(ins, np.maximum(R.H, b + h * S), R.H)
    # head, brow, eyes, mouth, forked tongue
    f = lambda x, y, rx, ry, z, z0, pw=.5: R.dome(cx + m * x * S, y0 + y * S, rx * S, z * S, b + z0 * S, pw, ry / rx)
    V = (R.Y - y0) / S; U = (R.X - cx) / S; v = (V - .972) / .175; hw = np.sqrt(np.clip(np.interp(np.clip(v, 0, 1), np.linspace(0, 1, 60), gf(np.interp(np.linspace(0, 1, 60), [0, .06, .20, .45, .70, .88, 1.], [0, .027, .040, .060, .080, .072, .045])**2, 3)), 0, 1)) * np.clip(np.minimum(v / .05, (1 - v) / .10), 0, 1)**.5; q = np.abs(U) / (hw + 1e-6); k = (v > 0) & (v < 1) & (q < 1); z = np.interp(v, [0, .1, .35, .7, 1.], [.112, .134, .150, .150, .118]); h = z - .062 * (1 - np.sqrt(np.clip(1 - q**2.6, 0, 1))); h -= .004 * np.exp(-(U / .004)**2) * (v > .55); au = np.abs(U)
    br = V - 1.066 - .60 * (au - .040); h += .011 * np.exp(-(br / .0065)**2) * np.clip((au - .020) / .010, 0, 1) * (au < .070)                                  # slanted brows
    er = np.hypot((au - .047) / .0110, (V - 1.0560 - .5 * (au - .047)) / .0085); h = np.where(er < 1.25, h - .007, h); h = np.where(er < 1, h + .010 * np.sqrt(np.clip(1 - er**2, 0, 1)) - .005 * np.exp(-((au - .047) / .0022)**2), h)
    h -= .006 * np.exp(-(((au - .013) / .0035)**2 + ((V - 1.008) / .0028)**2)); h -= .010 * np.exp(-((V - (.990 + 12. * au**2 + 0)) / .0030)**2) * (au < .048)                       # nostrils, closed mouth turned down
    c = (np.abs(((U / .011 + V / .011) * .7) % 1 - .5) + np.abs(((U / .011 - V / .011) * .7) % 1 - .5)); h += .0016 * (1 - c) * (V > 1.03)
    R.H = np.where(k, np.maximum(R.H, b + h * S), R.H); return R
def wear(H, st):
    """edge wear (+) and grime in the hollows (-), -1..1"""
    c = (H - gf(H, .006 / st)) / .0032 * .6 + (H - gf(H, .022 / st)) / .010 * .6; return np.clip(c, -1, 1)
def door_leaf(side, w=.74, h=2.36, st=.0016):
    """one leaf; side = +1: meeting edge on the right"""
    R = Relief(w, h, st); e = R.edge(); X, Y = R.X, R.Y; q = np.minimum(X + w / 2, w / 2 - X); v = np.minimum(Y, h - Y); hor = v < q; t = np.where(hor, X, Y - h / 2)
    R.top(.016, e < .098); R.fillet(e - .010, .010, .010, .016); R.fillet(e - .090, .009, .010, .016); R.H = np.where((e > .024) & (e < .078), .010, R.H); R.scroll(e - .051, t, .150, .052, .013, .010)
    P = [(x, y) for y in (.106, h - .106) for x in np.arange(-w / 2 + .106, w / 2 - .105, .0205)] + [(x, y) for x in (-w / 2 + .106, w / 2 - .106) for y in np.arange(.106 + .0205, h - .11, .0205)]; R.beads(P, .0078, .0085)
    i = e - .118; R.petals(np.where(i > 0, i, -1), t, .052, .046, .012)
    c = .175; ix, iy = w - 2 * c, h - 2 * c
    # upper and lower panels, middle belt
    for y0, y1 in ((.655, .735), (1.955, 2.02)): b_ = (Y > y0) & (Y < y1) & (np.abs(X) < w / 2 - .166); R.top(.014, b_); [R.fillet(np.where(b_, Y - a, 9), .007, .008, .014) for a in (y0 + .007, y1 - .007)]; R.beads([(x, (y0 + y1) / 2) for x in np.arange(-.18, .181, .045)], .015, .012, .014)
    R.lotus(0, .415, .172, .030, 16); [R.lotus(sx * .150, sy, .040, .012, 8, 0, 2) for sx in (-1, 1) for sy in (.215, .605)]
    R.lotus(0, 2.095, .060, .018, 10, 0, 2); [R.lotus(sx * .125, 2.095, .042, .012, 8, 0, 2) for sx in (-1, 1)]
    # glory of flames behind the hood
    r = np.hypot(X, (Y - 1.655) * .92); a = np.arctan2(Y - 1.655, X); fl = .232 + .022 * np.abs(np.cos(a * 13))**.7; k = (r < fl) & (r > .175) & (a > -.75) | (r < fl) & (r > .175) & (a < -math.pi + .75); R.H = np.where(k & (np.abs(X) < w / 2 - .165), np.maximum(R.H, .008 + .010 * np.abs(np.cos(a * 13))), R.H)
    cobra(R, 0, .755, .97, side, .004); R.H = gf(R.H, .55); return R
def lintel(w, h, st=.0025):
    R = Relief(w, h, st); X, Y = R.X, R.Y; R.top(.02, Y < .035); R.top(.03, Y > h - .04); R.fillet(Y - .045, .009, .012, .0); R.petals(np.where(Y > .06, Y - .06, -1), X, .085, .075, .022); R.fillet(Y - .147, .009, .012); n = int(w / .20); [R.lotus(x, .147 + (h - .20) / 2 + .003, min(.082, (h - .215) / 2), .022, 12) for x in (np.arange(n) - (n - 1) / 2) * .20]; R.beads([(x, h - .052) for x in np.arange(-w / 2 + .02, w / 2 - .01, .030)], .0115, .012); R.H = gf(R.H, .7); return R
def jamb(w, h, st=.0025):
    R = Relief(w, h, st); X, Y = R.X, R.Y; e = np.minimum(X + w / 2, w / 2 - X); R.fillet(e - .012, .012, .016); R.fillet(e - .034, .008, .010); R.scroll(X, Y, .20, w * .27, .022); R.top(.024, (Y < .30)); R.H = np.where((Y > .03) & (Y < .27) & (e > .03), .006, R.H); R.lotus(0, .15, min(w * .33, .105), .022, 12, .006); R.beads([(x, .312) for x in np.arange(-w / 2 + .02, w / 2 - .01, .03)], .011, .013); R.H = gf(R.H, .7); return R
def blocks(w, h, st=.008, course=.40, length=.95, seed=0, rough=.007, gap=.006):
    """wall or floor of dressed granite blocks, slightly uneven, joints open"""
    R = Relief(w, h, st); r = np.random.RandomState(seed); n = lambda s: gf(r.normal(size=R.X.shape), s) * s * 3.5; k = np.floor(R.Y / course).astype(int); off = r.uniform(0, 1, k.max() + 2)[k]; u = R.X / length + off + 50; j = np.floor(u).astype(int); fu = np.minimum(u % 1, 1 - u % 1) * length; fv = np.minimum(R.Y % course, course - R.Y % course); e = np.minimum(fu, fv) + .0025 * n(3); T = r.uniform(-1, 1, (k.max() + 2, 200)); t = T[k, j % 200]; tx = T[k, (j + 7) % 200]; ty = T[(k + 1) % len(T), j % 200]
    R.H = rough * (t * .9 + tx * (u % 1 - .5) * .9 + ty * ((R.Y / course) % 1 - .5) * .9) + rough * (.28 * n(1.2) * .5 + .30 * n(5) + .45 * n(16)); R.H -= .020 * np.exp(-(np.clip(e, 0, 9) / gap)**2) + .006 * np.exp(-(np.clip(e, 0, 9) / (gap * 3.2))**2); return R
def nasi(w, h, st=.02, d=.5, dome=False):
    """flaming horseshoe ornament (kudu) that stands on the roof; H < 0 lies outside its outline"""
    R = Relief(w, h, st, -1.); v = R.Y / h; hw = w / 2 * np.interp(v, [0, .05, .15, .35, .52, .68, .80, .89, .95, 1], [.80, .86, .93, .97, .88, .66, .40, .19, .10, .02]); q = np.abs(R.X) / (hw + 1e-6); a = np.arctan2(R.Y - .36 * h, R.X); lob = .055 * np.abs(np.sin(a * 11)); ins = q < .95 + lob; s = w / 3.; H = d * (.30 + .35 * np.sqrt(np.clip(1 - np.clip(q, 0, 1)**2, 0, 1)))
    ring = lambda c, wd, z: z * np.exp(-((q - c) / wd)**2)
    H += ring(.90, .05, .10 * s) * (.6 + .4 * np.abs(np.sin(a * 22))) + ring(.76, .028, .09 * s) + ring(.60, .06, .11 * s) * (.45 + .55 * np.abs(np.cos(a * 15))) + ring(.47, .02, .06 * s); H += .055 * s * np.sin(a * 30 + q * 14) * np.sin(q * 30) * (q < .95) * (v > .1); n = (np.abs(R.X) < w * .13) & (v < .42) & (v > .07); n |= np.hypot(R.X, R.Y - .42 * h) < w * .13; H = np.where(n, d * .22, H); R.H = np.where(ins, H, -1); [R.dome(sg * w * f, h * g, w * .055, w * .05, d * .45) for sg in (-1, 1) for f, g in ((.2, .10), (.3, .10), (.27, .30), (.2, .48))]; R.dome(0, h * .72, w * .10, w * .10, d * .5); R.H = np.where(ins, gf(R.H, .5), -1); return R
