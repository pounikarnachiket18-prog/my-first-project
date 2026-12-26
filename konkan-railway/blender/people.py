"""Villagers and engineers: 1.5-1.75 m, seen from 5 m or more. villager() returns (body, waving arm, shoulder point)."""
import math, numpy as np, bpy
from mesh import *
from materials import M
from fisher import ell, bone
from common import lerp
COL = dict(c_white=(.78, .76, .70), c_blue=(.10, .22, .48), c_green=(.05, .30, .14), c_pink=(.72, .10, .28), c_mar=(.42, .03, .06), c_sky=(.35, .55, .72), c_khaki=(.42, .33, .18), c_vio=(.28, .08, .36), c_or=(.86, .28, .03), c_yel=(.85, .56, .06), c_teal=(.02, .33, .36), c_grey=(.30, .31, .33), hair=(.012, .010, .009), gold=(.75, .48, .10))
def paints():
    for n, c in COL.items():
        g = .3 * c[0] + .6 * c[1] + .1 * c[2]; c = tuple((.80 * v + .20 * g) * .86 for v in c); s = Sh(n); p = s.objco(); a = s.noise(p, 5., 4, .6); f = s.noise(s.scale(p, (1, 1, .35)), 13., 4, .6, dist=1.); M[n] = s.out(s.bsdf(s.mix(s.math('MULTIPLY', s.smooth(a, .4, .7), .45), c, tuple(.6 * v for v in c)), .85, nrm=s.bump(f, .6, .03), spec=.15))
UP = np.array([0, 0, 1.]); F_ = np.array([1., 0, 0]); R_ = np.array([0, -1., 0])
def villager(seed):
    """faces +x, feet at z 0; the raised right arm is a separate object pivoting at the shoulder"""
    q = np.random.RandomState(seed); w = seed % 3 == 0; kid = seed % 7 == 5; k = .68 if kid else q.uniform(.93, 1.04) * (.94 if w else 1); mb = MB(); top = ['c_white', 'c_blue', 'c_sky', 'c_khaki', 'c_yel', 'c_green', 'c_mar'][q.randint(7)]; sari = ['c_pink', 'c_green', 'c_or', 'c_vio', 'c_teal', 'c_mar', 'c_yel'][q.randint(7)]; sk = M['skin']; P = lambda *a: np.array(a, float)
    hip = P(0, 0, .92); ch = hip + UP * .46; hd = hip + UP * .77 + F_ * .03; tm = M[sari if w else top]
    mb.tube([hip - UP * .05, hip + UP * .10, hip + UP * .30, ch, hip + UP * .55, hip + UP * .60, hip + UP * .69], [.14, .165, .155 if w else .165, .18, .13, .07, .06], tm, 12)
    for s in (1, -1): ell(mb, ch + UP * .03 + R_ * s * .17, (.08, .085), tm, R_)
    ell(mb, hd, (.10, .13), sk); ell(mb, hd + F_ * .104 - UP * .01, (.018, .032), sk, UP, 6); [ell(mb, hd + F_ * .09 + R_ * s * .037 + UP * .022, (.012, .013), M['hair'], UP, 6) for s in (1, -1)]; ell(mb, hd + F_ * .098 - UP * .06, (.010, .030), M['c_mar'], R_, 6)
    if w:
        ell(mb, hd - F_ * .025 + UP * .03, (.112, .125), M['hair']); ell(mb, hd - F_ * .13 - UP * .02, (.06, .055), M['hair']); mb.torus(hd - F_ * .13 - UP * .02, (1, 0, .2), .06, .016, M['c_white'], 12, 5); ell(mb, hd + F_ * .102 + UP * .055, (.011, .011), M['c_mar'], UP, 6)
        mb.tube([hip + UP * .02, hip - UP * .30, hip - UP * .62, hip - UP * .86], [.175, .20, .235, .27], tm, 14); mb.tube([hip - UP * .84, hip - UP * .885], [.272, .275], M['gold'], 14)
        a = ch + UP * .15 - R_ * .10; mb.tube([hip + F_ * .16 + R_ * .10, ch + F_ * .17 - UP * .1, a + F_ * .04, a - F_ * .15 - UP * .12, a - F_ * .20 - UP * .55], [.07, .085, .075, .09, .10], tm, 7); mb.tube([a - F_ * .20 - UP * .53, a - F_ * .205 - UP * .58], [.104, .104], M['gold'], 7)
    else:
        h = q.randint(4) if not kid else 3
        if h == 0:
            for i, (z, r, t) in enumerate(((.06, .105, .043), (.10, .096, .047), (.135, .066, .045))): mb.torus(hd + UP * z, UP + F_ * .12 * (-1)**i, r, t, M[['c_or', 'c_pink', 'c_white', 'c_mar'][q.randint(4)] if i == 0 else 'c_or'], 16, 7)
            ell(mb, hd + UP * .15, (.085, .045), M['c_or'])
        elif h == 1: mb.add([(x * .13, y * .085, hd[2] + z) for x, y, z in ((-1, -1, .045), (1.05, -.6, .06), (1.05, .6, .06), (-1, 1, .045), (-.85, 0, .18), (.95, 0, .19))], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], M['c_white']); ell(mb, hd - F_ * .01 + UP * .01, (.104, .11), M['hair'])
        else: ell(mb, hd - F_ * .018 + UP * .032, (.108, .118), M['hair'])
        dh = seed % 4 == 1; lg = M['c_white'] if dh else M[['c_grey', 'trou', 'c_khaki'][q.randint(3)]]
        if dh: mb.tube([hip + UP * .06, hip - UP * .12, hip - UP * .42], [.165, .19, .20], lg, 12)
        else: mb.tube([hip + UP * .08, hip - UP * .12], [.17, .185], tm, 12)
        for s in (1, -1): f = P(.03 * s, -.11 * s, .07); mb.tube([hip + R_ * s * .09, (hip + f) / 2 + R_ * s * .02 + F_ * .02, f], [.115, .085, .06], lg, 8)
    for s in (1, -1): ell(mb, P(.07, -.10 * s, .04), (.045, .13), M['c_khaki'], F_, 8)
    def arm(o, sh, h, s):
        e, h = bone(sh, h, .30, .28, -UP * .5 - R_ * s * -.6); o.tube([sh, lerp(sh, e, .5), e], [.066, .058, .048], tm, 8); o.tube([lerp(sh, e, .9), e, lerp(e, h, .5), h], [.040, .044, .037, .028], sk, 8); ell(o, h + (h - e) / .28 * .05, (.038, .075), sk, h - e, 8); return h
    arm(mb, ch + UP * .05 - R_ * .20, P(.22, .30, 1.02) if q.rand() < .5 else P(.18, .16, 1.22), -1); b = mb.obj('villager')
    a = MB(); h = arm(a, P(0, 0, 0), P(.16, -.10, .52), 1)
    if seed % 4 == 0:           # a small paper tricolour
        a.cyl(h, h + P(.03, 0, .42), .006, M['wood'], 5); [a.box(h + P(.03, -.14, .39 - .06 * i), (.004, .27, .06), M[c]) for i, c in enumerate(('c_or', 'c_white', 'c_green'))]
    a = a.obj('arm'); a.parent = b; a.location = ch + UP * .05 + R_ * .20; b.scale = (k,) * 3; return b, a
class Crowd:
    def __init__(s, places, seed=1, n=18):
        """places: (x, y, z, heading)"""
        from konkan import dup
        s.q = q = np.random.RandomState(seed); V = [villager(i) for i in range(n)]; s.A = []
        for i, (x, y, z, a) in enumerate(places):
            b, r = V[i % n]; o = dup(b, (x, y, z), a + q.uniform(-.35, .35)); o.scale = b.scale * q.uniform(.95, 1.04); m = dup(r); m.parent = o; m.location = r.location; s.A.append((o, m, q.uniform(0, 6.28), q.uniform(5, 8), q.rand() < .72, o.rotation_euler.z, z))
        for b, r in V: b.location = (0, 0, -950)
    def up(s, t, k=1.):
        for o, m, p, f, w, a, z in s.A: m.rotation_euler = (.38 * k * math.sin(f * t + p) - .1, .12 * math.sin(.7 * t + p), 0) if w else (math.pi * .94, .1, 0); o.rotation_euler = (.03 * math.sin(1.3 * t + p), .02 * math.sin(1.7 * t + p), a + .10 * math.sin(.8 * t + p)); o.location.z = z + .03 * k * abs(math.sin(.5 * f * t + p)) * w
class Cloth:
    """waving tricolour, w metres wide, hoisted on a pole at p"""
    def __init__(s, p, w=1.5, pole=5.):
        n, m = 21, 11; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); s.u, s.v, s.p, s.w = u.ravel(), v.ravel(), np.array(p, float), w; s.o = raw_mesh('cloth', np.zeros((n * m, 3)), grid_faces(m, n), M['tricolour'], True, {'uvw': (np.stack([s.u, s.v, 0 * s.u], 1), 'FLOAT_VECTOR')}); mb = MB(); mb.cyl(p, s.p + [0, 0, pole], .035, M['steel'], 8); mb.obj('pole'); s.h = pole
    def up(s, t, d=(.8, .6)):
        u, v, w = s.u, s.v, s.w; a = .10 * w * u * np.sin(7 * u - 7 * t + 1.2 * v + s.p[0]) ; s.o.data.vertices.foreach_set('co', np.stack([s.p[0] + d[0] * u * w * .96 - d[1] * a, s.p[1] + d[1] * u * w * .96 + d[0] * a, s.p[2] + s.h - w * .7 + v * w * .667 - .10 * w * u * u + .02 * np.sin(5 * t + 4 * u)], 1).astype(np.float32).ravel()); s.o.data.update()
