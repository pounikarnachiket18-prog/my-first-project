"""The one aircraft of the film (the yellow bush plane), with wheels that turn, a working stick, and the pilot on board."""
from base import *
import yellow
GEN_ = HERE + "/assets/gen/"
SEAT = (-.12, .0, -.17)            # hip joint; he sits in the middle so both windows are free
def softdisc(o):
    """thinner propeller blur: the painted tips must not read as a solid hoop."""
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == 'MATH' and n.operation in ('MULTIPLY', 'ADD') and not n.inputs[1].links:
            v = n.inputs[1].default_value
            if n.operation == 'MULTIPLY' and abs(v - .16) < 1e-4: n.inputs[1].default_value = .012
            if n.operation == 'ADD' and abs(v - .12) < 1e-4: n.inputs[1].default_value = .05
        if n.type == 'MIX':
            for q in n.inputs:
                if q.type == 'RGBA' and not q.links and q.default_value[0] > .5: q.default_value = (.12, .09, .07, 1)
class Plane:
    def __init__(s, pilot=True, blur=True, inside=False):
        s.C, s.root = yellow.build("YELLOW"); s.root.rotation_mode = 'QUATERNION'; O = bpy.data.objects; s.prop = O["YELLOW_prop"]; s.blades = O["YELLOW_blades"]; s.disc = O["YELLOW_disc"]; softdisc(s.disc); s.ph = 0.
        for n in ("YELLOW_tyres", "YELLOW_hubs"):                                       # wheels were one mesh each: split them so they can turn
            o = O[n]; me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); c = np.array([p.center for p in me.polygons]); mt = me.materials[0]; F = [tuple(p.vertices) for p in me.polygons]; sel = [np.hypot(c[:, 0] - .86, c[:, 2] + 1.22) < .30, np.hypot(c[:, 0] + 4.38, c[:, 2] + .40) < .13]; keep = ~(sel[0] | sel[1])
            for w, ctr in ((0, Vector((.86, 0, -1.22))), (1, Vector((-4.38, 0, -.40)))):
                e = O.get(f"axle{w}") or empty(f"axle{w}", s.C, s.root); e.rotation_mode = 'XYZ'; e.location = ctr; f = [F[i] for i in np.where(sel[w])[0]]
                if f: q = mesh(f"{n}_{w}", [tuple(v - np.array(ctr)) for v in co], f, mt, s.C); q.parent = e
            f = [F[i] for i in np.where(keep)[0]]
            if f: q = mesh(n + "_rest", [tuple(v) for v in co], f, mt, s.C); q.parent = s.root
            O.remove(o)
        k = M("tread", (.022, .022, .024), .85); hb = M("hubcap", (.75, .50, .04), .35, Coat_Weight=.4).m
        for g in (1, -1): B = Batch(f"cap{g}", hb, s.C); B.ball((0, g * 1.120, 0), .125, 28, 10, (1, .28, 1)); q = B.done(); q.parent = O["axle0"]; B = Batch(f"bolts{g}", M("bolt", (.6, .6, .62), .3, 1.).m, s.C); [B.ball((.085 * math.cos(a), g * 1.146, .085 * math.sin(a)), .011, 8, 6) for a in np.linspace(0, 2 * np.pi, 7)[:-1]]; q = B.done(); q.parent = O["axle0"]; B = Batch(f"blk{g}", k.m, s.C); [B.box((.268 * math.cos(a), g * 1.06 + y, .268 * math.sin(a)), (.012, .055, .028), Matrix.Rotation(-a, 3, 'Y')) for i, a in enumerate(np.linspace(0, 2 * np.pi, 41)[:-1]) for y in ((-.045, .045) if i % 2 else (0.,))]; q = B.done(); q.parent = O["axle0"]
        s.axles = [O["axle0"], O["axle1"]]; s.man = None
        if pilot:
            with bpy.data.libraries.load(GEN_ + "aviator.blend") as (a, b): b.collections = a.collections
            col = b.collections[0]; s.C.children.link(col); s.man = next(o for o in col.objects if o.type == 'MESH' and o.name.startswith("AVIATOR")); s.slr = next(o for o in col.objects if o.type == 'EMPTY'); s.man.parent = s.root; s.man.location = SEAT; s.man.rotation_euler = (0, 0, math.pi / 2); s.slr.parent = s.root; s.slr.rotation_mode = 'QUATERNION'; s.clip = dict(np.load(GEN_ + "aviator.npz")); s.flash = next((m for m in bpy.data.materials if m.name.startswith("slr_flash")), None)
            for q in ("YELLOW_cabin", "YELLOW_dash"): O.remove(O[q])
            tan = M("seatc", (.20, .095, .045), .55, Coat_Weight=.15); tan.bump(tan.noise(60, 4, tan.coord()), .3, .003); B = Batch("seat", tan.m, s.C); x, y, z = SEAT; B.box((x - .02, 0, z - .125), (.44, .42, .10)); B.box((x - .235, 0, z + .20), (.09, .42, .62), Matrix.Rotation(-.10, 3, 'Y')); B.box((-1.3, 0, -.16), (.5, .6, .24)); q = B.done(); q.parent = s.root; b = q.modifiers.new("b", 'BEVEL'); b.width = .03; b.segments = 3
            dk = M("dashm", (.020, .020, .022), .55).m; B = Batch("dash", dk, s.C); B.box((.70, 0, .06), (.05, .76, .24)); B.box((.76, 0, .19), (.20, .72, .025)); sx, sy, sz = SEAT[0] + .40, .075, SEAT[2] + .185; B.path([(.30, 0, -.58), (.31, .03, -.30), (sx, sy, sz - .06), (sx, sy, sz + .055)], .012, 10); B.tube((sx, sy, sz - .055), (sx, sy, sz + .065), .019, None, 14); B.path([(.55, -.20, -.10), (SEAT[0] + .43, -.20, SEAT[2] + .13)], .008, 8); B.ball((SEAT[0] + .42, -.20, SEAT[2] + .13), .024, 14, 10); q = B.done(); q.parent = s.root
            fc = M("dialf", (.90, .90, .86), .5); fc.set("Emission Color", (1, 1, .95, 1)); fc.set("Emission Strength", .12); B = Batch("dialn", fc.m, s.C)
            for y in np.linspace(-.28, .28, 5): [B.tube((.663, y + .030 * math.sin(a), .08 + .030 * math.cos(a)), (.663, y + .037 * math.sin(a), .08 + .037 * math.cos(a)), .0018, None, 5) for a in np.linspace(-2.3, 2.3, 9)]; a = y * 7 + .4; B.tube((.662, y, .08), (.662, y + .028 * math.sin(a), .08 + .028 * math.cos(a)), .0022, None, 5)
            q = B.done(); q.parent = s.root; O["YELLOW_dials"].data.materials[0] = dk
        s.spin(1.)
    def spin(s, p):
        """p: 0 still .. 1 full speed (only the blurred disc is seen)."""
        s.disc.hide_render = p < .55; s.blades.hide_render = p > .8
    def pose(s, clip, u, loop=False):
        A_ = s.clip[clip]; n = len(A_); v = (u % 1) * n if loop else min(max(u, 0), 1) * (n - 1); i = int(v); f = v - i; j = (i + 1) % n if loop else min(i + 1, n - 1); s.man.data.vertices.foreach_set("co", A_[i] * (1 - f) + A_[j] * f); s.man.data.update(); C_ = s.clip[clip + "_cam"]; a, b = Matrix(C_[i].tolist()), Matrix(C_[j].tolist()); on = clip in ("raise", "shoot", "shock"); [setattr(o, 'hide_render', not on) for o in s.slr.children]
        if on: W = Matrix.Translation(SEAT) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ a.lerp(b, f); s.slr.location = W.translation; s.slr.rotation_quaternion = W.to_quaternion()
        s.slrM = s.slr.matrix_basis
    def put(s, p, yaw, pitch=0., bank=0., prop=None, roll=0.):
        """yaw from +x counter-clockwise, nose-up pitch, bank + = left wing down (radians). prop: blade angle, roll: metres rolled on the wheels."""
        R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pitch, 3, 'Y') @ Matrix.Rotation(-bank, 3, 'X'); s.root.location = p; s.root.rotation_quaternion = R.to_quaternion(); s.R = R; s.p = Vector(p)
        if prop is not None: s.prop.rotation_euler = (prop, 0, 0)
        s.axles[0].rotation_euler = (0, roll / .27, 0); s.axles[1].rotation_euler = (0, roll / .10, 0)
    def w(s, v): return s.p + s.R @ Vector(v)
