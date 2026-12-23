"""The reported story (3A-3D, attributed claim: abstract light, no invented hardware) and the Soviet past (4A 4B 4C)."""
import bpy, math, os, random
from mathutils import Matrix, Vector
import s05_street as S, s04_museum as R4, people as P, town as T
from shots_a import E, L, area, world, hide


def fresh(n): bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene, S.collection(n)


def puff(n, col, k):
    """Smoke lobe: opaque in the middle, gone at the rim."""
    t = T.NT(n); t.done(col, 1.); w = t.n('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; t.ln(t.ma('MULTIPLY', t.ma('POWER', t.ma('SUBTRACT', 1., w.outputs['Facing']), 2.2), k), t.b.inputs['Alpha']); return t.m


def emit(n, col, k):
    m = bpy.data.materials.new(n); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (0, 0, 0, 1); q.inputs['Emission Color'].default_value = (*col, 1); q.inputs['Emission Strength'].default_value = k; return m


def kid(c, n, kind, top, **k):
    p = P.person(c, n, kind=kind, weight=-.5, top=top, bottom=top, shirt=top, **k)
    for o in list(p.arm.children):
        if 'satchel' in o.name or 'bow' in o.name: bpy.data.objects.remove(o)
    return p


def s3A():
    sc, c = fresh('fut'); b = T.Batch(c, 'f'); fl = T.flat((.55, .60, .63), .16); b.quad(fl, (-30, -10, 0), (30, -10, 0), (30, 90, 0), (-30, 90, 0)); rnd = random.Random(3); tw = [T.flat(q, .5) for q in ((.42, .50, .55), (.52, .58, .61))]
    for i in range(26):
        x = rnd.choice((-1, 1)) * rnd.uniform(3, 22); y = rnd.uniform(26, 70); r = rnd.uniform(.7, 2.0); h = rnd.uniform(9, 34); b.tube(tw[i % 2], (x, y, 0), (x, y, h), r, r * .55, 28)
    b.flush(); B = []
    for i in range(12): q = T.Batch(c, f'bar{i}'); q.box(emit(f'b{i}', (.72, .93, 1), 5), -.05, .05, -.05, .05, 0, 7); B.append(q.flush()[0])
    world(sc, (.80, .93, 1), 1.5); area(c, (0, 18, 9), (0, 5, 0), 900, (.85, .96, 1), 10, 8); a = kid(c, 'a', 'boy', 'white', hair='short04'); g = kid(c, 'g', 'girl', 'white', hair='bob02')
    def pose(u, t):
        for p, x, ph in ((a, .27, 0), (g, -.27, .5)): p.walk(ph + t / .95, .8); p.arm.location = (x, 2.2 + p.stride() * t / .95, 0); p.arm.rotation_euler.z = math.pi
        y = a.arm.location.y; bpy.context.view_layer.update(); a.reach('L', (.0, y + .03, .60), fwd=(-.2, .1, -1), palm=(-1, 0, 0), curl=26); g.reach('R', (-.02, y + .03, .61), fwd=(.2, .1, -1), palm=(1, 0, 0), curl=26)
        for i, o in enumerate(B): o.location = ((-1) ** i * (2.3 + .15 * (i % 3)), (i * 4.2 - 5.5 * t) % 46 - 2, 0)
        S.camera(sc, (.05, -1.6 + 2.2 * u, 1.05), (0, 9, 1.35), 35, 3.9, 2.8)
    return sc, pose, 'glow'


def pair(c): return kid(c, 'a', 'boy', 'grey', hair='short04'), kid(c, 'g', 'girl', 'beige', hair='bob02')


def s3B():
    sc, c = fresh('mach'); b = T.Batch(c, 'm'); dk = T.flat((.045, .05, .055), .35, .3); b.quad(dk, (-3, .9, 0), (3, .9, 0), (3, .9, 3), (-3, .9, 3)); [b.box(T.flat((.10, .11, .12), .3, .6), x, x + .05, .84, .9, 0, 3) for x in (-1.1, -.55, 0, .55, 1.1)]; b.quad(dk, (-3, -3, 0), (3, -3, 0), (3, .9, 0), (-3, .9, 0)); b.flush(); a, g = pair(c); world(sc, (.4, .6, .8), .05); LT = [area(c, (0, -1.2, 1.6), (0, 0, .8), 14, (.72, .92, 1), .1, 1.2) for _ in range(3)]
    def pose(u, t):
        sh = .004 * math.sin(t * 31) * E((t - 2.4) / 1.2); k = E(t / 1.7); m = (0 + sh, -.20, .74 + sh)
        for p, x, r in ((a, .34, 8), (g, -.34, -8)): p.arm.location = (x, 0, 0); p.arm.rotation_euler.z = math.radians(r); p.stand(nod=8, turn=-r * 2)
        a.reach('R', (m[0] + .062 + .11 * (1 - k), m[1] - .005, m[2] + .045 + .02 * (1 - k)), fwd=(-.9, -.1, -.28), palm=(-.2, .25, -1), curl=8 + 24 * k, thumb=24); g.reach('L', (m[0] - .062 - .11 * (1 - k), m[1] + .005, m[2] - .018 - .02 * (1 - k)), fwd=(.95, -.1, .02), palm=(-.1, .15, 1), curl=8 + 20 * k, thumb=24)
        for i, l in enumerate(LT): q = ((t * 1.1 + i / 3) % 1); l.location = (-1.9 + 3.8 * q, -1.1, 1.5); l.rotation_euler = (Vector(l.location) - Vector((0, -.1, .75))).to_track_quat('Z', 'Y').to_euler(); l.data.energy = 44 * math.sin(math.pi * q) ** 2
        S.camera(sc, (.03 * math.sin(t * 1.3), -1.55 + .15 * u, .92 + .01 * math.sin(t * 2.1)), (sh * 2, -.12, .77), 62, 1.36 - .15 * u, 2.8)
    return sc, pose, 'glow'


def s3C():
    sc, c = fresh('sep'); a, g = pair(c); em = emit('tear', (.80, .95, 1), 0); b = T.Batch(c, 't'); b.quad(em, (-6, 3.2, -2), (6, 3.2, -2), (6, 3.2, 5), (-6, 3.2, 5)); b.flush(); q = T.Batch(c, 'sl'); sm = emit('slit', (.9, .97, 1), 30); q.quad(sm, (-.5, 2.2, -1), (.5, 2.2, -1), (.5, 2.2, 4), (-.5, 2.2, 4)); sl = q.flush()[0]; fl = T.Batch(c, 'fl'); fl.quad(T.flat((.06, .07, .08), .15), (-6, -4, 0), (6, -4, 0), (6, 3.2, 0), (-6, 3.2, 0)); fl.flush()
    world(sc, (.5, .75, 1), .06); k1 = area(c, (0, 1.6, 1.5), (0, 0, .8), 30, (.8, .95, 1), .6, 2); k2 = area(c, (-1.5, -2.2, 1.7), (0, 0, .8), 9, (.7, .85, 1), 1, 1); st = em.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; rnd = random.Random(8); PT = []; pm = emit('pt', (.9, .97, 1), 9)
    for i in range(130): z = T.Batch(c, f'p{i}'); s = rnd.uniform(.001, .0028); z.box(pm, -s * 2, s * 2, -s, s, -s, s); PT.append((z.flush()[0], rnd.uniform(-.8, .8), rnd.uniform(-1, 1.4), rnd.uniform(.1, 1.7), rnd.uniform(.4, 1.8)))
    def pose(u, t):
        k = E((t - .7) / 2.4); d = .34 + .42 * k ** 1.4; dy = 1.2 * k ** 2
        for p, sg, y in ((a, 1, 0), (g, -1, dy)): p.arm.location = (sg * d, y, 0); p.arm.rotation_euler.z = math.radians(-90 * sg); p.stand(nod=-2, lean=4 + 7 * k)
        gap = .03 + .50 * k ** 1.3; a.reach('R', (gap * .5 + .10, -.05, .83), fwd=(-1, 0, .05), palm=(0, .1, -1), curl=18 - 13 * k); a.reach('L', (d + .02, .24, .72), fwd=(-.6, 0, -.8), palm=(-1, 0, 0), curl=10); g.reach('L', (-gap * .5 - .10, dy - .02, .80), fwd=(1, 0, .05), palm=(0, 0, 1), curl=18 - 13 * k); g.reach('R', (-d - .02, dy + .24, .70), fwd=(.6, 0, -.8), palm=(1, 0, 0), curl=10)
        sl.scale.x = .03 + 1.0 * k ** 2; w = E((t - 3.2) / 1.2); st.default_value = .25 * k + 14 * w ** 2; k1.data.energy = 30 + 90 * k + 500 * w; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .06 + 1.6 * w
        for o, x, y, z, v in PT: o.location = (x + math.copysign(v * k * 1.6, x), y, z + .1 * math.sin(t * v)); o.scale.x = 1 + 6 * k * (1 - k) * v
        S.camera(sc, (0, -3.6 - .7 * k, .98), (0, .5, .92), 44, 3.6 + .7 * k, 2.8)
    return sc, pose, 'glow'


def s3D():
    """A boy on an empty winter road; the village is far away. No date is given, sources disagree."""
    sc, c = fresh('snow'); rnd = random.Random(5); t_ = T.NT('snow'); f = t_.noise(.22, 6, .3, .75); sm = t_.done(t_.mix(f, (.62, .66, .72), (.80, .83, .87)), .75); t_.bump(t_.noise(2.4, 8, .2, .8), .5, .06); rt = T.NT('rut'); rm = rt.done(rt.mix(rt.noise(3, 8, .42, .6, st=(1, .12, 1)), (.60, .63, .68), (.16, .13, .11)), .8); V, Fc = [], []; n = 90
    for j in range(n + 1):
        for i in range(n + 1): x = (i / n - .5) * 220; y = -20 + 260 * (j / n) ** 1.6; V.append((x, y, .5 * math.sin(x * .045 + 1) * math.sin(y * .03) * min(1, abs(x) / 9) + .22 * math.sin(x * .19) * math.cos(y * .13) * min(1, abs(x) / 6)))
    Fc = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; me = bpy.data.meshes.new('sn'); me.from_pydata(V, [], Fc); me.materials.append(sm); me.polygons.foreach_set('use_smooth', [True] * len(Fc)); c.objects.link(bpy.data.objects.new('sn', me)); b = T.Batch(c, 'r')
    for sg in (-1, 1): b.quad(rm, (sg * .75 - .2, -10, .035), (sg * .75 + .2, -10, .035), (sg * .75 + .2, 170, .10), (sg * .75 - .2, 170, .10))
    lg = T.tex('worn_planks', 1.4, (.50, .42, .36)); ws = T.flat((.80, .83, .87), .8); lit = emit('win', (1, .55, .2), 3.); SM = []
    for i in range(9):
        x = -30 + i * 7.4 + rnd.uniform(-1.5, 1.5); y = 118 + rnd.uniform(-12, 16); z = -.1; b.T = S.Z(x, y, rnd.uniform(-25, 25), z); b.box(lg, 0, 5.4, 0, 4.4, 0, 2.5); b.quad(ws, (-.4, -.5, 2.4), (5.8, -.5, 2.4), (5.8, 2.2, 4.6), (-.4, 2.2, 4.6)); b.quad(ws, (-.4, 4.9, 2.4), (-.4, 2.2, 4.6), (5.8, 2.2, 4.6), (5.8, 4.9, 2.4)); [b.quad(lg, (q, 0, 2.5), (q, 4.4, 2.5), (q, 2.2, 4.5)) for q in (0, 5.4)]; b.box(T.brick((.33, .13, .07)), 2.4, 2.9, 1.9, 2.5, 4.2, 5.3); [b.quad(lit if rnd.random() < .5 else T.flat((.03, .035, .04), .3), (q, -.03, 1.0), (q + .7, -.03, 1.0), (q + .7, -.03, 1.9), (q, -.03, 1.9)) for q in (.8, 3.2)]
        if i % 2 == 0: SM.append(b.T @ Vector((2.65, 2.2, 5.3)))
    b.T = Matrix.Identity(4); po = T.tex('worn_planks', 1.2, (.5, .45, .4))
    for i in range(7): y = 14 + i * 19; b.tube(po, (4.6, y, 0), (4.7, y, 6.4), .1, .07, 10); b.box(po, 4.1, 5.3, y - .06, y + .02, 5.9, 6.0)
    b.flush(); T.wires(c, [Vector((q, 14 + i * 19, 6.05)) for i in range(6) for q in (4.2, 5.2)], [Vector((q, 33 + i * 19, 6.05)) for i in range(6) for q in (4.2, 5.2)]); T.scatter_grass(c, [(-9, -1.6, -3, 26), (1.6, 9, -3, 26)], 420); smk = puff('smk', (.62, .64, .68), .2)
    PF = [[R4.lathe(c, [(.0001, -.5), (.35, -.35), (.5, 0), (.35, .35), (.0001, .5)], p, smk, 14) for _ in range(12)] for p in SM]; fl = T.flat((.85, .87, .9), .7); SN = []
    for i in range(420): q = T.Batch(c, f's{i}'); s = rnd.uniform(.004, .010); q.quad(fl, (-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)); SN.append((q.flush()[0], rnd.uniform(-5, 5), rnd.uniform(-1, 16), rnd.uniform(0, 6), rnd.uniform(.5, .9), rnd.uniform(0, 6)))
    p = kid(c, 'boy', 'boy', 'white', hair='short04'); world(sc, (.50, .58, .72), .62); s = bpy.data.lights.new('sun', 'SUN'); s.energy = .35; s.angle = .8; s.color = (.9, .93, 1); o = bpy.data.objects.new('sun', s); o.rotation_euler = (.7, .5, 0); c.objects.link(o)
    def pose(u, t):
        p.stand(nod=-2 + 6 * E((t - 2.4) / 1.2), turn=26 * math.sin(t * .9), lean=5 + .8 * math.sin(t * 7)); p.arm.location = (.05, 9.5, .04); p.arm.rotation_euler.z = math.radians(168)
        for k, base in enumerate(SM):
            for i, q in enumerate(PF[k]): w = (i / 12 + t * .035) % 1; q.location = base + Vector((5.5 * w ** 1.3, 0, 8 * w)); q.scale = (.5 + 3.4 * w,) * 3
        for q, x, y, z, v, ph in SN: q.location = (x + .3 * math.sin(t + ph) + .3 * t, y, (z - v * t) % 6)
        S.camera(sc, (-.35, 3.6 - 2.4 * E(u) * .9 - .3 * u, 1.75), (.1, 40, 3.2), 26, 6.5, 5.6)
    return sc, pose, 'flat'


def s4A():
    """A 1930s public reading room."""
    sc, c = fresh('lib'); b = T.Batch(c, 'l'); w = R4.wood('dw', (1.6, .95, .6)); rnd = random.Random(2); wl = T.plaster((.48, .46, .38), .5); b.quad(T.tex('old_wood_floor', 2., (2.1, 1.25, .75), .7), (-3, -3, 0), (5, -3, 0), (5, 12, 0), (-3, 12, 0)); b.quad(wl, (-3, 12, 4), (5, 12, 4), (5, -3, 4), (-3, -3, 4)); b.quad(wl, (-3, -3, 0), (-3, 12, 0), (-3, 12, 4), (-3, -3, 4)); b.T = Matrix.Translation((-3, 9.5, 0)); hs = [(q, q + 1.25, .9, 3.4) for q in (.7, 3.2, 5.7)]; T.wall(b, wl, 8, 0, 4, hs, None, .3); wf = T.flat((.60, .58, .52), .45)
    for h in hs: [b.box(wf, x, x + .06, .12, .18, .9, 3.4) for x in (h[0], h[0] + .6, h[1] - .06)]; [b.box(wf, h[0], h[1], .12, .18, z, z + .06) for z in (.9, 2.6, 3.34)]
    b.T = Matrix.Identity(4); BC = ((.20, .055, .035), (.09, .13, .12), (.28, .19, .10), (.06, .08, .14), (.35, .27, .16), (.13, .09, .06), (.24, .05, .06))
    def case(x, y0, y1, face):                        # double shelf running along y
        for z in (.08, .48, .88, 1.28, 1.68, 2.08, 2.44): b.box(w, x - .16, x + .16, y0, y1, z, z + .03)
        y = y0
        while y < y1 + .01: b.box(w, x - .17, x + .17, y - .02, y + .02, 0, 2.5); y += 1.0
        for z in (.11, .51, .91, 1.31, 1.71, 2.11):
            y = y0 + .03
            while y < y1 - .06:
                if y % 1.0 < .03 or y % 1. > .96 or rnd.random() < .05: y += .04; continue
                t = rnd.uniform(.018, .05); h = rnd.uniform(.20, .32); d = rnd.uniform(.0, .03); b.box(T.flat(rnd.choice(BC), .7), min(x + face * .02, x + face * (.15 - d)), max(x + face * .02, x + face * (.15 - d)), y, y + t, z, z + h); y += t + .002
    case(-1.0, 0, 7, 1); case(1.9, 0, 7, -1); gr = emit('gs', (.03, .45, .16), .5); gr.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.015, .17, .075, 1); br = T.flat((.62, .36, .09), .24, 1.)
    for x, y in ((.45, 7.9),): b.box(w, x - 1.1, x + 1.1, y - .45, y + .45, .72, .77); [b.box(w, x + q, x + q + .07, y + r, y + r + .07, 0, .72) for q in (-1.05, .98) for r in (-.4, .33)]
    for x in (-.15, 1.0): R4.lathe(c, [(.0001, 0), (.09, 0), (.09, .012), (.012, .04), (.012, .34), (.0001, .34)], (x, 7.9, .77), br); R4.lathe(c, [(.035, .10), (.09, .085), (.15, .035), (.165, 0), (.160, 0), (.145, .032), (.088, .078), (.035, .09)], (x, 7.9, 1.06), gr); l = bpy.data.lights.new('p', 'POINT'); l.energy = 9; l.color = (1, .7, .4); l.shadow_soft_size = .04; o = bpy.data.objects.new('p', l); o.location = (x, 7.9, 1.09); c.objects.link(o)
    bk = T.Batch(c, 'bk'); bk.box(T.flat((.20, .055, .035), .6), -.02, .02, -.08, .08, -.12, .12); e = bpy.data.objects.new('bk', None); c.objects.link(e); [setattr(o, 'parent', e) for o in bk.flush()]; b.flush()
    m = P.person(c, 'y', kind='man', top='brown', bottom='dgrey', hair='short02', old=0); q = P.person(c, 'rd', kind='man', top='grey', bottom='dgrey', hair='short04', old=.5); q.arm.location = (.4, 8.45, -.36); q.sit(nod=22, lean=10); world(sc, (.6, .72, .95), .30); [area(c, (h[0] - 3 + .62, 9.75, 2.4), (h[0] - 3 + .62, 5, .6), 95, (1, .88, .68), 1.2, 2.2, 1.6) for h in hs]; area(c, (.4, -1.5, 3.3), (-.3, 3.4, 1.2), 130, (.85, .9, 1), 1.5, 1.5)
    def pose(u, t):
        k = E((t - .4) / 1.7); m.arm.location = (-.28, 3.5, 0); m.arm.rotation_euler.z = math.radians(-78); m.stand(nod=-6 * k, turn=-6, lean=2); h = L((-.50, 3.36, 1.22), (-.74, 3.40, 1.62), k); m.reach('R', h, fwd=(-1, .1, .15), palm=(0, 1, 0), curl=20, thumb=16); m.reach('L', (-.42, 3.62, 1.10), fwd=(-.7, -.6, .1), palm=(0, 0, 1), curl=20); e.location = (h[0] - .16, h[1] + .05, h[2] + .03); q.sit(nod=22 + 3 * math.sin(t), lean=10); S.camera(sc, (.80 - .1 * E(u), .1 + 1.0 * u, 1.5), (-.62, 6, 1.42), 38, 3.35 - .9 * u, 2.8)
    return sc, pose, 'day'


def s4B():
    """1941-45: a greatcoat, a kitbag, a blacked-out platform. No combat."""
    sc, c = fresh('war'); b = T.Batch(c, 'w'); w = T.tex('worn_planks', 1.3, (.62, .52, .44)); gn = T.flat((.035, .05, .04), .5); rnd = random.Random(1); b.quad(T.tex('worn_planks', 2.2, (.40, .36, .33)), (-8, -4, 0), (8, -4, 0), (8, 1.7, 0), (-8, 1.7, 0)); b.box(gn, -9, 9, 3.0, 3.2, .4, 3.4); [b.box(T.flat((.02, .028, .024), .5), x, x + .03, 2.98, 3.0, .4, 3.4) for x in [q * .22 - 9 for q in range(82)]]
    for x in (-3.4, -1.2, 1.0, 3.2): b.box(T.flat((.05, .06, .05), .5), x - .5, x + .5, 2.96, 3.0, 1.7, 2.6); b.box(T.flat((.006, .006, .008), .15), x - .43, x + .43, 2.95, 2.97, 1.77, 2.53)
    for z in (.42, .43): [b.box(w, -1.3, 1.3, .0 + k * .14, .12 + k * .14, .42, .455) for k in range(3)]
    [b.box(w, -1.3, 1.3, .44, .47, .62 + k * .16, .74 + k * .16) for k in range(2)]; [b.box(T.flat((.03, .03, .03), .5, .6), x, x + .06, .0, .45, 0, .42) for x in (-1.1, 1.05)]; b.flush(); can = T.tex('concrete_wall_006', .5, (.62, .56, .34)); bag = R4.lathe(c, [(.0001, 0), (.12, .0), (.150, .03), (.146, .10), (.156, .17), (.148, .26), (.150, .36), (.10, .43), (.028, .455), (.026, .47), (.07, .51), (.03, .525), (.0001, .52)], (.46, .18, .455), T.flat((.17, .15, .085), .95), 11, (.05, .10, .3)); tb = T.Batch(c, 'st'); tb.tube(T.flat((.12, .08, .05), .7), (.415, .165, .905), (.44, .172, .926), .034, n=16); [tb.tube(T.flat((.12, .08, .05), .7), (.40 + q, .03, .47), (.42 + q * .4, .06, .86), .011) for q in (-.03, .13)]; tb.flush()
    p = P.person(c, 'sol', kind='coat', top='olive', bottom='olive', hat='cap', hatc='olive', muf='olive', hair='short01', old=.1); hip = p.arm.data.bones['upperleg01.L'].head_local.z; p.arm.location = (-.08, .22, .56 - hip); world(sc, (.12, .18, .32), .22); l = bpy.data.lights.new('lamp', 'SPOT'); l.energy = 260; l.color = (1, .62, .30); l.spot_size = 1.5; l.spot_blend = .7; l.shadow_soft_size = .05; o = bpy.data.objects.new('lamp', l); o.location = (.55, -.5, 2.9); o.rotation_euler = Vector((.25, -.2, 1)).to_track_quat('Z', 'Y').to_euler(); c.objects.link(o); area(c, (-2.6, 1.6, 2), (0, .2, .9), 30, (.45, .62, 1), .8, 1.6)
    sm = puff('steam', (.7, .72, .76), .11); PF = [R4.lathe(c, [(.0001, -.5), (.35, -.35), (.5, 0), (.35, .35), (.0001, .5)], (0, 0, 0), sm, 14) for _ in range(46)]; R = [(rnd.uniform(-3, 2), rnd.uniform(1.0, 2.6), rnd.uniform(.1, .9), rnd.uniform(.5, 1.3), rnd.uniform(0, 1)) for _ in PF]
    def pose(u, t):
        p.sit(nod=20 + 3 * math.sin(t * .8), lean=16 + .8 * math.sin(t * 1.6)); p.reach('R', (-.17, -.22, .80), fwd=(.55, -1, -.35), curl=24); p.reach('L', (.02, -.25, .84), fwd=(-.75, -.8, -.3), curl=24)
        for q, (x, y, z, s, ph) in zip(PF, R): w = (ph + t * .16) % 1; q.location = (x + 1.6 * w, y, z + 1.7 * w); q.scale = (s * (.4 + 1.6 * w),) * 3; q.hide_render = w > .93
        S.camera(sc, (.55, -2.35, 1.0), (.10, .3, .90), 44, 2.4, 2.8)
    return sc, pose, 'lamp'


def s4C():
    """Matrosova Street going up in the mid-1950s (documented), oil derrick beyond."""
    sc, c = fresh('oil'); b = T.Batch(c, 'o'); rnd = random.Random(4); b.quad(T.tex('dirt', 3.5, (1.0, .98, .95)), (-9, -12, 0), (9, -12, 0), (9, 140, 0), (-9, 140, 0)); b.quad(T.verge(), (-160, -20, -.03), (160, -20, -.03), (160, 320, -.03), (-160, 320, -.03)); wd = T.tex('worn_planks', 1.2, (.95, .78, .58)); br = T.brick((.36, .14, .07))
    T.house2(c, 'a', S.Z(-9.5, 34, 90), W=22, wallc=(.66, .46, .20), seed=5, porch=3).flush(); T.house2(c, 'a2', S.Z(-9.5, 62, 90), W=22, wallc=(.55, .52, .44), seed=6).flush(); T.house2(c, 'd2', S.Z(9.5, 72, -90), W=20, wallc=(.64, .42, .28), seed=8).flush()
    b.T = S.Z(9.5, 42, -90); LN = 22; hs = [(1.6 + i * 2.7 - .57, 1.6 + i * 2.7 + .57, 1.5 + f * 3.3, 3.2 + f * 3.3) for i in range(8) for f in range(2)]; T.wall(b, br, LN, 0, 5.0, [h for h in hs if h[3] < 4], None, .3); top = 5.0
    for i in range(22): h = 5.0 + 1.8 * (.5 + .5 * math.sin(i * .5 + 1)) * (1 - i / 30); b.box(br, i, i + 1, 0, .38, 5.0, max(5.1, round(h / .16) * .16)) if not any(a < i + .5 < d for a, d, e, f in hs if e > 4) else None
    for i in range(9):                                # timber scaffold, two lifts
        x = i * 2.7 + .1; [b.tube(wd, (x, y, 0), (x + rnd.uniform(-.05, .05), y, 7.4), .055, n=8) for y in (-.35, -1.6)]; [b.tube(wd, (x, -.2, z), (x, -1.8, z), .045, n=8) for z in (2.6, 5.0)]
        if i < 8: b.tube(wd, (x, -1.62, .3), (x + 2.7, -1.62, 2.6), .035, n=8)
    for z in (2.65, 5.05): [b.box(wd, -.2, 22, -1.6 + k * .28, -1.36 + k * .28, z, z + .04) for k in range(4)]; b.tube(wd, (-.2, -1.65, z + 1.0), (22, -1.65, z + 1.0), .035, n=8)
    b.T = Matrix.Identity(4)
    for j in range(7):                                # brick stack in the foreground
        for i in range(9 - j // 3):
            for k in range(3): x = 2.35 + i * .26 + (j % 2) * .06; y = 6.2 + k * .14; b.box(T.flat(rnd.choice(((.36, .13, .06), (.42, .17, .08), (.30, .10, .05))), .85), x, x + .245, y, y + .12, j * .072, j * .072 + .066, rnd.uniform(-.03, .03))
    b.box(wd, 3.2, 4.6, 9, 9.7, 0, .28); mt = T.flat((.13, .12, .115), .6, .5); B0, T0, H = 2.3, .7, 30; ox, oy = -1.2, 112      # derrick
    P4 = lambda z: [(ox + sx * (B0 + (T0 - B0) * z / H) * 1.6, oy + sy * (B0 + (T0 - B0) * z / H) * 1.6, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(10):
        a, d = P4(i * 3), P4(i * 3 + 3)
        for k in range(4): b.tube(mt, a[k], d[k], .16, n=6); b.tube(mt, a[k], d[(k + 1) % 4], .07, n=6); b.tube(mt, a[(k + 1) % 4], d[k], .07, n=6); b.tube(mt, d[k], d[(k + 1) % 4], .08, n=6)
    b.box(mt, ox - 1.6, ox + 1.6, oy - 1.6, oy + 1.6, 30, 30.5); q = None
    for y in (4, 34, 64, 94): p = T.pole(b, -5.6, y, lamp=False); q and T.wires(c, q, p); q = p
    b.flush(); T.scatter_grass(c, [(-9, -6, -2, 40), (6, 8, -2, 18)], 900, 3); W = []
    for i, (x, y, r, act, k) in enumerate(((1.0, 12.5, 178, 'w', dict(kind='man', top='grey', bottom='dgrey', hat='cap', old=.3)), (-1.0, 21, 10, 'w', dict(kind='woman', top='teal', hat='scarf', hatc='red', old=.1)), (3.6, 17, 60, 's', dict(kind='man', top='olive', bottom='navy', hat='cap', hatc='brown', old=.4)), (4.3, 18.1, -70, 's', dict(kind='man', top='navy', bottom='dgrey', hair='short04')), (-3.0, 40, 180, 'w', dict(kind='man', top='brown', bottom='dgrey')), (1.6, 48, 0, 'w', dict(kind='woman', top='beige', hair='bob01'))) + tuple((8.6, 24 + i * 4.6, 92 + 20 * i, 's', dict(kind='man', top=('grey', 'olive', 'navy')[i], bottom='dgrey', hat='cap')) for i in range(3))):
        p = P.person(c, f'k{i}', **k); z = 5.09 if x == 8.6 else 0; p.arm.location = (x, y, z); p.arm.rotation_euler.z = math.radians(r); W.append((p, p.arm.location.copy(), math.radians(r), act, i * .31))
    S.light(sc, 34, -40, 4.4, .75)
    def pose(u, t):
        for i, (p, l, r, act, ph) in enumerate(W):
            if act == 'w': p.walk(ph + t / 1.12); d = p.stride() * t / 1.12; p.arm.location = l + Vector((math.sin(r) * d, -math.cos(r) * d, 0))
            else: s = math.sin(t * 2.2 + i); p.stand(armR=30 + 22 * s, elbowR=50 + 15 * s, armL=22, elbowL=40, nod=8, lean=8 + 5 * s)
        k = E(u); S.camera(sc, (1.9 - .3 * k, 1.5, 1.4 + 2.3 * k), (1.6, 40, 5.2 - .8 * k), 33, 16, 8)
    return sc, pose, 'street'


SHOTS = {'3A': s3A, '3B': s3B, '3C': s3C, '3D': s3D, '4A': s4A, '4B': s4B, '4C': s4C}
