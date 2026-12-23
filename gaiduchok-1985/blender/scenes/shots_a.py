"""Museum-room shots (2B 2C 4D 4E 6D 7A) and the paper roll (6A 6B 6C). Each function returns scene, pose(u, t), grade preset."""
import bpy, math, os, random
from mathutils import Matrix, Vector
import s05_street as S, s04_museum as R4, people as P, town as T
E = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., u)))
L = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def area(c, loc, tgt, e, col, sx, sy, spread=math.pi):
    a = bpy.data.lights.new('ar', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y, a.energy, a.color, a.spread = sx, sy, e, col, spread; o = bpy.data.objects.new('ar', a); o.location = loc; o.rotation_euler = (Vector(loc) - Vector(tgt)).to_track_quat('Z', 'Y').to_euler(); c.objects.link(o); return o


def world(sc, col, k): w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = k


def hide(o, h): o.hide_render = h; o.hide_viewport = h


def sheet(c, name, w, h, seed, pic=True):
    """A loose clipping as its own object (origin at its centre); print is blocks and lines only."""
    r = random.Random(seed); b = T.Batch(c, name); ink = T.flat((.10, .085, .07), .9); b.quad(T.flat((.60, .53, .39), .85), (-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)); b.box(ink, -w * .42, w * .25, h * .37, h * .43, .0004, .0007)
    if pic: b.box(T.flat((.22, .19, .16), .9), -w * .42, -w * .02, h * .02, h * .32, .0004, .0007)
    for q in (0, 1):
        z = h * (-.02 if pic and not q else .32)
        while z > -h * .44: x0 = -w * .42 + q * w * .45; b.box(ink, x0, x0 + w * (.39 if r.random() < .85 else .2), z - .0022, z, .0004, .0006); z -= .0062
    e = bpy.data.objects.new(name, None); c.objects.link(e)
    for o in b.flush(): o.parent = e
    return e


def s2B():
    sc = R4.build(clips=11); c = bpy.data.collections['room']; p = R4.build.man; p.arm.location = (.06, -.14, 0); a = sheet(c, 'cut', .15, .19, 4); st = T.flat((.36, .35, .33), .28, 1.); b = T.Batch(c, 'sci')
    for q in (-1, 1): b.tube(st, (q * .004, .09, 0), (q * -.004, -.075, 0), .0045, .0015, 8); [b.tube(st, (q * .016 + .015 * math.cos(k * .7), .105 + .02 * math.sin(k * .7), 0), (q * .016 + .015 * math.cos(k * .7 + .7), .105 + .02 * math.sin(k * .7 + .7), 0), .003, n=8) for k in range(9)]
    e = bpy.data.objects.new('sc', None); c.objects.link(e); [setattr(o, 'parent', e) for o in b.flush()]; e.location = (-.13, -.83, .80); e.rotation_euler.z = -.75; area(c, (-.9, -1.3, 1.9), (0, -.65, .8), 5, (.6, .75, 1), .8, .8)
    def pose(u, t):
        k = E((u - .05) / .5); lift = E((u - .72) / .25); x, y = L(-.13, .015, k), L(-.55, -.66, k); z = R4.build.top + .09 * (1 - k) ** 1.5; p.stand(nod=16, lean=24)
        a.location = (x, y, z); a.rotation_euler = (.25 * (1 - k), 0, L(-.5, .06, k)); p.reach('R', (x - .10, y + .165 + .05 * lift, z + .035 + .06 * lift), fwd=(.42, -1, -.28), curl=14, thumb=14); p.reach('L', (.25, -.50 + .006 * math.sin(t * 2), .85), fwd=(-.55, -1, -.18), curl=10)
        x = L(-.10, .10, E(u)); S.camera(sc, (x - .02, -1.62, 1.62), (x * .6 + .02, -.60, .82), 78, 1.30, 5.6)
    return sc, pose, 'room'


def s2C():
    sc = R4.build(); p = R4.build.man
    def pose(u, t):
        br = .012 * math.sin(t * 1.5); k = E((t - 1.2) / 1.8); q = E((t - 3.4) / 1.2); p.stand(nod=12 - 15 * k + 3 * q, lean=17 + 60 * br, turn=-14 * k + 20 * q); R4.rest(p, 0); S.camera(sc, (.48 - .06 * E(u), -2.95 + .5 * E(u), 1.70), (.02, .3, 1.24), 37, 2.85 - .5 * E(u), 2.8)
    return sc, pose, 'room'


def s7A():
    sc = R4.build(man=False, mood='night'); c = bpy.data.collections['room']; b = T.Batch(c, 'chair'); w = R4.wood('dw', (1.6, .95, .6)); b.T = S.Z(.25, .12, 14)
    b.box(w, -.21, .21, -.2, .2, .43, .46); [b.box(w, x, x + .035, y, y + .035, 0, .43) for x in (-.2, .165) for y in (-.19, .155)]; [b.box(w, x, x + .035, .165, .2, .43, .93) for x in (-.2, .165)]; [b.box(w, -.2, .2, .17, .195, z, z + .07) for z in (.62, .84)]; b.flush(); R4.build.lamp.energy = 22
    def pose(u, t): R4.build.lamp.energy = 22 * (1 - .25 * (abs(math.sin(t * 23)) > .93 and 3.6 < t < 4.1)); S.camera(sc, (.42 + .06 * E(u), -2.45 - .5 * E(u), 1.70), (.02, .3, 1.12), 37, 2.0 + .5 * E(u), 2.8)
    return sc, pose, 'room'


def s4D():
    """29 December 1972: one room, one small showcase with oil samples and rock core (documented)."""
    sc = R4.build(man=False, desk=False, mood='day', full=False); c = bpy.data.collections['room']; rnd = random.Random(3); b = T.Batch(c, 'case'); w = R4.wood('dw', (1.6, .95, .6)); lw = R4.wood('lw', (3.6, 2.2, 1.3)); wh = T.flat((.60, .58, .52), .5); x0, x1, y0, y1 = -.75, .75, 1.05, 1.6
    b.box(w, x0, x1, y0, y1, .78, .84); [b.box(w, x, x + .06, y, y + .06, 0, .78) for x in (x0, x1 - .06) for y in (y0, y1 - .06)]; b.box(wh, x0 + .03, x1 - .03, y0 + .03, y1 - .03, .84, .846)
    for x in (x0, x1 - .025):
        for y in (y0, y1 - .025): b.box(w, x, x + .025, y, y + .025, .84, 1.24)
    for z in (1.22,): b.box(w, x0, x1, y0, y0 + .025, z, z + .025); b.box(w, x0, x1, y1 - .025, y1, z, z + .025); [b.box(w, x, x + .025, y0, y1, z, z + .025) for x in (x0, x1 - .025)]
    for r in range(3):
        x = -.02; y = 1.17 + r * .12; b.box(lw, -.05, .68, y - .055, y + .055, .846, .858)
        while x < .55: l = rnd.uniform(.07, .16); b.tube(T.flat(rnd.choice(((.18, .17, .16), (.27, .23, .17), (.34, .31, .25), (.06, .05, .045))), .85), (x, y, .895), (x + l, y, .895), .036, n=20); x += l + .007
    b.box(wh, .1, .32, 1.085, 1.09, .85, .90); b.box(wh, -.62, -.3, 1.085, 1.09, .85, .90)
    gl = T.NT('jar'); jar = gl.done((.9, .95, .93), .03, .6); gl.b.inputs['Transmission Weight'].default_value = 1.; gl.b.inputs['IOR'].default_value = 1.2
    for i in range(5): x = -.62 + i * .115; y = 1.24 + .1 * (i % 2); R4.lathe(c, [(.0001, .002), (.034, .002), (.034, .05 + .02 * (i % 3)), (.0001, .05 + .02 * (i % 3))], (x, y, .85), T.flat((.012, .008, .005) if i % 2 else (.10, .045, .008), .08)); R4.lathe(c, [(.0001, 0), (.038, 0), (.039, .11), (.024, .135), (.022, .17)], (x, y, .848), jar); b.tube(T.flat((.25, .17, .10), .8), (x, y, 1.0), (x, y, 1.03), .021, n=14)
    b.flush(); W = []
    for i, (x, y, r, k) in enumerate(((-.70, .42, 165, dict(kind='coat', top='dgrey', bottom='dgrey', hat='cap', old=.6)), (.74, .30, 202, dict(kind='woman', top='burg', hat='beret', hatc='grey', hair='bob01', old=.4)), (1.12, 1.55, 285, dict(kind='man', top='olive', bottom='brown', hair='short04', old=.3)), (-1.12, 1.45, 70, dict(kind='babushka', top='brown', hat='scarf', hatc='white', old=.9, weight=.4)))): p = P.person(c, f'v{i}', **k); p.arm.location = (x, y, 0); p.arm.rotation_euler.z = math.radians(r); W.append(p)
    area(c, (-2.0, -1.6, 2.5), (0, 1.3, .9), 60, (.85, .92, 1), 1.2, 1.4)
    def pose(u, t): [p.stand(turn=(8, -6, 10, 5)[i] * math.sin(t * .7 + i * 2), nod=13 + 2 * math.sin(t * .9 + i)) for i, p in enumerate(W)]; k = E(u); S.camera(sc, (0, -2.55 + 1.15 * k, 1.55), (0, 1.3, 1.02), 35, 3.7 - 1.15 * k, 2.8)
    return sc, pose, 'day'


def s4E():
    """Decades in one gesture: folders pile up while the window light swings round."""
    sc = R4.build(clips=8); c = bpy.data.collections['room']; p = R4.build.man; p.arm.location = (.06, -.14, 0); rnd = random.Random(12); N = []; F = []
    for i in range(20):
        b = T.Batch(c, f'f{i}'); col = rnd.choice(((.32, .21, .10), (.22, .07, .045), (.10, .15, .14), (.38, .30, .17), (.13, .16, .22))); j = i // 2; s = i % 2; h = .017; z = .806 + j * (h + .002); x, y = ((-.30, -.74), (.36, -.76))[s]; w = rnd.uniform(-.09, .09)
        b.box(T.flat(col, .75), x - .125, x + .125, y - .085, y + .085, z, z + h, w); b.box(T.flat((.60, .53, .39), .85), x - .117, x + .117, y - .087, y + .08, z + .003, z + h - .003, w, (x, y)); F.append(b.flush()); N.append(z + h)
    a = sheet(c, 'cut', .15, .19, 9)
    def pose(u, t):
        n = int(20 * E((u - .06) / .84)); [hide(o, i >= n) for i, q in enumerate(F) for o in q]; s = (t * 1.15) % 1; d = int(t * 1.15); k = E(s / .55); x = L(-.12, .03, k); y = L(-.52, -.66, k); z = R4.build.top + .06 * (1 - k); a.location = (x, y, z); a.rotation_euler.z = L(-.4, .1 * (-1) ** d, k)
        p.stand(nod=16, lean=24); p.reach('R', (x - .10, y + .165, z + .035), fwd=(.42, -1, -.28), curl=14, thumb=14); p.reach('L', (.25, -.44, .85), fwd=(-.3, -1, -.18), curl=10); w = 2 * math.pi * u * 2.5; R4.build.sun.energy = 7 * max(0, math.sin(w)) ; q = .5 + .5 * math.sin(w); [setattr(l, 'energy', e * (.25 + 1.3 * q)) for l, e in zip(R4.build.wins, (34, 60))]; R4.build.lamp.energy = 17 * (1.1 - .75 * q); S.camera(sc, (.05, -1.95, 1.80), (.03, -.58, .86), 60, 1.6, 5.6)
    return sc, pose, 'room'


def s6D():
    """Pale rectangles where pictures hung: loss of evidence."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = S.collection('room'); b = T.Batch(c, 'r'); w = R4.wood('dw', (1.6, .95, .6)); b.quad(T.tex('old_wood_floor', 2., (2.1, 1.25, .75), .7), (-4, -4, 0), (4, -4, 0), (4, 1.5, 0), (-4, 1.5, 0)); wl = T.plaster((.36, .33, .27), .9); b.quad(wl, (-4, 1.5, 0), (4, 1.5, 0), (4, 1.5, 3.05), (-4, 1.5, 3.05)); b.quad(T.plaster((.40, .38, .33), .6), (-4, 1.5, 3.05), (4, 1.5, 3.05), (4, -4, 3.05), (-4, -4, 3.05)); b.box(T.flat((.20, .11, .06), .6), -4, 4, 1.47, 1.5, 0, .13); nl = T.flat((.1, .1, .1), .4, .8); pale = T.plaster((.60, .57, .49), .15)
    for r in range(3):
        for i in range(7):
            x = -1.62 + i * .50; z = 1.18 + r * .56
            if (i * 3 + r * 5) % 8: b.quad(pale, (x, 1.498, z), (x + .35, 1.498, z), (x + .35, 1.498, z + .43), (x, 1.498, z + .43))
            b.tube(nl, (x + .175, 1.5, z + .47), (x + .175, 1.475, z + .475), .0035, n=6)
    b.T = S.Z(-.95, .75, -38); b.box(w, -.21, .21, -.2, .2, .43, .46); [b.box(w, x, x + .035, y, y + .035, 0, .43) for x in (-.2, .165) for y in (-.19, .155)]; [b.box(w, x, x + .035, .165, .2, .43, .93) for x in (-.2, .165)]; [b.box(w, -.2, .2, .17, .195, z, z + .07) for z in (.62, .84)]; b.flush()
    world(sc, (.25, .38, .7), .12); g = area(c, (-2.6, -1.8, 2.3), (.4, 1.5, 1.6), 48, (1, .62, .36), .5, 1.1, .8); area(c, (2.5, -2.5, 2.6), (0, 1.5, 1), 26, (.5, .68, 1), 1.5, 1.5)
    def pose(u, t): g.data.energy = 30 * (1 - .55 * u); g.location.y = -1.8 + .25 * u; S.camera(sc, (.15, -3.5, 1.5), (.05, 1.5, 1.52), 35, 5, 5.6)
    return sc, pose, 'room'


# ---------------------------------------------------------------- the reported "time ribbon"
def ribbon_tex(path, W=9000, H=600):
    """Hand-drawn look, generic era silhouettes: stones, columns, towers, sails, steam, derricks, housing block, then nothing."""
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    import numpy as np
    r = random.Random(5); im = Image.new('RGB', (W, H), (206, 186, 148)); d = ImageDraw.Draw(im); ink = (52, 40, 32)
    def ln(p, w=4, col=ink):
        for _ in range(2): d.line([(x + r.uniform(-2, 2), y + r.uniform(-2, 2)) for x, y in p], col, w, 'curve')
    def poly(p, col):
        q = [(x + r.uniform(-3, 3), y + r.uniform(-3, 3)) for x, y in p]; d.polygon(q, col); m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(q, 255); x0, x1 = min(x for x, _ in p), max(x for x, _ in p); y0, y1 = min(y for _, y in p), max(y for _, y in p); h = Image.new('L', (W, H)); e = ImageDraw.Draw(h); x = x0 + (x1 - x0) * .45
        while x < x1 + (y1 - y0) * .4: e.line([(x, y0), (x - (y1 - y0) * .4 + r.uniform(-4, 4), y1)], 150, 2); x += r.uniform(6, 11)
        im.paste(ink, (0, 0), ImageChops.multiply(m, h)); ln(p + p[:1])
    g = 455
    bands = [(0, 1100, (170, 120, 80)), (1100, 2300, (196, 158, 96)), (2300, 3500, (150, 130, 110)), (3500, 4600, (150, 165, 160)), (4600, 5700, (140, 120, 112)), (5700, 6700, (176, 128, 98))]
    for a, z, col in bands:
        for i in range(420): x = r.uniform(a, z); y = r.uniform(70, 530); l = r.uniform(40, 160); f = .13; q = im.getpixel((int(x), int(y))); d.line([(x, y), (x + l, y + r.uniform(-9, 9))], tuple(int(q[k] * (1 - f) + col[k] * f) for k in range(3)), r.randint(12, 34))
    ln([(x, g + 6 * math.sin(x / 90)) for x in range(60, 6900, 60)], 5)
    for x, h in ((180, 190), (300, 235), (430, 180), (610, 215), (730, 220)): poly([(x, g), (x + 12, g - h), (x + 62, g - h - 8), (x + 72, g)], (150, 128, 104))
    poly([(175, g - 232), (500, g - 240), (505, g - 200), (178, g - 196)], (138, 116, 94)); poly([(600, g - 222), (815, g - 226), (815, g - 262), (598, g - 256)], (138, 116, 94)); [d.ellipse((900 + k * 52, 170 + (k % 2) * 40, 928 + k * 52, 208 + (k % 2) * 40), (140, 78, 50)) for k in range(4)]
    for i in range(6): x = 1230 + i * 92; poly([(x, g), (x, g - 230), (x + 34, g - 230), (x + 34, g)], (214, 196, 156)); ln([(x + 17, g - 5), (x + 17, g - 225)], 2)
    poly([(1205, g - 235), (1750, g - 235), (1478, g - 335)], (196, 160, 104)); poly([(1880, g), (2060, g - 250), (2240, g)], (190, 150, 92)); ln([(2060, g - 250), (2100, g)], 3)
    for x, w, h in ((2380, 90, 270), (2540, 170, 170), (2780, 90, 300)): poly([(x, g), (x, g - h), (x + w, g - h), (x + w, g)], (158, 142, 124)); [poly([(x + k, g - h), (x + k, g - h - 24), (x + k + 18, g - h - 24), (x + k + 18, g - h)], (158, 142, 124)) for k in range(0, w - 10, 36)]
    poly([(2980, g), (2980, g - 180), (3040, g - 330), (3100, g - 180), (3100, g)], (168, 140, 112)); poly([(3140, g), (3140, g - 120), (3300, g - 200), (3420, g - 120), (3420, g)], (168, 140, 112))
    poly([(3640, g - 60), (4060, g - 60), (3990, g), (3700, g)], (128, 92, 64)); [ln([(x, g - 60), (x, g - 330)], 6) for x in (3740, 3850, 3960)]; [poly([(x - 44, g - 300 + k * 78), (x + 50, g - 300 + k * 78), (x + 62, g - 236 + k * 78), (x - 40, g - 236 + k * 78)], (216, 204, 176)) for x in (3740, 3850, 3960) for k in range(3)]; ln([(4130 + k * 40, g - 190 + 20 * math.sin(k)) for k in range(10)], 3)
    poly([(4700, g - 40), (4700, g - 190), (4800, g - 190), (4800, g - 130), (5060, g - 130), (5060, g - 40)], (96, 88, 84)); poly([(5000, g - 130), (4990, g - 220), (5042, g - 220), (5036, g - 130)], (96, 88, 84)); [d.ellipse((x - 34, g - 68, x + 34, g), (178, 160, 130), ink, 6) for x in (4750, 4850, 4940, 5030)]
    for k in range(9): q = 30 + k * 9; x = 5020 - k * 62; y = g - 245 - k * 17; d.ellipse((x - q, y - q * .7, x + q, y + q * .7), (176 + k * 3, 164 + k * 2, 140), None)
    for i in range(3): x = 5240 + i * 130; poly([(x, g), (x + 10, g - 270), (x + 40, g - 270), (x + 50, g)], (140, 84, 62))
    poly([(5760, g), (5830, g - 330), (5850, g - 330), (5920, g)], (206, 186, 148)); [ln([(5760 + k * 14, g - k * 66), (5920 - (k + 1) * 14, g - (k + 1) * 66)], 3) for k in range(5)]; [ln([(5920 - k * 14, g - k * 66), (5760 + (k + 1) * 14, g - (k + 1) * 66)], 3) for k in range(5)]
    poly([(6060, g), (6060, g - 250), (6560, g - 250), (6560, g)], (186, 176, 156)); [d.rectangle((6085 + i * 48, g - 235 + j * 48, 6111 + i * 48, g - 207 + j * 48), (92, 96, 96)) for i in range(10) for j in range(5)]
    for k in range(5): ln([(6700 + k * 70, g + 3), (6742 + k * 70, g + 3)], 4 - k * 3 // 4, tuple(52 + k * 26 for _ in range(3)))
    d.line([(0, 34), (6880, 34)], ink, 3); d.line([(0, 566), (6880, 566)], ink, 3); im = im.filter(ImageFilter.GaussianBlur(1.1)); A = np.asarray(im).astype('f4'); n = np.random.default_rng(1); low = np.asarray(Image.fromarray((n.random((14, 200)) * 255).astype('u1')).resize((W, H), 3)).astype('f4') / 255; A *= (.86 + .2 * low + n.normal(0, .02, (H, W)))[..., None]; Image.fromarray(A.clip(0, 255).astype('u1')).save(path)


def ribbon():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = S.collection('rib'); b = T.Batch(c, 'r'); b.quad(T.tex('old_wood_floor', 1.6, (.75, .46, .30), .55), (-3, -4, 0), (16, -4, 0), (16, 4, 0), (-3, 4, 0)); f = os.path.abspath('renders/tmp/ribbon_v1.png'); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): q = f'{f}.{os.getpid()}.png'; ribbon_tex(q); os.replace(q, f)      # atomic: parallel shots share it
    t = T.NT('ribbon'); i = t.n('ShaderNodeTexImage'); i.image = bpy.data.images.load(f); m = t.done(i.outputs[0], .85, .2); t.bump(t.noise(260, 6, .3, .7), .16, .001); LN, W = 12., .8; V, Fc, U = [], [], []; n = 420
    # flat strip, then a loose roll at the far end and a tight curl at the near end
    pts = [(x * LN / n, .004 + .010 * max(0, math.sin(x * .11)) ** 3, x / n) for x in range(n + 1)]
    for k in range(1, 260): a = k * .12; rr = .105 - k * .00022; pts.append((LN + rr * math.sin(a), .004 + .105 - rr * math.cos(a), 1.))
    for k in range(1, 120): a = k * .11; rr = .07 - k * .00028; pts.insert(0, (-rr * math.sin(a), .004 + .07 - rr * math.cos(a), 0.0))
    for x, z, u in pts: V += [(x, -W / 2, z), (x, W / 2, z)]; U += [(u, 0), (u, 1)]
    Fc = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(pts) - 1)]; me = bpy.data.meshes.new('rb'); me.from_pydata(V, [], Fc); uv = me.uv_layers.new(); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); c.objects.link(bpy.data.objects.new('rb', me))
    br = T.flat((.62, .36, .09), .24, 1.); [R4.lathe(c, [(.0001, 0), (.022, 0), (.024, .006), (.018, .012), (.018, .028), (.008, .034), (.007, .042), (.012, .05), (.0001, .056)], (x, y, .006), br) for x in (1.45, 4.35, 7.1, 10.2) for y in (-.33, .33)]; b.flush(); b.quad(T.flat((.05, .05, .055), .9), (-3, 3.5, 0), (16, 3.5, 0), (16, 3.5, 3), (-3, 3.5, 3)); b.quad(T.flat((.05, .05, .055), .9), (14, -4, 0), (14, 4, 0), (14, 4, 3), (14, -4, 3)); b.flush(); world(sc, (.3, .42, .7), .03); return sc, c


def s6A():
    sc, c = ribbon(); area(c, (-.7, -.9, .55), (.0, -.1, .08), 9, (1, .66, .36), .12, .12); area(c, (.9, 1.2, .7), (0, 0, 0), 6, (.5, .68, 1), .5, .5)
    def pose(u, t): k = E(u); S.camera(sc, (.62 + .16 * k, -.98 + .1 * k, .46), (.10 + .20 * k, -.10, .045), 70, 1.03, 8)
    return sc, pose, 'lamp'


def s6B():
    sc, c = ribbon(); g = area(c, (0, 0, 1.6), (0, 0, 0), 13, (1, .68, .38), .22, .22, 1.7)
    def pose(u, t): x = L(.9, 6.0, E(u) * .5 + u * .5); g.location = (x + .35, -.25, 1.5); S.camera(sc, (x - .45, -1.5, 1.45), (x + .05, .03, 0), 40, 2.1, 5.6)
    return sc, pose, 'lamp'


def s6C():
    sc, c = ribbon(); g = area(c, (0, 0, 1.6), (0, 0, 0), 12, (1, .68, .38), .22, .22, 1.6)
    def pose(u, t): k = 1 - (1 - min(1, u)) ** 2.2; x = L(7.1, 8.6, k); g.location = (x + .5, -.1, 1.45); g.data.energy = 12 * (1 - .8 * E((u - .55) / .45)); S.camera(sc, (x - 1.0, -.75, .62), (x + .75, .06, .02), 40, 1.6, 4)
    return sc, pose, 'lamp'


SHOTS = {'2B': s2B, '2C': s2C, '4D': s4D, '4E': s4E, '6A': s6A, '6B': s6B, '6C': s6C, '6D': s6D, '7A': s7A}
