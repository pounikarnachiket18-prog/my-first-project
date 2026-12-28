"""The Nazca film, shot by shot. usage: film.py <outdir> <shots|all> <w> <h> <spp> <step> [threads]   (step 900+n: one frame at n percent)
Each shot builds its set and returns move(t) -> dict(cam=(pos, target, vertical fov), plane=True, up=...). Frames that exist are skipped."""
import sys, os, importlib
from land import *
from craft import softdisc
import glyphs, mapi, huaca, andes, pampa
AIR = dict(a_town=2.6, b_side=2.4, e_pilot=3., g_monkey=2., l_condor=2., q_mark=1.8); FPS = 30; SH = {}; PI = math.pi; V3 = lambda *a: Vector(a); W_ = None
def shot(name, L, sun, expo, rot, shutter=.5):
    def d(f): SH[name] = dict(f=f, L=L, sun=sun, expo=expo, rot=rot, shutter=shutter); return f
    return d
ez = lambda u: ss(0, 1, u)
def wob(t, seed=0): return .6 * math.sin(1.31 * t + seed * 1.7) + .3 * math.sin(2.27 * t + seed * 2.9) + .1 * math.sin(4.9 * t + seed)
class Bi:
    """the red biplane with its pilot."""
    k = 1.
    def __init__(s, clip="fly"):
        s.C, s.root = build(); O = bpy.data.objects; O["BI_blades"].hide_render = True; softdisc(O["BI_disc"]); s.root.rotation_mode = 'QUATERNION'
        with bpy.data.libraries.load(NAZ + "/assets/gen/aviator.blend") as (a, b): b.collections = a.collections
        col = b.collections[0]; s.C.children.link(col); s.man = next(o for o in col.objects if o.type == 'MESH' and o.name.startswith("AVIATOR")); s.slr = next(o for o in col.objects if o.type == 'EMPTY'); s.man.parent = s.root; s.man.location = SEAT; s.man.rotation_euler = (0, 0, PI / 2); s.slr.parent = s.root; s.slr.rotation_mode = 'QUATERNION'; s.clip = dict(np.load(NAZ + "/assets/gen/aviator.npz")); s.pose("fly", 0)
    def pose(s, clip, u, loop=False):
        A_ = s.clip[clip]; n = len(A_); v = (u % 1) * n if loop else min(max(u, 0), 1) * (n - 1); i = int(v); f = v - i; j = (i + 1) % n if loop else min(i + 1, n - 1); s.man.data.vertices.foreach_set("co", A_[i] * (1 - f) + A_[j] * f); s.man.data.update(); C_ = s.clip[clip + "_cam"]; a, b = Matrix(C_[i].tolist()), Matrix(C_[j].tolist()); on = clip in ("raise", "shoot", "shock"); [setattr(o, 'hide_render', not on) for o in s.slr.children]
        if on: W = Matrix.Translation(SEAT) @ Matrix.Rotation(PI / 2, 4, 'Z') @ a.lerp(b, f); s.slr.location = W.translation; s.slr.rotation_quaternion = W.to_quaternion()
    def put(s, p, yaw, pitch=0., bank=0., t=0., air=1.):
        """nose-up pitch; bank + = left wing down. a little ordinary air is always added."""
        s.S = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pitch, 3, 'Y') @ Matrix.Rotation(-bank, 3, 'X'); s.q = Vector(p); air *= s.k
        s.R = Matrix.Rotation(yaw + .008 * air * wob(t, 5), 3, 'Z') @ Matrix.Rotation(-pitch - .010 * air * wob(t * 1.2, 1), 3, 'Y') @ Matrix.Rotation(-bank - .024 * air * wob(t, 2), 3, 'X'); s.p = Vector(p) + V3(0, 0, .10 * air * wob(t * 1.3, 3)); s.root.location = s.p; s.root.rotation_quaternion = s.R.to_quaternion()
    def w(s, v): return s.p + s.R @ Vector(v)
    def calm(s, v): return s.q + s.S @ Vector(v)          # the same place without the bumps: for a camera flying alongside
lerp = lambda a, b, u: a + (b - a) * u
def hand(t, k=1.): return V3(.05 * k * wob(t, 11), .05 * k * wob(t, 12), .04 * k * wob(t, 13))
def screen(cam, u, v, d): return pampa.ray(cam[0], cam[1], cam[2], u, v, d)
# ------------------------------------------------------------------ Machu Picchu, the Andes, Huacachina
SM, SA, SH_, SP = dict(sun=(36, 108, 8.2), expo=.70, rot=110), dict(sun=(38, 100, 8.), expo=.10, rot=120), dict(sun=(30, 165, 7.5), expo=.45, rot=200), dict(sun=(18, 235, 11.), expo=.62, rot=40)
def follow(L, path, cam, setup, clip=None):
    """a plane on a path and a camera of its own."""
    p = Bi()
    def mv(t):
        p.put(*path(t), t=t); clip and clip(p, t); return dict(cam=cam(t, p), plane=p)
    p.put(*path(0)); setup([tuple(tuple(q) if i < 2 else q + 8 for i, q in enumerate(cam(t, p))) for t in np.linspace(0, L, 4) if p.put(*path(t)) is None]); return mv
def glide(L, cam, uv, yaw, bank, setup, pitch=.02):
    """the plane is steered through the picture, the camera is free."""
    p = Bi(); setup([tuple(tuple(q) if i < 2 else q + 8 for i, q in enumerate(cam(t))) for t in np.linspace(0, L, 4)])
    def mv(t): c = cam(t); p.put(screen(c, *uv(t / L)), yaw(t / L), pitch, bank(t / L), t); return dict(cam=c, plane=p)
    return mv
@shot("a_town", 4.2, **SM)
def _(L):
    def cam(t): u = t / L; return (V3(82 - 12 * u, -578 + 58 * u, 121 + 4 * u) + hand(t), V3(-24 - 12 * u, 80, 22 - 10 * u), 52)
    return glide(L, cam, lambda u: (lerp(1.12, -.38, ez(u * .9 + .1)), lerp(.52, .20, u), lerp(15, 62, u * u * .7 + .3 * u)), lambda u: PI / 2 + lerp(.95, .10, ez(u)), lambda u: .42 * math.cos(2.4 * u), lambda c: mapi.build(W_, c))
@shot("b_side", 2.6, **SM)
def _(L):
    a = V3(20, -470, 72); v = V3(-2, 42, 1.)
    def path(t): return a + v * t, PI / 2 + .05, .02, .06 + .14 * ez(t / L)
    def cam(t, p): u = t / L; return (p.calm((9.2 - 3.6 * ez(u * .8 + .1), 4.6 + 1.9 * u, .5 + 1.0 * u)) + hand(t, 1.2), p.calm((1.1 - .9 * u, .1, .25)), 50)
    return follow(L, path, cam, lambda c: mapi.build(W_, c))
@shot("c_andes", 3.4, **SA)
def _(L):
    def cam(t): u = t / L; return (V3(2320 - 34 * t, 5600 - 12 * t, 1050 + 2 * t) + hand(t), V3(150 - 60 * u, 0, 690), 50)
    return glide(L, cam, lambda u: (lerp(-1.15, .62, max(u, 0.) ** .85), lerp(.18, .50, u), lerp(33, 44, u)), lambda u: PI + .22 - .25 * u, lambda u: -.16 - .22 * math.sin(2.6 * u), lambda c: andes.build(W_, c), .06)
@shot("d_oasis", 3.4, **SH_)
def _(L):
    d = V3(-.905, -.425, 0)
    def path(t): return V3(296, 196, 142) + d * (30 * t) + V3(0, 0, -5.5 * t), math.atan2(d.y, d.x), -.10, .30 - .55 * ez(t / L)
    def cam(t, p): u = t / L; return (V3(312, 222, 156) + d * (17 * t) + V3(0, 0, -4 * t) + hand(t), V3(-45, -40, 10 - 4 * u), 50)
    return follow(L, path, cam, lambda c: huaca.build(W_, c))
# ------------------------------------------------------------------ the pampa
CEN = {n: V3(*(glyphs.centre(L) + [0, pampa.OY]), 0) for n, (L, w) in glyphs.FIG.items()}
def desert(only): pampa.ONLY = only; pampa.build(W_, None)
def fill(p, e=26):
    l = bpy.data.lights.new('fill', 'AREA'); l.energy = e; l.size = 1.; l.color = (1., .95, .88); o = bpy.data.objects.new('fill', l); W_.objects.link(o); o.parent = p.root; o.location = (.35, 1.35, .75); o.rotation_euler = (Vector((-.92, 0, .55)) - o.location).to_track_quat('-Z', 'Y').to_euler()
def cockpit(L, only, path, clip, cv):
    desert(only); p = Bi(); fill(p)
    def mv(t):
        p.put(*path(t), t=t); clip(p, t); a, b, f = cv(t / L, t); v = Bi.k; h = V3(.003 * v * wob(t, 1), .003 * v * wob(t, 2), .004 * v * wob(t, 3) + .0008 * math.sin(61 * t)); return dict(cam=(p.w(Vector(a) + h), p.w(Vector(b)), f), plane=p, up=p.R @ V3(0, 0, 1))
    return mv
LOWP = lambda t: (V3(-60 + 40 * t, -2050 + 6 * t, 62), .10, 0, .04)
@shot("e_pilot", 2.4, **SP)
def _(L): return cockpit(L, ("monkey",), LOWP, lambda p, t: p.pose("notice", (t - 1.0) / 1.3), lambda u, t: ((.20 - .06 * u, .92, .80 - .02 * u), (-.90, .02, .53), 33))
@shot("f_low", 3.0, **SP)
def _(L):
    """skimming the plain: from down here there are only lines."""
    c = CEN["spider"]; a = V3(c.x + 118, c.y - 34, 9.5); v = V3(-40, 6.5, .2); desert(None); p = Bi()
    def mv(t):
        p.put(a + v * t, math.atan2(v.y, v.x), .01, .05, t); u = t / L; k = a + v * t; return dict(cam=(k + V3(17 - 2 * u, -5.5 + 2 * u, -1.2 + 5 * u * u) + hand(t), k + V3(-12, 3.2, -3.4 - 1.2 * u), 58), plane=p)
    return mv
def above(name, only, cam, uv, yaw, bank, pitch=.03):
    """a camera over a figure; the plane is steered through the picture: uv(t) -> across, up, distance."""
    def f(L):
        desert(only); p = Bi(); c = CEN[name]
        def mv(t):
            a, b, fv = cam(t / L, t); cm = (c + Vector(a) + hand(t, 3), c + Vector(b), fv); p.put(screen(cm, *uv(t / L, t)), yaw(t / L), pitch, bank(t / L), t, 1.); return dict(cam=cm, plane=p)
        return mv
    return f
def rise(u, t): e = ez(u * .97 + .03); return (4 * (1 - e), -232 + 100 * e, 26 + 196 * e ** 1.15), (1, lerp(60, 18, e), 0), lerp(50, 60, e)
shot("g_monkey", 4.8, **SP)(above("monkey", ("monkey",), rise, lambda u, t: (lerp(-.42, .22, ez(u)), lerp(.10, .74, ez(u * 1.15)), lerp(24, 44, ez(u))), lambda u: PI / 2 - .62 * ez(u * 1.1), lambda u: .10 - .40 * math.sin(PI * min(u * 1.15, 1)), .10))
@shot("h_shock", 2.0, **SP)
def _(L): return cockpit(L, ("monkey",), lambda t: (CEN["monkey"] + V3(-90 + 38 * t, -70, 120), .1, .02, .24 + .05 * t), lambda p, t: p.pose("shock", (t + .15) / 1.3), lambda u, t: ((.30 - .22 * u, .88 - .10 * u, .82), (-.90, .03, .55), 31))
shot("i_spider", 2.4, **SP)(above("spider", ("spider",), lambda u, t: ((-13, -84 + 9 * u, 122 + 9 * u), (-19, 14, 0), 47 + 2 * u), lambda u, t: (lerp(-1.15, 1.05, u), .74 + .05 * math.sin(3 * u), 47), lambda u: .10 + .10 * u, lambda u: .30))
shot("j_dog", 2.0, **SP)(above("dog", ("dog",), lambda u, t: ((8 - 9 * u, -78, 112 + 5 * u), (-2, 13, 0), 65), lambda u, t: (lerp(1.2, -1.0, u), .70 + .05 * u, 42), lambda u: PI - .12, lambda u: -.30))
shot("k_bird", 3.6, **SP)(above("bird", ("bird",), lambda u, t: ((3, -152 + 26 * u, 122 + 22 * u), (3, 14 + 6 * u, 0), 52), lambda u, t: (lerp(-.95, .52, ez(u)), lerp(-.62, .73, u), lerp(23, 58, u)), lambda u: PI / 2 - .30 - .25 * u, lambda u: .22 * math.sin(4 * u + .4)))
shot("l_condor", 2.2, **SP)(above("condor", ("condor",), lambda u, t: ((10 - 16 * u, -98, 172 + 8 * u), (0, 13, 0), 64), lambda u, t: (lerp(-1.15, .95, u), .78 - .04 * u, 46), lambda u: .12, lambda u: .26))
# ------------------------------------------------------------------ two thousand years ago
class People:
    def __init__(s, cast, size=1.):
        s.size = size; s.A = dict(np.load(NAZ + "/assets/gen/ancients.npz"))
        for k in s.A: a = s.A[k].copy(); z = np.percentile(a[:, 2::3], .05, axis=1); a[:, 2::3] -= z[:, None]; s.A[k] = a
        with bpy.data.libraries.load(NAZ + "/assets/gen/ancients.blend") as (a, b): b.collections = a.collections
        src = {c.name[2:]: c.objects[0] for c in b.collections}; s.P = []; R = np.random.default_rng(8); stone = rocks(W_, 5)
        for i, q in enumerate(cast):
            o = bpy.data.objects.new(f"man{i}", src[q[0]].data.copy()); W_.objects.link(o); st = None
            if q[1] in ("carry", "lay"): st = bpy.data.objects.new(f"load{i}", stone[i % 5].data); W_.objects.link(st); st.scale = (.17 + .03 * R.random(),) * 3
            s.P.append((o, st, *q))
    def at(s, t):
        """carry: walks along its heading; lay: down and up again; others loop in place. ph: start of the cycle."""
        for o, st, n, c, x, y, yaw, ph, sp in s.P:
            A_ = s.A[f"{n}_{c}"]; k = len(A_); f = V3(math.sin(yaw), -math.cos(yaw), 0); q = V3(x, y, 0)
            if c in ("carry", "walk"): q += f * (.78 * sp * t); u = (ph + t * .62 * sp) % 1 * k
            elif c == "lay": u = min(max((t * sp + ph), 0), 1) * (k - 1)
            else: u = (ph + t * .55 * sp) % 1 * k
            i = int(u); g = u - i; j = (i + 1) % k if c != "lay" else min(i + 1, k - 1); co = A_[i] * (1 - g) + A_[j] * g; o.data.vertices.foreach_set("co", co); o.data.update(); z = gz(q.x, q.y); o.location = (q.x, q.y, z); o.rotation_euler = (0, 0, yaw); o.scale = (s.size,) * 3
            if st:
                w = u / (k - 1) if c == "lay" else 0; st.location = o.location + (f * (.36 + .16 * w) + V3(0, 0, (.93 if n == "N3" else 1.02) * (1 - w) + .10 * w)) * s.size
def gz(x, y): return float(pampa.LAND(np.array([x]), np.array([y]))[0])
def rocks(C, n):
    import bmesh
    k = M("stone", rough=.95); p = k.coord(); k.base(k.mix(k.noise(4., 6, p, .7), (.030, .021, .017, 1), (.150, .105, .078, 1))); k.bump(k.noise(9., 6, p, .7), .7, .03); m = fog(k).m; out = []; R = np.random.default_rng(6)
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); s = R.uniform(.7, 1.2, 3); D = R.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
        for v in bm.verts:
            c = np.array(v.co)
            for d in D: h = c @ d - .78; c = c - d * max(h, 0) * .85                     # flat broken faces
            v.co = c * s * [1, 1, .72]
        me = bpy.data.meshes.new(f"rk{i}"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f"rk{i}", me); C.objects.link(o); me.materials.append(m); [setattr(q, 'use_smooth', True) for q in me.polygons]; o.hide_render = True; out.append(o)
    return out
def stones(name, r, n, near):
    """real stones around the camera, none on the cleared line and many along its edges."""
    c = CEN[name]; L = np.vstack([np.asarray(q) for q in glyphs.FIG[name][0]]) + [0, pampa.OY]; from scipy.spatial import cKDTree; T = cKDTree(L); R = np.random.default_rng(3); q = np.array(near) + R.normal(0, r, (n, 2)); b = L[(np.hypot(*(L - near).T) < r * 1.8)]; b = b[R.integers(0, len(b), n)]; a = R.uniform(0, 6.28, n); e = b + np.stack([np.cos(a), np.sin(a)], 1) * R.uniform(.34, .62, n)[:, None]; P = np.vstack([q, e]); d = T.query(P)[0]; P = P[d > .33]; s = R.lognormal(-3.25, .50, len(P)).clip(.018, .13); z = pampa.LAND(P[:, 0], P[:, 1]); scatter("stones_" + name, np.c_[P, z + s * .15], R.integers(0, 6, len(P)), R.uniform(0, 6.28, len(P)), s, rocks(W_, 6), W_)
PAST = dict(sun=(22, 250, 10.), expo=.62, rot=70)
def past(L, cam, near, r, n, size=1.):
    desert(("spider",)); c = CEN["spider"]; near = (c.x + near[0], c.y + near[1]); stones("spider", r, n, near)
    def go(cast):
        g = People([(q[0], q[1], c.x + q[2], c.y + q[3], *q[4:]) for q in cast], size)
        def mv(t):
            g.at(t); a, b, f = cam(t / L); base = gz(c.x + a[0], c.y + a[1]) if a[2] < 5 else 0; return dict(cam=(c + Vector(a) + V3(0, 0, base) + hand(t, .25), c + Vector(b), f))
        return mv
    return go
LINE = lambda k: tuple(np.array(glyphs.FIG["spider"][0][0][k]) - glyphs.centre(glyphs.FIG["spider"][0]))
@shot("m_past", 2.8, **PAST)
def _(L):
    # the two long lines that run off to the right of the spider, laid out by hand
    x0 = 30.; ym = float(LINE(40)[1] + LINE(-40)[1]) / 2; h = abs(float(LINE(40)[1] - LINE(-40)[1])) / 2; k = -PI / 2
    cast = [("N1", "lay", x0 + 5.6, ym + 1.05, .5, -.10, .55), ("N3", "tidy", x0 + 7.2, ym - 1.45, PI - .3, .2, 1.), ("N4", "carry", x0 + 9.4, ym + .15, k, .0, 1.), ("N1", "carry", x0 + 12.4, ym - .75, k, .4, 1.), ("N2", "point", x0 + 9.0, ym + 2.0, k + .5, .1, 1.), ("N3", "carry", x0 + 16.5, ym + .7, k, .7, 1.), ("N4", "lay", x0 + 11.5, ym - 2.5, PI, .2, .45), ("N3", "tidy", x0 + 13.5, ym + 2.8, .2, .5, 1.), ("N1", "carry", x0 + 21., ym - .3, k, .1, 1.), ("N4", "carry", x0 + 25., ym + .9, k, .6, 1.), ("N1", "lay", x0 + 17., ym - 3., PI, .0, .5)]
    def cam(u): return (x0 + .8 * u, ym - .35 + .3 * u, 1.45 + .45 * u), (x0 + 9., ym + .1, .9 + gz(CEN["spider"].x + x0 + 9, CEN["spider"].y + ym)), 47
    return past(L, cam, (x0 + 8, ym), 7., 9000)(cast)
@shot("n_past", 3.0, **PAST)
def _(L):
    R = np.random.default_rng(5); P = glyphs.FIG["spider"][0][0]; c = glyphs.centre(glyphs.FIG["spider"][0]); cast = []
    for i, k in enumerate(np.linspace(60, len(P) - 60, 64).astype(int)): q = P[k] - c; d = P[k + 3] - P[k - 3]; yaw = math.atan2(d[0], -d[1]); n = f"N{1 + i % 4}"; o = np.array([-d[1], d[0]]) / np.hypot(*d) * .85; cl = dict(N1="lay", N2="point", N3="tidy", N4="carry")[n]; cast.append((n, cl, *(q + o * (cl != "carry")), yaw + (PI / 2 if cl != "carry" else 0), R.random() * (.4 if cl == "lay" else 1), .5 if cl == "lay" else 1.))
    def cam(u): e = ez(u); return (-14 - 5 * e, -40 - 14 * e, 4.5 + 52 * e), (-19, lerp(-22, 2, e), 0), lerp(50, 70, e)
    return past(L, cam, (-15, -30), 9., 14000, 1.55)(cast)
# ------------------------------------------------------------------ the photograph is taken; the mark
@shot("o_shoot", 1.8, **SP)
def _(L): return cockpit(L, ("spider",), lambda t: (CEN["spider"] + V3(-80 + 36 * t, 60, 95), .05, .02, .30), lambda p, t: p.pose("raise", (t + .55) / 1.3) if t < .75 else p.pose("shoot", (t - .75) * .16, True), lambda u, t: ((.34 - .08 * u, 1.02, .72), (-.86, .06, .52), 34))
@shot("q_mark", 5.6, **{**SP, "sun": (27, 235, 11.), "expo": .60})
def _(L):
    desert(("mark",)); p = Bi(); c = CEN["mark"]; p.root.scale = (2.6,) * 3
    def path(u): th = math.radians(165 - 440 * u); return c + V3(60 * math.cos(th), 82 * math.sin(th) + 4, 33 + 5 * math.sin(6.28 * u))
    def mv(t):
        u = t / L; v = path(u + .002) - path(u - .002); p.put(path(u), math.atan2(v.y, v.x), math.atan2(v.z, v.xy.length), -math.radians(35 + 2.5 * math.sin(9 * u)), t); e = ez(u); az = math.radians(-97 + 9 * e); el = math.radians(40 + 17 * e); d = 250 + 22 * e; return dict(cam=(c + V3(d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), d * math.sin(el)), c + V3(0, 5 - 2 * e, 6), 65), plane=p)
    return mv
# ------------------------------------------------------------------ renderer
def key(o, K):
    o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; q0 = K[-1][2]
    for j, p, q in K:
        if q.dot(q0) < 0: q.negate()
        o.location = p; o.rotation_quaternion = q; o.keyframe_insert("location", frame=10 + j); o.keyframe_insert("rotation_quaternion", frame=10 + j)
    for lay in o.animation_data.action.layers:
        for sp_ in lay.strips:
            for cb in sp_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
def main():
    global W_
    out, which, w, h, spp, step = sys.argv[1], sys.argv[2], *[int(v) for v in sys.argv[3:7]]; th = int(sys.argv[7]) if len(sys.argv) > 7 else 4; names = sorted(SH) if which == "all" else which.split(","); os.makedirs(out, exist_ok=True); base = dict(FOG)
    for n in names:
        s = SH[n]; N = round(s["L"] * FPS); fr = [int(N * (step - 900) / 100)] if step >= 900 else sorted(set(list(range(0, N, step)) + [N - 1])); fr = [f for f in fr if not os.path.exists(f"{out}/{n}_{f:04d}.jpg")]
        if not fr: continue
        T0 = time.time(); Bi.k = AIR.get(n, 1.); reset(); mapi.jungle.mats.__globals__['_m'].clear(); FOG.clear(); FOG.update(base); W_ = coll("W"); setup_render(w, h, spp, s["expo"], th); sc = bpy.context.scene; sc.render.use_persistent_data = True; cy = sc.cycles; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.max_bounces = 4; cy.transparent_max_bounces = 14; sky(s["rot"], 1., *s["sun"]); mv = s["f"](s["L"]); co = look_cam((0, 0, 0), (0, 1, 0), 50); co.data.clip_start = .03; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = s["shutter"]; print(n, "built", round(time.time() - T0, 1), len(fr), flush=True)
        for f in fr:
            t1 = time.time(); Kc, Kp = [], []; r = None
            for j in (-1, 1, 0):
                r = mv(f / FPS + j / FPS); c = r["cam"]; d = (Vector(c[1]) - Vector(c[0])).normalized(); x = d.cross(Vector(r.get("up", (0, 0, 1)))).normalized(); y = x.cross(d); Kc.append((j, Vector(c[0]), Matrix((x, y, -d)).transposed().to_quaternion()))
                if "plane" in r: Kp.append((j, r["plane"].p.copy(), r["plane"].R.to_quaternion()))
            key(co, Kc); Kp and key(r["plane"].root, Kp); co.data.angle = math.radians(r["cam"][2]); sc.frame_set(10); tmp = f"{out}/tmp_{n}.jpg"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f"{out}/{n}_{f:04d}.jpg"); print(n, f, round(time.time() - t1, 1), flush=True)
if __name__ == "__main__": main()
