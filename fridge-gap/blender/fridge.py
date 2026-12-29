"""A real-size two-door fridge. Local axes: x across, back of the cabinet at y = 0, front at y = -.60, floor z = 0. The rear pipes stand 3 cm proud of the back."""
import bpy, math, os, glob, numpy as np
from mathutils import Matrix, Vector
from mesh import *
from mats import M
RS = np.random.RandomState; W, DP, H = .64, .60, 1.68; T = .045; ZF = 1.20
HERE = os.path.dirname(os.path.abspath(__file__)); LOGO = HERE + '/../assets/justknowit_badge_wide.png'; AR = 1032 / 480
def bev(o, w, n=4):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = n; m.limit_method = 'ANGLE'; m.harden_normals = True
    for p in o.data.polygons: p.use_smooth = True
    return o
def box(name, c, d, mat, w=.004, n=3): mb = MB(); mb.box(c, d, M[mat]); o = mb.obj(name); return bev(o, w, n) if w else o
_lg = [None]
def logo(c, w, right=(1, 0, 0), up=(0, 0, 1)):
    if not _lg[0]: s = Sh('logo'); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); t.image = image(LOGO); _lg[0] = s.out(s.bsdf(t.outputs[0], .35, emit=t.outputs[0], es=.10), haze=False)
    c, r, u = np.array(c, float), np.array(right, float) * w / 2, np.array(up, float) * w / AR / 2; o = raw_mesh('logo', [c - r - u, c + r - u, c + r + u, c - r + u], [(0, 1, 2, 3)], _lg[0], False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); return o
_md = {}
def model(i, loc, h=None, rz=0., rx=0., w=None):
    """Poly Haven model, scaled to height h (or width w), standing on loc"""
    if i not in _md:
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/mod/{i}/{i}.gltf'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH']; bpy.context.view_layer.update(); L = []
        for o in ms: me = o.data.copy(); me.transform(o.matrix_world); L.append(me)
        for o in new: bpy.data.objects.remove(o)
        V = np.concatenate([np.array([v.co for v in me.vertices]) for me in L]); _md[i] = (L, V.min(0), V.max(0))
    L, a, b = _md[i]; s = h / (b[2] - a[2]) if h else w / max(b[0] - a[0], b[1] - a[1]) if w else 1.; c = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2])); out = []
    for me in L: o = bpy.data.objects.new(i, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Scale(s, 4) @ Matrix.Translation(-c); out.append(o)
    return out
def bottle(c, h, r, mat, cap='white', neck=.45):
    mb = MB(); x, y, z = c; mb.lathe((x, y, z), (x, y, z + h), [(0, r * .9), (h * .03, r), (h * .58, r), (h * .74, r * neck), (h * .90, r * neck)], M[mat], 28); mb.lathe((x, y, z + h * .90), (x, y, z + h), [(0, r * neck * 1.2), (h * .1, r * neck * 1.2)], M[cap], 24); return mb.obj('bottle')
def coil_path(n=15, x0=-.25, x1=.25, z0=.40, z1=1.56, y=.022):
    P = []; dz = (z1 - z0) / n; r = dz / 2
    for i in range(n + 1):
        z = z1 - i * dz; a, b = (x0, x1) if i % 2 == 0 else (x1, x0); s = 1 if b > a else -1; P += [(a + s * r, y, z), (b - s * r, y, z)]
        if i < n: P += [(b - s * r + s * r * math.sin(t), y, z - r + r * math.cos(t)) for t in np.linspace(.35, math.pi - .35, 7)]
    return np.array(P)
DOORS = []      # (parts, hinge angle) of the big door and the freezer door, for animation
def hinge(ang): return Matrix.Translation((W / 2, -DP + .02, 0)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation((-W / 2, DP - .02, 0))
def fridge(door=0., fdoor=0., food=True, cut=False):
    """returns every part, so the whole fridge can be moved together"""
    before = set(bpy.data.objects); yb = -.006
    for s in (-1, 1): box('side', (s * (W / 2 - T / 2), -.2855, H / 2 + .03), (T, .571, H - .06), 'body', .008)
    box('top', (0, -.2845, H - T / 2 - .0015), (W - 2 * T + .002, .567, T), 'body', 0); box('mid', (0, -.285, ZF), (W - 2 * T, .566, .05), 'liner'); box('base', (0, -DP / 2 + .03, .34), (W - 2 * T, DP - .07, .02), 'liner', 0); box('kick', (0, -DP + .10, .10), (W - .02, .03, .10), 'dark'); box('recess', (0, -.29, .2), (W - 2 * T, .02, .28), 'dark', 0)
    box('back', (0, -.012, (H + .34) / 2), (W - .01, .02, H - .36), 'panel', 0); box('linerb', (0, -.045, (H + .34) / 2), (W - 2 * T, .02, H - .38), 'liner', 0)
    for s in (-1, 1): box('linerS', (s * (W / 2 - T - .003), -DP / 2 + .02, (H + .34) / 2), (.006, DP - .10, H - .38), 'liner', 0)
    for x in (-.26, .26):
        for y in (-.06, -.5): mb = MB(); mb.cyl((x, y, 0), (x, y, .07), .018, M['rubber']); mb.obj('foot')
    # shelves, crisper, light
    for z in (.62, .82, 1.01): box('shelf', (0, -.27, z), (W - 2 * T - .014, .40, .006), 'glass', 0); box('trim', (0, -.475, z), (W - 2 * T - .014, .012, .016), 'chrome', .003)
    box('crisp', (0, -.27, .60), (W - 2 * T - .02, .38, .004), 'glass', 0); box('crispF', (0, -.465, .47), (W - 2 * T - .02, .008, .22), 'jar', .003); box('crispH', (0, -.474, .55), (.16, .014, .014), 'chrome', .003); box('lightF', (0, -.30, ZF - .029), (.30, .12, .006), 'cabin', 0); box('lightT', (0, -.30, H - T - .006), (.24, .08, .006), 'cabin', 0); box('fshelf', (0, -.27, 1.42), (W - 2 * T - .014, .38, .006), 'glass', 0)
    # doors swing about their right edge
    def door_(z0, z1, ang, rack):
        b4 = set(bpy.data.objects); zc = (z0 + z1) / 2; h = z1 - z0 - .008; bev(box('door', (0, -DP - .005, zc), (W, .055, h), 'door', 0), .016, 5); box('gasket', (0, -DP + .0245, zc), (W - .024, .008, h - .024), 'rubber', 0); box('dl', (0, -DP + .034, zc), (W - .08, .012, h - .07), 'liner', .004)
        zh = z0 + h * (.62 if rack else .42); mb = MB(); mb.tube([(-W / 2 + .05, -DP - .035, zh - .16), (-W / 2 + .05, -DP - .068, zh - .15), (-W / 2 + .05, -DP - .072, zh), (-W / 2 + .05, -DP - .068, zh + .15), (-W / 2 + .05, -DP - .035, zh + .16)], .009, M['chrome'], 14); mb.obj('handle')
        if rack:
            for i, z in enumerate((z0 + .10, z0 + .40, z0 + .64)): box('rack', (0, -DP + .125, z), (W - .11, .008, .07), 'jar', .003); box('rackb', (0, -DP + .08, z - .033), (W - .11, .09, .005), 'jar', 0); box('rackt', (0, -DP + .125, z + .037), (W - .11, .011, .007), 'chrome', .002)
            if food:
                z = z0 + .07; bottle((-.20, -DP + .082, z), .25, .036, 'milk', 'red'); bottle((-.11, -DP + .082, z), .25, .036, 'milk', 'grn'); bottle((-.02, -DP + .082, z), .27, .036, 'juice', 'white'); bottle((.08, -DP + .082, z), .22, .032, 'sauce', 'white'); bottle((.18, -DP + .082, z), .26, .036, 'grn', 'white', .4); z = z0 + .37
                for k in range(7): mb = MB(); mb.lathe((-.22 + .052 * k, -DP + .082, z), (-.22 + .052 * k, -DP + .082, z + .06), [(0, .006), (.008, .018), (.024, .0235), (.042, .017), (.055, .004)], M['egg'], 20); mb.obj('egg')
                bottle((.17, -DP + .082, z), .13, .03, 'sauce', 'brass', .8); [bottle((x, -DP + .082, z0 + .61), .12, .03, m, 'brass', .85) for x, m in ((-.18, 'mari2'), (-.10, 'sauce'), (.02, 'grn'), (.12, 'mari'))]
        R = Matrix.Translation((W / 2, -DP + .02, 0)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation((-W / 2, DP - .02, 0))
        for o in set(bpy.data.objects) - b4: o.matrix_world = R @ o.matrix_world
        if not rack: L_ = logo((.03, -DP - .0345, zc + .03), .27); L_.matrix_world = R @ L_.matrix_world
        DOORS.append(([o for o in set(bpy.data.objects) - b4], ang))
    door_(.06 + .04, ZF, door, True); door_(ZF, H, fdoor, False)
    if food:
        q = RS(4); bz = .37
        for i, (m, x, y, h) in enumerate((('food_apple_01', -.20, -.40, .075), ('food_apple_01', -.12, -.41, .072), ('food_pomegranate_01', -.02, -.38, .09), ('lemon', .07, -.42, .055), ('lemon', .13, -.41, .055), ('food_apple_01', .20, -.39, .076), ('yellow_onion', -.17, -.31, .07), ('food_avocado_01', .05, -.30, .07), ('sweet_potato', .16, -.29, .07))): model(m, (x, y, bz), h, q.uniform(0, 6))
        z = .624; model('food_pears_asian_01', (-.20, -.36, z), .08, 1); model('food_apple_01', (-.12, -.40, z), .075, 2); model('bananas', (.12, -.34, z), w=.24, rz=.6); model('food_kiwi_01', (-.03, -.42, z), .05, 1); model('food_lime_01', (.01, -.38, z), .05, 3)
        z = .824; model('wooden_bowl_01', (-.12, -.33, z), w=.20); model('food_pomegranate_01', (-.15, -.33, z + .03), .085, 1); model('food_lychee_01', (-.08, -.35, z + .05), .04, 2); model('lemon', (-.10, -.29, z + .05), .055, 2); model('brass_pot_01', (.13, -.33, z), .13, 1)
        z = 1.014; [steel_dabba((x, -.33, z), r, h) for x, r, h in ((-.19, .055, .085), (-.06, .06, .10), (.09, .065, .07), (.21, .045, .11))]
    # the back: pipes, wires, compressor
    P = coil_path(); mb = MB(); mb.tube(P, .0046, M['coil'], 10); [mb.cyl((x, .029, .37), (x, .029, 1.585), .0012, M['coil'], 5) for x in np.linspace(-.26, .26, 33)]; mb.tube([P[-1], (P[-1][0], .022, .34), (P[-1][0] * .7, -.05, .29), (.10, -.10, .25)], .0046, M['coil'], 10); mb.tube([P[0], (-.285, .022, 1.55), (-.29, .020, 1.0), (-.285, .012, .36), (-.22, -.05, .30), (-.13, -.11, .27)], .0052, M['hotcop'], 10)
    for x in (-.265, .265): mb.box((x, .012, 1.0), (.012, .03, 1.26), M['black'])
    mb.obj('coils'); compressor((-.05, -.13, .06), cut)
    return [o for o in bpy.data.objects if o not in before]
def steel_dabba(c, r, h):
    mb = MB(); x, y, z = c; mb.lathe((x, y, z), (x, y, z + h), [(0, r * .96), (.003, r), (h * .78, r), (h * .78, r * 1.035), (h * .96, r * 1.035), (h, r * .96)], M['steel'], 40); mb.lathe((x, y, z + h), (x, y, z + h + .016), [(0, r * .14), (.008, r * .12), (.016, r * .17)], M['steel'], 20); return mb.obj('dabba')
def compressor(c, cut=False, s=1.):
    x, y, z = c; mb = MB(); arc = (math.radians(-20), math.radians(200)) if cut else None; pr = [(0, .055), (.006, .078), (.02, .088), (.075, .092), (.078, .097), (.086, .097), (.089, .092), (.13, .084), (.155, .062), (.168, .03), (.171, .002)]
    mb.lathe((x, y, z + .02), (x, y, z + .20), pr, M['black'], 48, arc=arc); mb.box((x, y, z + .008), (.24, .15, .006), M['steel']); [mb.cyl((x + a, y + b, z), (x + a, y + b, z + .024), .012, M['rubber']) for a in (-.1, .1) for b in (-.055, .055)]
    mb.tube([(x - .05, y + .05, z + .16), (x - .06, y + .07, z + .20), (x - .09, y + .06, z + .22), (x - .12, y + .03, z + .22)], .0052, M['hotcop'], 12); mb.tube([(x + .06, y + .05, z + .14), (x + .09, y + .08, z + .16), (x + .15, y + .05, z + .19), (x + .20, y - .02, z + .21)], .0052, M['coldcop'], 12)
    if not cut: mb.box((x + .10, y + .01, z + .09), (.045, .07, .07), M['dark'])
    return mb.obj('comp')
