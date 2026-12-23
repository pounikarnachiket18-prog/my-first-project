"""LOOK-DEV: the one-room public museum, evening before opening (interior is a reconstruction; no photo of it was found).
Exhibit types come from the 1979 newspaper description: samovars, spinning wheel, fire helmet, coachman's bell, minerals, rock core. python3 s04_museum.py out.exr pct spp"""
import bpy, sys, math, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people as P, town as T, s05_street as S
from mathutils import Matrix, Vector


def lathe(coll, prof, loc, m, n=36, rot=None):
    V = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in prof for k in range(n)]; F = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)]
    me = bpy.data.meshes.new('lt'); me.from_pydata(V, [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('lt', me); o.location = loc
    if rot: o.rotation_euler = rot
    coll.objects.link(o); sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = 1; return o


def rest(p, br=0.):
    """Both hands resting on the desk: right on the cloth, left on the paper roll."""
    p.reach('R', (-.27, -.47, .845 + br * .3), fwd=(.25, -1, -.22), curl=9); p.reach('L', (.40, -.36, .915 + br * .3), fwd=(-.25, -1, -.15), curl=16)


def wood(k, tint, size=1.1): return T.tex('old_wood_floor', size, tint, .75)


def build(man=True, desk=True, mood='eve', clips=17, full=True):
    """mood: eve (warm late sun + lamp), day (flat snow light), night (lamp only)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = S.collection('room'); rnd = random.Random(7); b = T.Batch(c, 'r'); W0, W1, Y0, Y1, H = -2.3, 2.5, -4.5, 2.3, 3.2
    fl = T.tex('old_wood_floor', 2.0, (2.1, 1.25, .75), .7); up = T.plaster((.60, .57, .49), .5); low = T.flat((.13, .22, .20), .35); wt = T.flat((.60, .58, .52), .45); dw = wood('dw', (1.6, .95, .6)); lw = wood('lw', (3.6, 2.2, 1.3)); br = T.flat((.62, .36, .09), .24, 1.); st = T.flat((.32, .31, .29), .35, .9); red = T.flat((.32, .03, .025), .6)
    b.quad(fl, (W0, Y0, 0), (W1, Y0, 0), (W1, Y1, 0), (W0, Y1, 0)); b.quad(T.plaster((.62, .60, .55), .3), (W0, Y1, H), (W1, Y1, H), (W1, Y0, H), (W0, Y0, H))
    b.quad(up, (W0, Y1, 1.5), (W1, Y1, 1.5), (W1, Y1, H), (W0, Y1, H)); b.quad(low, (W0, Y1, 0), (W1, Y1, 0), (W1, Y1, 1.5), (W0, Y1, 1.5)); b.box(red, W0, W1, Y1 - .004, Y1, 1.5, 1.525); b.quad(up, (W1, Y1, 0), (W1, Y0, 0), (W1, Y0, H), (W1, Y1, H)); b.box(wt, W0, W1, Y1 - .04, Y1, 0, .14)
    # left wall with a tall window: outside look of the building has the same dark-red joinery
    b.T = Matrix.Translation((W0, Y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); L = Y1 - Y0; hs = [(1.0, 2.2, .85, 2.75), (4.3, 5.6, .85, 2.75)]; T.wall(b, up, L, 1.5, H, [(a, d, max(1.5, e), f) for a, d, e, f in hs], None, -.3); T.wall(b, low, L, 0, 1.5, [(a, d, e, 1.5) for a, d, e, f in hs], None, -.3)
    for a, d, e, f in hs:
        for x in (a, (a + d) / 2 - .03, d - .06): b.box(wt, x, x + .06, .15, .21, e, f)
        for z in (e, f - .06, f - .68): b.box(wt, a, d, .15, .21, z, z + .06)
        b.box(wt, a - .1, d + .1, -.18, .3, e - .05, e)
    b.T = Matrix.Identity(4)
    # desk with work in progress
    d_ = b; b = b if desk else T.Batch(c, 'void')
    b.box(dw, -1.05, 1.15, -.98, -.28, .74, .785); b.box(dw, -1.0, 1.1, -.95, -.92, .1, .74); [b.box(dw, x, x + .06, -.95, -.3, 0, .74) for x in (-1.02, 1.06)]; b.box(T.flat((.05, .13, .09), .75), -.72, .82, -.93, -.36, .785, .789)
    pc = [T.flat(q, .8) for q in ((.56, .49, .34), (.62, .56, .43), (.50, .42, .27), (.60, .58, .50))]; ink = T.flat((.10, .085, .07), .9); gry = T.flat((.24, .21, .17), .9)
    def clip(x, y, w, h, a, z):                       # abstract columns only: never a readable fake article
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z'); b.T = M; b.quad(rnd.choice(pc), (0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)); b.box(ink, w * .08, w * rnd.uniform(.55, .9), h * .86, h * .92, .0005, .0008); n = 2 if w > .1 else 1
        for i in range(n):
            x0 = w * (.08 + i * .46); ph = rnd.random() < .5
            if ph: b.box(gry, x0, x0 + w * .38, h * .48, h * .80, .0005, .0008)
            for k in range(int((h * (.42 if ph else .74)) / .0065)): b.box(ink, x0, x0 + w * (.38 if rnd.random() < .85 else .22), h * .06 + k * .0065, h * .06 + k * .0065 + .0022, .0005, .0007)
        b.T = Matrix.Identity(4)
    lay = []  # a clipping only lies higher where it really overlaps another one
    for i in range(clips):
        q = [rnd.uniform(-.68, .60), rnd.uniform(-.92, -.52), rnd.uniform(.08, .17), rnd.uniform(.09, .2), rnd.uniform(-.5, .5)]; r0 = math.hypot(q[2], q[3]) / 2; C_, S_ = math.cos(q[4]), math.sin(q[4]); cx = q[0] + (q[2] * C_ - q[3] * S_) / 2; cy = q[1] + (q[2] * S_ + q[3] * C_) / 2; k = 1 + max([l for x, y, r, l in lay if math.hypot(x - cx, y - cy) < r + r0], default=-1)
        lay.append((cx, cy, r0, k)); clip(*q, .7905 + k * .0009)
    build.top = .7905 + (1 + max([l for x, y, r, l in lay if math.hypot(x + .05, y + .66) < r + .2], default=-1)) * .0009
    for i in range(7): z = .79 + i * .034; b.box(T.flat(rnd.choice(((.30, .20, .10), (.20, .06, .04), (.10, .14, .13), (.36, .28, .16))), .75), .80, 1.08, -.88, -.56, z, z + .030, rnd.uniform(-.06, .06)); b.box(pc[1], .815, 1.075, -.87, -.57, z + .004, z + .026, 0)
    lathe_ = lathe if desk else (lambda *a, **k: None)
    lathe_(c, [(.0001, 0), (.035, 0), (.036, .07), (.028, .085), (.028, .1), (.0001, .1)], (-.80, -.55, .787), T.flat((.55, .50, .38), .3)); b.tube(dw, (-.80, -.55, .85), (-.77, -.50, 1.0), .005)
    b.box(st, -.35, -.17, -.90, -.888, .805, .809, .6); b.box(st, -.35, -.17, -.90, -.888, .805, .809, .35)
    # lamp: green glass shade
    gr = T.NT('grglass'); gl = gr.done((.015, .17, .075), .12, .6); gr.b.inputs['Emission Color'].default_value = (.03, .45, .16, 1); gr.b.inputs['Emission Strength'].default_value = .55
    lathe_(c, [(.0001, 0), (.10, 0), (.10, .012), (.03, .03), (.012, .05), (.012, .36), (.0001, .36)], (-.50, -.44, .787), br); lathe_(c, [(.035, .10), (.09, .085), (.15, .035), (.165, 0), (.160, 0), (.145, .032), (.088, .078), (.035, .09)], (-.50, -.52, 1.13), gl); b.tube(br, (-.50, -.44, 1.13), (-.50, -.52, 1.24), .007)
    ld = bpy.data.lights.new('lamp', 'POINT'); ld.energy = 17 if desk and mood != 'day' else 0; ld.color = (1, .66, .34); ld.shadow_soft_size = .035; lo = bpy.data.objects.new('lamp', ld); lo.location = (-.50, -.52, 1.155); c.objects.link(lo)
    # paper roll at the desk edge: only hinted, contents unseen
    lathe_(c, [(.0001, -.30), (.030, -.30), (.044, -.30), (.045, -.299), (.045, -.15), (.045, .15), (.045, .299), (.044, .30), (.030, .30), (.0001, .30)], (.42, -.44, .838), pc[1], 28, (0, math.pi / 2, .12))
    # shelf wall behind
    b = d_ if full else T.Batch(c, 'void2'); lathe_ = lathe if full else (lambda *a, **k: None)
    for x0, x1 in ((-2.0, -.55), (.55, 2.2)):
        for x in (x0, x1 - .04): b.box(dw, x, x + .04, 1.82, 2.28, 0, 2.35)
        for z in (.1, .72, 1.28, 1.82, 2.31): b.box(dw, x0, x1, 1.82, 2.28, z, z + .035)
        b.box(dw, x0, x1, 2.26, 2.28, .1, 2.31); [b.box(wt, x0 + q, x0 + q + .13, 1.812, 1.818, 1.285, 1.33) for q in (.22, .62, 1.02)]
    sam = [(.0001, 0), (.10, 0), (.10, .02), (.05, .05), (.045, .09), (.09, .12), (.135, .2), (.15, .30), (.14, .36), (.10, .39), (.11, .40), (.06, .43), (.05, .47), (.065, .48), (.0001, .485)]
    for x, z, k in ((-1.45, 1.32, .92), (1.75, 1.32, .86), (-.95, .755, .8)):
        lathe_(c, [(r * k, h * k) for r, h in sam], (x, 2.03, z), br); b.tube(br, (x, 2.03 - .13 * k, z + .17 * k), (x, 2.03 - .23 * k, z + .165 * k), .012); [b.tube(br, (x + q * .13 * k, 2.03, z + .30 * k), (x + q * .20 * k, 2.03, z + .31 * k), .010) for q in (-1, 1)]
    lathe_(c, [(.15, 0), (.145, .015), (.115, .03), (.115, .08), (.09, .14), (.04, .17), (.0001, .175)], (1.18, 2.02, 1.32), br); b.tube(br, (1.18, 2.12, 1.40), (1.18, 1.95, 1.505), .018)                                                                             # fire helmet
    lathe_(c, [(.055, 0), (.05, .02), (.035, .06), (.02, .085), (.0001, .09)], (-1.02, 1.98, 1.32), br); lathe_(c, [(.045, 0), (.04, .02), (.028, .05), (.015, .07), (.0001, .075)], (.85, 1.98, 1.32), br)
    for x0, z in ((-1.9, 1.86), (.65, 1.86), (.65, .755)):                                # rock core in timber trays
        b.box(lw, x0, x0 + .95, 1.88, 2.2, z, z + .03)
        for r in range(3):
            y = 1.94 + r * .1; x = x0 + .03; b.box(lw, x0, x0 + .95, y + .043, y + .053, z, z + .07)
            while x < x0 + .8: l = rnd.uniform(.08, .2); g = rnd.choice(((.18, .17, .16), (.27, .23, .17), (.10, .095, .09), (.34, .31, .25), (.05, .04, .035))); b.tube(T.flat(g, .85), (x, y, z + .068), (x + l, y, z + .068), .036, n=16); x += l + .008
    for i in range(9): x = 1.0 + .13 * i; r = rnd.uniform(.03, .055); lathe_(c, [(.0001, 0), (r, .01), (r * .9, r), (r * .4, r * 1.6), (.0001, r * 1.7)], (x, 1.98 + rnd.uniform(-.04, .08), .13), T.flat(rnd.choice(((.3, .28, .25), (.35, .16, .09), (.12, .2, .16), (.45, .42, .36))), .5), 7)
    for i in range(11): x = -1.88 + i * .062; b.box(T.flat(rnd.choice(((.20, .06, .04), (.10, .14, .13), (.30, .20, .10), (.06, .09, .16))), .7), x, x + .052, 1.92, 2.18, .755, 1.0 + rnd.uniform(-.03, .04))
    for i in range(3): lathe_(c, [(.0001, 0), (.03, 0), (.032, .1), (.02, .13), (.018, .17), (.0001, .17)], (1.85 + i * .11, 1.98, 1.86), T.flat((.03, .018, .01), .1))    # oil samples: first exhibit in the documented account
    # spinning wheel, right foreground corner
    cx, cy, cz = 1.72, .95, .72; pts = [(cx + .29 * math.cos(a), cy, cz + .29 * math.sin(a)) for a in [2 * math.pi * k / 28 for k in range(29)]]
    [b.tube(dw, pts[k], pts[k + 1], .022, n=8) for k in range(28)]; [b.tube(dw, (cx, cy, cz), pts[k * 28 // 8], .009, n=8) for k in range(8)]; b.box(dw, 1.35, 2.15, .85, 1.05, .36, .41); [b.tube(dw, (x, .95, .38), (x + d, .95 + e, 0), .02) for x, d, e in ((1.4, -.06, -.1), (1.4, -.06, .1), (2.1, .05, 0))]; [b.box(dw, 1.70, 1.74, y, y + .03, .4, .76) for y in (.86, 1.01)]; b.tube(dw, (2.08, .95, .4), (2.08, .95, 1.25), .014); lathe_(c, [(.0001, 0), (.05, .03), (.075, .13), (.05, .27), (.0001, .33)], (2.08, .95, 1.08), T.flat((.50, .45, .36), .95))
    b = d_
    # high on the wall: row of framed pictures, seen only as shapes (reported 'chronology under the ceiling')
    for i in range(7 if full else 0): x = -2.05 + i * .64; b.box(dw, x, x + .46, Y1 - .03, Y1, 2.55, 2.9); b.box(rnd.choice(pc), x + .03, x + .43, Y1 - .034, Y1 - .03, 2.58, 2.87); b.box(T.flat(rnd.choice(((.18, .15, .11), (.14, .17, .18), (.26, .15, .08))), .8), x + .07, x + .39, Y1 - .036, Y1 - .034, 2.62, 2.83)
    lathe(c, [(.0001, .03), (.13, .03), (.15, .04), (.16, .02), (.16, 0)], (0, Y1 - .0, 2.12), dw, 40, (math.pi / 2, 0, 0)); b.tube(T.flat((.66, .64, .56), .4), (0, Y1 - .031, 2.12), (0, Y1 - .034, 2.12), .128, n=40)
    for k in range(12): a = math.pi / 6 * k; b.tube(ink, (.105 * math.sin(a), Y1 - .035, 2.12 + .105 * math.cos(a)), (.12 * math.sin(a), Y1 - .035, 2.12 + .12 * math.cos(a)), .004, n=6)
    for a, r, w in ((-35, .06, .005), (120, .1, .0035)): b.tube(ink, (0, Y1 - .038, 2.12), (r * math.sin(math.radians(a)), Y1 - .038, 2.12 + r * math.cos(math.radians(a))), w, n=6)
    b.flush()
    # the man
    build.man = None; build.lamp = ld
    if man: p = build.man = P.person(c, 'gai', kind='suit', top='brown', bottom='dgrey', old=.95, hairt=(6.6, 6.2, 5.7), hair='short02'); p.arm.location = (.06, -.11, 0)
    if man: p.stand(nod=9, lean=20); rest(p)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = (.36, .52, .85, 1); n.inputs[1].default_value = dict(eve=.22, day=.9, night=.09)[mood]
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 11 if mood == 'eve' else 0; build.sun = s; build.wins = []; s.color = (1, .66, .36); s.angle = .012; o = bpy.data.objects.new('sun', s); d = Vector((-.86, -.30, .36)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); c.objects.link(o)
    for y, e in ((-2.9, 34), (.45, 60)): a = bpy.data.lights.new('win', 'AREA'); a.shape = 'RECTANGLE'; a.size = 1.3; a.size_y = 1.9; a.energy = e * dict(eve=1, day=3.2, night=.3)[mood]; build.wins.append(a); a.color = (.62, .76, 1); q = bpy.data.objects.new('win', a); q.location = (W0 + .06, y, 1.8); q.rotation_euler = (0, -math.pi / 2, 0); c.objects.link(q)
    k = bpy.data.lights.new('shaft', 'AREA'); k.shape = 'RECTANGLE'; k.size = .5; k.size_y = 1.0; k.energy = 75 if mood == 'eve' else 0; k.color = (1, .56, .25); k.spread = .35; q = bpy.data.objects.new('shaft', k); q.location = (W0 + .1, -.55, 2.35); q.rotation_euler = (q.location - Vector((.9, 1.2, 1.25))).to_track_quat('Z', 'Y').to_euler(); c.objects.link(q)
    return sc


if __name__ == '__main__':
    sc = build(); S.camera(sc, (.48, -2.75, 1.70), (.02, .3, 1.22), 37, 2.75, 2.8); S.render(sc, sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
