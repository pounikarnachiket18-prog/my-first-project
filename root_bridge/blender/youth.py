"""The first years: hollowed betel-nut trunks laid over the river, with the young roots inside them."""
from bridge import *
PLAT = 1.0; G_ = []
def guides(C, yr=(-.40, .0, .40), x1=9.):
    k = M("areca", rough=.8); P = k.coord(); c = k.mix(mapr(k, k.noise(3., 6, k.node("Mapping", {"Vector": P, "Scale": (.25, 3, 3)}).outputs[0], .7), .3, .7), (.13, .095, .06, 1), (.36, .29, .20, 1)); k.base(c); k.bump(k.noise(8., 5, k.node("Mapping", {"Vector": P, "Scale": (.2, 4, 4)}).outputs[0]), .6, .01); mt = fog(k).m; r = np.random.default_rng(4); n = 13; a = np.linspace(math.pi * .98, math.pi * 2.02, n)
    for y in yr:
        x = -L_ + .6
        while x < x1:
            l = r.uniform(4.5, 6); xs = np.linspace(x, x + l, 24); R = .175; V = []
            for rr in (R, R - .03):
                for q in xs: z = float(deckz(q)) + .02 + .05 * (1 if int(x * 3) % 2 else 0); V += [(q, y + rr * math.cos(b), z + rr * math.sin(b)) for b in a]
            m = len(xs); I = np.arange(2 * m * n).reshape(2, m, n); F = [(I[0, i, j], I[0, i, j + 1], I[0, i + 1, j + 1], I[0, i + 1, j]) for i in range(m - 1) for j in range(n - 1)] + [(I[1, i, j], I[1, i + 1, j], I[1, i + 1, j + 1], I[1, i, j + 1]) for i in range(m - 1) for j in range(n - 1)] + [(I[0, i, j], I[0, i + 1, j], I[1, i + 1, j], I[1, i, j]) for i in range(m - 1) for j in (0, n - 1)]; G_.append(fmesh("areca", V, F, mt, C)); x += l - .5
    S = Strands(8); bm = bamboomat("bamboo2")
    for x in np.arange(-L_ + 1.4, x1, 2.1):
        z = float(deckz(x)) - .16
        S.add([(x, -1.1, z), (x, 1.1, z)], .045, 8)
        for sd in (-1, 1): zb = max(gz(x, sd * 1.3), -1.5); S.add([(x + .1, sd * 1.45, zb - .3), (x, sd * .78, z), (x, sd * .55, z + 1.3)], .05, 8)
    for sd in (-1, 1): S.add([(q, sd * .92, float(deckz(q)) + .88) for q in np.linspace(-L_ + .6, x1, 14)], .035, 8)
    pz = float(deckz(-14.4)) - PLAT                                               # bamboo platforms for the people at work
    for sd in (-1, 1):
        for x in np.arange(-16.7, -11.6, .085): S.add([(x + r.normal(0, .008), sd * .84, pz - .04), (x + r.normal(0, .008), sd * (1.92 + r.normal(0, .04)), pz - .04)], .036, 7)
        for y in (.95, 1.8): S.add([(-16.9, sd * y, pz - .12), (-11.4, sd * y, pz - .12)], .045, 8)
        for x in (-16., -14.2, -12.2):
            for y in (.95, 1.8): S.add([(x, sd * y, gz(x, sd * y) - .3), (x, sd * y, pz - .05)], .045, 8)
    G_.append(S.build("scaf", C, bm)); return S, bm
def young(C, mat, reach, yr=(-.40, .0, .40), thick=1.):
    """the young roots, fed through by hand; reach is how far over the river the tips have come. Same roots every call."""
    Y = Strands(14); r = Y.r
    for y in yr:
        for i in range(4):
            e = max(reach - 3.5 * r.random(), -L_ - 1.); xs = np.linspace(-L_ - 1.9, e, 70); u = ss(-L_ - 1.9, -L_ + .9, xs); z = deckz(xs) + .035 + .02 * i * .6 + .10 * r.random() * np.sin(xs * .9 + i); z = z * u + (1 - u) * (deckz(-L_) + 1.9 + .5 * r.random()); Y.add(np.stack([xs, y * u + (1 - u) * r.normal(0, .9) + .05 * np.sin(xs * 1.7 + i * 2) * u, z], 1), np.linspace(.030, .011, 70) * r.uniform(.7, 1.25) * thick, 7)
        for i in range(3): a = -L_ + r.uniform(.2, 3.5); z = float(deckz(a)); Y.add(sm([(a - 1.6, y + r.normal(0, .5), z + 4.2), (a - .5, y + r.normal(0, .15), z + 1.5), (a, y, z + .10), (a + 1.6, y, float(deckz(a + 1.6)) + .06)], 30), np.linspace(.032, .012, 30), 6)
    return Y.build("young", C, mat)
