"""The Rameswaram express: red box-cab electric and coaches (the Konkan Railway film's rolling stock, on this film's materials). Every vehicle faces +x, rail top at z = 0."""
from steel import *
LOGO = PB + "/assets/justknowit_badge_wide.png"; P_ = {}
def paints():
    def p(n, c, r=.32, m=0., emit=None, es=0.):
        if emit is None: P_[n] = paint(n, c, r, m, .22 if n in ('t_red', 't_grey', 't_cream', 't_blue') else .4, sc=0); return
        k = M(n, c, r, m, Emission_Color=(*emit, 1), Emission_Strength=es); P_[n] = haze(k).m
    p('t_blue', (.012, .085, .33)); p('t_sky', (.22, .50, .72)); p('t_cream', (.80, .70, .46)); p('t_roof', (.36, .37, .38), .6); p('t_under', (.045, .043, .042), .7); p('t_glass', (.02, .03, .04), .08); p('t_red', (.50, .014, .018)); p('t_yel', (.86, .50, .03)); p('t_grey', (.46, .47, .48)); p('t_int', (.055, .045, .035), .25, emit=(1, .7, .35), es=.05); p('t_head', (1, .95, .8), .2, emit=(1, .93, .75), es=9.); p('t_frame', (.62, .64, .65), .35, .5)
def join(objs, name):
    bpy.context.view_layer.update(); [o.select_set(False) for o in bpy.context.selected_objects]
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = objs[0]; o.name = name; o.select_set(False); return o
def dup(o): c = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(c); return c
def picture(c, right, up, w, png, glow=.12, alpha=False):
    k = M("badge", rough=.4); t = k.tex(png, ext='EXTEND'); k.base(t.outputs[0]); ar = t.image.size[0] / t.image.size[1]; c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * w / ar / 2; me = bpy.data.meshes.new("badge"); me.from_pydata([tuple(q) for q in (c - r - u, c + r - u, c + r + u, c - r + u)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name="uv").data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(haze(k).m); o = bpy.data.objects.new("badge", me); bpy.context.scene.collection.objects.link(o); return o
class MB:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []; s.n = 0; s.mats = []
    def mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def add(s, V, F, mat, smooth=False, M=None):
        V = np.asarray(V, float)
        if M is not None: V = V @ np.array(M.to_3x3()).T + np.array(M.translation)
        s.v.append(V); k = s.mi(mat)
        for f in F: s.f.append([i + s.n for i in f]); s.m.append(k); s.sm.append(smooth)
        s.n += len(V)
    def box(s, c, d, mat, rz=0, M=None):
        x, y, z = np.array(d) / 2
        V = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
        if rz: V = V @ np.array(Matrix.Rotation(rz, 3, 'Z')).T
        s.add(V + np.array(c), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, False, M)
    def lathe(s, p0, p1, prof, mat, n=24, caps=True, smooth=True, M=None, arc=None):
        """prof: list of (t along axis in absolute units, radius)"""
        p0 = Vector(p0); ax = (Vector(p1) - p0).normalized(); q = ax.to_track_quat('Z', 'Y').to_matrix()
        V = []; F = []
        a = np.linspace(0, 2 * np.pi, n, endpoint=False) if arc is None else np.linspace(arc[0], arc[1], n)
        e = np.array(q[:]) if False else np.array([list(r) for r in q])
        for t, r in prof:
            L = np.stack([r * np.cos(a), r * np.sin(a), np.full(n, t)], 1); V.append(L @ e.T + np.array(p0))
        k = len(prof); rng = range(n if arc is None else n - 1)
        for i in range(k - 1):
            for j in rng: F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        s.add(np.vstack(V), F, mat, smooth, M)
        if caps and arc is None:
            s.add(V[0], [tuple(range(n))[::-1]], mat, False, M); s.add(V[-1], [tuple(range(n))], mat, False, M)
    def cyl(s, p0, p1, r, mat, n=16, r1=None, caps=True, smooth=True, M=None):
        L = (Vector(p1) - Vector(p0)).length
        s.lathe(p0, p1, [(0, r), (L, r if r1 is None else r1)], mat, n, caps, smooth, M)
    def torus(s, c, ax, R, r, mat, n=32, k=10, M=None):
        q = np.array([list(v) for v in Vector(ax).normalized().to_track_quat('Z', 'Y').to_matrix()])
        V = []; F = []
        for i in range(n):
            a = 2 * np.pi * i / n
            for j in range(k):
                b = 2 * np.pi * j / k; V.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
        for i in range(n):
            for j in range(k): F.append((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))
        s.add(np.array(V) @ q.T + np.array(c), F, mat, True, M)
    def tube(s, P, r, mat, n=8):
        P = np.asarray(P, float); V = []; F = []; r = np.broadcast_to(r, len(P))
        for i, p in enumerate(P):
            d = Vector(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0.03, .01, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u)
            for j in range(n):
                a = 2 * np.pi * j / n; V.append(p + r[i] * (np.array(u) * math.cos(a) + np.array(w) * math.sin(a)))
        for i in range(len(P) - 1):
            for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        s.add(V, F, mat, True)
    def obj(s, name, bevel=0, coll=None, loc=None):
        me = bpy.data.meshes.new(name); V = np.vstack(s.v)
        if loc is not None: V = V - np.array(loc)
        me.from_pydata(V.tolist(), [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.sm); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if loc is not None: o.location = loc
        if bevel:
            md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 1; md.limit_method = 'ANGLE'
        return o

def bogie(mb, x, n=2, r=.46, sp=2.6):
    for i in range(n):
        a = x + (i - (n - 1) / 2) * sp; mb.cyl((a, -.9, r), (a, .9, r), .09, P_['t_under'], 8)
        for s in (-1, 1): mb.cyl((a, s * .82, r), (a, s * .95, r), r, P_['t_frame'], 22); mb.box((a, s * 1.12, r + .02), (.36, .22, .34), P_['t_under']); [mb.cyl((a + d, s * 1.12, r + .15), (a + d, s * 1.12, r + .52), .09, P_['t_frame'], 8) for d in (-.36, .36)]
    L = (n - 1) * sp + 1.5
    for s in (-1, 1): mb.box((x, s * 1.12, r + .30), (L, .16, .26), P_['t_under']); mb.box((x, s * 1.12, r - .02), (.8, .2, .45), P_['t_under'])
def ends(mb, L):
    for s in (-1, 1):
        for y in (-.98, .98): mb.cyl((s * L / 2, y, 1.1), (s * (L / 2 + .42), y, 1.1), .09, P_['t_under'], 10); mb.cyl((s * (L / 2 + .42), y, 1.1), (s * (L / 2 + .48), y, 1.1), .22, P_['t_frame'], 16)
        mb.box((s * (L / 2 + .25), 0, 1.02), (.55, .22, .3), P_['t_under'])
def shell(mb, L, P, mats):
    """extrude the half profile P (y, z) mirrored; mats per edge"""
    Q = P + [(-y, z) for y, z in P[::-1]]; n = len(Q); m = mats + [mats[-1]] + mats[::-1]
    for j in range(n - 1): (a, b), (c, d) = Q[j], Q[j + 1]; mb.add([(-L / 2, a, b), (L / 2, a, b), (L / 2, c, d), (-L / 2, c, d)], [(0, 1, 2, 3)], P_[m[j]])
    for s in (-1, 1): V = [(s * L / 2, y, z) for y, z in Q]; mb.add(V, [tuple(range(n))[::s]], P_[mats[1]])

def coach(body='t_blue', band='t_sky', line='t_cream', name=False):
    L = 21.3; mb = MB(); P = [(1.50, 1.12), (1.62, 1.30), (1.62, 1.98), (1.62, 2.06), (1.62, 2.98), (1.62, 3.05), (1.60, 3.32), (1.38, 3.70), (.85, 3.94), (.0001, 4.02)]
    shell(mb, L, P, [body, body, line, band, line, body, 't_roof', 't_roof', 't_roof']); mb.box((0, 0, 1.0), (L - .2, 2.6, .28), P_['t_under'])
    for s in (-1, 1):
        for i in range(18):
            x = -7.65 + .9 * i; mb.box((x, s * 1.622, 2.52), (.72, .03, .88), P_['t_int'] if i % 4 else P_['t_glass']); mb.box((x, s * 1.63, 2.94), (.74, .05, .06), P_['t_frame']); mb.box((x, s * 1.64, 2.10), (.74, .07, .05), P_['t_frame'])
            for h in (2.27, 2.42, 2.57, 2.72): mb.box((x, s * 1.645, h), (.66, .02, .022), P_['t_frame'])
        for d in (-1, 1):
            x = d * 9.35; mb.box((x, s * 1.622, 2.25), (.86, .03, 2.0), P_['t_under']); [mb.cyl((x + e, s * 1.70, 1.35), (x + e, s * 1.70, 2.7), .022, P_['t_yel'], 6) for e in (-.52, .52)]; [mb.box((x, s * 1.55, z), (.8, .3, .05), P_['t_under']) for z in (.9, .6)]
            mb.box((d * 8.55, s * 1.625, 2.62), (.42, .03, .40), P_['t_glass'])
    for i in range(9): mb.cyl((-8 + 2 * i, .45 * (-1)**i, 3.93), (-8 + 2 * i, .45 * (-1)**i, 4.13), .17, P_['t_roof'], 10)
    for s in (-1, 1): mb.box((s * (L / 2 + .22), 0, 2.35), (.46, 1.3, 2.3), P_['t_under']); mb.box((s * 2.4, .5 * s, .72), (2.6, 1.1, .5), P_['t_under']); mb.cyl((s * 5., -.6, .72), (s * 6.6, -.6, .72), .28, P_['t_under'], 12)
    for x in (-7.4, 7.4): bogie(mb, x)
    ends(mb, L + .3); O = [mb.obj('coach')]
    if name: O += [picture((0, s * 1.665, 3.19), (-s, 0, 0), (0, 0, 1), 3.3, 'coach', .15, True) for s in (-1, 1)]
    return join(O, 'coach')

def electric():
    """box-cab electric in the red livery with yellow band, pantograph up"""
    mb = MB(); L = 20.2; W = 1.56; R_, Y, C, D = P_['t_red'], P_['t_yel'], P_['t_cream'], P_['t_under']; z0, z1 = 1.15, 3.95
    def sec(x, k): return [(x, y * k, z) for y, z in ((-W, z0), (W, z0), (W, 3.55), (W - .35, z1), (-W + .35, z1), (-W, 3.55))]
    X = L / 2; S_ = [sec(-X + .75, 1), sec(X - .75, 1)]; mb.add(S_[0] + S_[1], [(j, 6 + j, 6 + (j + 1) % 6, (j + 1) % 6) for j in range(6)], R_)
    for s in (-1, 1):       # raked nose: lower half slopes out, windscreen slopes back
        x = s * (X - .75); A = [(x, -W, z0), (x, W, z0), (x, W, 3.55), (x, W - .35, z1), (x, -W + .35, z1), (x, -W, 3.55)]; B = [(s * X, -W * .86, z0), (s * X, W * .86, z0), (s * (X + .05), W * .86, 2.45), (s * (X + .05), -W * .86, 2.45), (s * (X - .45), W * .84, 3.75), (s * (X - .45), -W * .84, 3.75)]
        mb.add(A + B, [(0, 1, 7, 6), (1, 2, 8, 7), (2, 3, 10, 8), (3, 4, 11, 10), (4, 5, 9, 11), (5, 0, 6, 9), (6, 7, 8, 9), (9, 8, 10, 11)], R_); f = lambda y, u: (s * (X + .065 - .5 * u), y, 2.45 + 1.3 * u)
        for t in (-1, 1): mb.add([f(t * .06, .14), f(t * 1.22, .14), f(t * 1.18, .82), f(t * .06, .82)], [(0, 1, 2, 3)], P_['t_glass'])
        mb.box((s * (X + .055), 0, 1.98), (.03, 2.64, .40), Y); mb.box((s * (X + .06), 0, 1.72), (.03, 2.64, .06), C); mb.box((s * (X + .06), 0, 2.24), (.03, 2.64, .06), C)
        for t in (-1, 1): mb.box((s * (X + .05), t * .98, 1.45), (.06, .42, .2), P_['t_head'])
        mb.box((s * (X - .52), 0, 3.9), (.3, .7, .24), D); mb.box((s * (X - .36), 0, 3.9), (.03, .55, .18), P_['t_head']); mb.add([(s * (X + .1), -1.35, 1.), (s * (X + .1), 1.35, 1.), (s * (X + .1), 1.1, .25), (s * (X + .1), -1.1, .25), (s * (X + .5), 0, .25), (s * (X + .3), 0, 1.)], [(0, 3, 4, 5), (1, 5, 4, 2)], Y)
        for t in (-1, 1): mb.box((x - s * .55, t * (W + .005), 2.95), (.8, .03, .7), P_['t_glass']); mb.box((x - s * 1.6, t * (W + .008), 2.4), (.75, .03, 1.95), P_['t_red']); mb.cyl((x - s * 1.15, t * (W + .07), 1.4), (x - s * 1.15, t * (W + .07), 2.9), .02, P_['t_frame'], 6)
    for t in (-1, 1):
        mb.box((0, t * (W + .004), 1.98), (L - 1.5, .02, .40), Y); [mb.box((0, t * (W + .006), z), (L - 1.5, .02, .06), C) for z in (1.72, 2.24)]
        for i in range(8): x = -5.6 + 1.6 * i; mb.box((x, t * (W + .008), 2.95), (1.25, .03, .72), D); [mb.box((x, t * (W + .03), 2.66 + .1 * j), (1.2, .03, .035), P_['t_grey']) for j in range(7)]
    mb.box((0, 0, z1 + .04), (L - 2.4, 2.3, .1), P_['t_roof']); mb.box((0, 0, .82), (4.6, 2.5, .6), D); mb.box((0, 0, 1.05), (L - .6, 2.7, .22), D)
    for x in (-3, 0, 3.): mb.box((x, 0, z1 + .25), (1.7, 1.5, .34), P_['t_grey'])
    for x in (-5.2, 5.2): [mb.cyl((x + e, y, z1), (x + e, y, z1 + .42), .06, P_['t_red'], 8) for e in (-.6, .6) for y in (-.5, .5)]; mb.box((x, 0, z1 + .44), (1.7, 1.2, .06), D)
    k = z1 + .47; e = 5.55 - k; x = -5.2          # rear pantograph raised to the wire
    for y in (-.4, .4): mb.cyl((x + .7, y * .8, k), (x - .6, y, k + e * .5), .03, D, 5); mb.cyl((x - .6, y, k + e * .5), (x + .5, y, k + e - .03), .022, D, 5)
    mb.box((x + .5, 0, k + e - .03), (.3, 1.8, .05), D); mb.box((5.2, 0, k + .08), (1.6, 1.6, .06), D)
    for x in (-6.4, 6.4): bogie(mb, x, 3, .54, 1.9)
    ends(mb, L); return join([mb.obj('electric')] + [picture((0, s * (W + .03), 1.44), (-s, 0, 0), (0, 0, 1), .95, LOGO, .15) for s in (-1, 1)] + [picture((X + .08, 0, 2.0), (0, 1, 0), (0, 0, 1), .8, LOGO, .15)], 'electric')

class Train:
    """head = x of the leading buffer; coaches follow behind"""
    def __init__(s, n=12, kind='diesel', garland=False):
        paints() if 't_blue' not in P_ else None
        s.L = electric(); a = 8.95 if kind == 'diesel' else 10.55; c = coach() if kind == 'diesel' else coach('t_red', 't_grey', 't_cream'); s.o = [(s.L, -a)]; x = -2 * a
        for i in range(n): s.o.append((c if i == 0 else dup(c), x - 11.15)); x -= 22.3
        s.len = -x
    def at(s, head, z=9.0, y=0.):
        for o, d in s.o: o.location = (head + d, y, z)
