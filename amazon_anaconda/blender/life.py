"""Birds, dust, wind."""
from flora import *
class Flock:
    """Birds that burst off a treetop: body, tail and two-part wings, one mesh for all of them."""
    def __init__(s, C, n, src, heading, col=(.88, .87, .82), size=.55, seed=1, spread=9., speed=11., tip=None, t0=0., up=.42):
        r = np.random.default_rng(seed); s.n = n; s.r = r.random((n, 8)); s.src = np.array(src, float); s.h = heading; s.sp = spread; s.v = speed; s.k = size; s.t0 = t0; s.up = up; k = M(f"bird{seed}", col, .8)
        if tip: a = k.node("Attribute", attribute_name="tip").outputs[2]; k.base(k.mix(a, (*col, 1), (*tip, 1)))
        B0 = [(.42, 0, .02), (.30, .05, .03), (.30, -.05, .03), (.0, .085, .02), (.0, -.085, .02), (-.30, .04, .02), (-.30, -.04, .02), (-.62, .09, .02), (-.62, -.09, .02), (.05, 0, -.09), (.05, 0, .10)]; F0 = [(0, 1, 10), (0, 10, 2), (1, 3, 10), (2, 10, 4), (3, 5, 10), (4, 10, 6), (5, 6, 10), (0, 9, 1), (0, 2, 9), (1, 9, 3), (2, 4, 9), (3, 9, 5), (4, 6, 9), (5, 7, 6), (6, 7, 8), (5, 9, 6)]; W = []
        for g in (0, 1): o = 11 + g * 6; W += [(o, o + 1, o + 2), (o + 1, o + 3, o + 2), (o + 2, o + 3, o + 4), (o + 3, o + 5, o + 4)]
        s.B0 = np.array(B0); nv = 23; F = np.array(F0 + W); s.o = fmesh(f"flock{seed}", np.zeros((n * nv, 3)), np.concatenate([F + i * nv for i in range(n)]), k.m, C, dict(tip=np.tile(np.r_[np.zeros(7), 1, 1, 0, 0, 0, 0, .4, .4, 1, 1, 0, 0, .4, .4, 1, 1], n)), smooth=False); s.o.visible_shadow = True
    def at(s, t):
        V = []; r = s.r
        for i in range(s.n):
            t_ = max(0, t - s.t0 - r[i, 0] * .9); a = s.h + (r[i, 1] - .5) * 1.7; d = np.array([math.cos(a), math.sin(a)]); q = s.v * (t_ - .5 * (1 - math.exp(-t_ / .5))) * (.75 + .5 * r[i, 2]); z = s.up * q * (.7 + .8 * r[i, 3]) * math.exp(-q / 70) + .3 * math.sin(t_ * 2 + r[i, 4] * 6); p = s.src + np.array([(r[i, 5] - .5) * 2 * s.sp, (r[i, 6] - .5) * 2 * s.sp, (r[i, 7] - .5) * 3]) + np.array([d[0] * q, d[1] * q, z]); ph_ = t_ * (17 + 6 * r[i, 4]) * (1 if t_ < 2 else .8) + r[i, 0] * 6; f = (.85 * math.sin(ph_) + .12) if t_ > 0 else -.9; f2 = (.75 * math.sin(ph_ - .9) - .15) if t_ > 0 else -1.4; w = []
            for g in (1, -1): y1 = .07 * g; e = np.array([0, g * math.cos(f), math.sin(f)]) * .40; e2 = np.array([-.10, g * math.cos(f + f2 * .7), math.sin(f + f2 * .7)]) * .52; b = np.array([.0, y1, .04]); w += [b + [.13, 0, 0], b + [-.13, 0, 0], b + e + [.15, 0, 0], b + e + [-.13, 0, 0], b + e + e2 + [.02, 0, 0], b + e + e2 + [-.10, 0, 0]]
            L = np.concatenate([s.B0, np.array(w)]) * s.k * (.85 + .3 * r[i, 2]); ro = np.array([[d[0], -d[1], 0], [d[1], d[0], 0], [0, 0, 1]]); V.append(L @ ro.T + p)
        s.o.data.vertices.foreach_set("co", np.concatenate(V).astype(np.float32).ravel()); s.o.data.update()
class Wind:
    """Rocks every instanced plant of the named scatters a little; the gust travels across them."""
    def __init__(s, amp):
        s.L = []
        for n, a in amp.items():
            o = bpy.data.objects.get(n)
            if o: m = len(o.data.vertices); co = np.empty(m * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ro = np.empty(m * 3, np.float32); o.data.attributes["rot"].data.foreach_get("vector", ro); s.L.append((o, co, ro.reshape(-1, 3), a))
    def at(s, t, wash=None):
        """wash: (x, y, radius, strength) of the propeller blast."""
        for o, co, ro, a in s.L:
            ph_ = co[:, 0] * .11 + co[:, 1] * .07; q = ro.copy(); g = .6 + .4 * np.sin(t * .8 - ph_ * .5); q[:, 0] += a * g * (np.sin(t * 2.1 - ph_ * 2) + .4 * np.sin(t * 5.3 + co[:, 0] * 1.7)); q[:, 1] += a * g * (np.sin(t * 1.7 - ph_ * 2 + 1) + .4 * np.sin(t * 4.7 + co[:, 1] * 1.9))
            if wash: d = np.hypot(co[:, 0] - wash[0], co[:, 1] - wash[1]); w = wash[3] * np.exp(-(d / wash[2]) ** 2); q[:, 0] += w * (.35 + .22 * np.sin(t * 27 + co[:, 0] * 5 + co[:, 1] * 3))
            o.data.attributes["rot"].data.foreach_set("vector", q.ravel()); o.data.update_tag()
class Dust:
    def __init__(s, C, n=26, col=(.80, .78, .74), dens=.07): s.m = puffmat("dust", col, dens); s.c = [card(C, (0, 0, -50), 1, 1, s.m, (0, 1)) for _ in range(n)]; s.r = np.random.default_rng(3).random((n, 4))
    def at(s, t, src, cam, rate=9., life=1.5, size=2.6, drift=(0, -2.5)):
        """src(t) -> list of ground points that throw up dust."""
        n = len(s.c)
        for i, o in enumerate(s.c):
            T_ = n / rate; b = math.floor((t - i / rate) / T_) * T_ + i / rate; a = (t - b) / life; o.hide_render = not (0 < a < 1)
            if a >= 1: continue
            p = src(b); p = p[i % len(p)]; g = size * (.35 + 1.1 * a ** .6) * (.7 + .6 * s.r[i, 0]); o.location = (p[0] + (s.r[i, 1] - .5) * .5 + drift[0] * a * life, p[1] + drift[1] * a * life, .15 + g * .32); o.scale = (g, 1, g * .75); o.color = (1, 1, 1, min(1, a * 8) * (1 - a) ** 1.2); d = Vector(cam) - o.location; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
