"""One shot of the fridge film: scene.py SHOT out.png [--w 720 --spp 48]. Real size in metres; wall face at y = 0, room towards -y."""
import bpy, sys, os, math, argparse, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=48); a = ap.parse_args(); K = a.shot; T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
from mesh import *; import mats; from mats import M; mats.build(); from fridge import *
S = {  # camera, target, lens, f-stop, focus point, gap behind the pipes
 '1_hook': ((1.02, -1.22, 1.56), (.03, -.24, 1.04), 23, 4., (.30, -.3, 1.2), .004), '2_inside': ((-.26, -1.40, 1.02), (.10, -.3, .78), 25, 4., (0, -.4, .85), .06),
 '3_pipe': None, '4_compressor': ((.02, .24, .29), (-.045, -.10, .172), 42, 5.6, (-.05, -.09, .17), 1.), '5_coils': ((.42, .92, .70), (-.01, 0, 1.0), 24, 5.6, (0, 0, .95), 1.),
 '6_trapped': ((-.45, -.046, 1.06), (.10, -.066, 1.17), 16, 8., (-.05, -.08, 1.1), .075), '7_meter': ((.92, -.74, 1.72), (.675, 0, 1.55), 37, 4., (.68, -.10, 1.65), .004), '8_gap': ((.94, -.72, 1.88), (.14, -.14, 1.0), 21, 5.6, (.30, -.2, 1.3), .13), '9_kitchen': ((-.62, -3.10, 1.40), (.02, -.3, 1.22), 27, 4., (0, -.65, 1.1), .10)}[K]
night = K in ('1_hook', '6_trapped', '7_meter')
def light(ty, loc, tgt, e, col, size=.5, **kw):
    l = bpy.data.lights.new('l', ty); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    if ty == 'AREA': l.size = size
    elif ty != 'SUN': l.shadow_soft_size = size
    for k, v in kw.items(): setattr(l, k, v)
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def ribbon(paths, mat, w, seed=0):
    """flowing sheets of air: each path is a list of points; the sheet waves and twists as it goes"""
    q = RS(seed); V = []; F = []; ST = []; n = 0
    for P in paths:
        P = np.array(P, float); u = np.linspace(0, 1, len(P)); t = np.linspace(0, 1, 60); C = np.stack([np.interp(t, u, P[:, i]) for i in range(3)], 1)
        for _ in range(6): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        a0 = q.uniform(0, 6.28); sd = q.rand(); ww = w * q.uniform(.6, 1.4); wob = np.stack([np.sin(t * 7 + a0), np.cos(t * 6 + a0 * 2), 0 * t], 1) * ww * .35 * t[:, None]; C = C + wob; d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; an = a0 + t * q.uniform(-2, 2); side = np.cross(d, np.stack([np.cos(an), np.sin(an), .2 + 0 * an], 1)); side /= np.linalg.norm(side, axis=1)[:, None]
        for j, k in enumerate(np.linspace(-.5, .5, 9)): V.append(C + side * (k * ww * (.5 + t))[:, None]); ST.append(np.stack([t, np.full(60, k + .5), np.full(60, sd)], 1))
        F.append(grid_faces(9, 60) + n); n += 540
    return raw_mesh('air', np.concatenate(V), np.concatenate(F), M[mat], True, {'st': (np.concatenate(ST), 'FLOAT_VECTOR')})
def dots(P, mat, sz, seed=0):
    q = RS(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); d = bpy.context.object; d.data.materials.append(M[mat]); d.hide_render = True; return instancer('dots' + mat + str(seed), d, P, np.zeros((len(P), 3)), sz * (.35 + 1.1 * q.rand(len(P))**3))

def kitchen(wall=True):
    mb = MB(); mb.box((0, -2.2, -.05), (6.4, 4.8, .1), M['floor']); mb.box((0, -2.2, 2.85), (6.4, 4.8, .1), M['cream'])
    if wall: mb.box((1.21, .06, 1.4), (4.0, .12, 2.9), M['wall']); mb.box((-1.65, .06, .65), (1.70, .12, 1.4), M['wall']); mb.box((-1.65, .06, 2.62), (1.70, .12, .5), M['wall']); mb.box((-2.86, .06, 1.4), (.70, .12, 2.9), M['wall'])
    for x in (-3.2, 3.2): mb.box((x, -2.2, 1.4), (.1, 4.8, 2.9), M['wall'])
    mb.box((0, -4.6, 1.4), (6.4, .1, 2.9), M['wall']); mb.obj('room')
    if wall:      # tiled splashback both sides, window with a grille over the sink side
        mb = MB(); mb.box((-1.83, -.006, 1.10), (2.72, .012, .42), M['tile']); mb.box((1.95, -.006, 1.25), (1.9, .012, .72), M['tile']); mb.obj('tiles'); mb = MB(); X0, X1, Z0, Z1 = -2.5, -.8, 1.32, 2.36
        for x in (X0, (X0 + X1) / 2, X1): mb.box((x, .03, (Z0 + Z1) / 2), (.05, .09, Z1 - Z0 + .05), M['wood'])
        for z in (Z0, Z1): mb.box(((X0 + X1) / 2, .03, z), (X1 - X0 + .05, .1, .05), M['wood'])
        for x in np.arange(X0 + .13, X1 - .05, .13): mb.cyl((x, .085, Z0), (x, .085, Z1), .006, M['dark'], 8)
        for z in (1.6, 1.86, 2.1): mb.box(((X0 + X1) / 2, .085, z), (X1 - X0, .006, .014), M['dark'])
        mb.box(((X0 + X1) / 2, -.04, Z0 - .035), (X1 - X0 + .16, .20, .03), M['granite']); mb.obj('window'); raw_mesh('sky', [(-9, 5, -1), (5, 5, -1), (5, 5, 5), (-9, 5, 5)], [(0, 1, 2, 3)], M['sky'], False); q = RS(2); mb = MB(); x = -8.
        while x < 4: w_ = q.uniform(.4, .9); mb.box((x, 4.6 + q.rand() * .2, 0), (w_, .2, 2 * q.uniform(1.4, 2.05)), M['city']); x += w_ * 1.02
        mb.obj('skyline'); mb = MB()      # marigold toran over the window
        for i in range(62):
            f = i / 61; x = X0 + f * (X1 - X0); z = Z1 + .02 - .11 * math.sin((f * 4 % 1) * math.pi); r = .021; mb.lathe((x, -.045, z - r), (x, -.045, z + r), [(0, .004), (r * .5, r * .9), (r, r), (r * 1.5, r * .85), (2 * r, .004)], M['mari' if i % 5 else 'mari2'], 12)
            if i % 15 == 0: [mb.lathe((x, -.045, z - .05 - .038 * k - r), (x, -.045, z - .05 - .038 * k + r), [(0, .004), (r, r), (2 * r, .004)], M['mari2' if k % 2 else 'mari'], 12) for k in range(4)]
        mb.obj('toran')
    for x0, x1 in ((-3.15, -.42), (.98, 3.15)):      # counters with shutters
        box('cab', ((x0 + x1) / 2, -.30, .47), (x1 - x0, .56, .76), 'teal', 0); box('plinth', ((x0 + x1) / 2, -.27, .05), (x1 - x0, .48, .1), 'dark', 0); box('top', ((x0 + x1) / 2, -.31, .875), (x1 - x0 + .03, .65, .04), 'granite', .008); n = round((x1 - x0) / .46); w_ = (x1 - x0) / n
        for i in range(n): x = x0 + (i + .5) * w_; box('sh', (x, -.588, .47), (w_ - .012, .02, .735), 'teal', .006); box('shi', (x, -.599, .47), (w_ - .12, .006, .61), 'teal', .005); box('hd', (x + (w_ / 2 - .045) * (1 if i % 2 else -1), -.615, .66), (.014, .02, .14), 'brass', .005)
    for z in (1.72, 2.08): box('rail', (2.05, -.13, z), (1.7, .25, .028), 'wood', .004)
    q = RS(5); x = 1.30
    while x < 2.8: r = q.uniform(.05, .075); steel_dabba((x + r, -.13, 1.735), r, q.uniform(.12, .22)); x += 2 * r + .02
    x = 1.28
    while x < 2.8:
        r = .045; mb = MB(); mb.lathe((x + r, -.13, 2.095), (x + r, -.13, 2.24), [(0, r), (.10, r), (.12, r * .8), (.13, r * .8)], M['jar'], 24); h = q.uniform(.05, .10); mb.lathe((x + r, -.13, 2.098), (x + r, -.13, 2.2), [(0, r * .93), (h, r * .93), (h + .004, .003)], M[('mari2', 'sauce', 'mari', 'grn', 'egg')[q.randint(5)]], 20, caps=False); mb.lathe((x + r, -.13, 2.218), (x + r, -.13, 2.245), [(0, r * .86), (.024, r * .86)], M['brass'], 24); mb.obj('jar'); x += .115
    # gas stove, cooker, pots, water matka
    box('stove', (1.95, -.32, .935), (.70, .38, .05), 'black', .01); mb = MB()
    for x in (1.78, 2.13): mb.torus((x, -.31, .985), (0, 0, 1), .085, .006, M['dark']); mb.torus((x, -.31, .972), (0, 0, 1), .042, .005, M['gasF'], 32, 8); [mb.box((x + .06 * math.cos(t), -.31 + .06 * math.sin(t), .982), (.09, .008, .010), M['dark'], rz=t) for t in np.arange(4) * math.pi / 2 + .785]
    for x in (1.8, 2.1): mb.cyl((x, -.515, .935), (x, -.54, .935), .02, M['chrome'])
    mb.lathe((2.13, -.31, .995), (2.13, -.31, 1.2), [(0, .10), (.01, .115), (.13, .115), (.14, .122), (.155, .12), (.18, .07), (.19, .012), (.215, .012)], M['steel'], 48); mb.box((2.13, -.47, 1.135), (.03, .17, .025), M['black']); mb.obj('cooker'); model('brass_pan_01', (1.78, -.31, .992), w=.34, rz=2.2); mb = MB(); mb.lathe((-.68, -.30, .895), (-.68, -.30, 1.3), [(0, .06), (.02, .09), (.10, .15), (.17, .165), (.24, .14), (.29, .075), (.32, .07), (.335, .085)], M['clay'], 48); mb.lathe((-.68, -.30, 1.225), (-.68, -.30, 1.25), [(0, .09), (.008, .09), (.02, .02)], M['steel'], 32); mb.lathe((-.68, -.30, 1.245), (-.68, -.30, 1.34), [(0, .028), (.09, .036)], M['steel'], 28); mb.obj('matka')
    model('wooden_cutting_board', (-1.15, -.36, .895), w=.36, rz=.2); model('yellow_onion', (-1.12, -.34, .92), .065); model('food_lime_01', (-1.05, -.42, .92), .045, 1); model('wicker_basket_01', (-1.75, -.30, .895), w=.36); model('potted_plant_04', (-2.3, -.04, 1.33), .28); model('potted_plant_01', (1.12, -.28, .895), .30); model('tea_set_01', (2.75, -.32, .895), w=.42)
    for x in (-1.5, .55): 
        mb = MB(); mb.cyl((x, -1.15, 2.8), (x, -1.15, 2.33), .004, M['black'], 8); mb.lathe((x, -1.15, 2.18), (x, -1.15, 2.4), [(0, .15), (.02, .145), (.09, .07), (.15, .03), (.16, .012)], M['brass'], 40, caps=False); mb.lathe((x, -1.15, 2.19), (x, -1.15, 2.28), [(0, .003), (.03, .035), (.06, .03), (.08, .01)], M['lamp'], 24); mb.obj('lamp'); light('POINT', (x, -1.15, 2.14), (x, -1.15, 0), 9 if night else 34, (1, .66, .36), .06)

G = S[5] if S else 0
if K == '3_pipe':
    n, k = 200, 72; t = np.linspace(0, 1, n); C = np.stack([1.1 * np.sin(t * 3.6), t * 17, .9 * np.sin(t * 5.) * t], 1); th = np.linspace(0, 2 * math.pi, k); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d, [0, 0, 1]); u /= np.linalg.norm(u, axis=1)[:, None]; w_ = np.cross(u, d); V = C[:, None] + (1 + .012 * np.sin(np.arange(n) * 2.2))[:, None, None] * (u[:, None] * np.cos(th)[None, :, None] + w_[:, None] * np.sin(th)[None, :, None])
    s = Sh('bore'); y = s.n('ShaderNodeSeparateXYZ', {0: s.pos()}).outputs[1]; f = s.smooth(y, 2.5, 12.); b = s.noise(s.scale(s.pos(), (3, .5, 3)), 2.2, 5, .6); c = s.mix(f, (.30, .60, .85), (.95, .38, .16)); M['bore'] = s.out(s.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Metallic': .9, 'Roughness': s.math('ADD', s.math('MULTIPLY', b, .3), .14), 'Normal': s.bump(b, .35, .06)}).outputs[0], haze=False)
    drive('AMT_cool', .26); drive('AMT_heat', .6); raw_mesh('bore', V.reshape(-1, 3), grid_faces(n, k), M['bore']); q = RS(3); N = 5200; i = (q.rand(N)**.8 * (n - 1)).astype(int); r = np.sqrt(q.rand(N)) * .93; an = q.uniform(0, 6.28, N); P = C[i] + (u[i] * np.cos(an)[:, None] + w_[i] * np.sin(an)[:, None]) * r[:, None]; hot = q.rand(N) < np.clip((t[i] * 17 - 2.) / 9, 0, 1); keep = P[:, 1] > .9; dots(P[~hot & keep], 'frost', .013, 1); dots(P[hot & keep], 'ember', .015, 2)
    for m, a0, a1, sd in (('cool', 6, 95, 1), ('heat', 45, 198, 2)):
        q = RS(sd + 7); L = []
        for _ in range(26): r0, p0, tw = q.uniform(.3, .85), q.uniform(0, 6.28), q.uniform(1.5, 3.5); ii = np.arange(a0, a1); L.append(C[ii] + (u[ii] * np.cos(p0 + tw * t[ii] * 3)[:, None] + w_[ii] * np.sin(p0 + tw * t[ii] * 3)[:, None]) * r0)
        ribbon(L, m, .55, sd)
    for y_, e, c in ((1.8, 5, (.12, .45, 1)), (5, 9, (.12, .40, 1)), (9, 16, (1, .22, .03)), (13, 60, (1, .18, .02)), (16, 110, (1, .30, .05))): j = int(y_ / 17 * n); light('POINT', C[j] + np.array([0, 0, .3]), (0, 0, 0), e, c, .25)
    S = ((0, .15, -.1), tuple(C[70]), 17, 2.8, tuple(C[45]), 0)
else:
    behind = K in ('4_compressor', '5_coils')
    if not behind: kitchen()
    F_ = fridge(door=1.95 if K == '2_inside' else 0., cut=K == '4_compressor'); O = Matrix.Translation((0, -.032 - G if not behind else 0, 0))
    for o in F_: o.matrix_world = O @ o.matrix_world
    YB = -.032 - G if not behind else 0.; q = RS(11)
    drive('HEAT', {'1_hook': 1., '6_trapped': 1., '8_gap': .62, '9_kitchen': .3, '5_coils': .8, '4_compressor': .7, '7_meter': 1.}.get(K, .5))
if K == '1_hook':
    for s in (-1, 1): light('AREA', (s * .335, -.03, .95), (s * .9, -.02, .95), 26, (1, .10, .015), .05, shape='RECTANGLE', size_y=1.35)
    light('AREA', (0, -.03, 1.70), (0, -.02, 2.3), 20, (1, .14, .02), .05, shape='RECTANGLE', size_y=.02).data.size = .55
    ribbon([[(q.uniform(-.3, .32), -.03, q.uniform(1.5, 1.68)), (q.uniform(-.35, .4), -.05, 1.9), (q.uniform(-.45, .55), -.10, 2.2), (q.uniform(-.6, .7), -.2, 2.6)] for _ in range(26)] + [[(.325, -.03, z), (.37, -.04, z + .12), (.42, -.07, z + .35), (.44, -.10, z + .7)] for z in q.uniform(.2, 1.5, 24)], 'heat', .22, 1); N = 420; P = np.stack([np.where(q.rand(N) < .6, q.uniform(.33, .52, N), q.uniform(-.3, .33, N)), -q.uniform(.01, .16, N), q.uniform(.2, 2.3, N)], 1); P = P[(P[:, 0] > .33) | (P[:, 2] > 1.72)]; dots(P, 'ember', .0028, 1); light('AREA', (2.0, -2.6, 2.3), (.2, -.4, .9), 34, (.45, .62, 1), 1.2); light('AREA', (-1.7, .4, 1.9), (-1, -1, .9), 30, (1, .5, .3), 1.)
if K == '2_inside':
    light('AREA', (0, YB - .30, ZF - .04), (0, YB - .32, 0), 9, (.80, .92, 1), .32); light('AREA', (-1.6, -2.2, 2.2), (0, -.4, .9), 40, (1, .72, .48), 1.); light('AREA', (1.8, -1.6, 1.6), (.3, -.5, .8), 16, (.6, .78, 1), .8)
    L = [[(x, YB - .36, z), (x * .9 + q.uniform(-.05, .05), YB - .30, z + .10), (x * .7, YB - .20, z + .20), (x * .5, YB - .10, z + .30)] for x, z in zip(q.uniform(-.24, .24, 44), q.choice([.42, .66, .87, 1.03], 44) + q.uniform(0, .05, 44))]; ribbon(L, 'heat', .13, 2); drive('AMT_heat', .75); N = 260; dots(np.stack([q.uniform(-.25, .25, N), YB - q.uniform(.08, .44, N), q.choice([.45, .68, .88, 1.06], N) + q.uniform(0, .11, N)], 1), 'ember', .0022, 2)
    ribbon([[(q.uniform(-.25, .25), YB - .46, z), (q.uniform(-.25, .25), YB - .60, z - .12), (q.uniform(-.3, .3), YB - .75, z - .4), (q.uniform(-.4, .4), YB - .95, .05)] for z in q.uniform(.5, 1.1, 24)], 'cool', .16, 3); drive('AMT_cool', .22)
if K == '4_compressor':
    c = Vector((-.05, -.13, .06)); mb = MB(); mb.lathe(c + Vector((0, 0, .03)), c + Vector((0, 0, .12)), [(0, .070), (.03, .072), (.055, .070)], M['steel'], 48)      # motor below, piston above
    for i in range(18): t = i * math.tau / 18; mb.torus(c + Vector((.052 * math.cos(t), .052 * math.sin(t), .088)), (-math.sin(t), math.cos(t), 0), .017, .0062, M['winding'], 18, 8)
    mb.cyl(c + Vector((0, 0, .03)), c + Vector((0, 0, .150)), .011, M['chrome'], 20); mb.cyl(c + Vector((0, 0, .128)), c + Vector((0, 0, .140)), .026, M['steel'], 32); b = Vector((1., -.18, 0)).normalized(); k = c + Vector((-.030, .012, .150)); mb.cyl(k + b * .010, k + b * .038, .005, M['chrome'], 14); mb.cyl(k + b * .034, k + b * .052, .0165, M['chrome'], 32); mb.obj('motor'); mb = MB(); mb.lathe(k + b * .030, k + b * .085, [(0, .0185), (.050, .0185), (.050, .0235), (0, .0235)], M['jar'], 36, caps=False); mb.torus(k + b * .031, b, .021, .003, M['steel']); mb.cyl(k + b * .080, k + b * .088, .025, M['steel'], 36); mb.obj('cyl'); N = 700; r = np.sqrt(q.rand(N)) * .0160; t = q.uniform(0, 6.28, N); e1 = Vector((-b.y, b.x, 0)); e2 = Vector((0, 0, 1)); P = np.array([k + b * float(d) + e1 * float(x) + e2 * float(y) for d, x, y in zip(.053 + .026 * q.rand(N), r * np.cos(t), r * np.sin(t))]); dots(P, 'ember', .0011, 4); light('POINT', k + b * .066, (0, 0, 0), .9, (1, .30, .05), .010)
    light('AREA', (.5, .5, .75), c, 26, (1, .84, .68), .3); light('AREA', (-.55, .35, .30), c, 16, (.35, .62, 1), .25); light('AREA', (-.05, .1, .75), c, 5, (1, .5, .25), .3); N = 320; dots(np.stack([q.uniform(-.28, .28, N), q.uniform(-.2, .12, N), q.uniform(.08, .42, N)], 1), 'ember', .0007, 5); mb = MB(); mb.box((0, 0, -.05), (6, 6, .1), M['floor']); mb.obj('fl')
if K == '5_coils':
    mb = MB(); mb.box((0, 0, -.05), (8, 8, .1), M['floor']); mb.obj('fl'); ribbon([[(x, .035, z), (x * 1.05, .10 + d * .3, z + .18), (x * 1.15, .20 + d, z + .55), (x * 1.3, .26 + d, z + 1.1)] for x, z, d in zip(q.uniform(-.27, .27, 80), q.uniform(.35, 1.55, 80), q.uniform(0, .22, 80))], 'heat', .24, 5); N = 800; dots(np.stack([q.uniform(-.4, .4, N), q.uniform(.03, .5, N), q.uniform(.3, 2.2, N)], 1), 'ember', .0019, 6)
    light('AREA', (1.4, 1.2, 1.9), (0, 0, 1), 40, (.42, .62, 1), .7); light('AREA', (-1.5, .8, .5), (0, 0, .7), 14, (1, .45, .2), .6); light('AREA', (0, -1.6, 2.7), (0, 0, 1.6), 60, (.35, .55, 1), .8)
if K == '6_trapped':
    ribbon([[(q.uniform(-.27, .27), -.03, z), (q.uniform(-.27, .27), -.06, z + .15), (q.uniform(-.27, .27), -.03, z + .1), (q.uniform(-.27, .27), -.016, z + .4)] for z in q.uniform(.4, 1.5, 70)], 'heat', .12, 6); N = 900; dots(np.stack([q.uniform(-.28, .28, N), q.uniform(-.10, -.003, N), q.uniform(.42, 1.7, N)], 1), 'ember', .0011, 7); light('AREA', (0, -.03, 1.75), (0, -.03, 1), 1.2, (1, .25, .04), .3)
if K == '7_meter':
    c = np.array([.68, 0, 1.66]); box('mb', c + [0, -.045, 0], (.21, .09, .29), 'grey', .014); box('mb2', c + [0, -.03, -.185], (.18, .06, .085), 'dark', .008); box('face', c + [0, -.092, .035], (.165, .004, .19), 'white', .002); mb = MB(); mb.lathe(c + [0, -.088, .035], c + [0, -.2, .035], [(0, .098), (.012, .098), (.018, .094), (.045, .090), (.056, .075), (.058, .003)], M['jar'], 64, caps=False); mb.torus(c + [0, -.092, .035], (0, 1, 0), .097, .006, M['chrome'], 64); mb.cyl(c + [0, -.115, .0], c + [0, -.115, .0035], .058, M['steel'], 64); mb.box(c + [.020, -.171, .002], (.022, .004, .0045), M['red']); mb.box(c + [0, -.099, .080], (.118, .012, .032), M['black']); mb.obj('meter')
    fo = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else None
    def text(t, p, h, mat, rot=(math.pi / 2, 0, 0)):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = h; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .0002; cu.font = fo or cu.font; o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); o.data.materials.append(M[mat]); o.location = p; o.rotation_euler = rot; return o
    for i, ch in enumerate('08942'): x = c[0] - .046 + .023 * i; box('dr', (x, -.106, c[2] + .080), (.020, .004, .026), 'red' if i == 4 else 'white', .002); text(ch, (x, -.1085, c[2] + .080), .023, 'white' if i == 4 else 'ink')
    text('kWh', (c[0], -.0945, c[2] + .052), .013, 'ink'); n = 120; t = np.linspace(0, 1, n); L = np.stack([0 * t, -.06 - .04 * np.sin(t * 9) * t - .10 * t**2, 1.43 - 1.3 * t], 1); w_ = .058; V = np.concatenate([L + [c[0] - w_, 0, 0], L + [c[0] + w_, 0, 0]]); raw_mesh('bill', V, grid_faces(2, n), M['paper']); mb = MB(); r = RS(1)
    for i in range(3, 100, 2): p = (L[i] + L[i + 1]) / 2; x1 = r.uniform(.02, .05); mb.box((c[0] - .045 + x1 / 2, p[1] - .0016, p[2]), (x1, .0008, .0035), M['ink']); mb.box((c[0] + .036, p[1] - .0016, p[2]), (.022, .0008, .0035), M['ink'])
    mb.obj('ink'); light('AREA', (.6, -.9, 2.2), c, 9, (1, .70, .45), .4).visible_glossy = False; light('AREA', (1.9, -.7, 1.4), c, 9, (.35, .60, 1), .4).visible_glossy = False; [light('AREA', (.335, -.03, .95), (.9, -.02, .95), 16, (1, .10, .015), .05, shape='RECTANGLE', size_y=1.35)]; ribbon([[(.33, -.03, z), (.45, -.05, z + .1), (.6, -.08, z + .3), (.72, -.1, z + .6)] for z in q.uniform(.9, 1.6, 26)], 'heat', .20, 7)
if K == '8_gap':
    ribbon([[(q.uniform(-.26, .28), -.05, z), (q.uniform(-.28, .32), -.06, z + .3), (q.uniform(-.32, .38), -.08, max(z + .6, 1.85)), (q.uniform(-.5, .6), -.22, 2.55)] for z in q.uniform(.4, 1.5, 60)], 'heat', .26, 8); ribbon([[(q.uniform(.75, 1.25), q.uniform(-.7, -.15), q.uniform(.1, .5)), (.6, -.16, z * .8), (.36, -.09, z), (.15, -.07, z + .15)] for z in q.uniform(.15, .9, 34)], 'cool', .30, 9); N = 420; dots(np.stack([q.uniform(-.3, .4, N), -q.uniform(.02, .16, N), q.uniform(.4, 2.5, N)], 1), 'ember', .0026, 8); N = 260; dots(np.stack([q.uniform(.34, 1.1, N), -q.uniform(.02, .5, N), q.uniform(.05, 1.1, N)], 1), 'frost', .0024, 9)
    light('AREA', (1.9, -2.3, 2.3), (.2, -.3, .9), 60, (1, .80, .60), 1.2).visible_glossy = False; light('AREA', (.9, -.2, .25), (.2, -.05, .8), 5, (.3, .6, 1), .4); light('AREA', (0, -.07, .9), (.6, -.05, 1.), 7, (1, .25, .04), .4)
if K == '9_kitchen': light('AREA', (1.9, -3.4, 2.5), (0, -.4, .9), 95, (1, .80, .58), 1.6).visible_glossy = False; light('AREA', (-1.0, -2.2, 2.7), (.0, -.6, 1.), 26, (1, .72, .45), .9, shape='RECTANGLE', size_y=.25); light('AREA', (-1.7, .5, 2.0), (-.8, -1.4, .6), 90, (1, .46, .24), 1.2); ribbon([[(q.uniform(-.28, .28), YB + .08, 1.6), (q.uniform(-.3, .3), YB + .08, 1.85), (q.uniform(-.45, .45), YB + .02, 2.2), (q.uniform(-.6, .6), YB - .1, 2.6)] for _ in range(20)], 'heat', .28, 10); drive('AMT_heat', .35)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .13, .22, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .12 if night or K in ('3_pipe', '4_compressor', '5_coils') else .5
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; co.location = S[0]; co.rotation_euler = (Vector(S[1]) - Vector(S[0])).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = S[2]; c.clip_start = .003; c.dof.use_dof = True; c.dof.aperture_fstop = S[3]; c.dof.focus_distance = (Vector(S[4]) - Vector(S[0])).length
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; y = sc.cycles; y.samples = a.spp; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 6; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.transparent_max_bounces = 40; y.caustics_reflective = False; y.caustics_refractive = False; y.sample_clamp_indirect = 4.; r.threads_mode = 'AUTO'
sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Medium High Contrast'; sc.view_settings.exposure = .3; r.filepath = os.path.abspath(a.out); t1 = time.time(); bpy.ops.render.render(write_still=True); print('done', K, 'build', round(t1 - T0, 1), 'render', round(time.time() - t1, 1))
