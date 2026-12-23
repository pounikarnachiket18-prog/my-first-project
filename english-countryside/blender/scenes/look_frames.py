"""Environment look frames. usage: look_frames.py village|wood|aerial|pasture out.png rx ry spp"""
import sys, os, bpy, math, numpy as np, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mathutils import Vector
from lib import sets as S, vegetation as V, materials as M, cast, characters as ch, anim as an
v, out, rx, ry, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(4); Z = lambda P, z=0: np.column_stack([P, np.full(len(P), z)])
if v == "aerial":
    S.heart_garden((0, 0), detail=.5, near_r=3, carpet=True); S.bench((0, 0, 0), math.pi); S.country(); S.tower((6, S.HILL[1]-8, float(S.height(6, S.HILL[1]-8))-1), 2.2); S.camera((0, -128, 178), (0, 118, 0), 23); sk = S.sky("golden"); S.aim_sun(sk, -62, 32); sk['sun'].data.color = (1, .83, .58); S.haze(3600, (.84, .76, .66), .6)
if v == "wood":
    m, nt, b = M.new("forestfloor"); g = M.N(nt, 'ShaderNodeNewGeometry'); nt.links.new(M.mix(nt, M.image(nt, "forest_leaves_02_col.jpg", M.scaled(nt, g.outputs[0], .4)), M.srgb("#4d6a2a"), .45), b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(m)
    g = np.arange(-60, 61, 6.0); X, Y = np.meshgrid(g, g); T = np.stack([X.ravel(), Y.ravel()], 1)+rng.normal(size=(X.size, 2))*.9; path = lambda P: P[:,0]-1.6*np.sin(P[:,1]*.10); T = T[(np.abs(path(T)) > 2.6) & (T[:,1] > 3.5)]; V.scatter("Oaks", [V.tree("woodoak", 30+i, 8000) for i in range(6)], Z(T), (.95, 1.3), 1, amp=0, tilt=.04)
    P = rng.uniform((-14, 0), (14, 42), (46000, 2)); P = P[np.abs(path(P)) > .75+.3*rng.random(len(P))]; V.scatter("Bells", [V.bluebell(i) for i in range(8)], Z(P), (.9, 1.3), 2)
    P = rng.uniform((-9, 0), (9, 20), (16000, 2)); V.scatter("Gr", [V.grass(i, .12) for i in range(5)], Z(P), (.6, 1.1), 3)
    fd = os.path.abspath("assets/models/fern_02/fern_02.blend")
    with bpy.data.libraries.load(fd) as (a, bb): bb.objects = a.objects
    fm = [o.data for o in bb.objects if o and o.type == 'MESH']; P = rng.uniform((-10, 1.5), (10, 26), (230, 2)); P = P[np.abs(path(P)) > 1.5]; V.scatter("Ferns", fm, Z(P), (.9, 1.5), 5)
    S.camera((.25, .2, .62), (.35, 12, 1.75), 27, 4, 5); sk = S.sky("morning"); S.aim_sun(sk, 16, 40); sk['bg'].inputs[1].default_value = 1.6; sk['sun'].data.energy = 9; S.haze(85, (.95, .90, .58), .85, start=7); bpy.context.scene.view_settings.exposure = .9
if v == "village":
    S.terrain(); m, nt, b = M.new("lane"); g = M.N(nt, 'ShaderNodeNewGeometry'); nt.links.new(M.mix(nt, M.image(nt, "stone_pathway_col.jpg", M.scaled(nt, g.outputs[0], .75)), (1.32, 1.28, 1.05), 1., 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95
    cx = lambda y: 1.5*np.sin(y*.085); ys = np.linspace(-8, 90, 80); VV = [(cx(y)+s*(1.75), y, .02) for y in ys for s in (-1, 1)]; me = bpy.data.meshes.new("lane"); me.from_pydata(VV, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(79)]); me.materials.append(m); S.obj("Lane", me)
    H = [((-7.4, 9.5, 0), math.pi/2+.10, dict(w=9.5, gables=1, seed=1, door="#5f8a7a")), ((8.4, 17, 0), -math.pi/2+.06, dict(w=8.6, gables=2, seed=2, door="#3f5f78")), ((-6.4, 23, 0), math.pi/2-.12, dict(w=8, h=4.2, gables=1, seed=3, door="#a8553f")), ((9.6, 30, 0), -math.pi/2-.2, dict(w=10, gables=1, seed=4)), ((-2.5, 41, 0), .12, dict(w=11.5, h=5, gables=2, seed=5, door="#6d5a82"))]
    for l, r, k in H: S.cottage(l, r, **k)
    S.drywall((2.7, 1, 0), (3.3, 9.5, 0), .85, 1); S.drywall((-3.0, -1, 0), (-2.7, 4.2, 0), .85, 2)
    def bed(x0, y0, x1, y1, kinds, n, sc=(.55, .95)):
        for k in kinds: P = rng.uniform((min(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (n, 2)); V.scatter("Bed"+k, [V.shrub(i, k) for i in range(3)], Z(P), sc, 7+len(k), amp=.03)
    bed(-4.4, 4.4, -3.2, 14.5, ("lavender", "rose", "hydrangea"), 13); bed(4.3, 12, 5.6, 22, ("rose", "hydrangea", "lavender"), 13); bed(3.7, 1, 4.6, 9, ("lavender", "hydrangea"), 9); bed(-3.4, 18, -2.6, 28, ("rose", "lavender"), 9)
    cl = []   # climbing roses on the first two houses
    for hx, ya, yb, sg in ((-4.58, 5.3, 13.2, 1), (5.55, 13.3, 20.7, -1)):
        for i in range(150): y = rng.uniform(ya, yb); z = 2.65+.75*math.sin(y*1.9)+rng.normal()*.28 if rng.random() < .75 else rng.uniform(0, 2.6); y = y if z > 1.9 else (ya+.15 if rng.random() < .5 else yb-.15)+rng.normal()*.12; cl.append((hx, y, max(z, 0)))
    V.scatter("Climb", [V.shrub(30+i, "rose", .30, 420) for i in range(4)], np.array(cl), (.7, 1.2), 3, amp=.02, tilt=.5)
    for k, sd, l, sc in (("cherry", 3, (5.6, 9.8, 0), 1.0), ("cherry", 5, (-4.6, 17.3, 0), 1.1), ("maple", 3, (4.4, 24.5, 0), 1.2), ("oak", 11, (-13, 34, 0), 1.7), ("oak", 12, (15, 42, 0), 1.8), ("oak", 13, (5, 56, 0), 1.7), ("willow", 3, (-10, 48, 0), 1.6), ("oak", 14, (-17, 18, 0), 1.6)): S.obj(k, V.tree(k, sd), l, sd, sc)
    P = rng.uniform((-16, -2), (16, 45), (60000, 2)); a = np.abs(P[:,0]-cx(P[:,1])); P = P[(a > 1.75+.25*rng.random(len(P)))]; V.scatter("Lawn", [V.grass(i, .09, 30) for i in range(5)], Z(P), (.7, 1.2), 3, amp=.08)
    P = rng.uniform((-4, 0), (4.2, 26), (1700, 2)); a = np.abs(P[:,0]-cx(P[:,1])); P = P[(a > 1.8) & (a < 2.7)]; V.scatter("Verge", [V.daisy(i) for i in range(3)]+[V.daffodil(i) for i in range(3)], Z(P), (.8, 1.1), 4)
    S.country(); S.tower((6, S.HILL[1]-8, float(S.height(6, S.HILL[1]-8))-1), 1.6); S.camera((.15, -3.4, 1.75), (-.15, 18, 3.6), 27, 5.6, 11); sk = S.sky("morning"); S.aim_sun(sk, 128, 36); S.haze(1000, (.74, .82, .90), .72)
if v == "pasture":     # Arthur and Clara, 1995
    S.terrain(); A = ch.build(cast.ARTHUR); C = ch.build(cast.CLARA); PA = an.Pose(A["rig"]); PC = an.Pose(C["rig"])
    for P_, sd in ((PA, 1), (PC, -1)):
        P_.reset(); P_.rot("root", y=1.2*sd); [an.rest_arm(P_, x, fwd=.03+.03*(x == "L"), out=.06, bend=.22, curl=18) for x in "LR"]
    an.head_look(PA, yaw=30, pitch=8, eyes=(9, 3)); an.head_look(PC, yaw=-30, pitch=-9, roll=4, eyes=(-9, -4)); PA.key(1); PC.key(1); A["rig"].location = (-.27, 0, 0); A["rig"].rotation_euler[2] = .22; C["rig"].location = (.27, -.03, 0); C["rig"].rotation_euler[2] = -.30
    for ob, e in ((A, {"mouth-corner-puller": .85, "eye-left-slit": .15, "eye-right-slit": .15}), (C, {"mouth-corner-puller": 1., "mouth-part-later": .35, "eyebrows-left-up": .25, "eyebrows-right-up": .25})):
        for k, x in e.items(): ob["body"].data.shape_keys.key_blocks[k].value = x
    P = rng.uniform((-9, -3.4), (9, 14), (42000, 2)); V.scatter("G", [V.grass(i, .17) for i in range(6)], Z(P), (.6, 1.2), 3); P = rng.uniform((-8, -3), (8, 12), (1500, 2)); P = P[np.hypot(P[:,0], P[:,1]) > .6]; V.scatter("F", [V.daisy(i, H=.17) for i in range(4)]+[V.daisy(i, ("#f2cf3a", "#ffe97a"), .2, "buttercup") for i in range(3)], Z(P), (.8, 1.2), 4)
    S.obj("oak", V.tree("oak", 11), (-9.5, 15, 0), 1, 1.7); S.obj("cherry", V.tree("cherry", 5), (6.0, 11, 0), 0, 1.35); S.drywall((-14, 9, 0), (14, 10.5, 0), 1.0, 3); S.country(); S.tower((26, S.HILL[1]-20, float(S.height(26, S.HILL[1]-20))-1), 1.8)
    S.camera((.05, -3.7, 1.22), (.0, 0, 1.16), 46, 2.8, 3.55); sk = S.sky("morning"); S.aim_sun(sk, 236, 34); S.haze(1000, (.74, .82, .90), .72)
S.render(rx, ry, spp, out, exposure=.9 if v == 'wood' else 0); bpy.ops.render.render(write_still=True)
