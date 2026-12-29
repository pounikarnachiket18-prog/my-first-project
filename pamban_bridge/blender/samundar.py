"""The shallow turquoise strait: a moving wave mesh, foam at the piles, bow waves and wakes, and the low palm coast on both sides."""
from steel import *
r_ = np.random.default_rng(8); WV = [(l, a, th, ph) for l, a, th, ph in zip((31, 21, 14.5, 10.2, 7.3, 5.2, 3.8, 2.7), (.10, .11, .105, .09, .072, .055, .038, .026), r_.normal(.85, .42, 8), r_.uniform(0, 6.28, 8))]
class Sea:
    def __init__(s, C, c=(0, 0), d=.45, near=60, far=9000, piles=()):
        """c: centre of the fine part of the mesh; d: its spacing."""
        ax = lambda m: np.r_[-(q := s.ax(d, near, far))[:0:-1], q] + m; s.xs, s.ys = ax(c[0]), ax(c[1]); s.X, s.Y = np.meshgrid(s.xs, s.ys, indexing='ij'); g = np.maximum(np.gradient(s.xs)[:, None], np.gradient(s.ys)[None]); s.g = g; X, Y = s.X, s.Y; f = np.zeros(X.shape)
        for x, y, r in piles: i0, i1 = np.searchsorted(s.xs, [x - 6, x + 6]); j0, j1 = np.searchsorted(s.ys, [y - 6, y + 6]); e = np.hypot(X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y) - r; f[i0:i1, j0:j1] = np.maximum(f[i0:i1, j0:j1], .8 * np.exp(-np.maximum(e, 0) / .45))
        s.f0 = f; s.ships = []; s.o = fmesh("sea", np.stack([X, Y, X * 0], -1).reshape(-1, 3), grid(s.xs, s.ys), s.mat(), C, dict(foam=f.ravel(), crest=(X * 0).ravel(), churn=(X * 0).ravel())); s.tick(0.); print("sea", X.shape, flush=True)
    @staticmethod
    def ax(d, near, far):
        q = [0.]
        while q[-1] < far: q.append(q[-1] + min(d + max(q[-1] - near, 0) * .035, 160))
        return np.array(q)
    def mat(s):
        k = M("sea", rough=.05, IOR=1.33, Specular_IOR_Level=.5); m = k.math; P = k.pos(); T = k.node("Value"); s.T = T.outputs[0]; d = k.node("CameraData").outputs["View Distance"]; fade = m('POWER', math.e, m('DIVIDE', d, -170.)); at = lambda n: k.node("Attribute", attribute_name=n).outputs[2]; fo, cr, ch = at("foam"), at("crest"), at("churn"); q = k.node("SeparateXYZ", {0: P}).outputs
        mv = k.node("CombineXYZ", {0: m('ADD', q[0], m('MULTIPLY', s.T, .8)), 1: m('ADD', q[1], m('MULTIPLY', s.T, .7)), 2: m('MULTIPLY', s.T, .35)}).outputs[0]; patch = k.noise(.0065, 5, k.scale(P, (1, .7, 1)), .6); c = k.mix(mapr(k, patch, .36, .64), (.003, .118, .165, 1), (.012, .245, .255, 1)); c = k.mix(mapr(k, k.noise(.0021, 4, P), .50, .68, 0, .8), c, (.002, .075, .135, 1)); c = k.mix(mapr(k, cr, .05, .34, 0, .6), c, (.030, .40, .37, 1)); c = k.mix(mapr(k, d, 900., 5200., 0, .85), c, (.004, .085, .185, 1)); c = k.mix(m('MULTIPLY', ch, .75), c, (.16, .56, .52, 1))
        lace = k.noise(.55, 8, mv, .74); fine = k.noise(3.1, 6, mv, .75); w = mapr(k, m('ADD', m('MULTIPLY', fo, 1.15), m('MULTIPLY', m('SUBTRACT', m('ADD', m('MULTIPLY', lace, .6), m('MULTIPLY', fine, .4)), .5), 1.7)), .50, .80); w = m('MULTIPLY', w, mapr(k, fo, .02, .16)); wc = m('MULTIPLY', mapr(k, k.noise(.16, 7, k.scale(mv, (1, 1.7, 1)), .72), .685, .74), mapr(k, d, 40., 160., .15, .8)); w = m('MAXIMUM', w, wc); k.base(k.mix(w, c, (.86, .92, .92, 1)))
        k.link(m('ADD', m('ADD', .05, m('MULTIPLY', m('SUBTRACT', 1., fade), .16)), m('MULTIPLY', w, .6)), k.b.inputs["Roughness"]); h = m('ADD', m('MULTIPLY', m('SUBTRACT', 1., m('ABSOLUTE', m('SUBTRACT', m('MULTIPLY', k.noise(.62, 6, k.scale(mv, (1, 1.5, 1)), .62), 2.), 1.))), .75), m('ADD', m('MULTIPLY', k.noise(.11, 4, mv, .55), 1.5), m('MULTIPLY', fine, m('MULTIPLY', .05, fade)))); k.bump(m('ADD', h, m('MULTIPLY', w, .10)), .85, .50); return haze(k).m
    def level(s, X, Y, t, g=.45):
        z = 0.
        for l, a, th, ph in WV: k = 2 * PI / l; w = math.sqrt(9.81 * k); f = np.clip((l / (g + 1e-6) - 3.) / 3., 0, 1); p = k * (X * math.cos(th) + Y * math.sin(th)) - w * t + ph; z = z + a * f * (np.sin(p) + .30 * np.cos(2 * p))
        return z
    def ship(s, fn, L, B): s.ships.append((fn, L, B))
    def tick(s, t):
        """fn(t) -> (x, y, heading, speed); the wake is worked out from where the ship is now."""
        s.T.default_value = t; Z = s.level(s.X, s.Y, t, s.g); F = s.f0 * (.75 + .5 * vnoise(s.X * .9 + 3 * t, s.Y * .9, 4)); K = s.X * 0
        for fn, L, B in s.ships:
            x, y, a, v = fn(t); u = (s.X - x) * math.cos(a) + (s.Y - y) * math.sin(a); w = np.abs(-(s.X - x) * math.sin(a) + (s.Y - y) * math.cos(a)); b = L / 2 - u; k = min(v / 6., 1.); on = b > -3; arm = .36 * np.maximum(b, 0) + .4                    # distance behind the stem; the arms of the V
            j = vnoise(s.X * .7, s.Y * .7, 9) - .5; amp = np.exp(-np.maximum(b, 0) / (L * .9)); r = np.exp(-((w - arm - j * 1.2) / (.55 + .035 * np.maximum(b, 0))) ** 2) * on; Z = Z + .75 * k * amp * r - .3 * k * amp * np.exp(-((w - arm + 1.8) / 1.6) ** 2) * on; F = np.maximum(F, r * amp * 1.05 * k)
            hull = B / 2 * np.clip(1 - np.maximum((u - L * .18) / (L * .32), 0) ** 2, 0, 1); side_ = np.exp(-np.maximum(w - hull, 0) / 1.0) * (u < L / 2) * (u > -L / 2) ; F = np.maximum(F, .8 * side_ * k); c = b - L; wd = B * .42 + .085 * np.maximum(c, 0); st = np.exp(-(w / wd) ** 4) * (c > -2) * np.exp(-np.maximum(c, 0) / 150.); K = np.maximum(K, st * k); F = np.maximum(F, st * k * (.30 + .75 * np.exp(-np.maximum(c, 0) / 26.) + .35 * np.exp(-((w - wd) / (.2 * wd + .3)) ** 2))); Z = Z + .16 * st * np.sin(c * .55) * k
        me = s.o.data; me.vertices.foreach_set("co", np.stack([s.X, s.Y, Z], -1).astype(np.float32).ravel()); [me.attributes[n].data.foreach_set("value", np.asarray(q, np.float32).ravel()) for n, q in (("foam", np.clip(F, 0, 1.2)), ("crest", np.clip(Z, 0, 1)), ("churn", K))]; me.update()
def coast(C, x0, sgn, seed=1, temple=False):
    """a low sandy shore starting at x0 and running away from the bridge: beach, palms, houses."""
    r = np.random.default_rng(seed); xs = np.r_[np.arange(0, 60, 3.), np.arange(60, 500, 14.), np.arange(500, 5000, 120.)]; ys = np.arange(-2600, 2601, 14.); X, Y = np.meshgrid(xs, ys, indexing='ij'); edge = 60 * (fbm(ys, ys * 0, .004, 4, seed) - .5) * 2 + .00016 * ys ** 2; Z = -1.5 + 3.6 * ss(-6, 38, X - 20 - 0 * edge) + 2.2 * (fbm(X, Y, .02, 3, seed + 2) - .4) * ss(20, 90, X); W = x0 + sgn * (X + edge[None]); k = M(f"shore{seed}", rough=.95); P = k.pos(); z = k.node("SeparateXYZ", {0: P}).outputs[2]; c = k.mix(mapr(k, k.math('ADD', z, k.math('MULTIPLY', k.noise(.05, 5, P), 1.6)), 2.6, 3.4), (.66, .55, .38, 1), (.12, .15, .045, 1)); k.base(c); F = grid(xs, ys); fmesh("shore", np.stack([W, Y, Z], -1).reshape(-1, 3), F if sgn > 0 else F[:, ::-1], haze(k).m, C)
    lf = leafmat("palmfar", (.030, .085, .012), (.055, .13, .018), (.10, .15, .03)); bk = barkm("palmbark", (.20, .16, .12), 0.); PR = [jungle.palm(f"cp{seed}{i}", 40 + i, h, 4.4, 17, lf, bk, C, seg=6, leaf=14, wide=.10) for i, h in enumerate((9., 11., 13.))]; [setattr(o, 'hide_render', True) for o in PR]
    n = 2600; x = 32 + r.gamma(1.6, 90, n); y = r.uniform(-1500, 1500, n); e = np.interp(y, ys, edge); scatter(f"palms{seed}", np.c_[x0 + sgn * (x + e), y, 0 * x + 1.4], r.integers(0, 3, n), r.uniform(0, 6.28, n), r.uniform(.75, 1.25, n), PR, C, r.random(n), r.normal(0, .07, (n, 2)))
    H = []
    for i, col in enumerate(((.78, .74, .66), (.55, .70, .74), (.80, .62, .42), (.74, .50, .46), (.86, .86, .84))): b = Bt(f"hs{seed}{i}", paint(f"wall{i}", col, .85, 0., .5), C); h = 3.4 + 2.2 * (i % 3); b.box((0, 0, h / 2), (8, 7, h)); b.box((0, 0, h + .1), (8.8, 7.8, .25)); b.box((2, 1.5, h + 1.), (2.4, 2.4, 1.9)); o = b.done(); o.hide_render = True; H.append(o)
    n = 420; x = 62 + r.gamma(1.8, 70, n); y = r.normal(0, 520, n); e = np.interp(y, ys, edge); scatter(f"town{seed}", np.c_[x0 + sgn * (x + e), y, 0 * x + 1.4], r.integers(0, 5, n), r.choice([0, PI / 2], n) + r.normal(0, .1, n), r.uniform(.8, 1.3, n), H, C)
    if temple:                                                                   # the tall gate tower of the island's great temple on the skyline
        b = Bt("gopuram", paint("gopuram", (.80, .70, .50), .8, 0., .45), C); X_, Y_ = x0 + sgn * 330, 210.; b.box((X_, Y_, 6), (24, 34, 12)); [(b.box((X_, Y_, 12 + 3.6 * i + 1.6), (22 - 1.75 * i, 31 - 2.6 * i, 3.2)), b.box((X_, Y_, 12 + 3.6 * i + 3.4), (23 - 1.75 * i, 32 - 2.6 * i, .5)), [b.box((X_ + a * (11 - .87 * i), Y_ + q * (24 - 2 * i) / 5, 12 + 3.6 * i + 1.5), (.9, 1.8, 2.3)) for a in (-1, 1) for q in (-2, -1, 0, 1, 2)]) for i in range(9)]; b.tube((X_, Y_ - 5, 46.4), (X_, Y_ + 5, 46.4), 2.4, n=18); [b.tube((X_, Y_ + q * 2, 48.6), (X_, Y_ + q * 2, 51), .4, .08) for q in (-2, -1, 0, 1, 2)]; b.done()
def piles():
    import pul; a0 = pul.X1 + 11.6; P = []
    for e in (-1, 1): P += [(e * (pul.X1 + q) + a, b, .75) for q in (1.1, 9.6) for a in (-1.2, 1.2) for b in (-7, -2.4, 2.4, 7)] + [(e * (a0 + pul.AP * i), y, .62) for i in range(46) for y in (-2.1, 2.1)]
    return P + [(pul.X1 + 27 + a, -11.5 + b, .55) for a in (-9, -3, 3, 9) for b in (-3.6, 3.6)]
