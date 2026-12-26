"""Construction machines, workers and vehicles. Every vehicle faces +x with its wheels on z = 0 and is centred on the origin."""
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
from mesh import *
from materials import M
HERE = os.path.dirname(os.path.abspath(__file__)); LOGO = os.path.join(HERE, '..', 'assets', 'justknowit_badge_wide.png'); AR = 1032 / 480

def paints():
    def p(name, col, rough=.4, metal=0., emit=None, es=0.):
        s = Sh(name); M[name] = s.out(s.bsdf(col, rough, metal, emit=emit, es=es))
    p('m_yel', (.80, .42, .02), .38); p('m_dark', (.030, .031, .034), .5); p('m_glass', (.02, .035, .045), .08); p('m_red', (.62, .012, .018), .35); p('m_white', (.80, .80, .78), .35); p('m_or', (.85, .20, .02), .45); p('hiviz', (.80, .72, .02), .6, emit=(.8, .72, .02), es=.12); p('trou', (.05, .07, .13), .8)
    p('rebar', (.24, .105, .055), .6, .4); p('m_tail', (.6, .01, .01), .3, emit=(1, .02, .01), es=2.2); p('m_head', (.9, .9, .85), .2, emit=(1, .95, .8), es=3.); p('ply', (.42, .27, .13), .7); p('wet', (.30, .30, .285), .28); p('hotmix', (.022, .022, .024), .55); p('m_blue', (.02, .10, .30), .4)
    s = Sh('glow'); M['glow'] = s.out(s.bsdf((1, .3, .02), .5, emit=(1., .27, .012), es=3.2), haze=False)
    s = Sh('jki'); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); t.image = image(LOGO); M['jki'] = s.out(s.bsdf(t.outputs[0], .45, emit=t.outputs[0], es=.22))

def logo(c, right, up, w, name='logo'):
    """Just KnowIt panel centred on c; right/up as seen by the reader"""
    c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * w / AR / 2
    o = raw_mesh(name, [c - r - u, c + r - u, c + r + u, c - r + u], [(0, 1, 2, 3)], None, False); q = o.data.uv_layers.new(name='uv'); q.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); o.data.materials.append(M['jki']); return o

def join(objs, name):
    """bake several objects into one mesh object, keeping materials and uvs"""
    bpy.context.view_layer.update()
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs:
        if o.data.users > 1: o.data = o.data.copy()
        mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix(); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = objs[0]; o.name = name; o.select_set(False); return o

def wheel(mb, x, y, r=.5, w=.32):
    mb.cyl((x, y - w / 2, r), (x, y + w / 2, r), r, M['m_dark'], 18); s = 1 if y > 0 else -1; mb.cyl((x, y + s * (w / 2 - .02), r), (x, y + s * (w / 2 + .015), r), r * .52, M['steel'], 12)

def cab(mb, x, col, w=2.45, h=2.5, l=1.95, z=.75):
    """Indian style flat-nosed truck cab, nose at x + l"""
    V = [(x, z), (x + l, z), (x + l, z + h * .42), (x + l - .22, z + h), (x + .05, z + h)]; n = len(V); P = [(a, s * w / 2, b) for s in (-1, 1) for a, b in V]
    mb.add(P, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)], M[col])
    a, b = np.array(V[2]), np.array(V[3]); p, q = a + (b - a) * .08, a + (b - a) * .86; f = lambda v, y: (v[0] + .012, y, v[1]); mb.add([f(p, -w * .44), f(p, w * .44), f(q, w * .42), f(q, -w * .42)], [(0, 1, 2, 3)], M['m_glass'])
    for s in (-1, 1):
        mb.box((x + l * .55, s * (w / 2 + .006), z + h * .68), (l * .52, .02, h * .32), M['m_glass']); mb.box((x + l + .02, s * w * .37, z + .38), (.06, .34, .22), M['m_head']); mb.box((x + l - .1, s * (w / 2 + .22), z + h * .66), (.08, .22, .5), M['m_dark'])
    mb.box((x + l + .03, 0, z + .02), (.16, w, .34), M['m_dark']); mb.box((x + l + .02, 0, z + .52), (.05, w * .5, .3), M['m_dark'])

def box_truck(col='m_red', L=9.6, body='m_white', brand=True):
    """goods truck with Just KnowIt panels on both sides and the rear door"""
    mb = MB(); x0 = -L / 2; bl = L - 2.35; h = 2.75; mb.box((x0 + bl / 2, 0, 1.28 + h / 2), (bl, 2.55, h), M[body]); mb.box((0, 0, .85), (L - .4, 1., .3), M['m_dark']); cab(mb, x0 + bl + .2, col)
    for y in (-1.28, 1.28):
        for z in (1.33, 1.28 + h - .04): mb.box((x0 + bl / 2, y, z), (bl + .04, .06, .12), M[col])
        mb.box((x0 + bl / 2 - .4, y * .97, .74), (bl * .34, .05, .35), M['m_dark'])
    for y in (-1.02, 1.02):
        for x in (x0 + 1.5, x0 + 2.75, x0 + L - 1.5): wheel(mb, x, y)
        mb.box((x0 - .02, y, 1.02), (.06, .34, .18), M['m_tail'])
    mb.box((x0 - .02, 0, .8), (.08, 2.4, .16), M['m_dark']); w = min(bl * .8, 2.35 * AR); z = 1.28 + h / 2
    if not brand: return mb.obj('truck')
    return join([mb.obj('t'), logo((x0 + bl / 2, -1.30, z), (1, 0, 0), (0, 0, 1), w), logo((x0 + bl / 2, 1.30, z), (-1, 0, 0), (0, 0, 1), w), logo((x0 - .02, 0, z + .1), (0, -1, 0), (0, 0, 1), 2.35)], 'jkitruck')

def tipper(col='m_or'):
    mb = MB(); cab(mb, 1.9, col); mb.box((0, 0, .9), (7.6, 1., .3), M['m_dark']); V = [(-3.9, 1.3), (1.6, 1.15), (1.6, 2.9), (-3.7, 2.7)]; P = [(a, s * 1.25, b) for s in (-1, 1) for a, b in V]; mb.add(P, [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], M[col])
    mb.box((-1., 0, 2.62), (5.1, 2.3, .3), M['earth'])
    for y in (-1.27, 1.27):
        for x in np.arange(-3.3, 1.6, .95): mb.box((x, y, 2.), (.14, .1, 1.5), M['m_dark'])
    for y in (-1.02, 1.02): [wheel(mb, x, y, .54) for x in (-2.7, -1.35, 2.6)]
    return mb.obj('tipper')

def mixer():
    """transit mixer: returns (truck, drum); the drum turns about its own axis"""
    mb = MB(); cab(mb, 2.2, 'm_white'); mb.box((0, 0, .9), (8.2, 1., .3), M['m_dark']); mb.box((1.5, 0, 1.9), (.4, 2.2, 1.7), M['m_yel']); mb.box((-3.3, 0, 1.9), (.4, 2.2, 1.8), M['m_yel']); mb.box((-4.3, 0, 1.9), (1.3, .7, .12), M['m_dark']); mb.lathe((-3.9, 0, 3.6), (-4.5, 0, 4.6), [(0, .35), (1., .95)], M['m_yel'], 16, False)
    for y in (-1.02, 1.02): [wheel(mb, x, y, .54) for x in (-2.9, -1.55, 2.9)]
    d = MB(); d.lathe((1.35, 0, 0), (-3.7, 0, 0), [(0, .5), (.7, 1.12), (2., 1.22), (3.6, .95), (5., .5)], M['m_white'], 28)
    for k in range(2): d.tube([(1.0 - 4.2 * u, (1.24 - .55 * max(u - .35, 0)) * math.cos(a), (1.24 - .55 * max(u - .35, 0)) * math.sin(a)) for u in np.linspace(.12, .95, 40) for a in (u * 9 + k * math.pi,)], .09, M['m_red'], 5)
    o, e = mb.obj('mixer'), d.obj('drum'); e.parent = o; e.location = (0, 0, 2.62); e.rotation_euler = (0, math.radians(11), 0); return o, e

def excavator():
    """returns dict of parented parts: base (tracks), up (house), boom, arm, bucket"""
    b = MB(); Y, D = M['m_yel'], M['m_dark']
    for y in (-1.25, 1.25):
        P = [(-1.9, .45), (-1.6, .95), (1.6, .95), (1.9, .45), (1.55, 0), (-1.55, 0)]; V = [(a, y + s * .3, z) for s in (-1, 1) for a, z in P]; n = 6; b.add(V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)], D)
        for x in np.linspace(-1.4, 1.4, 6): b.cyl((x, y - .32, .4), (x, y + .32, .4), .2, M['steel_dark'], 10)
    b.box((0, 0, .75), (2.2, 2., .5), D); base = b.obj('ex_base')
    u = MB(); u.cyl((0, 0, 1.), (0, 0, 1.2), .8, D, 18); u.box((-.7, 0, 1.75), (3.1, 2.6, 1.1), Y); u.box((-2., 0, 1.7), (.7, 2.7, 1.2), D); u.box((.45, .8, 2.45), (1.6, 1., 1.75), Y); u.box((.47, .8, 2.62), (1.63, 1.03, 1.15), M['m_glass']); u.box((-1., -.3, 2.4), (1.2, 1.3, .25), D); up = u.obj('ex_up'); up.parent = base
    k = MB(); k.tube([(0, 0, 0), (1.5, 0, 1.75), (3., 0, 2.35), (5.2, 0, 1.9)], [.3, .36, .32, .22], Y, 4); k.cyl((.5, .32, -.3), (2.4, .32, 1.7), .09, M['steel'], 8); k.cyl((.5, -.32, -.3), (2.4, -.32, 1.7), .09, M['steel'], 8); boom = k.obj('ex_boom'); boom.parent = up; boom.location = (1., -.25, 1.5)
    a = MB(); a.tube([(-.6, 0, .35), (0, 0, 0), (2.8, 0, -.1)], [.16, .26, .15], Y, 4); arm = a.obj('ex_arm'); arm.parent = boom; arm.location = (5.2, 0, 1.9)
    c = MB(); P = [(0, .1), (.75, -.1), (1.05, -.65), (.65, -1.15), (.05, -1.2)]; V = [(x, s * .55, z) for s in (-1, 1) for x, z in P]; c.add(V, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 1, i + 6, i + 5) for i in range(4)], D)
    for y in np.linspace(-.5, .5, 5): c.box((-.12, y, -1.22), (.36, .1, .07), M['steel'])
    bk = c.obj('ex_bucket'); bk.parent = arm; bk.location = (2.8, 0, -.1); return dict(base=base, up=up, boom=boom, arm=arm, bucket=bk)

def dig(E, t):
    """pose the excavator on a dig-swing-dump cycle, t in cycles"""
    from scipy.interpolate import PchipInterpolator as P
    K = np.array([(0, 0, 14, 68, 35), (.22, 0, 26, 95, 95), (.40, 0, -8, 95, 130), (.58, 95, -14, 70, 125), (.70, 95, -10, 50, 20), (.88, 10, -4, 52, 20), (1, 0, 14, 68, 35)], float); v = P(K[:, 0], K[:, 1:])(t % 1); r = np.radians(v)
    E['up'].rotation_euler = (0, 0, r[0]); E['boom'].rotation_euler = (0, r[1], 0); E['arm'].rotation_euler = (0, r[2], 0); E['bucket'].rotation_euler = (0, r[3] - .6, 0)

def paver():
    mb = MB(); Y, D = M['m_yel'], M['m_dark']
    for y in (-1.15, 1.15): mb.box((.2, y, .45), (3.6, .45, .85), D)
    mb.box((-.1, 0, 1.45), (3.4, 2.5, 1.1), Y); V = [(1.7, .5), (3.3, .5), (3.6, 1.5), (1.7, 1.5)]
    for s in (-1, 1): mb.box((2.6, s * 1.75, 1.05), (1.8, .1, 1.1), Y); mb.box((-2.3, s * 1.9, .35), (1.1, 3.6, .55), D)
    mb.box((2.6, 0, .95), (1.7, 3.3, .55), M['hotmix']); mb.box((-2.3, 0, .72), (.9, 7.2, .1), Y); mb.box((-2.95, 0, .55), (.5, 7.2, .08), M['steel'])
    for x in (-1.6, 1.): 
        for y in (-1.1, 1.1): mb.cyl((x, y, 2.), (x, y, 3.5), .05, D, 6)
    mb.box((-.3, 0, 3.55), (3.3, 2.7, .12), Y); mb.box((-.6, .5, 2.2), (.5, .5, .6), D); return mb.obj('paver')

def roller():
    mb = MB(); Y, D = M['m_yel'], M['m_dark']
    for x in (-1.55, 1.55): mb.cyl((x, -1., .68), (x, 1., .68), .68, M['steel'], 26); mb.box((x, 0, 1.45), (1.2, 2.2, .22), Y); [mb.box((x, y, 1.), (.25, .1, .9), Y) for y in (-1.07, 1.07)]
    mb.box((0, 0, 1.3), (1.9, 1.9, .9), Y); mb.box((0, 0, 1.95), (.6, .7, .7), D)
    for x in (-.8, .8): [mb.cyl((x, y, 1.7), (x, y, 3.), .045, D, 6) for y in (-.85, .85)]
    mb.box((0, 0, 3.05), (2.1, 2.1, .1), Y); return mb.obj('roller')

def worker(pose=0, hat='m_yel'):
    """safety-vest site worker, 1.72 m tall, seen from 8 m or more. pose 0 stand/point, 1 bend/work, 2 walk, 3 signal"""
    mb = MB(); sk, vt, tr = M['skin'], M['hiviz'], M['trou']; le = {0: .04, 1: .6, 2: .1, 3: 0.}[pose]; ax = np.array([math.sin(le), 0, math.cos(le)]); hip = np.array([0, 0, .92]); ch = hip + ax * .46; hd = hip + ax * .74 + np.array([.02, 0, 0])
    mb.tube([hip - ax * .04, hip + ax * .14, ch, hip + ax * .55, hip + ax * .60], [.14, .16, .185, .13, .07], vt, 10); mb.tube([hip + ax * .20, hip + ax * .25], [.172, .172], M['m_white'], 10)
    mb.tube([hd - ax * .13, hd - ax * .07, hd, hd + ax * .08, hd + ax * .12], [.05, .085, .10, .085, .03], sk, 10); mb.tube([hd + ax * .035, hd + ax * .05, hd + ax * .10, hd + ax * .145, hd + ax * .165], [.155, .13, .125, .08, .01], M[hat], 14)
    ft = {0: ((.03, .13), (-.03, -.13)), 1: ((.22, .15), (-.14, -.15)), 2: ((.30, .10), (-.30, -.10)), 3: ((0, .15), (0, -.15))}[pose]; hs = {0: ((.62, .22, 1.45), (.10, -.28, .92)), 1: ((.72, .16, .62), (.70, -.16, .66)), 2: ((-.22, .27, .98), (.26, -.27, 1.02)), 3: ((.12, .62, 1.85), (.12, -.62, 1.85))}[pose]
    for (x, y), h in zip(ft, hs):
        s = 1 if y > 0 else -1; k = np.array([x * .5 + .07, y * .95, .49]); mb.tube([hip + (0, s * .09, -.02), k, (x, y, .10)], [.10, .075, .055], tr, 8); mb.box((x + .06, y, .05), (.28, .11, .1), M['m_dark'])
        a = ch + ax * .05 + np.array([0, s * .2, 0]); h = np.array(h); e = (a + h) / 2 + np.array([-.05, s * .06, -.07]); mb.tube([a, e, h], [.062, .05, .035], M['m_or'], 7); mb.tube([h, h + (h - e) / np.linalg.norm(h - e) * .1], [.045, .03], sk, 6)
    return mb.obj(f'worker{pose}')

def pack(names=('sedan', 'terra', 'cubara', 'liga', 'citybus')):
    """the user's low-poly traffic pack, each vehicle baked to one mesh facing +x"""
    f = os.path.join(HERE, '..', 'assets', 'traffic.blend'); out = {}
    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.collections = ['TV_' + n for n in names]
    for n, c in zip(names, dst.collections):
        bpy.context.scene.collection.children.link(c); o = join([q for q in c.all_objects if q.type == 'MESH'], n); [k.objects.unlink(o) for k in list(o.users_collection)]; bpy.context.scene.collection.objects.link(o); o.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'Z')); V = np.array([v.co[:] for v in o.data.vertices]); o.data.transform(Matrix.Translation((-(V[:, 0].max() + V[:, 0].min()) / 2, -(V[:, 1].max() + V[:, 1].min()) / 2, -V[:, 2].min()))); out[n] = o; bpy.data.collections.remove(c)
    return out

def worn():
    """work clothes and skin: dust, faded patches and creases instead of flat colour"""
    for n, c, r, k in (('hiviz', (.58, .60, .06), .8, .5), ('trou', (.055, .075, .115), .9, .55), ('m_or', (.60, .17, .03), .8, .45), ('m_blue', (.045, .10, .20), .85, .5), ('skin', (.20, .098, .055), .52, .3)):
        s = Sh(n); p = s.objco(); a = s.noise(p, 4.5, 5, .65); b = s.noise(s.scale(p, (1, 1, .45)), 11., 4, .6, dist=1.2); col = s.mix(s.math('MULTIPLY', s.smooth(a, .42, .7), k), c, tuple(.45 * v + .55 * d for v, d in zip(c, (.17, .10, .06)))); M[n] = s.out(s.bsdf(col, r, nrm=s.bump(b, .55 if n != 'skin' else .12, .03), spec=.25))
