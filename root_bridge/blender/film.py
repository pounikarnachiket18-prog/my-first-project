"""The living root bridge, shot by shot. usage: film.py <outdir> <shots|all> <w> <h> <spp> <step> <threads>   (step >= 900: one test frame at (step - 900) % of the shot)
Each shot builds its set and returns (tick(t), cam(t) -> (pos, target, fov)). Frames that exist are skipped."""
import sys, os
from bridge import *
import gorge, youth
from people import Folk
import people, flora
from life import Wind, Flock
from mathutils import Quaternion
FPS = 30; SH = {}; PI = math.pi; W_ = None; V3 = lambda *a: Vector(a)
def shot(name, L, sun=(50, 160, 7.4), strength=2.1, expo=1.15, rot=120, flood=0., fogk={}, shutter=.5):
    def d(f): SH[name] = dict(f=f, L=L, sun=sun, st=strength, expo=expo, rot=rot, flood=flood, fogk=fogk, shutter=shutter); return f
    return d
RAIN_ = dict(sun=(60, 130, 2.0), strength=1.75, expo=1.05, flood=1., fogk=dict(dist=520., dens=.0020, col=(.70, .77, .80), low=(.82, .86, .86)))
ez = lambda u: float(ss(0, 1, u))
def hand(t, k=1.): return V3(.05 * k * wob(t, 11), .05 * k * wob(t, 12), .04 * k * wob(t, 13))
def move(L, a, b, ta, tb, f, k=1., e=ez): return lambda t: (lerp(a, b, e(t / L)) + hand(t, k), lerp(ta, tb, e(t / L)) + hand(t + 5, k * .6), f[0] + (f[1] - f[0]) * e(t / L) if isinstance(f, tuple) else f)
def world(L, cam, clear=None, near=30, mid=95, fine=(-22, 26), edge=2600, keep=3.5, path=True):
    c = [cam(L * q / 6) for q in range(7)]; c = [(tuple(p), tuple(q), f) for p, q, f in c]; fl = CUR['flood']; jungle.KEEP[:] = [(p[0], p[1], p[2], keep) for p, q, f in c]
    def cl(x, y):
        r = np.zeros(len(x), bool)
        for p, q, f in c: r |= np.hypot(x - p[0], y - p[1]) < (3.2 if p[2] < 20 else 0)
        return r | (clear(x, y) if clear else False)
    rv, seen = place(W_, c, fl, clear=clear, near=near, mid=mid, fine=fine); edgeplants(W_, seen, edge, clear=lambda x, y: cl(x, y) | ((np.abs(y) < 2.6) & (rdist(x, y) < 12))); w = Wind(dict(Fnear=.016, Fmid=.014, Ffar=.010, U=.035, edge=.05)); F = Folk(W_)
    if fl: overcast()
    def tick(t): rv.tick(t); w.at(t); F.show(t); [setattr(v, 'default_value', t) for v in jungle.FT]
    return rv, seen, F, tick
NEAR = lambda x, y: (y < 0) & (y > -40) & (rdist(x, y) < 13)
class Splash:
    """drops thrown up where the flood hits something: (x, y, z, start, end, strength) each."""
    def __init__(s, C, src, n=560, seed=3):
        r = np.random.default_rng(seed); s.S = np.array([q for q in src for _ in range(n)], float); m = len(s.S); s.p = r.random((m, 6)); s.r = r.lognormal(-4.25, .55, m).clip(.006, .045); s.T = .95; O = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.2), (0, 0, -1.2)], float); s.O = O; F = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); k = M(f"drops{seed}", (.86, .82, .74), .35); s.o = fmesh(f"drops{seed}", np.zeros((m * 6, 3)), np.concatenate([F + 6 * i for i in range(m)]), fog(k).m, C)
    def tick(s, t):
        a = (t + s.p[:, 0] * s.T) % s.T; b = t - a; ok = (b > s.S[:, 3]) & (b < s.S[:, 4]); an = s.p[:, 1] * 6.28; v = s.S[:, 5] * (.5 + s.p[:, 2]); q = s.S[:, :3] + np.stack([(s.p[:, 3] - .5) * 1.6 + np.cos(an) * 1.5 * v * a, (s.p[:, 4] - .5) * .8 + np.sin(an) * 1.0 * v * a - 1.6 * a, v * 4.6 * a * (.5 + s.p[:, 5]) - 4.9 * a * a], 1); r = s.r * ok * np.clip(1.15 - a / s.T, 0, 1); s.o.data.vertices.foreach_set("co", (q[:, None] + r[:, None, None] * s.O).astype(np.float32).ravel()); s.o.data.update()
def spray(cam, spots, dens=.5, col=(.86, .86, .84)):
    pf = puffmat("spray", col, dens); [card(W_, p, w, h, pf, cam) for p, w, h in spots]
def log(C, r=.34, l=7.5):
    S = Strands(3); x = np.linspace(-l / 2, l / 2, 20); S.add(np.stack([x, .1 * np.sin(x), .06 * np.cos(x * 1.3)], 1), np.interp(x, [-l / 2, -l / 2 + .5, l / 2 - .5, l / 2], [.03, r, r * .75, .03]), 12); [S.add([(q, 0, 0), (q + .5, .3 * g, .8), (q + .9, .5 * g, 1.3)], np.array([.09, .06, .03]), 6) for q, g in ((-1., 1), (1.6, -1), (2.7, 1))]; return S.build("log", C, rootmat("log", (.20, .14, .09), .2))
def moss_plants(n=170):
    """ferns that have settled on the old bridge."""
    L = [o for o in bpy.data.objects if o.name.startswith("ph_") and "fern" in o.name.lower()] or [o for o in bpy.data.objects if o.name.startswith("ph_")][:4]; r = np.random.default_rng(23); x = r.uniform(-L_, L_, n); sd = r.choice([-1, 1], n); up_ = r.random(n) < .45; scatter("ferns", np.stack([x, sd * (W2 + np.where(up_, .16, .10)), deckz(x) + np.where(up_, .80, -.06)], 1), r.integers(0, len(L), n), r.uniform(0, 6.28, n), r.uniform(.16, .42, n), L, W_, r.random(n), r.normal(0, .5, (n, 2)))
# ------------------------------------------------------------------ the shots
@shot("a_smash", 2.6, **RAIN_)
def _(L):
    cam = move(L, (6.2, -13.0, 7.1), (5.0, -11.2, 6.5), (-1.5, 1.5, 4.1), (-.8, -1., 3.7), 60, 2.2, lambda u: u); rv, sn, F, tk = world(L, cam, NEAR, fine=(-20, 30)); b = Bamboo(W_); lg = log(W_); fig(W_, None, 'mid'); S = Splash(W_, [(x, .4, 3.7, -.2, 9, s) for x, s in ((-6, .7), (-3, 1.), (-1, 1.5), (.5, 1.7), (2, 1.5), (4.5, 1.), (8, .7))] + [(-3.4, -4.6, 3.3, -9, 9, .7), (6, -7, 3.2, -9, 9, .6)]); spray((6, -13, 7), [((x, .8, 4.2), 4.5, 3.) for x in (-4, -.5, 3)], .42)
    def go(t):
        tk(t); b.swept(t - .12, rv); u = t + .55; y = 7.5 - 8.2 * u + (0 if u < .95 else 3.2 * (u - .95)); lg.location = (.9 + .3 * u, y, rv.z(.9, y) + .28 + .5 * math.exp(-((u - .95) / .25) ** 2)); lg.rotation_euler = (.5 * u, -.25 * math.exp(-((u - .95) / .3) ** 2), 1.15 - .35 * u); S.tick(t)
    return go, cam
@shot("b_zinda", 2.6, fogk=dict(dens=.005))
def _(L):
    cam = move(L, (7.4, -6.4, 8.6), (13.0, -15.2, 10.2), (-5.0, .2, 7.5), (-7.2, 2.0, 8.5), (52, 58), .6); rv, sn, F, tk = world(L, cam, NEAR); living(W_); moss_plants(); F.file((-10.5, -6.8, -5.2, -1.2, 2.6), .1, 1, 5); return tk, cam
@shot("c_rain", 3.2, **{**RAIN_, "fogk": dict(RAIN_["fogk"], dist=700., dens=.0009)})
def _(L):
    cam = move(L, (9., -33., 15.5), (6., -21., 9.), (-1.5, 4., 4.5), (-1.5, 2., 4.2), 54, .8, lambda u: u); rv, sn, F, tk = world(L, cam, fine=(-46, 40), keep=7.); b = Bamboo(W_); b.rest(); fig(W_, None, 'mid'); spray((8, -50, 28), [((rx(y) + 0., y, 7.), 26, 9) for y in (34, 56, 80)], .26, (.84, .87, .87)); return tk, cam
@shot("d_swept", 2.8, **RAIN_)
def _(L):
    cam = move(L, (4.6, -16.5, 6.7), (3.4, -19.5, 6.1), (-1.4, -4., 3.9), (-1.0, -8., 3.3), 60, 2., lambda u: u); rv, sn, F, tk = world(L, cam, lambda x, y: (y < 0) & (y > -44) & (rdist(x, y) < 12), fine=(-34, 14)); b = Bamboo(W_); lg = log(W_); fig(W_, None, 'mid'); S = Splash(W_, [(-3.4, -4.6, 3.3, -9, 9, 1.), (3.6, -12.5, 3.2, -9, 9, 1.1), (-4.4, -14.8, 3.2, -9, 9, 1.)])
    def go(t): tk(t); b.swept(t * .95 + .95, rv); y = -3. - 5.2 * t; lg.location = (-2.6, y, rv.z(-2.6, y) + .16); lg.rotation_euler = (.6 * t, .12 * math.sin(3 * t), .9 + .4 * t); S.tick(t)
    return go, cam
@shot("e_tree", 2.8, strength=2.6, fogk=dict(dens=.012))
def _(L):
    cam = move(L, (-9.2, -7.2, 7.6), (-7.6, -10.6, 8.6), (-18.2, .4, 7.2), (-17.4, .6, 10.), (50, 56), .6); rv, sn, F, tk = world(L, cam, lambda x, y: (y < 1) & (y > -14) & (x < 0) & (rdist(x, y) < 14)); fig(W_); mt = rootmat("young", (.42, .27, .16), .15); youth.young(W_, mt, -15.6); F.stand(-15.4, -2.5, "K1", "point", .1, -2.2 + PI); F.stand(-16.2, -3.4, "K4", "point", .5, 2.4) ; return tk, cam
@shot("f_teach", 3.4, strength=3.0, expo=1.25, fogk=dict(dens=.012))
def _(L):
    cam = move(L, (-9.2, -3.9, 8.5), (-9.9, -3.0, 8.15), (-14.4, -.1, 7.1), (-14.6, -.1, 7.0), (50, 45), .6); rv, sn, F, tk = world(L, cam, lambda x, y: (np.abs(y) < 9) & (x < 0) & (rdist(x, y) < 12)); fig(W_); youth.guides(W_); mt = rootmat("young", (.42, .27, .16), .15); z = float(deckz(-14.4)) - youth.PLAT + .01; F.stand(-13.5, -1.10, "K3", "carry", .2, PI, 0, z); F.stand(-15.0, 1.10, "K1", "carry", .6, .1, 0, z); F.stand(-15.4, -1.35, "K4", "point", .3, 2.5, 0, z); F.stand(-13.0, 1.12, "K2", "carry", .1, -.2, 0, z); Y = [None]
    def go(t): tk(t); Y[0] and bpy.data.meshes.remove(Y[0].data); Y[0] = youth.young(W_, mt, -12.4 + 1.15 * t)
    return go, cam
@shot("g_over", 2.6, shutter=.25)
def _(L):
    R = lambda t: -9.5 + 4.2 * t; cam = lambda t: (V3(R(t) + 2.6, -2.1, 9.5) + hand(t, .7), V3(R(t) - .5, .1, 6.5), 56.); rv, sn, F, tk = world(L, cam, NEAR); fig(W_, None, 'mid'); youth.guides(W_, x1=14.); mt = rootmat("young", (.42, .27, .16), .15); Y = [None]
    def go(t): tk(t); Y[0] and bpy.data.meshes.remove(Y[0].data); Y[0] = youth.young(W_, mt, R(t) + .6)
    return go, cam
@shot("h_grow", 6.0, fogk=dict(dens=.005))
def _(L):
    cam = move(L, (10.8, -11.6, 8.5), (13.4, -15.8, 9.8), (-5.2, .8, 7.3), (-6.6, 1.6, 8.0), (54, 57), .35); rv, sn, F, tk = world(L, cam, NEAR); fig(W_); GS, bm = youth.guides(W_, x1=14.); bpy.data.meshes.remove(youth.G_.pop().data); GL = GS.L[:]; off = np.random.default_rng(3).uniform(.30, .60, len(GL)); mt = rootmat(); ym = rootmat("young", (.42, .27, .16), .15); S = plan(); O = []; G = youth.G_[:]; sun = bpy.data.objects["sun"]; q0 = sun.rotation_quaternion.copy(); sl = slabs(W_)
    def go(t):
        tk(t); u = min(max((t - .1) / (L - .7), 0), 1); g = .09 + .91 * u ** .9
        while O: bpy.data.meshes.remove(O.pop().data)
        O.append(S.build("bridge", W_, mt, g, lambda x: .28 + 1.35 * x)); O.append(youth.young(W_, ym, min(-13. + 40 * g, 14), thick=1.)); GS.L = [(P, R * min((q - g) / .07, 1), *z) for (P, R, *z), q in zip(GL, off) if q - g > .006]; GS.L and O.append(GS.build('scaf', W_, bm)); [setattr(o, 'hide_render', g > .34 + .30 * i / len(G)) for i, o in enumerate(G)]   # the old bamboo rots away, pole by pole
        sl.location = (0, 0, -.22 * (1 - float(ss(.70, .85, g)))); sl.hide_render = g < .70; a = math.radians(-34 + 68 * ((t / L * 3) % 1 if False else .5 - .5 * math.cos(2 * PI * t / L * 1.5))); sun.rotation_quaternion = Quaternion((0, 0, 1), a) @ q0
    return go, cam
@shot("i_knit", 2.4, fogk=dict(dens=.006))
def _(L):
    cam = move(L, (2.3, -4.1, 7.5), (.9, -3.5, 7.35), (.1, -.6, 6.95), (-.7, -.6, 6.9), 44, .4, lambda u: u); rv, sn, F, tk = world(L, cam, NEAR); fig(W_, None, 'mid'); mt = rootmat(); S = plan(); O = []; slabs(W_)
    def go(t):
        tk(t)
        while O: bpy.data.meshes.remove(O.pop().data)
        O.append(S.build("bridge", W_, mt, .44 + .56 * ez(t / L * .98 + .02), lambda x: .28 + 1.35 * x))
    return go, cam
@shot("j_walk", 3.2, strength=2.2, fogk=dict(dens=.010), sun=(47, 168, 7.6))
def _(L):
    cam = move(L, (11.6, .15, 8.25), (13.6, .15, 8.55), (-8., .25, 7.6), (-8., .25, 7.9), 50, .5); rv, sn, F, tk = world(L, cam); living(W_); moss_plants(); F.file((-8.6, -6.9, -5.6, -4.1, -2.6, -1.1, .6, 2.3, 4.2), .05, 1, 11, .85, .22); return tk, cam
@shot("k_fifty", 3.0, fogk=dict(dens=.006))
def _(L):
    cam = move(L, (6.5, -7.6, 9.9), (3.2, -7.0, 9.6), (-1.2, .2, 7.0), (-3.4, .2, 7.1), 50, .5, lambda u: u); rv, sn, F, tk = world(L, cam, NEAR); living(W_); F.file(np.arange(-14, 10.5, 1.02), -.30, 1, 3, 1., .04, .3); F.file(np.arange(-11, 13.5, 1.12), .34, -1, 8, 1., .04, .3); return tk, cam
@shot("l_under", 3.2, **RAIN_)
def _(L):
    cam = move(L, (7.4, -10.6, 5.0), (5.6, -9.2, 4.9), (-3.4, 1., 6.3), (-4.2, 1., 6.6), 62, 1.4, lambda u: u); rv, sn, F, tk = world(L, cam, NEAR); living(W_); F.file((-9., -5.4, -2.2, 1.6), 0., 1, 4, 1.05, .1, .5, 0.); S = Splash(W_, [(-3.4, -4.6, 3.3, -9, 9, 1.), (4.6, 5.5, 3.4, -9, 9, 1.), (-1, -2, 3.1, -9, 9, .6), (2, 1, 3.1, -9, 9, .6), (-6, 1, 3.2, -9, 9, .8)])
    def go(t): tk(t); S.tick(t)
    return go, cam
@shot("m_age", 2.8, sun=(47, 168, 7.6))
def _(L):
    cam = move(L, (-4.2, -3.3, 8.9), (-7.4, -2.9, 8.7), (-9.4, -.3, 7.5), (-13.4, .1, 8.0), 46, .5, lambda u: u); rv, sn, F, tk = world(L, cam, NEAR); living(W_); moss_plants(300); F.file((-13.5, -11.2, -9.9), .1, 1, 21, .8, .1, .5, 0.); return tk, cam
@shot("n_pull", 5.2)
def _(L):
    def cam(t): u = float(ss(-.12, 1.10, t / L)); u = u * u * .45 + u * .55; return (lerp((8.6, -12., 8.8), (8., -66., 38.), u) + V3(0, 0, 2.6 * math.sin(PI * u)) + hand(t, .5), lerp((-5.4, .5, 7.6), (-5., 9., 6.), u), 56.)
    rv, sn, F, tk = world(L, cam, lambda x, y: (y < 0) & (y > -34) & (rdist(x, y) < 13), fine=(-40, 34), keep=7.); living(W_); moss_plants(); F.file((-12, -9.4, -6.6, -4.9, -2.2, .8, 3.4, 5.2, 8.), .05, 1, 13, 1.1, .15); b = Flock(W_, 16, (-16, 18, 17), -.9, seed=4, spread=9, t0=1.0, speed=9.)
    def go(t): tk(t); b.at(t)
    return go, cam
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voiced_shots.py")).read(), "voiced_shots.py", "exec"))
def key(o, K):
    o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; q0 = K[-1][2]
    for j, p, q in K:
        if q.dot(q0) < 0: q.negate()
        o.location = p; o.rotation_quaternion = q; o.keyframe_insert("location", frame=10 + j); o.keyframe_insert("rotation_quaternion", frame=10 + j)
def main():
    global W_, CUR
    out, which, w, h, spp, step = sys.argv[1], sys.argv[2], *[int(v) for v in sys.argv[3:7]]; th = int(sys.argv[7]) if len(sys.argv) > 7 else 4; os.makedirs(out, exist_ok=True)
    for n in (sorted(SH) if which == "all" else which.split(",")):
        s = CUR = SH[n]; N = round(s["L"] * FPS); fr = [min(int(N * (step - 900) / 100), N - 1)] if step >= 900 else sorted(set(list(range(0, N, step)) + [N - 1])); fr = [f for f in fr if step >= 900 or not os.path.exists(f"{out}/{n}_{f:04d}.jpg")]
        if os.environ.get("RANGE"): r0, r1, r2 = [int(v) for v in os.environ["RANGE"].split(":")]; fr = [f for f in fr if r0 <= f < r1 and f % r2 == 0]
        if not fr: continue
        T0 = time.time(); reset(); [d.clear() for d in (jungle._m, gorge._b, people._p)]; youth.G_.clear(); jungle.FT.clear(); FOG.update(dist=1500., dens=.0022, h=30., col=(.60, .74, .84), low=(.88, .93, .92)); FOG.update(s["fogk"]); W_ = coll("W"); sc = setup_render(w, h, spp, s["expo"], th); cy = sc.cycles; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.max_bounces = 4; cy.transparent_max_bounces = 14; sky(s["rot"], s["st"], *s["sun"]); go, cam = s["f"](s["L"]); co = look_cam((0, 0, 0), (0, 1, 0), 50); co.data.clip_start = .03; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = s["shutter"]; print(n, "built", round(time.time() - T0, 1), flush=True)
        for f in fr:
            t1 = time.time(); K = []
            for j in (-1, 1, 0): c = cam((f + j) / FPS); d = (Vector(c[1]) - Vector(c[0])).normalized(); x = d.cross(V3(0, 0, 1)).normalized(); y = x.cross(d); K.append((j, Vector(c[0]), Matrix((x, y, -d)).transposed().to_quaternion()))
            go(f / FPS); key(co, K); co.data.angle = math.radians(c[2]); sc.frame_set(10); tmp = f"{out}/tmp_{n}{os.getpid()}.jpg"; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, f"{out}/{n}_{f:04d}.jpg"); print(n, f, round(time.time() - t1, 1), flush=True)
if __name__ == "__main__": main()
