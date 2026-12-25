"""Second half of the film's shots: the pilot's fight and jump, reactions, near misses, the field and the 1970 ending. Registered by film.py."""
import film
from film import *
Z = lambda x, y: float(height(x, y)); V3 = lambda *a: np.array(a, float)
def notrail(): clear(bpy.data.collections["TRAILS"])
def solo(w, C, who, clip, name="PIL"):
    """One free-standing figure whose mesh is posed by hand: returns (object, pose(u in cycles))."""
    me = w.cr.base[who].data.copy(); o = bpy.data.objects.new(name, me); C.objects.link(o); A_ = w.cr.clip[f"{who}_{clip}"]
    def f(u, loop=True): u = (u % 1) * len(A_) if loop else min(1, max(0, u)) * (len(A_) - 1.001); i = int(u); k = u - i; me.vertices.foreach_set("co", A_[i] * (1 - k) + A_[(i + 1) % len(A_)] * k); me.update()
    return o, f
def cockpit_man(w, C, nm, clip):
    """A pilot strapped into plane nm, in place of the calm one."""
    o, f = solo(w, C, "P1", clip, "CP_" + nm); o.parent = w.pl[nm]; o.rotation_euler = (0, 0, math.pi / 2); o.location = (-.22, 0, -.02 - float(w.cr.clip["P1_seatz"][0])); w.seat[nm].hide_render = True; return f
def rows(g, x0, x1, y0, y1, n, gap=.62, avoid=None, face=0., jit=.25):
    P = []; k = 0; cell = set()
    while len(P) < n and k < 60 * n:
        k += 1; x, y = g.uniform(x0, x1), g.uniform(y0, y1); q = (round(x / gap), round(y / gap))
        if q in cell or (avoid and avoid(x, y)): continue
        cell.add(q); P.append((q[0] * gap + g.uniform(-.1, .1), q[1] * gap + g.uniform(-.1, .1), face + g.normal(0, jit), g.uniform(.95, 1.05)))
    return P
CHEER = [("M1", "cheer", 1.1), ("M2", "cheer", 1.), ("M4", "cheer", 1.2), ("M5", "cheer", .95), ("F2", "clap", 2.), ("F4", "clap", 1.8), ("M3", "clap", 1.9), ("GM1", "clap", 1.7), ("F1", "clap", 2.1), ("C1", "cheer", 1.4), ("M2", "wave", .7), ("GF1", "clap", 1.9), ("C2", "cheer", 1.3)]
GASP = [("M1", "gaspc"), ("M3", "gaspm"), ("M4", "gasp"), ("C1", "gaspm"), ("F1", "gaspm"), ("F2", "gaspm"), ("F3", "gaspm"), ("M5", "gasp"), ("GM1", "gaspc"), ("GF1", "gaspm")]
def s_happy(w, C, g):
    """Faces: they cheer the spin, sure it belongs to the show."""
    show.ground_props(C); spread(w.cr, C, CHEER, rows(g, -9, 9, -44, -27.4, 230, .66, None, math.pi * 0 + math.pi), g, 2)
    def at(t): notrail(); show.orient(w.pl["YELLOW"], (0, -300, 300), (0, 1, 0), (0, 0, 1)); aim((-1.3 + .75 * t, -23.6 - .2 * t, Z(0, -24) + 1.95), (.4 + .3 * t, -31, Z(0, -30) + 1.55), 44, 5.2, 3.2, .5, t)
    return at
FRONT = [("GF1", "gaspm", 1.5, .25, .62, -27.55, .10), ("M1", "gaspc", 1.8, .05, -.42, -27.75, -.12), ("C1", "ducks", .12, 0, .12, -27.05, .0), ("M4", "gasp", 1.4, .15, 1.60, -27.9, .22), ("F2", "gaspm", 1.7, .4, -1.42, -27.7, -.2),
 ("M5", "gasp", 1.2, .3, -.95, -28.6, .05), ("F3", "gaspm", 1.5, .1, .15, -28.6, .12), ("M2", "ducks", .1, 0, 1.12, -28.7, -.1), ("GM1", "gaspc", 1.6, .35, -2.1, -28.5, -.15), ("M3", "gaspm", 1.3, .5, 2.2, -28.7, .2),
 ("F1", "gaspm", 1.6, .2, -1.55, -29.3, .1), ("C2", "ducks", .1, 0, -.42, -29.25, -.1), ("M1", "gaspc", 1.3, .45, .65, -29.35, .15), ("GF1", "gaspm", 1.2, .5, -2.9, -29.3, .0), ("M4", "gasp", 1.6, .3, 1.75, -29.4, -.1)]
def s_hush(w, C, g):
    """The same faces a second later: hands to mouths, nobody breathes."""
    show.ground_props(C); it = rows(g, -9, 9, -44, -29.7, 190, .68, None, math.pi, .16); by = {}
    for who, clip, r, st, x, y, h in FRONT: w.cr.put(who, clip, 0, r, [(x, y, math.pi + h, 1.)], C, 0., False, st)
    for q in it: by.setdefault((int(g.integers(len(GASP))), int(g.integers(3))), []).append(q)
    for (i, p), v in by.items(): w.cr.put(*GASP[i], 0, g.uniform(1.3, 1.9), v, C, 0., False, .05 + .16 * p)
    def at(t): notrail(); show.orient(w.pl["YELLOW"], (0, -300, 300), (0, 1, 0), (0, 0, 1)); aim((1.5 - .30 * t, -23.2 - .55 * t, Z(0, -24) + 1.85), (-.3, -31, Z(0, -30) + 1.60), 42 - 1.5 * t, 4.8, 3., .25, t)
    return at
def SPIN(t, z1=150.):
    a = 2.6 * t + .8 * t * t; b = .7 + .25 * math.sin(3 * t); return V3(4 * math.cos(a), 60 + 4 * math.sin(a), Z(0, 60) + z1 - 22 * t), V3(math.cos(a), math.sin(a), -.6), V3(-math.sin(a) * math.sin(b), math.cos(a) * math.sin(b), math.cos(b))
def s_fight(w, C, g):
    """Lens on the dashboard: he hauls at a dead stick while the world wheels round his head."""
    f_ = cockpit_man(w, C, "YELLOW", "fight")
    def at(t):
        notrail(); f_(t * 1.15)
        def f(q, sp): R, p = pose(w, *SPIN(q), "YELLOW", sp); rig(R, p, (.66 - .06 * q, .20, .50), (-.45, -.01, .34), 66, None, 5, 1.7, q, .06 * math.sin(8 * q))
        blurred(w, t, f, sh=.35)
    return at
def s_pov(w, C, g):
    """What he sees: the nose pointing at the snow, the whole valley turning like a wheel and getting closer."""
    f_ = cockpit_man(w, C, "YELLOW", "fight")
    def at(t):
        notrail(); f_(t); F = lambda q: (lambda a: (V3(3 * math.cos(a), 40 + 3 * math.sin(a), Z(0, 40) + 150 - 52 * q), V3(.42 * math.cos(a), .42 * math.sin(a), -1.), V3(math.cos(a), math.sin(a), .42)))(2.4 * q + .5 * q * q)
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); rig(R, p, (-3.1, .05, 1.75), (2.6, 0, -.05), 74, None, 5, 2., q)
        blurred(w, t, f, sh=.35)
    return at
def s_jump(w, C, g):
    """JUMP: he drops out of the doorway and tumbles away from the lens as the plane tears off."""
    o, f_ = solo(w, C, "P1", "tumble"); tj = .42; B = lambda q: (V3(0, 1420 + 36 * q, 268 - 9 * q), V3(0, 1, -.22), V3(.55 + .25 * math.sin(2 * q), 0, 1.))
    def at(t):
        notrail(); f_(t * .9)
        def f(q, sp):
            R, p = pose(w, *B(q), "YELLOW", sp); s = p + R @ V3(-.2, -.95, -.35); u = max(0., q - tj); p0, _, _ = B(min(q, tj)); d0 = p0 + R @ V3(-.2, -.95, -.35) if u else s
            q0 = d0 + V3(3.6 * u, 36 * u * (1 - .16 * u), -9 * u - 4.9 * u * u) if u else s; e = Matrix.Rotation(1.9 * u, 3, 'X') @ Matrix.Rotation(1.3 * u + 1.2, 3, 'Z') @ Matrix.Rotation(.9 * u, 3, 'Y'); c = Vector((0, 0, 1.)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = e.to_quaternion(); o.location = Vector(q0) - e @ c + Vector((.15, 0, 0))
            m = ss(.35, 1.2, q); tg = p * (1 - m) + q0 * m + V3(.3, 0, .1); c0 = V3(8.0 - .6 * q, 1420 + 36 * q + 5.4 - 1.2 * q, 268 - 9 * q - 3.6); c1 = q0 + V3(3.6, 2.6, -.9); n_ = ss(.55, 1.5, q); aim(c0 * (1 - n_) + c1 * n_, tg, 50, None, 5, 1.1, t)
        blurred(w, t, f, sh=.3, more=(o,))
    return at
def s_level(w, C, g):
    """Alone, it rights itself: the wings roll level just above the snow and the nose comes up."""
    pf = path([(0, 14, 1905, 62), (.8, 9, 1937, 33), (1.6, 4, 1972, 14), (2.4, 1, 2012, 9.5), (3.2, 0, 2052, 13)])
    def F(q): p = pf(q); r = 3.0 * (1 - ss(.0, 1.7, q)); return V3(p[0], p[1], Z(p[0], p[1]) + p[2]), pf(q + .03) - pf(q - .03), V3(math.sin(r), 0, math.cos(r))
    c = V3(-7., 2016, Z(-7, 2016) + 3.4)
    def at(t):
        notrail()
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); aim(c, p + V3(0, 0, .2), 15 + 9 * ss(.5, 1.2, t) + 28 * ss(1.2, 2.1, t), None, 5, .5 + 1.8 * ss(1.4, 2.1, t), t)
        blurred(w, t, f, sh=.35)
    return at
def s_radio(w, C, g):
    """The wingman, eyes wide, looks across at a cockpit with nobody in it."""
    f_ = cockpit_man(w, C, "Y3", "fight"); F = {"Y3": lambda t: (V3(0, 1150 + 42. * t, 205), V3(0, 1, .01), V3(.08 * math.sin(1.8 * t), 0, 1.)), "YELLOW": lambda t: (V3(11.0 + .4 * math.sin(t), 1144.5 + 42. * t, 204.7 + .3 * math.sin(1.3 * t)), V3(.02, 1, 0), V3(.12 * math.sin(1.5 * t + 1), 0, 1.))}
    def at(t):
        trails(w, t, {"Y3": F["Y3"]}, ("Y3",)); f_(.12 * math.sin(3 * t))
        def f(q, sp): pose(w, *F["YELLOW"](q), "YELLOW", sp); pose(w, V3(0, -900, 300), V3(0, 1, 0), V3(0, 0, 1), "Y2", sp); R, p = pose(w, *F["Y3"](q), "Y3", sp); rig(R, p, (.95 - .10 * q, 2.0 - .22 * q, .62), (-.35, -.9, .22), 58, None, 5, .5, q, 0, .7)
        blurred(w, t, f, ("YELLOW", "Y2", "Y3"), sh=.35)
    return at
def s_wash(w, C, g):
    """First village: washing on the lines snaps straight and tears loose as the plane skims the ridge."""
    y0 = 2752.; x0 = float(street(y0)); z0 = Z(x0, y0); K = Kit("WLINE", C); xs = (-4.6, 4.6)
    for k in range(3):
        y = y0 + k * 2.3
        for x in xs: K["dark"].tube((x0 + x, y, z0 - .2), (x0 + x, y, z0 + 3.35 + .15 * k), .045)
        K["rope"].path([(x0 - 4.6 + 9.2 * u, y, z0 + 3.3 + .15 * k - .22 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 17)], .012, 4)
    K.finish(); S_ = []; mats = ["cloth0", "cloth1", "cloth2", "cloth3", "cloth4", "cloth5", "snow"]; n, m = 10, 12
    for k in range(3):
        x = -4.2
        while x < 3.6:
            wd, h = g.uniform(.6, 1.5), g.uniform(.8, 1.55); me = bpy.data.meshes.new("wash"); me.from_pydata([(0, 0, 0)] * ((n + 1) * (m + 1)), [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(world.mt(mats[int(g.integers(7))])); o = bpy.data.objects.new("wash", me); C.objects.link(o); S_.append((me, x, y0 + k * 2.3, 3.3 + .15 * k, wd, h, g.uniform(0, 6), g.random() < .30)); x += wd + g.uniform(.12, .4)
    who = [("F1", "gaspm"), ("F3", "gaspm"), ("C1", "ducks"), ("M2", "ducks")]
    for i, (a, b) in enumerate(((-1.9, 3.8), (2.2, 6.2), (.5, 7.8), (-2.9, 7.0))): w.cr.put(*who[i], 0, 1.7, [(x0 + a, y0 + b, math.pi * 0 + .3 * (1 if a < 0 else -1), 1.)], C, 0., False, .55 + .1 * i)
    hit = 1.0
    def at(t):
        notrail(); U, W_ = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1))
        for me, x, y, zl, wd, h, ph, loose in S_:
            q = max(0., t - hit - (y - y0) * .02); gu = ss(0, .16, q) * math.exp(-.55 * q); an = .12 * math.sin(2.2 * t + ph) + 1.75 * gu; rip = .30 * gu * np.sin(17 * t + 7 * W_ + ph + 3 * U) * W_ + .03 * np.sin(5 * t + 5 * U + ph); fl = max(0., q - .12) if loose else 0.
            X = x0 + x + wd * U + .04 * np.sin(6 * U + ph) * W_ + .8 * fl; L = h * W_; Y_ = y + L * math.sin(an) + rip * math.cos(an) + 10 * fl * math.exp(-.3 * fl); Zz = z0 + zl - .22 * 4 * np.clip((x + wd * U + 4.6) / 9.2, 0, 1) * (1 - np.clip((x + wd * U + 4.6) / 9.2, 0, 1)) - L * math.cos(an) - rip * math.sin(an) + 3.2 * fl - 1.6 * fl * fl
            me.vertices.foreach_set("co", np.stack([X, Y_, Zz], -1).astype(np.float32).ravel()); me.update()
        show.orient(w.pl["YELLOW"], (x0 + .4, y0 - 24 + 25 * t, z0 + 8.6 + .4 * math.sin(2 * t)), (.02, 1, .02), (.16 * math.sin(2.3 * t), 0, 1)); aim((x0 - .9 + .1 * t, y0 + 11.2, z0 + 1.35), (x0 + .1, y0 + 1, z0 + 3.2 + .9 * ss(.4, 1., t)), 58, 9, 4., .5 + 2.6 * ss(.85, 1.05, t) * (1 - ss(1.3, 2.4, t)), t)
    return at
def s_hide(w, C, g):
    """Under the fruit cart: children squeezed between the wheels, running boots, then the shadow."""
    y0 = 2688.; x0 = float(street(y0)); z0 = Z(x0, y0); q = holder_cart(C, (x0 - .7, y0, z0 - .02)); w.cr.put("C1", "ducks", 0, 3., [(x0 - .75, y0 - .15, math.pi - .35, .86)], C, 0., False, -.2); w.cr.put("C2", "ducks", 0, 3., [(x0 - .45, y0 + .62, math.pi - .1, .84)], C, 0., False, .05); w.cr.put("M2", "ducks", 0, 2.4, [(x0 + 1.0, y0 + .6, math.pi + .3, 1.)], C, 0., False, .25)
    it = [(g.uniform(.9, 3.0) * (1 if i % 3 else -1.15), y0 + 3 + 26 * g.random(), math.pi + g.normal(0, .1), 1.) for i in range(22)]; by = {}; who = [("M1", "run"), ("F1", "run"), ("M4", "run"), ("F3", "panic"), ("M5", "run"), ("F2", "run"), ("M3", "panic")]
    for i, a in enumerate(it): by.setdefault(i % 7, []).append(a)
    for i, v in by.items(): r = g.uniform(1.5, 1.7); w.cr.put(*who[i], g.random(), r, v, C, move=(lambda k: lambda a, t: (street(a[:, 1] - k * t) + a[:, 0], a[:, 1] - k * t, a[:, 2]))(r * 2.0))
    def at(t):
        notrail(); y = y0 + 46 - 30 * t; show.orient(w.pl["YELLOW"], (float(street(y)) + .3, y, z0 + 9.4 - .5 * t), (0, -1, 0), (.12 * math.sin(2 * t), 0, 1)); aim((x0 + .35 - .15 * t, y0 - 3.3 + .15 * t, z0 + .72), (x0 - .1, y0 + 3, z0 + 1.55 + .9 * ss(.5, 1.5, t)), 56, 3.3, 3.2, .5 + 2.2 * ss(1.1, 1.4, t) * (1 - ss(1.7, 2.4, t)), t)
    return at
def holder_cart(C, loc): o = world.cart(C, "HCART", "orange", 1); o.location = loc; return o
def s_spire(w, C, g):
    """Over the shoulder of the empty plane: the temple spire swells dead ahead."""
    px = path([(0, 21.4, 2800, 14.8), (1, 21.5, 2826, 14.6), (2, 21.6, 2850, 14.6)]); z0 = Z(20, 2878)
    def at(t):
        notrail()
        def f(q, sp): p = px(q); R, p = pose(w, V3(p[0], p[1], z0 + p[2]), px(q + .03) - px(q - .03), V3(.10 * math.sin(4 * q), 0, 1), "YELLOW", sp); rig(R, p, (-6.6 + .7 * q, 1.2, 1.95), (6, .1, .05), 50 - 5 * q, None, 5, .9 + .5 * q, q, 0, .4)
        blurred(w, t, f, sh=.35)
    return at
def s_vows(w, C, g):
    """Tight on the couple: smiles freeze, eyes go up, mouths fall open while petals whirl."""
    wd, Y = film._wed(w, C, g); w.cr.put("GRM", "varm", 0, 2.4, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, .15); w.cr.put("BRD", "varm", 0, 2.6, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, .05); party(w, C, g, Y, .2); pt = petals(C, Y, g)
    def at(t): notrail(); pt(t, .10); show.orient(w.pl["YELLOW"], (.5, Y - 6 + 26 * t, Z(0, Y) + 9.2), (0, 1, .02), (.1, 0, 1)); k = ss(.0, 1.6, t); aim((.55 - .28 * t, Y - 1.95 + .12 * t, Z(0, Y) + 2.02), (-.44 + 1.06 * ss(.75, 1.25, t), Y + .02, Z(0, Y) + 2.24), 38 - 3 * k, 2., 3.4, .5 + 1.2 * (1 - ss(.2, 1., t)), t)
    return at
def s_teach(w, C, g):
    """The teacher sees it first and shouts; the children behind her are still playing."""
    x, y = 23.4, 3992.; z0 = Z(x, y); w.cr.put("F3", "gaspm", 0, 2.6, [(x, y, -.3, 1.)], C, 0., False, .25); ks = [("C1", "cheer", 1.3), ("C2", "cheer", 1.1), ("C1", "run", 1.4), ("C2", "run", 1.3)]
    for i in range(14): a, b = x + g.uniform(-5, 7), y + g.uniform(3.5, 14); k = ks[i % 4]; w.cr.put(k[0], k[1], g.random(), k[2], [(a, b, g.uniform(-3, 3), g.uniform(.86, 1.02))], C, move=(lambda a, t: (a[:, 0] + np.sin(a[:, 2]) * 2.2 * t, a[:, 1] - np.cos(a[:, 2]) * 2.2 * t, a[:, 2])) if k[1] == "run" else None)
    def at(t): notrail(); show.orient(w.pl["YELLOW"], (x - 1, y - 90 + 26 * t, z0 + 16 - 2 * t), (0, 1, -.05), (.1, 0, 1)); k = ss(.2, 1.5, t); aim((x - 1.5 + .2 * t, y - 2.35 + .35 * t, z0 + 1.48), (x - .08, y + .3, z0 + 1.52), 44 - 4 * k, 2.6 - .3 * t, 3., .4 + .5 * k, t)
    return at
def s_safe(w, C, g):
    """Not a scratch: small heads come up, somebody waves, the plane shrinks towards the fields."""
    ks = [("C1", "cheer", 1.4), ("C2", "cheer", 1.2), ("C1", "cheer", 1.1), ("M2", "wave", .8), ("F1", "clap", 1.8)]; z0 = Z(24, 4006)
    for i in range(20): k = ks[i % 5 if i < 3 or i % 5 < 3 else 0]; w.cr.put(*[k[0], k[1], g.random(), k[2]], [(24 + g.uniform(-6.5, 5.5), 4004 + g.uniform(-3, 9), math.pi + g.normal(0, .3), g.uniform(.86, 1.02) if k[0][0] == "C" else 1.)], C)
    def at(t): notrail(); y = 4022 + 27 * t; show.orient(w.pl["YELLOW"], (20 - 3.5 * t, y, z0 + 11.5 + .6 * t), (-.13, 1, .0), (-.30 * math.sin(1.5 * t), 0, 1)); aim((21.6 + .25 * t, 3996.2, z0 + 1.15 + .25 * t), (21.4 - .8 * t, 4020, z0 + 6.2), 56, 9, 4., .4, t)
    return at
def s_field(w, C, g):
    """Fields at last: tracking beside it, metre by metre, until its shadow meets the wheels."""
    pf = path([(0, 2, 4640, 15), (1, 1.7, 4668, 10), (2, 1.4, 4696, 5.8), (3, 1.2, 4724, 3.0), (3.8, 1.2, 4746, 2.1)])
    def F(q): p = pf(q); b = .10 * math.sin(2.1 * q); return V3(p[0], p[1], Z(p[0], p[1]) + p[2]), pf(q + .03) - pf(q - .03), V3(math.sin(b), 0, math.cos(b))
    def at(t):
        notrail()
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); aim(V3(-8.8 + .7 * q, p[1] + 6.6 - 1.8 * q, max(Z(-8, p[1]) + .9, p[2] - 1.5 + .2 * q)), p + V3(.6, -.7, -.45), 54, None, 5, .7, t)
        blurred(w, t, f, sh=.35)
    return at
def parked(w):
    """The plane where the landing shot left it."""
    y = 4851.5 + 25 * (3.4 - 2.95 / 2); x = .9; return x, y, Z(x, y) + 1.22
def idle_at(w, t, x, y, zz): fly(w.pl["YELLOW"], (x, y, zz + .006 * math.sin(33 * t)), 10, .25 * math.sin(27 * t), .30 * math.sin(21 * t)); bpy.data.objects["YELLOW_prop"].rotation_euler = (11.3 * t * 4, 0, 0)
def s_near(w, C, g):
    """The villagers close in, slowly, on an engine that is still ticking over."""
    x, y, zz = parked(w); who = [("M1", "walk"), ("F1", "walk"), ("M3", "walk"), ("F2", "walk"), ("M2", "walk"), ("F4", "walk"), ("F3", "walk")]; n = 0
    for i in range(30):
        a = -1.30 + 1.95 * (i / 29) + g.normal(0, .06) - .15; R = 5.6 + 5.5 * g.random(); px, py = x - R * math.cos(a), y - .8 + R * math.sin(a); h = math.atan2(x - px, -(y - .8 - py)); w.cr.put(*who[i % 7], g.random(), g.uniform(.72, .85), [(px, py, h, g.uniform(.96, 1.04))], C, move=lambda a, t: (a[:, 0] + np.sin(a[:, 2]) * .95 * t, a[:, 1] - np.cos(a[:, 2]) * .95 * t, a[:, 2]))
    def at(t): notrail(); idle_at(w, t, x, y, zz); aim((x + 6.6 - .3 * t, y + 6.0 - .3 * t, zz + 2.7 + .2 * t), (x - 2.0, y - 1.0, zz + .05), 56, None, 4, .25, t)
    return at
def s_nobody(w, C, g):
    """Over their shoulders, up to the sill, and in: two seats, a swinging strap, nobody."""
    x, y, zz = parked(w); R0 = 2.9
    for (nm, cl), dx, dy, h in ((("F1", "gaspm"), -2.0, -2.5, .0), (("M5", "gasp"), -2.4, -1.6, .1), (("F4", "gaspm"), 2.0, .5, 0), (("GM1", "gaspc"), 2.25, -.9, 0), (("F2", "gaspm"), 2.9, .1, 0), (("F3", "gaspm"), -3.3, -1.0, 0)): px, py = x + dx, y + dy; w.cr.put(nm, cl, 0, 1.2, [(px, py, math.atan2(x - px, -(y - .3 - py)) + h, 1.)], C, 0., False, 1.0 + .2 * abs(dy))
    def at(t):
        notrail(); idle_at(w, t, x, y, zz); k = ss(.2, 2.8, t); aim((x - 3.7 + 2.45 * k, y + 1.75 - 1.05 * k, zz + .42 + .06 * k), (x + .15, y - .35 - .15 * k, zz + .16 - .04 * k), 52, None, 4, .35, t)
    return at
def s_rise(w, C, g):
    """The camera climbs away: one yellow plane, one long scar in the snow, a ring of people."""
    x, y, zz = parked(w); who = [("M1", "clap"), ("F1", "clap"), ("M3", "clap"), ("F2", "clap"), ("F4", "clap"), ("GM1", "clap"), ("M2", "wave"), ("GF1", "clap")]; K = Batch("SCAR", M("scar", (.42, .50, .62), .9).m, C)
    for s in (1.06, -1.06): K.add([(x + s + d, 4862 + i * (y - 4862) / 40, Z(x + s, 4862 + i * (y - 4862) / 40) + .035) for i in range(41) for d in (-.17, .17)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(40)])
    K.done()
    for i in range(62): a = 2 * math.pi * i / 62 + g.normal(0, .04); R = 7.4 + 2.6 * g.random(); px, py = x + R * math.cos(a), y - 1.4 + R * math.sin(a); w.cr.put(*who[i % 8], g.random(), .001 if i % 3 else g.uniform(.5, .9), [(px, py, math.atan2(x - px, -(y - 1.4 - py)), g.uniform(.95, 1.05))], C)
    def at(t): notrail(); idle_at(w, t, x, y, zz); k = ss(-1.5, 9, t); a = -.9 + .10 * t; R = 11 + 26 * k; aim((x + R * math.sin(a), y - R * math.cos(a), zz + 5 + 44 * k), (x, y - 1 + 4 * k, zz + 1.2), 48, None, 4, .12, t)
    return at
MORE = dict(happy=(s_happy, 2.6, 1.45), hush=(s_hush, 2.6, 1.45), fight=(s_fight, 2.6, 1.5), pov=(s_pov, 1.6, .75), jump=(s_jump, 2.4, .8), level=(s_level, 2.8, .8), radio=(s_radio, 3.4, .9), wash=(s_wash, 2.8, 1.0), hide=(s_hide, 2.6, 1.25), spire=(s_spire, 1.8, .85), vows=(s_vows, 2.0, .95), teach=(s_teach, 2.2, .95), safe=(s_safe, 2.6, .9), field=(s_field, 3.0, .75), near=(s_near, 3.2, .75), nobody=(s_nobody, 3.4, .85), rise=(s_rise, 7.0, .72))
