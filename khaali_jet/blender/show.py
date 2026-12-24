"""The air show ground and the opening formation. usage: show.py <outdir> <keys> [w h spp]"""
from base import *
import choreo
from world import height, inst, Kit, mt, RNG
z = lambda x, y: float(height(x, y))
def ground_props(C):
    """Rope line, feather flags and tented stalls; the crowd stands between y -16 and -52."""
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
    K.finish()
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
TRIO = (("YELLOW", (0, 0, 0), "white", None), ("Y2", (-10.5, 7.5, 0), "saffron", None), ("Y3", (10.5, 7.5, 0), "green", None))
def spin_path(t):
    """The stricken plane: helical descent while turning flat about its own axis."""
    w = 2.1; r = 6.5 + .8 * t; return np.array([6 + r * math.cos(w * t), 62 + r * math.sin(w * t), 98 - 8.6 * t - .5 * t * t + z(0, 0)])
