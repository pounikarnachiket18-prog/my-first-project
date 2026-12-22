"""Two village fishermen in a painted wooden boat: cast net, haul, lift the catch. Everything is re-posed per frame with constant topology."""
import bpy, numpy as np, math
from mesh import *
from common import *
from scipy.interpolate import PchipInterpolator
# (first visible, last visible, cast start)
CASTS = [(-1, 14.6, .5), (33.5, 40.8, 34.2), (54.9, 66, 59.3)]
X0 = .95; FL = .17                         # where the caster stands, boat floor height
FWD = np.array([.42, -.907, 0]); SIDE = np.array([.907, .42, 0]); UP = np.array([0, 0, 1.])
LAND = np.array([X0, 0, 0]) + FWD * 4.3
A_ = np.linspace(0, 2 * np.pi, 20, endpoint=False)

def keyed(ks): 
    t = [k[0] for k in ks]; f = PchipInterpolator(t, np.array([k[1] for k in ks], float)); return lambda x: f(min(max(x, t[0]), t[-1]))
HR = keyed([(0, (.32, -.24, 1.12)), (.85, (-.25, -.58, 1.02)), (1.15, (.62, -.05, 1.52)), (1.9, (.52, -.12, 1.16)), (2.7, (.46, -.12, 1.10)), (4.5, (.40, -.12, 1.15)), (5.0, (.46, -.10, 1.78)), (5.9, (.44, -.10, 1.80)), (6.7, (.42, -.12, .72)), (7.4, (.26, -.28, .92))])
HL = keyed([(0, (.32, .22, 1.08)), (.85, (.06, -.42, 1.12)), (1.15, (.62, .34, 1.46)), (1.9, (.48, .16, 1.22)), (2.7, (.44, .14, 1.18)), (4.5, (.40, .14, 1.12)), (5.0, (.42, .14, 1.52)), (5.9, (.42, .14, 1.54)), (6.7, (.40, .14, .66)), (7.4, (.26, .28, .92))])
TW = keyed([(0, 0), (.85, -.75), (1.2, .45), (2, .1), (7.4, 0)]); LEAN = keyed([(0, .05), (.85, -.10), (1.2, .26), (2.7, .10), (4.4, .22), (5, -.06), (5.9, -.04), (6.7, .55), (7.4, .05)])

def ell(mb, c, r, mat, up=(0, 0, 1), n=12):
    u = np.linspace(-1, 1, 8); c = np.array(c, float); d = np.array(up, float); d /= np.linalg.norm(d)
    mb.tube([c + d * r[1] * k for k in u], np.maximum(r[0] * np.sqrt(1 - u * u), .004), mat, n)
def bone(a, b, l1, l2, hint):
    """two-bone elbow/knee position"""
    a, b, h = (np.array(v, float) for v in (a, b, hint)); d = b - a; L = np.linalg.norm(d); d = d / L
    if L > (l1 + l2) * .995: L = (l1 + l2) * .995; b = a + d * L
    k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = h - d * h.dot(d); h /= np.linalg.norm(h) + 1e-9
    return a + d * k + h * math.sqrt(max(l1 * l1 - k * k, 0)), b

def person(mb, M, hip, f, tw, lean, hr, hl, feet, shirt, turban, seated=False):
    """hip: world pelvis, f: facing dir (xy), hands in boat space"""
    f = np.array(f, float); s = np.array([f[1], -f[0], 0.]) * 1.; hip = np.array(hip, float)
    ax = UP * math.cos(lean) + f * math.sin(lean); c, q = math.cos(tw), math.sin(tw); r = s * c + f * q; ff = f * c - s * q      # r = right-hand side
    ch = hip + ax * .46; nk = hip + ax * .60; hd = hip + ax * .78 + ff * .03
    # torso: slightly flattened tube
    mb.tube([hip - ax * .05, hip + ax * .10, hip + ax * .30, ch, hip + ax * .55, nk, hip + ax * .69], [.13, .165, .165, .18, .13, .07, .062], M[shirt], 12)
    for k in (1, -1): ell(mb, ch + ax * .03 + r * k * .17, (.085, .09), M[shirt], r)
    ell(mb, hd, (.105, .135), M['skin'], ax); ell(mb, hd + ff * .108 - ax * .01, (.02, .035), M['skin'], ax, 6)
    ell(mb, hd + ff * .098 - ax * .052, (.018, .055), M['black'], r, 6)
    for k in (1, -1): ell(mb, hd + ff * .092 + r * k * .038 + ax * .022, (.012, .014), M['black'], ax, 6)
    # pheta (turban): wound coils and a loose tail
    for i, (z, R_, w) in enumerate(((.065, .108, .045), (.105, .10, .05), (.145, .07, .05))): mb.torus(hd + ax * z - ff * .008 + r * .006 * (-1)**i, ax + ff * .12 * (-1)**i, R_, w, M[turban], 16, 7)
    ell(mb, hd + ax * .16, (.09, .05), M[turban], ax); mb.tube([hd - ff * .11 + ax * .08, hd - ff * .17 - ax * .06, hd - ff * .17 - ax * .24], [.045, .05, .03], M[turban], 6)
    # gamcha over the shoulder
    a = ch + ax * .14 + r * .11; mb.tube([a + ff * .15 - ax * .36, a + ff * .17 - ax * .10, a + ff * .03 + ax * .035, a - ff * .15 - ax * .10, a - ff * .17 - ax * .34], [.045, .055, .06, .055, .045], M['rang_r'], 6)
    for k, h in ((1, hr), (-1, hl)):
        sh = ch + ax * .05 + r * k * .20; e, h = bone(sh, h, .31, .30, -UP * .8 + r * k * .8 - ff * .3); mb.tube([sh, lerp(sh, e, .5), e], [.07, .062, .052], M[shirt], 8); mb.tube([lerp(sh, e, .9), e, lerp(e, h, .5), h], [.04, .046, .04, .03], M['skin'], 8); ell(mb, h, (.045, .055), M['skin'], h - e, 8)
    mb.torus(hip + ax * .07, ax, .155, .03, M['rang_w'], 16, 6); ell(mb, hip - UP * .02, (.185, .16), M['rang_w'])
    for k, ft in zip((1, -1), feet):
        ft = np.array(ft, float); h = hip + s * k * .10; an = ft + UP * .09; kn, an = bone(h, an, .46, .46, f + UP * (.9 if seated else .0)); mb.tube([h, lerp(h, kn, .5), kn, lerp(kn, an, .28)], [.13, .125, .10, .092], M['rang_w'], 9); mb.tube([lerp(kn, an, .2), lerp(kn, an, .5), an], [.055, .058, .038], M['skin'], 8); ell(mb, ft + UP * .045 + f * .06, (.048, .13), M['skin'], f, 8)

def hull(mb, M):
    n = 25; m = 9; u = np.linspace(-1, 1, n); L = 3.05
    def skin(off, zb):
        V = []
        for a in u:
            b = abs(a); w = max(.80 * (1 - b**2.7)**.62, .015) - off; w = max(w, .008); zk = -.30 + .80 * b**3.2 + zb; zg = .42 + .55 * b**2.6
            for j in range(m): q = -math.pi / 2 + math.pi * j / (m - 1); c_ = abs(math.sin(q))**.75 * math.copysign(1, q); V.append((a * (L - off * .6), w * c_, zg - (zg - zk) * max(math.cos(q), 0)**.8))
        return np.array(V)
    A = skin(0, 0); B = skin(.055, .10); i = lambda a, b: a * m + b; F = [(i(a, b), i(a + 1, b), i(a + 1, b + 1), i(a, b + 1)) for a in range(n - 1) for b in range(m - 1)]
    lo = [f for k, f in enumerate(F) if 1 <= k % (m - 1) <= m - 3]; hi = [f for k, f in enumerate(F) if not 1 <= k % (m - 1) <= m - 3]
    mb.add(A, [f[::-1] for f in lo], M['wood_dark'], True); mb.add(A, [f[::-1] for f in hi], M['boat_blue'], True); mb.add(B, F, M['wood'], True)
    for s in (0, m - 1): mb.tube([A[i(a, s)] + [0, 0, .015] for a in range(n)], .045, M['rang_y'], 6)
    for s in (1, m - 2): mb.tube([A[i(a, s)] * [1, 1.01, 1] for a in range(1, n - 1)], .02, M['rang_w'], 5)
    x = np.linspace(-2.25, 2.25, 19)
    for a in x: mb.box((a, 0, FL - .03), (.23, 2 * .70 * (1 - (abs(a) / L)**2.7)**.62, .05), M['wood'])
    for a in (-1.75, -.35, 2.1): mb.box((a, 0, .42), (.30, 2 * .77 * (1 - (abs(a) / L)**2.7)**.62, .05), M['wood_dark'])
    # catch basket, water pot
    mb.lathe((.1, .22, FL), (.1, .22, 1), [(0, .20), (.12, .27), (.26, .30), (.30, .32), (.27, .27), (.08, .22), (.07, .01)], M['cane_dry'], 14, False); mb.lathe((-1.05, -.3, FL), (-1.05, -.3, 1), [(0, .08), (.08, .16), (.18, .17), (.27, .08), (.32, .11)], M['bronze'], 14, False)
    # garland on the prow, lantern hoop at the stern
    p = np.array([L - .07, 0, .97]); mb.torus(p - [.22, 0, .12], (1, 0, .3), .16, .035, M['marigold_o'], 18, 6); mb.torus(p - [.27, 0, .12], (1, 0, .3), .17, .03, M['marigold_y'], 18, 6)
    mb.tube([(-2.6, 0, .55), (-2.62, 0, 1.6), (-2.5, 0, 2.0), (-2.25, 0, 2.08), (-2.12, 0, 1.98)], .025, M['wood_dark'], 6); mb.cyl((-2.12, 0, 1.68), (-2.12, 0, 1.71), .09, M['bronze'], 10); mb.lathe((-2.12, 0, 1.90), (-2.12, 0, 3), [(0, .10), (.07, .03), (.10, .01)], M['bronze'], 10)

class Fisher:
    def __init__(w, sc, M):
        w.M = M; w.sc = sc; mb = MB(); hull(mb, M); w.boat = mb.obj('fboat'); g = MB(); ell(g, (-2.12, 0, 1.80), (.075, .10), M['flame']); w.lan = g.obj('flant'); w.parts = {}
        l = bpy.data.lights.new('fl', 'POINT'); l.color = (1, .58, .24); l.shadow_soft_size = .1; l.energy = 0; w.li = bpy.data.objects.new('fl', l); sc.collection.objects.link(w.li); w.li.hide_render = True
    def dyn(w, nm, mb):
        V = np.vstack(mb.v)
        if nm not in w.parts: w.parts[nm] = mb.obj(nm)
        else: o = w.parts[nm]; assert len(o.data.vertices) == len(V); o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update()
        return w.parts[nm]
    @staticmethod
    def place(t):
        if t < 20:       # anchored across the stream, then paddled away upstream before the boulders arrive
            g = max(t - 7.3, 0); y = 12.5 + 1.75 * (g - .8 * (1 - math.exp(-g / .8))); u = float(ss(7.1, 9.0, t)); s = 1.0; hd = math.radians(16) * (1 - u) + (math.pi / 2 - math.atan2(float(xc(y + s) - xc(y - s)), 2 * s)) * u; return float(xc(y)) - 2.0 + 1.4 * u, y, hd, float(ss(7.0, 7.6, t))
        if t < 50: return float(xc(17.)) - 1.7, 17., math.radians(14) + .03 * math.sin(.5 * t), 0.
        return float(xc(-70.)) + .2, -70., math.radians(12) + .04 * math.sin(.5 * t), 0.
    def update(w, t, water, dusk_):
        M = w.M; act = [c for c in CASTS if c[0] <= t <= c[1]]; objs = [w.boat, w.lan] + list(w.parts.values())
        if not act:
            for o in objs + [w.li]: o.hide_render = True
            return
        ta = t - act[0][2]; x, y, h, go = w.place(t); wx, wy, wz = water; near = (wx - x)**2 + (wy - y)**2 < 2.; z = float(wz[near].mean()) + .02 * math.sin(1.7 * t)
        # ---------------------------------------------------- caster
        O = np.array([X0, 0, FL]); loc = lambda p: O + FWD * p[0] - SIDE * p[1] + UP * p[2]
        hr, hl = HR(ta).copy(), HL(ta).copy()
        if 2.5 < ta < 4.7: k = float(ss(2.5, 2.8, ta) * (1 - ss(4.4, 4.7, ta))); a = 7.5 * (ta - 2.5); hr += k * np.array([.14 * math.sin(a), 0, .09 * math.cos(a)]); hl += k * np.array([-.14 * math.sin(a), 0, -.09 * math.cos(a)])
        hr, hl = loc(hr), loc(hl); ln = float(LEAN(ta)); cr = .10 + .10 * float(ss(1.9, 2.8, ta) * (1 - ss(4.5, 5, ta))) + .22 * float(ss(5.9, 6.7, ta) * (1 - ss(6.7, 7.4, ta)))
        hip = O + UP * (.98 - cr) - FWD * (.25 * ln); mb = MB(); person(mb, M, hip, FWD, -float(TW(ta)), ln, hr, hl, [O + SIDE * .24 + FWD * .10, O - SIDE * .24 - FWD * .10], 'rang_w', 'marigold_o')
        # ---------------------------------------------------- helmsman with paddle
        ph = 3.4 * t; st = go; a = math.sin(ph) * st; b = math.cos(ph) * st; bh = np.array([-1.75, 0, .47]); top = bh + [.38 + .20 * a, .10, .78 - .04 * b]; tip = bh + [.75 + .62 * a, 1.28, -.80 + .30 * max(b, -.2) + (1 - st) * .42]
        if st < 1: tip = lerp(bh + [1.3, .95, .02], tip, st)      # paddle rests across the gunwale while the net is out
        person(mb, M, bh + UP * .14, (1, 0, 0), .10 * a, .12 + .12 * a, lerp(top, tip, .02), lerp(top, tip, .36), [(-1.05, -.2, FL), (-1.05, .2, FL)], 'boat_blue', 'rang_r', True)
        d = (tip - top) / np.linalg.norm(tip - top); mb.tube([top - d * .08, top + d * .02, lerp(top, tip, .7)], [.03, .026, .026], M['wood'], 7); mb.tube([lerp(top, tip, .68), lerp(top, tip, .75), tip, tip + d * .12], [.026, .10, .11, .01], M['wood'], 6)
        # ---------------------------------------------------- net: apex, rim centre, rim radius
        hang = lambda: (hr - UP * .03, hr - UP * .78, .17)
        bas = (np.array([.62, .28, FL + .22]), np.array([.55, .30, FL + .03]), .30)
        ap, rc, rr = hang(); sink = 0.
        if 1.12 < ta <= 1.95:
            u = (ta - 1.12) / .83; p0 = loc(HR(1.12)) - UP * .3; c = lerp(p0, LAND, u) + UP * (1.5 * 4 * u * (1 - u) * .8); rr = .2 + 1.75 * float(ss(0, .85, u)); k = 1 - float(ss(0, .3, u)); ap = lerp(c + UP * .42 - FWD * .25, hr, k); rc = lerp(c - UP * .12, hr - UP * .78, k)
        elif 1.95 < ta <= 4.75:
            v = float(ss(2.75, 4.75, ta)); s1 = float(ss(1.95, 2.8, ta)); side = np.array([X0, 0, 0]) + FWD * .95
            c = lerp(LAND, side, min(v * 1.25, 1)); rr = lerp(1.95, .22, v**.8); lift = float(ss(.72, 1, v)); ap = lerp(c + UP * (.30 - .40 * s1 + .45 * v), hr, lift); rc = lerp(c + UP * (.02 - .75 * s1), hr - UP * .82, lift)
            rr = lerp(rr, .20, lift)
        elif ta > 6.0:
            v = float(ss(6.0, 6.8, ta)); ap, rc, rr = lerp(ap, bas[0], v), lerp(rc, bas[1], v), lerp(rr, bas[2], v)
        nr = 7; full = float(ss(3.9, 4.6, ta)); P = []
        for i in range(nr + 1):
            s_ = i / nr; c = lerp(ap, rc, s_); r_ = rr * (s_**.8 if rr > .5 else (math.sin(min(s_ * 1.25, 1) * math.pi * .62) + .06 + .25 * full * math.exp(-((s_ - .8) / .2)**2)))
            P.append(np.stack([c[0] + r_ * np.cos(A_ + .15 * s_), c[1] + r_ * np.sin(A_ + .15 * s_), c[2] + .05 * rr * s_ * np.sin(3 * A_ + 5 * t)], 1))
        nt = MB()
        for i in range(1, nr + 1): nt.tube(np.vstack([P[i], P[i][:1]]), .034 if i == nr else .015, M['net'], 4)
        for j in range(20): nt.tube([P[i][(j + (i % 2)) % 20] for i in range(nr + 1)], .015, M['net'], 4)
        sag = .25 * float(ss(1.2, 1.9, ta) * (1 - ss(3, 4.4, ta))); nt.tube([lerp(hr, ap, u) - UP * sag * math.sin(math.pi * u) for u in np.linspace(0, 1, 9)], .014, M['net'], 5)
        # ripple ring where the net lands
        u = min(max((ta - 1.95) / 1.5, 0), 1); w_ = .06 * (1 - u) * (u > 0) + 1e-4; nt.torus(LAND + UP * (.02 if u < 1 else -.5), (0, 0, 1), 1.95 + .9 * u, w_, M['rang_w'], 40, 5)
        # ---------------------------------------------------- fish
        fi = MB()
        for i in range(6):
            wig = math.sin(13 * t + 1.9 * i) * (1 - .8 * float(ss(6.4, 8, ta))); an = 1.05 * i; q = np.array([math.cos(an + .3 * wig), math.sin(an + .3 * wig), .55 * math.sin(2.1 * i) + .25 * wig]); q /= np.linalg.norm(q)
            c = lerp(ap, rc, .72 + .045 * i) + np.array([math.cos(2.4 * i), math.sin(2.4 * i), 0]) * .10 if ta < 6.7 else np.array([.1 + .1 * math.cos(2.4 * i), .22 + .1 * math.sin(2.4 * i), FL + .27])
            if 6.0 < ta <= 6.9: v = float(ss(6.1, 6.7, ta)); c = lerp(lerp(ap, rc, .72 + .045 * i), np.array([.1 + .1 * math.cos(2.4 * i), .22 + .1 * math.sin(2.4 * i), FL + .27]), v)
            if ta < 3.8: c = np.array([0, 0, -.5 if t < 50 or True else 0]) + LAND * .0
            fish(fi, M, c, q, .27 if ta >= 3.8 else .001, .3 * wig)
        # one fish leaps clear of the closing net
        u = (ta - 2.95) / .75; on = 0 < u < 1; c = LAND + SIDE * (1.9 + 1.1 * u) + UP * (4 * .85 * u * (1 - u) - .12); q = SIDE * 1.1 + UP * 3.4 * (1 - 2 * u); fish(fi, M, c, q / np.linalg.norm(q), .30 if on else .001, .4 * math.sin(20 * t))
        w.dyn('fpeople', mb); w.dyn('fnet', nt); w.dyn('ffish', fi)
        for o in [w.boat, w.lan] + list(w.parts.values()): o.hide_render = False; o.location = (x, y, z); o.rotation_euler = (.025 * math.sin(1.3 * t) + (.03 * math.sin(6 * t) if 1 < ta < 5 else 0), .02 * math.sin(1.7 * t), h)
        k = max(.12, float(dusk_)); w.lan.color = (k, k, k, 1); w.li.hide_render = dusk_ < .1; w.li.data.energy = 1100 * dusk_; w.li.location = (x + math.cos(h) * -1.7, y + math.sin(h) * -1.7, z + 2.3)

def fish(mb, M, c, d, L, bend):
    c = np.array(c, float); d = np.array(d, float); s = np.cross(d, UP); s /= np.linalg.norm(s) + 1e-6; u = np.array([-1, -.72, -.3, .15, .6, 1]); P = [c + d * L * a + s * L * bend * a * a for a in u]
    mb.tube(P, L * np.array([.05, .10, .24, .28, .18, .02]), M['fish'], 8); n = np.cross(s, d); a = P[0]; mb.add([a, a - d * L * .42 + n * L * .34, a - d * L * .22, a - d * L * .42 - n * L * .34], [(0, 1, 2), (0, 2, 3)], M['fish'], False)
