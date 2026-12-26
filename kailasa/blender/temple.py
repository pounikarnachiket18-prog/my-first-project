"""The Kailasa temple (Ellora, cave 16) as clean procedural geometry, about life size. Court floor z = 0, entrance towards -x, tower at x = 16."""
import math, numpy as np
from mesh import *
import sculpt as K, human as H
VX = 16.                                                              # tower axis
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def sweep(mb, poly, prof, mat, cap=True, smooth=False):
    """carry a moulding profile [(z, outward)] round an axis-aligned plan (counter-clockwise)"""
    P = np.array(poly, float); n = len(P); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; N = np.stack([e[:, 1], -e[:, 0]], 1); O = N + np.roll(N, 1, 0); d = (np.roll(N, 1, 0) * N).sum(1); O /= (1 + d)[:, None]
    V = np.vstack([np.c_[P + O * o, np.full(n, z)] for z, o in prof]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    if cap: F.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    mb.add(V, F, mat, smooth)
def ngon(c, r, n=8, a0=math.pi / 8): return [(c[0] + r * math.cos(a0 + i * 2 * math.pi / n), c[1] + r * math.sin(a0 + i * 2 * math.pi / n)) for i in range(n)]
def bays(x0, x1, y0, y1, d=.5, w=.42):
    """rectangle with a projecting centre bay on every side"""
    a, b = (x1 - x0) * (1 - w) / 2, (y1 - y0) * (1 - w) / 2; return [(x0, y0), (x0 + a, y0), (x0 + a, y0 - d), (x1 - a, y0 - d), (x1 - a, y0), (x1, y0), (x1, y0 + b), (x1 + d, y0 + b), (x1 + d, y1 - b), (x1, y1 - b), (x1, y1), (x1 - a, y1), (x1 - a, y1 + d), (x0 + a, y1 + d), (x0 + a, y1), (x0, y1), (x0, y1 - b), (x0 - d, y1 - b), (x0 - d, y0 + b), (x0, y0 + b)]
BASE = lambda z, h: [(z + h * a, o) for a, o in ((0, .55), (.14, .55), (.14, .42), (.30, .40), (.36, .22), (.40, .22), (.44, .34), (.52, .40), (.60, .34), (.64, .14), (.84, .14), (.84, .36), (.95, .40), (1, .30))]
EAVE = lambda z, s=1.: [(z, 0), (z + .10 * s, .20 * s), (z + .16 * s, .20 * s), (z + .10 * s, .85 * s), (z + .22 * s, .92 * s), (z + .44 * s, .80 * s), (z + .66 * s, .50 * s), (z + .76 * s, .22 * s), (z + .76 * s, .12 * s), (z + .95 * s, .12 * s), (z + .95 * s, .28 * s), (z + 1.1 * s, .28 * s)]
def finial(mb, c, s, m): x, y, z = c; mb.lathe((x, y, z), (x, y, z + 1), [(0, .10 * s), (.10 * s, .24 * s), (.24 * s, .30 * s), (.38 * s, .20 * s), (.44 * s, .10 * s), (.52 * s, .17 * s), (.62 * s, .10 * s), (.95 * s, .02 * s)], m, 10, False)
def arch(mb, c, n, r, m):
    """horseshoe window (nasi) on a roof, facing n"""
    c = np.array(c, float); n = np.array(n, float); t = np.array([-n[1], n[0], 0]); a = np.linspace(-.9, math.pi + .9, 13); mb.tube([c + t * r * math.cos(q) + np.array([0, 0, r * math.sin(q)]) for q in a], r * .24, m, 6); mb.cyl(c - n * r * .4, c + n * r * .1, r * .85, m, 12); mb.cyl(c + n * r * .1, c + n * r * .3, r * .32, m, 8); mb.lathe(c + [0, 0, r * 1.1], c + [0, 0, 2 * r], [(0, r * .25), (r * .5, .01)], m, 6, False)
def kuta(mb, c, w, h, m, detail=True):
    """small square domed shrine"""
    x, y, z = c; q = w / 2; R = rect(x - q, x + q, y - q, y + q); sweep(mb, R, [(z, -.12 * w), (z + .34 * h, -.12 * w), (z + .34 * h, .02 * w), (z + .42 * h, .02 * w), (z + .44 * h, -.16 * w), (z + .50 * h, -.16 * w), (z + .50 * h, .04 * w), (z + .56 * h, .05 * w), (z + .68 * h, -.01 * w), (z + .80 * h, -.14 * w), (z + .88 * h, -.33 * w), (z + .90 * h, -.42 * w)], m); finial(mb, (x, y, z + .89 * h), .5 * w, m)
    if detail:
        for a in range(4): n = np.array([round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2)), 0.]); arch(mb, np.array([x, y, z + .62 * h]) + n * w * .46, n, .15 * w, m); mb.box(np.array([x, y, z + .17 * h]) + n * w * .37, (.30 * w,) * 2 + (.28 * h,), m)
def sala(mb, c, L, w, h, ax, m, detail=True):
    """oblong barrel-roofed shrine along axis ax (0 = x, 1 = y)"""
    x, y, z = c; a, b = (L / 2, w / 2) if ax == 0 else (w / 2, L / 2); sweep(mb, rect(x - a, x + a, y - b, y + b), [(z, -.1 * w), (z + .34 * h, -.1 * w), (z + .34 * h, .04 * w), (z + .42 * h, .04 * w), (z + .44 * h, -.12 * w), (z + .52 * h, -.12 * w)], m)
    t = np.linspace(-.35, math.pi + .35, 13); P = [(math.cos(q) * w * .54, z + .60 * h + math.sin(q) * h * .30) for q in t]; n = len(P); V = [((s * L / 2, p, k) if ax == 0 else (p, s * L / 2, k)) for s in (-1, 1) for p, k in P]; V = [(v[0] + x, v[1] + y, v[2]) for v in V]; mb.add(V, [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)] + [tuple(range(n)), tuple(range(n, 2 * n))], m)
    for s in (-1, 1): d = np.array([s, 0, 0.] if ax == 0 else [0, s, 0.]); arch(mb, np.array([x, y, z + .66 * h]) + d * L / 2, d, w * .32, m)
    for u in np.linspace(-.36, .36, 3): finial(mb, (x + (u * L if ax == 0 else 0), y + (u * L if ax else 0), z + .885 * h), .40 * w, m)
    if detail:
        for s in (-1, 1): d = np.array([0, s, 0.] if ax == 0 else [s, 0, 0.]); arch(mb, np.array([x, y, z + .66 * h]) + d * w * .5, d, w * .28, m)
def pillar(mb, c, h, r, m):
    x, y, z = c; sweep(mb, rect(x - r, x + r, y - r, y + r), [(z, .16 * r), (z + .10 * h, .16 * r), (z + .10 * h, 0), (z + .42 * h, 0)], m); mb.lathe((x, y, z), (x, y, z + h), [(.42 * h, r * 1.02), (.46 * h, r * 1.10), (.48 * h, r * .92), (.60 * h, r * .88), (.62 * h, r * 1.05), (.66 * h, r * .80), (.70 * h, r * 1.12), (.77 * h, r * 1.30), (.83 * h, r * 1.05), (.85 * h, r * .9)], m, 16, False); sweep(mb, rect(x - r, x + r, y - r, y + r), [(z + .85 * h, .2 * r), (z + .91 * h, .3 * r), (z + .91 * h, .75 * r), (z + h, .9 * r)], m)
class Temple:
    def __init__(w, m, sm, detail=True):
        """m architecture stone, sm sculpture stone"""
        w.m, w.sm = m, sm; w.blk = M_blk(); w.el, w.li, w.de = [], [], [[], [], [], []]; w.mb = MB(); w.dark = MB(); w.lt = MB(); w.plinth(); w.hall(); w.tower(); w.front(); w.court(); w.obj = w.mb.obj('temple'); w.statues(); w.late = w.lt.obj('late')
    def wall(w, poly, z0, z1, eave=1., pil=1.9, fig=True, fs=1.):
        """wall with pilasters and a figure in every bay"""
        mb, m = w.mb, w.m; sweep(mb, poly, [(z0, 0), (z1, 0)], m); sweep(mb, poly, [(z0 - .01, .25), (z0 + .35, .25), (z0 + .5, .10), (z0 + .62, .16), (z0 + .74, .02)], m, False); sweep(mb, poly, EAVE(z1, eave), m); P = np.array(poly, float); H = z1 - z0; k = len(w.de[0])
        for a, b in zip(P, np.roll(P, -1, 0)):
            L = np.linalg.norm(b - a); t = (b - a) / L; n = np.array([t[1], -t[0]])
            if L < 1.: continue
            N = max(1, round(L / pil))
            for i in range(N + 1): p = a + t * np.clip(L * i / N, .17, L - .17); q = 0. if abs(t[0]) > .5 else math.pi / 2; M = Matrix.Translation((*(p + n * .07), 0)); mb.box((0, 0, z0 + H * .5), (.30, .24, H), m, q, M); mb.box((0, 0, z1 - .38), (.52, .44, .16), m, q, M); mb.box((0, 0, z1 - .16), (.80, .50, .18), m, q, M); mb.box((0, 0, z1 - .62), (.42, .36, .16), m, q, M)
            if not fig: continue
            for i in range(N):
                p = a + t * L * (i + .5) / N; q = math.atan2(n[1], n[0]); s = min(H * .52 / 1.95, .62 * L / N) * fs; w.dark.box((0, 0, z0 + .74 + s), (.03, min(.62 * L / N, 1.15 * s), 2.05 * s), w.m, 0, Matrix.Translation((*(p + n * .012), 0)) @ Matrix.Rotation(q, 4, 'Z')); w.de[(i * 7 + int(abs(p[0] * 3) + abs(p[1]) * 5)) % 4].append((*(p + n * .07), z0 + .74, q, s))
                r = .62 * L / N * .5; tt = np.array([t[0], t[1], 0]); c = np.array([*(p + n * .10), z0 + .74 + 2.12 * s]); mb.tube([c + tt * r * u + np.array([0, 0, .24 * s * v]) for u, v in ((-1.1, 0), (-.75, .8), (-.35, .5), (0, 1.5), (.35, .5), (.75, .8), (1.1, 0))], .075 * s + .02, m, 6)
    def crown(w, x0, x1, y0, y1, z, s, h, m=None):
        """parapet of miniature shrines round a roof edge"""
        mb, m = w.mb, w.m
        for x in (x0 + s / 2, x1 - s / 2):
            for y in (y0 + s / 2, y1 - s / 2): kuta(mb, (x, y, z), s, h, m)
        for ax, a, b, cs in ((0, x0 + s, x1 - s, (y0 + s * .45, y1 - s * .45)), (1, y0 + s, y1 - s, (x0 + s * .45, x1 - s * .45))):
            L = b - a; k = max(1, int(L / (2.6 * s)) | 1); g = L / k
            for i in range(k):
                for c in cs: p = a + g * (i + .5); sala(mb, (p, c, z) if ax == 0 else (c, p, z), g * (.74 if i == k // 2 else .56), s * .8, h * (1. if i % 2 == 0 else .88), ax, m)
    def plinth(w):
        mb, m = w.mb, w.m; w.pl = [(-15, -10.8), (-5.2, -10.8), (-5.2, -14), (1.2, -14), (1.2, -10.8), (7, -10.8), (7, -13.6), (27, -13.6), (27, 13.6), (7, 13.6), (7, 10.8), (1.2, 10.8), (1.2, 14), (-5.2, 14), (-5.2, 10.8), (-15, 10.8)]
        sweep(mb, w.pl, [(0, .9), (.5, .9), (.5, .7), (.9, .7), (1.05, .45), (1.2, .45), (1.2, -.35), (4.7, -.35), (4.7, .25), (4.95, .35), (5.1, .35), (5.25, .1), (5.9, .1), (5.9, .3), (6.15, .4), (6.35, .3), (6.45, .1), (7.1, .1), (7.1, .45), (7.4, .62), (7.7, .5), (7.8, .25), (8, .25)], m); P = np.array(w.pl, float)
        for a, b in zip(P, np.roll(P, -1, 0)):                           # the temple stands on the backs of elephants
            L = np.linalg.norm(b - a); t = (b - a) / L; n = np.array([t[1], -t[0]])
            if L < 4: continue
            for i in range(int(L / .62)): p = a + t * (i + .5) * L / int(L / .62) + n * .13; mb.box((*p, 5.58), (.34, .34, .46), m); mb.box((*(p), 6.78), (.40, .40, .42), m, math.pi / 4)
            if n[1] < 0 and -15.1 < min(a[0], b[0]) and max(a[0], b[0]) < 1.3: continue      # south side of the hall: story panels instead
            N = max(1, round(L / 3.1)); s = L / N
            for i in range(N): p = a + t * s * (i + .5); w.el.append((*(p - n * .55), 1.12, math.atan2(n[1], n[0]) + .10 * (-1)**i, .98)); q = a + t * s * i; (w.li.append((*(q - n * .05), 1.15, math.atan2(n[1], n[0]), 1.45)) if i else None)
    def hall(w):
        mb, m = w.mb, w.m; w.wall(bays(-14, 8.4, -9.6, 9.6, .7, .4), 8, 14.2); sweep(mb, rect(-13.2, 8, -8.9, 8.9), [(14.2, 0), (15.7, 0)], m); w.crown(-13.9, 8.2, -9.5, 9.5, 15.3, 1.7, 2.3)
        for r, z, n in ((5.6, 15.7, 28), (4.3, 15.95, 22), (3.0, 16.2, 16), (1.7, 16.45, 10)):              # lotus on the roof
            mb.cyl((-3, 0, z), (-3, 0, z + .28), r, m, 40)
            for i in range(n): a = 2 * math.pi * i / n; mb.lathe((-3 + r * math.cos(a), r * math.sin(a), z), (-3 + r * math.cos(a), r * math.sin(a), z + 1), [(0, r * 3.0 / n), (.2, r * 3.2 / n), (.36, r * 2. / n), (.42, .02)], m, 8, False)
        mb.lathe((-3, 0, 16.6), (-3, 0, 18), [(0, 1.1), (.3, 1.2), (.7, .8), (.9, .5), (1.6, .05)], m, 20, False)
        for i in range(4): a = math.pi / 4 + i * math.pi / 2; w.li.append((-3 + 6.6 * math.cos(a), 6.6 * math.sin(a), 15.7, a, 1.5))
        for s in (-1, 1): w.porch(-5, 1, s)
        for y in (-3.6, -1.3, 1.3, 3.6): pillar(mb, (-17.4, y, 8), 4.6, .42, m)
        sweep(mb, rect(-18.4, -14, -4.6, 4.6), [(0, .3), (.6, .3), (.6, 0), (7.4, 0), (7.4, .3), (8, .3)], m); sweep(mb, rect(-18.2, -13.8, -4.3, 4.3), [(12.6, 0)] + EAVE(12.6, .9), m); w.crown(-18.4, -14.4, -4.4, 4.4, 13.5, 1.2, 1.7)
    def porch(w, x0, x1, s):
        mb, m = w.mb, w.m; y0, y1 = sorted((s * 10., s * 13.9)); [pillar(mb, (x, s * 13.1, 8), 4.8, .42, m) for x in (x0 + .8, (x0 + x1) / 2, x1 - .8)]; [pillar(mb, (x, s * 11, 8), 4.8, .42, m) for x in (x0 + .8, x1 - .8)]; sweep(mb, rect(x0, x1, y0, y1), [(12.8, 0)] + EAVE(12.8, .9), m); w.crown(x0 - .1, x1 + .1, y0, y1, 13.7, 1.15, 1.6); mb.box(((x0 + x1) / 2, s * 13.75, 8.5), (x1 - x0, .25, 1.), m)
    def tower(w, c=(VX, 0), k=1.):
        mb, m = w.mb, w.m; x, y = c; sq = lambda h, d=.45: bays(x - h, x + h, y - h, y + h, d, .44); w.wall(sq(7.6, .7), 8, 14.6, 1.1)
        for h, z0, z1, e in ((6.0, 14.6, 19.2, 1.), (4.75, 19.2, 23.0, .85), (3.6, 23.0, 26.0, .75)): w.wall(sq(h), z0, z1, e, 1.6, True, .92)
        w.crown(x - 7.6, x + 7.6, y - 7.6, y + 7.6, 15.75, 1.75, 2.5); w.crown(x - 6.2, x + 6.2, y - 6.2, y + 6.2, 20.25, 1.5, 2.1); w.crown(x - 4.9, x + 4.9, y - 4.9, y + 4.9, 23.9, 1.2, 1.7)
        O = ngon((x, y), 3.1); sweep(mb, O, [(26.0, 0), (26.7, 0), (26.7, .25), (26.85, .3), (27., -.25), (27.5, -.25), (27.5, .65), (27.62, .80), (27.9, .82), (28.5, .62), (29.2, .10), (29.8, -.65), (30.25, -1.5), (30.45, -2.2), (30.5, -2.6)], m)
        for i in range(8): a = i * math.pi / 4; n = np.array([math.cos(a), math.sin(a), 0]); arch(mb, np.array([x, y, 28.35]) + n * (3.55 if i % 2 == 0 else 3.4), n, .78 if i % 2 == 0 else .5, m)
        mb.lathe((x, y, 30.4), (x, y, 33), [(0, 1.0), (.15, 1.15), (.35, .7), (.5, .42), (.75, .85), (1.05, .95), (1.3, .62), (1.42, .28), (1.55, .42), (1.7, .2), (2.3, .03)], m, 20, False); arch(mb, (x - 5.6, y, 24.4), (-1, 0, 0), 1.7, m); mb.box((x - 6.4, y, 21), (3., 3.8, 7), m); w.de[0].append((x - 7.95, y, 20.4, math.pi, 1.6)); arch(mb, (x - 7.7, y, 23.6), (-1, 0, 0), 1.35, m)
        for a, b in ((24.6, -11.2), (24.6, 11.2), (9.6, -11.4), (9.6, 11.4)): w.small((a, b), 1.75, 8)
    def small(w, c, h, z):
        x, y = c; mb, m = w.mb, w.m; w.wall(rect(x - h, x + h, y - h, y + h), z, z + 3.4, .7, 1.7); w.wall(rect(x - h * .72, x + h * .72, y - h * .72, y + h * .72), z + 3.4, z + 5.4, .5, 1.4); w.crown(x - h, x + h, y - h, y + h, z + 4.1, .85, 1.1); sweep(mb, ngon(c, h * .62), [(z + 5.9, -.1), (z + 6.3, -.1), (z + 6.3, .3), (z + 6.55, .36), (z + 7.1, .05), (z + 7.5, -.5), (z + 7.6, -.8)], m); finial(mb, (x, y, z + 7.5), 1.3, m)
    def front(w):
        mb, m = w.mb, w.m
        sweep(mb, bays(-29, -21.4, -4, 4, .35), [(0, .7), (.6, .7), (.6, .4), (1.1, .4), (1.2, 0), (7.1, 0), (7.1, .35), (7.5, .45), (8, .25)], m); w.wall(bays(-29, -21.4, -4, 4, .35), 1.2, 6.2, .7, 1.9)            # Nandi pavilion
        for x in (-28.2, -22.2):
            for y in (-3.2, 3.2): mb.box((x, y, 10.3), (1.5, 1.5, 4.6), m)
        for x in (-26.2, -24.2):
            for y in (-3.3, 3.3): pillar(mb, (x, y, 8), 4.6, .36, m)
        for y in (-1.2, 1.2): pillar(mb, (-28.3, y, 8), 4.6, .36, m); pillar(mb, (-22.1, y, 8), 4.6, .36, m)
        sweep(mb, rect(-29, -21.4, -4, 4), [(12.6, 0)] + EAVE(12.6), m); w.crown(-29, -21.4, -4, 4, 13.7, 1.3, 1.9); mb.box((-19.9, 0, 7.55), (3.4, 3., .9), m); mb.box((-32.5, 0, 7.3), (7.2, 3., .9), m)
        for s in (-1, 1): mb.box((-19.9, s * 1.45, 8.3), (3.2, .22, .8), m); mb.box((-32.5, s * 1.45, 8.1), (7., .22, .8), m)
        for a, b in ((-8.5, -2.), (2., 8.5)): w.wall(rect(-43, -36.2, a, b), 0, 5.8, .9, 2.1)                       # gate tower with a passage
        mb.box((-39.6, 0, 6.35), (6.8, 4.4, 1.5), m); w.wall(bays(-43, -36.2, -8.5, 8.5, .4), 6.9, 11.4, 1., 2.1); w.crown(-43, -36.2, -8.5, 8.5, 12.4, 1.4, 1.9); sala(mb, (-39.6, 0, 11.9), 9., 4.2, 5.2, 1, m)
        for s in (-1, 1): a, b = sorted((s * 8.5, s * 24.4)); g = w.mb; w.mb = w.lt; w.wall(rect(-41.4, -39.6, a, b), 0, 6.6, .8, 2.3, False); w.mb = g; [kuta(w.lt, (-40.5, y, 7.4), 1.3, 1.7, m) for y in np.arange(a + 1, b, 2.4)]
    def court(w):
        mb, m = w.mb, w.m
        for s in (-1, 1):
            x, y = -25.2, s * 10.6; sweep(mb, rect(x - 1, x + 1, y - 1, y + 1), [(0, .6), (.5, .6), (.5, .3), (1., .3), (1.2, .1), (2.4, .1), (2.4, .35), (2.7, .35), (2.8, 0), (6.2, -.08), (6.2, .12), (6.6, .16), (6.7, -.1), (9.8, -.16), (9.8, .06), (10.2, .1), (10.3, -.2), (12.6, -.25), (12.6, .1), (13., .3), (13.3, .3), (13.4, 0), (13.9, 0), (14., .15), (14.3, .1), (14.5, -.4)], m)
            for z in (4.4, 8.2, 11.4): [w.dark.box((x + a * .95, y + b * .95, z), (1.0 if b else .06, 1.0 if a else .06, 1.5), m) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            mb.lathe((x, y, 14.4), (x, y, 16), [(0, .6), (.3, .7), (.6, .3), (.8, .12), (1.9, .10)], m, 12, False); [mb.tube([(x, y + q * .55 * u, 15.7 + .9 * u**.5 + (.3 if q == 0 else 0)) for u in (0, .25, .6, 1.)], .08, m, 6) for q in (-1, 0, 1)]
            mb.box((-34.4, s * 12.4, .3), (7., 2.8, .6), m)
        # galleries cut into the cliffs
        for s in (-1, 1):
            for x in np.arange(-33, 37, 3.6): pillar(w.lt, (x, s * 23.1, 0), 4.4, .46, m)
            y0, y1 = sorted((s * 22.4, s * 24.6)); sweep(w.lt, rect(-34.5, 38.6, y0, y1), [(4.4, 0)] + EAVE(4.5, .7), m); w.lt.box((2, s * 24.0, 2.2), (72, .3, 4.4), w.blk)
        for y in np.arange(-21, 21.1, 3.5): pillar(w.lt, (38.9, y, 0), 4.4, .46, m)
        sweep(w.lt, rect(38.2, 40.6, -22.4, 22.4), [(4.4, 0)] + EAVE(4.5, .7), m); w.lt.box((39.9, 0, 2.2), (.3, 46, 4.4), w.blk)
        # story panels: rows of small figures, south side of the hall
        for x0, x1 in ((-14.6, -5.6),):
            mb.box(((x0 + x1) / 2, -10.62, 2.95), (x1 - x0, .5, 3.5), m)
            for r in range(4):
                z = 1.28 + r * .86; mb.box(((x0 + x1) / 2, -11.0, z - .035), (x1 - x0, .42, .07), m); rg = np.random.RandomState(r)
                for i in range(20): w.de[rg.randint(4)].append((x0 + .25 + i * .447 + rg.uniform(-.04, .04), -10.97, z, -math.pi / 2 + rg.uniform(-.5, .5), rg.uniform(.37, .405)))
            for x in (x0 - .1, x1 + .1): mb.box((x, -11., 2.95), (.26, .46, 3.5), m)
    def statues(w):
        """instanced sculptures"""
        w.dark.obj('niches')
        def inst(n, clay, h, L, sz=(1, 1, 1)):
            V, F, _ = clay.mesh(h); o = raw_mesh('src_' + n, V, F, w.sm, True); o.location = (0, 0, -900); o.hide_render = False; L = np.array(L, float); return instancer('in_' + n, o, L[:, :3], np.stack([L[:, 3] * 0, L[:, 3] * 0, L[:, 3]], 1), L[:, 4:5] * np.array(sz))
        inst('el', K.elephant(), .06, w.el); inst('li', K.lion(), .04, w.li); inst('na', K.nandi(), .045, [(-25.4, 0, 8, 0, 1.25)])
        for i in range(4): inst(f'de{i}', H.Fig(H.deity, i), .028, w.de[i], (.8, 1.12, 1.))
        V, F, _ = H.Fig(H.ravana).mesh(0); s = .60; Q = (V * s) @ K.rot('z', -math.pi / 2).T + (-2., -14.05, 1.22); w.rav = raw_mesh('ravana', Q, F, w.sm, True)
        mb = MB(); [mb.box((x, -14.1, 2.95), (.4, .9, 3.5), w.m) for x in (-4.9, .9)]; mb.box((-2, -14.3, 1.16), (6.2, 1.1, .16), w.m); mb.obj('ravframe')
def big_elephant(w, y, whole=False):
    """free-standing court elephant facing the gate, trunk broken off at CUT (as on the real ones); returns body, fallen piece"""
    import bmesh; V, F, _ = K.elephant().mesh(.03); T = lambda Q: Q * 1.22 @ K.rot('z', math.pi).T + (-33.6, y, .55); out = []; me = bpy.data.meshes.new('e'); me.from_pydata(V.tolist(), [], F.tolist()); bm = bmesh.new(); bm.from_mesh(me)
    g = [f for f in bm.faces if f.calc_center_median().x > 1.8]; bmesh.ops.bisect_plane(bm, geom=g + list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}), dist=1e-5, plane_co=(0, 0, CUT), plane_no=(0, 0, 1)); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); V = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); c = V[F].mean(1); lo = (c[:, 0] > 1.8) & (c[:, 2] < CUT)
    for k, G in (('b', F[~lo]), ('t', F[lo])):
        i, G2 = np.unique(G, return_inverse=True); o = raw_mesh('court_el_' + k, T(V[i]), G2.reshape(-1, 3), w.sm, True); out.append(o)
    ring = V[(np.abs(V[:, 2] - CUT) < 1e-4) & (V[:, 0] > 1.8)]; m = ring.mean(0); ring = ring[np.argsort(np.arctan2(ring[:, 1] - m[1], ring[:, 0] - m[0]))]; n = len(ring)
    from common import fbm; rr = np.array([1., .96, .88, .76, .62, .48, .34, .20, .08, .002]); P = np.vstack([m + (ring - m) * q for q in rr]); d = (.075 * fbm(P[:, 0] * 7, P[:, 1] * 7, 4, 5) + .03 * (P[:, 0] - m[0]) / .25) * np.repeat(np.clip((1 - rr) * 9, 0, 1), n); P[:, 2] += d; k_ = len(rr)
    for k in 'bt': raw_mesh('cap_' + k, T(P), np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k_ - 1) for j in range(n)]), w.m, True); out.append(bpy.data.objects['cap_' + k])
    return out
CUT = .92
def M_blk():
    s = Sh('blk'); return s.out(s.bsdf((.012, .010, .009), .95, spec=.05), haze=True)
