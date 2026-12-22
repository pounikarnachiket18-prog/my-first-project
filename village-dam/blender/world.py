import bpy, os, numpy as np, math
from mathutils import Vector, Matrix, Euler
from scipy.ndimage import map_coordinates, median_filter, grey_dilation, gaussian_filter1d
from common import *
from mesh import *
from materials import build_materials, M
import props
from fisher import Fisher
FLOW = os.environ['DAM_FLOW']
SX0, SY0, SDX = -15., -36., .2
R = np.random.RandomState

def spaced(a, b, d0, lo, hi, g=1.035, dmax=4.):
    """coordinates dense (d0) on [lo,hi], growing geometrically out to a and b"""
    mid = list(np.arange(lo, hi + 1e-6, d0)); u = []; x = hi; d = d0
    while x < b: d = min(d * g, dmax); x += d; u.append(x)
    l = []; x = lo; d = d0
    while x > a: d = min(d * g, dmax); x -= d; l.append(x)
    return np.array(l[::-1] + mid + u)

def import_rocks():
    names = ['boulder_01', 'namaqualand_boulder_02', 'namaqualand_boulder_03', 'namaqualand_boulder_04', 'namaqualand_boulder_05', 'namaqualand_boulder_06', 'rock_07', 'rock_09', 'stone_01', 'moon_rock_01']
    out = {}
    for n in names:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/mod/{n}/{n}.gltf'); new = [o for o in bpy.data.objects if o not in before]
        ms = [o for o in new if o.type == 'MESH']; o = ms[0]; me = o.data.copy(); W = o.matrix_world.copy()
        for q in new: bpy.data.objects.remove(q)
        me.transform(W); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        lo, hi = co.min(0), co.max(0); co = (co - (lo + hi) / 2) / ((hi - lo) / 2); me.vertices.foreach_set('co', co.ravel()); me.update()
        out[n] = me
    return out

def rock_mat(me, name, tint, val, moss=.0):
    """weathered Deccan basalt, box-projected (no UVs/tangents: those are re-uploaded every frame)"""
    s = Sh(name); p = s.pos(); o = s.n('ShaderNodeObjectInfo').outputs['Random']
    raw = s.img('worn_rock_natural_01', s.scale(p, .42), box=True); l = s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0]
    base = s.mix(o, tuple(np.array((.62, .57, .52)) * np.array(tint) * val), tuple(np.array((1.35, 1.16, .92)) * np.array(tint) * val))
    n = s.noise(p, 1.6, 2, .65); c = s.mix(1., s.n('ShaderNodeCombineColor', {0: l, 1: l, 2: l}).outputs[0], base, 'MULTIPLY'); c = s.mix(s.math('MULTIPLY', s.smooth(n, .5, .68), .6), c, (.075, .066, .058))
    if moss:
        nz = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
        c = s.mix(s.math('MULTIPLY', s.smooth(s.math('ADD', nz, s.math('MULTIPLY', n, 1.1)), 1.42 - moss * .4, 1.66 - moss * .3), .85), c, (.095, .165, .024))
    return s.out(s.bsdf(c, .85, nrm=s.bump(l, .9, .07), spec=.3), simple=(.16, .15, .12))

def river_boulder(i):
    """water-worn boulder: icosphere squashed by random facets, then noise at three scales"""
    import bmesh
    r = R(100 + i); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.); V = np.array([v.co[:] for v in bm.verts]); me = bpy.data.meshes.new(f'rb{i}'); bm.to_mesh(me); bm.free()
    D = V.copy(); rad = np.ones(len(V))
    for k in range(13):
        n = r.normal(size=3); n[2] *= .7; n /= np.linalg.norm(n); h = r.uniform(.74, .95); c = D @ n; q = np.where(c > .02, h / np.maximum(c, .02), 9.); rad = -np.log(np.exp(-rad * 16) + np.exp(-q * 16)) / 16
    from mathutils import noise as mn
    o = Vector(r.uniform(-50, 50, 3)); f = np.array([mn.fractal(Vector(v) * 1.5 + o, 1., 2., 3) for v in D]); g = np.array([mn.fractal(Vector(v) * 6 + o, .9, 2.1, 4) for v in D]); rad += .055 * f + .016 * g
    P = D * rad[:, None]; P = P / np.abs(P).max(0); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update()
    tn = [(1.02, .88, .72), (1.18, 1.0, .74), (.92, .78, .68), (.86, .82, .78), (1.08, .84, .62), (.98, .93, .84)][i]
    s = Sh(f'rbm{i}'); p = s.objco(); a = s.img('worn_rock_natural_01', s.scale(p, .62), box=True); b = s.img('lichen_rock', s.scale(p, .5), box=True); n1 = s.noise(p, 1.3, 3, .62); n2 = s.noise(p, 7., 3, .7)
    c = s.tint(a, tn, .85); c = s.hsv(c, .5, 1.12, .92); c = s.mix(s.math('MULTIPLY', s.smooth(n1, .50, .66), .55), c, s.tint(b, (1.5, 1.35, 1.2), .85)); c = s.mix(s.math('MULTIPLY', s.smooth(n2, .56, .72), .5), c, (.10, .078, .06)); c = s.mix(s.math('MULTIPLY', s.smooth(n2, .44, .30), .30), c, (.46, .38, .29))
    z = s.n('ShaderNodeSeparateXYZ', {0: s.pos()}).outputs[2]; wet = s.math('MULTIPLY', s.smooth(z, 1.75, 1.2), .55); c = s.mix(wet, c, (.045, .036, .028))
    h = s.math('MULTIPLY', n2, 1.3); me.materials.clear(); me.materials.append(s.out(s.bsdf(c, .72, nrm=s.bump(h, .75, .06), spec=.35), simple=(.3, .25, .19)))
    ob = bpy.data.objects.new(f'hero{i}', me); bpy.context.scene.collection.objects.link(ob); ob.location = (0, 0, -500); return ob

def setp(o, k, v):
    """assign only when changed, so unchanged objects are not re-synced"""
    c = getattr(o, k)
    if isinstance(v, (bool, int, float)):
        if c != v: setattr(o, k, v)
    elif max(abs(a - b) for a, b in zip(c, v)) > 1e-6: setattr(o, k, v)

class World:
    def __init__(w, cut=None, village=True, t0=0., t1=65.):
        w.dscale = .5 if 11 < t0 < 15 else .8; w.cut = cut; w.t0, w.t1 = t0, t1
        bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene
        build_materials(); w.r = R(11)
        w.eta = np.load(FLOW + '/eta.npy', mmap_mode='r'); w.foam = np.load(FLOW + '/foam.npy', mmap_mode='r'); w.uv = np.load(FLOW + '/uv.npy', mmap_mode='r')
        w.lights_env(); w.terrain(); w.rocks(); w.water(); w.dam(); w.channel(); w.machine(); w.life()
        w.village = village
        if village: w.build_village()
        w.vegetation(); w.drops_init()
        if cut is not None: w.section()
        w.split_bvh()

    def split_bvh(w):
        for o in list(w.sc.objects):
            if o.type != 'MESH' or o in (w.wat, w.dr, w.jet) or o.name.startswith(('chw', 'sec', 'pw', 'crack', 'cloth')) or len(o.modifiers) or len(o.data.polygons) < 1500: continue
            c = bpy.data.objects.new('dup', o.data); c.location = (0, 0, -3000); w.sc.collection.objects.link(c)

    # ------------------------------------------------------------ light
    def lights_env(w):
        wd = bpy.data.worlds.new('W'); w.sc.world = wd; wd.use_nodes = True; t = wd.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
        tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(205)); L(tc.outputs['Generated'], mp.inputs[0])
        im = N('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(A + '/hdr/kloofendal_48d_partly_cloudy_puresky.exr'); L(mp.outputs[0], im.inputs[0])
        cl = N('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs[0].default_value = 1; L(im.outputs[0], cl.inputs[6]); cl.inputs[7].default_value = (1.35, 1.35, 1.35, 1)
        bw = N('ShaderNodeRGBToBW'); L(cl.outputs[2], bw.inputs[0])
        sx = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sx.inputs[0]); r = N('ShaderNodeValToRGB'); L(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements
        e[0].position = .0; e[0].color = (1.0, .36, .12, 1); e[1].position = .62; e[1].color = (.030, .055, .16, 1)
        for q, c in ((.10, (.95, .40, .20, 1)), (.21, (.52, .27, .32, 1)), (.36, (.14, .14, .30, 1))): e.new(q).color = c
        dk = N('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs[0].default_value = .55; L(r.outputs[0], dk.inputs[6]); 
        cm = N('ShaderNodeMath'); cm.operation = 'MULTIPLY'; cm.inputs[1].default_value = 2.1; L(bw.outputs[0], cm.inputs[0]); cc = N('ShaderNodeCombineColor'); [L(cm.outputs[0], cc.inputs[i]) for i in range(3)]; L(cc.outputs[0], dk.inputs[7])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(cl.outputs[2], mx.inputs[6]); L(dk.outputs[2], mx.inputs[7]); w.wmix = mx
        bg = N('ShaderNodeBackground'); L(mx.outputs[2], bg.inputs[0]); w.bg = bg
        amb = N('ShaderNodeBackground'); w.amb = amb
        lp = N('ShaderNodeLightPath'); a = N('ShaderNodeMath'); a.operation = 'MAXIMUM'; L(lp.outputs['Is Camera Ray'], a.inputs[0]); L(lp.outputs['Is Glossy Ray'], a.inputs[1])
        a2 = N('ShaderNodeMath'); a2.operation = 'MAXIMUM'; L(a.outputs[0], a2.inputs[0]); L(lp.outputs['Is Transmission Ray'], a2.inputs[1])
        ms = N('ShaderNodeMixShader'); L(a2.outputs[0], ms.inputs[0]); L(amb.outputs[0], ms.inputs[1]); L(bg.outputs[0], ms.inputs[2]); o = N('ShaderNodeOutputWorld'); L(ms.outputs[0], o.inputs[0])
        wd.cycles.sampling_method = 'NONE'
        s = bpy.data.lights.new('sun', 'SUN'); s.angle = math.radians(1.2); w.sun = bpy.data.objects.new('sun', s); w.sc.collection.objects.link(w.sun)

    # ---------------------------------------------------------- terrain
    def terrain(w):
        cx = w.cut
        xs = spaced(-250, 250, .22, -14, 14, 1.04, 3.4); ys = spaced(-190, 440, .22, -22, 10, 1.03, 3.0)
        if cx is not None: xs = np.append(xs[xs < cx - .05], cx)
        X, Y = np.meshgrid(xs, ys); w.tz0 = terrain(X, Y, 0.).ravel(); w.tz1 = terrain(X, Y, 1.).ravel(); d = rdist(X, Y); z = w.tz1.reshape(X.shape)
        gy, gx = np.gradient(z, ys, xs); sl = np.hypot(gx, gy)
        zb = zbed(Y); wl = zb + 1.1
        bed = ss(1.35, .55, z - wl) * ss(4.5, 1.5, d); s = ss(14, 26, -Y)
        dam = ss(9.5, 7.5, np.abs(Y + 2)) * ss(13, 11.5, np.abs(X))
        rock = np.clip(ss(.85, 1.7, sl) + .35 * (1 - s) * ss(0, 3, d) * ss(16, 8, d), 0, 1)
        # laterite village lanes along both banks + cross lanes
        path = np.zeros_like(X)
        for q, wdt in ((6.6, 1.15), (20.6, 1.1)): path = np.maximum(path, ss(wdt + .5, wdt - .35, np.abs(d - q - .7 * np.sin(Y / 9))) * ss(-24, -28, Y))
        for y0 in (-52, -78, -104): path = np.maximum(path, ss(1.5, .7, np.abs(Y - y0 - 1.0 * np.sin(X / 7))) * ss(3.2, 4.2, d) * ss(23, 21, d))
        far = np.clip(ss(16, 30, d) * ss(26, 14, -Y) + ss(44, 58, d) * s, 0, 1); lat = np.clip(ss(.35, .9, sl) * .9 + .30, 0, 1) * (1 - far * .8); wet = ss(.45, .05, z - wl) * ss(5, 2, d)
        # vertex-baked variation: grass hue patches, strata + moss on basalt, forest floor
        q = lambda f, o, sd: np.clip(.5 + .5 * fbm(X * f, Y * f, o, sd), 0, 1)[..., None]
        C = lambda *c: np.array(c)
        far2 = np.clip(ss(70, 170, np.hypot(X, Y)), 0, 1); n1, n0, n3 = q(.35, 4, 201), q(.05, 3, 202), q(.9, 3, 203)
        g = lerp(C(.052, .135, .016), C(.135, .235, .028), n1); g = lerp(g, C(.036, .110, .018), ss(.45, .62, n0)); g = lerp(g, C(.20, .26, .042), ss(.52, .72, n3) * .5)
        g = lerp(g, lerp(C(.010, .038, .007), C(.10, .185, .028), ss(.3, .7, q(.28, 5, 204))), far[..., None])
        sb = np.clip(.5 + .5 * fbm(X * .03 + z * .02, z * .55 + Y * .01, 4, 205), 0, 1)[..., None]
        rc = lerp(C(1.12, 1.08, 1.05), C(.42, .37, .34), ss(.42, .62, sb) * .75); rc = lerp(rc, C(.55, 1.05, .22), ss(.50, .66, n1) * .7 * ss(2.2, 1.0, sl)[..., None])
        rc = lerp(rc, C(.30, .72, .14), (ss(.44, .58, n1) * .8 * far2[..., None])); rockv = np.clip(rock + .5 * (n1[..., 0] - .5), 0, 1); latv = np.clip(lat * ss(.40, .60, n1[..., 0] + .25 * (n3[..., 0] - .5)), 0, 1)
        F = grid_faces(len(ys), len(xs)); far = np.clip(ss(70, 170, np.hypot(X, Y)), 0, 1)
        w.ter = raw_mesh('terrain', np.stack([X.ravel(), Y.ravel(), w.tz0], 1), F, M['terrain'], True, {
            'mask': (np.stack([bed.ravel(), rockv.ravel(), path.ravel()], 1), 'FLOAT_COLOR'), 'aux': (np.stack([far.ravel(), latv.ravel(), wet.ravel()], 1), 'FLOAT_COLOR'), 'gcol': (g.reshape(-1, 3), 'FLOAT_COLOR'), 'rcol': (rc.reshape(-1, 3), 'FLOAT_COLOR')})
        w.tco = np.stack([X.ravel(), Y.ravel(), w.tz0], 1).astype(np.float32); w.carv = -1

    def carve(w, k):
        if abs(k - w.carv) < 1e-4: return
        w.carv = k; w.tco[:, 2] = lerp(w.tz0, w.tz1, k); w.ter.data.vertices.foreach_set('co', w.tco.ravel()); w.ter.data.update()

    def keep(w, P, m=0.): return np.ones(len(P), bool) if w.cut is None else P[:, 0] < w.cut - m

    # ------------------------------------------------------------ rocks
    def rocks(w):
        src = import_rocks(); w.src = src; r = w.r; w.rockobj = {}
        def lod(me, name, tris, mat):
            o = bpy.data.objects.new(name, me.copy()); w.sc.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(mat); n = len(o.data.polygons)
            if n > tris: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tris / n; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
            o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); o.location = (0, 0, -500); o.hide_render = False; return o
        w.hero = [river_boulder(i) for i in range(6)]
        w.stones = {}
        for s in STONES:
            h = w.hero[s[1]]; o = bpy.data.objects.new('st_' + s[0], h.data); w.sc.collection.objects.link(o); o.scale = s[4]; w.stones[s[0]] = o; o.rotation_mode = 'XYZ'
            o['rz'] = float(R(sum(map(ord, s[0]))).choice([0, math.pi]))
        bank = [lod(src[n], 'bk_' + n, 900, rock_mat(src[n], 'bm_' + n, (1.05, .98, .92), v, m)) for n, v, m in (('boulder_01', 1.15, .7), ('namaqualand_boulder_03', 1.0, .5), ('namaqualand_boulder_06', .95, .8), ('namaqualand_boulder_02', 1.2, .35), ('rock_07', 1.1, .5), ('rock_09', 1., .6))]
        w.hero_lo = [lod(h.data, f'hl{i}', 1200, h.data.materials[0]) for i, h in enumerate(w.hero)]
        def scatter(n, yr, dr, sr, sink, tag, objs, squash=(.6, .85), seed=0, filt=None):
            q = R(seed); y = q.uniform(*yr, n); side = q.choice([-1, 1], n); d = q.uniform(*dr, n); x = xc(y) + side * (hw(y) + d); sc = sr[0] + (sr[1] - sr[0]) * q.rand(n)**2.2
            z = terrain(x, y); ok = np.ones(n, bool)
            dc = np.min(np.hypot(x[:, None] - CHP[None, :, 0], y[:, None] - CHP[None, :, 1]), 1); ok &= dc > 1.5 + sc
            ok &= ~((np.abs(y + 2.6) < 4.3 + sc * .8) & (np.abs(x) < 12.6))
            if filt is not None: ok &= filt(x, y, d, sc)
            S = np.stack([sc * q.uniform(.85, 1.2, n), sc * q.uniform(.85, 1.2, n), sc * q.uniform(*squash, n)], 1); P = np.stack([x, y, z + S[:, 2] * (1 - sink * 2)], 1); Ro = np.stack([q.uniform(-.2, .2, n), q.uniform(-.2, .2, n), q.uniform(0, 6.28, n)], 1); k = q.randint(0, len(objs), n)
            ok &= w.keep(P, .3)
            for i, o in enumerate(objs):
                m = ok & (k == i)
                if m.any(): instancer(f'{tag}{i}', o, P[m], Ro[m], S[m])
        scatter(900, (-30, 60), (-.9, 1.5), (.18, 1.0), .40, 'shore', bank, seed=1)
        scatter(900, (-120, -26), (-1.0, 1.0), (.18, .8), .38, 'shoreD', bank, seed=2)
        scatter(420, (-20, 70), (2.0, 13), (.5, 2.6), .52, 'cliff', bank, (.6, 1.), seed=3)
        scatter(260, (60, 200), (-1, 10), (.6, 3.0), .5, 'shoreU', bank, seed=4)
        cols = [(.20, .19, .19), (.36, .30, .24), (.10, .10, .11), (.42, .36, .29), (.27, .15, .10), (.30, .29, .28)]; peb = []
        for i, cc in enumerate(cols):
            sh = Sh(f'pm{i}'); o_ = sh.n('ShaderNodeObjectInfo').outputs['Random']; nn = sh.noise(sh.pos(), 9., 2); c_ = sh.mix(o_, tuple(v * .65 for v in cc), tuple(min(v * 1.45, .8) for v in cc)); c_ = sh.mix(sh.math('MULTIPLY', nn, .5), c_, tuple(v * .5 for v in cc)); peb.append(lod(w.hero[i].data, f'pb{i}', 170, sh.out(sh.bsdf(c_, .62, spec=.4), simple=cc)))
        q = R(9); n = 42000 if w.cut is None else 26000; y = (52 - 112 * q.rand(n)**.85) if w.cut is None else 4 - 62 * q.rand(n)**1.35; x = xc(y) + q.uniform(-7.6, 7.6, n); sc = .055 + .22 * q.rand(n)**3; z = terrain(x, y); k = q.randint(0, 6, n); P = np.stack([x, y, z + sc * .25], 1); S = np.stack([sc, sc * q.uniform(.7, 1.1, n), sc * q.uniform(.5, .8, n)], 1); ok = w.keep(P, .1) & (rdist(x, y) < 1.2)
        for i, o in enumerate(peb): m = ok & (k == i); instancer(f'peb{i}', o, P[m], np.stack([q.uniform(-.4, .4, n), q.uniform(-.4, .4, n), q.uniform(0, 6.28, n)], 1)[m], S[m])

    # ------------------------------------------------------------ water
    def water(w):
        ox = np.arange(-14.8, 14.81, .17); L_ = []; x = 14.8; d = .17
        while x < 44: d = min(d * 1.12, 2.); x += d; L_.append(x)
        ox = np.array([-v for v in L_[::-1]] + list(ox) + L_); y = spaced(-180, 330, .17, -35, 14, 1.03, 1.6)
        OX, Y = np.meshgrid(ox, y); X = xc(Y) + OX
        if w.cut is not None:
            X = np.minimum(X, w.cut)
        w.wx, w.wy = X.ravel(), Y.ravel(); w.wt = terrain(w.wx, w.wy, 1.); w.wzb = zbed(w.wy); F = grid_faces(len(y), len(ox))
        if w.cut is not None: a = w.wx[F]; F = F[(a.max(1) - a.min(1) > 1e-4)]
        w.wat = raw_mesh('water', np.stack([w.wx, w.wy, w.wzb], 1), F, M['water'], True)
        w.wj = (w.wy - SY0) / SDX; w.wi = (w.wx - SX0) / SDX
        w.win = ss(-35.5, -31, w.wy) * ss(25, 21, w.wy)

    def far_level(w, t):
        L = level(t); up = np.maximum(L, w.wzb + 1.1)
        dn = key(t, [(0, 1.1), (18.9, 1.1), (20.4, -.5), (21.7, -.5), (22.8, 1.0), (23.8, 1.0), (25.2, -.5), (36.5, -.5), (39.0, .95), (65, .95)])
        return np.where(w.wy > 0, up, w.wzb + dn), L

    def calm(w, e, t):
        """remove one-cell water spikes against boulders; soften the backwater wave travelling upstream"""
        m = median_filter(e, 5); up = e - m > .16; e = np.where(grey_dilation(up, (3, 3)) & (e > m), m, e)
        if t < 19:
            k = ss(2.5, 5., SY0 + SDX * np.arange(e.shape[0]))[:, None]; e = lerp(e, gaussian_filter1d(e, 6., axis=0, mode='nearest'), k)
        return e

    def upd_water(w, t):
        fr = min(t * FPS, NF - 1.001); f_ = max(fr + PRE * FPS, 0); i0 = int(f_); k_ = f_ - i0; c = [w.wj, w.wi]
        def rd(a): return np.asarray(a[i0], float) * (1 - k_) + np.asarray(a[i0 + 1], float) * k_ if k_ > 1e-3 else np.asarray(a[i0], float)
        sm = lambda a: map_coordinates(a, c, order=1, mode='nearest')
        inside = (np.abs(w.wx) < 14.9)
        far, L = w.far_level(t); zs = sm(w.calm(rd(w.eta), t)); zs = np.where(inside, zs, np.where(w.wy > 1, L, far)); z = lerp(far, zs, w.win)
        if w.cut is not None: z = np.where(w.wy > 1.0, L - .03, np.where(w.wy > con_toe(0) if t > 30.7 else w.wy > -.7, w.wt - .7, z))
        fo = sm(rd(w.foam) / 255) * inside * w.win
        q = rd(w.uv); D = [sm(q[:, :, i]) * inside for i in range(4)]
        P = 24; pa = ((fr + 90) % P) / P; pb = ((fr + 102) % P) / P
        blocked = ss(18.4, 19., t) * (1 - ss(21.4, 21.7, t)) + ss(23, 23.6, t); vy = np.where(w.wy > 0, -1.9 * (1 - .82 * min(blocked, 1)), -1.6)
        fa = np.stack([w.wx + lerp(0, D[0], w.win), w.wy + lerp(-vy * pa * .8, D[1], w.win), np.full(len(z), .02 * t)], 1)
        fb = np.stack([w.wx + lerp(0, D[2], w.win) + 37.7, w.wy + lerp(-vy * pb * .8, D[3], w.win) + 11.3, np.full(len(z), .02 * t)], 1)
        wa = 1 - abs(2 * pa - 1)
        # gentle travelling waves
        amp = .030 + .022 * (w.wy > 1) * ss(2, 5, L); x_, y_ = w.wx, w.wy
        wave = np.sin(.9 * y_ + .5 * x_ + 2.6 * t) + .8 * np.sin(1.7 * y_ - 1.1 * x_ + 3.5 * t + 1) + .55 * np.sin(2.9 * x_ + 2.3 * y_ + 4.6 * t + 2.) + .5 * np.sin(-3.7 * y_ + 1.9 * x_ + 5.1 * t)
        dep = np.maximum(z - w.wt, 0); z = z + (w.cut is None) * wave * amp * ss(.05, .5, dep) * .8
        w.wpos = (w.wx, w.wy, z)
        w.wat.data.vertices.foreach_set('co', np.stack([w.wx, w.wy, z], 1).astype(np.float32).ravel())
        sp = np.where(w.wy > 1, .35 * (1 - .7 * min(blocked, 1)), .55) * np.ones(len(z)); sp = np.clip(sp + .5 * fo, 0, 1)
        set_attr(w.wat.data, 'fa', fa, 'FLOAT_VECTOR'); set_attr(w.wat.data, 'fb', fb, 'FLOAT_VECTOR'); set_attr(w.wat.data, 'fw', np.full(len(z), wa)); set_attr(w.wat.data, 'tm', np.full(len(z), t)); set_attr(w.wat.data, 'wd', np.stack([fo, np.clip(dep / 6.5, 0, 1), sp], 1), 'FLOAT_COLOR'); w.wat.data.update()

    # -------------------------------------------------------------- dam
    def dam(w):
        cx = w.cut; xr = 10.0 if cx is None else cx; xl = -13.5; w.blocks = []; q = R(3)
        clay = []
        for s in (-1, 1):
            mb = MB(); me = w.hero[3 if s < 0 else 5].data; o = bpy.data.objects.new('clay', me.copy()); o.data.materials.clear(); o.data.materials.append(M['clay']); w.sc.collection.objects.link(o); clay.append(o); o['s'] = s
        w.clay = clay
        r_ = R(17); mb = MB(); w.core = []
        for i in range(330):
            o = i % 6; w.core.append((r_.uniform(-7.4, 7.4), r_.uniform(-.42, .18), r_.uniform(.1, 4.75), r_.uniform(.30, .52), r_.uniform(0, 6.28, 3), o, r_.rand()))
        w.corei = [instancer(f'core{k}', w.hero_lo[k], np.zeros((sum(c[5] == k for c in w.core), 3)), np.zeros((sum(c[5] == k for c in w.core), 3)), np.ones(sum(c[5] == k for c in w.core))) for k in range(6)]
        # exposed bedrock key under the wall
        mb = MB(); mb.box(((xl + min(xr, 9.6)) / 2, -.1, -.42), (min(xr, 9.6) - xl, 3.3, 1.15), M['bedrock']); w.key = mb.obj('key', .12); 
        md = w.key.modifiers.new('s', 'SUBSURF'); md.subdivision_type = 'SIMPLE'; md.levels = md.render_levels = 5; tx = bpy.data.textures.new('kn', 'CLOUDS'); tx.noise_scale = .9; dd = w.key.modifiers.new('d', 'DISPLACE'); dd.texture = tx; dd.strength = .35
        for c in range(MAS_N):
            x = xl - (.9 if c % 2 else 0); i = 0
            while x < xr - .05:
                L = q.uniform(1.45, 2.05); x1 = min(x + L, xr)
                if xr - x1 < .5: x1 = xr
                g = .012; mb = MB(); yc = .2 + q.uniform(-.02, .02); mb.box((0, 0, 0), (x1 - x - 2 * g, 1.6, MAS_H - g), M['masonry'])
                o = mb.obj(f'b{c}_{i}', .035 if not (cx is not None and x1 == xr) else .012); o['home'] = ((x + x1) / 2, yc, (c + .5) * MAS_H); o['t'] = MAS_T0 + c * MAS_DT + (abs((x + x1) / 2) / 13 * .5 + q.rand() * .2) * MAS_DT * 1.3; w.blocks.append(o); x = x1; i += 1
        w.layers = []
        mt = M['concrete']
        for i in range(CON_N):
            y0 = con_toe(i); mb = MB(); mb.box(((xl + xr) / 2, (y0 + 1) / 2, .5), (xr - xl, 1 - y0, 1.0), mt)
            if cx is not None: mb.box((xr - .004, (y0 + 1) / 2, .5), (.03, 1 - y0 - .05, .97), M['concrete_cut'])
            o = mb.obj(f'layer{i}', .03 if cx is None else .008, loc=((xl + xr) / 2, 0, 0)); o.location.z = i; w.layers.append(o)
            # formwork boards while pouring
        w.forms = []
        for i in range(CON_N):
            y0 = con_toe(i); mb = MB(); xx = xr if cx is None else cx
            mb.box(((xl + xx) / 2, y0 - .05, i + .55), (xx - xl, .08, 1.15), M['wood']); mb.box(((xl + xx) / 2, 1.05, i + .55), (xx - xl, .08, 1.15), M['wood'])
            for k in range(8): 
                x = xx - .12 - k * 1.7; mb.box((x, y0 - .13, i + .55), (.1, .1, 1.3), M['wood_dark']); mb.box((x, 1.13, i + .55), (.1, .1, 1.3), M['wood_dark'])
            w.forms.append(mb.obj(f'form{i}'))
        # crest railing
        mb = MB(); xx = (9.7 if cx is None else cx - .1)
        for x in np.arange(-11.5, xx, 1.45):
            for y in (-.55, .85): mb.cyl((x, y, 8), (x, y, 8.95), .035, M['steel_dark'], 6)
        for y in (-.55, .85):
            for z in (8.5, 8.93): mb.cyl((-11.5, y, z), (xx, y, z), .03, M['steel_dark'], 6)
        w.rail = mb.obj('rail')

    def channel(w):
        w.chan = []; n = len(CHP); w.chn = n; T = np.gradient(CHP, axis=0); T[:, 2] = 0; T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); w.chN = N; w.chT = T
        w.chvis = w.cut is None
        if not w.chvis: return
        hw_, tw, H = 1.05, .24, 1.15
        prof = [(-hw_ - tw, -1.9), (-hw_ - tw, H), (-hw_, H), (-hw_, 0), (hw_, 0), (hw_, H), (hw_ + tw, H), (hw_ + tw, -1.9)]
        S = 3
        for a in range(0, n - 1, S):
            ids = range(a, min(a + S, n - 1) + 1); mb = MB(); V = []
            for i in ids:
                for (p, q) in prof: V.append(CHP[i] + N[i] * p + [0, 0, q])
            F = []; k = len(prof)
            for i in range(len(ids) - 1): F += [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for j in range(k - 1)]
            F += [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 4, 7)]; e = (len(ids) - 1) * k; F += [(e + 3, e + 2, e + 1, e), (e + 7, e + 6, e + 5, e + 4), (e + 7, e + 4, e + 3, e)]
            c = CHP[a]; mb.add(V, F, M['concrete']); o = mb.obj(f'ch{a}', .02, loc=tuple(c)); o['c'] = tuple(c); o['u'] = a / (n - 1); w.chan.append(o)
        # flowing sheet inside
        w.cw_n = 220; w.cw_m = 15; w.chw = raw_mesh('chw', np.zeros((w.cw_n * w.cw_m, 3)), grid_faces(w.cw_n, w.cw_m), M['rush'], True)

    def upd_channel(w, t):
        for o in w.chan if w.chvis else []:
            t0 = CHAN_T[0] + o['u'] * (CHAN_T[1] - CHAN_T[0] - .3); k = float(ss(t0, t0 + .3, t)); setp(o, 'hide_render', k <= .01); setp(o, 'scale', (1, 1, max(k, .02))); setp(o, 'location', Vector(o['c']) - Vector((0, 0, (1 - k) * .9)))
        if not w.chvis: return
        g = float(ss(SPILL_ON, SPILL_ON + 1.25, t)); setp(w.chw, 'hide_render', g <= .01)
        if g <= .01: return
        n, m = w.cw_n, w.cw_m; u = np.linspace(0, 1, n) * g * (len(CHP) - 1); C = np.stack([np.interp(u, np.arange(len(CHP)), CHP[:, i]) for i in range(3)], 1); N = np.stack([np.interp(u, np.arange(len(CHP)), w.chN[:, i]) for i in range(3)], 1)
        a = np.linspace(-1, 1, m); s = u / (len(CHP) - 1) * 27.; v = 3 + 5 * s / 27; along = s - 0; ph = 3.2 * np.log1p(s / 6) * 6 - 7.0 * t  # accelerating flow
        dep = .33 * (1 - .35 * s / 27) * ss(0, .05, (g - np.linspace(0, 1, n) * g) + .02); A_, S_ = np.meshgrid(a, s); PH = np.repeat(ph[:, None], m, 1)
        ripple = .10 * fbm(A_ * 1.6 + 5, PH * .55, 3, 5) + .05 * fbm(A_ * 4, PH * 1.4, 2, 8); Z = dep[:, None] * (1 - .25 * A_**2) + ripple * ss(.5, 5, S_)
        X = C[:, None, :] + N[:, None, :] * (A_[:, :, None] * 1.07); X[:, :, 2] += Z
        w.chw.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); set_attr(w.chw.data, 'st', np.stack([A_.ravel(), PH.ravel(), np.clip(.25 + S_.ravel() / 27 * .6, 0, 1)], 1), 'FLOAT_VECTOR'); w.chw.data.update()

    # ---------------------------------------------------------- machine
    def machine(w):
        w.pp = props.pipe_parts(M, w.cut is not None); w.tb = props.turbine(M) if w.cut is None else {}
        w.jn, w.jm = 90, 28; w.jet = raw_mesh('jet', np.zeros((w.jn * w.jm, 3)), np.array([(i * w.jm + j, i * w.jm + (j + 1) % w.jm, (i + 1) * w.jm + (j + 1) % w.jm, (i + 1) * w.jm + j) for i in range(w.jn - 1) for j in range(w.jm)]), M['rush'], True)
        # cable from cabinet to the first pole on the right bank
        w.cable = None
        if w.cut is None:
            cx = w.tb['cx']; p = np.array([8.9, -16.6, float(terrain(8.9, -16.6)) + 5.9]); a = np.array([cx, WHEEL[1], 3.2]); w.pole0 = p; mb = MB()
            for k in (-.5, 0., .5):
                P = [lerp(a + [0, 0, 0], p + [k, 0, .3], u) - np.array([0, 0, 1.1 * math.sin(math.pi * u)]) for u in np.linspace(0, 1, 16)]; mb.tube(P, .028, M['rubber'], 6)
            w.cable = mb.obj('cable')

    def upd_machine(w, t):
        p = w.pp
        def show(o, v): setp(o, 'hide_render', not v)
        sp = float(ss(40.7, 42.1, t)); show(p['pipe'], t > 40.7); p['pipe'].location.y = -7.6 * (1 - sp); show(p['collar'], t > 41.9); k = float(ss(41.9, 42.35, t)); p['collar'].location.y = -.7 * (1 - k)
        show(p['saddle'], t > 40.4); p['saddle'].location.z = -1.4 * (1 - float(ss(40.4, 41.0, t)))
        k = float(ss(42.2, 43.0, t)); dz = 4.2 * (1 - k)
        for n in ('valve', 'stem', 'wheel'): show(p[n], t > 42.2)
        p['valve'].location.z = dz; op = float(ss(*VALVE_OPEN, t)); h0 = Vector((PIPE_X, -7.55, PIPE_Z + 2.6)); setp(p['wheel'], 'location', h0 + Vector((0, 0, dz))); setp(p['wheel'], 'rotation_euler', (0, 0, op * 4.2 * math.pi)); p['stem'].location.z = dz + .38 * op
        k = float(ss(42.9, 43.6, t)); show(p['nozzle'], t > 42.9); p['nozzle'].location.y = -2.2 * (1 - k)
        # jet
        j = jet(t); hit = t >= JET_HIT; show(w.jet, j > .01)
        if j > .01:
            v = 2.5 + 7.5 * j; land = .75; L = min(1., (t - JET_ON) / .25)
            tw = (NOZ_Y - WHEEL[1] - .15) / v; tl = math.sqrt(2 * max(PIPE_Z - land, .1) / 9.81)
            blend = float(ss(JET_HIT - .1, JET_HIT + .05, t)); T = lerp(tl, tw, blend) * L; u = np.linspace(0, 1, w.jn) * T
            cy = NOZ_Y + .05 - v * u; cz = PIPE_Z - 4.9 * u * u; a = np.linspace(0, 2 * np.pi, w.jm, endpoint=False); A_, U = np.meshgrid(a, u); PH = U * v - v * t
            r0 = .285 * math.sqrt(max(j, .15)) * (1 + .5 * U / .45); r_ = r0 * (1 + .40 * fbm(np.cos(A_) * 1.5 + 3, PH * 1.0 + np.sin(A_) * 1.5, 3, 4) * ss(0, .12, U))
            X = np.stack([PIPE_X + r_ * np.cos(A_), np.repeat(cy[:, None], w.jm, 1), cz[:, None] + r_ * np.sin(A_)], -1)
            w.jet.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); set_attr(w.jet.data, 'st', np.stack([np.cos(A_).ravel() * .8 + np.sin(A_).ravel() * .5, PH.ravel() * 1.2, np.clip(.35 + U.ravel() * 1.2, 0, 1)], 1), 'FLOAT_VECTOR'); w.jet.data.update()
        if w.tb:
            tb = w.tb; a = wheel_angle(t); k1 = float(ss(44.9, 45.75, t)); k2 = float(ss(50.9, 51.6, t)); k3 = float(ss(51.5, 52.5, t))
            for n, k, t0 in (('bearings', k1, 44.9), ('runner', k1, 44.9)): show(tb[n], t > t0); tb[n].location.z = (WHEEL[2] if n == 'runner' else 0) + 5.5 * (1 - k)
            tb['bearings'].location.z = 0 - 2.6 * (1 - k1); setp(tb['runner'], 'rotation_euler', (-a, 0, 0))
            show(tb['coupling'], t > 50.9); tb['coupling'].location.x = PIPE_X + 1.75 + 2.8 * (1 - k2); setp(tb['coupling'], 'rotation_euler', (-a, 0, 0))
            for n in ('gen', 'cab', 'needle', 'pilot'): show(tb[n], t > 51.5); tb[n].location.z = (WHEEL[2] - WHEEL[2] if n != 'needle' else 2.82) + 5. * (1 - k3)
            setp(tb['needle'], 'rotation_euler', (0, math.radians(lerp(-78, 52, float(ss(52.6, 54.2, t))) + 2.5 * math.sin(t * 9) * float(ss(53.8, 54.2, t))), 0)); tb['pilot'].color = (float(ss(53.3, 53.5, t)), 0, 0, 1)
            show(w.cable, t > 52.6); k4 = float(ss(52.5, 53.1, t)); show(tb['garland'], t > 52.5); tb['garland'].location.z = 1.3 * (1 - k4)

    # ------------------------------------------- flag and floating diyas
    def life(w):
        w.fisher = Fisher(w.sc, M) if w.cut is None and (w.t0 in (0, 12.0, 34.0) or w.t0 > 45) else None
        w.mast = None
        if w.cut is None:
            w.mast = props.flag('mast', M); w.mast.location = (-9.2, .2, 8.); n, m = 25, 13; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); w.fu, w.fv = u.ravel(), v.ravel()
            w.flag = raw_mesh('cloth', np.zeros((n * m, 3)), grid_faces(m, n), M['tricolour'], True, {'uvw': (np.stack([w.fu, w.fv, 0 * w.fu], 1), 'FLOAT_VECTOR')})
        # leaf-boat diyas: one in the opening, a whole procession at the end
        q = R(88); w.float = []
        b = MB(); f = MB(); s = 2.3; V = []; 
        for i in range(8):
            a = i * math.pi / 4; d = np.array([math.cos(a), math.sin(a), 0]); t_ = np.array([-d[1], d[0], 0]); b.add([d * .02, d * .15 * s + t_ * .075 * s + [0, 0, .02 * s], d * .25 * s + [0, 0, .06 * s], d * .15 * s - t_ * .075 * s + [0, 0, .02 * s]], [(0, 1, 2, 3)], M['banleaf'])
        props.diya(b, f, (0, 0, .015), M, s)
        for i in range(5): a = i * 1.257 + .3; c = np.array([.14 * s * math.cos(a), .14 * s * math.sin(a), .03 * s]); b.lathe(c, c + [0, 0, 1], [(0, .015 * s), (.012 * s, .035 * s), (.03 * s, .03 * s), (.045 * s, .008 * s)], M['marigold_o' if i % 2 else 'marigold_y'], 7)
        bo = b.obj('boat'); fo = f.obj('boatf'); bo.location = fo.location = (0, 0, -700)
        n = 1 if w.t1 < 30 else (46 if w.t1 > 60 and w.cut is None else 0)
        for i in range(n):
            pr = []
            for src in (bo, fo): o = bpy.data.objects.new('fd', src.data); w.sc.collection.objects.link(o); pr.append(o); o.hide_render = True
            w.float.append((pr[0], pr[1], q.uniform(-4.6, 4.6), q.uniform(-112, -38), q.uniform(0, 6.28)))

    def upd_life(w, t):
        if w.fisher: w.fisher.update(t, w.wpos, dusk(t))
        if w.mast:
            up = float(ss(35.6, 37.4, t)); on = t > 33.6; setp(w.mast, 'hide_render', not on); setp(w.flag, 'hide_render', t < 35.6)
            if t >= 35.6:
                W_, H_ = 2.7, 1.8; u, v = w.fu, w.fv; z0 = 8 + lerp(.3, 3.65, up); y = .2 - .05 + u * (.30 * np.sin(5.2 * u - 6.5 * t + 1.2 * v) + .10 * np.sin(11 * u - 9 * t)); x = -9.15 + u * W_ * (.95 - .05 * np.sin(3 * t)); z = z0 + v * H_ - .22 * u * u + .06 * u * np.sin(6 * u - 6 * t)
                w.flag.data.vertices.foreach_set('co', np.stack([x, y, z], 1).astype(np.float32).ravel()); w.flag.data.update()
        op = w.t1 < 30
        for i, (a, b, x0, y0, ph) in enumerate(w.float):
            on = t < 9 if op else t > 56.8
            setp(a, 'hide_render', not on); setp(b, 'hide_render', not on)
            if not on: continue
            if not op and -84 < y0 < -62 and abs(x0) < 5: x0 = 5.6 if x0 > -.6 else -5.8
            y = 9.5 - 2.5 * t if op else y0 - 1.0 * (t - 60); x = float(xc(y)) + (.9 + 1.7 * float(ss(.8, -1.1, t)) + .35 * math.sin(.7 * t) if op else x0 + .3 * math.sin(.6 * t + ph)); z = float(zbed(y)) + (1.13 if op else 1.0) + .035 * math.sin(2.1 * t + ph)
            r = (.05 * math.sin(2.3 * t + ph), .05 * math.sin(1.9 * t + ph), .25 * t + ph); 
            for o in (a, b): setp(o, 'location', (x, y, z)); setp(o, 'rotation_euler', r)
            k = 1. if op else float(ss(56.9, 57.6, t)); setp(b, 'color', (k, k, k, 1))

    # ---------------------------------------------------------- village
    def build_village(w):
        q = R(21); w.wins = []; w.lamps = []; w.htlist = []; w.hpos = []
        kinds = [('plaster_white', 7.4, 5.4, 1), ('laterite', 7.0, 5.2, 1), ('plaster_ochre', 7.8, 5.6, 1), ('plaster_blue', 6.8, 5.2, 1), ('plaster_white', 7.2, 5.6, 2), ('plaster_pink', 7.0, 5.4, 1), ('laterite', 7.6, 5.4, 2)]
        src = [props.house(f'H{i}', M, k[0], k[1], k[2], 2.75, k[3], i) for i, k in enumerate(kinds)]; w.sc.view_layers[0].update()
        def put(pair, x, y, rz, s=1.):
            z = max(float(terrain(x + a, y + b)) for a in (-3, 0, 3) for b in (-3, 0, 3)); wx = None
            for j, o in enumerate(pair):
                c = bpy.data.objects.new(o.name + 'i', o.data); 
                for m in o.modifiers: pass
                w.sc.collection.objects.link(c); setp(c, 'location', (x, y, z)); setp(c, 'rotation_euler', (0, 0, rz)); setp(c, 'scale', (s,) * 3)
                if j: wx = c
            ton = 60.0 + max(0, (-y - 24)) / 75 * 2.7 + q.uniform(-.2, .2); wx['ton'] = ton; w.wins.append(wx)
            f = Matrix.Rotation(rz, 3, 'Z') @ Vector((0, -6.0, 0)); l = bpy.data.lights.new('hl', 'POINT'); l.color = (1, .56, .24); l.shadow_soft_size = .35; lo = bpy.data.objects.new('hl', l); setp(lo, 'location', (x + f.x, y + f.y, z + 2.45)); w.sc.collection.objects.link(lo); lo['ton'] = ton; lo['e'] = 900.; l.energy = 0; setp(lo, 'hide_render', True); w.lamps.append(lo); w.hpos.append((x, y, 6.0))
            l = bpy.data.lights.new('gl', 'POINT'); l.color = (1, .50, .18); l.shadow_soft_size = .3; l.energy = 0; lo = bpy.data.objects.new('gl', l); lo.location = (x, y - 5.6, z + 2.2); lo.hide_render = True; w.sc.collection.objects.link(lo); lo['ton'] = ton; lo['e'] = 520.; w.lamps.append(lo)
        k = 0
        for side in (-1, 1):
            for row, d in enumerate((13.0, 27.5)):
                y = -33 - 5 * row - 3 * (side > 0)
                while y > -122:
                    skip = any(abs(y - v) < 4.6 for v in (-52, -78, -104)) or (side < 0 and row == 0 and -72 < y < -60)
                    if not skip:
                        x = float(xc(y)) + side * (float(hw(y)) + d + q.uniform(-.9, .9)); rz = (-math.pi / 2 if side > 0 else math.pi / 2) + math.pi * 0 + q.uniform(-.1, .1) ; put(src[k % len(src)], x, y, rz, q.uniform(.92, 1.03)); k += 1 + int(q.rand() < .4)
                    y -= q.uniform(9.6, 11.4)
        tm = props.temple('T', M); y = -66; x = float(xc(y)) - float(hw(y)) - 14.5; put(tm, x, y, math.pi / 2, 1.); w.hpos[-1] = (x, y, 7.)
        for pr in src: 
            for o in pr: setp(o, 'hide_render', True)
        for o in tm: setp(o, 'hide_render', True)
        def gz(x, y): return float(terrain(x, y))
        wl = props.well('well', M); y = -57; x = float(xc(y)) + float(hw(y)) + 10; setp(wl, 'location', (x, y, gz(x, y))); w.hpos.append((x, y, 2.6))
        for y, s in ((-41, 1), (-88, -1), (-70, 1)):
            a, l = props.tulsi('tulsi', M); x = float(xc(y)) + s * (float(hw(y)) + 8.7)
            for o in (a, l): setp(o, 'location', (x, y, gz(x, y) + o.location.z))
        def lampify(o, ton, e=0, off=(0, 0, 0)):
            o['ton'] = ton; w.wins.append(o)
            if e:
                l = bpy.data.lights.new('dl', 'POINT'); l.color = (1, .50, .16); l.shadow_soft_size = .3; l.energy = 0; lo = bpy.data.objects.new('dl', l); lo.location = Vector(o.location) + Vector(off); lo.hide_render = True; lo['ton'] = ton; lo['e'] = e; w.sc.collection.objects.link(lo); w.lamps.append(lo)
        yt = -66; xb_ = float(xc(yt)) - float(hw(yt)); a, b = props.deepstambh('stambh', M); x = xb_ - 5.6; y = yt + 5.4
        for o in (a, b): o.location = (x, y, gz(x, y))
        lampify(b, 57.6, 240, (1.4, 0, 3)); w.hpos.append((x, y, 1.8))
        for s_, yy in ((-1, -66), (1, -90)):
            g = props.ghat('ghat', M); xe = float(xc(yy)) + s_ * (float(hw(yy)) + 3.5); zz = gz(xe + s_ * 1.2, yy) + .06; g.location = (xe, yy, zz); g.rotation_euler = (0, 0, math.pi / 2 if s_ < 0 else -math.pi / 2); w.hpos.append((xe, yy, 5.2)); bd = MB(); fl = MB()
            for i in range(7):
                for k in np.arange(-4.0 + .5 * (i % 2), 4.2, 1.6): props.diya(bd, fl, (xe - s_ * (.52 * (i + .5)), yy + k, zz - .33 * i + .02), M, 1.25)
            bd.obj('diyas'); f = fl.obj('dflames'); lampify(f, 57.4 + .3 * (s_ > 0)); f2 = bpy.data.objects.new('anchor', None); w.sc.collection.objects.link(f2); f2.location = (xe - s_ * 1.8, yy, zz + .2); lampify(f2, 57.5, 170)
        # bullock cart and cows on the riverside lane
        yy = -61.5; x = float(xc(yy)) + float(hw(yy)) + 6.7; c = props.cart('cart', M); c.location = (x, yy, gz(x, yy) + .05); c.rotation_euler = (0, 0, math.pi / 2)
        for k in (-.62, .62): b = props.cow('bull', M); b.location = (x + k, yy + 3.3, gz(x, yy + 3.3)); b.rotation_euler = (0, 0, math.pi / 2)
        for (yy, s_, d_, rz, cc) in ((-46.5, -1, 7.6, .6, 'cow_b'), (-83, 1, 7.4, 2.4, 'cow_w'), (-96, -1, 7.0, -1.2, 'cow_w')): x = float(xc(yy)) + s_ * (float(hw(yy)) + d_); b = props.cow('cow', M, cc); b.location = (x, yy, gz(x, yy)); b.rotation_euler = (0, 0, rz)
        # stone footbridge
        y = -52; xb = float(xc(y)); W = float(hw(y)) + 4.2; mb = MB(); n = 17; zt = gz(xb + W, y) + .15; up = lambda u: zt + .75 * math.cos(u * math.pi / 2)
        for i in range(n - 1):
            u0, u1 = -1 + 2 * i / (n - 1), -1 + 2 * (i + 1) / (n - 1); x0, x1 = xb + u0 * W, xb + u1 * W; z0, z1 = up(u0), up(u1)
            for (dy, wy, h, d, m) in ((0, 2.6, 0, .45, 'concrete'), (-1.25, .22, .75, .8, 'masonry'), (1.25, .22, .75, .8, 'masonry')):
                V = [(x0, y + dy - wy / 2, z0 + h - d), (x1, y + dy - wy / 2, z1 + h - d), (x1, y + dy + wy / 2, z1 + h - d), (x0, y + dy + wy / 2, z0 + h - d), (x0, y + dy - wy / 2, z0 + h), (x1, y + dy - wy / 2, z1 + h), (x1, y + dy + wy / 2, z1 + h), (x0, y + dy + wy / 2, z0 + h)]
                mb.add(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M[m])
        for u in (-.36, .36): mb.box((xb + u * W, y, .9), (.75, 2.7, 5.2), M['masonry']); 
        mb.obj('bridge')
        # poles and wires down both banks
        def line(side, ys, first=None):
            pts = [] if first is None else [first]
            for y in ys:
                x = float(xc(y)) + side * (float(hw(y)) + 4.4); z = gz(x, y); os_ = props.pole('pole', M)
                for o in os_: setp(o, 'location', (x, y, z)); setp(o, 'rotation_euler', (0, 0, 0 if side > 0 else math.pi))
                b = os_[-1]; ton = 59.85 + max(0, -y - 24) / 75 * 2.7; b['ton'] = ton; w.wins.append(b)
                l = bpy.data.lights.new('sl', 'POINT'); l.color = (1, .66, .36); l.shadow_soft_size = .15; lo = bpy.data.objects.new('sl', l); setp(lo, 'location', (x - side * 1.0, y, z + 4.8)); lo['ton'] = ton; lo['e'] = 700.; l.energy = 0; setp(lo, 'hide_render', True); w.sc.collection.objects.link(lo); w.lamps.append(lo); pts.append(np.array([x, y, z + 6.5]))
            mb = MB()
            for a, b in zip(pts[:-1], pts[1:]):
                for k in (-.72, 0, .72): mb.tube([lerp(a, b, u) + np.array([k, 0, -.65 * math.sin(math.pi * u)]) for u in np.linspace(0, 1, 9)], .022, M['rubber'], 4)
            mb.obj('wires'); return pts
        ys = [-30.5, -44.5, -58.5, -72.5, -86.5, -100.5, -114, -127]; os_ = props.pole('pole0', M, False); os_[0].location = tuple(w.pole0 - [0, 0, 5.9]) 
        pr = line(1, ys, w.pole0 + [0, 0, .6]); pl = line(-1, ys); mb = MB()
        for k in (-.72, 0, .72): mb.tube([lerp(pr[2], pl[1], u) + np.array([0, k, -.9 * math.sin(math.pi * u)]) for u in np.linspace(0, 1, 12)], .022, M['rubber'], 4)
        mb.obj('xwire')

    # ------------------------------------------------------- vegetation
    def vegetation(w):
        r = R(5); T = [props.tree(f'tree{i}', i + 1, H, W, M[m], M['bark'], n, lo, ls) for i, (H, W, m, n, lo, ls) in enumerate(((8., 7., 'leaf', 3000, 12, .40), (9.5, 6., 'leaf2', 2900, 11, .38), (7., 7.6, 'leaf2', 3000, 13, .40), (11., 6.6, 'leaf', 3200, 13, .42)))]
        B = [props.tree(f'bush{i}', 20 + i, 1.7, 2.2, M[m], M['bark'], 700, 6, .19, False) for i, m in enumerate(('bushleaf', 'bushleaf'))]
        Pm = [props.palm(f'palm{i}', 30 + i, M, H) for i, H in enumerate((9.5, 8., 11.))]; Bn = [props.banana('ban', 41, M)]
        for o in T + B + Pm + Bn: setp(o, 'location', (0, 0, -600))
        w.sway = []
        def place(objs, x, y, s, tag, sink=.25, seed=0, clear=0., sw=0.):
            q = R(seed); n = len(x); ok = np.ones(n, bool); P = np.stack([x, y, terrain(x, y) - sink * s], 1)
            ok &= np.min(np.hypot(x[:, None] - CHP[None, :, 0], y[:, None] - CHP[None, :, 1]), 1) > 2.1 + clear
            ok &= ~((np.abs(y + 2.4) < 5.2 + clear) & (np.abs(x) < 13.3 + clear * .3))
            if w.village:
                H = np.array(w.hpos); ok &= np.min(np.hypot(x[:, None] - H[None, :, 0], y[:, None] - H[None, :, 1]) - H[None, :, 2], 1) > clear * .55
            ok &= w.keep(P, .5 + clear * .4); k = q.randint(0, len(objs), n); Ro = np.stack([q.uniform(-.06, .06, n), q.uniform(-.06, .06, n), q.uniform(0, 6.28, n)], 1); S = np.stack([s * q.uniform(.9, 1.12, n)] * 2 + [s * q.uniform(.85, 1.15, n)], 1)
            for i, o in enumerate(objs):
                m = ok & (k == i)
                if m.any():
                    io = instancer(f'{tag}{i}', o, P[m], Ro[m], S[m])
                    if sw: w.sway.append((io, Ro[m], q.uniform(0, 6.28, m.sum()), sw))
        # forest on the hills
        n = 15000; q = R(6); y = q.uniform(-125, 250, n); d = 6.5 + 110 * q.rand(n)**1.25; sd = q.choice([-1, 1], n); x = xc(y) + sd * (hw(y) + d); s_ = ss(13, 27, -y)
        dens = fbm(x / 13, y / 13, 3, 77) * .9 + .62; dens = np.where(y < -22, np.where(d < 41, -.0, dens + .3), dens); dens -= .55 * ss(1.6, 2.6, np.hypot(*np.array([(terrain(x + .8, y) - terrain(x - .8, y)) / 1.6, (terrain(x, y + .8) - terrain(x, y - .8)) / 1.6])))
        zt = terrain(x, y); m = (dens > q.rand(n) * .9) & (zt > level(40) + 1.0 - 30 * (y < -10)); m &= ~((np.abs(x) < 17.5) & (y < 14) & (y > -26))
        place(T, x[m], y[m], .55 + .55 * q.rand(m.sum()), 'fo', seed=61, clear=1.5, sw=.012)
        # shrubs hugging gorge walls
        n = 5200; y = q.uniform(-34, 80, n); d = 1.6 + 26 * q.rand(n)**1.4; x = xc(y) + q.choice([-1, 1], n) * (hw(y) + d); m = (fbm(x / 5, y / 5, 3, 78) > -.12) & ((y < -8) | (terrain(x, y) > 6.9)|(q.rand(n)<.25)); place(B, x[m], y[m], .35 + .75 * q.rand(m.sum())**1.6, 'sh', .15, 62, .1, .02)
        # village planting
        n = 420; y = q.uniform(-118, -25, n); d = q.uniform(8.5, 42, n); x = xc(y) + q.choice([-1, 1], n) * (hw(y) + d); pth = (np.abs(d - 20.6) > 2.6); k = q.rand(n)
        for ob, a, b, sc, tg, cl in ((Pm, 0, .42, (.8, 1.15), 'pa', 1.1), (T, .42, .72, (.5, .85), 'vt', 3.6), (Bn, .72, 1.1, (.8, 1.2), 'bn', .6)): m = (k >= a) & (k < b) & pth; place(ob, x[m], y[m], q.uniform(*sc, m.sum()), tg, .1, 63, cl, .018)
        n = 1500; y = q.uniform(-120, -22, n); d = q.uniform(2.4, 42, n); x = xc(y) + q.choice([-1, 1], n) * (hw(y) + d); m = (np.abs(d - 6.6) > 2) & (np.abs(d - 20.6) > 2) & (fbm(x / 6, y / 6, 2, 79) > .02); place(B, x[m], y[m], .25 + .45 * q.rand(m.sum()), 'vb', .1, 64, .1, .02)
        # grass, merged into one static mesh
        def grass(n, yr, dr, h, seed, filt=None):
            q = R(seed); y = q.uniform(*yr, n); d = dr[0] + (dr[1] - dr[0]) * q.rand(n)**1.3; x = xc(y) + q.choice([-1, 1], n) * (hw(y) + d); ok = fbm(x / 3, y / 3, 3, 80) > -.22
            z = terrain(x, y); ok &= z > zbed(y) + 1.55; ok &= np.min(np.hypot(x[:, None] - CHP[None, :, 0], y[:, None] - CHP[None, :, 1]), 1) > 1.5; ok &= ~((np.abs(y + 2.4) < 3.9) & (np.abs(x) < 13)); ok &= (np.abs(d - 6.6 - .7 * np.sin(y / 9)) > 1.35) | (y > -25); ok &= np.abs(d - 20.6) > 1.4
            sl = np.hypot(terrain(x + .3, y) - terrain(x - .3, y), terrain(x, y + .3) - terrain(x, y - .3)) / .6; ok &= sl < 1.7
            P = np.stack([x, y, z - .04], 1)[ok & w.keep(np.stack([x, y, z], 1), .15)]; m = len(P); B_ = 7; a = q.uniform(0, 6.28, (m, B_)); ln = h * q.uniform(.55, 1.3, (m, B_)); sp = q.uniform(.15, .65, (m, B_)); off = q.uniform(-.13, .13, (m, B_, 2)); wd = .018 + .012 * q.rand(m)[:, None]
            b = np.repeat(P[:, None], B_, 1).copy(); b[:, :, :2] += off; dx = np.stack([np.cos(a), np.sin(a), 0 * a], -1); sx = np.stack([-np.sin(a), np.cos(a), 0 * a], -1); wv = wd[:, :, None]
            mid = b + dx * (ln * sp * .35)[:, :, None]; mid[:, :, 2] += ln * .62; tip = b + dx * (ln * sp)[:, :, None]; tip[:, :, 2] += ln
            V = np.stack([b - sx * wv, b + sx * wv, mid + sx * wv * .8, mid - sx * wv * .8, tip], 2).reshape(-1, 3); k = np.arange(m * B_) * 5; F = np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1), np.stack([k + 3, k + 2, k + 4], 1)])
            raw_mesh('grass', V, F, M['grassblade'], False)
        grass(26000, (-34, 12), (.9, 12), .34, 71); grass(34000, (-112, -30), (2.6, 24), .30, 72)
        # small wild flowers on the banks
        for i, mm in enumerate(('flower_y', 'flower_m')):
            mb = MB(); 
            for p in range(5): a = p * 1.257; mb.add([(0, 0, .3), (.06 * math.cos(a - .5), .06 * math.sin(a - .5), .32), (.085 * math.cos(a), .085 * math.sin(a), .31), (.06 * math.cos(a + .5), .06 * math.sin(a + .5), .32)], [(0, 1, 2, 3)], M[mm])
            f = mb.obj('fl' + mm); setp(f, 'location', (0, 0, -600)); y = q.uniform(-34, 4, 500); d = q.uniform(2.2, 9, 500); x = q.choice([-1, 1], 500) * (hw(y) + d) + xc(y); m = fbm(x / 2, y / 2, 2, 90 + i) > .1; place([f], x[m], y[m], q.uniform(.8, 1.4, m.sum()), 'fl' + mm, 0, 66)

    # ----------------------------------------------------------- drops
    def drops_init(w):
        a = (1 + 5**.5) / 2; V = np.array([(-1, a, 0), (1, a, 0), (-1, -a, 0), (1, -a, 0), (0, -1, a), (0, 1, a), (0, -1, -a), (0, 1, -a), (a, 0, -1), (a, 0, 1), (-a, 0, -1), (-a, 0, 1)]) / 1.9
        F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
        w.nd = 5200; w.dV = V; w.dr = raw_mesh('drops', np.tile(V, (w.nd, 1)) * 0, (F[None] + np.arange(w.nd)[:, None, None] * 12).reshape(-1, 3), M['drops'], True); setp(w.dr, 'location', (0, 0, 0))
        E = []; q = R(77)
        def burst(n, t0, dt, pos, vel, sz, life, floor):  # arrays of particles
            E.append(dict(t=t0 + q.rand(n) * dt, p=pos(n), v=vel(n), s=sz[0] + (sz[1] - sz[0]) * q.rand(n)**2.5, l=life, f=floor))
        for s in STONES[:3]:
            c, r_ = s[3], s[4]
            def ring(n, c=c, r_=r_): a = q.uniform(0, 6.28, n); return np.stack([c[0] + np.cos(a) * r_[0] * 1.02, c[1] + np.sin(a) * r_[1] * 1.02, np.full(n, 1.15)], 1), a
            for n, up, out, dt in ((1500, (2.0, 7.0), (.4, 2.2), .10), (900, (1.0, 4.0), (1.0, 3.2), .22)):
                P, a = ring(n); up_ = q.uniform(*up, n); o_ = q.uniform(*out, n); burst(n, s[2] - .10, dt, lambda n: P, lambda n: np.stack([np.cos(a) * o_, np.sin(a) * o_, up_], 1), (.010, .042), 1.9, 1.0)
        for s in STONES[3:9]: 
            P = np.array(s[3]) + q.normal(size=(70, 3)) * [.4, .5, .05]; P[:, 2] = 1.3; burst(70, s[2] - .05, .1, lambda n: P, lambda n: q.normal(size=(n, 3)) * [1, 1.2, .6] + [0, -.5, 2.4], (.015, .05), .9, .9)
        # spray in the two gaps
        n = 2600; P = np.stack([q.choice([-2.1, 2.1], n) + q.normal(size=n) * .28, q.uniform(-1.9, -.7, n), q.uniform(1.05, 1.5, n)], 1); burst(n, 8.6, 9.6, lambda n: P, lambda n: np.stack([q.normal(size=n) * .5, q.uniform(-3.4, -1.6, n), q.uniform(.5, 2.2, n)], 1), (.010, .038), .7, .95)
        # overtopping
        n = 1500; P = np.stack([q.uniform(-6, 6, n), q.uniform(-2.6, -.9, n), q.uniform(.4, 1.6, n)], 1); burst(n, 20.95, 1.9, lambda n: P, lambda n: np.stack([q.normal(size=n) * 1.6, q.uniform(-5.5, -1, n), q.uniform(1.5, 6, n)], 1), (.014, .065), 1.3, .2)
        # chute exit
        def cont(n, t0, t1, *a): burst(n, t0, t1 - t0, *a)
        n = 15000; P = np.stack([4.9 + q.normal(size=n) * .55, -16.0 + q.normal(size=n) * .4, q.uniform(.9, 1.3, n)], 1); cont(n, 37.5, 65, lambda n: P, lambda n: np.stack([q.normal(size=n) * .9 - .7, q.uniform(-2.6, .4, n), q.uniform(1., 3.8, n)], 1), (.010, .045), .85, .9)
        # jet plunging / striking the wheel
        n = 10500; a = q.uniform(-.1, 1.15, n); P3_ = np.stack([PIPE_X + q.choice([-1, 1], n) * q.uniform(.1, .34, n), WHEEL[1] - 1.2 * np.sin(a), WHEEL[2] - 1.2 * np.cos(a)], 1); sp = q.uniform(2., 6., n); cont(n, 49.0, 65, lambda n: P3_, lambda n: np.stack([np.sign(P3_[:, 0] - PIPE_X) * q.uniform(.3, 2.2, n), -np.cos(a) * sp * .75, np.sin(a) * sp * .8 + q.uniform(-1.0, 1.2, n)], 1), (.008, .036), .95, .9)
        w.E = E

    def upd_drops(w, t):
        P = []; S = []
        for e in E_near(w.E, t):
            a = t - e['t']; m = (a > 0) & (a < e['l'])
            if not m.any(): continue
            a = a[m]; p = e['p'][m] + e['v'][m] * a[:, None]; p[:, 2] -= 4.905 * a * a; g = p[:, 2] > e['f'] - .05; s = e['s'][m] * np.minimum(1, (e['l'] - a) / .25); P.append(p[g]); S.append(s[g] * w.dscale)
        V = np.zeros((w.nd, 12, 3), np.float32); V[:, :, 2] = -400
        if P:
            P = np.vstack(P)[:w.nd]; S = np.concatenate(S)[:w.nd]
            if w.cut is not None: S = S * (P[:, 0] < w.cut)
            V[:len(P)] = P[:, None] + w.dV[None] * S[:, None, None]
        w.dr.data.vertices.foreach_set('co', V.ravel()); w.dr.data.update()

    # --------------------------------------------------------- cutaway
    def section(w):
        cx = w.cut; y = spaced(-60, 90, .15, -14, 12, 1.05, 1.); z = terrain(np.full_like(y, cx), y, 1.); w.sy = y; w.sz = z; n = len(y)
        rows = [z] + [lerp(z, -34., u) for u in (.03, .1, .3, 1.)]; V = np.concatenate([np.stack([np.full(n, cx), y, r_], 1) for r_ in rows]); raw_mesh('earth', V, grid_faces(5, n), M['earth'], False)
        mb = MB(); mb.box((cx - 1.5, -2.4, -.55), (3.02, 7.6, 1.2), M['bedrock']); k = mb.obj('foot')
        y2 = np.linspace(1.0, 90, 220)**1.0; y2 = 1 + (np.linspace(0, 1, 260)**1.8) * 89; w.y2 = y2; w.z2 = terrain(np.full_like(y2, cx), y2, 1.); m = 14; w.sm = m
        w.secw = raw_mesh('secw', np.zeros((m * len(y2), 3)), grid_faces(m, len(y2)), M['sec_water'], True)
        w.y3 = np.linspace(-60, 1.0, 300); w.z3 = terrain(np.full_like(w.y3, cx), w.y3, 1.); w.secd = raw_mesh('secd', np.zeros((4 * 300, 3)), grid_faces(4, 300), M['sec_water'], True)
        # crack in the thin wall
        q = R(4); mb = MB(); w.cr = []
        def crack(p, d, L, wd):
            P = [np.array(p, float)]; 
            for i in range(int(L / .16)): d = d + q.uniform(-.75, .75); d *= .8; P.append(P[-1] + .16 * np.array([math.sin(d), math.cos(d)])); P[-1][0] = np.clip(P[-1][0], -.56, .94)
            w.cr.append((np.array(P), wd))
        for p, d, L, wd in (((.62, .12), -.5, 2.9, .062), ((.05, .5), .6, 1.7, .045), ((-.35, .15), .2, 1.5, .04), ((.35, 1.3), -1.0, .9, .032), ((-.1, 1.1), .9, .8, .03), ((.7, .9), -1.3, .9, .03)): crack(p, d, L, wd)
        w.crk = raw_mesh('crack', np.zeros((400, 3)), np.arange(400).reshape(-1, 4), M['crackm'], False)
        # force arrows
        w.arr = []
        for i, z_ in enumerate((5.5, 4.45, 3.4, 2.35, 1.3)):
            mb = MB(); L = 1.0 + i * .82; h, k_ = .10, .24; pr = [(1.12, 0), (1.62, k_), (1.62, h), (1.12 + L, h), (1.12 + L, -h), (1.62, -h), (1.62, -k_)]
            V = [(cx + .32, y_, z_ + zz) for y_, zz in pr] + [(cx + .20, y_, z_ + zz) for y_, zz in pr]; mb.add(V, [tuple(range(7)), tuple(range(13, 6, -1))] + [(j, j + 7, (j + 1) % 7 + 7, (j + 1) % 7) for j in range(7)], M['arrow']); o = mb.obj(f'arrow{i}', loc=(cx + .3, 1.12, z_)); u = i / 4; o.color = (1., lerp(.62, .16, u), lerp(.25, .0, u), 1); o['i'] = i; w.arr.append(o)
        mb = MB(); w.pw = raw_mesh('pw', np.zeros((60 * 6, 3)), grid_faces(6, 60), M['sec_water'], True)
        mb = MB()    # trash rack at the intake
        for k in np.linspace(-.65, .65, 8): mb.cyl((cx - .02, 1.85 + 0, PIPE_Z + k), (cx - .75, 1.85, PIPE_Z + k), .03, M['steel_dark'], 6); 
        mb.box((cx - .4, 1.85, PIPE_Z + .72), (.8, .1, .08), M['steel_dark']); mb.box((cx - .4, 1.85, PIPE_Z - .72), (.8, .1, .08), M['steel_dark']); w.rack = mb.obj('rack')

    def upd_section(w, t):
        L = level(t); cx = w.cut; e = .02
        wave = lambda y: .045 * np.sin(1.3 * y + 2.6 * t) + .03 * np.sin(2.9 * y - 3.7 * t) + .02 * np.sin(5.1 * y + 4.4 * t)
        far, _ = 0, 0; top = np.maximum(L + wave(w.y2) * ss(.3, 1.2, L), w.z2 - .02); m = w.sm; u = np.linspace(0, 1, m)[:, None]; Z = lerp(top[None], np.minimum(w.z2, top)[None], u); dep = (top[None] - Z) / 6.8
        V = np.stack([np.full(Z.size, cx + e), np.tile(w.y2, m), Z.ravel()], 1); w.secw.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); set_attr(w.secw.data, 'dep', np.clip(dep, 0, 1).ravel()); set_attr(w.secw.data, 'tm', np.full(Z.size, t)); w.secw.data.update()
        d = key(t, [(0, 1.1), (18.9, 1.1), (20., -.5), (36.5, -.5), (39, .95), (65, .95)]); top = np.maximum(zbed(w.y3) + d + wave(w.y3) * .6, w.z3 - .02); toe = con_toe(0) if t > 31 else -.6; top = np.where(w.y3 > toe, w.z3 - .02, top); u = np.linspace(0, 1, 4)[:, None]; Z = lerp(top[None], np.minimum(w.z3, top)[None], u)
        w.secd.data.vertices.foreach_set('co', np.stack([np.full(Z.size, cx + e), np.tile(w.y3, 4), Z.ravel()], 1).astype(np.float32).ravel()); set_attr(w.secd.data, 'dep', np.clip((top[None] - Z) / 5, 0, 1).ravel()); set_attr(w.secd.data, 'tm', np.full(Z.size, t)); w.secd.data.update()
        # crack ribbons
        V = np.zeros((400, 3), np.float32); V[:, 2] = -300; k = 0; g = float(ss(28.7, 30.0, t)) if t < 30.4 else 0
        for P, wd in w.cr:
            n = len(P) - 1
            for i in range(n):
                f = np.clip(g * n - i, 0, 1)
                if f <= 0 or k > 396: break
                a, b = P[i], P[i] + (P[i + 1] - P[i]) * f; dv = b - a; nn = np.array([-dv[1], dv[0]]) / (np.linalg.norm(dv) + 1e-6); wa, wb = wd * (1 - i / n * .8), wd * (1 - (i + 1) / n * .8); wa *= g; wb *= g
                for j, q in enumerate((a + nn * wa, a - nn * wa, b - nn * wb, b + nn * wb)): V[k + j] = (cx + .035, q[0], q[1])
                k += 4
        w.crk.data.vertices.foreach_set('co', V.ravel()); w.crk.data.update()
        for o in w.arr:
            i = o['i']; k = float(ss(28.0 + i * .22, 28.5 + i * .22, t)) if t < 31 else 0; k *= 1 - float(ss(30.0, 30.3, t)); setp(o, 'hide_render', k < .02); setp(o, 'scale', (1, k * (1 + .04 * math.sin(7 * t - i)), 1))
        # water inside the pipe as far as the closed gate
        if t > 40.7:
            f = float(ss(43.3, 44.4, t)); y = np.linspace(1.9, lerp(1.9, -7.2, f), 60); a = np.linspace(-1, 1, 6); r_ = PIPE_R - .07; Y, A_ = np.meshgrid(y, a); setp(w.pw, 'hide_render', f <= .01)
            w.pw.data.vertices.foreach_set('co', np.stack([np.full(Y.size, cx + .012), Y.ravel(), PIPE_Z + A_.ravel() * r_], 1).astype(np.float32).ravel()); set_attr(w.pw.data, 'dep', np.clip(.22 - .10 * A_.ravel(), 0, 1)); set_attr(w.pw.data, 'tm', np.full(Y.size, t)); w.pw.data.update()
        else: setp(w.pw, 'hide_render', True)
        setp(w.rack, 'hide_render', t < 41)

    # ----------------------------------------------------------- update
    def update(w, t):
        w.carve(float(ss(CHAN_T[0] - .3, CHAN_T[0] + .9, t)) if t < 30 else 1.); w.upd_water(t)
        for s in STONES:
            o = w.stones[s[0]]; c, rot, vis, st = stone_state(s, t); vis &= w.cut is None; setp(o, 'hide_render', not vis)
            if vis: setp(o, 'location', c); setp(o, 'rotation_euler', (rot[0], rot[1], rot[2] + o['rz']))
        top = key(t, [(17.6, .0), (18.7, 2.3), (19.6, 2.5), (20.3, 3.7), (20.7, 3.9), (21.1, 4.8)]); vis = 17.6 < t < 23.3 and w.cut is None
        for k_, io in enumerate(w.corei):
            setp(io, 'hide_render', not vis)
            if not vis: continue
            P = []; S_ = []
            for (x, y, z, s_, ro, o, u) in w.core:
                if o != k_: continue
                a = max(0, t - WASH - .1 - .35 * (1 - z / 5) - .5 * u); g = float(ss(z - .25, z + .15, top)); P.append((x + a * (u - .5) * 2, y - 6.5 * a, max(z - 5 * a * a, -.1 + s_ * .4) + .4 * (1 - g) * (g > 0))); S_.append([s_ * max(min(1, g * 1.6), .001)] * 3)
            io.data.vertices.foreach_set('co', np.array(P, np.float32).ravel()); set_attr(io.data, 'scl', S_, 'FLOAT_VECTOR'); io.data.update()
        k = float(ss(*CLAY, t))
        for o in w.clay:
            s = o['s']; a = max(0, t - WASH - .4); setp(o, 'hide_render', k < .02 or t > 23.2 or w.cut is not None); setp(o, 'scale', (.68, .62 , 1.42 * k)); setp(o, 'location', (s * 2.11, -.62 - 7 * a * a - 3 * a, .1 + 1.30 * k - 2.5 * a * a)); setp(o, 'rotation_euler', (2.5 * a, .6 * a, s * .2))
        setp(w.key, 'hide_render', not (23.0 < t < 30.6) or w.cut is not None)
        for o in w.blocks:
            a = (t - o['t']) / .28; setp(o, 'hide_render', a < 0 or t > 30.72); h = Vector(o['home']); u = min(max(a, 0), 1); h.z += 1.15 * (1 - u * u * (3 - 2 * u)) if u < 1 else 0
            if t > 30.1: h.z -= (t - 30.1)**2 * 22 if False else 0
            if w.cut is not None and t > 30.1:   # thin wall is taken down, course by course from the top
                c = int(o['home'][2]); setp(o, 'hide_render', t > 30.12 + (MAS_N - 1 - c) * .085)
            setp(o, 'location', h)
        for i, o in enumerate(w.layers): p = con_prog(i, t); setp(o, 'hide_render', p <= .01); setp(o, 'scale', (1, 1, max(p, .01)))
        for i, o in enumerate(w.forms): p = con_prog(i, t); setp(o, 'hide_render', not (0.001 < p and t < CON_T0 + (i + 1) * CON_DT + .22) )
        setp(w.rail, 'hide_render', t < CON_T0 + CON_N * CON_DT + .35)
        w.upd_channel(t); w.upd_machine(t); w.upd_life(t); w.upd_drops(t)
        if w.cut is not None: w.upd_section(t)
        for io, Ro, ph, a in w.sway:
            r_ = Ro.copy(); r_[:, 0] += a * np.sin(1.5 * t + ph); r_[:, 1] += a * .7 * np.sin(1.9 * t + ph * 1.7); set_attr(io.data, 'rot', r_, 'FLOAT_VECTOR'); io.data.update()
        w.light(t)

    def light(w, t):
        k = dusk(t); s = w.sun
        if getattr(w, 'lk', None) == k: return w.lamps_upd(t)
        w.lk = k
        el = math.radians(lerp(52, 7, k**.8)); az = math.radians(lerp(-38, -62, k)) if w.cut is None else math.radians(58)   # sun from front-left (downstream side)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); setp(s, 'rotation_euler', d.to_track_quat('Z', 'Y').to_euler())
        s.data.energy = lerp(4.3, .95, float(ss(0, .85, k))); s.data.color = tuple(lerp(np.array([1., .93, .82]), np.array([1., .50, .30]), k))
        w.wmix.inputs[0].default_value = k; w.bg.inputs[1].default_value = lerp(1.0, .95, k); w.amb.inputs[0].default_value = (*lerp(np.array([.50, .66, .95]), np.array([.34, .36, .52]), k), 1); w.amb.inputs[1].default_value = lerp(1.05, 1.15, k)
        set_haze(lerp(45, 30, k), lerp(900, 850, k), tuple(lerp(np.array([.50, .66, .84]), np.array([.44, .28, .24]), k)), 1.)
        w.lamps_upd(t)

    def lamps_upd(w, t):
        if w.village and t > 56.5:
            for o in w.wins: a = float(ss(o['ton'], o['ton'] + .5, t)); o.color = (a, a, a, 1)
            for o in w.lamps: a = float(ss(o['ton'], o['ton'] + .5, t)); setp(o, 'hide_render', a < .01); o.data.energy = o['e'] * a

def E_near(E, t): return E
