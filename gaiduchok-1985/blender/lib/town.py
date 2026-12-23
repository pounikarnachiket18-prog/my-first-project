"""Soviet provincial town kit (Zhirnovsk, 1985). Metres. Batched quads per material, box-projected / procedural materials."""
import bpy, math, os, random, zlib
import numpy as np
from mathutils import Matrix, Vector
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'ph'); R = os.path.abspath(R) + '/'
FN = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; FS = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'


# ---------------------------------------------------------------- materials
class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.pos = s.n('ShaderNodeNewGeometry').outputs['Position']; s.nor = s.t.nodes[-1].outputs['True Normal']
    def n(s, t, **k):
        x = s.t.nodes.new(t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def ln(s, a, b): s.t.links.new(a, b)
    def put(s, sock, v):
        if v is None: return
        if hasattr(v, 'is_output'): s.ln(v, sock)
        else: sock.default_value = v
    def ma(s, op, x, y=None, z=None):
        n = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((x, y, z)): s.put(n.inputs[i], v)
        return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.put(n.inputs[0], f)
        for i, c in ((6, a), (7, b)): s.put(n.inputs[i], (*c, 1) if isinstance(c, tuple) and len(c) == 3 else c)
        return n.outputs[2]
    def noise(s, sc, det=4, lo=.35, hi=.65, vec=None, st=(1, 1, 1), rough=.55):
        v = vec or s.pos
        if st != (1, 1, 1): q = s.n('ShaderNodeMapping'); q.inputs['Scale'].default_value = st; s.ln(v, q.inputs[0]); v = q.outputs[0]
        n = s.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; s.ln(v, n.inputs['Vector'])
        r = s.n('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; s.ln(n.outputs[0], r.inputs[0]); return r.outputs[0]
    def img(s, name, kind, size):
        q = s.n('ShaderNodeMapping'); q.inputs['Scale'].default_value = (1 / size,) * 3; s.ln(s.pos, q.inputs[0])
        i = s.n('ShaderNodeTexImage', projection='BOX'); i.projection_blend = .15; i.image = bpy.data.images.load(f'{R}tex/{name}_{kind}.jpg', check_existing=True)
        if kind != 'col': i.image.colorspace_settings.name = 'Non-Color'
        s.ln(q.outputs[0], i.inputs[0]); return i.outputs[0]
    def bump(s, h, st=.3, d=.01):
        n = s.n('ShaderNodeBump'); n.inputs['Strength'].default_value = st; n.inputs['Distance'].default_value = d; s.ln(h, n.inputs['Height']); s.ln(n.outputs[0], s.b.inputs['Normal'])
    def z(s): x = s.n('ShaderNodeSeparateXYZ'); s.ln(s.pos, x.inputs[0]); return x.outputs
    def done(s, col, rough=.85, spec=.3):
        s.put(s.b.inputs['Base Color'], (*col, 1) if isinstance(col, tuple) and len(col) == 3 else col); s.put(s.b.inputs['Roughness'], rough); s.b.inputs['Specular IOR Level'].default_value = spec; return s.m


def memo(f):
    def g(*a):
        k = f.__name__ + '|' + '|'.join(str(x) for x in a); k = k[:40] + '#%x' % (zlib.crc32(k.encode())); m = bpy.data.materials.get(k)
        return m or f(k, *a)
    return g


@memo
def flat(k, col, rough=.6, metal=0.):
    t = NT(k); t.b.inputs['Metallic'].default_value = metal; f = t.noise(6, 5); return t.done(t.mix(t.ma('MULTIPLY', f, .22), col, tuple(x * .55 for x in col)), rough)


@memo
def plaster(k, col, age=.5):
    """Lime-washed / painted render: patchy repaint, rain streaks, damp splash zone at the plinth."""
    t = NT(k); d = t.n('ShaderNodeRGBToBW'); t.ln(t.img('yellow_plaster', 'col', 3.1), d.inputs[0]); lum = t.ma('ADD', .62, t.ma('MULTIPLY', d.outputs[0], 1.55))
    c = t.mix(1., col, t.n('ShaderNodeCombineColor').outputs[0], 'MULTIPLY'); cc = t.t.nodes[-2]
    for i in range(3): t.ln(lum, cc.inputs[i])
    c = t.mix(t.ma('MULTIPLY', t.noise(.55, 5, .45, .62), .35 * age), c, tuple(min(1, x * 1.12 + .03) for x in col))
    c = t.mix(t.ma('MULTIPLY', t.noise(1.6, 5, .50, .75, st=(1.6, 1.6, .09)), .75 * age), c, tuple(x * .45 for x in col))
    c = t.mix(t.ma('MULTIPLY', t.noise(1.1, 9, .635, .655, rough=.7), age), c, (.38, .33, .27))
    zz = t.n('ShaderNodeMapRange'); zz.inputs[1].default_value = .3; zz.inputs[2].default_value = 1.5; zz.inputs[3].default_value = .7; zz.inputs[4].default_value = 0; t.ln(t.z()[2], zz.inputs[0])
    c = t.mix(t.ma('MULTIPLY', zz.outputs[0], t.noise(1.4, 5, .3, .6)), c, tuple(x * .4 for x in col)); t.bump(t.noise(38, 6), .35, .006); return t.done(c, .92, .2)


@memo
def brick(k, col, mortar=(.42, .40, .37), var=.14):
    """250 x 65 mm brick with 10 mm joints; silicate (sand-lime) or ceramic depending on colour."""
    t = NT(k); p = t.z(); v = t.n('ShaderNodeCombineXYZ'); t.ln(t.ma('ADD', p[0], p[1]), v.inputs[0]); t.ln(p[2], v.inputs[1])
    b = t.n('ShaderNodeTexBrick'); b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = .26; b.inputs['Row Height'].default_value = .077; b.inputs['Mortar Size'].default_value = .0055; b.inputs['Mortar Smooth'].default_value = .3; t.ln(v.outputs[0], b.inputs[0])
    b.inputs['Color1'].default_value = (*[min(1, x * (1 + var)) for x in col], 1); b.inputs['Color2'].default_value = (*[x * (1 - var) for x in col], 1); b.inputs['Mortar'].default_value = (*mortar, 1)
    c = t.mix(t.ma('MULTIPLY', t.noise(1.2, 5, .5, .75, st=(1.3, 1.3, .1)), .6), b.outputs[0], tuple(x * .42 for x in col)); c = t.mix(t.ma('MULTIPLY', t.noise(.3, 4), .22), c, tuple(x * .7 for x in col)); t.bump(b.outputs[1], -.6, .008); return t.done(c, .9, .2)


@memo
def slate(k, col=(.30, .295, .285)):
    """Corrugated asbestos-cement sheet (шифер)."""
    t = NT(k); p = t.z(); w = t.ma('SINE', t.ma('MULTIPLY', p[1], 2 * math.pi / .15)); c = t.mix(t.noise(1.2, 6), col, tuple(x * .55 for x in col)); c = t.mix(t.ma('MULTIPLY', t.noise(3, 6, .58, .66), .7), c, (.16, .17, .09)); c = t.mix(t.ma('MULTIPLY', t.ma('SUBTRACT', 0, w), .25), c, (.08, .08, .08)); t.bump(w, .9, .03); return t.done(c, .95, .1)


@memo
def tex(k, name, size=2., tint=(1, 1, 1), rmul=1.):
    t = NT(k); c = t.mix(1., t.img(name, 'col', size), tint, 'MULTIPLY'); t.bump(t.img(name, 'rough', size), .3, .01); return t.done(c, t.ma('MULTIPLY', t.img(name, 'rough', size), rmul))


@memo
def asphalt(k):
    """Old two-lane town road: patches, polished wheel tracks, dusty shoulders, puddles after a night shower."""
    t = NT(k); p = t.z(); c = t.mix(1., t.img('asphalt_02', 'col', 3.5), (1.15, 1.08, 1.0), 'MULTIPLY'); ax = t.ma('ABSOLUTE', p[0])
    pat = t.noise(.33, 2, .56, .565); c = t.mix(t.ma('MULTIPLY', pat, .6), c, (.045, .043, .042)); c = t.mix(t.ma('MULTIPLY', t.noise(.8, 6, .4, .7), .45), c, (.17, .15, .125))
    e = t.n('ShaderNodeMapRange'); e.inputs[1].default_value = 2.5; e.inputs[2].default_value = 3.7; t.ln(t.ma('ADD', ax, t.ma('MULTIPLY', t.noise(1.1, 6), .7)), e.inputs[0]); c = t.mix(t.ma('MULTIPLY', e.outputs[0], .85), c, (.21, .165, .115))
    wet = t.noise(.42, 5, .585, .625, st=(1, .55, 1)); damp = t.noise(.42, 5, .49, .62, st=(1, .55, 1)); c = t.mix(t.ma('MULTIPLY', damp, .5), c, (.05, .046, .041)); c = t.mix(wet, c, (.045, .042, .038))
    r = t.ma('SUBTRACT', t.ma('SUBTRACT', .86, t.ma('MULTIPLY', damp, .34)), t.ma('MULTIPLY', wet, .48))
    b = t.n('ShaderNodeBump'); b.inputs['Distance'].default_value = .012; t.ln(t.img('asphalt_02', 'rough', 3.5), b.inputs['Height']); t.ln(t.ma('SUBTRACT', .5, t.ma('MULTIPLY', wet, .49)), b.inputs['Strength']); t.ln(b.outputs[0], t.b.inputs['Normal']); return t.done(c, r, .5)


@memo
def verge(k):
    t = NT(k); g = t.mix(1., t.img('forrest_ground_01', 'col', 2.6), (.80, .74, .55), 'MULTIPLY'); d = t.mix(1., t.img('dirt', 'col', 2.4), (1.5, 1.4, 1.25), 'MULTIPLY'); f = t.noise(.5, 7, .44, .58); t.bump(t.noise(9, 8), .6, .04); return t.done(t.mix(f, g, d), .95, .15)


@memo
def pane(k, tone=.5):
    """Old drawn window glass: strong grazing reflections, dark interior, slight waviness."""
    t = NT(k); t.b.inputs['Coat Weight'].default_value = 1; t.b.inputs['Coat Roughness'].default_value = .02; t.bump(t.noise(1.6, 2), .10, .02); return t.done((.018 * tone, .021 * tone, .024 * tone), .03, .7)


@memo
def curtain(k, col=(.62, .60, .55)):
    t = NT(k); p = t.z(); w = t.ma('SINE', t.ma('MULTIPLY', t.ma('ADD', t.ma('ADD', p[0], p[1]), t.ma('MULTIPLY', t.noise(1.5), .06)), 75)); return t.done(t.mix(t.ma('ADD', .5, t.ma('MULTIPLY', w, .3)), col, tuple(x * .45 for x in col)), .9, .1)


@memo
def whitewash(k):
    """Tree trunk / kerb lime wash up to ~1.1 m."""
    t = NT(k); c = t.img('bark_brown_02', 'col', .7); c = t.mix(1., c, (.75, .72, .70), 'MULTIPLY'); z = t.z()[2]; f = t.ma('LESS_THAN', t.ma('ADD', z, t.ma('MULTIPLY', t.noise(7), .10)), 1.22); f = t.ma('MULTIPLY', f, t.ma('SUBTRACT', 1, t.ma('MULTIPLY', t.noise(14, 6, .55, .62), .7))); t.bump(t.img('bark_brown_02', 'rough', .7), .8, .02); return t.done(t.mix(f, c, (.62, .61, .57)), .95, .1)


# ---------------------------------------------------------------- batched geometry
class Batch:
    """All quads of one object group, one mesh per material. `T` maps local building space to world."""
    def __init__(s, coll, name): s.c = coll; s.n = name; s.d = {}; s.T = Matrix.Identity(4)
    def quad(s, m, *p):
        V, F = s.d.setdefault(m.name, ([], [])); i = len(V); V.extend(tuple(s.T @ Vector(q)) for q in p); F.append(tuple(range(i, i + len(p))))
    def box(s, m, x0, x1, y0, y1, z0, z1, rz=0, c=None):
        P = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if rz: cx, cy = c or ((x0 + x1) / 2, (y0 + y1) / 2); a, b = math.cos(rz), math.sin(rz); P = [(cx + (x - cx) * a - (y - cy) * b, cy + (x - cx) * b + (y - cy) * a, z) for x, y, z in P]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.quad(m, *[P[i] for i in f])
    def tube(s, m, a, b, r0, r1=None, n=10, cap=True):
        a, b = Vector(a), Vector(b); r1 = r0 if r1 is None else r1; d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
        A = [[p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)] for p, r in ((a, r0), (b, r1))]
        for k in range(n): t = (k + 1) % n; s.quad(m, A[0][k], A[0][t], A[1][t], A[1][k])
        if cap: s.quad(m, *A[1]); s.quad(m, *A[0][::-1])
    def flush(s):
        out = []
        for k, (V, F) in s.d.items():
            me = bpy.data.meshes.new(s.n + k); me.from_pydata(V, [], F); me.materials.append(bpy.data.materials[k]); o = bpy.data.objects.new(s.n + '_' + k[:20], me); s.c.objects.link(o); out.append(o)
        s.d = {}; return out


def label(coll, body, size, M, m, font=FN, ext=.02, sx=1., al='CENTER'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.align_x = al; cu.align_y = 'CENTER'; cu.extrude = ext; cu.font = bpy.data.fonts.load(font, check_existing=True); cu.materials.append(m)
    o = bpy.data.objects.new('t_' + body[:8], cu); coll.objects.link(o); o.matrix_world = M @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((sx, 1, 1, 1)); return o


# Local building space: facade lies in the plane y=0, looks toward -y, x to the right, z up; depth goes to +y.
def wall(b, m, W, z0, z1, holes, rev=None, dep=.14):
    """Wall with rectangular openings. holes = [(x0, x1, z0, z1)]."""
    xs = sorted({0, W, *[h[0] for h in holes], *[h[1] for h in holes]}); zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes): continue
            b.quad(m, (xs[i], 0, zs[j]), (xs[i + 1], 0, zs[j]), (xs[i + 1], 0, zs[j + 1]), (xs[i], 0, zs[j + 1]))
    r = rev or m
    for a, c, d, e in holes:
        b.quad(r, (a, 0, d), (a, dep, d), (a, dep, e), (a, 0, e)); b.quad(r, (c, 0, e), (c, dep, e), (c, dep, d), (c, 0, d)); b.quad(r, (a, 0, e), (a, dep, e), (c, dep, e), (c, 0, e)); b.quad(r, (a, 0, d), (c, 0, d), (c, dep, d), (a, dep, d))


def window(b, h, fr, rnd, kind='std', sill=True, dep=.14, cur=True):
    """Double timber casement: wide sash + narrow sash with a fortochka."""
    x0, x1, z0, z1 = h; y = dep; w = x1 - x0; f = .055
    b.quad(pane(rnd.choice((.6, 1., 1.6))), (x0, y + .02, z0), (x1, y + .02, z0), (x1, y + .02, z1), (x0, y + .02, z1))
    def bar(a, c, d, e, t=.0): b.box(fr, a, c, y - .035 - t, y + .03, d, e)
    bar(x0, x1, z0, z0 + f); bar(x0, x1, z1 - f, z1); bar(x0, x0 + f, z0, z1); bar(x1 - f, x1, z0, z1)
    if kind == 'std':
        s = x0 + w * (.62 if rnd.random() < .5 else .38) if w < 1.7 else x0 + w / 2; bar(s - .045, s + .045, z0, z1, .005); a, c = (s, x1) if s < x0 + w / 2 + .01 else (x0, s); bar(a, c, z1 - (z1 - z0) * .33 - .03, z1 - (z1 - z0) * .33 + .03)
    elif kind == 'cross': s = (x0 + x1) / 2; bar(s - .035, s + .035, z0, z1); bar(x0, x1, z1 - (z1 - z0) * .36 - .03, z1 - (z1 - z0) * .36 + .03)
    elif kind == 'shop':
        n = max(2, round(w / 1.25))
        for i in range(1, n): s = x0 + w * i / n; bar(s - .03, s + .03, z0, z1)
        bar(x0, x1, z1 - .6, z1 - .54)
    if cur and rnd.random() < .85:                    # tulle in front of the dark room, seen through the pane
        m = curtain(rnd.choice(((.50, .49, .46), (.42, .38, .28), (.30, .34, .33), (.45, .30, .22)))); g = w * rnd.choice((.18, .28, .5)); q = y + .012
        for a, c in ((x0 + f, x0 + g), (x1 - g, x1 - f)): b.quad(m, (a, q, z0 + f), (c, q, z0 + f), (c, q, z1 - f), (a, q, z1 - f))
    if sill: b.box(flat((.33, .34, .34), .5, .6), x0 - .04, x1 + .04, -.06, dep - .03, z0 - .03, z0 + .004)


def downpipe(b, x, z1, m=None):
    m = m or flat((.36, .37, .36), .5, .5); b.tube(m, (x, -.12, .3), (x, -.12, z1), .055); b.tube(m, (x, -.12, .3), (x, -.32, .14), .055); b.tube(m, (x, -.12, z1), (x, -.12, z1 + .22), .06, .13)


def house2(coll, name, T, W=22, D=11, wallc=(.62, .43, .20), trim=(.70, .67, .60), fr=(.55, .54, .50), seed=1, sills=True, quoins=True, porch=None, kind='std', winw=1.15, bay=2.7, plinth=(.36, .27, .18), roofh=3.4, fl=3.3):
    """Two-storey rendered house of the first oil-town building stage, gabled slate roof."""
    rnd = random.Random(seed); b = Batch(coll, name); b.T = T; wm = plaster(wallc, .55); tm = plaster(trim, .4); H = .7 + fl * 2 + .25; frm = flat(fr, .5); sl = slate()
    def side(L, porch=None):
        n = int((L - 1.0) / bay); m0 = (L - (n - 1) * bay) / 2; hs = []; k = []
        for f in range(2):
            for i in range(n):
                x = m0 + i * bay
                if porch is not None and f == 0 and i == porch: hs.append((x - .75, x + .75, .35, 2.85)); k.append('door'); continue
                hs.append((x - winw / 2, x + winw / 2, .7 + f * fl + .85, .7 + f * fl + 2.55)); k.append('w')
        wall(b, wm, L, .7, H, [h for h in hs if h[2] > .7] , tm)
        if porch is not None:
            pass
        wall(b, plaster(plinth, .7), L, 0, .7, [])
        for h, q in zip(hs, k):
            if q == 'door': continue
            window(b, h, frm, rnd, kind); a, c, d, e = h
            for r in ((a - .13, a, d, e + .13), (c, c + .13, d, e + .13), (a, c, e, e + .13)): b.box(tm, r[0], r[1], -.045, .0, r[2], r[3])
            b.box(tm, a - .16, c + .16, -.07, 0, d - .16, d - .03)
        b.box(tm, -.05, L + .05, -.07, 0, .66, .78); b.box(tm, 0, L, -.05, 0, .7 + fl - .12, .7 + fl + .06); b.box(tm, -.3, L + .3, -.32, 0, H - .1, H + .02); b.box(tm, -.12, L + .12, -.14, 0, H - .32, H - .1)
        if quoins:
            z = .85; i = 0
            while z < H - .5: w = .55 if i % 2 else .36; b.box(tm, -.03, w, -.045, 0, z, z + .30); b.box(tm, L - w, L + .03, -.045, 0, z, z + .30); z += .35; i += 1
        if porch is not None:
            x = m0 + porch * bay; dr = flat((.16, .075, .035), .6); b.box(dr, x - .7, x + .7, -.05, .02, .45, 2.75); b.box(flat((.10, .045, .02), .6), x - .012, x + .012, -.07, 0, .45, 2.75)
            for q in (-.36, .36):
                for zz in ((.62, 1.35), (1.55, 2.55)): b.box(flat((.12, .055, .025), .6), x + q - .22, x + q + .22, -.065, 0, *zz)
            for i in range(3): b.box(tex('concrete_wall_006', 2., (1.7, 1.65, 1.55)), x - 1.3, x + 1.3, -1.3 + i * .32, 0, 0, .15 * (i + 1))
            b.box(sl, x - 1.25, x + 1.25, -1.15, 0, 3.0, 3.08); [b.tube(flat((.20, .22, .20), .6, .4), (x + q, 0, 2.45), (x + q, -1.05, 3.0), .025) for q in (-1.1, 1.1)]
        downpipe(b, .25, H - .2); downpipe(b, L - .25, H - .2)
    side(W, porch); base = b.T.copy()
    b.T = base @ Matrix.Translation((W, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); side(D)
    b.T = base @ Matrix.Translation((0, D, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); side(D); b.T = base
    o = .55; z0 = H; zr = H + roofh
    for y0, y1 in ((-o, D / 2), (D + o, D / 2)): b.quad(sl, (-o, y0, z0 - .12), (W + o, y0, z0 - .12), (W + o, y1, zr), (-o, y1, zr)); b.quad(flat((.18, .13, .09), .9), (-o, y0, z0 - .2), (W + o, y0, z0 - .2), (W + o, y0, z0 - .1), (-o, y0, z0 - .1))
    for x in (0, W): b.quad(wm, (x, 0, z0), (x, D, z0), (x, D / 2, zr - .15))
    for i in range(3): x = W * (.2 + .3 * i); b.box(brick((.33, .13, .07)), x - .3, x + .3, D / 2 - 1.2, D / 2 - .7, zr - 1.2, zr + .75); b.box(flat((.25, .24, .22), .9), x - .36, x + .36, D / 2 - 1.26, D / 2 - .64, zr + .75, zr + .84)
    b.tube(flat((.2, .2, .2), .5, .7), (W * .7, D / 2, zr), (W * .7, D / 2, zr + 2.6), .02)
    for i in range(5): b.tube(flat((.3, .3, .3), .4, .9), (W * .7 - .5 + i * .02, D / 2 - .4 + i * .2, zr + 2.4), (W * .7 + .5 - i * .02, D / 2 - .4 + i * .2, zr + 2.4), .008)
    return b


def khrush(coll, name, T, W=62, D=12, floors=5, col=(.52, .51, .48), seed=3, shop=None, slogan=None):
    """Series 1-447 type sand-lime brick block, flat roof, balconies; optional ground-floor shop windows."""
    rnd = random.Random(seed); b = Batch(coll, name); b.T = T; bm = brick(col, (.36, .35, .33), .07); fl = 2.75; g = 3.5 if shop else 2.75; z00 = .9 if not shop else .35; H = z00 + g + (floors - 1) * fl + .4; fr = flat((.58, .57, .52), .5); con = tex('concrete_wall_006', 2., (2.0, 1.95, 1.85))
    def side(L, main):
        bay = 3.1; n = int(L / bay); m0 = (L - (n - 1) * bay) / 2; hs = []; k = []
        for f in range(floors):
            zf = z00 + (0 if f == 0 else g + (f - 1) * fl)
            for i in range(n):
                x = m0 + i * bay; bal = main and i % 5 in (1, 3)
                if f == 0 and shop and main: hs.append((x - 1.25, x + 1.25, zf + .35, zf + 2.75)); k.append('shop')
                elif not main and i % 3 != 1: continue
                else: w = 1.45 if i % 5 != 2 else 1.1; hs.append((x - w / 2, x + w / 2, zf + .85, zf + 2.3)); k.append('bal' if bal and f else 'std')
        wall(b, bm, L, 0, H, hs)
        for (h, q) in zip(hs, k):
            window(b, h, fr, rnd, 'shop' if q == 'shop' else 'std', cur=q != 'shop')
            if q != 'shop': b.box(con, h[0] - .15, h[1] + .15, -.01, .02, h[3], h[3] + .16)
            else: b.box(curtain((.40, .38, .33)), h[0] + .2, h[1] - .2, .145, .15, h[2] + .06, h[2] + .5)
            if q == 'bal':
                x0, x1, z = h[0] - .55, h[1] + .55, h[2] - .85; b.box(con, x0, x1, -.95, 0, z - .14, z); pc = rnd.choice(((.13, .22, .20), (.24, .30, .33), (.40, .33, .20), (.35, .34, .31), (.28, .10, .06)))
                pm = flat(pc, .8); b.box(pm, x0, x1, -.95, -.93, z + .1, z + .95); b.box(pm, x0, x0 + .02, -.95, 0, z + .1, z + .95); b.box(pm, x1 - .02, x1, -.95, 0, z + .1, z + .95); rl = flat((.12, .12, .11), .6, .5); b.box(rl, x0 - .01, x1 + .01, -.97, -.92, z + .98, z + 1.02)
                if rnd.random() < .5:                 # washing line
                    y = -1.0; xx = x0 + .2
                    while xx < x1 - .4: w = rnd.uniform(.25, .5); b.quad(curtain(rnd.choice(((.62, .60, .56), (.20, .28, .40), (.45, .16, .13), (.55, .48, .30)))), (xx, y, z + 1.05 - rnd.uniform(.4, .75)), (xx + w, y, z + 1.05 - rnd.uniform(.4, .75)), (xx + w, y, z + 1.04), (xx, y, z + 1.04)); xx += w + .06
        b.box(con, -.12, L + .12, -.22, 0, H - .02, H + .16); b.box(plaster((.30, .28, .25), .6), 0, L, -.03, 0, 0, .55)
        if main and shop: b.box(con, 0, L, -1.1, 0, z00 + g - .30, z00 + g - .14)
    side(W, True); base = b.T.copy()
    b.T = base @ Matrix.Translation((W, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); side(D, False)
    b.T = base @ Matrix.Translation((0, D, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); side(D, False); b.T = base
    b.quad(flat((.07, .07, .07), .95), (0, 0, H + .1), (W, 0, H + .1), (W, D, H + .1), (0, D, H + .1))
    for i in range(int(W / 11)):
        x = 5 + i * 11; b.box(bm, x, x + .9, D * .5, D * .5 + .5, H, H + .95); al = flat((.35, .35, .35), .4, .9); b.tube(al, (x + 3, 3, H), (x + 3, 3, H + 3.2), .025)
        for j in range(4): b.tube(al, (x + 2.4 + j * .06, 2.6 + j * .22, H + 3), (x + 3.6 - j * .06, 2.6 + j * .22, H + 3), .01)
    red = flat((.40, .035, .025), .5)
    if shop:
        x = 0
        for t, xx in shop: label(coll, t, .78, base @ Matrix.Translation((xx, -1.14, z00 + g + .30)), red, FN, .05, .92)
        b.box(flat((.2, .2, .2), .5, .6), shop[0][1] - 4, shop[-1][1] + 4, -1.12, -1.09, z00 + g - .12, z00 + g - .08)
    if slogan:
        label(coll, slogan, 1.7, base @ Matrix.Translation((W * .42, .6, H + 1.45)), red, FN, .05)
        for i in range(12): x = W * .42 - 8 + i * 1.45; b.tube(flat((.15, .15, .14), .6, .5), (x, .75, H), (x, .75, H + 2.2), .03)
    return b


def palace(coll, T, W=38, D=26):
    """Reconstruction of the Oil Workers' Palace of Culture (1959): yellow walls, white quoins, 4 round columns, entablature with letters."""
    rnd = random.Random(9); b = Batch(coll, 'dk'); b.T = T; wm = plaster((.66, .46, .19), .35); tm = plaster((.74, .72, .67), .35); H = 10.4; st = tex('concrete_wall_006', 2.5, (2.1, 2.05, 1.95)); fr = flat((.50, .48, .43), .5); cx = W / 2; pw = 14.5
    hs = []
    for i in range(3):
        for x in (3 + i * 3.4, W - 3 - i * 3.4): hs += [(x - .8, x + .8, 1.9, 4.6), (x - .7, x + .7, 5.9, 8.3)]
    for q in (-3.9, 0, 3.9): hs += [(cx + q - 1.0, cx + q + 1.0, 1.25, 4.5), (cx + q - .9, cx + q + .9, 5.7, 8.5)]
    wall(b, wm, W, 0, H, hs, tm, .25)
    for h in hs:
        if h[2] == 1.25:
            b.box(flat((.17, .08, .035), .5), h[0], h[1], .18, .25, h[2], 3.6); window(b, (h[0], h[1], 3.6, 4.5), fr, rnd, 'cross', False, .25, False)
        else: window(b, h, fr, rnd, 'cross', True, .25, rnd.random() < .5)
        a, c, d, e = h; [b.box(tm, *r, -.07, 0, *z) for r, z in (((a - .2, a), (d, e + .2)), ((c, c + .2), (d, e + .2)), ((a, c), (e, e + .2)))]
        n = 10                                          # arched heads as white archivolts
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n; r = (c - a) / 2 + .2; mx = (a + c) / 2
            if d in (1.9,): b.quad(tm, (mx + r * math.cos(t0), -.07, e + .2), (mx + r * math.cos(t0), -.07, e + .2 + .55 * math.sin(t0)), (mx + r * math.cos(t1), -.07, e + .2 + .55 * math.sin(t1)), (mx + r * math.cos(t1), -.07, e + .2))
    b.box(st, -.1, W + .1, -.12, 0, 0, 1.15); b.box(tm, 0, W, -.1, 0, 5.0, 5.3); b.box(tm, -.5, W + .5, -.55, .2, H, H + .35); b.box(tm, -.2, W + .2, -.2, .2, H - .5, H); b.box(tm, 0, W, 0, .3, H + .35, H + 1.2)
    for x in (0, W - .9, cx - pw / 2 - .9, cx + pw / 2):
        z = 1.2
        while z < H - .8: b.box(tm, x, x + .9, -.10, 0, z, z + .42); z += .50
    for i in range(7): b.box(st, cx - pw / 2 - .8, cx + pw / 2 + .8, -6.0 + i * .36, 0, 0, .165 * (i + 1))
    for i in range(4):
        x = cx - pw / 2 + 1.2 + i * (pw - 2.4) / 3; b.box(tm, x - .72, x + .72, -3.52, -2.08, 1.15, 1.5); b.tube(tm, (x, -2.8, 1.5), (x, -2.8, 9.0), .56, .47, 28); b.tube(tm, (x, -2.8, 9.0), (x, -2.8, 9.3), .5, .68, 28); b.box(tm, x - .74, x + .74, -3.54, -2.06, 9.3, 9.6)
    b.box(tm, cx - pw / 2, cx + pw / 2, -3.6, 0, 9.6, 11.5); b.box(tm, cx - pw / 2 - .4, cx + pw / 2 + .4, -4.0, 0, 11.5, 11.8)
    b.quad(tm, (cx - pw / 2 - .4, -3.7, 11.8), (cx + pw / 2 + .4, -3.7, 11.8), (cx, -3.7, 14.3))
    for sg in (-1, 1): b.quad(flat((.30, .31, .30), .5, .4), (cx + sg * (pw / 2 + .5), -4.1, 11.75), (cx, -4.1, 14.5), (cx, 4, 14.5), (cx + sg * (pw / 2 + .5), 4, 11.75))
    red = flat((.42, .03, .02), .5); label(coll, 'ДВОРЕЦ КУЛЬТУРЫ НЕФТЯНИКОВ', .86, b.T @ Matrix.Translation((cx, -3.66, 10.55)), red, FS, .05, .86)
    b.quad(flat((.42, .035, .025), .8), (cx - 5.9, -2.0, 8.0), (cx + 5.9, -2.0, 8.0), (cx + 5.9, -2.0, 9.2), (cx - 5.9, -2.0, 9.2)); label(coll, 'СЛАВА ТРУДУ!', .85, b.T @ Matrix.Translation((cx, -2.03, 8.58)), flat((.75, .72, .62), .6), FN, .005)
    base = b.T.copy(); b.T = base @ Matrix.Translation((0, D, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); wall(b, wm, D, 0, H, []); b.T = base @ Matrix.Translation((W, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); wall(b, wm, D, 0, H, []); b.T = base
    b.quad(flat((.2, .2, .2), .8), (0, 0, H + .3), (W, 0, H + .3), (W, D, H + .3), (0, D, H + .3)); return b


def kiosk(coll, T, title='СОЮЗПЕЧАТЬ', col=(.10, .22, .25)):
    """Newspaper kiosk: painted timber lower panels, glazed top with displayed papers and magazines (plain graphic blocks, no fake front pages)."""
    b = Batch(coll, 'kiosk'); b.T = T; rnd = random.Random(4); m = flat(col, .55); tr = flat((.58, .56, .50), .5); W, D = 2.7, 2.1
    b.box(tex('concrete_wall_006', 2., (1.6, 1.55, 1.5)), -.15, W + .15, -.15, D + .15, 0, .12)
    b.box(m, 0, W, 0, D, .12, .95); b.box(flat((.07, .075, .08), .9), .12, W - .12, .30, D - .12, .95, 2.35)
    for i in range(19): x = i * W / 19; b.box(flat(tuple(q * .6 for q in col), .6), x, x + .012, -.006, 0, .12, .95)
    for x in (0, W * .30, W * .70, W - .07): b.box(tr, x, x + .07, 0, .07, .95, 2.35)
    for x in (0, W - .07): b.box(tr, x, x + .07, D - .07, D, .95, 2.35)
    b.box(tr, 0, W, 0, .07, .93, 1.0); b.box(tr, 0, W, 0, .07, 1.62, 1.66); b.box(m, -.08, W + .08, -.08, D + .08, 2.35, 2.75); b.box(flat((.30, .31, .30), .5, .4), -.35, W + .35, -.45, D + .2, 2.75, 2.82)
    b.quad(pane(1.), (0, .05, .95), (W, .05, .95), (W, .05, 2.35), (0, .05, 2.35)); b.box(tr, W * .32, W * .68, -.32, .02, .95, 1.0)
    for x0, x1 in ((.10, W * .29), (W * .73, W - .1)):
        for r in range(4):
            x = x0
            while x < x1 - .15: w = rnd.uniform(.15, .23); z = 1.02 + r * .33; c = rnd.choice(((.62, .59, .50), (.60, .58, .52), (.45, .06, .04), (.12, .25, .40), (.55, .42, .12), (.22, .34, .20))); b.box(flat(c, .7), x, min(x + w, x1), .02, .045, z, z + .28); b.box(flat((.10, .09, .08), .8), x + .02, min(x + w, x1) - .02, .015, .02, z + .20, z + .24); x += w + .03
    label(coll, title, .30, T @ Matrix.Translation((W / 2, -.095, 2.55)), flat((.72, .69, .60), .5), FN, .008, .9); b2 = b.T; b.T = T @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Translation((-D, 0, 0)); b.quad(pane(1.), (.07, -.01, 1.0), (D - .07, -.01, 1.0), (D - .07, -.01, 2.3), (.07, -.01, 2.3)); label(coll, title, .24, b.T @ Matrix.Translation((D / 2, -.095, 2.55)), flat((.72, .69, .60), .5), FN, .008, .9); b.T = b2; return b


def pole(b, x, y, h=8.6, side=1, lamp=True, lean=0.):
    """Timber pole on a reinforced-concrete footing (пасынок), crossarms with porcelain insulators, tin-shade street lamp."""
    w = tex('worn_planks', 1.2, (.55, .50, .46)); c = tex('concrete_wall_006', 1.5, (1.7, 1.65, 1.55)); mt = flat((.12, .12, .115), .6, .5); wh = flat((.66, .64, .58), .25)
    b.box(c, x - .10, x + .10, y + .10, y + .30, 0, 2.7); top = Vector((x + lean, y, h)); b.tube(w, (x, y, .4), top, .13, .085, 12)
    for z in (.9, 2.2): b.tube(mt, (x, y + .08, z), (x, y + .08, z + .09), .235, n=12)
    pts = []
    for z, n in ((h - .35, 1.0), (h - 1.0, .8)):
        b.box(w, x + lean - n, x + lean + n, y - .16, y - .06, z - .05, z + .05)
        for q in (-n + .1, -n * .35, n * .35, n - .1): b.tube(mt, (x + lean + q, y - .11, z), (x + lean + q, y - .11, z + .14), .012); b.tube(wh, (x + lean + q, y - .11, z + .12), (x + lean + q, y - .11, z + .24), .048, .03); pts.append(Vector((x + lean + q, y - .11, z + .2)))
    if lamp:
        a = Vector((x + lean, y, h - 1.9)); e = a + Vector((side * 1.35, 0, .55)); b.tube(mt, a, e, .024); b.tube(mt, a + Vector((0, 0, .75)), e, .008); b.tube(flat((.13, .20, .17), .5), e + Vector((0, 0, -.02)), e + Vector((0, 0, -.22)), .06, .24, 18, False); b.tube(flat((.7, .68, .6), .3), e + Vector((0, 0, -.12)), e + Vector((0, 0, -.27)), .07, .05, 12)
    return pts


def wires(coll, A, B, sag=.55):
    cu = bpy.data.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; cu.bevel_resolution = 1; cu.materials.append(flat((.03, .03, .03), .6, .5))
    for p, q in zip(A, B):
        s = cu.splines.new('POLY'); s.points.add(14)
        for i in range(15): t = i / 14; v = p.lerp(q, t); s.points[i].co = (v.x, v.y, v.z - sag * 4 * t * (1 - t), 1)
    o = bpy.data.objects.new('wire', cu); coll.objects.link(o)


def sign(coll, b, x, y, kind, face=-1, h=2.5):
    """GOST 10807-78 plates on a steel post: 5.12 bus stop, 5.16 pedestrian crossing."""
    mt = flat((.42, .42, .40), .5, .5); b.tube(mt, (x, y, 0), (x, y, h + .55), .03); bl = flat((.03, .09, .28), .4); wh = flat((.72, .72, .68), .4); bk = flat((.015, .015, .015), .5); f = face; Y = y + f * .04
    def pl(m, x0, x1, z0, z1, o): b.box(m, x + x0, x + x1, min(Y + f * o, Y + f * (o + .004)), max(Y + f * o, Y + f * (o + .004)), h + z0, h + z1)
    if kind == 'bus':
        pl(bl, -.25, .25, -.30, .45, 0); pl(wh, -.18, .18, -.10, .30, .006); pl(bk, -.13, .13, -.02, .20, .012); pl(wh, -.11, .11, .08, .17, .018); [pl(bk, q - .025, q + .025, -.055, 0, .012) for q in (-.07, .07)]
        pl(flat((.70, .66, .52), .6), -.25, .25, -.62, -.34, 0)
    else:
        pl(bl, -.33, .33, -.2, .46, 0); M = Matrix.Translation((x, Y + f * .008, h)) @ (Matrix.Identity(4) if f < 0 else Matrix.Rotation(math.pi, 4, 'Z')); V = Batch(coll, 'sg'); V.T = M; V.quad(wh, (-.27, 0, -.15), (.27, 0, -.15), (0, 0, .41)); [V.box(bk, q - .012, q + .012, -.004, 0, -.12, -.06) for q in (-.15, -.08, 0, .08, .15)]; V.box(bk, -.02, .03, -.004, 0, .06, .20); V.tube(bk, (.005, -.002, .24), (.005, -.004, .24), .03); V.tube(bk, (0, -.003, .07), (-.07, -.003, -.05), .013); V.tube(bk, (.01, -.003, .07), (.06, -.003, -.05), .013); V.flush()


def signboard(coll, x0, x1, y, z0, z1, wall_x):
    """Painted projecting shop sign carrying the channel logo (branding/signboard.png): the film's only branding."""
    t = NT('jki_sign'); i = t.n('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(R + '../../branding/signboard.png'), check_existing=True); c = t.mix(t.ma('MULTIPLY', t.noise(2.2, 6, .5, .72, st=(2, 2, .3)), .30), i.outputs[0], (.13, .02, .015)); m = t.done(c, .5, .3)
    V = [(x0, y - .05, z0), (x1, y - .05, z0), (x1, y - .05, z1), (x0, y - .05, z1), (x1, y + .05, z0), (x0, y + .05, z0), (x0, y + .05, z1), (x1, y + .05, z1)]; me = bpy.data.meshes.new('sb'); me.from_pydata(V, [], [(0, 1, 2, 3), (4, 5, 6, 7)]); uv = me.uv_layers.new()
    for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)) * 2): uv.data[k].uv = q
    me.materials.append(m); coll.objects.link(bpy.data.objects.new('sb', me)); b = Batch(coll, 'sbf'); f = flat((.09, .085, .08), .5, .6); b.box(f, x0 - .05, x1 + .05, y - .045, y + .045, z0 - .05, z1 + .05)
    for z in (z0 + .1, z1 - .1): b.tube(f, (x1, y, z), (wall_x, y, z), .025)
    b.tube(f, (x0 + .3, y, z1 + .05), (wall_x, y, z1 + .9), .012); b.flush()


def fence(b, x, y0, y1, m=None):
    """Low picket fence between white-washed brick pillars (as on old photos of the town)."""
    m = m or flat((.14, .23, .19), .7); p = plaster((.66, .64, .59), .8); n = max(1, round((y1 - y0) / 3.1)); s = (y1 - y0) / n; rnd = random.Random(int(y0 * 7))
    for i in range(n + 1): y = y0 + i * s; b.box(p, x - .2, x + .2, y - .2, y + .2, 0, 1.25); b.box(p, x - .25, x + .25, y - .25, y + .25, 1.25, 1.34)
    for i in range(n):
        a = y0 + i * s + .2; e = a + s - .4; b.box(p, x - .12, x + .12, a, e, 0, .28)
        for z in (.45, .95): b.box(m, x - .02, x + .02, a, e, z, z + .06)
        k = int((e - a) / .115)
        for j in range(k):
            if rnd.random() < .03: continue
            yy = a + (j + .2) * .115; t = 1.16 + rnd.uniform(-.015, .015); b.quad(m, (x + .03, yy, .33), (x + .03, yy + .07, .33), (x + .03, yy + .07, t), (x + .03, yy + .035, t + .05), (x + .03, yy, t))


# ---------------------------------------------------------------- vegetation
def _lib(name, obj):
    with bpy.data.libraries.load(f'{R}mod/{name}/{name}.blend') as (s, d): d.objects = [obj]
    return d.objects[0]


def autumn(m, warm=.6, val=1.):
    """Push scanned summer foliage to September: patchy yellow-green to ochre."""
    m = m.copy(); t = m.node_tree; im = next((n for n in t.nodes if n.type == 'TEX_IMAGE' and n.image and 'diff' in (n.image.name + n.image.filepath).lower()), None)
    if not im: print('autumn: no diffuse in', m.name, [(n.type, n.image and n.image.name) for n in t.nodes if n.type == 'TEX_IMAGE']); return m
    src = im.outputs[0]; outs = [l.to_socket for l in src.links]; g = t.nodes.new('ShaderNodeNewGeometry'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 8; t.links.new(g.outputs['Position'], n.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (.85, .95, .55, 1); r.color_ramp.elements[1].color = (2.6 * val, 1.45 * val, .30, 1); e = r.color_ramp.elements.new(.53); e.color = (1.7 * val, 1.35 * val, .45, 1); t.links.new(n.outputs[0], r.inputs[0])
    x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = warm; t.links.new(src, x.inputs[6]); t.links.new(r.outputs[0], x.inputs[7]); [t.links.new(x.outputs[2], k) for k in outs]; return m


def tree_src(kind='tree_small_02', warm=.8):
    o = _lib(kind, kind + '_LOD1'); me = o.data
    for i, m in enumerate(me.materials):
        if 'leaves' in m.name: me.materials[i] = autumn(m, warm)
        elif 'trunk' in m.name or m.name == kind: me.materials[i] = whitewash()
    return me


def inst(coll, me, x, y, s, rz, z=0, sz=None, tilt=0):
    o = bpy.data.objects.new('i', me); o.location = (x, y, z); o.scale = (s, s, sz or s); o.rotation_euler = (tilt, 0, rz); coll.objects.link(o); return o


def scatter_grass(coll, zones, n, seed=5, cam=None):
    """zones = [(x0, x1, y0, y1)]"""
    rnd = random.Random(seed); K = []
    for k in ('large_a_LOD2', 'large_b_LOD2', 'large_c_LOD2', 'mid_a_LOD2', 'mid_b_LOD2', 'tall_a_LOD2', 'tall_b_LOD2', 'small_a_LOD2'):
        o = _lib('grass_medium_01', 'grass_medium_01_' + k); o.data.materials[0] = bpy.data.materials.get('gr_aut') or autumn(o.data.materials[0], .75, .8); o.data.materials[0].name = 'gr_aut'; K.append(o.data)
    A = [(z[1] - z[0]) * (z[3] - z[2]) for z in zones]
    for i in range(n):
        z = rnd.choices(zones, A)[0]; inst(coll, rnd.choice(K), rnd.uniform(z[0], z[1]), rnd.uniform(z[2], z[3]), rnd.uniform(.7, 1.5), rnd.uniform(0, 6.3), .0)


def leaves(coll, zones, n, seed=8):
    rnd = np.random.default_rng(seed); cols = [(.42, .24, .05), (.50, .33, .07), (.30, .15, .04), (.22, .11, .04), (.36, .33, .08)]; A = np.array([(z[1] - z[0]) * (z[3] - z[2]) * (z[4] if len(z) > 4 else 1) for z in zones]); P = A / A.sum()
    for c in cols:
        V, F = [], []
        for _ in range(n // len(cols)):
            z = zones[rnd.choice(len(zones), p=P)]; x, y = rnd.uniform(z[0], z[1]), rnd.uniform(z[2], z[3]); s = rnd.uniform(.022, .048); a = rnd.uniform(0, 6.3); h = z[5] if len(z) > 5 else .012; i = len(V)
            for r, t in ((1, 0), (.55, 1.1), (.6, 2.3), (.9, 3.14), (.6, 3.98), (.55, 5.18)): V.append((x + s * r * math.cos(a + t), y + s * r * math.sin(a + t), h - .007 + rnd.uniform(0, .007)))
            F.append(tuple(range(i, i + 6)))
        me = bpy.data.meshes.new('lv'); me.from_pydata(V, [], F); me.materials.append(flat(c, .75)); coll.objects.link(bpy.data.objects.new('lv', me))


def crow(coll, loc, s=.5, flap=.3, rz=0.):
    m = flat((.02, .02, .022), .8); V = [(0, -.45, 0), (.06, 0, .02), (0, .5, 0), (-.06, 0, .02), (.55, .02, flap * .8), (1.05, .18, flap), (.5, .24, flap * .7), (-.55, .02, flap * .8), (-1.05, .18, flap), (-.5, .24, flap * .7)]; F = [(0, 1, 2, 3), (1, 4, 5, 6), (1, 6, 2), (3, 8, 7), (3, 9, 8), (3, 2, 9)]
    me = bpy.data.meshes.new('crow'); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new('crow', me); o.location = loc; o.scale = (s,) * 3; o.rotation_euler.z = rz; coll.objects.link(o)
