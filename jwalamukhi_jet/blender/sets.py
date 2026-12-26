"""Flight deck and cabin, in aircraft coordinates (+X nose, +Y left). People come from crew.py."""
from base import *
import jumbo
from jumbo import skin
PANES = [(1.6, 24, 3.33, 4.02, 3.36, 4.03), (26.6, 52, 3.36, 4.03, 3.45, 3.99), (55, 80, 3.47, 3.98, 3.56, 3.92)]
def zed(p):                                            # sill and header height at bearing p (degrees)
    P = [q for a in PANES for q in (a[0], a[1])]; return float(np.interp(p, P, [z for a in PANES for z in (a[2], a[4])])), float(np.interp(p, P, [z for a in PANES for z in (a[3], a[5])]))
def emi(n, path, s, uv=True, rough=.4): k = M(n, (.02, .02, .022), rough); t = k.tex(path, vec=k.coord("UV"), ext='EXTEND').outputs[0]; k.base(k.mix(.12, (.02, .02, .022), t)); k.link(t, k.b.inputs["Emission Color"]); v = k.node("Value"); v.name = "PANEL"; v.outputs[0].default_value = s; k.link(v.outputs[0], k.b.inputs["Emission Strength"]); return k.m
def quad(n, P, mat, C, uv=((0, 0), (1, 0), (1, 1), (0, 1))): return mesh(n, P, [(0, 1, 2, 3)], mat, C, uvs=list(uv), smooth=False)
SEATX, SEATZ = 26.72, 2.98                              # pilots' hip joint
def deck(root):
    C = coll("DECK"); grey = M("lining", (.105, .115, .125), .75); grey.bump(grey.noise(180, 3, grey.coord("Object")), .15, .002); fr = M("wframe", (.045, .047, .05), .5).m; blk = M("glare", (.013, .013, .014), .95).m; lea = M("sheep", (.20, .165, .12), .95, Sheen_Weight=.6); lea.bump(lea.noise(70, 5, lea.coord("Object")), .6, .012); pl = M("plastic", (.03, .031, .034), .45).m; met = M("metal", (.5, .5, .52), .3, 1.).m
    L = Batch("lining", grey.m, C); K = Batch("wframes", fr, C)
    def strip(B, p0, p1, f0, f1, o, n=8, m=3):
        V = []
        for j in range(m + 1):
            for i in range(n + 1): p = p0 + (p1 - p0) * i / n; a, b = f0(p), f1(p); V.append(skin(math.radians(p), a + (b - a) * j / m, o))
        B.add(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)])
    lo, hi = (lambda p: zed(abs(p))[0]), (lambda p: zed(abs(p))[1])
    strip(L, -110, 110, lambda p: 2.75, lambda p: lo(p) - .03, -.10, 60, 4); strip(L, -110, 110, lambda p: hi(p) + .03, lambda p: 4.42, -.10, 60, 8)
    for o in (-.10, -.045): strip(K, -82, 82, lambda p: lo(p) - .035, lambda p: lo(p) + .008, o, 60, 1); strip(K, -82, 82, lambda p: hi(p) - .008, lambda p: hi(p) + .04, o, 60, 1)
    for sd in (1, -1):
        for a, b in ((0, 1.6), (24, 26.6), (52, 55), (80, 112)):
            for o in (-.11, -.03): strip(K, sd * (a - .5), sd * (b + .5), lo, hi, o, 4 if b < 100 else 10, 4)
            for e in (a - .5, b + .5): V = [skin(math.radians(sd * e), lo(e) + (hi(e) - lo(e)) * j / 4, o) for j in range(5) for o in (-.11, -.03)]; K.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)])
    # ceiling and rear walls
    V = []; n = 24
    for x in np.linspace(24.2, 27.9, 12):
        for i in range(n + 1): a = math.radians(-100 + 200 * i / n); q = jumbo.surf(np.array([x]), np.array([a]), -.12)[0]; V.append((q[0], q[1], q[2]))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(11) for i in range(n)]; F = [f for f in F if not (max(V[i][0] for i in f) > 25.0 and min(V[i][2] for i in f) < 4.12)]; L.add(V, F); L.done(); K.done()
    G_ = OUT; quad("panel", [(27.52, 1.16, 2.86), (27.52, -1.16, 2.86), (27.62, -1.16, 3.335), (27.62, 1.16, 3.335)], emi("panel", G_ + "panel.png", 1.15), C); quad("overhead", [(26.15, .46, 4.30), (26.15, -.46, 4.30), (27.28, -.42, 4.02), (27.28, .42, 4.02)], emi("overhead", G_ + "overhead.png", .75), C)
    B = Batch("glareshield", blk, C); V = [];
    for y in np.linspace(-1.25, 1.25, 21): e = 27.86 - .20 * (abs(y) / 1.25) ** 2; V += [(27.44, y, 3.335), (27.45, y, 3.372), (27.60, y, 3.385), (e, y, 3.345)]
    B.add(V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(20) for j in range(3)]); B.box((27.47, 0, 3.415), (.10, .95, .062)); B.box((27.0, 0, 2.70), (1.0, .34, .52)); B.done()
    quad("mcp", [(27.418, .46, 3.390), (27.418, -.46, 3.390), (27.418, -.46, 3.440), (27.418, .46, 3.440)], emi("mcp", G_ + "overhead.png", .8), C, ((0, .1), (1, .1), (1, .24), (0, .24))); quad("ped", [(26.55, .15, 2.965), (26.55, -.15, 2.965), (27.42, -.15, 2.99), (27.42, .15, 2.99)], emi("ped", G_ + "overhead.png", .7), C, ((0, .3), (.4, .3), (.4, 1), (0, 1)))
    B = Batch("levers", M("lever", (.75, .74, .70), .4).m, C); [(B.tube((27.05, y, 2.95), (27.13, y, 3.16), .010), B.ball((27.13, y, 3.17), .024, 12, 8, (1, .9, 1))) for y in (-.075, -.025, .025, .075)]; B.done()
    P, H_ = Batch("yokes", pl, C), Batch("seats", lea.m, C); T = Batch("sframe", pl, C)
    for y in (.56, -.56):
        P.tube((27.30, y, 2.55), (27.22, y, 3.07), .032); P.ball((27.22, y, 3.08), .055, 14, 10); P.path([(27.18, y + .19, 3.24), (27.18, y + .205, 3.16), (27.19, y + .13, 3.075), (27.2, y, 3.07), (27.19, y - .13, 3.075), (27.18, y - .205, 3.16), (27.18, y - .19, 3.24)], .019, 10)
        H_.box((SEATX - .02, y, SEATZ - .155), (.50, .50, .13)); H_.box((SEATX - .30, y, SEATZ + .29), (.11, .48, .70), Matrix.Rotation(-.14, 3, 'Y')); H_.box((SEATX - .375, y, SEATZ + .755), (.075, .27, .17), Matrix.Rotation(-.10, 3, 'Y')); T.box((SEATX - .375, y, SEATZ + .28), (.05, .52, .74), Matrix.Rotation(-.14, 3, 'Y')); T.box((SEATX, y, SEATZ - .38), (.4, .34, .3)); [T.box((SEATX + .02, y + s * .30, SEATZ + .155), (.36, .055, .045)) for s in (1, -1)]
    P.done(); T.done(); o = H_.done(); q = o.modifiers.new("b", 'BEVEL'); q.width = .035; q.segments = 4
    B = Batch("floor", M("carpet", (.03, .032, .04), .95).m, C, smooth=False); B.box((25.9, 0, 2.38), (4., 3.4, .05)); B.done(); W_ = Batch("backwall", grey.m, C, smooth=False); W_.box((24.15, 0, 3.4), (.05, 3.6, 2.6)); W_.box((27.66, 0, 2.6), (.04, 3.4, .75)); W_.done()
    parent_all(C, root); return C
def altimeter(C, root, at):
    """Working altimeter; returns set(feet)."""
    g = coll("ALT", C); x, y, z = at; quad("altface", [(x, y + .05, z - .05), (x, y - .05, z - .05), (x, y - .05, z + .05), (x, y + .05, z + .05)], emi("altface", OUT + "alt.png", 1.0), g); r = M("bezel", (.02, .02, .022), .35).m; B = Batch("bezel", r, g); B.path([(x - .003, y + .053 * math.cos(a), z + .053 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)], .006, 10); B.done()
    E = lambda n, c, s: (lambda k: (k.set("Emission Color", (*c, 1)), k.set("Emission Strength", s), k.m)[2])(M(n, c, .5)); H_ = []
    for n, l, w in (("big", .040, .0011), ("small", .026, .0017)): e = empty(n, g); e.location = (x - .004 - .002 * len(H_), y, z); b = Batch(n + "_h", E(n, (1, .74, .40), 1.0), g); b.box((0, 0, l / 2 - .004), (.0012, w * 2, l + .008)); b.done().parent = e; H_.append(e)
    dm = []
    for i in range(3): m = emi(f"dig{i}", OUT + "digits.png", 1.0); nt = m.node_tree; uv = next(q for q in nt.nodes if q.type == 'TEX_COORD'); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.1, 1, 1); t = next(q for q in nt.nodes if q.type == 'TEX_IMAGE'); nt.links.new(uv.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); dm.append(mp); c = y + .012 - .012 * i; quad(f"dg{i}", [(x - .002, c + .0058, z - .024), (x - .002, c - .0058, z - .024), (x - .002, c - .0058, z - .010), (x - .002, c + .0058, z - .010)], m, g)
    def set_(ft):
        H_[0].rotation_mode = H_[1].rotation_mode = 'XYZ'; H_[0].rotation_euler = (-(ft % 1000) / 1000 * 2 * math.pi, 0, 0); H_[1].rotation_euler = (-(ft % 10000) / 10000 * 2 * math.pi, 0, 0); s = f"{int(ft) // 100:03d}"[-3:]
        for q, ch in zip(dm, s): q.inputs["Location"].default_value = (.1 * int(ch), 0, 0)
    parent_all(g, root); return set_
FLOOR = -.62
def cabin(root, x0=-9., rows=9, pitch=.90):
    C = coll("CABIN"); k = M("sidewall", (.74, .71, .64), .55); k.bump(k.noise(90, 3, k.coord("Object")), .10, .002); wall = k.m; trim = M("trim", (.50, .47, .42), .5).m; k = M("moquette", (.3, .05, .05), .92, Sheen_Weight=.4); P = k.coord("Object"); k.base(k.tex(OUT + "seat.png", vec=k.scale(P, 2.6), proj='BOX').outputs[0]); k.bump(k.noise(300, 2, P), .3, .003); cloth = k.m; anti = M("antimacassar", (.80, .78, .73), .9).m; plast = M("seatshell", (.36, .33, .29), .45).m; dark = M("dkglass", (.006, .008, .014), .05, Coat_Weight=1.).m; carpet = M("ccarpet", (.055, .02, .024), .97).m
    X0, X1 = x0 - 2.2, x0 + rows * pitch + 2.6; prof = [(-3.02, FLOOR), (-3.10, .1), (-3.08, .75), (-2.92, 1.12), (-2.30, 1.18), (-2.16, 1.26), (-2.10, 1.56), (-1.75, 1.74), (-1.0, 1.82), (-.85, 1.70)]; prof = prof + [(-y, z) for y, z in prof[::-1]]; n = len(prof); V = [(x, y, z) for x in np.arange(X0, X1 + .1, .5) for y, z in prof]; m = len(V) // n; mesh("shell", V, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m - 1) for i in range(n - 1)], wall, C, sharp=30); quad("cfloor", [(X0, -3.1, FLOOR), (X1, -3.1, FLOOR), (X1, 3.1, FLOOR), (X0, 3.1, FLOOR)], carpet, C); B = Batch('bulkhead', trim, C, smooth=False); B.box((X0 + .05, 0, .6), (.06, 6.3, 2.6)); B.done()
    W, T, D = Batch("winrim", trim, C), Batch("bins", wall, C), Batch("winglass", dark, C)
    for sd in (1, -1):
        for x in np.arange(X0 + .3, X1, .52): W.path([(x + .125 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), sd * 3.075, .40 + .18 * math.copysign(abs(math.sin(a)) ** .6, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 25)], .020, 8); D.ball((x, sd * 3.105, .40), .135, 16, 10, (.9, .12, 1.28))
        for x in np.arange(X0 + .6, X1, 1.15): T.box((x, sd * 2.42, 1.36), (1.10, .74, .36)); T.box((x, sd * .52, 1.44), (1.10, .86, .34))
    W.done(); D.done(); o = T.done(); q = o.modifiers.new("b", 'BEVEL'); q.width = .07; q.segments = 4; li = M("coveglow", (1, 1, 1), .5); li.set("Emission Color", (1, .80, .56, 1)); v = li.node("Value"); v.name = "COVE"; v.outputs[0].default_value = 3.; li.link(v.outputs[0], li.b.inputs["Emission Strength"]); B = Batch("cove", li.m, C, smooth=False); [B.box(((X0 + X1) / 2, s * 1.42, 1.80), (X1 - X0, .22, .015)) for s in (1, -1)]; B.done()
    # seats once, then instanced
    st = bpy.data.collections.new("SEAT"); B = Batch("cush", cloth, st); B.box((.03, 0, -.13), (.50, .45, .13)); B.box((-.235, 0, .24), (.11, .44, .62), Matrix.Rotation(-.16, 3, 'Y')); B.box((-.305, 0, .605), (.105, .36, .17), Matrix.Rotation(-.12, 3, 'Y')); o = B.done(); q = o.modifiers.new("b", 'BEVEL'); q.width = .045; q.segments = 4; B = Batch("anti", anti, st); B.box((-.298, 0, .635), (.118, .27, .135), Matrix.Rotation(-.12, 3, 'Y')); o = B.done(); q = o.modifiers.new("b", 'BEVEL'); q.width = .045; q.segments = 4
    B = Batch("shell", plast, st); B.box((-.318, 0, .24), (.045, .43, .62), Matrix.Rotation(-.16, 3, 'Y')); [B.box((.0, s * .245, .10), (.42, .05, .05)) for s in (1, -1)]; [B.box((-.02, s * .245, -.02), (.10, .035, .22)) for s in (1, -1)]; B.box((0, 0, -.32), (.30, .30, .20)); o = B.done(); q = o.modifiers.new("b", 'BEVEL'); q.width = .014; q.segments = 3
    ys = [2.62, 2.10, 1.58, .78, .26, -.26, -.78, -1.58, -2.10, -2.62]; seats = {}
    for r in range(rows):
        for c, y in enumerate(ys): e = bpy.data.objects.new("st", None); e.instance_type = 'COLLECTION'; e.instance_collection = st; e.location = (x0 + r * pitch, y, FLOOR + .52); C.objects.link(e); seats[(r, c)] = (x0 + r * pitch + .0, y, FLOOR + .50)
    parent_all(C, root); return C, seats
def masks(C, root, seats, n=60):
    """Drop-down oxygen masks; returns set(t, sway)."""
    yel = M("mask", (.88, .52, .03), .35, Coat_Weight=.4).m; clr = M("tube", (.75, .78, .78), .25).m; E = []; g = np.random.default_rng(4)
    for (r, c), (x, y, z) in list(seats.items()):
        if g.random() < .25: continue
        e = empty("mk", C); top = 1.16 if abs(y) > 1.2 else 1.26; e.location = (x + .32 + g.uniform(-.05, .05), y + g.uniform(-.08, .08), top); l = g.uniform(.24, .36); B = Batch("mc", yel, C); B.tube((0, 0, -l), (0, 0, -l - .055), .030, .046, 18); B.ball((0, 0, -l), .030, 14, 8, (1, 1, .6)); B.done().parent = e; B = Batch("mt", clr, C); [B.path([(s * .004, 0, 0), (s * .010, .004, -l * .5), (s * .004, 0, -l)], .0028, 6) for s in (1, -1)]; B.done().parent = e; E.append((e, g.random() * 6.28, g.uniform(1.5, 2.1), top, g.random() * .5)); e.parent = root; e.rotation_mode = 'XYZ'
    def set_(t, sway=.22, drop=1.):
        for e, p, w, top, d in E: q = min(1, max(0, (drop - d) / .5)) if drop < 1. else 1.; e.rotation_euler = (sway * math.sin(w * 3 * t + p), sway * .8 * math.sin(w * 2.6 * t + p * 2) + .08, 0); e.location.z = top; e.scale = (max(q, .001),) * 3        # unrolls out of its panel
    return set_
class People:
    def __init__(s, root, files=('crew', 'paxa', 'paxb')):
        s.root = root; s.base = {}; s.clip = {}; s.live = []
        for f in files:
            with bpy.data.libraries.load(OUT + f + ".blend") as (a, b): b.objects = a.objects
            for o in b.objects: s.base[o.name.split(".")[0][2:]] = o
            z = np.load(OUT + f + ".npz"); s.clip.update({k: z[k] for k in z.files})
        for o in s.base.values():
            for m in o.data.materials:
                b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    def sit(s, who, clip, at, C, phase=0., rate=.45, yaw=0.):
        """at = hip joint in aircraft coordinates; they face the nose"""
        me = s.base[who].data.copy(); o = bpy.data.objects.new(who, me); C.objects.link(o); o.parent = s.root; o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.pi / 2 + yaw); o.location = (at[0], at[1], at[2] - float(s.clip[who + "_seatz"][0])); s.live.append((me, s.clip[f"{who}_{clip}"], phase, rate)); s.last = (o, me); return o
    def handset(s, C):
        """Cabin-address handset that stays in the captain's raised hand."""
        o, me = s.last; k = M('handset', (.012, .012, .013), .35, Coat_Weight=.4).m; e = empty('HS', C); B = Batch('hs', k, C); B.box((0, 0, 0), (.036, .032, .155)); B.ball((0, -.004, .082), .030, 14, 10, (1, .8, .8)); B.ball((0, -.004, -.082), .030, 14, 10, (1, .8, .8)); q = B.done(); q.parent = e; b = q.modifiers.new('b', 'BEVEL'); b.width = .010; b.segments = 3; e.parent = o; s.hs = (e, me)
    def update(s, t):
        for me, A, p, r in s.live: n = len(A); u = ((p + r * t) % 1) * n; i = int(u); f = u - i; me.vertices.foreach_set("co", A[i] * (1 - f) + A[(i + 1) % n] * f); me.update()
        if hasattr(s, 'hs'): e, me = s.hs; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); top = co[:, 2].max(); q = co[(co[:, 2] > top - .52) & (co[:, 2] < top - .26)]; y = np.percentile(q[:, 1], .5); h = q[q[:, 1] < y + .075].mean(0); e.location = (h[0] + .010, h[1] - .012, h[2] + .02); e.rotation_mode = 'XYZ'; e.rotation_euler = (.55, .25, 0)
