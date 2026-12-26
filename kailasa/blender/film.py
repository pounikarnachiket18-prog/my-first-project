"""Ellora hill, the cut, the crew, the palace: everything around the temple. x: entrance (-) to back wall (+); metres."""
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'village-dam', 'blender')]; os.environ.setdefault('DAM_FLOW', '/nonexistent')
import bpy
from mathutils import Vector
from common import ss, lerp, fbm
from mesh import *
from materials import build_materials, M
import world as dam, props, sculpt as K, human as H, people, temple as TP
X0, X1, YW = -66., 40., 24.4; BX0, BX1, BY = -44.5, 29.5, 15.2                 # the pit; the block left standing between the trenches
PAL = np.array([-300., -30., 30.])                                             # palace balcony
def hill(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); r = ss(26, 70, np.abs(y)); q = x + 26 * r * fbm(x / 90, y / 90, 3, 5) + 9 * r * np.sin(y / 47)
    h = np.interp(q, [-86, -72, -66, -60, -52, -44.5, -30, 0, 16, 40, 90, 200, 500, 900], [0, .0, .05, 5.5, 14, 20, 26.5, 33, 35.5, 37, 39, 46, 90, 130])
    h = h + 4.5 * np.exp(-((np.abs(y) - 60) / 17)**2) * ss(-50, -20, q) + ss(-62, -34, q) * (.9 * fbm(x / 17, y / 17, 3, 8) + (5 * ss(120, 260, np.abs(y)) + 5 * ss(90, 260, x)) * fbm(x / 70, y / 70, 3, 9))
    h = h + .5 * fbm(x / 26, y / 26, 3, 3) * ss(-66, -90, x) + ss(500, 1300, np.hypot(x, y)) * (80 + 130 * fbm(x / 420, y / 420, 4, 61)) * ss(-300, 200, x + np.abs(y) * .6); return h
def _axis(edges, step, lo, hi):
    """grid lines with tight triples at the vertical faces"""
    P = list(np.arange(lo, hi + 1e-6, step)); E = []
    for e, s in edges: P = [p for p in P if abs(p - e) > .42]; E += [e - .16, e + .16] if s == 0 else [e, e + s * .06, e + s * .26]
    return np.array(sorted(P + E))
class Film:
    def __init__(w, shot, trees=5200):
        w.shot = shot; w.cut = None; w.village = False; bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene; build_materials(); w.mats(); people.mats(); dam.World.lights_env(w); w.light('day'); w.crew = []; w.masons = []; w.carr = []; w._z = None
        w.terrain(); w.forest(trees)
        if shot != 'C1' and shot != 'C2': w.temple = TP.Temple(M['stone'], M['carved']); w.court = [TP.big_elephant(w.temple, s * 12.4) for s in (-1, 1)]
        else: w.palace()
        if shot in 'AJ': w.meadow()
        if shot in 'J': w.sign()
        if shot == 'I': w.cascades()
        w.setup_crew()
    # ------------------------------------------------------ look
    def light(w, k):
        el, az, e, col, bg, amb, a2, mix = dict(day=(50, -152, 5.2, (1., .93, .80), 1.1, (.62, .75, .95), 1.35, 0), gold=(38, -160, 5.6, (1., .83, .60), 1.05, (.66, .72, .86), 1.25, 0), trench=(57, -153, 8.5, (1., .92, .78), 1.1, (.74, .76, .86), 3.5, 0), rain=(58, -150, 3.4, (1., .95, .86), 1.1, (.66, .76, .90), 1.9, 0), dusk=(9, 12, 3.6, (1., .46, .18), 1.15, (.50, .36, .44), 1.0, 1))[k]
        el, az = math.radians(el), math.radians(az); d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); w.sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); w.sun.data.energy = e; w.sun.data.color = col; w.sun.data.angle = math.radians(1.)
        w.wmix.inputs[0].default_value = mix; w.bg.inputs[1].default_value = bg; w.amb.inputs[0].default_value = (*amb, 1); w.amb.inputs[1].default_value = a2; set_haze(*dict(day=(120, 2600, (.66, .79, .94), 1.), trench=(120, 2600, (.66, .79, .94), 1.), gold=(110, 2200, (.86, .78, .72), .95), rain=(60, 750, (.72, .80, .86), 1.), dusk=(120, 2400, (.86, .42, .28), .8))[k])
    def mats(w):
        def rock(name, base, dark, sc, age=0., chis=0., strata=0., ao=0.):
            s = Sh(name); p = s.pos(); a = s.img('worn_rock_natural_01', s.scale(p, .16 * sc), box=True); b = s.img('aerial_rocks_02', s.scale(p, .045 * sc), box=True); l = s.math('ADD', s.math('MULTIPLY', s.n('ShaderNodeRGBToBW', {0: a}).outputs[0], 1.7), s.math('MULTIPLY', s.n('ShaderNodeRGBToBW', {0: b}).outputs[0], 1.9)); n = s.noise(p, .22, 4, .62)
            c = s.mix(s.smooth(n, .36, .66), base, dark); z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
            if strata: c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.scale(p, (.03, .03, .42)), 1., 4, .6, dist=.3), .45, .62), strata), c, tuple(v * .55 for v in dark))
            if age: st = s.noise(s.scale(p, (.9, .9, .10)), 1.1, 4, .65); c = s.mix(s.math('MULTIPLY', s.smooth(st, .50, .72), age), c, (.085, .072, .060)); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, .55, 3, .6), .58, .74), age * .45), c, (.16, .17, .085))
            c = s.mix(1., c, s.n('ShaderNodeCombineColor', {i: s.math('ADD', s.math('MULTIPLY', l, .72), .42) for i in range(3)}).outputs[0], 'MULTIPLY'); h = l
            if chis: q = s.n('ShaderNodeTexWave', {'Vector': s.scale(p, (1., 1., 1.)), 'Scale': 1.5, 'Distortion': 5., 'Detail': 2.}, bands_direction='DIAGONAL').outputs[1]; h = s.math('ADD', l, s.math('MULTIPLY', q, chis))
            if ao: o = s.n('ShaderNodeAmbientOcclusion', samples=3, **{'only_local': False}); o.inputs['Distance'].default_value = ao; k = s.smooth(o.outputs['AO'], .92, .30); c = s.mix(s.math('MULTIPLY', k, .78), c, (.050, .034, .024)); c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(p, 2.6, 5, .7), .52, .70), .30), c, (.50, .37, .25))
            wet = s.n('ShaderNodeValue'); wet.name = 'WET'; wet.outputs[0].default_value = 0.; c = s.mix(s.math('MULTIPLY', wet.outputs[0], .5), c, (.05, .045, .040)); rg = s.math('SUBTRACT', .86, s.math('MULTIPLY', wet.outputs[0], .5))
            return s, c, s.bump(h, .75, .05 / sc if sc > 1 else .07), rg, tuple((x + y) * .42 for x, y in zip(base, dark))
        for n, a in (('stone', ((.36, .235, .145), (.235, .160, .108), 1., .55, .15, .12, .55)), ('carved', ((.41, .27, .165), (.29, .195, .13), 2., .35, .10, 0., .22))): s, c, b, rg, si = rock(n, *a); M[n] = s.out(s.bsdf(c, rg, nrm=b, spec=.3), simple=si)
        s, c, b, rg, si = rock('cutrock', (.33, .215, .135), (.20, .140, .098), .8, .30, .5, .55); p = s.pos(); g = s.n('ShaderNodeVectorMath', {0: s.img('aerial_grass_rock', s.scale(p, .07)), 1: (.80, 1.02, .46)}, operation='MULTIPLY').outputs[0]; g = s.mix(1., g, s.attr('gcol', 'Color'), 'MULTIPLY'); c = s.mix(s.smooth(s.math('ADD', s.attr('rock'), s.math('MULTIPLY', s.math('SUBTRACT', s.noise(p, .5, 4, .65), .5), .5)), .35, .6), g, c); M['cutrock'] = s.out(s.bsdf(c, rg, nrm=b, spec=.25), simple=si)
        s = Sh('ehill'); p = s.pos(); n = s.noise(p, .35, 4, .65); r = s.tint(s.img('aerial_rocks_02', s.scale(p, (.04, .04, .05)), box=True), (1.35, 1.05, .80), .8); g = s.n('ShaderNodeVectorMath', {0: s.img('aerial_grass_rock', s.scale(p, .07)), 1: (.80, 1.02, .46)}, operation='MULTIPLY').outputs[0]; g = s.mix(1., g, s.attr('gcol', 'Color'), 'MULTIPLY')
        la = s.n('ShaderNodeVectorMath', {0: s.img('red_laterite_soil_stones', s.scale(p, .12)), 1: (.95, 1.2, 1.1)}, operation='MULTIPLY').outputs[0]; la = s.mix(.45, la, (.36, .26, .17)); c = s.mix(s.smooth(s.math('ADD', s.attr('rock'), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .9)), .38, .62), g, r); c = s.mix(s.smooth(s.math('ADD', s.attr('dirt'), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .8)), .4, .6), c, la); M['ehill'] = s.out(s.bsdf(c, .92, nrm=s.bump(n, .8, .5), spec=.2), simple=(.10, .115, .05))
        s = Sh('people'); M['people'] = s.out(s.bsdf(s.attr('col', 'Color'), .62, spec=.35))
        def simple(name, col, rough=.6, metal=0., emit=None, es=0., haze=True): s = Sh(name); M[name] = s.out(s.bsdf(col, rough, metal, emit=emit, es=es), haze=haze)
        simple('silk', (.42, .015, .03), .45); simple('gold', (.80, .48, .12), .28, 1.); simple('brass', (.78, .50, .16), .22, 1.); simple('rice', (1., .86, .58), .8); simple('ladoo', (.80, .36, .03), .6); simple('dal', (.70, .34, .02), .3); simple('greens', (.10, .22, .03), .5); simple('roti', (.62, .42, .20), .8); simple('flame', (1, .6, .2), .5, emit=(1., .50, .14), es=26., haze=False); simple('crack', (.010, .008, .007), .9); simple('mari', (.85, .33, .01), .6)
        s = Sh('sand'); p = s.pos(); c = s.tint(s.img('worn_rock_natural_01', s.scale(p, .5), box=True), (2.3, 1.35, .80), 1.); M['sand'] = s.out(s.bsdf(c, .6, nrm=s.bump(s.noise(p, 9, 3), .15, .01)), haze=False)
        s = Sh('fall'); uv = s.attr('fuv', 'Vector'); t = s.n('ShaderNodeValue'); t.name = 'T'; q = s.n('ShaderNodeVectorMath', {0: uv, 1: s.n('ShaderNodeCombineXYZ', {1: t.outputs[0]}).outputs[0]}, operation='ADD').outputs[0]; f = s.noise(s.scale(q, (5., .55, 1)), 1.6, 4, .65); ex = s.n('ShaderNodeSeparateXYZ', {0: uv}).outputs[0]; ed = s.smooth(s.math('ABSOLUTE', ex), .5, .18)
        a = s.math('MULTIPLY', s.smooth(f, .40, .60), ed); d = s.n('ShaderNodeBsdfDiffuse', {0: (.92, .95, .97, 1)}).outputs[0]; tr = s.n('ShaderNodeBsdfTransparent').outputs[0]; M['fall'] = s.out(s.n('ShaderNodeMixShader', {0: s.math('MULTIPLY', a, .92), 1: tr, 2: d}).outputs[0])
        s = Sh('dust'); lw = s.n('ShaderNodeLayerWeight', {0: .5}).outputs[1]; al = s.n('ShaderNodeObjectInfo').outputs['Alpha']; k = s.math('MULTIPLY', s.math('POWER', s.math('SUBTRACT', 1., lw), 1.6), s.math('MULTIPLY', al, s.smooth(s.noise(s.pos(), 1.8, 4, .6), .3, .7))); M['dust'] = s.out(s.n('ShaderNodeMixShader', {0: k, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (.62, .50, .37, 1), 1: .8}).outputs[0]}).outputs[0])
    # ------------------------------------------------------ ground
    def terrain(w):
        gc = lambda X, Y: lerp(np.array([.62, .92, .42]), np.array([1.25, 1.18, .60]), ss(.3, .7, np.clip(.5 + .5 * fbm(X * .035, Y * .035, 4, 12), 0, 1))[..., None])
        def ax(lo, hi, holes, st, g, mx):
            """fine near the pit, coarser away; exact lines on the pit edge"""
            a, b = holes; P = list(np.arange(a, b + .01, (b - a) / round((b - a) / st)))
            s = st; x = b
            while x < hi: s = min(s * g, mx); x += s; P.append(x)
            s = st; x = a
            while x > lo: s = min(s * g, mx); x -= s; P.append(x)
            return np.array(sorted(P))
        xs = ax(-900, 2300, (X0, X1), 1.3, 1.022, 45.); ys = ax(-1700, 1700, (-YW, YW), 1.3, 1.022, 45.); X, Y = np.meshgrid(xs, ys); Z = hill(X, Y); gy, gx = np.gradient(Z, ys, xs); sl = np.hypot(gx, gy); rk = np.clip(ss(.55, 1.05, sl) + .35 * fbm(X / 13, Y / 13, 3, 9) * ss(.3, .6, sl), 0, 1)
        F = grid_faces(len(ys), len(xs)); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); c = V[F].mean(1); F = F[~((c[:, 0] > X0) & (c[:, 0] < X1) & (np.abs(c[:, 1]) < YW))]
        dirt = ss(9, 5, np.abs(Y - 3 * np.sin(X / 17))) * ss(-58, -70, X) * (w.shot not in ('A', 'B', 'D', 'C1', 'C2')); dirt = np.maximum(dirt, (w.shot == 'G') * ss(34, 22, np.hypot(X + 92, Y + 4)))
        w.hillo = raw_mesh('hill', V, F, M['ehill'], True, {'rock': (rk.ravel(), 'FLOAT'), 'dirt': (dirt.ravel(), 'FLOAT'), 'gcol': (gc(X, Y).reshape(-1, 3), 'FLOAT_COLOR')})
        st = .42; w.cx = _axis([(X0, 1), (X1, -1), (BX0, 0), (BX1, 0)], st, X0, X1); w.cy = _axis([(-YW, 1), (YW, -1), (-BY, 0), (BY, 0)], st, -YW, YW); X, Y = np.meshgrid(w.cx, w.cy); w.CX, w.CY = X, Y; w.H0 = hill(X, Y)
        w.rimg = (np.isclose(X, X0) | np.isclose(X, X1) | np.isclose(np.abs(Y), YW)); w.rim2 = (np.abs(X - X0 - .06) < .01) | (np.abs(X - X1 + .06) < .01) | (np.abs(np.abs(Y) - YW + .06) < .01); w.blk = (X > BX0) & (X < BX1) & (np.abs(Y) < BY); w.zs = np.where(X < BX0, 3, np.where(Y < -BY, 0, np.where(Y > BY, 1, 2)))          # 0 south, 1 north, 2 back, 3 front
        w.rough = .55 * fbm(X / 3.1, Y / 3.1, 3, 41) + 1.1 * (np.floor(2.2 * fbm(X / 9, Y / 9, 2, 44) + .5) * .5); w.rs = .10 * fbm(X / 2., Y / 2., 3, 47); w.HL = hill(np.clip(X, None, None), Y)
        w.co = raw_mesh('cut', np.stack([X.ravel(), Y.ravel(), w.H0.ravel()], 1), grid_faces(len(w.cy), len(w.cx)), M['cutrock'], False, {'rock': (np.zeros(X.size), 'FLOAT'), 'gcol': (gc(X, Y).reshape(-1, 3), 'FLOAT_COLOR')})
    def carve(w, tr, L, rf=1.):
        """tr: progress of the south, north, back trenches and the front (0..1); L: top of the block"""
        k = (tuple(np.round(tr, 4)), round(L, 3))
        if k == w._z: return
        w._z = k; from scipy.ndimage import maximum_filter
        p = np.array(tr)[w.zs]; tz = np.where(p > 0, (w.H0.max() + 1) * (1 - p) + (w.rough + .3) * np.clip(4 * (1 - p), 0, 1) * (p < 1) + w.rs * .5, 99.); tz = np.minimum(w.H0, tz); bz = np.minimum(w.H0, L + w.rough * rf * min(1, L / 5) + w.rs) if L > .02 else w.rs * .4
        Z = np.where(w.blk, bz, tz); Z = np.where(w.rimg | w.rim2, w.H0, Z); d = (w.H0 - Z) > .35; rk = maximum_filter(d.astype(np.float32), 3) * ~w.rimg; rk[(w.CX < X0 + .6) & (w.H0 < 2.5)] = 1.; w.Z = Z; w.co.data.vertices.foreach_set('co', np.stack([w.CX.ravel(), w.CY.ravel(), Z.ravel()], 1).astype(np.float32).ravel()); set_attr(w.co.data, 'rock', rk.ravel()); w.co.data.update()
    def ground(w, x, y):
        if X0 < x < X1 and abs(y) < YW: i = int(np.clip(np.searchsorted(w.cx, x), 1, len(w.cx) - 1)); j = int(np.clip(np.searchsorted(w.cy, y), 1, len(w.cy) - 1)); u = (x - w.cx[i - 1]) / (w.cx[i] - w.cx[i - 1]); v = (y - w.cy[j - 1]) / (w.cy[j] - w.cy[j - 1]); Z = w.Z; return float((Z[j - 1, i - 1] * (1 - u) + Z[j - 1, i] * u) * (1 - v) + (Z[j, i - 1] * (1 - u) + Z[j, i] * u) * v)
        return float(hill(x, y))
    def forest(w, n):
        T = [props.tree(f'tree{i}', i + 1, H, W, M[m], M['bark'], k, lo, ls) for i, (H, W, m, k, lo, ls) in enumerate(((8., 7., 'leaf', 1500, 12, .56), (9.5, 6., 'leaf2', 1400, 11, .54), (7., 7.6, 'leaf2', 1500, 13, .56), (11., 6.6, 'leaf', 1600, 13, .58)))]; B = [props.tree(f'bush{i}', 20 + i, 1.7, 2.2, M['bushleaf'], M['bark'], 500, 6, .24, False) for i in range(2)]
        for o in T + B: o.location = (0, 0, -900)
        q = np.random.RandomState(8); m = n * 9; R = 1300 * q.rand(m)**.75; a = q.uniform(0, 6.283, m); x, y = R * np.cos(a), R * np.sin(a); f = fbm(x / 60, y / 60, 3, 77); near = (x > X0 - 22) & (x < X1 + 13) & (np.abs(y) < YW + 9); lane = (np.abs(x - 6) < 16) & (y < 0) & (y > -165); plain = (x < X0) & (np.abs(y) < 60) & (x > -190); e = 2.; sl = np.hypot(hill(x + e, y) - hill(x - e, y), hill(x, y + e) - hill(x, y - e)) / 4
        ok = ~near & ~lane & ~plain & (f + q.uniform(-.35, .35, m) > .02) & (sl < .8) & (np.hypot(x - PAL[0], y - PAL[1]) > 30) & ~((x < -200) & (np.abs(y - PAL[1] - (x - PAL[0]) * .3) < 60) & (x > PAL[0])); i = np.where(ok)[0][:n]; x, y = x[i], y[i]; k = q.randint(0, 4, len(i)); s = q.uniform(.6, 1.15, len(i))
        for j, o in enumerate(T): b = k == j; instancer(f'fo{j}', o, np.stack([x[b], y[b], hill(x[b], y[b]) - .3], 1), np.stack([0 * x[b], 0 * x[b], q.uniform(0, 6.28, b.sum())], 1), s[b])
        m = 5200; x, y = q.uniform(-150, 190, m), q.uniform(-210, 210, m); near = (x > X0 - 4) & (x < X1 + 1.6) & (np.abs(y) < YW + 1.8); f = fbm(x / 22, y / 22, 3, 71); b = ~near & (f + q.uniform(-.3, .3, m) > .12) & ~((x < X0) & (np.abs(y) < 30)) & ~((np.abs(x - 6) < 5) & (y < -20) & (y > -135)); x, y = x[b], y[b]; k = q.randint(0, 2, len(x)); s = q.uniform(.45, 1.15, len(x))
        for j, o in enumerate(B): b = k == j; instancer(f'bu{j}', o, np.stack([x[b], y[b], hill(x[b], y[b]) - .1], 1), np.stack([0 * x[b], 0 * x[b], q.uniform(0, 6.28, b.sum())], 1), s[b])
    def meadow(w):
        q = np.random.RandomState(3); V, F = [], []
        for i in range(26): a = q.uniform(0, 6.283); r = .30 * q.rand()**.5; c = np.array([r * math.cos(a), r * math.sin(a), 0]); h = q.uniform(.28, .62); b = q.uniform(0, 6.283); t = np.array([math.cos(b), math.sin(b), 0]); l = np.array([-t[1], t[0], 0]) * q.uniform(.08, .28); n = len(V); V += [c - t * .013, c + t * .013, c + t * .010 + l * .4 + [0, 0, h * .6], c - t * .010 + l * .4 + [0, 0, h * .6], c + l + [0, 0, h]]; F += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4, n + 4)]
        mb = MB(); mb.add(V, [f if f[2] != f[3] else f[:3] for f in F], M['grassblade']); o = mb.obj('tuft'); o.location = (0, 0, -900); m = 52000; y = -24.8 - 112 * q.rand(m)**1.; x = 6 + q.normal(size=m) * 11; s = q.uniform(.7, 1.5, m) * (1 + .5 * fbm(x / 6, y / 6, 2, 4)); instancer('meadow', o, np.stack([x, y, hill(x, y) - .03], 1), np.stack([0 * x, 0 * x, q.uniform(0, 6.28, m)], 1), s)
        fl = MB(); [fl.lathe((.1 * math.cos(i * 2.1), .1 * math.sin(i * 2.1), .42 + .05 * (i % 3)), (.1 * math.cos(i * 2.1), .1 * math.sin(i * 2.1), 1), [(0, .012), (.03, .045), (.05, .02)], M['flower_y'], 7, False) for i in range(4)]; o = fl.obj('flw'); o.location = (0, 0, -900); m = 1500; y = -25 - 108 * q.rand(m); x = 6 + q.normal(size=m) * 10; b = fbm(x / 9, y / 9, 2, 14) > .05; x, y = x[b], y[b]; instancer('flowers', o, np.stack([x, y, hill(x, y)], 1), np.zeros((len(x), 3)), np.ones(len(x)) * 1.2)
    def sign(w):
        import branding
        for o in branding.sign('board', (0, 0, 2.2), 2.6, M, posts=1.5): o.matrix_world = Matrix.Translation((-58, 4.7, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')
    # ------------------------------------------------------ people
    def person(w, key, meshes):
        o = bpy.data.objects.new(key, meshes[0]); w.sc.collection.objects.link(o); return o
    def poses(w, kind, look):
        k = f'{kind}{look}'; w._p = getattr(w, '_p', {})
        if k not in w._p:
            f = dict(stand=lambda i: H.mason(i, look), floor=lambda i: H.mason(i, look, True), load=lambda i: H.carrier(i, look), free=lambda i: H.carrier(i, look, False))[kind]; L = [people.mesh(f'{k}_{i}', f(i)) for i in ([0] if w.shot == 'F' else range(H.NC_ if kind in ('stand', 'floor') else H.NW))]
            w._p[k] = L
        return w._p[k]
    def add_mason(w, x, y, a, kind='floor', look=None, ph=None, per=.95): n = len(w.crew); look = n % 4 if look is None else look; P = w.poses(kind, look); w.crew.append(dict(o=w.person(f'mason{n}', P), P=P, x=x, y=y, a=a, ph=(n * .377) % 1 if ph is None else ph, per=per * (1 + .13 * math.sin(n * 5.1)), t='m'))
    def add_walk(w, path, s0, load, look): P = w.poses('load' if load else 'free', look); path = np.array(path, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; w.crew.append(dict(o=w.person(f'walk{len(w.crew)}', P), P=P, path=path, d=d, s0=s0, t='w'))
    def setup_crew(w):
        q = np.random.RandomState(12); s = w.shot
        if s == 'D':
            for i in range(54): side = i % 3; x, y = (q.uniform(-38, 27), -q.uniform(17, 23)) if side == 0 else (q.uniform(-38, 27), q.uniform(17, 23)) if side == 1 else (q.uniform(31, 38.5), q.uniform(-20, 20)); w.add_mason(x, y, q.uniform(0, 6.28))
            for j, (p, m) in enumerate((([(-36, -27.5), (0, -27), (34, -27.5)], 9), ([(26, -9), (-34, -8)], 8), ([(-34, 6), (26, 7)], 8), ([(33, -24.9), (-38, -26)], 8))): [w.add_walk(p, i * 7.6 + j, bool(j % 2), (i + j) % 4) for i in range(m)]
        if s == 'E1':
            for i in range(30): a = q.uniform(math.pi * .75, math.pi * 1.85); r = q.uniform(9.6, 14.); x, y = 16 + r * math.cos(a), max(-14.2, r * math.sin(a)); w.add_mason(x, y, a + math.pi + q.uniform(-.5, .5))
        if s == 'E2':
            for i in range(40): x, y = q.uniform(-32, 2), -q.uniform(14.15, 14.9) if i % 2 else 0; (w.add_mason(x, -q.uniform(11.4, 14.8), q.uniform(0, 3.1)) if x < -15.5 or i % 2 else None) if x > -20.5 or x < -30 else w.add_mason(x, -q.uniform(5.6, 9.), q.uniform(0, 6.2))
        if s == 'E3':
            for i in range(26): w.add_mason(q.uniform(6, 30) if i % 4 else q.uniform(2.6, 6), -q.uniform(16.2, 21.) if i % 4 else -q.uniform(13.4, 14.8), math.pi / 2 + q.uniform(-.7, .7), 'floor' if i % 3 else 'stand')
            for i in range(9): w.add_walk([(31, -18.6 - .5 * (i % 2)), (-40, -19.6)], 4 + i * 5.4, True, i % 4); w.add_walk([(-40, -21.6), (31, -21.4)], 3 + i * 6.1, False, (i + 2) % 4)
        if s == 'F': w.add_mason(-36.34, -13.34, math.pi / 2, 'stand', 0, 0., 1.)
        if s == 'G':
            out = [(-20, -20), (-46, -18), (-62, -9), (-80, -7), (-97, -13)]; back = [(-99, -9), (-82, -2), (-63, -4), (-46, -14.5), (-20, -16.6)]
            for i in range(34): w.add_walk(out, i * 2.55 + q.uniform(-.3, .3), True, i % 4)
            for i in range(26): w.add_walk(back, i * 3.3 + q.uniform(-.4, .4), False, (i + 1) % 4)
            for i in range(26): w.add_mason(q.uniform(-41, -30), -q.uniform(3, 14.4), q.uniform(0, 6.28))
            r = np.random.RandomState(5); mb = MB(); n = 900; h = r.rand(n)**.6; a = r.uniform(0, 6.28, n); R = 11 * (1 - h) + r.uniform(-.5, .5, n); 
            for i in range(n): d = r.uniform(.35, 1.1); mb.box((0, 0, 0), (d, d * r.uniform(.6, 1), d * r.uniform(.5, .9)), M['carved'], 0, Matrix.Translation((-108 + R[i] * math.cos(a[i]), -16 + R[i] * math.sin(a[i]), 6 * h[i] + .1)) @ Matrix.Rotation(r.uniform(0, 6), 4, r.normal(size=3)))
            mb.obj('heap', bevel=.05); m = raw_mesh('heapcore', *cone_mesh((-108, -16, -.2), 11, 6), M['cutrock'], True)
        if s in ('E1', 'E2', 'D', 'G', 'E3'):          # loose blocks lying on the working surface
            r = np.random.RandomState(9); mb = MB(); V = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.4, .4)]) * r.uniform(.7, 1.2, (8, 3)); mb.add(V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], M['carved']); o = mb.obj('chunk', bevel=.08); o.location = (0, 0, -900)
            if s == 'D': n = 260; x = r.uniform(-42, 39, n); y = r.uniform(16, 23.4, n) * r.choice([-1, 1], n); b = x > 30.5; y[b] = r.uniform(-22, 22, b.sum())
            elif s == 'E1': n = 170; a = r.uniform(0, 6.28, n); d = r.uniform(9, 16, n); x, y = 16 + d * np.cos(a), np.clip(d * np.sin(a), -14.6, 14.6)
            elif s == 'E3': n = 130; x, y = r.uniform(-10, 32, n), -r.uniform(14.4, 23, n)
            else: n = 170; x, y = r.uniform(-43, 6, n), -r.uniform(11.4, 14.8, n); b = r.rand(n) < .4; x[b] = r.uniform(-35.5, -30, b.sum()); y[b] = r.uniform(-14, 14, b.sum())
            w.rk = np.stack([x, y], 1); w.rko = instancer('chunks', o, np.c_[w.rk, np.zeros(n)], r.uniform(0, 6, (n, 3)), r.uniform(.18, .75, n))
        if s == 'F': w.accident()
        if s == 'H':
            for x, y, z, e in ((-10, -21.5, 9, 420), (-1, -22.5, 7, 520)): l = bpy.data.lights.new('fill', 'AREA'); l.energy = e; l.size = 4; l.color = (1., .86, .66); o = bpy.data.objects.new('fill', l); o.location = (x, y, z); o.rotation_euler = (Vector((x + 1, -12, 2.6)) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); w.sc.collection.objects.link(o)
    def accident(w):
        TX = np.array([-33.6 - 2.243 * 1.22, -12.4, .55 + TP.CUT * 1.22]); w.TX = TX; r = np.random.RandomState(2); w.cr = []
        for sgn in (-1, 1):
            a = -math.pi / 2 + sgn * np.linspace(0, math.pi * .98, 13); R = .165 * 1.22 + .004; z = TX[2] + np.r_[0, r.uniform(-.035, .035, 12)]
            for i in range(12): mb = MB(); P = [(TX[0] + R * math.cos(a[i + j]), TX[1] + R * math.sin(a[i + j]), z[i + j]) for j in (0, 1)]; mb.tube([P[0], (np.array(P[0]) + P[1]) / 2 + [0, 0, .008], P[1]], [.009, .012, .008], M['crack'], 5); w.cr.append((i / 12, mb.obj('crk')))
        for j in range(7):
            P = [np.array([TX[0] + R * math.cos(-1.57 + (j - 3) * .5), TX[1] + R * math.sin(-1.57 + (j - 3) * .5), TX[2]])]; up = 1 if j % 2 else -1
            for q in range(4): ang = math.atan2(P[-1][1] - TX[1], P[-1][0] - TX[0]) + r.uniform(-.2, .2); P.append(np.array([TX[0] + (R + .006) * math.cos(ang), TX[1] + (R + .006) * math.sin(ang), P[-1][2] + up * .06]))
            mb = MB(); mb.tube(P, [.007, .006, .004, .003, .001], M['crack'], 5); w.cr.append((.35 + .08 * j, mb.obj('crk')))
        w.chip = []; w.dst = []
        for i in range(46): mb = MB(); d = r.uniform(.012, .05); mb.box((0, 0, 0), (d, d * .7, d * .5), M['carved']); w.chip.append((mb.obj('chip'), r.normal(size=3), r.rand(), r.uniform(0, 6, 3)))
        for i in range(16): mb = MB(); mb.lathe((0, 0, -1), (0, 0, 1), [(1 - math.cos(q), math.sin(q)) for q in np.linspace(.05, 3.09, 10)], M['dust'], 16, False); w.dst.append((mb.obj('puff'), r.normal(size=3), r.rand()))
    def upd_accident(w, t, hits, tb):
        """hits: times of the blows, tb: the blow that breaks the trunk"""
        g = (t - tb) / .42; [setattr(o, 'hide_render', not (g > k)) for k, o in w.cr]; tf = tb + .62; f = max(0, t - tf); T = w.TX; e = w.court[0]; z = min(.5 * 9.81 * f * f, (.36)); land = math.sqrt(2 * (.36) / 9.81); g2 = max(0, f - land); tilt = 1.42 * float(ss(0, .42, g2)); piv = Vector((T[0], T[1], .62))
        Mx = Matrix.Translation((-.10 * float(ss(0, .4, g2)), 0, 0)) @ Matrix.Translation(piv) @ Matrix.Rotation(-tilt, 4, 'Y') @ Matrix.Translation(-piv) @ Matrix.Translation((0, 0, -z + .13 * float(ss(0, .4, g2)))); e[1].matrix_world = Mx; e[3].matrix_world = Mx
        for i, (o, d, u, ro) in enumerate(w.chip):
            h = [x for x in hits if x <= t]; big = i % 2 == 0 and t > tf; t0 = tf if big else (h[-1] if h else -9); a = t - t0 - .0; o.hide_render = not (0 < a < 1.6); s = 1.5 if big else 1.; v = np.array([d[0] * .8, -.5 - abs(d[1]) * .7, 1.0 + abs(d[2]) * .8]) * s; p = T + np.array([0, -.2, 0]) + v * a - np.array([0, 0, 4.9 * a * a]); fl = .62 if p[1] > -13.8 else .05; p[2] = max(p[2], fl); o.location = p; o.rotation_euler = ro * (1 + 3 * min(a, .6))
        for i, (o, d, u) in enumerate(w.dst):
            a = t - (tf + land); o.hide_render = not (0 < a < 2.6); s = (.08 + .30 * (1 - math.exp(-2.2 * max(a, 0)))) * (.7 + .6 * u); o.scale = (s, s, s * .7); o.location = T * [1, 1, 0] + [d[0] * .5 * (1 - math.exp(-2 * max(a, 0))), d[1] * .5 * (1 - math.exp(-2 * max(a, 0))), .62 + s * .4]; o.color = (1, 1, 1, .55 * math.exp(-1.3 * max(a, 0)))
    def cascades(w):
        r = np.random.RandomState(6); w.fz = M['fall'].node_tree.nodes['T']
        for x, y, nx, ny, wd in [(40, -13, -1, 0, 3.4), (40, 6, -1, 0, 4.4), (40, 17, -1, 0, 1.3), (22, 24.4, 0, -1, 3.2), (3, 24.4, 0, -1, 4.2), (-14, 24.4, 0, -1, 1.4), (30, -24.4, 0, 1, 1.6)]:
            z0 = float(hill(x, y)) + .05; n = 26; k = 7; s = np.linspace(0, 1, n); V = []; U = []
            for i, u in enumerate(s):
                d = -1.0 + 1.9 * min(u * 14, 1) + .5 * u if i else -1.2; z = z0 + .1 - (0 if i < 2 else (u - s[1]) * (z0 + .1)); ww = wd * (1 + .5 * u)
                for j in range(k): c = (j / (k - 1) - .5); off = d - .25 * abs(c) + .12 * math.sin(9 * c + 5 * u); V.append((x + nx * off + (0 if nx else c * ww), y + ny * off + (0 if ny else c * ww), max(z, .05))); U.append((c, u * z0 / 6 + x, 0))
            raw_mesh('fallw', V, grid_faces(n, k), M['fall'], True, {'fuv': (np.array(U), 'FLOAT_VECTOR')})
        for n in ('stone', 'carved', 'cutrock'): M[n].node_tree.nodes['WET'].outputs[0].default_value = .55
    # ------------------------------------------------------ palace
    def palace(w):
        S, G = M['sand'], M['gold']; P = PAL; mb = MB(); T = Matrix.Translation(P); f = lambda *a, **k: mb.box(*a, M=T, **k)
        f((-2.2, 0, -.2), (7.6, 9, .4), S); f((1.35, 0, .06), (.42, 9, .12), S); f((1.35, 0, .98), (.40, 9, .13), S); f((1.35, 0, .88), (.28, 9, .08), S)
        for i in range(31): y = -4.5 + i * .3; mb.lathe(P + [1.35, y, .1], P + [1.35, y, 1], [(0, .06), (.08, .07), (.14, .035), (.34, .062), (.5, .03), (.62, .055), (.7, .065), (.76, .05)], S, 10, False)
        for y in (-1.75, 1.75, -4.4, 4.4):
            mb.lathe(P + [1.3, y, 0], P + [1.3, y, 1], [(0, .30), (.18, .30), (.22, .24), (.40, .27), (.46, .19), (1.2, .175), (1.25, .20), (1.32, .17), (2.2, .155), (2.25, .20), (2.33, .17), (2.42, .24), (2.60, .30), (2.66, .30)], S, 24, False); [mb.lathe(P + [1.3, y, z], P + [1.3, y, z + 1], [(0, .19), (.03, .205), (.06, .19)], G, 24, False) for z in (.50, 1.28, 2.18)]
        for c in (-3.075, 0, 3.075):                                         # cusped arches
            hw = 1.60 if c == 0 else 1.2; Y = np.linspace(-hw, hw, 73); base = lambda u: 2.62 + .92 * (1 - abs(u)**2.2)**.62; Z = np.array([base(y / hw) - .10 * abs(math.sin((y / hw + 1) * 4.5 * math.pi)) for y in Y]); V = [(P[0] + dx, P[1] + c + y, P[2] + z) for dx in (1.16, 1.44) for y, z in list(zip(Y, Z)) + [(y, 4.3) for y in Y]]; n = 73; F = [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)] + [(2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1) for i in range(n - 1)] + [(i, 2 * n + i, 2 * n + i + 1, i + 1) for i in range(n - 1)]; mb.add(V, F, S); mb.tube([(P[0] + 1.15, P[1] + c + y, P[2] + z + .10) for y, z in zip(Y, Z)], .016, G, 6)
        f((-2.2, 0, 4.4), (7.8, 9.4, .3), S); f((1.75, 0, 4.2), (1.2, 9.4, .10), S)
        for s in (-1, 1):                                                  # tied silk curtains
            for j in range(9): y = s * (1.60 - j * .05); mb.tube([P + [1.02 + .03 * (j % 2), s * (1.62 - j * .085), 3.5], P + [1.02 + .03 * (j % 2), s * (1.60 - j * .06), 2.5], P + [1.02, s * (1.60 - j * .022), 1.62], P + [1.02 + .02 * (j % 2), s * (1.62 - j * .035), 1.0], P + [1.02 + .03 * (j % 2), s * (1.64 - j * .045), .06]], [.045, .042, .028, .038, .046], M['silk'], 8)
            mb.torus(P + [1.02, s * 1.52, 1.62], (0, 0, 1), .13, .025, G, 20, 8)
        x = np.linspace(-1.6, 1.6, 90)
        for i, y in enumerate(x): z = 3.02 - .26 * abs(math.sin((y / 1.6 + 1) * math.pi * 1.5)); mb.lathe(P + [1.08, y, z - .035], P + [1.08, y, z + 1], [(0, .012), (.02, .034), (.05, .034), (.07, .012)], M['mari'] if i % 5 else M['rice'], 7, False)
        mb.obj('palace', bevel=.012); w.fl = []
        def lamp(c, s=1.):
            m = MB(); c = P + np.array(c, float); m.lathe(c, c + [0, 0, 1], [(0, .02 * s), (.01 * s, .045 * s), (.04 * s, .075 * s), (.045 * s, .066 * s), (.02 * s, .03 * s)], M['brass'], 18, False); m.obj('diya'); m = MB(); m.lathe((0, 0, 0), (0, 0, 1), [(0, .003), (.012, .013), (.03, .012), (.055, .005), (.07, .0008)], M['flame'], 10, False); o = m.obj('flame'); o.location = c + np.array([0, 0, .045 * s]); l = bpy.data.lights.new('d', 'POINT'); l.energy = 2.4 * s; l.color = (1., .52, .18); l.shadow_soft_size = .03; q = bpy.data.objects.new('d', l); q.location = c + np.array([-.03, 0, .16 * s]); w.sc.collection.objects.link(q); w.fl.append((o, l, l.energy))
        for y in (-1.25, -1.0, 1.0, 1.25): lamp((1.33, y, 1.045))
        TB = P + np.array([.52, -.86, 0]); m = MB(); m.box(TB + [0, 0, .40], (.62, .82, .06), M['wood_dark']); m.box(TB + [0, 0, .355], (.54, .74, .05), G); [m.lathe(TB + [a * .25, b * .34, 0], TB + [a * .25, b * .34, 1], [(0, .03), (.05, .04), (.1, .025), (.2, .04), (.33, .03)], M['wood_dark'], 12, False) for a in (-1, 1) for b in (-1, 1)]; m.obj('chowki', bevel=.008); C = TB + np.array([0, .04, .43]); m = MB(); m.lathe(C, C + [0, 0, 1], [(0, .19), (.004, .215), (.03, .235), (.034, .232), (.01, .212), (.008, .0)], M['brass'], 48, False)
        rg = np.random.RandomState(1)
        for i in range(520): a, d = rg.uniform(0, 6.28), .068 * rg.rand()**.5; z = .012 + .052 * (1 - (d / .07)**2); q = C + [-.02 + d * math.cos(a), .01 + d * math.sin(a), z]; b = rg.uniform(0, 6.28); m.tube([q - np.array([.006 * math.cos(b), .006 * math.sin(b), 0]), q, q + np.array([.006 * math.cos(b), .006 * math.sin(b), .001])], [.0012, .0026, .0012], M['rice'], 5)
        m.lathe(C + [-.02, .01, .01], C + [-.02, .01, 1], [(0, .068), (.02, .058), (.04, .035), (.05, .002)], M['rice'], 20, False)
        for a, mt in ((.5, 'dal'), (1.45, 'greens'), (2.4, 'ladoo')): q = C + np.array([.145 * math.cos(a), .145 * math.sin(a), .01]); m.lathe(q, q + [0, 0, 1], [(0, .030), (.006, .042), (.045, .052), (.045, .048), (.036, .046), (.036, 0)], M['brass'], 24, False); m.cyl(q + [0, 0, .030], q + [0, 0, .038], .0465, M[mt], 24)
        for i, (a, b, z) in enumerate(((-.10, -.10, .032), (-.05, -.125, .032), (-.085, -.055, .032), (-.078, -.095, .078))): ell_(m, C + np.array([a, b, z]), .030, M['ladoo'])
        for i in range(3): q = C + np.array([.075 + .008 * i, -.105 + .006 * i, .014 + .005 * i]); m.lathe(q, q + [0, 0, 1], [(0, .055), (.003, .060), (.005, .055), (.006, 0)], M['roti'], 24, False)
        q = TB + np.array([.17, .30, .43]); m.lathe(q, q + [0, 0, 1], [(0, .03), (.01, .035), (.06, .05), (.10, .045), (.13, .025), (.15, .03), (.155, .038)], M['brass'], 24, False); m.obj('thali'); lamp((.36, -1.16, .43), 1.1); w.q = []
        w.q = [people.mesh(f'q{i}', H.queen(i)) for i in range(8)]
        w.qo = bpy.data.objects.new('queen', w.q[0]); w.sc.collection.objects.link(w.qo); w.qo.location = P + [.90, .12, 0]
    # ------------------------------------------------------ per frame
    def update(w, t, st):
        w.carve(st.get('tr', (0, 0, 0, 0)), st.get('L', 60.)); fin = st.get('fin', False)
        if hasattr(w, 'temple'):
            for o in w.sc.objects:
                if o.name.startswith('late'): o.hide_render = not fin
                if o.name.startswith(('court_el_t', 'cap_t')): o.hide_render = not (w.shot == 'F' and o in (w.court[0][1], w.court[0][3]))
        for c in w.crew:
            if c['t'] == 'm':
                u = (t / c['per'] + c['ph']) % 1; d = c['P'][int(u * H.NC_) % len(c['P'])]; x, y, a = c['x'], c['y'], c['a']
                if w.shot == 'F': o = c['o'].data; d = people.mesh('hero', H.mason_raw(st['pose'] * H.NC_, 0, False, .008)); c['P'][0] = d; c['o'].data = d; bpy.data.meshes.remove(o)
                z = .6 if w.shot == 'F' else w.ground(x, y)
            else:
                s = (c['s0'] + 1.25 * t) % c['d'][-1]; x, y = (float(np.interp(s, c['d'], c['path'][:, i])) for i in (0, 1)); q = [float(np.interp(min(s + .8, c['d'][-1]), c['d'], c['path'][:, i])) - float(np.interp(max(s - .8, 0), c['d'], c['path'][:, i])) for i in (0, 1)]; a = math.atan2(q[1], q[0]); z = w.ground(x, y); d = c['P'][int(s / 1.32 * H.NW) % H.NW]
            o = c['o']; o.location = (x, y, z); o.rotation_euler = (0, 0, a)
            if o.data != d: o.data = d
        if hasattr(w, 'rko'): z = np.array([w.ground(*p) for p in w.rk]); w.rko.data.vertices.foreach_set('co', np.c_[w.rk, z + .06].astype(np.float32).ravel()); w.rko.data.update()
        if w.shot == 'F': w.upd_accident(t, st['hits'], st['tb'])
        if hasattr(w, 'fz'): w.fz.outputs[0].default_value = -t * 2.2 % 100
        if hasattr(w, 'qo'):
            w.qo.data = w.q[int(t * 3.0) % 8]
            for i, (o, l, e) in enumerate(w.fl): k = 1 + .12 * math.sin(t * 9 + i * 2.1) + .07 * math.sin(t * 17 + i); o.scale = (1, 1, k); l.energy = e * k
def ell_(m, c, r, mat): m.lathe(c - [0, 0, r], c + [0, 0, r], [(r * (1 - math.cos(q)), r * math.sin(q)) for q in np.linspace(.05, 3.09, 9)], mat, 14, False)
def cone_mesh(c, r, h, n=40): a = np.arange(n) * 2 * np.pi / n; return np.vstack([np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(n, c[2])], [(c[0], c[1], c[2] + h)]]), np.array([(i, (i + 1) % n, n) for i in range(n)])
