"""Animated shots, rendered frame by frame and resumable. usage: film.py <outdir> <shots> w h spp step [first last]
step 1 = 30 fps, 2 = every second frame. A list "shot:frame,shot:frame" as <shots> renders single test frames."""
from base import *
import faulthandler; faulthandler.enable()
import time, world, yellow, smoke, detail, show, stills, choreo
from world import height, street, Kit, scatter
from stills import cam, fly, spray, z
sys.path.append(HERE)
from grade import grade
from PIL import Image
FPS = 30
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
class Cast:
    """Instanced people whose shared meshes are rewritten each frame from baked motion clips."""
    def __init__(s): s.base = {}; s.clip = {}; s.live = []; s.n = 0
    def load(s):
        for p in (0, 1, 2):
            with bpy.data.libraries.load(OUT + f"anim{p}.blend") as (a, b): b.objects = a.objects
            for o in b.objects: s.base[o.name.split(".")[0][2:]] = o
            f = np.load(OUT + f"anim{p}.npz"); s.clip.update({k: f[k] for k in f.files})
    def put(s, who, clip, phase, rate, items, C, lift=0., loop=True, start=0., move=None):
        """items (x, y, heading, scale). rate: cycles per second, or for one-shot clips 1/duration from start."""
        s.n += 1; o = s.base[who]; me = o.data.copy(); t = bpy.data.objects.new("tmp", me); a = np.array(items, float); zz = height(a[:, 0], a[:, 1]) - .02 + lift
        q = scatter(f"L{s.n}_{who}", t, np.stack([a[:, 0], a[:, 1], zz], 1), a[:, 2], a[:, 3], C); bpy.data.objects.remove(t); s.live.append(dict(me=me, A=s.clip[f"{who}_{clip}"], ph=phase, r=rate, loop=loop, st=start, a=a, o=q, mv=move, last=None, lift=lift))
    def update(s, t):
        for L in s.live:
            n = len(L["A"]); u = (L["ph"] + L["r"] * t) % 1 * n if L["loop"] else min(1., max(0., (t - L["st"]) * L["r"])) * (n - 1)
            if L["last"] is None or abs(u - L["last"]) > 1e-4: i = int(u) % n; j = (i + 1) % n if L["loop"] else min(n - 1, i + 1); f = u - int(u); L["me"].vertices.foreach_set("co", L["A"][i] * (1 - f) + L["A"][j] * f); L["me"].update(); L["last"] = u
            if L["mv"]:
                a = L["a"]; x, y, h = L["mv"](a, t); c, d = np.cos(h), np.sin(h); V = np.zeros((len(a), 4, 3)); zz = height(x, y) - .02 + L["lift"]
                for i, (p, q) in enumerate(((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))): V[:, i, 0] = x + a[:, 3] * (p * c - q * d); V[:, i, 1] = y + a[:, 3] * (p * d + q * c); V[:, i, 2] = zz
                L["o"].data.vertices.foreach_set("co", V.astype(np.float32).ravel()); L["o"].data.update()
def spread(cr, C, who, items, g, phases=3, **k):
    """Deals items out over (character, clip, rate) triples and phase offsets."""
    by = {}
    for it in items: w = who[int(g.integers(len(who)))]; by.setdefault((w, int(g.integers(phases))), []).append(it)
    for (w, p), v in by.items(): cr.put(w[0], w[1], p / phases + g.uniform(0, .2), w[2] * g.uniform(.92, 1.08), v, C, **k)
class Shot:
    """setup() builds what the shot needs in its own collection; at(t) poses everything for time t."""
def path(pts):
    T = np.array([p[0] for p in pts], float); P = np.array([p[1:] for p in pts], float); M_ = np.gradient(P, T, axis=0)
    def f(t):
        i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); h = T[i + 1] - T[i]; u = (t - T[i]) / h
        if u < 0: return P[0] + M_[0] * (t - T[0])
        if u > 1: return P[-1] + M_[-1] * (t - T[-1])
        return (2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * h * M_[i] + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * h * M_[i + 1]
    return f
def aim(pos, tgt, fov, focus=None, f=2.8, shake=0., t=0., roll=0.):
    s = bpy.context.scene; o = s.camera
    if o is None: cam((0, 0, 10), (0, 1, 10), 50); o = s.camera
    c = o.data; n = [sum(math.sin(t * w * (1 + .13 * i) + i * 2.1 + j) / (j + 1.4) for j, w in enumerate((7.3, 16.1, 31.7))) for i in range(5)]; p = Vector(pos) + Vector(n[:3]) * .035 * shake; d = Vector(tgt) - Vector(pos); L = d.length; d = d + Vector((n[3], n[4], n[2])) * .010 * shake * L
    o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y') @ Matrix.Rotation(roll + .006 * shake * n[1], 3, 'Z').to_quaternion(); c.angle = math.radians(fov); c.dof.use_dof = bool(focus)
    if focus: c.dof.focus_distance = max(.4, focus); c.dof.aperture_fstop = f
def clear(C):
    for o in list(C.objects): me = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(me) if isinstance(me, bpy.types.Mesh) and me.users == 0 else None)
class W:
    pass
# ------------------------------------------------------------------ shots
def s_show(w, C, g):
    """Inside the cheering crowd; the trio pulls up into the loop trailing the tricolour."""
    c0 = (1.2, -41.5); show.ground_props(C); P = []; cell = set(); it = []
    for _ in range(60000):
        y = -16 - 32 * g.random(); x = g.normal(0, 12)
        if math.hypot(x - c0[0], y - c0[1]) < 1.5 or (abs(x - c0[0]) < .50 * abs(y - c0[1]) and abs(y - c0[1]) < 2.6): continue
        q = (round(x / .62), round(y / .62)); 
        if q in cell: continue
        cell.add(q); it.append((q[0] * .62 + g.uniform(-.1, .1), q[1] * .62 + g.uniform(-.1, .1), math.pi - x * .006 + g.normal(0, .2), g.uniform(.95, 1.06)))
        if len(it) > 1050: break
    spread(w.cr, C, [("M1", "cheer", 1.1), ("M2", "cheer", 1.), ("M4", "cheer", 1.2), ("M5", "cheer", .95), ("F2", "clap", 2.), ("F3", "gaspm", .001), ("F4", "clap", 1.8), ("M3", "clap", 1.9), ("GM1", "clap", 1.7), ("F1", "clap", 2.1), ("C1", "cheer", 1.4), ("M2", "wave", .7), ("GF1", "clap", 1.9)], it, g, 2)
    mats = {q: smoke.mat(q) for q in smoke.COL}
    def at(t):
        T = coll("TRAILS") if "TRAILS" not in bpy.data.collections else bpy.data.collections["TRAILS"]; clear(T); tt = -.35 + t * .86; lp = np.array([0, 0, 0.])
        for nm, off, cc, tint in show.TRIO:
            f = show.member(off); p, v = show.frame(f, tt); a = show.lead(tt)[1]; show.orient(w.pl[nm], p, v, (0, -math.sin(a), math.cos(a))); lp += p / 3
            smoke.tube("tr_" + nm, lambda q, f=f: f(q) - show.frame(f, q)[1] * 4.6 - np.array([0, 0, .3]), tt, 6.5, cc, T, mats[cc], .04, .30, 3.0)
        lk = path([(0, .5, 0, z(0, 0) + 6.5), (1.2, .5, 0, z(0, 0) + 9), (3.6, .5, 0, z(0, 0) + 15)])(t); aim((c0[0], c0[1] + .25 * t, z(*c0) + 1.50 + .05 * t), lk, 56 - 3 * t, 5.5, 4., .7, t)
    return at
def s_spin(w, C, g):
    """Long lens from the ground: the middle plane snaps into a flat spin, spiral smoke unwinding above it."""
    sm = smoke.mat("white"); f = lambda t: show.spin_path(t) * np.array([.62, .62, 1.]) + np.array([0, 0, 26.])
    def at(t):
        T = bpy.data.collections["TRAILS"]; clear(T); tt = t + .7; p = f(tt); fw = (f(tt + .02) - f(tt - .02)); a = 3.7 * tt + .6 * tt * tt; h = np.array([math.cos(a), math.sin(a), -.42 + .16 * math.sin(5 * tt)]); b = .62 * math.sin(4.3 * tt) + .35; up = np.array([-math.sin(a) * math.sin(b), math.cos(a) * math.sin(b), math.cos(b)]); show.orient(w.pl["YELLOW"], p, h, up)
        smoke.tube("tr_s", lambda q: f(q) + np.array([0, 0, .5]), tt, 4.6, "white", T, sm, .035, .30, 2.6, (1.0, .3, 1.6), t_on=-3.4)
        lag = f(tt - .10); aim((14, -34, z(14, -34) + 1.7), lag + np.array([0, 0, 3.5]), 24 - 1.6 * t, None, 4, 1.6, t, .05 * math.sin(2 * t))
    return at
def s_chute(w, C, g):
    """The pilot hangs under a tricolour canopy, eyes on his plane falling away and levelling out below."""
    p0 = np.array([2., 1500., 210.]); K = Kit("CHUTE", C); n = 28; rows = 14; cols = (("saffron", (.95, .26, .02)), ("white", (.86, .87, .88)), ("green", (.02, .33, .07)))
    ms = {}
    for nm, c in cols: k = M("can_" + nm, c, .75, Sheen_Weight=.3); k.set("Emission Color", (*c, 1)); k.set("Emission Strength", .10); ms[nm] = k.m
    H = 6.3; R = 3.7; L = []
    for i in range(n):
        B = Batch(f"can{i}", ms[cols[i * 3 // n][0]] if False else ms[cols[(i // 2) % 3][0]], C); V = []; F = []
        for j in range(rows + 1):
            e = math.pi / 2 * (1 - j / rows * .93) ; 
            for q in range(7): u = q / 6; a = 2 * math.pi * (i + u) / n; bl = 1 + .045 * math.sin(math.pi * u) * (j / rows); r = R * math.cos(e) * bl; V.append((r * math.cos(a), r * math.sin(a), H + 2.3 * math.sin(e) * bl))
        for j in range(rows):
            for q in range(6): b = j * 7 + q; F.append((b, b + 7, b + 8, b + 1))
        B.add(V, F); L.append(B.done()); a = 2 * math.pi * i / n; e = math.pi / 2 * .07; s_ = 1 if math.cos(a) > 0 else -1; K["rope"].path([(R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), H + 2.3 * math.sin(e)), (s_ * .30, .02, 2.25)], .006, 4)
    for s_ in (1, -1): K["dark"].path([(s_ * .30, .02, 2.25), (s_ * .21, -.02, 1.95), (s_ * .15, -.03, 1.50)], .016, 5); K["trimR"].path([(s_ * .13, -.13, 1.52), (s_ * .13, -.155, 1.2), (s_ * .15, -.09, .98)], .022, 5)
    K["trimR"].box((0, .19, 1.25), (.36, .13, .46)); o = K.finish(); root = empty("CH_root", C)
    for q in L + [x for x in C.objects if x.name.startswith("CHUTE")]: q.parent = root
    k = w.cr.base["P1"]; me = k.data.copy(); pil = bpy.data.objects.new("PILOT", me); C.objects.link(pil); pil.parent = root; A_ = w.cr.clip["P1_chute"]; pf = path([(-.5, -6, 1514, 199), (1.2, -9, 1540, 190), (2.4, -8, 1578, 186), (4, -5, 1636, 185)])
    def at(t):
        u = (t * .45) % 1 * len(A_); i = int(u); f = u - i; me.vertices.foreach_set("co", A_[i] * (1 - f) + A_[(i + 1) % len(A_)] * f); me.update()
        root.location = p0 + np.array([.5 * math.sin(1.3 * t), 0, -2.6 * t]); root.rotation_euler = (.10 * math.sin(1.5 * t + .6), .11 * math.sin(1.25 * t), math.pi + .22 * math.sin(.5 * t)); p = pf(t); v = pf(t + .02) - pf(t - .02); b = 1.15 * (1 - ss(.0, 1.7, t)); show.orient(w.pl["YELLOW"], p, v, (math.sin(b), 0, math.cos(b)))
        q = np.array(root.location); aim(q + np.array([-4.2 - .5 * t, -11.8 + .7 * t, 8.6 - .5 * t]), q + np.array([.9, 0, 4.1 - .5 * t]), 60, 13, 5.6, .8, t)
    return at
def s_roof(w, C, g):
    """Chasing the empty plane down over the rooftops into the valley."""
    pf = path([(0, 1, 2395, 26), (1, 3.5, 2433, 17.5), (2, 5.5, 2472, 13.5), (3, 3.5, 2512, 12.6), (4, 1, 2550, 13)])
    def at(t):
        p = pf(t); v = pf(t + .03) - pf(t - .03); b = .28 * math.sin(2.4 * t + .5); p = p + np.array([0, 0, z(p[0], p[1])]); show.orient(w.pl["YELLOW"], p, v, (math.sin(b), 0, math.cos(b)))
        q = pf(t - .33); aim((q[0] - 2.2 + .6 * math.sin(t), q[1] - 5.5, z(q[0], q[1]) + q[2] + 2.6), (p[0], p[1] + 14, p[2] - 3.2), 64, None, 4, 1.3, t, -.35 * b)
    return at
def s_bazaar(w, C, g):
    """Backing away in front of the fleeing crowd as the plane threads the street towards us."""
    cy = 2634; it = []; mv = lambda v: (lambda a, t: (lambda y: (street(y) + a[:, 0], y, a[:, 2] + 0 * y))(a[:, 1] + v * t))
    def lane(n, y0, L):
        P = []
        while len(P) < n:
            x, y = g.uniform(-2.9, 2.9), y0 - L * g.random() ** 1.1
            if all((x - a) ** 2 + ((y - b) * .8) ** 2 < 1 / .9 and False or (x - a) ** 2 + (y - b) ** 2 > .75 for a, b in P): P.append((x, y))
        return P
    for x, y in lane(58, cy - 4.2, 42): it.append((x, y, math.pi + g.normal(0, .10), g.uniform(.95, 1.05)))
    who = [("M1", "run"), ("F1", "run"), ("M2", "run"), ("M3", "panic"), ("F2", "run"), ("M4", "run"), ("F3", "run"), ("F4", "panic"), ("M5", "run"), ("C1", "run"), ("C2", "panic"), ("M4", "panic")]; by = {}
    for i, q in enumerate(it): by.setdefault((i % len(who), int(g.integers(2))), []).append(q)
    for (i, p), v in by.items(): r = g.uniform(1.45, 1.7); w.cr.put(who[i][0], who[i][1], g.random(), r, v, C, move=mv(r * 2.0))
    sd = [("C1", "ducks"), ("M2", "ducks"), ("C2", "ducks")]
    for i in range(12): yy = cy - 2 - i * 2.6; k = 1 if i % 2 else -1; w.cr.put(*sd[i % 3], 0, 1.4, [(float(street(yy)) + k * g.uniform(3.3, 3.9), yy, k * 1.2, 1.)], C, loop=False, start=.2 + .13 * i)
    pf = lambda t: 2596 + 21 * t
    def at(t):
        y = pf(t); x = float(street(y)); d = float(street(y + 2) - street(y - 2)) / 4; fly(w.pl["YELLOW"], (x * .8, y, z(x, y) + 10.2 - 1.2 * math.sin(1.2 * t)), 0, 1.5, -8 * math.sin(2 * t + .3)) if False else show.orient(w.pl["YELLOW"], (x * .8, y, z(x, y) + 9.6 - .8 * math.sin(1.1 * t)), (d * .8, 1, .02), (.22 * math.sin(2.1 * t + .4), 0, 1))
        c = cy + 3.1 * t; cx = float(street(c)); ty = c - 20; aim((cx + .35, c, z(cx, c) + 1.0), (float(street(ty)) * .8 + .2 * cx, ty, z(0, ty) + 3.3 + 1.6 * ss(.4, 2.2, t)), 54, 5., 3.4, 2.2, t)
    return at
def s_temple(w, C, g):
    """Orbiting the spire: a gust flips the plane onto one wing at the last instant."""
    pf = path([(0, 20.5, 2833, 14.5), (.8, 20, 2851, 14.6), (1.35, 16.3, 2863.5, 15.0), (1.9, 11.4, 2877, 16.0), (2.7, 6, 2897, 18)]); z0 = z(20, 2878)
    def at(t):
        p = pf(t); v = pf(t + .03) - pf(t - .03); b = -1.02 * ss(.6, 1.25, t) + .55 * ss(1.95, 2.8, t); show.orient(w.pl["YELLOW"], p + np.array([0, 0, z0]), v, (math.sin(b), 0, math.cos(b)))
        a = -2.02 - .20 * t; aim((22 + 41 * math.cos(a), 2878 + 47 * math.sin(a), z0 + 15.5 + .8 * t), (18.6 - .8 * t, 2876, z0 + 13.6), 44, None, 4, .9 + 1.2 * ss(1, 1.6, t) * (1 - ss(1.8, 2.7, t)), t)
    return at
def _wed(w, C, g):
    import wedding
    if not bpy.data.objects.get("WEDSET"): wedding.build(C, Kit)
    return wedding, wedding.Y0
def party(w, C, g, Y, st):
    """Stage guests react one after another; the ones on the snow keep their winter coats."""
    w.cr.put("PND", "pray", 0, 1.7, [(-1.75, Y + .95, .60, 1.)], C, .62, False, st); w.cr.put("GF1", "gaspm", 0, 2., [(1.75, Y + .85, -.70, 1.)], C, .62, False, st + .10); w.cr.put("GM1", "gaspc", 0, 2., [(2.45, Y + .25, -.95, 1.)], C, .62, False, st + .2); w.cr.put("F4", "gaspm", 0, 2., [(-2.45, Y + .3, .95, 1.)], C, .62, False, st + .18); w.cr.put("C1", "ducks", 0, 1.8, [(-1.45, Y - .75, 1.25, 1.)], C, .62, False, st + .3); w.cr.put("F1", "gaspm", 0, 1.8, [(2.65, Y + 1.35, -.6, 1.)], C, .62, False, st + .05); w.cr.put("M5", "gasp", 0, 1.8, [(-2.75, Y + 1.35, .6, 1.)], C, .62, False, st + .22)
    ks = [("F2", "gaspm"), ("F3", "gaspm"), ("M5", "gasp"), ("GM1", "gaspc"), ("GF1", "gaspm"), ("M2", "ducks"), ("F1", "gaspm"), ("F4", "gaspm")]; P = []; by = {}; n = 0
    while len(P) < 60 and n < 9000:
        n += 1; x = g.uniform(-9, 9); y = Y + g.uniform(-13, 8)
        if (abs(x) < 3.9 and y > Y - 4.2) or abs(x) < 1.6 or math.hypot(x + 7.4, y - Y - 3.6) < 2.1 or (7.1 < x < 9 and abs(y - Y + 2) < 3) or (1.8 < abs(x) < 4.2 and Y - 10.5 < y < Y - 5.6) or any((x - a) ** 2 + (y - b) ** 2 < .42 for a, b in P): continue
        P.append((x, y)); by.setdefault((int(g.integers(len(ks))), int(g.integers(2))), []).append((x, y, math.atan2(-x, y - Y + .001) + g.normal(0, .4), g.uniform(.96, 1.05)))
    for (i, p), v in by.items(): w.cr.put(*ks[i], 0, g.uniform(1.6, 2.3), v, C, 0., False, st + .28 * p + .1 * g.random())
def petals(C, Y, g, n=700):
    """Rose petals: rest on the stage until the wash hits, then burst up and swirl."""
    z0 = z(0, Y); V = np.array([(-.5, -.35, 0), (.5, -.35, .12), (.55, .35, 0), (-.45, .4, .14)]); S = []
    for i, m in enumerate(("rose", "pinkf", "marigold")):
        P = np.stack([g.normal(0, 1.9, n), Y + g.normal(.6, 1.6, n), z0 + .68 + 2.6 * g.random(n) ** 1.5], 1); vv = np.stack([g.normal(0, 1.5, n), 2.2 + g.normal(0, 1.4, n), 1.5 + 2.6 * g.random(n)], 1); w_ = g.normal(0, 5, (n, 3)); a = g.uniform(0, 6.3, (n, 3)); sz = g.uniform(.022, .038, n); me = bpy.data.meshes.new(f"PT{i}"); me.from_pydata([(0, 0, 0)] * (4 * n), [], np.arange(4 * n).reshape(-1, 4).tolist()); me.materials.append(world.mt(m)); o = bpy.data.objects.new(f"PT{i}", me); C.objects.link(o); S.append((P, vv, w_, a, sz, me))
    def at(t, hit):
        for P, vv, w_, a, sz, me in S:
            u = t - hit; q = max(0., u); D = (1 - math.exp(-1.6 * q)) / 1.6; p = P + vv * D - np.array([0, 0, .45]) * q * q * .5 + .10 * np.sin(a * 3 + 5 * t) * min(1., .3 + q) - np.array([0, 0, .5]) * min(u, 0); r = a + w_ * (t * .25 + D); c, s_ = np.cos(r), np.sin(r); X = V[None] * sz[:, None, None]
            y = X[..., 1] * c[:, :1] - X[..., 2] * s_[:, :1]; zz = X[..., 1] * s_[:, :1] + X[..., 2] * c[:, :1]; x = X[..., 0]; x, zz = x * c[:, 1:2] + zz * s_[:, 1:2], -x * s_[:, 1:2] + zz * c[:, 1:2]; x, y = x * c[:, 2:] - y * s_[:, 2:], x * s_[:, 2:] + y * c[:, 2:]
            me.vertices.foreach_set("co", (np.stack([x, y, zz], -1) + p[:, None]).astype(np.float32).ravel()); me.update()
    return at
def s_wedA(w, C, g):
    """Before: smiles and marigolds, the couple about to exchange garlands; a yellow speck grows in the sky behind."""
    wd, Y = _wed(w, C, g); w.cr.put("GRS", "give", 0, .55, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, .1); w.cr.put("BRS", "give", 0, .55, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, .3); party(w, C, g, Y, 9.); pt = petals(C, Y, g, 160)
    def at(t):
        pt(t, 9.); show.orient(w.pl["YELLOW"], (2.6, Y + 175 - 42 * t, z(0, Y) + 27 - 5 * t), (0, -1, -.1), (.15 * math.sin(3 * t), 0, 1)); aim((.42 - .22 * t, Y - 3.3 + .25 * t, z(0, Y) + 1.95), (0, Y + .3, z(0, Y) + 2.12), 45, 3.2, 3., .35, t)
    return at
def s_wedB(w, C, g):
    """The plane tears over the flower arch: garlands stop in mid-air, everybody looks up."""
    wd, Y = _wed(w, C, g); w.cr.put("GRM", "varm", 0, 2.2, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, .42); w.cr.put("BRD", "varm", 0, 2.4, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, .36); party(w, C, g, Y, .4); pt = petals(C, Y, g)
    def at(t):
        y = Y + 27 - 34 * t if False else Y - 19 + 25 * t; show.orient(w.pl["YELLOW"], (.5 + .3 * t, y, z(0, Y) + 9.0 + .25 * t), (.03, 1, .02), (-.18 + .30 * t, 0, 1)); pt(t, .72); k = ss(.25, .9, t); aim((.18, Y - 3.35, z(0, Y) + 1.20), (.04, Y + .4, z(0, Y) + 2.35 + 1.05 * k), 58 + 8 * k, 3.4, 3.2, .4 + 2.6 * ss(.5, .8, t) * (1 - ss(1., 2.1, t)), t)
    return at
def s_wedC(w, C, g):
    """Pandit ji and the guests: hands fall from prayer to cheeks as the shadow crosses."""
    wd, Y = _wed(w, C, g); w.cr.put("GRM", "varm", 0, 90, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, -1); w.cr.put("BRD", "varm", 0, 90, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, -1); party(w, C, g, Y, .25); pt = petals(C, Y, g)
    def at(t): pt(t, -.15); show.orient(w.pl["YELLOW"], (.5, Y - 14 + 24 * t, z(0, Y) + 9.6), (0, 1, .02), (.1, 0, 1)); aim((-.55 - .15 * t, Y - 1.55 + .2 * t, z(0, Y) + 2.02), (-1.95, Y + 1.0, z(0, Y) + 2.10), 46, 2.9, 3.4, .7, t)
    return at
def s_school(w, C, g):
    """Child's-eye height: the plane sweeps over the playground and the children drop to the snow."""
    ks = [("C1", "ducks"), ("C2", "ducks"), ("M2", "ducks")]
    for i in range(15): x, y = 25 + g.uniform(-6, 5), 4000 + g.uniform(-8, 11); w.cr.put(*ks[i % 2], 0, 1.9, [(x, y, g.uniform(-.9, .9), g.uniform(.88, 1.08))], C, loop=False, start=.30 + .06 * (y - 3992) / 2)
    for i in range(9): x, y, h = 25 + g.uniform(-6, 5), 4000 + g.uniform(-6, 9), g.uniform(-1.2, 1.2) - math.pi / 2; r = g.uniform(1.5, 1.75); w.cr.put("C1" if i % 2 else "C2", "run" if i % 3 else "panic" if i % 2 == 0 else "run", g.random(), r, [(x, y, h, g.uniform(.88, 1.05))], C, move=(lambda v: lambda a, t: (a[:, 0] + np.sin(a[:, 2]) * v * t, a[:, 1] - np.cos(a[:, 2]) * v * t, a[:, 2]))(r * 1.7))
    w.cr.put("F1", "gaspm", 0, 2.2, [(22.4, 3993.4, 2.5, 1.)], C, loop=False, start=.35)
    def at(t): z0 = z(24, 4001); show.orient(w.pl["YELLOW"], (22.4 + 1.6 * t, 3974 + 24 * t, z0 + 8.9 + .5 * t), (.07, 1, .03), (.18 - .1 * t, 0, 1)); aim((19 - .1 * t, 3986.5, z0 + .95), (26.6, 4001, z0 + 3.0 + 1.9 * ss(.2, 1.4, t)), 60, 9, 2.8, .5 + 1.6 * ss(.4, .7, t) * (1 - ss(1., 2.2, t)), t)
    return at
def s_land(w, C, g):
    """Low in the snow: the empty plane touches down, slews and slides to a stop right in front of the lens."""
    k = M("spray2", (.93, .95, .98), 1., Specular_IOR_Level=0.); k.set("Emission Color", (.80, .88, 1, 1)); k.set("Emission Strength", .10); lw = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; q = k.noise(1.7, 6, k.pos(), .62); k.link(k.math('MULTIPLY', mapr(k, k.math('ADD', lw, k.math('MULTIPLY', k.math('SUBTRACT', q, .5), 1.3)), .85, .30), .26), k.b.inputs["Alpha"])
    B = Batch("puff2", k.m, C); B.ball((0, 0, 0), .5, 16, 10); b = B.done(); C.objects.unlink(b); n = 320; N = 2600; B = Batch("clod2", stills.mt_snow(), C); B.ball((0, 0, 0), .5, 6, 4); cl = B.done(); C.objects.unlink(cl); tb = np.sort(g.uniform(.45, 3.3, n)); tc = g.uniform(.45, 3.1, N); s1 = g.choice((-1, 1), n); s2 = g.choice((-1, 1), N); r1 = g.normal(0, 1, (n, 3)); r2 = g.normal(0, 1, (N, 3)); szc = g.uniform(.008, .042, N)
    T1 = 3.4; Y0, V = 4851.5, 25.
    def ypos(t): u = np.clip(np.asarray(t, float), None, T1); return Y0 + V * (u - np.where(u > .45, (u - .45) ** 2 / (2 * (T1 - .45)), 0)) + .0
    def speed(t): return V * np.clip(1 - (np.asarray(t, float) - .45) / (T1 - .45), 0, 1)
    end = float(ypos(T1)); w.stop = end
    kids = {}
    def at(t):
        y = float(ypos(t)); x = 1.3 - .4 * t / T1; zz = z(x, y); sp = float(speed(t)); hop = 1.6 * (1 - ss(-.3, .42, t)) + .28 * abs(math.sin(5.2 * (t - .45))) * math.exp(-2.6 * max(0, t - .45)) * (t > .45); yaw = 10 * ss(1.2, 3., t); fly(w.pl["YELLOW"], (x, y, zz + 1.22 + hop), yaw, 3.0 * (1 - ss(.4, 1.5, t)) + .8 * math.sin(9 * t) * sp / V, 3.5 * math.sin(3.4 * t) * sp / V)
        for nm in ("SPRAY2", "CLODS2"):
            for o in [o for o in C.objects if o.name.startswith(nm)]: me = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(me) if me.users == 0 else None)
        a = t - tb; m = (a > 0) & (a < 2.6)
        if m.any(): a_ = a[m]; vs = speed(tb[m]) / V; by = ypos(tb[m]); P = np.stack([1.2 + s1[m] * (.95 + (.5 + .5 * abs(r1[m, 0])) * vs * (1 - np.exp(-2 * a_)) * 1.6), by + 5 * vs * (1 - np.exp(-2.5 * a_)) + .15 * r1[m, 1], zz + .1 + vs * (1.5 * abs(r1[m, 2]) + .3) * (1 - np.exp(-3 * a_)) * np.clip(1.25 - .35 * a_, 0, 1)], 1); scatter("SPRAY2", b, P, r1[m, 0] * 3, (.3 + 1.7 * (1 - np.exp(-2.2 * a_))) * np.clip(1.5 * (2.6 - a_), 0, 1) * (.35 + .65 * vs), C)
        a = t - tc; vs = speed(tc) / V; h = (1.5 + 2.6 * abs(r2[:, 2])) * vs * a - 4.9 * a * a; m = (a > 0) & (h > 0)
        if m.any(): P = np.stack([1.2 + s2[m] * (.95 + a[m] * vs[m] * (1.2 + 1.6 * abs(r2[m, 0]))), ypos(tc[m]) + a[m] * vs[m] * (9 + 4 * r2[m, 1]), zz + h[m]], 1); scatter("CLODS2", cl, P, r2[m, 0] * 3, szc[m], C)
        c = (-2.2, end + 7.2, z(-2, end + 7.2) + .55); aim(c, (x * .8, y - .5, zz + 1.7 + .3 * hop), 30 + 22 * ss(.8, 3., t), math.dist(c[:2], (x, y)) - 1, 2.8, .3 + 1.4 * sp / V * ss(.4, .6, t), t)
    return at
SHOTS = dict(show=(s_show, 3.4, .75), spin=(s_spin, 2.4, .70), chute=(s_chute, 2.6, .75), roof=(s_roof, 2.6, .85), bazaar=(s_bazaar, 2.8, 1.45), temple=(s_temple, 2.5, .72), wedA=(s_wedA, 1.6, .90), wedB=(s_wedB, 2.2, .85), wedC=(s_wedC, 1.7, .95), school=(s_school, 2.3, 1.0), land=(s_land, 4.2, .68))
def main():
    out, which = sys.argv[1:3]; Wd, H, N, step = [int(v) for v in sys.argv[3:7]]; t0 = time.time(); os.makedirs(out, exist_ok=True); jobs = {}
    if ":" in which:
        for q in which.split(","): a, b = q.split(":"); jobs.setdefault(a, []).append(int(b))
    else:
        for a in (SHOTS if which == "all" else which.split(",")): jobs[a] = list(range(0, int(SHOTS[a][1] * FPS + .5), step))
    todo = {a: [f for f in v if not os.path.exists(f"{out}/{a}_{f:04d}.png")] for a, v in jobs.items()}; todo = {a: v for a, v in todo.items() if v}
    if not todo: return
    reset(); world.build(); w = W(); w.cr = Cast(); w.cr.load(); w.pl = {}
    for nm, off, c, tint in show.TRIO: w.pl[nm] = yellow.build(nm)[1]; bpy.data.objects[nm + "_blades"].hide_render = True
    coll("TRAILS"); setup_render(Wd, H, N, .8, cpu=4); sky(0, 1, 33, 203, 5.0, hdr="kloofendal_48d_partly_cloudy_puresky_8k.hdr"); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 60; sc.render.image_settings.compression = 10; cy = sc.cycles
    if N <= 6: cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.texture_limit_render = "2048"      # preview quality
    print("built", round(time.time() - t0, 1), flush=True)
    for a, fr in todo.items():
        for nm in ("Y2", "Y3"):
            for o in list(bpy.data.collections[nm].all_objects): o.hide_render = a != "show" or o.name.endswith("_blades")
        clear(bpy.data.collections["TRAILS"]); w.cr.live = []; C = coll("SHOT_" + a); sc.view_settings.exposure = SHOTS[a][2]; at = SHOTS[a][0](w, C, np.random.default_rng(7))
        for f in fr:
            t1 = time.time(); t = f / FPS; w.cr.update(t); at(t); t2 = time.time(); p = f"{out}/{a}_{f:04d}.png"; still(out + "/_raw.png"); im = grade(Image.open(out + "/_raw.png"), f); im.save(p + ".tmp", "PNG", compress_level=2); os.replace(p + ".tmp", p); print(a, f, round(t2 - t1, 1), round(time.time() - t2, 1), flush=True)
        clear(C); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name == "CH_root"]; bpy.data.collections.remove(C)
if __name__ == "__main__": main()
