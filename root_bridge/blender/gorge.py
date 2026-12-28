"""The gorge in Meghalaya: a boulder-strewn hill river under steep wet forest. The river runs along +y (downstream is -y), the bridge crosses at y = 0. Metres.
The forest, bark and leaf kit is the one from the anaconda film; its river functions are replaced here."""
import os, sys
TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, TOP + "/amazon_anaconda/blender")
import jungle
from jungle import *
RB = TOP + "/root_bridge"
def fog(k):
    """As in the anaconda film, without the dark line at eye level. Aerial perspective plus river mist that lies in the low ground; worked out along the ray, so it costs nothing to sample."""
    m = k.math; d = k.node("CameraData").outputs["View Distance"]; g = k.node("NewGeometry"); z = k.node("SeparateXYZ", {0: g.outputs["Position"]}).outputs[2]; iz = k.node("SeparateXYZ", {0: g.outputs["Incoming"]}).outputs[2]
    far = m('SUBTRACT', 1., m('POWER', math.e, m('DIVIDE', d, -FOG['dist']))); H = FOG['h']; dz = m('MAXIMUM', m('ABSOLUTE', m('MULTIPLY', iz, d)), .5); e0 = m('POWER', math.e, m('DIVIDE', m('MAXIMUM', z, 0.), -H)); zc = m('ADD', z, m('MULTIPLY', iz, d)); e1 = m('POWER', math.e, m('DIVIDE', m('MAXIMUM', zc, 0.), -H))
    col = m('MAXIMUM', m('MULTIPLY', m('DIVIDE', m('MULTIPLY', m('ABSOLUTE', m('SUBTRACT', e0, e1)), H), dz), d), m('MULTIPLY', d, m('POWER', math.e, m('DIVIDE', m('ADD', m('MAXIMUM', z, 0.), m('MAXIMUM', zc, 0.)), -2 * H)))); n = k.noise(.0042, 3, g.outputs["Position"]); col = m('MULTIPLY', col, mapr(k, n, .42, .66, .06, 1.7)); low = m('SUBTRACT', 1., m('POWER', math.e, m('MULTIPLY', col, -FOG['dens'])))
    cam = k.node("LightPath").outputs["Is Camera Ray"]; src = k.out.inputs[0].links[0].from_socket
    for f, c in ((low, FOG['low']), (far, FOG['col'])): mx = k.node("MixShader"); em = k.node("Emission", {"Color": (*c, 1), "Strength": 1.}); k.link(m('MULTIPLY', m('MULTIPLY', f, FOG['maxi']), cam), mx.inputs[0]); k.link(src, mx.inputs[1]); k.link(em.outputs[0], mx.inputs[2]); src = mx.outputs[0]
    k.link(src, k.out.inputs[0]); k.m.cycles.emission_sampling = 'NONE'; return k
jungle.fog = fog
DECK = 6.4                                                                       # height of the walkway above the water
def _c(y): return 26 * np.sin(y / 74. + .25) + 9 * np.sin(y / 31. + 1.2)
X0 = float(_c(0.))
def rx(y): y = np.asarray(y, float); return (_c(y) - X0) * ss(4, 60, np.abs(y))
def hw(y): y = np.asarray(y, float); return 9.2 + 1.6 * np.sin(y / 23. + .6) + .8 * np.sin(y / 9.)
def slope(y): y = np.asarray(y, float); return (rx(y + .5) - rx(y - .5))
def rdist(x, y): return np.abs(x - rx(y)) / np.sqrt(1 + slope(y) ** 2) - hw(y)
def side(x, y): return np.sign(x - rx(y))
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); m = rdist(x, y); s = side(x, y)
    bed = -2.0 * ss(.5, -7, m); bank = 5.6 * ss(-.5, 6.5, m) + 1.0 * ss(6, 11, m)      # rocky bank, then the ledge where the path runs
    n1 = fbm(x, y, .035, 4, 3) - .5; n2 = fbm(x, y, .16, 4, 5) - .5; w = ss(9, 30, m)
    hill = 1.05 * np.maximum(m - 14 - 10 * n1, 0) * (.75 + .5 * fbm(x, y, .012, 3, 8)); hill = 190 * (1 - np.exp(-hill / 190))
    crag = 9 * ss(.50, .62, fbm(x, y * .8, .03, 4, 19)) * ss(16, 34, m)                # rock steps in the slope
    return bed + bank + hill + crag + n1 * 9 * w + n2 * (1.5 * ss(-1, 3, m) * (1 - .75 * np.exp(-(y / 6.) ** 2) * (m > 5) * (m < 13)) + .25)
for k_, f_ in dict(_c=_c, rx=rx, hw=hw, slope=slope, rdist=rdist, side=side, height=height, sdist=lambda x, y: np.full(np.broadcast(x, y).shape, 1e6), beach=lambda y: np.asarray(y, float) * 0., edge=lambda y: np.asarray(y, float) * 0 + 1e6).items(): setattr(jungle, k_, f_)
def gz(x, y): return float(height(np.array([x]), np.array([y]))[0])
def groundmat():
    k = M("gorge", rough=.9); P = k.pos(); m = k.math; at = lambda n: k.node("Attribute", attribute_name=n).outputs[2]
    fl, fr, fn = pbr(k, "leaves_forest_ground", .32, P, .95, .60); rk, rr, rn = pbr(k, "mossy_rock", .22, P, .95, .80); rf, _, rfn = pbr(k, "rock_face_03", .10, P, .6, .62)
    c = k.mix(mapr(k, k.noise(.5, 5, P, .65), .42, .60, 0, .8), fl, (.040, .085, .014, 1)); r2 = k.mix(mapr(k, k.noise(.13, 4, P), .4, .6), rk, rf); r2 = k.mix(mapr(k, k.noise(.42, 6, P, .7), .50, .62, 0, .85), r2, (.050, .100, .016, 1)); c = k.mix(at("rock"), c, r2)
    path = m('MULTIPLY', at("path"), mapr(k, k.noise(1.7, 4, P), .30, .55, .55, 1.)); c = k.mix(path, c, (.17, .105, .058, 1)); wet = at("wet"); c = k.mix(wet, c, k.mix(1., c, (.42, .42, .40, 1), 'MULTIPLY')); c = k.mix(1., c, (1.35, 1.35, 1.35, 1), 'MULTIPLY'); k.base(c); k.link(m('SUBTRACT', .92, m('MULTIPLY', wet, .62)), k.b.inputs["Roughness"])
    mx = k.node("Mix", data_type='VECTOR'); k.link(at("rock"), mx.inputs[0]); k.link(fn, mx.inputs[4]); k.link(rn, mx.inputs[5]); k.bump(k.noise(1.4, 6, P, .65), .6, .16, mx.outputs[1]); return fog(k).m
def land(C, z0=0., near=.22):
    xs = axis(0, 26, 620, near, 14); ys = axis(-4, 42, 900, near, 16); X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = height(X, Y); m = rdist(X, Y); g = np.hypot(np.gradient(Z, xs, axis=0), np.gradient(Z, ys, axis=1))
    rock = np.maximum(ss(8.5, 5., m + 3 * (fbm(X, Y, .3, 3, 6) - .5)), ss(1.5, 2.3, g)); path = np.exp(-((m - 9.2 - .8 * np.sin(Y / 5.)) / 1.0) ** 4) * ss(60, 40, np.abs(Y))
    return fmesh("land", np.stack([X, Y, Z], -1).reshape(-1, 3), grid(xs, ys), groundmat(), C, {q: a.ravel() for q, a in dict(rock=rock, path=path, wet=ss(z0 + 1.3, z0 + .15, Z + .7 * (fbm(X, Y, .5, 3, 7) - .5))).items()})
# ------------------------------------------------------------------ boulders
_b = {}
def boulderlib(C):
    if _b: return _b['L']
    import bmesh
    k = M("boulder", rough=.85); P = k.coord(); m = k.math; T = tint_of(k); g = k.node("NewGeometry"); W = g.outputs["Position"]; nz = k.node("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]; z = k.node("SeparateXYZ", {0: W}).outputs[2]; c, r, n = pbr(k, "mossy_rock", .33, W, .55, .95); c2, _, _ = pbr(k, "rock_face_03", .22, W, .35, .85); c = k.mix(mapr(k, k.noise(.6, 4, W), .4, .6), c, c2); c = k.mix(1., c, k.node("CombineColor", {0: m('ADD', .72, m('MULTIPLY', T, .55)), 1: m('ADD', .72, m('MULTIPLY', T, .50)), 2: m('ADD', .74, m('MULTIPLY', T, .42))}).outputs[0], 'MULTIPLY')
    moss = m('MULTIPLY', mapr(k, m('ADD', nz, m('MULTIPLY', m('SUBTRACT', k.noise(1.6, 6, W, .7), .5), 1.6)), .55, .95), mapr(k, z, .5, 2.0)); c = k.mix(m('MULTIPLY', moss, .92), c, k.mix(k.noise(5., 4, W), (.035, .075, .010, 1), (.105, .170, .022, 1))); wet = mapr(k, m('ADD', z, m('MULTIPLY', k.noise(1.1, 3, W), .5)), 1.05, .35); c = k.mix(wet, c, k.mix(1., c, (.38, .38, .38, 1), 'MULTIPLY')); k.base(c); k.link(m('SUBTRACT', .88, m('MULTIPLY', wet, .66)), k.b.inputs["Roughness"]); k.bump(k.noise(2.4, 7, W, .68), .7, .10, n); mt = fog(k).m; L = []; R = np.random.default_rng(12)
    for i in range(9):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.); V = np.array([v.co for v in bm.verts]); D = R.normal(size=(13, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; lim = R.uniform(.68, .90, 13); U = V.copy()
        for d, l in zip(D, lim): h = U @ d - l; U -= d * (np.maximum(h, 0) * .90)[:, None]
        q = fbm(V[:, 0] * 1.7 + i * 9 + V[:, 2], V[:, 1] * 1.7 - V[:, 2] * 1.3, 1., 5, 70 + i) - .5; U *= (1 + .26 * q)[:, None]; U *= R.uniform(.80, 1.2, 3) * [1, 1, .78]
        for v, u in zip(bm.verts, U): v.co = u
        me = bpy.data.meshes.new(f"bo{i}"); bm.to_mesh(me); bm.free(); me.materials.append(mt); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); o = bpy.data.objects.new(f"bo{i}", me); C.objects.link(o); o.hide_render = True; L.append(o)
    _b['L'] = L; return L
STONES = []                                                                      # (x, y, z, r) of the big ones, for the foam
def boulders(C, seen=None, keep=lambda x, y: np.zeros(len(x), bool)):
    r = np.random.default_rng(21); n = 5200; y = r.uniform(-130, 190, n); sd = r.choice([-1, 1], n); m = np.where(r.random(n) < .72, r.normal(1.6, 2.6, n), r.uniform(-8, 7, n)); x = rx(y) + sd * (hw(y) + m); s = r.lognormal(-.75, .62, n).clip(.16, 2.6); s = np.where(m < -2.5, s * .85, s); ok = ~keep(x, y) & ~((np.abs(y) < 5) & (m > 3.5) & (s > .5)) & ~((m < -3.) & (r.random(n) < .55)); x, y, s = x[ok], y[ok], s[ok]; z = height(x, y) + s * r.uniform(-.05, .30, len(s)); M_ = np.array([(-3.4, -4.6, .25, 1.25), (-1.2, -5.8, .05, .8), (4.6, 5.5, .3, 1.5), (2.7, 6.9, .0, .8), (-5.2, 9., .2, 1.2), (3.6, -12.5, .1, 1.1), (1.9, -13.4, .0, .62), (-4.4, -14.8, .1, 1.0), (.4, 17., .3, 1.7), (-3., 26., .3, 1.5), (4., 30., .2, 1.7), (-1., 42., .3, 2.)]); x, y, z, s = np.r_[x, M_[:, 0] + rx(M_[:, 1])], np.r_[y, M_[:, 1]], np.r_[z, M_[:, 2]], np.r_[s, M_[:, 3]]; big = (s > .5) & (z + s * .7 > 0) & (z - s * .6 < .3) & (rdist(x, y) < 1)
    STONES[:] = np.c_[x, y, z, s][big].tolist(); L = boulderlib(C); return scatter("boulders", np.c_[x, y, z], r.integers(0, 9, len(x)), r.uniform(0, 6.28, len(x)), s, L, C, r.random(len(x)), r.normal(0, .3, (len(x), 2)))
# ------------------------------------------------------------------ the river
class River:
    """state 0: clear green pools; state 1: brown monsoon flood, higher, with standing waves. The surface mesh moves every frame."""
    def __init__(s, C, flood=0., y0=-120, y1=200, d=.20, near=(-22, 26)):
        s.fl = flood; q = [y0]
        while q[-1] < y1: a = max(near[0] - q[-1], q[-1] - near[1], 0); q.append(q[-1] + min(d + a * .02, 2.))
        s.y = np.array(q); s.u = np.linspace(-1, 1, 131); Y, U = np.meshgrid(s.y, s.u, indexing='ij'); s.wd = hw(Y) + 2.5 + 3.2 * flood; s.X = rx(Y) + U * s.wd; s.Y = Y; s.U = U; s.z0 = 2.9 * flood
        s.foam = None; d_ = np.full(s.X.shape, 9.); up = np.zeros(s.X.shape)
        for x, y, z, r in STONES:
            if z + r * .8 < s.z0 - .4: continue
            i0, i1 = np.searchsorted(s.y, [y - 9, y + 5]); a = s.X[i0:i1] - x; b = s.Y[i0:i1] - y; e = np.hypot(a, b) - r * .92; d_[i0:i1] = np.minimum(d_[i0:i1], e); up[i0:i1] = np.maximum(up[i0:i1], np.exp(-(a / (r * .75)) ** 2) * np.exp(-np.maximum(-b - r * .5, 0) / (1.6 + 1.7 * r)) * (b < r * .3))
        s.up = up; s.dd = d_; dep = s.z0 - height(s.X, s.Y); s.at = dict(foam=np.clip(up * (.95 + .0 * U) + .9 * np.exp(-np.maximum(s.dd, 0) / .16), 0, 1), dep=np.clip(dep / 2.2, 0, 1)); s.T = None; s.o = fmesh("river", np.stack([s.X, s.Y, s.X * 0 + s.z0], -1).reshape(-1, 3), grid(np.arange(len(s.y)), np.arange(len(s.u)))[:, ::-1], s.mat(), C, {q: a.ravel() for q, a in s.at.items()}); s.o.visible_shadow = False; s.tick(0.)
    def mat(s):
        f = s.fl; k = M("water", rough=.04, IOR=1.33); m = k.math; P = k.pos(); T = k.node("Value"); s.T = T.outputs[0]; q = k.node("SeparateXYZ", {0: P}).outputs; sp = lerp((1.3, 0, 0), (5.2, 0, 0), f)[0]; mv = k.node("CombineXYZ", {0: q[0], 1: m('ADD', q[1], m('MULTIPLY', s.T, sp)), 2: m('MULTIPLY', s.T, .35 + .5 * f)}).outputs[0]; dep = k.node("Attribute", attribute_name="dep").outputs[2]; fo = k.node("Attribute", attribute_name="foam").outputs[2]
        st = k.node("Mapping", {"Vector": mv, "Scale": (1., .34, 1.)}).outputs[0]; n1 = k.noise(1.6, 8, st, .72); n2 = k.noise(.42, 4, st, .6)
        if f > .5:
            sw = k.node("VectorMath", {0: mv, 1: k.node("VectorMath", {0: k.node("TexNoise", {"Scale": .55, "Detail": 3, "Vector": mv}).outputs[1], 1: (1.7, 1.7, 0)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]; s2 = k.node("Mapping", {"Vector": sw, "Scale": (1.5, .55, 1.)}).outputs[0]; n3 = k.noise(1.5, 9, s2, .76); vein = m('SUBTRACT', 1., m('MULTIPLY', m('ABSOLUTE', m('SUBTRACT', n3, .5)), 7.)); vein = m('MAXIMUM', vein, 0.); c = k.mix(mapr(k, n3, .34, .66), (.085, .046, .020, 1), (.25, .150, .074, 1)); h = m('ADD', m('MULTIPLY', n3, .42), m('MULTIPLY', k.noise(5., 4, st, .6), .10)); w = m('ADD', m('MULTIPLY', m('MULTIPLY', fo, 1.1), mapr(k, n3, .40, .60)), m('MULTIPLY', m('MULTIPLY', vein, vein), mapr(k, n2, .42, .66, .04, .55))); w = m('MINIMUM', w, 1.); w = m('MULTIPLY', w, mapr(k, k.noise(7., 6, st, .8), .38, .56, .30, 1.)); k.base(k.mix(w, c, (.88, .84, .76, 1))); k.link(m('ADD', .06, m('MULTIPLY', w, .6)), k.b.inputs["Roughness"]); k.bump(h, .9, .35); return fog(k).m
        # clear water: the bed shows through in the shallows, jade in the pools
        k.set("Base Color", (.010, .16, .115, 1)); h = m('ADD', m('MULTIPLY', k.noise(1.1, 4, st, .6), .5), m('MULTIPLY', k.noise(4.6, 3, st, .55), .11)); bn = k.bump(h, .55, .10); fl_ = k.node("Fresnel", {"IOR": 1.33, "Normal": bn}); body = k.node("BsdfDiffuse", {"Color": k.mix(dep, (.030, .30, .20, 1), (.006, .115, .088, 1))}); tr = k.node("BsdfTransparent", {"Color": (.42, .93, .72, 1)}); mx = k.node("MixShader"); k.link(mapr(k, dep, .05, 1., .10, .80), mx.inputs[0]); k.link(tr.outputs[0], mx.inputs[1]); k.link(body.outputs[0], mx.inputs[2]); gl = k.node("BsdfGlossy", {"Roughness": .05, "Normal": bn}); m2 = k.node("MixShader"); k.link(fl_.outputs[0], m2.inputs[0]); k.link(mx.outputs[0], m2.inputs[1]); k.link(gl.outputs[0], m2.inputs[2])
        w = m('MULTIPLY', m('MINIMUM', m('MULTIPLY', fo, 1.25), 1.), mapr(k, m('ADD', n1, m('MULTIPLY', fo, .16)), .50, .64)); wh = k.node("BsdfDiffuse", {"Color": (.86, .92, .92, 1)}); m3 = k.node("MixShader"); k.link(w, m3.inputs[0]); k.link(m2.outputs[0], m3.inputs[1]); k.link(wh.outputs[0], m3.inputs[2]); k.link(m3.outputs[0], k.out.inputs[0]); return fog(k).m
    def level(s, t):
        f = s.fl; X, Y = s.X, s.Y; edge_ = 1 - .75 * ss(.75, 1., np.abs(s.U)); y = Y + (5.2 * f + 1.3 * (1 - f)) * t; a = (.62 * f + .035) ; z = a * 1.5 * (fbm(X * .55, y * .22 + 0 * X, 1., 4, 51) - .5) * 2 * edge_
        if f:
            wx = X + 1.3 * (fbm(X, y, .35, 2, 61) - .5) * 2; rid = 0; a_ = 1.; q = .62
            for o_ in range(3): n_ = 1 - np.abs(2 * vnoise(wx * q * 1.15 + 3.1 * o_, (Y + (3.0 + 1.2 * o_) * t) * q * .80, 60 + o_) - 1); rid = rid + a_ * n_ ** 2; a_ *= .36; q *= 2.1
            z = .35 * z + (.44 * (rid - .70) + .25 * np.sin(Y * .8 + 1.5 * np.sin(X * .4) + .9 * t)) * edge_ + .30 * (1 - s.U ** 2); s.foam = np.clip(ss(.98, 1.38, rid) * 1.0 + s.at['foam'], 0, 1)
        return s.z0 + z + s.up * (.30 + .30 * f) * (fbm(X, y * 1.4, 1.3, 3, 53) - .25)
    def tick(s, t):
        s.T.default_value = t; s.Z = s.level(t); s.o.data.vertices.foreach_set("co", np.stack([s.X, s.Y, s.Z], -1).astype(np.float32).ravel()); s.o.data.update()
        if s.foam is not None: s.o.data.attributes['foam'].data.foreach_set('value', s.foam.astype(np.float32).ravel())
    def z(s, x, y): i = int(np.clip(np.searchsorted(s.y, y), 0, len(s.y) - 1)); j = int(np.argmin(np.abs(s.X[i] - x))); return float(s.Z[max(i - 4, 0):i + 5, max(j - 3, 0):j + 4].mean())
# ------------------------------------------------------------------ the whole place
def place(C, cams, flood=0., near=30, mid=95, clear=None, river=True, under_=True, sp=6.4, fine=(-22, 26)):
    seen = Seen(cams, pad=16.); land(C, 2.9 * flood); boulders(C); rv = River(C, flood, near=fine) if river else None
    cl = lambda x, y: (rdist(x, y) < 12.5) & (np.abs(y) < 30) | (rdist(x, y) < 8) | (clear(x, y) if clear else np.zeros(len(x), bool)); S0 = jungle.SPEC[:]; jungle.SPEC[:] = [(H * .62, R * .72, *r_) for H, R, *r_ in S0]
    forest(C, seen, (-330, 330, -330, 620), clear=cl, near_d=near, mid_d=mid, sp=sp, hf=height, far_max=800); jungle.SPEC[:] = S0
    if under_: under(C, seen, (-120, 120, -120, 220), clear=lambda x, y: (rdist(x, y) < 6.2) | ((rdist(x, y) < 11.) & (np.abs(y) < 45)) | (clear(x, y) if clear else np.zeros(len(x), bool)), sp=2.3, hf=height, dmax=170)
    return rv, seen
def fogall(C):
    """the scanned plants get the same mist as everything else."""
    for mt in {m for o in C.objects if o.name.startswith("ph_") for m in o.data.materials if m}:
        if mt.get("fogged"): continue
        mt["fogged"] = 1; k = M.__new__(M); k.m = mt; k.nt = mt.node_tree; k.n = k.nt.nodes; k.out = next(n for n in k.n if n.type == 'OUTPUT_MATERIAL' and n.is_active_output); fog(k)
def overcast(sat=.12, up=1.25):
    """monsoon sky: the same clouds with the blue taken out."""
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'HUE_SAT': n.inputs["Saturation"].default_value = sat; n.inputs["Value"].default_value = up
class Rain:
    """streaks round the camera, falling and slanting with the wind."""
    def __init__(s, C, cam, n=2600, box=(9, 16, 9)):
        r = np.random.default_rng(6); s.c = np.array(cam, float); s.b = np.array(box, float); s.p = r.random((n, 3)); s.l = r.uniform(.28, .5, n); k = M("rain", rough=1.); e = k.node("Emission", {"Color": (.86, .90, .93, 1), "Strength": 1.}); tp = k.node("BsdfTransparent"); mx = k.node("MixShader", {0: .26}); k.link(tp.outputs[0], mx.inputs[1]); k.link(e.outputs[0], mx.inputs[2]); k.link(mx.outputs[0], k.out.inputs[0]); k.m.cycles.emission_sampling = 'NONE'
        s.o = fmesh("rain", np.zeros((n * 4, 3)), np.arange(4 * n).reshape(-1, 4), k.m, C, smooth=False); s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False; s.tick(0.)
    def tick(s, t):
        v = np.array([1.1, -1.4, -9.5]); q = (s.p * s.b * 2 + v * t) % (s.b * 2) - s.b + s.c; d = v / 9.7; f = q - s.c; w = np.cross(f, d); w /= np.linalg.norm(w, axis=1)[:, None] + 1e-6; r = np.linalg.norm(f, axis=1); h = (.0011 + .00038 * r)[:, None]; e = q + d * s.l[:, None]; bad = r < 1.3; q[bad] = e[bad] = s.c + [0, 0, 60]; s.o.data.vertices.foreach_set("co", np.stack([q - w * h, q + w * h, e + w * h, e - w * h], 1).astype(np.float32).ravel()); s.o.data.update()
def edgeplants(C, seen, n=2600, clear=None):
    """Ferns, big leaves and grass between the bank rocks and along the path."""
    import flora
    L = flora.library(C); fogall(C); P_ = [(q, w) for n_, w in (('fern', .34), ('small', .20), ('paddle', .07), ('heart', .08), ('weed', .13), ('grass', .18)) for q in L[n_] for w in [w / len(L[n_])]]; ob = [q for q, w in P_]; W = np.array([w for q, w in P_]); r = np.random.default_rng(17); y = r.uniform(-45, 60, n); m = 2.5 + r.gamma(2.2, 3.0, n); x = rx(y) + r.choice([-1, 1], n) * (hw(y) + m); ok = np.abs(m - 9.2 - .8 * np.sin(y / 5.)) > 1.05
    if clear: ok &= ~clear(x, y)
    P = np.c_[x, y, height(x, y) - .03][ok]; P = P[seen(P, 0, 75)]; k = len(P); print("edge", k, flush=True); scatter("edge", P, r.choice(len(ob), k, p=W / W.sum()), r.uniform(0, 6.28, k), r.uniform(.6, 1.5, k), ob, C, r.random(k), r.normal(0, .12, (k, 2))); return L
