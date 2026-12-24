"""The air show ground and the opening formation. usage: show.py <outdir> <keys> [w h spp]"""
from base import *
import time, world, folk, yellow, choreo, smoke
from world import height, inst, Kit, mt, RNG
z = lambda x, y: float(height(x, y))
def ground(C, P):
    """Crowd along a rope line at y ~ -20..-60 looking up the valley (+Y), with stalls, flags and an entrance banner."""
    K = Kit("SHOWG", C); g = np.random.default_rng(6); z0 = z(0, -20)
    for i in range(-16, 17): K["trimR" if i % 2 else "snow"].tube((i * 2.4, -14, z0 - .3), (i * 2.4, -14, z0 + 1.05), .045)
    for i in range(-16, 16): a, b = Vector((i * 2.4, -14, z0 + 1.0)), Vector((i * 2.4 + 2.4, -14, z0 + 1.0)); K["trimY"].path([a.lerp(b, t) - Vector((0, 0, .5 * t * (1 - t))) for t in np.linspace(0, 1, 6)], .018, 5)
    for i in range(13):                                       # tall feather flags
        x = -36 + i * 6; y = -15.5 if i % 2 else -52; c = ("cloth1", "snow", "trimG")[i % 3]; K["dark"].tube((x, y, z0 - .2), (x, y, z0 + 6.2), .05); n = 12; V = []
        for j in range(n + 1): u = j / n; w = 1.15 * (1 - .75 * u ** 3); V += [(x, y, z0 + 1.7 + u * 4.4), (x + w, y + .22 * math.sin(5 * u + i), z0 + 1.6 + u * 4.2)]
        K[c].add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)])
    for i in range(9):                                        # tented stalls
        x = -44 + i * 11; y = -66 + g.uniform(-3, 3); K["wood"].box((x, y + 1.7, z0 + .55), (4.4, .7, 1.1)); c = f"cloth{i % 6}"; ap = (x, y, z0 + 4.4); b = [(x - 2.6, y - 2.2, z0 + 2.7), (x + 2.6, y - 2.2, z0 + 2.7), (x + 2.6, y + 2.2, z0 + 2.7), (x - 2.6, y + 2.2, z0 + 2.7)]; K[c].add([ap, *b], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)])
        for p in b: K["dark"].tube((p[0], p[1], z0 - .2), p, .05)
        for q in range(8): K["lamp"].ball((x - 2.2 + q * .63, y + 2.2, z0 + 2.62), .06, 6, 5)
    K.finish(); n = 0
    for r in range(11):
        for i in range(56):
            if g.random() < .13: continue
            x = -38 + i * 1.36 + g.uniform(-.3, .3); y = -16.6 - r * 1.9 + g.uniform(-.45, .45); kd = ("point", "cheer", "cheer")[int(g.integers(3))]; q = P[kd][int(g.integers(len(P[kd])))]; inst(q, (x, y, z0 + float(z(x, y) - z0)), math.pi + g.uniform(-.4, .4), g.uniform(.72, 1.04) if g.random() < .85 else .62, C); n += 1
    print("crowd", n)
V0 = 46.       # m/s
def lead(t):
    """Formation path: a level run up to the crowd line, then a pull-up into a loop (t=0 at the pull)."""
    R = 36.; y0, z1 = 42., 24.
    if t < 0: return np.array([0., y0 + V0 * t, z1]), 0.
    a = V0 * t / R; return np.array([0., y0 + R * math.sin(a), z1 + R * (1 - math.cos(a))]), a
def member(off):
    """off = (lateral, back, up) in the leader's own frame, so the trio stays rigid through the loop."""
    def f(t):
        p, a = lead(t); fw = np.array([0, math.cos(a), math.sin(a)]); up = np.array([0, -math.sin(a), math.cos(a)]); return p + np.array([1., 0, 0]) * off[0] - fw * off[1] + up * off[2] + np.array([0, 0, z(0, 0)])
    return f
def frame(f, t, roll=0., h=.02):
    p = f(t); v = f(t + h) - f(t - h); v /= np.linalg.norm(v); return p, v
def orient(root, p, fw, up):
    fw = Vector(fw).normalized(); up = Vector(up); up = (up - fw * up.dot(fw)).normalized(); lf = up.cross(fw); m = Matrix((fw, lf, up)).transposed(); root.location = p; root.rotation_mode = 'QUATERNION'; root.rotation_quaternion = m.to_quaternion()
TRIO = (("YELLOW", (0, 0, 0), "white", None), ("Y2", (-10.5, 7.5, 0), "saffron", (1.0, .30, .02, 1)), ("Y3", (10.5, 7.5, 0), "green", (.04, .45, .12, 1)))
def spin_path(t):
    """The stricken plane: helical descent while turning flat about its own axis."""
    w = 2.1; r = 6.5 + .8 * t; return np.array([6 + r * math.cos(w * t), 62 + r * math.sin(w * t), 98 - 8.6 * t - .5 * t * t + z(0, 0)])
if __name__ == "__main__":
    out, keys = sys.argv[1:3]; W, H, N = [int(v) for v in sys.argv[3:6]] if len(sys.argv) > 5 else (450, 800, 24); t0 = time.time(); reset(); C = coll("WORLD"); world.terrain(C); S = coll("SRCS"); src = []
    for q in ("fir_tree_01", "fir_sapling_medium"):
        for o in [o for o in world.load_model(q, S) if o.name.endswith("_LOD1") and max(v.co.z for v in o.data.vertices) > 5]: world.hidden([o]); o.location = (0, 0, 0); src.append(world.holder([o], "T_" + o.name, C))
    world.firs(C, src, 2600); F = coll("FOLK"); P = folk.build(F, dict(cheer=(0, 0, 0, 0, 0), point=(0, 0, 0, 0))); ground(F, P); print("built", time.time() - t0, flush=True)
    mats = {c: smoke.mat(c) for c in smoke.COL}; planes = {}
    for nm, off, c, tint in TRIO: planes[nm] = yellow.build(nm, tintc=tint)[1] if tint else yellow.build()[1]; bpy.data.objects[nm + "_blades"].hide_render = True
    setup_render(W, H, N, .7, cpu=2); sky(0, 1, 36, 172, 5., hdr="kloofendal_48d_partly_cloudy_puresky_8k.hdr"); T = coll("TRAILS")
    for k in keys:
        t1 = time.time(); [bpy.data.objects.remove(o) for o in list(T.objects)]
        if k in "ab":
            t = 1.45 if k == "a" else .72
            for nm, off, c, tint in TRIO: f = member(off); p, v = frame(f, t); a = lead(t)[1]; orient(planes[nm], p, v, (0, -math.sin(a), math.cos(a))); noz = lambda q, f=f: f(q) - frame(f, q)[1] * 4.6 - np.array([0, 0, .3]); smoke.tube("tr_" + nm, noz, t, 7.5, c, T, mats[c], .04, .32, 3.4)
            if k == "a": look_cam((2, -39, z(2, -39) + 2.6), (0, 60, z(0, 0) + 49), 74)
            else: p = planes["YELLOW"].location; look_cam(p + Vector((19, 20, 5)), p + Vector((0, -5, -3)), 72)
        if k == "c":
            t = 5.6; p, v = frame(spin_path, t); th = 5.2 * t; orient(planes["YELLOW"], p, (math.cos(th), math.sin(th), -.42), (.28 * math.cos(th + 1.2), .28 * math.sin(th + 1.2), 1)); smoke.tube("tr_s", lambda q: spin_path(q) + np.array([0, 0, .4]), t, 6.5, "white", T, mats["white"], .035, .35, 3.0)
            for nm, sx in (("Y2", -1), ("Y3", 1)): planes[nm].location = (sx * 75, 330, 190); q0 = (lambda q, sx=sx: np.array([sx * (75 - 40 * (t - q)) if False else sx * (20 + 30 * (q - 2.) * .5 + 10), 120 + 30 * (q - 1.), 90 + 8 * (q - 1.) + z(0, 0)])); pp, vv = frame(q0, t); orient(planes[nm], pp, vv, (sx * .8, 0, .6)); c = "saffron" if sx < 0 else "green"; smoke.tube("tr_" + nm, lambda q: q0(q) - np.array([0, 4.5, 0]), t, 5.5, c, T, mats[c], .05)
            look_cam((0, -36, z(0, -36) + 2.7), (5, 62, z(0, 0) + 41), 66)
        still(f"{out}/s_{k}.png"); print(k, time.time() - t1, flush=True)
