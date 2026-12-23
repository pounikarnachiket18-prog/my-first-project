"""1985 street shots (1A 1B 1C 2A 5B 5C 5D 7B 7C), inside the PAZ (5A), a Moscow pavement (5E)."""
import bpy, math, os, random
from mathutils import Matrix, Vector
import s05_street as S, people as P, town as T, vehicles as VH
from shots_a import E, L, area, world, hide


class Town:
    """The street set with everybody and every car moving; speeds in m/s along each one's heading."""
    def __init__(s, dusk=False, folk=True, cars=True, el=24, az=-28, **v):
        s.sc, s.M = S.build(folk=folk, cars=cars); s.v = dict(car=7.5, car2=7., izh=6.5, bus=0., bus2=5.); s.v.update(v); s.c = bpy.data.collections['props']; s.base = [(p.arm.location.copy(), p.arm.rotation_euler.z) for p, *_ in s.M.get('folk', [])]; s.vb = {k: s.M[k].root.location.copy() for k in s.v if k in s.M}
        if not dusk: S.light(s.sc, el, az); return
        S.light(s.sc, 8, az, 0., .0); world(s.sc, (.12, .19, .38), .42); s.lamps = []
        for y in (-4, 24, 52, 80, 108): l = bpy.data.lights.new('sl', 'SPOT'); l.energy = 4200; l.color = (1, .68, .36); l.spot_size = 2.5; l.spot_blend = .8; l.shadow_soft_size = .08; o = bpy.data.objects.new('sl', l); o.location = (3.55, y, 6.95); s.c.objects.link(o); s.lamps.append(l); m = bpy.data.materials.new(f'bulb{y}'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .7, .38, 1); q.inputs['Emission Strength'].default_value = 25; b = T.Batch(s.c, f'bulb{y}'); b.tube(m, (3.55, y, 6.98), (3.55, y, 6.90), .07); b.flush(); s.lamps.append(q.inputs['Emission Strength'])
        gl = bpy.data.materials.new('lit'); gl.use_nodes = True; q = gl.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .62, .28, 1); q.inputs['Emission Strength'].default_value = 1.5; b = T.Batch(s.c, 'lit'); rnd = random.Random(4)
        for i in range(12): y = 105 - rnd.randint(1, 17) * 3.0; z = 4.6 + 2.8 * rnd.randint(0, 3); b.quad(gl, (12.47, y, z), (12.47, y - 1.2, z), (12.47, y - 1.2, z + 1.1), (12.47, y, z + 1.1))
        for i in range(9): y = 54 + rnd.randint(0, 17) * 2.7; b.quad(gl, (-12.47, y, 1.7), (-12.47, y + .9, 1.7), (-12.47, y + .9, 3.1), (-12.47, y, 3.1))
        b.flush()

    def move(s, t, bus=None):
        for (p, act, ph, hold), (l, r) in zip(s.M.get('folk', []), s.base):
            kid = p.kind in ('girl', 'boy'); tt = .92 if kid else 1.12
            if act == 'w': p.walk(ph + t / tt, .9 if kid else 1., hold=hold); d = p.stride() * t / tt; p.arm.location = l + Vector((math.sin(r) * d, -math.cos(r) * d, 0))
            else: p.stand(turn=ph + 6 * math.sin(t * 1.1 + ph), nod=3 * math.sin(t * .8 + ph))
        for k, b in s.vb.items():
            o = s.M[k]; v = s.v[k]; a = o.root.rotation_euler.z; d = v * t if k != 'bus' or bus is None else bus; o.root.location = b + Vector((math.cos(a) * d, math.sin(a) * d, .006 * math.sin(t * 9) * (v > 0)))
            for e, q in o.wheels: e.rotation_euler = (0, d / q, 0)


def s1A():
    w = Town(bus=3.0, car=6.)
    for i in range(3): w.M['folk'][i]
    b = T.Batch(w.c, 'cr'); b.flush(); n0 = set(bpy.data.objects)
    for i in range(6): T.crow(w.c, (0, 0, 0), .6, .4, .4)
    C = [o for o in bpy.data.objects if o not in n0]; rnd = random.Random(2); K = [(rnd.uniform(-4, 5), rnd.uniform(10, 24), rnd.uniform(9, 12), rnd.uniform(0, 6)) for _ in C]
    def pose(u, t):
        k = E(u * .9 + .02); w.move(t)
        for o, (x, y, z, p) in zip(C, K): o.location = (x + 1.6 * t, y + 5.5 * t, z + .9 * t + .15 * math.sin(t * 14 + p)); o.scale = (.6, .6, .6 * (1.6 * math.sin(t * 14 + p))); o.rotation_euler.z = -.28
        S.camera(w.sc, (0, -14 + 4.5 * k, 13.5 - 7.0 * k), (0, 60 - 12 * k, 2.6 + .6 * k), 24, 60, 0)
    return w.sc, pose, 'street'


def s1B():
    w = Town(folk=True); m = T.NT('puddle'); pm = m.done((.035, .034, .032), .03, .6); b = T.Batch(w.c, 'pud'); rnd = random.Random(1); [b.quad(pm, *[(x + r * (1 + .14 * math.sin(3 * a + x)) * math.cos(a), y + 1.7 * r * (1 + .1 * math.sin(2 * a)) * math.sin(a), .006) for a in [2 * math.pi * k / 40 for k in range(40)]]) for x, y, r in ((-3.15, 16.4, .42), (-2.55, 18.6, .3))]; b.flush()
    drop = T.flat((.75, .78, .80), .08); D = []
    for i in range(70): q = T.Batch(w.c, f'dr{i}'); s = rnd.uniform(.004, .013); q.box(drop, -s, s, -s, s, -s * 1.6, s * 1.6, .7); o = q.flush()[0]; D.append((o, rnd.uniform(-2.2, .5), rnd.uniform(-1.8, 1.0), rnd.uniform(.9, 2.6), rnd.uniform(0, .16)))
    def pose(u, t):
        d = -5.0 + 5.0 * (1 - (1 - min(1, t / 2.9)) ** 1.8); w.move(t, d); f = 17.55 - d; hit = .42; q = t - hit      # nose y of the bus; front wheel meets the puddle about here
        for o, vx, vy, vz, dl in D: z = q - dl; o.location = (-3.2 + vx * z, 18.0 + vy * z, .02 + vz * z - 4.9 * z * z); o.hide_render = z < 0 or o.location.z < 0
        S.camera(w.sc, (-4.35 + .1 * u, 13.6, .42), (-2.7, 20 - .8 * E(u), 1.35), 28, 4.2, 4)
    return w.sc, pose, 'street'


def s1C():
    w = Town(car=0, car2=0, izh=0); w.M['car'].root.location.y = -40; w.vb['car'] = w.M['car'].root.location.copy()
    def pose(u, t): w.move(t); k = E(u * .8 + .1); S.camera(w.sc, (1.2 + 1.7 * k, 36.4, 1.55), (10.4, 35.0, 2.0), 35, 8.5 - 1.7 * k, 4)
    return w.sc, pose, 'street'


def s2A():
    w = Town()
    def pose(u, t): w.move(t); e = E(t / 4.4); S.camera(w.sc, (2.9 - .15 * e, -.8 + .75 * e, 1.45 + .05 * e), (.35, 30, 3.8), 35, 8.8, 5.6)
    return w.sc, pose, 'street'


def s5B():
    w = Town(bus=0); c = bpy.data.collections['people']; p = P.person(c, 'cust', kind='coat', top='olive', bottom='dgrey', hat='cap', hatc='brown', old=.6); p.arm.location = (-7.35, 21.15, .07); p.arm.rotation_euler.z = math.radians(-90); g = P.person(c, 'girl2', kind='girl', weight=-.5, top='brown', hair='short03'); pa = T.flat((.55, .52, .44), .85); b = T.Batch(w.c, 'np'); b.box(pa, -.075, .075, -.10, .10, -.004, .004); b.box(T.flat((.10, .09, .08), .9), -.06, .06, .05, .075, .004, .0045); [b.box(T.flat((.18, .165, .14), .9), -.06, .06, .035 - i * .011, .040 - i * .011, .004, .0045) for i in range(11)]; e = bpy.data.objects.new('np', None); w.c.objects.link(e); [setattr(o, 'parent', e) for o in b.flush()]
    def pose(u, t):
        w.move(t); k = E((t - .5) / 1.1) - E((t - 1.9) / 1.2); p.stand(turn=6 * k, nod=8, lean=4 + 5 * k); h = (-7.55 - .42 * k, 20.98, 1.12 + .10 * k); p.reach('R', h, fwd=(-1, -.1, -.05), palm=(0, .3, -1), curl=16)
        e.location = (h[0] - .16, h[1], h[2] - .035); e.rotation_euler = (0, .1, 1.45); hide_ = t < 1.6; [setattr(o, 'hide_render', hide_) for o in e.children]
        g.walk(.2 + t / .92, .9); d = g.stride() * t / .92; g.arm.location = (-5.75, 17.9 + d, .09); g.arm.rotation_euler.z = math.pi; a = E(u); S.camera(w.sc, (-4.55 + .1 * a, 18.55 + .8 * a, 1.55), (-8.3, 21.35, 1.62), 35, 3.9, 4)
    return w.sc, pose, 'street'


def s5C():
    w = Town(car=0, izh=4.5, car2=7); w.vb['izh'].y = 40; w.vb['izh'].x = 2.2
    def pose(u, t): w.move(t); y = 26 + 1.25 * t + 1.0 * E(u); S.camera(w.sc, (5.9 - .4 * u, y, 1.62), (8.9, y + 32, 4.4), 30, 16, 5.6)
    return w.sc, pose, 'street'


def s5D():
    """A calm queue under the grocer's sign (shop sits at y about 62 on the block)."""
    w = Town(car=0, izh=0); w.M['folk'][11][0]; c = bpy.data.collections['people']; Q = []
    for i, k in enumerate((dict(kind='babushka', top='dgrey', hat='scarf', hatc='white', old=.9, weight=.5, bag=('R', 'shop', 'brown')), dict(kind='man', top='olive', bottom='brown', old=.4, hair='short04', bag=('L', 'avoska', 'teal')), dict(kind='woman', top='teal', hat='beret', hatc='burg', hair='bob01', old=.3, bag=('R', 'shop', 'black')), dict(kind='coat', top='beige', bottom='dgrey', hat='cap', hatc='brown', old=.8, bag=('L', 'avoska', 'olive')), dict(kind='woman', top='burg', hair='short03', old=.5, muf='white', bag=('R', 'shop', 'brown')), dict(kind='man', top='navy', bottom='dgrey', hair='short01', old=.2))):
        p = P.person(c, f'qq{i}', **k); p.arm.location = (11.35 + .16 * (-1) ** i, 55.6 + i * 1.02, .07); p.arm.rotation_euler.z = math.radians(180 + (14, -10, 22, -6, 9, 0)[i]); Q.append(p)
    b = T.Batch(w.c, 'pv'); b.box(T.tex('asphalt_02', 2.7, (1.55, 1.42, 1.28)), 8.0, 12.45, 48, 80, -.1, .065); b.flush()
    def pose(u, t): w.move(t); [p.stand(turn=(12, -20, 8, 16, -12, 0)[i] + 9 * math.sin(t * .8 + i * 1.7), nod=4 * math.sin(t * .6 + i), armL=4 + 2 * math.sin(t + i)) for i, p in enumerate(Q)]; S.camera(w.sc, (9.15, 51.0, 1.6), (11.2, 60, 2.25), 40, L(5.0, 7.6, E(u)), 3.2)
    return w.sc, pose, 'street'


def s7B():
    w = Town(dusk=True, folk=False, cars=False); n0 = set(bpy.data.objects); T.leaves(w.c, [(-.02, .02, -.02, .02, 1, .0)], 60); w.c; F = [o for o in bpy.data.objects if o not in n0]; b = T.flat((.8, .82, .86), .6); rnd = random.Random(9); SN = []
    for i in range(420): q = T.Batch(w.c, f's{i}'); s = rnd.uniform(.010, .017); q.quad(b, (-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)); SN.append((q.flush()[0], rnd.uniform(-7, 9), rnd.uniform(1.5, 26), rnd.uniform(0, 8), rnd.uniform(.55, .9), rnd.uniform(0, 6)))
    [bpy.data.objects.remove(o) for o in F]
    def pose(u, t):
        for o, x, y, z, v, p in SN: o.location = (x + .25 * math.sin(t * 1.2 + p) + .12 * t, y, (z - v * t) % 8)
        S.camera(w.sc, (2.75 + .15 * E(u), -.05 - .75 * E(u), 1.5), (.35, 30, 3.8), 35, 14, 5.6)
    return w.sc, pose, 'dusk'


def s7C():
    w = Town(dusk=True, folk=False, cars=False); c = S.collection('people'); p = P.person(c, 'hero', kind='coat', top='dgrey', bottom='dgrey', hat='fedora', hatc='grey', old=.8, hairt=(9, 9, 9.3), bag=('R', 'case', 'dbrown')); p.arm.rotation_euler.z = math.radians(-90)
    def pose(u, t):
        p.walk(t / 1.18, hold='R'); p.arm.location = (4.9 - p.stride() * t / 1.18 - .0, 23.2, 0); on = t < 2.1; fl = (.35 if 1.9 < t < 1.98 else 1) * on; w.lamps[2].energy = 7000 * fl; w.lamps[3].default_value = 25 * fl
        for i in (0, 4, 6, 8): k = 1 if t < 2.1 else 0; w.lamps[i].energy = 4200 * k; w.lamps[i + 1].default_value = 25 * k
        S.camera(w.sc, (2.9, -.8, 1.45), (2.6, 30, 3.0), 62, 24, 4)
    return w.sc, pose, 'dusk'


# ---------------------------------------------------------------- inside the bus
def s5A():
    """Cabin at rest in world space; the town slides past (parented to one empty)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = S.collection('cab'); o = S.collection('out'); b = T.Batch(c, 'c'); cr = T.flat((.55, .52, .44), .4); gr = T.flat((.17, .24, .24), .5); vin = T.flat((.16, .045, .035), .42); ch = T.flat((.5, .5, .5), .22, 1.); rub = T.flat((.045, .042, .04), .7); W = 1.16; H = 1.95; Y0, Y1 = -.6, 6.0
    b.quad(rub, (-W, Y0, 0), (W, Y0, 0), (W, Y1, 0), (-W, Y1, 0)); pr = [(W, 1.62), (W - .06, 1.78), (W - .22, 1.9), (W - .5, 1.96), (0, 1.99)]; pr = pr + [(-x, z) for x, z in pr[-2::-1]]
    for (x, z), (x2, z2) in zip(pr, pr[1:]): b.quad(cr, (x, Y0, z), (x, Y1, z), (x2, Y1, z2), (x2, Y0, z2))
    for sg in (-1, 1):
        b.box(gr, min(sg * W, sg * (W + .04)), max(sg * W, sg * (W + .04)), Y0, Y1, 0, .85); b.box(cr, min(sg * W, sg * (W + .04)), max(sg * W, sg * (W + .04)), Y0, Y1, 1.5, 1.66)
        for k in range(7): y = Y0 + k * 1.08; b.box(cr, min(sg * (W - .01), sg * (W + .04)), max(sg * (W - .01), sg * (W + .04)), y, y + .09, .85, 1.5)
        b.tube(ch, (sg * (W - .02), Y0, .86), (sg * (W - .02), Y1, .86), .012); b.tube(ch, (sg * .42, Y0, 1.78), (sg * .42, Y1, 1.78), .015); [b.tube(ch, (sg * .42, y, 1.78), (sg * .42, y, 1.93), .010) for y in (.3, 2.2, 4.1)]
    b.quad(cr, (-W, Y1, 0), (W, Y1, 0), (W, Y1, .95), (-W, Y1, .95)); b.quad(cr, (-W, Y1, 1.55), (W, Y1, 1.55), (W, Y1, 2), (-W, Y1, 2)); [b.box(cr, x - .05, x + .05, Y1, Y1 + .03, .95, 1.55) for x in (-W, 0, W)]
    for k in range(1, 6):
        y = .95 + k * .84
        for sg in (-1, 1): x0, x1 = sorted((sg * .32, sg * 1.12)); b.box(vin, x0, x1, y, y + .40, .38, .47); b.box(vin, x0, x1, y + .40, y + .47, .42, .95); b.tube(ch, (x0, y + .44, .97), (x1, y + .44, .97), .014); [b.tube(ch, (x, y + .2, 0), (x, y + .2, .38), .015) for x in (x0 + .05, x1 - .05)]
    b.flush(); PS = []
    for i, (x, r, k) in enumerate(((-.72, 2, dict(kind='babushka', top='burg', hat='scarf', hatc='blue', old=.9, weight=.5)), (.70, 1, dict(kind='coat', top='dgrey', bottom='dgrey', hat='fedora', hatc='grey', old=.85, hairt=(9, 9, 9.3))), (-.72, 1, dict(kind='man', top='olive', bottom='brown', hair='short04', old=.4)), (.66, 2, dict(kind='woman', top='teal', hair='bob01', hat='beret', hatc='burg', old=.2)), (-.6, 3, dict(kind='boy', weight=-.5, top='navy', bottom='navy', hair='short01')), (.72, 3, dict(kind='man', top='brown', bottom='dgrey', hat='cap', old=.6)), (-.75, 4, dict(kind='woman', top='beige', hair='short03', old=.5)))):
        p = P.person(c, f'b{i}', **k); hip = p.arm.data.bones['upperleg01.L'].head_local.z; p.arm.location = (x, .95 + r * .84 + .22, .56 - hip); PS.append(p)
    e = bpy.data.objects.new('mv', None); o.objects.link(e); g = T.Batch(o, 'g'); g.quad(T.asphalt(), (-4, -60, -.75), (4, -60, -.75), (4, 160, -.75), (-4, 160, -.75)); g.quad(T.verge(), (-90, -60, -.78), (90, -60, -.78), (90, 160, -.78), (-90, 160, -.78)); g.flush()
    for i in range(5): T.house2(o, f'l{i}', S.Z(-13, -40 + i * 28, 90, -.75), W=22, wallc=((.64, .42, .16), (.50, .47, .40), (.55, .33, .20))[i % 3], seed=i).flush(); T.house2(o, f'r{i}', S.Z(13, -16 + i * 28, -90, -.75), W=22, wallc=((.55, .33, .20), (.64, .42, .16), (.50, .47, .40))[i % 3], seed=i + 9).flush()
    A = T.tree_src('tree_small_02', .95); [T.inst(o, A, sg * 6.2, -44 + i * 11 + (3 if sg > 0 else 0), 1.8, i * 1.3, -.75) for i in range(16) for sg in (-1, 1)]
    for q in list(o.objects):
        if q is not e and q.parent is None: q.parent = e
    S.light(sc, 26, 62, 6.5, 1.5); area(c, (0, .1, 1.9), (0, 2.2, .9), 75, (.92, .95, 1), 1.6, .4)
    def pose(u, t):
        e.location.y = -30 + 6.5 * t; sw = .7 * math.sin(t * 2.3) + .4 * math.sin(t * 5.1); [(p.sit(turn=(18, -24, -8, 14, 26, 0, -10)[i] + 5 * math.sin(t * .7 + i * 2), nod=3 + 2 * math.sin(t * 4.6 + i), lean=1.5 * math.sin(t * 2.3 + i * .3))) for i, p in enumerate(PS)]
        k = S.camera(sc, (.02 + .004 * sw, -.5, 1.50 + .006 * math.sin(t * 9)), (.0, 3.2, .90), 32, 2.6, 4); k.rotation_euler.rotate_axis('Z', math.radians(.5 * sw))
    return sc, pose, 'room'


def s5E():
    """A claimed meeting on a big-city pavement: two figures, faces unseen."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = S.collection('msk'); rnd = random.Random(6); st = T.plaster((.46, .42, .35), .35); gt = T.flat((.13, .10, .095), .35); fr = T.flat((.10, .07, .05), .5); b = T.Batch(c, 'm'); b.quad(T.asphalt(), (-60, -40, -.12), (60, -40, -.12), (60, 0, -.12), (-60, 0, -.12)); b.box(T.tex('asphalt_02', 2.7, (1.5, 1.42, 1.32)), -60, 60, 0, 7.5, -.2, 0); b.box(gt, -60, 60, -.18, 0, -.2, .02)
    b.T = Matrix.Translation((-40, 7.5, 0)); hs = []
    for i in range(16): x = 1.5 + i * 5; hs += [(x, x + 2.2, 1.0, 3.7)] + [(x + .1, x + 2.1, 5.4 + f * 3.6, 7.7 + f * 3.6) for f in range(4)]
    T.wall(b, st, 80, 0, 20, hs, None, .35); [T.window(b, h, fr, rnd, 'cross', False, .35) for h in hs]; b.box(gt, 0, 80, -.12, 0, 0, .95); b.box(st, 0, 80, -.35, 0, 4.4, 4.75)
    for i in range(17): x = .1 + i * 5 - .55; b.box(st, x, x + .8, -.18, 0, .95, 4.4); b.box(gt, x - .06, x + .86, -.22, 0, .95, 1.15)
    z = 1.3
    while z < 4.3:                                            # joints stop at the window openings
        for x0, x1 in ([(0, 80)] if z > 3.7 else [(max(0, q * 5 - 1.3), q * 5 + 1.5) for q in range(17)]): b.box(T.flat((.22, .20, .17), .9), x0, x1, -.004, 0, z, z + .03)
        z += .5
    b.T = Matrix.Identity(4); mt = T.flat((.05, .055, .05), .4, .6)
    for x in (-7, 7.5): b.tube(mt, (x, .7, 0), (x, .7, 4.6), .07, .045, 12); b.tube(mt, (x, .7, 0), (x, .7, .7), .15, .11, 12); b.tube(T.flat((.75, .73, .66), .3), (x, .7, 4.6), (x, .7, 5.1), .13, .22, 14)
    b.flush(); T.leaves(c, [(-20, 20, .2, 7, 1, .012), (-20, 20, -2, -.2, 2, -.11)], 900); a = P.person(c, 'g', kind='coat', top='dgrey', bottom='dgrey', hat='fedora', hatc='grey', old=.85, hairt=(9, 9, 9.3), bag=('R', 'case', 'dbrown')); d = P.person(c, 'v', kind='man', top='olive', bottom='navy', hair='short04', old=0); a.arm.location = (-.42, 4.3, 0); a.arm.rotation_euler.z = math.radians(128); d.arm.location = (.42, 4.75, 0); d.arm.rotation_euler.z = math.radians(-112); W = []
    for i, (x, y, r, k) in enumerate(((-6.6, 2.0, 90, dict(kind='woman', top='burg', hat='beret', hatc='black', hair='bob01', bag=('R', 'shop', 'black'))), (4.6, 1.2, -90, dict(kind='coat', top='brown', bottom='dgrey', hat='cap', old=.5)), (6.2, 6.0, -90, dict(kind='man', top='grey', bottom='dgrey', hair='short01')))): p = P.person(c, f'w{i}', **k); p.arm.location = (x, y, 0); p.arm.rotation_euler.z = math.radians(r); W.append((p, p.arm.location.copy(), math.radians(r), i * .37))
    car = VH.vaz2101(c, 'v2', (.05, .09, .14), 'к 20-31 МН'); car.root.location = (3.4, -1.3, -.12)
    S.light(sc, 38, 215, 2.4, .9)
    def pose(u, t):
        a.stand(nod=6, turn=-6 + 5 * math.sin(t * .9)); a.reach('L', (-.02, 4.42, 1.10 + .05 * math.sin(t * 1.8)), fwd=(1, .3, .1), palm=(0, 0, 1), curl=14) ; d.stand(nod=5 * math.sin(t * 1.3), turn=4)
        for p, l, r, ph in W: p.walk(ph + t / 1.12); q = p.stride() * t / 1.12; p.arm.location = l + Vector((math.sin(r) * q, -math.cos(r) * q, 0))
        S.camera(sc, (-1.2, -13.5 + .9 * E(u), 1.75), (0, 4.5, 1.65), 78, 18 - .9 * E(u), 2.8)
    return sc, pose, 'msk'


SHOTS = {'1A': s1A, '1B': s1B, '1C': s1C, '2A': s2A, '5A': s5A, '5B': s5B, '5C': s5C, '5D': s5D, '5E': s5E, '7B': s7B, '7C': s7C}
