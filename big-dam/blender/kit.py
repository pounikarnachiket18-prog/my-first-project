"""Construction plant and people, modelled at real size (metres). Every builder returns a list of objects at the origin facing +x."""
import bpy, numpy as np, math, os
from mathutils import Matrix, Vector
from mesh import *
from materials import M
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'justknowit_badge_wide.png'); AR = 1032 / 480
_lm = [None]
def logo_mat():
    if _lm[0]: return _lm[0]
    s = Sh('logo'); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); t.image = image(LOGO); _lm[0] = s.out(s.bsdf(t.outputs[0], .45, emit=t.outputs[0], es=.12)); return _lm[0]
def logo(c, w, right, up=(0, 0, 1)):
    """quad centred at c; right = reading direction"""
    c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * w / AR / 2; o = raw_mesh('logo', [c - r - u, c + r - u, c + r + u, c - r + u], [(0, 1, 2, 3)], logo_mat(), False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); return o
def place(objs, loc, rz=0., pitch=0., s=1.):
    """linked copies of objs at loc"""
    m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Scale(s, 4)
    out = []
    for o in objs: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.matrix_world = m @ o.matrix_world; c.hide_render = False; out.append(c)
    return out
def stash(objs):
    for o in objs: o.hide_render = True
    return objs
def wheel(mb, x, y, r, w):
    s = 1 if y > 0 else -1; mb.lathe((x, y - s * w / 2, r), (x, y + s * w / 2, r), [(0, r * .8), (.08, r), (w - .08, r), (w, r * .82), (w - .02, r * .55), (w - .16, r * .5), (w - .10, r * .2), (w, .01)], M['tyre'], 22, False); mb.lathe((x, y + s * (w / 2 - .14), r), (x, y + s * (w / 2 + .01), r), [(0, r * .53), (.05, r * .5), (.10, r * .2), (.15, r * .16)], M['crane_y'], 16)
def prism(mb, P, y0, y1, mat, M_=None):
    """polygon P in (x, z) extruded along y"""
    n = len(P); V = [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]; mb.add(V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)], mat, False, M_)
def truck(tilt=0., load=True):
    mb = MB(); R = .82
    for x in (3.3, -1.2, -3.1):
        for y in (-1.35, 1.35): wheel(mb, x, y, R, .62)
    mb.box((0, 0, 1.15), (8.6, 1.1, .5), M['steel_dark']); prism(mb, [(2.2, 1.2), (4.6, 1.2), (4.65, 2.3), (4.25, 3.6), (2.2, 3.6)], -1.45, 1.45, M['cab_y'])
    prism(mb, [(4.60, 2.42), (4.67, 2.42), (4.34, 3.42), (4.27, 3.42)], -1.25, 1.25, M['glass'])
    for s in (-1, 1): mb.box((3.3, s * 1.455, 2.85), (1.5, .03, .9), M['glass']); mb.box((4.62, s * 1.05, 1.65), (.12, .42, .28), M['head']); mb.box((4.5, s * 1.72, 2.9), (.1, .3, .7), M['black']); mb.box((3.3, s * 1.40, 1.72), (2.0, .5, .12), M['cab_y'])
    mb.box((4.68, 0, 1.75), (.06, 1.3, .7), M['black']); mb.box((4.72, 0, 1.15), (.2, 2.9, .4), M['steel']); a = mb.obj('truck', .035); b = MB(); D = Matrix.Translation((-4.3, 0, 1.55)) @ Matrix.Rotation(-tilt, 4, 'Y')
    out = [(0, .0), (5.9, .0), (6.25, .5), (6.35, 2.1), (.0, 1.9), (-.5, .9)]
    for s in (-1, 1): prism(b, out, s * 1.62, s * 1.74, M['cab_y'], D); [b.box((x, s * 1.79, 1.0), (.16, .14, 1.9), M['cab_y'], M=D) for x in (.4, 1.7, 5.0, 6.05)]
    b.box((3, 0, .06), (5.9, 3.3, .12), M['steel_dark'], M=D); b.box((6.2, 0, 1.2), (.14, 3.4, 2.0), M['cab_y'], M=D); prism(b, [(6.1, 2.1), (8.3, 2.35), (8.3, 2.5), (6.1, 2.3)], -1.74, 1.74, M['cab_y'], D)
    if load:
        q = np.random.RandomState(4)
        for i in range(46): x, y = q.uniform(.5, 5.8), q.uniform(-1.3, 1.3); r = q.uniform(.3, .62); b.lathe((x, y, 1.55 - r), (x + .1, y, 1.75 + r * .8), [(0, .05), (r * .5, r * .9), (r * 1.1, r), (r * 1.7, r * .5), (r * 1.9, .02)], M['load'], 6, False, False, D)
    c = b.obj('bed', .02); L = []
    for s in (-1, 1): l = logo((3.35, s * 1.83, 1.05), 2.5, (-s, 0, 0)); l.data.transform(D); L.append(l)
    return stash([a, c] + L)
def excavator(b=.75, k=-1.25, g=-.9, swing=0.):
    mb = MB()
    for s in (-1, 1): prism(mb, [(-2.0, .05), (2.0, .05), (2.45, .5), (2.0, 1.0), (-2.0, 1.0), (-2.45, .5)], s * 1.05, s * 1.75, M['tyre']); [mb.cyl((x, s * 1.76, .5), (x, s * 1.82, .5), .3, M['cab_y'], 12) for x in (-1.9, -.65, .65, 1.9)]
    a = mb.obj('exc_t', .05); mb = MB(); D = Matrix.Rotation(swing, 4, 'Z'); mb.cyl((0, 0, 1), (0, 0, 1.35), .9, M['steel_dark']); mb.box((-.8, 0, 2.05), (3.6, 2.9, 1.35), M['cab_y'], M=D); mb.box((-2.7, 0, 1.95), (.6, 2.9, 1.1), M['steel_dark'], M=D); mb.box((.75, .95, 2.65), (1.7, 1.0, 1.9), M['cab_y'], M=D); mb.box((.85, .95, 2.85), (1.62, 1.04, 1.2), M['glass'], M=D); p = np.array([1.0, 0, 1.9])
    def arm(p, a, L, w0, w1, mat='cab_y'):
        d = np.array([math.cos(a), 0, math.sin(a)]); n = np.array([-d[2], 0, d[0]]); e = p + d * L; m_ = p + d * L * .5 + n * w0 * .5; prism(mb, [tuple((p + n * w0 * .5)[[0, 2]]), tuple((m_ + n * w0 * .45)[[0, 2]]), tuple((e + n * w1 * .5)[[0, 2]]), tuple((e - n * w1 * .5)[[0, 2]]), tuple((m_ - n * w0 * .8)[[0, 2]]), tuple((p - n * w0 * .5)[[0, 2]])], p[1] - .25, p[1] + .25, M[mat], D); return e
    e = arm(p, b, 5.4, .6, .5); mb.cyl(p + [.5, .35, .1], p + np.array([math.cos(b) * 3, .35, math.sin(b) * 3 + .4]), .1, M['bright'], 8, M=D); f = arm(e, k, 3.1, .5, .3); q = np.array([(0, .3), (.9, .2), (1.2, -.5), (.7, -1.1), (-.1, -.9), (.25, -.35)]); c, s = math.cos(g + 1), math.sin(g + 1); prism(mb, [(f[0] + x * c - z * s, f[2] + x * s + z * c) for x, z in q], -.65, .65, M['steel_dark'], D)
    return stash([a, mb.obj('exc', .04)])
def crane(H=70., J=52., ang=0., drop=22., reach=34., bucket=True):
    mb = MB(); w = 1.15
    def lat(p, q, w, n, up):
        p, q = np.array(p, float), np.array(q, float); d = (q - p) / n; ax = d / np.linalg.norm(d); a = np.array(up, float); b = np.cross(ax, a); C = [(a * i + b * j) * w for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for c in C: mb.cyl(p + c, q + c, .11, M['crane_y'], 5, smooth=False)
        for i in range(n):
            for k in range(4): mb.cyl(p + d * i + C[k], p + d * (i + 1) + C[(k + 1) % 4], .055, M['crane_y'], 4, smooth=False); mb.cyl(p + d * i + C[k], p + d * i + C[(k + 1) % 4], .05, M['crane_y'], 4, smooth=False)
    lat((0, 0, 0), (0, 0, H), w, int(H / 2.4), (1, 0, 0)); mb.box((0, 0, 0), (5, 5, 2), M['bigcon']); lat((1, 0, H + 1), (J, 0, H + 1), .7, int(J / 2), (0, 0, 1)); lat((-1, 0, H + 1), (-15, 0, H + 1), .7, 7, (0, 0, 1)); mb.box((-13, 0, H - .6), (4, 2.2, 3.4), M['bigcon']); mb.box((1.2, 1.5, H - .7), (2, 1.6, 2.2), M['glass']); lat((0, 0, H), (0, 0, H + 8), .6, 4, (1, 0, 0))
    for x in (J * .7, -13): mb.cyl((0, 0, H + 8), (x, 0, H + 1.6), .07, M['steel_dark'], 5)
    for y in (-.3, .3): mb.cyl((reach, y, H + .4), (reach, y, H - drop), .05, M['steel_dark'], 5)
    mb.box((reach, 0, H + .2), (2, 1.6, .5), M['steel_dark']); mb.box((reach, 0, H - drop - .5), (.8, .7, 1.1), M['paint_red'])
    if bucket: mb.lathe((reach, 0, H - drop - 4.6), (reach, 0, H - drop - 1), [(0, .5), (1.2, 1.4), (3.2, 1.45)], M['cab_y'], 16)
    o = mb.obj('crane'); return stash([o])
def worker(seed=0, arm=0.):
    mb = MB(); s = .18
    for k in (-1, 1): mb.tube([(k * .03 * k, k * .11, .95), (.05 * k, k * .13, .5), (.02 * k, k * .13, .06)], [.10, .08, .07], M['jeans'], 7); mb.box((.06, k * .13, .06), (.28, .11, .12), M['black']); a = arm if k > 0 else -.1; mb.tube([(0, k * .22, 1.42), (.10 + .2 * a, k * .30, 1.15 + .35 * a), (.28 + .15 * a, k * .27, 1.02 + .8 * a)], [.065, .055, .045], M['vest'], 6)
    mb.tube([(0, 0, .9), (0, 0, 1.2), (0, 0, 1.45), (0, 0, 1.55)], [.17, .19, .19, .07], M['vest'], 10); mb.tube([(0, 0, 1.0), (0, 0, 1.06)], .2, M['white'], 10); mb.lathe((0, 0, 1.52), (0, 0, 1.8), [(0, .04), (.06, .10), (.16, .11), (.26, .03)], M['skin'], 10); mb.lathe((0, 0, 1.68), (0, 0, 1.86), [(0, .17), (.02, .135), (.1, .125), (.16, .06), (.175, .01)], M['helmet'], 12); return stash([mb.obj('worker')])
def boat():
    mb = MB(); V = []; n = 15
    for i, x in enumerate(np.linspace(-3.6, 3.6, n)):
        k = max(1 - abs(x / 3.65)**2.4, .02); w = .85 * k; z = .55 + .5 * abs(x / 3.6)**3
        V += [(x, -w, z), (x, -w * .75, .12 + .3 * abs(x / 3.6)**3), (x, 0, -.08 + .5 * abs(x / 3.6)**4), (x, w * .75, .12 + .3 * abs(x / 3.6)**3), (x, w, z)]
    mb.add(V, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n - 1) for j in range(4)], M['boat_blue'], True); [mb.box((x, 0, .42), (.3, 1.4, .06), M['wood']) for x in (-1.6, 0, 1.6)]
    for k in (0, 4): mb.tube([V[i * 5 + k] for i in range(n)], .06, M['paint_yellow'], 6)
    for x, c in ((-1.6, 'white'), (1.4, 'vest')): mb.tube([(x, 0, .45), (x, 0, .8), (x, 0, 1.12), (x, 0, 1.2)], [.2, .19, .2, .07], M[c], 9); mb.lathe((x, 0, 1.18), (x, 0, 1.46), [(0, .05), (.08, .11), (.2, .11), (.28, .03)], M['skin'], 9); mb.torus((x, 0, 1.42), (0, 0, 1), .1, .055, M['rang_r' if c == 'white' else 'saffron'], 12, 6); mb.tube([(x + .1, .3, .55), (x + .4, .1, .5)], .09, M['white'], 6)
    mb.tube([(-1.2, .3, 1.0), (-1.5, 1.5, .0)], .035, M['wood'], 6); return stash([mb.obj('boat')])
