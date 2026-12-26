"""Konkan Railway set in metres. x = along the track (Roha side -, Mangaluru side +), y = inland + / Arabian Sea -, z = up (sea level about 0, rails at TZ).
One continuous piece of country: station plateau, laterite cutting, the 424 m x 64 m Panval viaduct, then four ridges with tunnels and bridges between them."""
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from common import ss, lerp, fbm
from mesh import *
from materials import build_materials, M
import props
SIGN = os.path.join(HERE, '..', 'assets', 'signs') + '/'
TZ = 64.; FZ = TZ - 1.15                 # rail level, formation (ground) level under the ballast
VX = 212.                                # viaduct from -VX to VX
PIERS = [-172. + 43. * i for i in range(9)]
TUN = [(258., 436.), (506., 642.), (714., 860.), (930., 1190.)]
CUT = (-500., -300.)
STN = (-900., -575.)
K_ = np.array([(-1600, 58), (-1000, 60), (-930, FZ), (-560, FZ), (-520, 70), (-480, 87), (-330, 87), (-285, 68), (-228, FZ), (-207, 57), (-120, 23), (-60, 8), (-28, 2), (-16, -3.5), (16, -3.5), (30, 2), (60, 9), (120, 25), (207, 57), (226, FZ), (252, 66), (290, 112), (340, 132), (400, 118), (428, 84), (437, 62), (447, 42), (465, 26), (490, 28), (504, 62), (514, 82), (545, 118), (590, 124), (630, 90), (643, 62), (656, 40), (680, 24), (700, 28), (713, 62), (722, 84), (760, 126), (820, 133), (850, 90), (861, 62), (875, 38), (895, 24), (915, 30), (929, 62), (938, 86), (990, 132), (1100, 142), (1200, 105), (1600, 92), (2400, 92)], float)

def spaced(a, b, d0, lo, hi, g=1.035, dmax=4.):
    mid = list(np.arange(lo, hi + 1e-6, d0)); u = []; x = hi; d = d0
    while x < b: d = min(d * g, dmax); x += d; u.append(x)
    l = []; x = lo; d = d0
    while x > a: d = min(d * g, dmax); x -= d; l.append(x)
    return np.array(l[::-1] + mid + u)

def in_tunnel(x):
    m = np.zeros_like(x)
    for a, b in TUN: m = np.maximum(m, ss(a + .2, a + 3.2, x) * ss(b - .2, b - 3.2, x))
    return m

def height(x, y, cut=1.):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); a = np.abs(y); r = ss(60, 230, a)
    xx = x - r * (46 * np.sin(y / 165.) + 34 * fbm(x / 150, y / 150, 3, 5)); c = np.interp(xx, K_[:, 0], K_[:, 1])
    land = ss(6, 40, c)
    k = ss(-130, -520, y); c = lerp(c, np.minimum(c, 7 + 10 * fbm(x / 90, y / 90, 3, 8) + 6), k)                    # down to the coastal plain
    c = c + ss(70, 620, y) * land * (95 + 70 * fbm(x / 260, y / 260, 4, 61)) + ss(520, 1100, y) * (150 + 190 * np.clip(fbm(x / 330 + 2, y / 330, 4, 63) + .25, 0, 1)) * (.35 + .65 * land) + .03 * np.maximum(y - 60, 0) * (1 - land)
    n = ss(10, 60, a) * land * (1 - .75 * k); c = c + n * (17 * fbm(x / 80, y / 80, 4, 21) + 5 * fbm(x / 20, y / 20, 4, 31)) + (1.2 * fbm(x / 9, y / 9, 3, 35)) * ss(8, 20, a) * ss(0, 6, c)
    q = (c + 5 * fbm(x / 90, y / 90, 2, 91)) / 25.; f = q - np.floor(q); c = lerp(c, c + 25. * (ss(.45, .9, f) - f) * .7, ss(70, 105, c) * r)            # basalt benches of the Sahyadri
    c = lerp(c, -9., ss(-600, -690, y + 60 * fbm(x / 160, 0 * x, 3, 15)))                                                       # beach and sea bed
    c = lerp(c, -9., ss(-980, -1640, x) * ss(420, -50, y))
    # station yard
    s = ss(STN[0] - 60, STN[0], x) * ss(STN[1] + 30, STN[1], x); c = lerp(c, FZ, s * ss(95, 55, a))
    # formation shelf wherever the line runs on the ground, cover over the bores
    t = in_tunnel(x); c = lerp(c, np.maximum(c, TZ + 12.5 + 2 * fbm(x / 14, y / 14, 3, 44)), t * ss(20, 13, a))
    open_ = (1 - t) * ((x > 200) | (x < -200)); sh = ss(11.5, 6.0, a) * open_ * np.where((x > CUT[0] - 40) & (x < CUT[1] + 25), 0, 1); c = lerp(c, np.minimum(c, FZ), sh)
    g = ((x < -200) & (x > -1000)) | ((x > 200) & (x < 262)); c = np.where(g & (sh > 0), lerp(c, FZ, sh), c)
    zc = np.maximum(c, FZ); w = np.where((x > CUT[0] - 40) & (x < CUT[1] + 25), 1., 0.) * cut * ss(70, 26, a)                                  # the cutting: benched laterite walls
    wall = FZ + np.where(a < 6.2, 0, np.where(a < 13.5, (a - 6.2) * 3.2, 9999)) ; wall = np.where((a >= 8.6) & (a < 10.6), FZ + 7.7, np.where((a >= 10.6) & (a < 16), FZ + 7.7 + (a - 10.6) * 3.4, wall)) + .8 * fbm(x / 3.5, y / 3.5, 3, 47) * ss(6.3, 7.4, a)
    return np.where(w > 0, lerp(c, np.minimum(zc, wall), w), c)

def vis(o, on):
    if o.hide_render == bool(on): o.hide_render = not on
def setco(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def base(o): V = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); return V.reshape(-1, 3)
def dup(o, loc=(0, 0, 0), rz=0., name=None):
    c = bpy.data.objects.new(name or o.name, o.data); bpy.context.scene.collection.objects.link(c); c.location = loc; c.rotation_euler = (0, 0, rz); return c
def rocks(n, seed=1):
    from scipy.spatial import ConvexHull; q = np.random.RandomState(seed); out = []
    for i in range(n):
        V = q.normal(size=(26, 3)); V /= np.linalg.norm(V, axis=1)[:, None]; V *= q.uniform(.82, 1.05, (26, 1)) * q.uniform(.7, 1.1, 3); h = ConvexHull(V); f = h.simplices.copy(); nr = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); fl = (nr * V[f].mean(1)).sum(1) < 0; f[fl] = f[fl][:, ::-1]; o = raw_mesh(f'rk{i}', V, f, M['basalt'], False); o.location = (0, 0, -900); out.append(o)
    return out
_pm = {}
def picture(c, right, up, w, png, glow=.12, alpha=False, name='pic'):
    """flat board showing assets/signs/<png>, centred on c; right/up as seen by the reader"""
    if png not in _pm:
        s = Sh('pic_' + png); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); t.image = image(png if '/' in png else SIGN + png + '.png'); b = s.bsdf(t.outputs[0], .5, emit=t.outputs[0], es=glow)
        if alpha: b = s.n('ShaderNodeMixShader', {0: t.outputs[1], 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: b}).outputs[0]
        _pm[png] = (s.out(b), t.image.size[0] / t.image.size[1])
    m, ar = _pm[png]; c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * w / ar / 2
    o = raw_mesh(name, [c - r - u, c + r - u, c + r + u, c - r + u], [(0, 1, 2, 3)], None, False); q = o.data.uv_layers.new(name='uv'); q.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); o.data.materials.append(m); return o

class Konkan:
    def __init__(w, trees=90000, pre=False, rail=True, catenary=False, keep=None):
        """pre: untouched country, no railway"""
        bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene; w.pre = pre; w.up = []; w.keep = keep
        w.setup(); w.terrain(); w.water()
        if not pre: w.portals(); w.viaduct(); w.gapbridges(); rail and w.track(catenary)
        if trees: w.forest(trees)
    def setup(w):
        build_materials(); Konkan.mats(w); import machines; machines.paints(); machines.worn(); lights(w); Konkan.light(w)
    def light(w, el=41, az=-56, col=(1., .90, .76), e=6.0, amb=1.25):
        el, az = math.radians(el), math.radians(az); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); w.sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        w.sun.data.energy = e; w.sun.data.color = col; w.bg.inputs[1].default_value = 1.15; w.amb.inputs[0].default_value = (.60, .74, .95, 1); w.amb.inputs[1].default_value = amb; set_haze(260, 3000, (.62, .78, .96), 1.05)
    def mats(w):
        def simple(name, col, rough=.6, metal=0., emit=None, es=0., nz=.0, sc=1.):
            s = Sh(name); c = col
            if nz: c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.pos(), sc, 5, .65), .42, .72), nz), col, tuple(v * .5 for v in col))
            M[name] = s.out(s.bsdf(c, rough, metal, emit=emit, es=es))
        simple('railsteel', (.50, .47, .43), .28, .9); simple('sleeper', (.52, .50, .46), .85, nz=.5, sc=2.); simple('rail', (.45, .47, .49), .4, .8); simple('tunnel_wall', (.30, .29, .275), .7, nz=.6, sc=.5); simple('lamp', (.9, .9, .85), .4, emit=(1., .80, .52), es=9.); simple('girder', (.42, .16, .10), .55, .2, nz=.4, sc=.7); simple('turb', (.86, .87, .88), .4); simple('platform', (.27, .25, .22), .85, nz=.5, sc=.8)
        s = Sh('survey'); M['survey'] = s.out(s.bsdf((.9, .02, .01), .5, emit=(1., .035, .008), es=1.1), haze=False)
        s = Sh('caverock'); p = s.pos(); n = s.noise(p, .8, 5, .65); c = s.mix(s.smooth(n, .4, .6), s.tint(s.img('worn_rock_natural_01', s.scale(p, .22), box=True), (.62, .52, .46), .75), s.tint(s.img('cliff_side', s.scale(p, .13), box=True), (.52, .43, .38), .7)); up = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; c = s.mix(s.math('MULTIPLY', s.smooth(s.math('ADD', up, s.math('SUBTRACT', n, .5)), .25, .65), .75), c, (.045, .095, .018)); M['caverock'] = s.out(s.bsdf(c, .75, nrm=s.bump(s.noise(p, 2.2, 6, .7), 1., .25), spec=.35))
        s = Sh('ballast'); p = s.pos(); v = s.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 7.}); g = s.n('ShaderNodeRGBToBW', {0: v.outputs['Color']}).outputs[0]; c = s.mix(g, (.13, .115, .10), (.36, .33, .30)); M['ballast'] = s.out(s.bsdf(c, .95, nrm=s.bump(v.outputs['Distance'], 1., .08), spec=.15))
        s = Sh('pcon'); p = s.pos(); st = s.noise(s.scale(p, (.5, .5, .035)), 1.2, 4, .6); c = s.mix(s.math('MULTIPLY', s.smooth(st, .46, .74), .45), (.60, .58, .53), (.31, .30, .27))
        z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; j = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', z, 3.)), .5)); c = s.mix(s.math('MULTIPLY', s.smooth(j, .035, .01), .45), c, (.22, .215, .20)); M['pcon'] = s.out(s.bsdf(c, .8))
        s = Sh('hill'); p = s.pos(); n = s.noise(p, .35, 4, .65); r = s.tint(s.img('aerial_rocks_02', s.scale(p, (.028, .028, .036)), box=True), (1.05, .94, .86), .7); r2 = s.tint(s.img('cliff_side', s.scale(p, .05), box=True), (.90, .80, .74), .7); r = s.mix(s.smooth(n, .4, .6), r, r2)
        lt = s.n('ShaderNodeVectorMath', {0: s.img('red_laterite_soil_stones', s.scale(p, .11), box=True), 1: (.88, .74, .62)}, operation='MULTIPLY').outputs[0]; sd = s.mix(s.noise(p, .2, 4), (.62, .50, .35), (.46, .36, .25))
        g = s.n('ShaderNodeVectorMath', {0: s.img('aerial_grass_rock', s.scale(p, .035)), 1: (.30, .36, .17)}, operation='MULTIPLY').outputs[0]; g = s.mix(1., g, s.attr('gcol', 'Color'), 'MULTIPLY')
        c = s.mix(s.smooth(s.math('ADD', s.attr('rock'), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .9)), .38, .62), g, s.mix(1., r, s.attr('rcol', 'Color'), 'MULTIPLY'))
        c = s.mix(s.smooth(s.math('ADD', s.attr('lat'), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .8)), .35, .6), c, lt); c = s.mix(s.smooth(s.attr('sand'), .3, .7), c, sd); M['hill'] = s.out(s.bsdf(c, .92, nrm=s.bump(n, .9, 1.), spec=.2), simple=(.09, .11, .05))
        s = Sh('stream'); p = s.pos(); b = s.bump(s.noise(s.scale(p, (1, .6, 1)), .5, 4, .65), .28, .4); sh = s.smooth(s.attr('depth'), 5.5, .2); f = s.math('MULTIPLY', s.smooth(s.noise(s.scale(p, (.05, .16, 1)), 1., 5, .7, dist=.6), .55, .68), sh)
        M['stream'] = s.out(s.bsdf(s.mix(s.math('MULTIPLY', f, .16), s.mix(sh, (.006, .024, .026), (.045, .062, .036)), (.62, .66, .62)), .09, nrm=b, spec=.5))
    def terrain(w):
        xs = np.unique(np.concatenate([spaced(-1700, 1800, 2.2, -940, 1200, 1.05, 22.)] + [np.array([a - .1, a + .3, a + 1.6, a + 3.2]) for a, b in TUN] + [np.array([b - 3.2, b - 1.6, b - .3, b + .1]) for a, b in TUN])); ys = np.unique(np.concatenate([spaced(-1100, 2300, 1.7, -30, 30, 1.035, 15.), [-15.9, -10.6, -10.5, -8.6, -6.2, 6.2, 8.6, 10.5, 10.6, 15.9]])); X, Y = np.meshgrid(xs, ys); Z = height(X, Y, 0. if w.pre else 1.)
        gy, gx = np.gradient(Z, ys, xs); sl = np.hypot(gx, gy); q = lambda f, o, s: np.clip(.5 + .5 * fbm(X * f, Y * f, o, s), 0, 1); a = np.abs(Y)
        rock = np.clip(ss(.85, 1.6, sl) + .4 * (q(.02, 3, 9) - .5) + 1.1 * ((Z > -4) & (Z < 1.6) & (Y > -560)), 0, 1); c0, c1 = CUT; near = ss(26, 13, a) * ((X < 262) | (X > 420)); lat = np.zeros_like(X) if w.pre else np.clip(near * (.35 + .65 * q(.05, 3, 91)) * ss(FZ - 12, FZ - 2, Z) * ss(TZ + 34, TZ + 18, Z) * 1.0, 0, 1); lat = np.maximum(lat, .75 * ss(.70, .85, q(.012, 3, 77)) * ss(20, 40, Z) * (Z < 90))
        fa = ss(-1010, -900, X); rock = rock * fa; lat = lat * fa
        s = ss(STN[0] - 60, STN[0], X) * ss(STN[1] + 30, STN[1], X); lat = lat if w.pre else np.maximum(np.maximum(lat, s * ss(24, 12, a)), 1. * (X > c0 - 25) * (X < c1 + 10) * ss(15, 13, a))
        sand = ss(4.2, 2.2, Z) * ss(-540, -575, Y); gc = lerp(np.array([.50, .92, .42]), np.array([1.2, 1.25, .55]), ss(.3, .7, q(.03, 4, 12))[..., None]); sb = np.clip(.5 + .5 * fbm(X * .006 + Z * .01, Z * .16, 4, 205), 0, 1)[..., None]; rc = lerp(np.array([1.12, 1.0, .93]), np.array([.55, .48, .45]), ss(.4, .62, sb))
        F = grid_faces(len(ys), len(xs)); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); f = V[F]; bad = np.zeros(len(F), bool); xm, ym = f[..., 0], np.abs(f[..., 1]).min(1)
        for a_, b_ in TUN:
            for e, d in ((a_, 1), (b_, -1)): u = (xm - e) * d; bad |= (u.max(1) > -.05) & (u.min(1) < 3.3) & (ym < 5.4) & (f[..., 2].min(1) < TZ + 10)
        if w.pre: bad[:] = False
        w.hill = raw_mesh('hill', V, F[~bad], M['hill'], True, {'rock': (rock.ravel(), 'FLOAT'), 'lat': (lat.ravel(), 'FLOAT'), 'sand': (sand.ravel(), 'FLOAT'), 'gcol': (gc.reshape(-1, 3), 'FLOAT_COLOR'), 'rcol': (rc.reshape(-1, 3), 'FLOAT_COLOR')}); w.grid = (xs, ys, Z)
    def water(w):
        xs = np.concatenate([np.linspace(-9000, -1000, 9), np.arange(-960, 1240, 14.), np.linspace(1300, 9000, 9)]); ys = np.concatenate([np.linspace(-12000, -1100, 9), np.arange(-1060, -480, 9.), np.arange(-470, 600, 12.)]); X, Y = np.meshgrid(xs, ys); d = -1. - height(X, Y); d[ys < -1060] = 20; d[:, (xs < -1690) | (xs > 1790)] = 20; F = grid_faces(len(ys), len(xs)); raw_mesh('water', np.stack([X.ravel(), Y.ravel(), 0 * X.ravel() - 1.], 1), F, M['stream'], False, {'depth': (np.clip(d, 0, 30).ravel(), 'FLOAT')})
    # ---------------------------------------------------------- viaduct
    def viaduct(w):
        """nine hollow piers and ten box-girder spans; piers and spans are separate so they can be built on camera"""
        w.piers = []; w.spans = []
        for x in PIERS:
            z0 = float(height(x, 0)) - 3; mb = MB(); H = TZ - 4.6 - z0; mb.box((x, 0, z0 + 2.6), (12, 12, 3.4), M['pcon']); zs = np.linspace(z0 + 3, TZ - 4.6, 14); k = (zs - zs[0]) / 56.
            sx = np.interp(TZ - zs, [4, 64], [2.7, 4.6]); sy = np.interp(TZ - zs, [4, 64], [4.4, 8.4]); V = []
            for z, a, b in zip(zs, sx, sy): c = .55; a /= 2; b /= 2; V += [(x + p, q, z) for p, q in ((-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c))]
            mb.add(V, [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(13) for j in range(8)] + [tuple(range(104, 112))], M['pcon']); mb.box((x, 0, TZ - 4.2), (4.2, 5.6, 1.3), M['pcon']); [mb.box((x + s * 1.2, t * 1.6, TZ - 3.5), (.7, .7, .2), M['steel_dark']) for s in (-1, 1) for t in (-1, 1)]; o = mb.obj('pier'); w.piers.append((o, base(o), z0))
        ed = [-VX] + PIERS + [VX]
        for a, b in zip(ed[:-1], ed[1:]): w.spans.append((w.girder(a + .06, b - .06), a, b))
        mb = MB()
        for s in (-1, 1): z = TZ - 8; mb.box((s * (VX + 4), 0, z + 2.2), (9, 7.4, 9.2), M['pcon']); [mb.box((s * (VX + 8), t * 3.6, z + 3.5), (17, .5, 7.5), M['pcon']) for t in (-1, 1)]
        mb.obj('abut')
    def girder(w, a, b):
        P = [(-3., -.55), (-3., -.95), (-1.9, -1.35), (-1.45, -3.4), (1.45, -3.4), (1.9, -1.35), (3., -.95), (3., -.55)]; mb = MB(); V = [(x, y, TZ + z) for x in (a, b) for y, z in P]; mb.add(V, [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)] + [tuple(range(7, -1, -1)), tuple(range(8, 16))], M['pcon'])
        for s in (-1, 1):
            mb.box(((a + b) / 2, s * 2.85, TZ - .22), (b - a, .22, .75), M['pcon']); [mb.box(((a + b) / 2, s * 2.95, TZ + h), (b - a, .06, .06), M['rail']) for h in (.62, 1.05)]
            for x in np.arange(a + .4, b, 2.1): mb.box((x, s * 2.95, TZ + .55), (.07, .07, 1.05), M['rail'])
        return mb.obj('span')
    def gapbridges(w):
        """plate-girder bridges on two piers between the tunnel mouths"""
        w.gaps = []
        for (_, a), (b, _) in zip(TUN[:-1], TUN[1:]):
            mb = MB(); L = b - a
            for s in (-1, 1):
                mb.box(((a + b) / 2, s * 1.15, TZ - 1.9), (L + 3, .12, 2.5), M['girder']); [mb.box(((a + b) / 2, s * 1.15, TZ + z), (L + 3, .55, .09), M['girder']) for z in (-.66, -3.14)]; [mb.box((x, s * 1.3, TZ - 1.9), (.09, .22, 2.4), M['girder']) for x in np.arange(a, b, 1.9)]; [mb.box(((a + b) / 2, s * 2.7, TZ + z), (L, .06, .06), M['rail']) for z in (.4, .9)]; [mb.box((x, s * 2.7, TZ + .1), (.07, .07, 1.7), M['rail']) for x in np.arange(a, b, 2.4)]
            mb.box(((a + b) / 2, 0, TZ - .68), (L, 5.4, .12), M['steel_dark'])
            for u in (1 / 3, 2 / 3):
                x = a + L * u; z = float(height(x, 0)) - 3; k = MB(); V = [(x + p * h1, q * h2, zz) for zz, h1, h2 in ((z, 2.1, 3.1), (TZ - 4.4, 1.3, 2.2)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mb.add(V, [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)] + [(4, 5, 6, 7)], M['pcon']); mb.box((x, 0, TZ - 3.8), (3.4, 5.2, 1.2), M['pcon'])
            w.gaps.append(mb.obj('gapbridge'))
    # ---------------------------------------------------------- tunnels
    def portals(w):
        """hand-blasted bores that read as caves: rough basalt all round, ragged mouths, fallen boulders"""
        an = np.linspace(-.52, math.pi + .52, 64); q = np.random.RandomState(6)
        def ring(x, m):         # m: distance in from the nearest mouth
            fl = 1 + .34 * np.exp(-m / 3.2); d = (3.35 + 1.5 * np.clip(fbm(x * .33 + 3, an * 2.1, 4, 3) + .22, 0, 1) + .45 * np.abs(fbm(x * 1.1, an * 6, 3, 9))) * fl; return np.stack([0 * an + x, -np.cos(an) * d, TZ + 2.55 + np.sin(an) * d * np.where(np.sin(an) > 0, 1.08, .9)], 1)
        for i, (a, b) in enumerate(TUN):
            xs = np.r_[np.arange(a - 1., a + 14, .5), np.arange(a + 14, b - 14, 1.3), np.arange(b - 14, b + 1.01, .5)]; V = np.concatenate([ring(x, max(min(x - a, b - x), 0)) for x in xs]); raw_mesh('cave', V, grid_faces(len(xs), 64), M['caverock'], False); mb = MB()
            for x, s in ((a, 1), (b, -1)):
                e = ring(x - s * 1., 0.); g = np.linspace(0, 1, 34); c = np.array([0, TZ + 3.2]); O = np.stack([-np.cos(an) * 16.5, np.where(np.sin(an) > 0, np.sin(an) * 12.5, np.sin(an) * 19)], 1); G = g[:, None]; Yw = e[None, :, 1] + (O[None, :, 0] - e[None, :, 1]) * G; Zw = e[None, :, 2] + (c[1] + O[None, :, 1] - e[None, :, 2]) * G
                bul = 2.7 * np.clip(fbm(Yw / 4.2 + x, Zw / 4.2, 4, 13) + .45, 0, 1.3) + .8 * np.abs(fbm(Yw / 1.3, Zw / 1.3 + x, 3, 23)); Xw = x - s * (1. + bul * ss(0, .10, G) * ss(1., .55, G)) + s * 6.5 * ss(.55, 1., G); raw_mesh('mouth', np.stack([Xw, Yw, Zw], -1).reshape(-1, 3), grid_faces(34, 64), M['caverock'], False)
                mb.box((x + s * 2.6, 0, TZ - 4.9), (6.4, 8.6, 7.4), M['caverock']); w.logo_at = getattr(w, 'logo_at', []) + [(x, s)]
                picture((x - s * 3.9, 0, TZ + 9.4), (0, -s, 0), (0, 0, 1), 3.4, os.path.join(HERE, '..', 'assets', 'justknowit_badge_wide.png'), .2); [mb.box((x - s * 2.6, t * 1.5, TZ + 9.4), (2.7, .12, .12), M['wood_dark']) for t in (-1, 1)]; mb.box((x - s * 3.84, 0, TZ + 9.4), (.09, 3.6, 1.8), M['wood_dark'])
            for x in np.arange(a + 9, b - 4, 21.): mb.box((x, 3.2, TZ + 4.4), (.35, .35, .3), M['lamp'])
            mb.obj('cavefit')
        R_ = rocks(8, 3)
        for a, b in TUN:
            for x, s in ((a, 1), (b, -1)):
                for k in range(26):
                    y = q.choice([-1, 1]) * q.uniform(3.6, 12.); xx = x - s * q.uniform(1.4, 7.5); z = float(height(xx, y)); rr = .3 + 1.5 * q.rand()**3; o = dup(R_[k % 8], (xx, y, z + .3 * rr)); o.scale = (rr,) * 3; o.rotation_euler = tuple(q.uniform(0, 6, 3))
    def windmills(w, sea=False, cams=()):
        """three-bladed wind turbines on the ridge tops, rotors turning into the sea breeze"""
        q = np.random.RandomState(9); X, Y = np.meshgrid(np.arange(-900, 1300, 14.), np.arange(-420, -90, 14.) if sea else np.arange(150, 1050, 14.)); Z = height(X, Y, 0. if w.pre else 1.); from scipy.ndimage import maximum_filter as mf; ok = (Z > mf(Z, 9) - 2.5) & (Z > (45 if sea else 105)); i = np.flatnonzero(ok); i = i[np.argsort(-Z.ravel()[i] + .07 * np.abs(Y.ravel()[i]))]; P = []
        for j in i:
            p = (X.flat[j], Y.flat[j], Z.flat[j])
            if any(math.hypot(p[0] - c[0], p[1] - c[1]) < 170 for c in cams): continue
            if all(math.hypot(p[0] - k[0], p[1] - k[1]) > 105 for k in P): P.append(p)
            if len(P) >= (14 if sea else 40): break
        if sea: P = [(x, y, float(height(x, y))) for x, y in ((150, -170), (235, -240), (290, -120), (345, -310), (430, -210), (130, -300), (540, -330), (-150, -250), (-215, -345), (-290, -240), (-380, -340))]
        t = MB(); W = M['turb']; t.cyl((0, 0, -6), (0, 0, 62), 2.1, W, 16, 1.15); t.cyl((0, 3.6, 63), (0, -2.4, 63), 1.55, W, 14, 1.35); [t.cyl((0, 0, z), (0, 0, z + 1.5), 1.9 - .012 * z, M['paint_red'], 16) for z in (52,)]; t = t.obj('tower'); r = MB(); r.lathe((0, -2.3, 0), (0, -5, 0), [(0, 1.45), (1.2, 1.3), (2.5, .2)], W, 14)
        for k in range(3):
            a = k * 2.0944; d = np.array([math.sin(a), 0, math.cos(a)]); c = np.array([math.cos(a), 0, -math.sin(a)]); n = np.array([0, 1., 0]); L = np.array([1, 5, 9, 18, 28, 35, 37]); wd = np.array([1.1, 1.7, 3.2, 2.5, 1.7, 1., .25]); V = [np.array([0, -3.2, 0]) + d * l + c * e * h - n * (e - .3) * h * .28 + n * f for l, h in zip(L, wd) for e, f in ((-.35, 0), (.2, .32 * h / 3), (.65, 0), (.2, -.32 * h / 3))]; r.add(V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(6) for j in range(4)], W, True)
        r = r.obj('rotor'); t.location = r.location = (0, 0, -900); w.wm = []
        for x, y, z in P: k = q.uniform(.80, 1.0); o = dup(t, (x, y, z), 0); o.scale = (k,) * 3; m = dup(r, (x, y, z + 63 * k)); m.scale = (k,) * 3; w.wm.append((m, q.uniform(0, 6), q.uniform(1.5, 2.1)))
        w.wP = np.array(P); print('windmills', len(P), flush=True); w.up.append(lambda t, S: [setattr(m, 'rotation_euler', (0, a + v * t, 0)) for m, a, v in w.wm])
    # ---------------------------------------------------------- track
    def track(w, cat=False):
        w.tr = []; X0, X1 = -1500., 1185.
        def bal(a, b, z=0.):
            P = [(-2.55, -.60), (-1.75, -.16), (1.75, -.16), (2.55, -.60)] if z else [(-3.4, -1.25), (-1.75, -.16), (1.75, -.16), (3.4, -1.25)]; xs = np.arange(a, b + 5.9, 6.); xs[-1] = b; n = len(xs); return raw_mesh('ballast', [(x, y, TZ + q) for x in xs for y, q in P], [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(n - 1) for j in range(3)], M['ballast'], False)
        for a, b, z in [(X0, -VX, 0), (-VX, VX, 1), (VX, TUN[0][1], 0)] + [(TUN[i][1], TUN[i + 1][0], 1) for i in range(3)] + [(p, q, 0) for p, q in TUN[1:]]: w.tr.append(bal(a, b, z))
        mb = MB(); xs = np.arange(X0, X1, 12.)
        for s in (-1, 1):
            for dz, wd, h in ((-.02, .075, .05), (-.09, .02, .11), (-.15, .15, .02)): V = [(x, s * .875 + p * wd / 2, TZ + dz + q * h / 2) for x in xs for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mb.add(V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(len(xs) - 1) for j in range(4)], M['railsteel'])
        w.tr.append(mb.obj('rails')); w.trb = [base(o) for o in w.tr]
        s = MB(); s.box((0, 0, -.245), (.25, 2.7, .19), M['sleeper']); [s.box((0, q * .875 + p * .12, -.13), (.16, .07, .05), M['steel_dark']) for q in (-1, 1) for p in (-1, 1)]; s = s.obj('sleeper1'); s.location = (0, 0, -900); xs = np.arange(X0, X1, .62); w.slp = np.stack([xs, 0 * xs, 0 * xs + TZ], 1); w.sl = instancer('sleepers', s, w.slp, np.zeros((len(xs), 3)), np.ones(len(xs)))
        if cat: w.catenary()
    def catenary(w):
        mb = MB(); xs = [x for x in np.arange(-1450, 260, 43.) + 21.5 - 17.5]; S_ = M['rail']
        for x in xs:
            z = TZ - 1.2 if abs(x) > VX else TZ - .6; y = 3.05; mb.box((x, y, (z + TZ + 7.9) / 2), (.22, .26, TZ + 7.9 - z), S_); mb.cyl((x, y, TZ + 6.9), (x, .1, TZ + 6.6), .045, S_, 6); mb.cyl((x, y, TZ + 5.4), (x, .3, TZ + 6.55), .045, S_, 6); mb.cyl((x, y - .3, TZ + 5.52), (x, y - .7, TZ + 5.76), .1, M['paint_red'], 8)
            P = [(x + 43 * u, 0, TZ + 6.6 - 3.4 * u * (1 - u) * .28 * 1.) for u in np.linspace(0, 1, 9)]; mb.tube(P, .022, M['steel_dark'], 4); mb.tube([(x, 0, TZ + 5.55), (x + 43, 0, TZ + 5.55)], .022, M['steel_dark'], 4); [mb.tube([p, (p[0], 0, TZ + 5.55)], .012, M['steel_dark'], 3) for p in P[1:-1]]
        mb.obj('ohe')
    def clip_track(w, x1):
        for o, V in zip(w.tr, w.trb): W_ = V.copy(); W_[:, 0] = np.minimum(W_[:, 0], x1); setco(o, W_)
        P = w.slp.copy(); P[P[:, 0] > x1, 2] = -900; setco(w.sl, P)
    def build_viaduct(w, p):
        """p 0..1 per element list: pier i risen by p_i, span dropped in after"""
        for i, (o, V, z0) in enumerate(w.piers): k = float(ss(.04 * i, .04 * i + .30, p)); W_ = V.copy(); top = z0 + (TZ - 3.4 - z0) * k; W_[:, 2] = np.minimum(W_[:, 2], top); setco(o, W_); vis(o, k > .01)
        for i, (o, a, b) in enumerate(w.spans): k = float(ss(.30 + .045 * i, .44 + .045 * i, p)); o.location = (0, 0, 38 * (1 - k)); vis(o, k > .02)
    # ---------------------------------------------------------- forest
    def forest(w, n):
        """closed monsoon-forest canopy: jittered grid of trees every ~5 m near the line, bushes and saplings underneath. w.keep(x, y, z) can thin it for a camera"""
        T = [props.tree(f'tree{i}', i + 1, H, W, M[m], M['bark'], k, lo, ls) for i, (H, W, m, k, lo, ls) in enumerate(((9., 7.4, 'leaf', 4600, 14, .34), (11., 7., 'leaf2', 4600, 13, .34), (8., 8., 'leaf2', 4600, 15, .33), (12.5, 7.4, 'leaf', 5000, 15, .35), (10., 8.4, 'leaf', 4600, 15, .34)))]; PL = [props.palm(f'palm{i}', i + 3, M, h) for i, h in enumerate((11., 14.))]; BU = [props.tree(f'bush{i}', i + 21, 3.2, 3.6, M['bushleaf'], M['bark'], 1300, 8, .30, False) for i in range(2)]
        for o in T + PL + BU: o.location = (0, 0, -900)
        q = np.random.RandomState(4)
        def grid(x0, x1, y0, y1, d): X, Y = np.meshgrid(np.arange(x0, x1, d), np.arange(y0, y1, d)); return (X + q.uniform(-.42, .42, X.shape) * d).ravel(), (Y + q.uniform(-.42, .42, X.shape) * d).ravel()
        def fit(x, y, smax, zmin=1.5):
            z = height(x, y, 0. if w.pre else 1.); e = 2.; sl = np.hypot(height(x + e, y) - height(x - e, y), height(x, y + e) - height(x, y - e)) / (2 * e); a = np.abs(y); ok = (z > zmin) & (sl < smax) & ~((y < -540) & (z < 5))
            if not w.pre:
                clear = np.where((x > CUT[0] - 45) & (x < CUT[1] + 30), 16.5, np.where(in_tunnel(x) > .5, 0., np.where((np.abs(x) < 200) | (z < TZ - 16), 5., 10.5))); ok &= (a > clear) & ~((x > STN[0] - 40) & (x < STN[1] + 20) & (y < 39) & (y > -24))
                for a_, b_ in TUN: ok &= ~((a < 12) & ((np.abs(x - a_ + 2) < 7) | (np.abs(x - b_ - 2) < 7)))
                for px in PIERS: ok &= ~((np.abs(x - px) < 7) & (a < 9))
            if w.keep is not None: ok &= w.keep(x, y, z)
            return z, ok
        near = grid(-1250, 1350, -620, 420, 5.1); far = grid(-1700, 1800, 420, 1500, 8.6); ex = [grid(-1700, -1250, -620, 420, 8.), grid(1350, 1800, -620, 420, 8.)]; x, y = np.concatenate([near[0], far[0]] + [e[0] for e in ex]), np.concatenate([near[1], far[1]] + [e[1] for e in ex]); z, ok = fit(x, y, 1.9); bare = fbm(x / 45, y / 45, 3, 77) > .52; i = np.flatnonzero(ok & ~bare); s = (.66 + .95 * q.rand(len(i))**1.5) * np.where(y[i] > 420, 1.5, 1.); s = np.where((np.abs(y[i]) < 20) & (z[i] > TZ - 16) & ~w.pre, s * .62, s); pm = (z[i] < 17) & (y[i] < -200) & (q.rand(len(i)) < .5); k = np.where(pm, 5 + q.randint(0, 2, len(i)), q.randint(0, 5, len(i))); w.fo = []
        for j, o in enumerate(T + PL): b = i[k == j]; w.fo.append(instancer(f'fo{j}', o, np.stack([x[b], y[b], z[b] - .5], 1), np.stack([0 * b, 0 * b, q.uniform(0, 6.28, len(b))], 1), np.minimum(s[k == j], 1.25 if j > 4 else 9)))
        x, y = grid(-1000, 1000, -480, 330, 3.9); z, ok = fit(x, y, 2.6, .8); i = np.flatnonzero(ok); k = q.randint(0, 2, len(i))
        for j, o in enumerate(BU): b = i[k == j]; w.fo.append(instancer(f'bu{j}', o, np.stack([x[b], y[b], z[b] - .5], 1), np.stack([0 * b, 0 * b, q.uniform(0, 6.28, len(b))], 1), q.uniform(.55, 1.25, len(b))))
        print('trees', sum(len(o.data.vertices) for o in w.fo[:-2]), 'bushes', sum(len(o.data.vertices) for o in w.fo[-2:]), flush=True); w.T, w.PL = T, PL
    def update(w, t, S):
        for f in w.up: f(t, S)
    def monsoon(w):
        """overcast sky, weak soft sun, thick haze, wet surfaces"""
        t = w.sc.world.node_tree; N = t.nodes.new; L = t.links.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); L(tc.outputs['Generated'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.3; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .58; L(mp.outputs[0], n.inputs['Vector'])
        r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .34; e[0].color = (.27, .32, .37, 1); e[1].position = .68; e[1].color = (.62, .67, .71, 1); L(n.outputs[0], r.inputs[0]); L(r.outputs[0], w.bg.inputs[0]); w.bg.inputs[1].default_value = 1.
        w.sun.data.energy = 2.0; w.sun.data.angle = math.radians(28); w.sun.data.color = (.92, .96, 1.); w.amb.inputs[0].default_value = (.66, .76, .86, 1); w.amb.inputs[1].default_value = 1.5; set_haze(70, 1000, (.55, .65, .73), 1.)
        for k, ro in (('pcon', .34), ('ballast', .45), ('sleeper', .3)):
            for q in M[k].node_tree.nodes:
                if q.type == 'BSDF_PRINCIPLED': q.inputs['Roughness'].default_value = ro

def lights(w):
    wd = bpy.data.worlds.new('W'); w.sc.world = wd; wd.use_nodes = True; t = wd.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(205)); L(tc.outputs['Generated'], mp.inputs[0]); im = N('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(A + '/hdr/kloofendal_48d_partly_cloudy_puresky.exr'); L(mp.outputs[0], im.inputs[0])
    cl = N('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs[0].default_value = 1; L(im.outputs[0], cl.inputs[6]); cl.inputs[7].default_value = (1.35, 1.35, 1.35, 1); bg = N('ShaderNodeBackground'); L(cl.outputs[2], bg.inputs[0]); w.bg = bg; amb = N('ShaderNodeBackground'); w.amb = amb
    lp = N('ShaderNodeLightPath'); a = N('ShaderNodeMath'); a.operation = 'MAXIMUM'; L(lp.outputs['Is Camera Ray'], a.inputs[0]); L(lp.outputs['Is Glossy Ray'], a.inputs[1]); a2 = N('ShaderNodeMath'); a2.operation = 'MAXIMUM'; L(a.outputs[0], a2.inputs[0]); L(lp.outputs['Is Transmission Ray'], a2.inputs[1])
    ms = N('ShaderNodeMixShader'); L(a2.outputs[0], ms.inputs[0]); L(amb.outputs[0], ms.inputs[1]); L(bg.outputs[0], ms.inputs[2]); o = N('ShaderNodeOutputWorld'); L(ms.outputs[0], o.inputs[0]); wd.cycles.sampling_method = 'NONE'
    s = bpy.data.lights.new('sun', 'SUN'); s.angle = math.radians(1.2); w.sun = bpy.data.objects.new('sun', s); w.sc.collection.objects.link(w.sun)
