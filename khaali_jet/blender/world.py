"""Fictional Himalayan-style snow valley. +Y is the direction of flight. Air show at y=0, bazaar village at 2600, school village at 4000, landing fields from 4700."""
from base import *
RNG = np.random.default_rng(5)
# ---------------------------------------------------------------- terrain
import functools
@functools.lru_cache(None)
def _grid(seed): return np.random.default_rng(seed).random((256, 256))
def vnoise(x, y, seed):
    g = _grid(seed); xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); fx = x - xi; fy = y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    G_ = lambda a, b: g[a % 256, b % 256]
    return (G_(xi, yi) * (1 - fx) + G_(xi + 1, yi) * fx) * (1 - fy) + (G_(xi, yi + 1) * (1 - fx) + G_(xi + 1, yi + 1) * fx) * fy
def fbm(x, y, sc, octv, seed, ridged=False):
    s = 0; a = 1; t = 0; x = np.asarray(x, float) / sc + 40; y = np.asarray(y, float) / sc + 40
    for o in range(octv):
        n = vnoise(x, y, seed + o); n = (1 - abs(2 * n - 1)) ** 1.6 if ridged else n; s = s + a * n; t += a; a *= .5; x = x * 2.03 + 7; y = y * 2.03 + 3
    return s / t
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
FLAT = [(0, 0, 190, 420), (0, 2740, 90, 330), (0, 4000, 95, 210), (0, 5350, 150, 700)]
def street(y): return 7.5 * np.sin((np.asarray(y, float) - 2500) / 62.) * sm(2500, 2560, y)      # winding bazaar lane
DEM = np.load(A + "dem.npy")
def dem(x, y):
    u = np.clip((np.asarray(x, float) + 8400) / 12, 0, DEM.shape[1] - 1.001); v = np.clip((np.asarray(y, float) + 8400) / 12, 0, DEM.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); a = u - i; b = v - j
    return (DEM[j, i] * (1 - a) + DEM[j, i + 1] * a) * (1 - b) + (DEM[j + 1, i] * (1 - a) + DEM[j + 1, i + 1] * a) * b
def height(x, y):
    """Real Kullu valley relief, a levelled strip where the story happens, terraced lower slopes and fine ridge detail."""
    x = np.asarray(x, float); y = np.asarray(y, float); d = abs(x); w = sm(110, 520, d) + .0
    K = np.maximum(dem(x, y), -8) * w; hi = np.clip(K / 260, 0, 1.6)
    K = K * (1 + .60 * sm(180, 1500, K) + .5 * sm(8500, 15000, y)); K = K + hi * ((fbm(x, y, 330, 6, 31, True) - .45) * 70 + (fbm(x, y, 70, 4, 37, True) - .45) * 13)
    ter = sm(6, 16, K) * (1 - sm(110, 190, K)); st = 3.2; q = K / st; fl = np.floor(q); K = K * (1 - ter) + ter * st * (fl + sm(.70, 1., q - fl))
    f = 0
    for cx, cy, rx, ry in FLAT: f = np.maximum(f, 1 - sm(.8, 1.7, np.hypot((x - cx) / rx, (y - cy) / ry)))
    roll = ((fbm(x, y, 420, 4, 1) - .5) * 12 + (fbm(x, y, 60, 3, 9) - .5) * 1.8) * (1 - hi.clip(0, 1))
    return K * (1 - .0 * f) + roll * (1 - f) + (fbm(x, y, 26, 2, 21) - .5) * .5 * f
def forest(x, y, z):
    """0..1 conifer cover: slopes between the terraces and the tree line, broken by gullies and avalanche paths."""
    m = fbm(x, y, 620, 5, 71) + .35 * (fbm(x, y, 120, 3, 77, True) - .5); return sm(10, 55, z) * (1 - sm(900, 1350, z + 260 * (fbm(x, y, 500, 3, 79) - .5))) * sm(.40, .50, m)
def scatter(name, src, pts, rot, scl, C):
    """Instances src (one object, feet at its origin) on tiny quads: thousands of copies cost one object."""
    pts = np.asarray(pts, float); a = np.asarray(rot, float); s_ = np.asarray(scl, float); n = len(pts)
    if not n: return
    c, d = np.cos(a), np.sin(a); q = np.array([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]); V = np.zeros((n, 4, 3))
    for i, (u, v) in enumerate(q): V[:, i, 0] = pts[:, 0] + s_ * (u * c - v * d); V[:, i, 1] = pts[:, 1] + s_ * (u * d + v * c); V[:, i, 2] = pts[:, 2]
    me = bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1, 3).tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist()); o = bpy.data.objects.new(name, me); C.objects.link(o); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.show_instancer_for_render = False
    k = bpy.data.objects.new(name + "_src", src.data); k.parent = o; k.rotation_mode = 'QUATERNION'; C.objects.link(k); return o
def ground_mat():
    k = M("snow_ground", (.8, .84, .9), .75, 0., Specular_IOR_Level=.3); P = k.pos(); g = k.node("NewGeometry"); nz = k.node("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]; xyz = k.node("SeparateXYZ", {0: P}).outputs
    far = k.tex(TX + "snow_field_aerial_diff.jpg", vec=k.scale(P, .012)).outputs[0]; near = k.tex(TX + "snow_02_diff.jpg", vec=k.scale(P, .22)).outputs[0]
    cd = k.node("CameraData").outputs["View Distance"]; nf = mapr(k, cd, 40, 260); snow = k.mix(nf, k.mix(.42, near, (.86, .89, .94, 1)), k.mix(.72, far, (.84, .88, .95, 1)))
    rk = k.tex(TX + "rock_face_03_diff.jpg", vec=k.scale(P, .010), proj='BOX').outputs[0]; rk = k.mix(1., rk, (.62, .60, .62, 1), 'MULTIPLY')
    n = k.math('MULTIPLY', k.math('SUBTRACT', k.noise(.012, 8, P, .62), .5), .55); slope = mapr(k, k.math('ADD', nz, n), .80, .66)
    # wind-packed snow is not white paint: broad grey-blue drifts, sun crust, and rock dust below the cliffs
    snow = k.mix(mapr(k, k.noise(.006, 6, P, .6), .42, .68, 0, .55), snow, (.60, .66, .76, 1)); rk = k.mix(mapr(k, k.noise(.03, 6, P, .65), .4, .7), rk, k.mix(1., rk, (.42, .38, .36, 1), 'MULTIPLY')); rk = k.mix(.55, rk, k.mix(1., rk, (.80, .88, 1.05, 1), 'MULTIPLY')); slope = mapr(k, k.math('ADD', k.math('ADD', nz, n), mapr(k, xyz[2], 300, 1900, 0, .16)), .74, .60); c = k.mix(slope, snow, rk)
    fo = k.node("Attribute", attribute_name="forest").outputs[2]; vo = k.node("TexVoronoi", {"Vector": P, "Scale": .16}); dv = vo.outputs[0]; tr = k.mix(mapr(k, dv, .15, .75), (.042, .056, .040, 1), (.012, .018, .014, 1)); tr = k.mix(k.math('MULTIPLY', mapr(k, k.noise(.11, 4, P), .50, .68), .50), tr, (.52, .57, .62, 1)); thin = k.math('GREATER_THAN', k.math('ADD', fo, k.math('MULTIPLY', k.math('SUBTRACT', k.noise(.09, 3, P), .5), 1.1)), .55); c = k.mix(k.math('MULTIPLY', thin, mapr(k, cd, 300, 900, .35, 1.)), c, tr)
    # stubble and frozen soil showing through the thin snow of the terraces and paths
    low = mapr(k, xyz[2], 150, 60); st = mapr(k, k.noise(.21, 7, P, .68), .53, .66); c = k.mix(k.math('MULTIPLY', k.math('MULTIPLY', st, low), .55), c, k.mix(k.noise(2.2, 4, P), (.16, .115, .062, 1), (.36, .27, .15, 1)))
    # trodden, muddy lane through the bazaar and the school yard paths
    lane = k.math('MULTIPLY', mapr(k, k.math('ADD', k.math('ABSOLUTE', k.math('SUBTRACT', xyz[0], k.math('MULTIPLY', k.math('SINE', k.math('DIVIDE', k.math('SUBTRACT', xyz[1], 2500.), 62.)), mapr(k, xyz[1], 2500, 2560, 0, 7.5)))), k.math('MULTIPLY', k.noise(.5, 4, P), 3.)), 5.6, 3.6), k.math('MULTIPLY', mapr(k, xyz[1], 2480, 2520), mapr(k, xyz[1], 3010, 2970)))
    dirt = k.mix(mapr(k, k.noise(1.3, 7, P, .68), .40, .58), (.105, .078, .056, 1), (.60, .58, .57, 1)); c = k.mix(k.math('MULTIPLY', lane, .85), c, dirt); k.base(c)
    h = k.math('ADD', k.math('MULTIPLY', k.noise(.35, 5, P, .6), 1.), k.math('MULTIPLY', k.tex(TX + "snow_02_diff.jpg", True, k.scale(P, .22)).outputs[0], .25)); tr_ = k.node('TexVoronoi', {'Vector': k.node('VectorMath', {0: P, 1: k.scale(k.node('TexNoise', {'Vector': P, 'Scale': 1.1}).outputs[1], .35)}, operation='ADD').outputs[0], 'Scale': 2.1}, feature='SMOOTH_F1').outputs[0]; foot = k.math('MULTIPLY', mapr(k, tr_, .12, .42), mapr(k, k.noise(.07, 4, P), .40, .56)); h = k.math('ADD', h, k.math('MULTIPLY', foot, .42)); k.bump(h, .75, .35); k.haze(24000, .88, (.55, .66, .82)); return k.m
def grid(name, x0, x1, y0, y1, step, mat, C, hole=None, lift=0.):
    xs = np.arange(x0, x1 + .1, step); ys = np.arange(y0, y1 + .1, step); X, Y = np.meshgrid(xs, ys); Z = height(X, Y) + lift; nx, ny = len(xs), len(ys)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); cx = X.ravel()[i] + step / 2; cy = Y.ravel()[i] + step / 2
    if hole: i = i[~((cx > hole[0]) & (cx < hole[1]) & (cy > hole[2]) & (cy < hole[3]))]
    me = bpy.data.meshes.new(name); me.vertices.add(nx * ny); me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).ravel()); q = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True] * len(q)); me.materials.append(mat); o = bpy.data.objects.new(name, me); C.objects.link(o); return o
def attr(o):
    n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); a = o.data.attributes.new('forest', 'FLOAT', 'POINT'); a.data.foreach_set('value', forest(co[:, 0], co[:, 1], co[:, 2]).astype(np.float32)); return o
def terrain(C):
    g = ground_mat(); attr(grid("land_near", -480, 480, -720, 6480, 6, g, C)); attr(grid("land_mid", -2400, 2400, -2400, 9600, 16, g, C, (-464, 464, -704, 6464), -.25)); return attr(grid("land_far", -8320, 8320, -8320, 20160, 48, g, C, (-2352, 2352, -2352, 9552), -1.5))

# ---------------------------------------------------------------- materials
MATS = {}
def mt(n):
    if n in MATS: return MATS[n]
    def wood(tex, tint, sc=.55): k = M(n, rough=.8); d = pbr(k, tex, sc); k.base(snowcap(k, k.mix(1., d, (*tint, 1), 'MULTIPLY'), .75, .95)); return k.m
    def plain(c, r=.6, snow=False, **kw):
        k = M(n, c, r, **kw); q = k.mix(k.math('MULTIPLY', k.noise(3, 5, k.coord()), .5), (*c, 1), tuple(v * .55 for v in c) + (1,)); k.base(snowcap(k, q, .7, .9) if snow else q); return k.m
    def snowmat(): k = M(n, (.86, .90, .96), .7, Subsurface_Weight=.0); k.bump(k.noise(1.3, 5, k.coord(), .6), .5, .12); return k.m
    def slate(): k = M(n, rough=.7); d = pbr(k, "roof_slates_02", .45); k.base(snowcap(k, k.mix(1., d, (.75, .78, .85, 1), 'MULTIPLY'), .62, .90, .7, .8)); return k.m
    def tex(t, sc, tint=(1, 1, 1)): k = M(n, rough=.85); d = pbr(k, t, sc); k.base(snowcap(k, k.mix(1., d, (*tint, 1), 'MULTIPLY'), .75, .95)); return k.m
    T = dict(wood=lambda: wood("weathered_brown_planks", (1.05, .80, .62)), dark=lambda: wood("dark_wooden_planks", (.95, .72, .58)), stone=lambda: tex("stacked_stone_wall", .5), snow=snowmat, slate=slate, white=lambda: tex("painted_plaster_wall", .4, (.95, .93, .88)), blue=lambda: tex("painted_plaster_wall", .4, (.28, .52, .74)), green=lambda: tex("painted_plaster_wall", .4, (.30, .56, .42)), pink=lambda: tex("painted_plaster_wall", .4, (.86, .46, .40)), yellow=lambda: tex("painted_plaster_wall", .4, (.92, .70, .30)),
             trimR=lambda: plain((.45, .035, .02)), trimB=lambda: plain((.03, .16, .36)), trimG=lambda: plain((.03, .24, .14)), trimY=lambda: plain((.75, .42, .04)), glass=lambda: M(n, (.03, .045, .06), .08).m, gold=lambda: M(n, (.95, .62, .18), .25, 1.).m, orange=lambda: M(n, (.92, .27, .015), .45, Subsurface_Weight=.0).m, apple=lambda: M(n, (.55, .02, .015), .3).m, leaf=lambda: M(n, (.05, .22, .03), .5).m, rose=lambda: M(n, (.48, .008, .025), .65, Sheen_Weight=.4).m, pinkf=lambda: M(n, (.78, .20, .30), .7, Sheen_Weight=.3).m, ivory=lambda: M(n, (.72, .66, .55), .7, Sheen_Weight=.4).m, drape=lambda: M(n, (.42, .012, .06), .55, Sheen_Weight=.6).m, carpet=lambda: plain((.36, .010, .014), .95), marigold=lambda: M(n, (.95, .42, .01), .8, Sheen_Weight=.3).m, marigold2=lambda: M(n, (.98, .20, .005), .8, Sheen_Weight=.3).m, saffron=lambda: M(n, (.95, .26, .02), .8).m, chilli=lambda: M(n, (.42, .012, .008), .35).m, maize=lambda: M(n, (.80, .45, .05), .5).m, ice=lambda: M(n, (.75, .88, .97), .06, Transmission_Weight=.75, IOR=1.31).m, metal=lambda: plain((.42, .43, .45), .38), clay=lambda: plain((.42, .15, .07), .8), sack=lambda: plain((.42, .31, .18), .95), cutwood=lambda: plain((.62, .42, .24), .8), bark=lambda: plain((.11, .085, .07), .95), dstone=lambda: plain((.20, .19, .185), .9), flame=lambda: flamem(n),
             rope=lambda: M(n, (.05, .04, .035), .8).m, lamp=lambda: lampm(n), stone2=lambda: tex("stone_wall_04", .35, (.80, .76, .72)), hay=lambda: plain((.62, .43, .14), .9))
    for i, c in enumerate(((.62, .03, .03), (.85, .42, .02), (.03, .20, .45), (.05, .33, .15), (.80, .75, .66), (.42, .05, .28))): T[f"cloth{i}"] = (lambda c=c: cloth(n, c))
    MATS[n] = T[n](); return MATS[n]
def lampm(n): k = M(n, (1, .7, .3), .4); k.set("Emission Color", (1, .55, .16, 1)); k.set("Emission Strength", 2.5); return k.m
def flamem(n): k = M(n, (1, .5, .1), .5); k.set('Emission Color', (1, .42, .06, 1)); k.set('Emission Strength', 14.); return k.m
def cloth(n, c): k = M(n, c, .85, Sheen_Weight=.2); s = k.node("SeparateXYZ", {0: k.coord()}); st = k.math('GREATER_THAN', k.math('FRACT', k.math('MULTIPLY', k.math('ADD', s.outputs[0], s.outputs[1]), 1.6)), .82); k.base(k.mix(st, (*c, 1), (.85, .75, .5, 1))); return k.m
class Kit:
    """One batch per material; finish() joins everything into a single multi-material object."""
    def __init__(s, name, C): s.n = name; s.C = C; s.b = {}
    def __getitem__(s, m):
        if m not in s.b: s.b[m] = Batch(f"{s.n}_{m}", mt(m), s.C, True, 35)
        return s.b[m]
    def finish(s):
        o = [b.done() for b in s.b.values()]
        with bpy.context.temp_override(active_object=o[0], selected_editable_objects=o, selected_objects=o, object=o[0]): bpy.ops.object.join()
        o[0].name = s.n; return o[0]
def roof(K, w, l, z, rise, over=.9, axis='y', thick=.14, snow=.24):
    """Gable roof, ridge along y: slate slab, hanging eaves, and a pillow of snow with a soft irregular edge."""
    hw = w / 2 + over; hl = l / 2 + over; a = math.atan2(rise, w / 2); L = hw / math.cos(a)
    for s in (1, -1):
        c = Vector((s * hw / 2, 0, z + rise - math.tan(a) * hw / 2)); R = Matrix.Rotation(s * a, 3, 'Y'); K["slate"].box(c, (L, 2 * hl, thick), R); n = 14; V = []; F = []; m = 8
        for i in range(n + 1):
            for j in range(m + 1):
                u = i / n; v = j / m; wob = .16 * math.sin(i * 1.9 + s) + .10 * math.sin(i * 4.3); xx = v * (hw - .12 + wob * (v > .9)); edge = min(1, 4 * min(v if False else 1, (1 - v) + .10, u + .06, 1 - u + .06)); V.append((s * xx, (u - .5) * (2 * hl - .1), z + rise - math.tan(a) * xx + thick / 2 + snow * edge * (1 + .25 * math.sin(i * 2.7 + j * 1.3))))
        for i in range(n):
            for j in range(m): q = i * (m + 1) + j; F.append((q, q + 1, q + m + 2, q + m + 1))
        base = len(V); rim = [i * (m + 1) + m for i in range(n + 1)]; V += [(V[r][0], V[r][1], V[r][2] - snow * .8) for r in rim]; F += [(rim[i], rim[i + 1], base + i + 1, base + i) for i in range(n)]
        for e in (0, n): r = [e * (m + 1) + j for j in range(m + 1)]; b2 = len(V); V += [(V[q][0], V[q][1], V[q][2] - snow * 1.1) for q in r]; F += [(r[j], r[j + 1], b2 + j + 1, b2 + j) for j in range(m)]
        K["snow"].add(V, F)
    for i in range(int(2 * hl / .9)):       # rafter ends
        for s in (1, -1): K["dark"].box((s * (hw - .30), -hl + .5 + i * .9, z + rise - math.tan(a) * (hw - .3) - .13), (.62, .09, .12), Matrix.Rotation(s * a, 3, 'Y'))
    for e in (1, -1): K["dark"].add([(-w / 2, e * l / 2, z), (w / 2, e * l / 2, z), (0, e * l / 2, z + rise - .05)], [(0, 1, 2)])
def window(K, p, d, w=.8, h=1.0, trim="trimB"):
    """d: outward normal, 'x+','x-','y+','y-'"""
    ax, sg = d[0], 1 if d[1] == '+' else -1
    def bx(m, u, z, o, su, sz, so): c = (p[0] + sg * o, p[1] + u, p[2] + z) if ax == 'x' else (p[0] + u, p[1] + sg * o, p[2] + z); K[m].box(c, (so, su, sz) if ax == 'x' else (su, so, sz))
    bx("glass", 0, 0, .02, w, h, .04)
    for u in (-w / 2, 0, w / 2): bx(trim, u, 0, .05, .07, h + .1, .08)
    for z in (-h / 2, h / 2): bx(trim, 0, z, .05, w + .14, .08, .10)
    bx("snow", 0, -h / 2 + .07, .10, w + .1, .07, .16)
def house(name, C, w=7, l=8, wall="white", trim="trimB", floors=2, shop=False, seed=0):
    g = np.random.default_rng(seed); K = Kit(name, C); K["stone"].box((0, 0, .25), (w + .5, l + .5, .9)); h1 = 2.7; z = .6
    K["stone" if not shop else wall].box((0, 0, z + h1 / 2), (w, l, h1))
    for i in range(3): K["dark"].box((0, 0, z + .5 + i * .9), (w + .10, l + .10, .14))          # timber bond courses
    for sx in (1, -1):
        for sy in (1, -1): K["dark"].box((sx * w / 2, sy * l / 2, z + h1 / 2), (.30, .30, h1))
    if shop:                                    # open front on the -x side
        K["rope"].box((-w / 2 - .02, 0, z + 1.2), (.12, l * .8, 2.2)); K["wood"].box((-w / 2 - .35, 0, z + .32), (.9, l * .8, .75)); m = ("orange", "apple", "cloth1", "leaf", "cloth0")
        for i in range(6):
            y = (i - 2.5) * l * .13; K["wood"].box((-w / 2 - .42, y, z + .76), (.6, l * .115, .14), Matrix.Rotation(-.25, 3, 'Y'))
            for q in range(16): K[m[(i + seed) % 5]].ball((-w / 2 - .42 + g.uniform(-.23, .23), y + g.uniform(-.36, .36) * l * .115, z + .86 + g.uniform(-.02, .06)), .062, 7, 5)
        ck = f"cloth{seed % 6}"; V = []; n = 16
        for i in range(n + 1): y = (i / n - .5) * l * .92; sag = .05 * math.sin(i * 1.3); V += [(-w / 2, y, z + h1 - .1), (-w / 2 - 1.0, y, z + h1 - .5 + sag), (-w / 2 - 1.75, y, z + h1 - .86 + sag * 1.6), (-w / 2 - 1.77, y, z + h1 - 1.08 + sag * 1.6 - .10 * (i % 2))]
        K[ck].add(V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n) for j in range(3)])
        for i in (-1, 1): K["dark"].tube((-w / 2 - 1.7, i * l * .45, 0), (-w / 2 - 1.7, i * l * .45, z + h1 - .85), .05)
        for i in range(4): K["lamp"].ball((-w / 2 - .8, (i - 1.5) * l * .22, z + h1 - .75), .08, 8, 6)
    else:
        K[trim].box((-w / 2 - .03, l * .2, z + 1.0), (.10, 1.1, 2.0)); K["dark"].box((-w / 2 - .05, l * .2, z + 2.07), (.16, 1.4, .16)); window(K, (-w / 2, -l * .22, z + 1.5), 'x-', trim=trim); window(K, (w / 2, 0, z + 1.5), 'x+', trim=trim)
        for i in range(3): K["stone"].box((-w / 2 - .5 - .3 * i, l * .2, .45 - .16 * i), (.5, 1.6, .22))
    for sy in ('y+', 'y-'): window(K, (g.uniform(-1, 1), l / 2 * (1 if sy == 'y+' else -1), z + 1.5), sy, trim=trim)
    top = z + h1
    if floors > 1:
        h2 = 2.5; ov = .35; W, Ln = w + 2 * ov, l + 2 * ov; K["dark"].box((0, 0, top + .1), (W + 2.0, Ln + 2.0, .16)); K["wood" if seed % 3 else wall].box((0, 0, top + .18 + h2 / 2), (W, Ln, h2))
        for d, L_, o in (('x-', Ln, W / 2), ('x+', Ln, W / 2), ('y+', W, Ln / 2), ('y-', W, Ln / 2)):
            sg = 1 if d[1] == '+' else -1; m = max(2, int(L_ / 2.2))
            for i in range(m): u = (i + .5) / m * L_ - L_ / 2; window(K, (sg * o, u, top + 1.55) if d[0] == 'x' else (u, sg * o, top + 1.55), d, .85, 1.05, trim)
            q = o + .92                                                  # balcony rail
            for i in range(int((L_ + 1.9) / .28) + 1): u = -(L_ + 1.84) / 2 + i * .28; c = (sg * q, u) if d[0] == 'x' else (u, sg * q); K[trim].box((*c, top + .60), (.05, .05, .82))
            sz = (.09, L_ + 1.9, .09) if d[0] == 'x' else (L_ + 1.9, .09, .09); c = (sg * q, 0) if d[0] == 'x' else (0, sg * q); K["dark"].box((*c, top + 1.03), sz); K["snow"].box((*c, top + 1.10), tuple(v * 1.05 for v in sz))
            for e in np.linspace(-(L_ + 1.8) / 2, (L_ + 1.8) / 2, 4): c = (sg * q, e) if d[0] == 'x' else (e, sg * q); K["dark"].box((*c, top + .18 + h2 / 2), (.12, .12, h2))
        roof(K, W + 1.0, Ln + 1.0, top + .18 + h2, 1.9 + .25 * (seed % 3), 1.0)
    else: roof(K, w, l, top, 1.9, 1.1)
    if seed % 2 == 0: K["stone"].box((w * .22, l * .25, top + (3.9 if floors > 1 else 1.6)), (.7, .7, 1.7)); K["snow"].box((w * .22, l * .25, top + (4.8 if floors > 1 else 2.5)), (.8, .8, .16))
    import detail; detail.house(K, w, l, floors, shop, seed, trim)
    return K.finish()
def temple(C):
    """Small stone hill temple with a tall curved shikhara, gilt finial, saffron flag and a bell gate."""
    K = Kit("TEMPLE", C); K["stone2"].box((0, 0, .5), (13, 15, 1.2)); K["stone2"].box((0, 0, 1.3), (10.5, 12.5, .6))
    for i in range(5): K["stone2"].box((0, -8.2 - .4 * i, .95 - .22 * i), (4.2, .5, .24)); K["snow"].box((1.6, -8.2 - .4 * i, 1.09 - .22 * i), (.9, .48, .05)); K["snow"].box((-1.6, -8.2 - .4 * i, 1.09 - .22 * i), (.9, .48, .05))
    K["stone2"].box((0, 1.6, 3.6), (6.4, 6.4, 4.2)); K["rope"].box((0, -1.62, 3.0), (1.8, .12, 2.6)); N_ = 26
    for i in range(N_):                              # stacked courses with a central projection: ribbed curvilinear spire
        u = i / N_; r = 3.35 * (1 - u ** 2.1) ** .62 + .55; z = 5.7 + u * 11.2; h = 11.2 / N_
        K["stone2"].box((0, 1.6, z), (2 * r * .82, 2 * r * .82, h * 1.02)); K["stone2"].box((0, 1.6, z), (2 * r, 2 * r * .42, h * .86)); K["stone2"].box((0, 1.6, z), (2 * r * .42, 2 * r, h * .86)); K["stone2"].box((0, 1.6, z), (2 * r * .92, 2 * r * .62, h * .70)); K["stone2"].box((0, 1.6, z), (2 * r * .62, 2 * r * .92, h * .70))
        if i % 5 == 2:
            for sx in (1, -1): K["snow"].box((sx * r * .97, 1.6, z + h * .55), (.22, r * .8, .07)); K["snow"].box((0, 1.6 + sx * r * .97, z + h * .55), (r * .8, .22, .07))
    for i in range(24): t = 2 * math.pi * i / 24; K["stone2"].ball((1.05 * math.cos(t), 1.6 + 1.05 * math.sin(t), 17.35), .26, 8, 6, (1, 1, 1.5))
    K["stone2"].ball((0, 1.6, 17.35), 1.05, 20, 8, (1, 1, .42)); K["snow"].ball((0, 1.6, 17.66), 1.02, 20, 8, (1, 1, .28)); K["gold"].ball((0, 1.6, 18.2), .42, 18, 12); K["gold"].ball((0, 1.6, 18.75), .24, 16, 10); K["gold"].tube((0, 1.6, 18.8), (0, 1.6, 19.7), .09, .01, 12)
    K["dark"].tube((.9, 2.6, 16.6), (.9, 2.6, 21.6), .05); K["cloth1"].add([(.9, 2.6, 21.5), (.9, 2.6, 20.2), (1.7, 3.0, 20.95), (2.9, 3.3, 20.8)], [(0, 1, 2), (0, 2, 3)])
    for sx in (1, -1):
        for y in (-5.6, -2.6): K["dark"].box((sx * 2.6, y, 3.2), (.42, .42, 3.6)); K["trimR"].box((sx * 2.6, y, 4.7), (.62, .62, .3)); K["trimY"].box((sx * 2.6, y, 1.9), (.56, .56, .3))
    import detail; detail.temple(K); K["dark"].box((0, -4.1, 5.0), (6.6, 4.4, .3)); T = Kit("_tr", C); roof(T, 5.6, 4.6, 5.1, 1.5, .7); q = T.finish(); q.data.transform(Matrix.Translation((0, -4.3, 0))); o = K.finish()
    with bpy.context.temp_override(active_object=o, selected_editable_objects=[o, q], selected_objects=[o, q], object=o): bpy.ops.object.join()
    return o
def temple_bell(C):
    r = empty("BELL", C); b = Batch("bell_m", mt("gold"), C, True, 40); P = [(.02, 0), (.10, -.03), (.16, -.14), (.18, -.30), (.24, -.46), (.30, -.52)]
    n = 28; V = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for q, z in P for i in range(n)]; b.add(V, ring_faces(len(P), n)); b.ball((0, 0, -.50), .06); b.tube((0, 0, 0), (0, 0, .5), .012); b.done().parent = r; return r
def school(C):
    K = Kit("SCHOOL", C); K["stone"].box((0, 0, .3), (9.5, 34, 1.0))
    K["yellow"].box((0, 0, 2.5), (8, 32, 3.6)); K["trimR"].box((-4.02, 0, 1.3), (.06, 32, .9))
    for i in range(8):
        y = -14 + 4 * i
        if i % 3 == 1: K["trimB"].box((-4.05, y, 1.95), (.12, 1.2, 2.3))
        else: window(K, (-4.0, y, 2.7), 'x-', 1.5, 1.3, "trimB")
        K["dark"].box((-6.2, y - 2, 2.2), (.2, .2, 3.4))
    K["stone"].box((-5.2, 0, .3), (2.6, 34, .9)); roof(K, 11, 32.5, 4.2, 2.5, 1.0); import detail; detail.school(K, C); return K.finish()
def cart(C, name="CART", fruit="orange", seed=0):
    g = np.random.default_rng(seed); K = Kit(name, C); K["wood"].box((0, 0, .85), (1.15, 2.1, .08))
    for s in (1, -1): K["wood"].box((s * .57, 0, .97), (.05, 2.1, .2)); K["wood"].box((0, s * 1.05, .97), (1.15, .05, .2)); K["dark"].path([(s * .45, -1.0, .85), (s * .45, -1.7, .95)], .03)
    for s in (1, -1):
        for y in (.6, -.6):
            K["rope"].wheel((0, 0, 0), .001, .001, 4); c = Vector((s * .62, y, .36)); n = 22
            for i in range(n): a = 2 * math.pi * i / n; b = 2 * math.pi * (i + 1) / n; K["rope"].tube(c + Vector((0, .34 * math.cos(a), .34 * math.sin(a))), c + Vector((0, .34 * math.cos(b), .34 * math.sin(b))), .028, n=6)
            for i in range(8): a = 2 * math.pi * i / 8; K["dark"].tube(c, c + Vector((0, .33 * math.cos(a), .33 * math.sin(a))), .012, n=5)
    for i in range(230): x, y = g.uniform(-.46, .46), g.uniform(-.92, .92); K[fruit].ball((x, y, .93 + .32 * max(0, 1 - (x / .5) ** 2) * max(0, 1 - (y / 1.0) ** 2) + g.uniform(-.02, .03)), .055, 8, 6)
    for x in (-.52, .52):
        for y in (-1, 1): K["dark"].tube((x, y, .9), (x, y, 2.15), .025)
    ck = f"cloth{seed % 6}"; V = [(x * .75, y * 1.25, 2.15 + .35 * (1 - abs(x)) - .05 * abs(y)) for x in (-1, 0, 1) for y in (-1, 0, 1)]; K[ck].add(V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(2) for j in range(2)]); K["snow"].add([(x * .7, y * 1.2, z + .05 + .03 * (1 - abs(x))) for (x, y), z in zip([(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)], [v[2] for v in V])], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(2) for j in range(2)]); return K.finish()

# ---------------------------------------------------------------- trees and scattering
def load_model(name, C, snow=True):
    with bpy.data.libraries.load(A + f"models/{name}/{name}.blend") as (a, b): b.objects = list(a.objects)
    obs = [o for o in b.objects if o and o.type == 'MESH']      # left unlinked: only instanced copies may appear
    for m in {s.material for o in obs for s in o.material_slots if s.material}:
        if not snow or not m.use_nodes: continue
        nt = m.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bs: continue
        k = M.__new__(M); k.m = m; k.nt = nt; k.n = nt.nodes; k.b = bs; i = bs.inputs["Base Color"]; src = i.links[0].from_socket if i.links else None
        if src: k.link(snowcap(k, src, .35, .85, .8, .85), i)
    return obs
def holder(objs, name, C):
    c = bpy.data.collections.new(name); [c.objects.link(o) for o in objs]; return c
def inst(c, loc, rot=0., sc=1., C=None, tilt=(0, 0)):
    e = bpy.data.objects.new("i_" + c.name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = loc; e.rotation_euler = (tilt[0], tilt[1], rot); e.scale = (sc,) * 3; C.objects.link(e); return e
def firs(C, src, n=15000):
    g = np.random.default_rng(12); m = 160000; x = g.uniform(-1500, 1500, m); y = g.uniform(-900, 7600, m); near = np.exp(-abs(x) / 700); z = height(x, y); f = forest(x, y, z); lone = (fbm(x, y, 90, 2, 91) > .66) * .05 * (abs(x) > 60)
    ok = g.random(m) < np.maximum(f, lone) * (.25 + .75 * near)
    for a, b, r, q in FLAT: ok &= np.hypot((x - a) / r, (y - b) / q) > 1.02
    i = np.flatnonzero(ok)[:n]; w = g.integers(0, len(src), len(i)); print("trees", len(i))
    for j, c in enumerate(src): o = c.objects[0]; q = i[w == j]; scatter(f"FIR{j}", o, np.stack([x[q], y[q], z[q] - .35], 1), g.uniform(0, 6.28, len(q)), g.uniform(.65, 1.45, len(q)), C)
def hidden(objs): 
    for o in objs:
        for c in list(o.users_collection): c.objects.unlink(o)
    return objs
def village(C):
    """Returns nothing; fills the bazaar village (y 2500-3000) and the school village (y 3850-4150)."""
    import detail; T = coll("TMP", C); hs = []; sh = []
    W = [("white", "trimB"), ("blue", "trimR"), ("pink", "trimG"), ("yellow", "trimB"), ("green", "trimR"), ("white", "trimR")]
    for i, (a, b) in enumerate(W): hs.append(holder(hidden([house(f"H{i}", T, 6.5 + .5 * (i % 3), 7.5 + .7 * (i % 2), a, b, 2 if i != 4 else 1, False, i)]), f"HC{i}", C)); sh.append(holder(hidden([house(f"S{i}", T, 6.0, 6.8 + .5 * (i % 2), a, b, 2, True, i), detail.shop_sign(T, 6.0, 6.8 + .5 * (i % 2), i)]), f"SC{i}", C))
    g = np.random.default_rng(3); z = lambda x, y: float(height(x, y))
    for sd in (1, -1):                               # bazaar street
        y = 2515
        while y < 2985:
            if sd > 0 and 2860 < y < 2895: y = 2896
            i = int(g.integers(6)); q = sh[i] if g.random() < .85 else hs[i]; x = sd * (8.0 + g.uniform(-.3, 1.3)) + float(street(y)); an = -math.atan(float(street(y + 2) - street(y - 2)) / 4); inst(q, (x, y, z(x, y) - .25), (0 if sd > 0 else math.pi) + an, g.uniform(.94, 1.06), C); y += g.uniform(10.2, 12.6)
    for cy, n, rx, ry in ((2740, 190, 92, 300), (4000, 90, 98, 190)):       # houses on the slopes behind
        P = []; t = 0
        while len(P) < n and t < 9000:
            t += 1; x = g.uniform(-rx, rx) * 1.15; y = cy + g.uniform(-ry, ry)
            if abs(x - (float(street(y)) if cy < 3000 else 0)) < (21 if cy < 3000 else 34) or any((x - a) ** 2 + (y - b) ** 2 < 150 for a, b in P): continue
            if cy > 3000 and -10 < x < 70 and abs(y - 4000) < 45: continue
            if cy < 3000 and 8 < x < 40 and 2855 < y < 2905: continue
            P.append((x, y)); inst(hs[int(g.integers(6))], (x, y, z(x, y) - .35), (0 if x > 0 else math.pi) + g.uniform(-.35, .35), g.uniform(.9, 1.08), C)
    tm = temple(T); hidden([tm]); C.objects.link(tm); tm.location = (22, 2878, z(22, 2878) - .1); tm.rotation_euler.z = -math.pi / 2; s = school(T); hidden([s]); C.objects.link(s); s.location = (40, 4000, z(40, 4000) - .2)
    for q in detail.school_boards(C): q.location = s.location
    detail.field_props(C, Kit, z, street)
    cs = [holder(hidden([cart(T, f"CT{i}", f, i)]), f"CC{i}", C) for i, f in enumerate(("orange", "apple", "leaf", "orange"))]
    for i in range(26): sd = 1 if i % 2 else -1; x = sd * g.uniform(3.2, 4.0); y = 2525 + i * 18 + g.uniform(-4, 4); x += float(street(y)); inst(cs[i % 4], (x, y, z(x, y) - .02), g.uniform(-.3, .3) + (math.pi if i % 3 else 0), 1, C)
    bunting(C, z)
def bunting(C, z):
    g = np.random.default_rng(8); K = Kit("BUNT", C)
    for y in range(2530, 2990, 13):
        c0 = float(street(y)); a = Vector((c0 - 5.6, y, 5.3)); b = Vector((c0 + 5.6, y + g.uniform(-5, 5), 5.3)); P = [a.lerp(b, t) - Vector((0, 0, 1.0 * 4 * t * (1 - t) - z(0, y))) for t in np.linspace(0, 1, 21)]; K["rope"].path(P, .012, 4)
        for i, (p, q) in enumerate(zip(P, P[1:])): d = q - p; K[f"cloth{(i + y) % 6}"].add([p, q, p + d / 2 + Vector((.02, .07 * math.sin(i), -.48))], [(0, 1, 2)])
    K.finish()
def build(trees=True):
    import time; t = time.time(); C = coll("WORLD"); terrain(C); print("terrain", time.time() - t, flush=True); village(C); print("village", time.time() - t, flush=True)
    if trees:
        S = coll("SRCS"); f = load_model("fir_tree_01", S); f2 = load_model("fir_sapling_medium", S); src = []
        for o in [o for o in f + f2 if o.name in ('fir_tree_01_a_LOD1', 'fir_tree_01_b_LOD1', 'fir_tree_01_c_LOD1', 'fir_sapling_medium_a_LOD1', 'fir_sapling_medium_b_LOD1')]:
            hidden([o]); o.location = (0, 0, 0); o.hide_render = False; src.append(holder([o], 'T_' + o.name, C))
        firs(C, src)
    return C
if __name__ == "__main__":
    import time; t0 = time.time(); out, which = sys.argv[1:3]; reset(); build(which != "n"); print("built", time.time() - t0); setup_render(450, 800, 16, .75); sky(0, 1, 33, 203, 5.0, hdr="kloofendal_48d_partly_cloudy_puresky_1k.hdr")
    z = lambda x, y: float(height(x, y))
    V = dict(a=((0, 2540, z(0, 2540) + 2.0), (0, 2640, z(0, 2640) + 6), 60), b=((-70, 2420, z(-70, 2420) + 45), (0, 2700, 0), 50), c=((-6, 2852, z(-6, 2852) + 2.2), (20, 2879, 11), 62), d=((18, 3978, z(18, 3978) + 1.7), (36, 4002, z(36, 4002) + 2.2), 62), e=((-7, 4838, z(-7, 4838) + 1.6), (6, 4930, z(5, 4905) + 5), 60), g=((0, -60, z(0, -60) + 3), (0, 900, 150), 62), h=((-90, 1500, 150), (20, 3200, 60), 52))
    for n in which if which != "all" else V:
        if n in V: t = time.time(); look_cam(*V[n]); still(f"{out}/w_{n}.png"); print(n, time.time() - t)
