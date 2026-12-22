"""People: direction-based posing on the MakeHuman 'game_engine' rig. Rig faces -Y, left hand is +X."""
from kit import *
import numpy as np
D2R = math.pi / 180
def fwd(a, out=0., side=1):
    """Unit vector: a=0 hangs down, 90 = straight ahead; out = degrees away from the body, side +1 left."""
    a *= D2R; o = out * D2R; return Vector((side * math.sin(o), -math.sin(a) * math.cos(o), -math.cos(a) * math.cos(o)))
class Rig:
    def __init__(s, name):
        s.o = bpy.data.objects[name + "_rig"]; s.b = s.o.data.bones; s.R = {b.name: b.matrix_local.copy() for b in s.b}; s.par = {b.name: b.parent.name if b.parent else None for b in s.b}; s.order = [b.name for b in s.b]
        for p in s.o.pose.bones: p.rotation_mode = 'QUATERNION'
    def solve(s, dirs, pre=None):
        """dirs: bone -> wanted direction of the bone axis in armature space. Returns basis quaternions and posed matrices."""
        P = {}; Q = {}
        for n in s.order:
            p = s.par[n]; M0 = (P[p] @ s.R[p].inverted() @ s.R[n]) if p else s.R[n].copy(); M1 = M0
            if n in dirs and dirs[n] is not None:
                y = M0.to_3x3().col[1].normalized(); q = y.rotation_difference(Vector(dirs[n]).normalized()); rot = q.to_matrix()
                if pre and n in pre: rot = Matrix.Rotation(pre[n], 3, Vector(dirs[n]).normalized()) @ rot
                M1 = (rot @ M0.to_3x3()).to_4x4(); M1.translation = M0.translation
            P[n] = M1; Q[n] = (M0.inverted() @ M1).to_quaternion()
        return P, Q
    def key(s, Q, f, names):
        for n in names:
            pb = s.o.pose.bones[n]; q = Q[n]
            if q.dot(pb.rotation_quaternion) < 0: q = -q
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    def ik(s, P, side, target, pole):
        """Two-bone arm solution from posed shoulder to the target wrist point; returns directions."""
        a = P[f"upperarm_{side}"].translation; l1 = (s.R[f"lowerarm_{side}"].translation - s.R[f"upperarm_{side}"].translation).length; l2 = (s.R[f"hand_{side}"].translation - s.R[f"lowerarm_{side}"].translation).length; d = Vector(target) - a; L = min(d.length, (l1 + l2) * .995); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); pl = Vector(pole); pl = (pl - u * pl.dot(u)).normalized(); e = a + u * x + pl * h; return (e - a).normalized(), (a + u * L - e).normalized()
def spine(lean, side=0., twist=0.):
    v = fwd(180 - lean); v.x += math.sin(side * D2R); return {n: v for n in ("spine_01", "spine_02", "spine_03")}
FING = [f"{f}_{i}_" for f in ("index", "middle", "ring", "pinky") for i in ("01", "02", "03")]
def curl(P, s, side, amt, dirs, handdir, palm):
    """Curl the fingers from the hand direction towards the palm normal."""
    h = Vector(handdir).normalized(); p = Vector(palm); p = (p - h * p.dot(h)).normalized()
    for f in ("index", "middle", "ring", "pinky"):
        for i, k in (("01", .9), ("02", 1.9), ("03", 2.5)): a = amt * k * D2R; dirs[f"{f}_{i}_{side}"] = h * math.cos(a) + p * math.sin(a)

def load_people(names):
    with bpy.data.libraries.load(GEN + "people.blend") as (a, b): b.collections = [n for n in a.collections if n in names]
    C = coll("PEOPLE")
    for c in b.collections: C.children.link(c)
    return C

def run_dirs(ph, w):
    """ph run phase, w 1=running 0=stopped, arms half raised."""
    D = {}; A = 2 * math.pi * ph
    for side, sg, o in (("l", 1, 0.), ("r", -1, math.pi)):
        a = A + o; th = 14 + 44 * math.sin(a); kn = 18 + 78 * max(0, math.sin(a + 1.9)) ** 1.3 + 12 * max(0, math.sin(a)); th0, kn0 = ((16, 10) if sg > 0 else (-14, 8)); th = th * w + th0 * (1 - w); kn = kn * w + kn0 * (1 - w)
        D[f"thigh_{side}"] = fwd(th, 5 + 4 * (1 - w), sg); D[f"calf_{side}"] = fwd(th - kn, 3, sg); ft = 84 + (th - kn) * .55 * w; D[f"foot_{side}"] = fwd(ft - 22, 6, sg); D[f"ball_{side}"] = fwd(min(94, ft + 6), 6, sg)
        ar = -34 * math.sin(a); ua = fwd(ar - 4, 16, sg) * w + fwd(14 + 4 * sg, 36, sg) * (1 - w); la = fwd(ar + 82, -8, sg) * w + fwd(74 + 10 * sg, 22, sg) * (1 - w); D[f"upperarm_{side}"] = ua; D[f"lowerarm_{side}"] = la; D[f"hand_{side}"] = la * .8 + fwd(ar + 92, 0, sg) * .2 if w > .5 else la + Vector((0, 0, .15))
    D.update(spine(17 * w + 3)); D["neck_01"] = fwd(180 - 8 * w - 6); D["head"] = fwd(180 + 6 * (1 - w)); return D

def animate_owner(f0, f1):
    from choreo import FPS, owner_xy, ypos
    r = Rig("OWNER"); r.o.rotation_mode = 'XYZ'; names = [n for n in r.order if any(n.startswith(q) for q in ("spine", "neck", "head", "thigh", "calf", "foot", "ball", "upper", "lower", "hand"))]
    for f in range(f0, f1 + 1):
        t = f / FPS; w = float(np.clip((1.30 - t) / .36, 0, 1)); w = w * w * (3 - 2 * w); ph = min(t, 1.2) * 1.62 + .12; D = run_dirs(ph, w)
        q = float(np.clip((t - 1.12) / .28, 0, 1)); q = q * q * (3 - 2 * q)      # hands go to his head
        for side, sg in (("l", 1), ("r", -1)):
            for n, v in (("upperarm", fwd(100, 42, sg)), ("lowerarm", Vector((-.75 * sg, .25, .62))), ("hand", Vector((-.85 * sg, .2, .45)))): D[f"{n}_{side}"] = Vector(D[f"{n}_{side}"]).normalized().lerp(v.normalized(), q)
        P, Q = r.solve(D); r.key(Q, f, names); lo = min((P[n] @ Vector((0, r.b[n].length, 0))).z for n in ("ball_l", "ball_r")); lo = min(lo, min(P[n].translation.z for n in ("foot_l", "foot_r")) - .07)
        x, y = owner_xy(t); pl = ypos(t); h0 = math.atan2(2.6, 3.6); h1 = math.atan2(pl[0] - x, pl[1] - y); h = h0 * w + h1 * (1 - w); hop = .05 * w * abs(math.sin(2 * math.pi * ph)); r.o.location = (x, y, -lo + .012 + hop); r.o.rotation_euler = (0, 0, math.pi - h); r.o.keyframe_insert("location", frame=f); r.o.keyframe_insert("rotation_euler", frame=f)

def stand(name, loc, h, pose=0):
    r = Rig(name); r.o.rotation_mode = 'XYZ'; D = {}
    for side, sg in (("l", 1), ("r", -1)):
        D[f"thigh_{side}"] = fwd(4 * sg, 5, sg); D[f"calf_{side}"] = fwd(4 * sg - 4, 3, sg)
        if pose == 0: D[f"upperarm_{side}"] = fwd(8, 10, sg); D[f"lowerarm_{side}"] = fwd(24, 2, sg); D[f"hand_{side}"] = fwd(28, 0, sg)
        else:
            up = side == "r"; D[f"upperarm_{side}"] = fwd(120 if up else 10, 30 if up else 12, sg); D[f"lowerarm_{side}"] = fwd(165 if up else 40, 4, sg); D[f"hand_{side}"] = fwd(168 if up else 44, 0, sg)
    P, Q = r.solve(D); 
    for n in D: r.o.pose.bones[n].rotation_quaternion = Q[n]
    r.o.location = loc; r.o.rotation_euler = (0, 0, math.pi - math.radians(h)); return r

# ------------------------------------------------------------- gunner and chase pilot
def helmet(name, rig, C, pilot=False):
    lea = bpy.data.materials.get("helmet_leather")
    if not lea:
        k = M("helmet_leather", (.085, .026, .014), .42, Coat_Weight=.15); n = k.noise(28, 6, k.coord(), .65); k.base(k.mix(n, (.05, .014, .008, 1), (.13, .043, .022, 1))); k.bump(n, .35, .01); lea = k.m
    web = bpy.data.materials.get("webbing") or webbing(); blk = bpy.data.materials.get("phone_black") or M("phone_black", (.018, .018, .02), .38).m; brs = bpy.data.materials.get("buckle") or M("buckle", (.62, .42, .13), .3, 1.).m
    hb = rig.b["head"]; c = Vector((0, hb.head_local.y - .012, hb.head_local.z + .115)); out = []
    b = Batch(name + "_helm", lea, C); n, m = 40, 22; V = []; F = []
    for j in range(m + 1):
        ph = math.pi * .80 * j / m
        for i in range(n):
            t = 2 * math.pi * i / n; x = .094 * math.sin(ph) * math.cos(t); y = .119 * math.sin(ph) * math.sin(t); z = .128 * math.cos(ph)
            if y < -.052 and z < .035: x *= 1.0; y = max(y, -.075); z = max(z, .030)      # open at the face
            seam = 1 + .010 * math.exp(-(x / .006) ** 2) + .008 * math.exp(-((abs(x) - .058) / .005) ** 2); V.append(c + Vector((x * seam, y * seam + .006, z * seam)))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; b.add(V, F); out.append(b.done())
    b = Batch(name + "_strap", web, C); R1 = [c + Vector((.0975 * math.cos(t), .124 * math.sin(t) + .006, .028 - .018 * math.sin(t) + dz)) for dz in (-.013, .013) for t in np.linspace(0, 2 * math.pi, 41)[:-1]]; b.add(R1, [(i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i) for i in range(40)]); o = b.done(); s = o.modifiers.new("s", 'SOLIDIFY'); s.thickness = .005; s.offset = 1; out.append(o)
    b = Batch(name + "_buck", brs, C); q = c + Vector((.022, .132, .010)); w = .016
    for a, e in (((-w, 0, -w), (w, 0, -w)), ((w, 0, -w), (w, 0, w)), ((w, 0, w), (-w, 0, w)), ((-w, 0, w), (-w, 0, -w))): b.tube(q + Vector(a), q + Vector(e), .0028, n=6)
    out.append(b.done()); b = Batch(name + "_phones", blk, C)
    for sd in (1, -1): b.tube(c + Vector((sd * .086, .008, -.030)), c + Vector((sd * .112, .008, -.030)), .043, .040, n=24); b.tube(c + Vector((sd * .112, .008, -.030)), c + Vector((sd * .122, .008, -.030)), .030, .022, n=20); b.path([c + Vector((sd * .108, .04, -.05)), c + Vector((sd * .09, .085, -.10)), c + Vector((sd * .05, .10, -.17))], .006, 6)
    out.append(b.done()); b = Batch(name + "_gog", blk, C)
    for sd in (1, -1): b.ball(c + Vector((sd * .035, -.108, .015)), .034, 14, 8, (1, .45, .85))
    out.append(b.done())
    for o in out: head_bind(o, rig)
def head_bind(o, rig, bone="head"):
    g = o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)), 1., 'REPLACE'); m = o.modifiers.new("arm", 'ARMATURE'); m.object = rig.o; o.parent = rig.o
def webbing():
    k = M("webbing", (.42, .33, .19), .88); w = k.math('SINE', k.math('MULTIPLY', k.node("SeparateXYZ", {0: k.coord()}).outputs[2], 900.), 0.); n = k.noise(35, 4, k.coord()); k.base(k.mix(n, (.33, .25, .135, 1), (.52, .42, .26, 1))); k.bump(w, .3, .002); return k.m

def strap(name, pts, w, rig, target, C, mat, bone="spine_02"):
    """Ribbon laid on the jersey: follows the torso bones, then shrink-wrapped to the cloth."""
    from scipy.interpolate import CubicSpline
    p = np.array(pts, float); u = np.linspace(0, 1, len(p)); q = CubicSpline(u, p)(np.linspace(0, 1, 34)); V = []; 
    for i in range(34): d = q[min(i + 1, 33)] - q[max(i - 1, 0)]; nrm = np.array([0, 1., 0]) if q[i][1] > .02 else np.array([0, 0, 1.]); s = np.cross(d, nrm); s /= np.linalg.norm(s) + 1e-9; V += [q[i] + s * w * k for k in (-.5, -.17, .17, .5)]
    o = mesh(name, V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(33) for j in range(3)], mat, C)
    gs = {b: o.vertex_groups.new(name=b) for b in ("spine_01", "spine_02", "spine_03")}; z = [rig.R[b].translation.z for b in ("spine_01", "spine_02", "spine_03")]
    for i, v in enumerate(V): 
        t = np.interp(v[2], z, [0, 1, 2]); a = int(min(t, 1.999)); gs[("spine_01", "spine_02", "spine_03")[a]].add([i], 1 - (t - a), 'REPLACE'); gs[("spine_01", "spine_02", "spine_03")[a + 1]].add([i], t - a, 'REPLACE') if t > a else 0
    m = o.modifiers.new("arm", 'ARMATURE'); m.object = rig.o; o.parent = rig.o; m = o.modifiers.new("sw", 'SHRINKWRAP'); m.target = target; m.wrap_mode = 'ABOVE_SURFACE'; m.offset = .007; m = o.modifiers.new("sol", 'SOLIDIFY'); m.thickness = .004; m.offset = 1; return o

def scarf(C, rig, root_loc):
    """Neck wrap plus two loose tails streaming aft; the Wave modifiers run on scene time."""
    k = M("scarf", (.50, .42, .27), .9, Sheen_Weight=.3); uv = k.coord("UV"); s = k.node("SeparateXYZ", {0: uv}); band = k.math('MULTIPLY', k.math('GREATER_THAN', s.outputs[0], .90), k.math('GREATER_THAN', k.math('FRACT', k.math('MULTIPLY', s.outputs[0], 28.)), .45)); k.base(k.mix(band, k.mix(k.noise(30, 4, k.coord()), (.40, .32, .19, 1), (.58, .49, .32, 1)), (.45, .05, .02, 1))); nb = rig.b["neck_01"]; z = nb.head_local.z + .066; y = nb.head_local.y
    b = Batch("scarf_neck", k.m, C)
    for i in range(3): b.path([Vector(((.088 + .010 * i) * math.cos(t), y + .004 + (.090 + .008 * i) * math.sin(t), z - .022 * i + .012 * math.sin(2 * t + i))) for t in np.linspace(0, 2 * math.pi, 25)], .020, 8)
    o = b.done(); head_bind(o, rig, "neck_01"); outs = []
    for q, (L, dz, dy) in enumerate(((.52, .0, .0), (.46, -.045, .03))):
        n = 40; V = []; U = []
        for i in range(n + 1): u = i / n; w = .052 * (1 - .15 * u) * (1 + .15 * math.sin(6 * u)); [(V.append((u * L, dy * u + .012 * math.sin(9 * u + q) * u, dz * u + (j / 4 - .5) * 2 * w * (.55 + .45 * u) - .10 * u * u)), U.append((u, j / 4))) for j in range(5)]
        m = mesh(f"scarf_tail{q}", V, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(n) for j in range(4)], k.m, C, uvs=U); g = m.vertex_groups.new(name="free")
        for i, v in enumerate(V): g.add([i], min(1, (v[0] / L) ** 1.1 * 1.15), 'REPLACE')
        for (h, wd, sp, ax) in ((.055, .26, .085, 'Y'), (.022, .11, .13, 'Y')):
            wv = m.modifiers.new("wave", 'WAVE'); wv.use_x = True; wv.use_y = False; wv.use_normal = True; wv.use_normal_x = False; wv.use_normal_z = False; wv.use_normal_y = True; wv.height = h; wv.width = wd; wv.narrowness = 6 if wd > .2 else 12; wv.speed = sp * (1 + .13 * q); wv.time_offset = -400 - 37 * q; wv.vertex_group = "free"
        s_ = m.modifiers.new("s", 'SOLIDIFY'); s_.thickness = .006; ss = m.modifiers.new("ss", 'SUBSURF'); ss.levels = 1; ss.render_levels = 1; outs.append(m)
    return outs

def gun(C):
    """Period-style flexible gun, muzzle along +X, origin at the grip."""
    k = M("gunmetal", (.045, .048, .052), .32, .85); k.rough(k.math('ADD', k.math('MULTIPLY', k.noise(60, 4, k.coord()), .3), .2)); gm = k.m; wd = M("gunwood", (.10, .045, .02), .5).m; r = empty("GUN_root", C); b = Batch("gun_m", gm, C, True, 30)
    b.box((.12, 0, .02), (.46, .055, .085)); b.tube((.34, 0, .03), (.88, 0, .03), .0145, .012, 12); b.tube((.34, 0, .03), (.58, 0, .03), .024, n=12); b.tube((.86, 0, .03), (.93, 0, .03), .018, .026, 12); b.tube((.33, 0, -.012), (.72, 0, -.012), .009, n=8); b.box((.84, 0, .058), (.012, .006, .03)); b.box((.02, 0, .075), (.02, .03, .03))
    for i in range(6): b.tube((.37 + i * .035, 0, .03), (.38 + i * .035, 0, .03), .029, n=12)
    b.tube((.70, 0, .0), (.62, .07, -.10), .006, n=6); b.tube((.70, 0, .0), (.62, -.07, -.10), .006, n=6); b.box((-.12, 0, -.0), (.04, .05, .07)); b.done().parent = r
    b = Batch("gun_mag", gm, C, True, 30)       # curved top magazine
    for i in range(7): a = i / 6; b.box((.20 + .06 * a * a, 0, .085 + .026 * i), (.075, .030, .030), Matrix.Rotation(.30 * a, 3, 'Y'))
    m = b.done(); m.parent = r; b = Batch("gun_w", wd, C); b.box((-.03, 0, -.07), (.045, .035, .12), Matrix.Rotation(.3, 3, 'Y')); b.box((-.24, 0, -.02), (.24, .042, .085)); b.done().parent = r; return r

def flash_mat():
    m = bpy.data.materials.get("flash")
    if m: return m
    k = M("flash"); g = k.node("TexGradient", gradient_type='SPHERICAL') ; k.link(k.coord("Object"), g.inputs[0]); e = k.node("Emission", {"Strength": 7.}); n = k.noise(4, 4, k.coord()); a = k.math('MULTIPLY', k.math('POWER', g.outputs[1], 1.2), k.math('ADD', .4, n), clamp=True); k.link(k.ramp(a, [(0, (1, .20, .02)), (.35, (1, .5, .12)), (.7, (1, .85, .5))]), e.inputs[0]); t = k.node("BsdfTransparent"); mx = k.node("MixShader"); k.link(k.math('MULTIPLY', a, 2.2, clamp=True), mx.inputs[0]); k.link(t.outputs[0], mx.inputs[1]); k.link(e.outputs[0], mx.inputs[2]); k.link(mx.outputs[0], k.out.inputs[0]); return k.m
def flash(name, C, parent, loc, size, windows, f0, f1, rate=2, axis='X', seed=1, stretch=2.4):
    """Star of crossed cards scaled up on alternating frames inside the firing windows."""
    b = Batch(name, flash_mat(), C, False); 
    gs = np.random.default_rng(seed + 50)
    for i in range(16):      # thin spikes, no round glow ball
        d = Vector(gs.normal(0, 1, 3)).normalized(); w = d.cross(Vector(gs.normal(0, 1, 3))).normalized() * .085; L = gs.uniform(.45, 1.); b.add([w, -w, d * L], [(0, 1, 2)])
    b.ball((0, 0, 0), .20, 10, 6); o = b.done(); o.parent = parent; o.location = loc; o.visible_shadow = False; g = np.random.default_rng(seed)
    for f in range(f0, f1 + 1):
        t = f / 30; on = any(a <= t <= z for a, z in windows) and (f + seed) % (rate + 1) != 0; s = size * g.uniform(.6, 1.15) if on else 0.0001; o.scale = (s * stretch, s, s); o.rotation_euler = (g.uniform(0, 3), 0, 0); o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    return o

SEAT = Vector((-1.50, -.06, 0)); PEL = .37      # gunner hips in chase coordinates
def animate_gunner(root, f0, f1):
    from choreo import FPS, FIRE_GUNNER, curve, smooth, ypos, chase
    C = coll("GUNNER_KIT"); r = Rig("GUNNER"); r.o.parent = root; r.o.rotation_mode = 'XYZ'; r.o.rotation_euler = (0, 0, math.pi); base = SEAT + Vector((0, 0, PEL - r.R["pelvis"].translation.z)); r.o.location = base; helmet("gh", r, C); web = bpy.data.materials["webbing"]; cloth = [o for o in bpy.data.collections["GUNNER"].all_objects if "casualsuit" in o.name][0]
    # gloves
    bm = [o for o in bpy.data.collections["GUNNER"].all_objects if o.name.startswith("GUNNER_body")][0]; gl = M("gloves", (.075, .026, .014), .55).m; bm.data.materials.append(gl); gi = {g.index for g in bm.vertex_groups if g.name.startswith(("hand_", "index_", "middle_", "ring_", "pinky_", "thumb_")) and g.name[-2:] in ("_l", "_r")}; hv = {v.index for v in bm.data.vertices if sum(g.weight for g in v.groups if g.group in gi) > .45}
    for p in bm.data.polygons:
        if all(v in hv for v in p.vertices): p.material_index = len(bm.data.materials) - 1
    zt = r.R["neck_01"].translation.z; zw = r.R["spine_01"].translation.z - .02; bk = .155
    for sd in (1, -1):     # shoulder straps, front hidden end -> over shoulder -> waist at the back
        strap(f"strap{sd}", [(sd * .10, -.10, zt - .16), (sd * .105, -.02, zt - .005), (sd * .10, .09, zt - .05), (sd * .085, bk, zt - .20), (sd * .10, bk, zt - .36), (sd * .135, .10, zw - .02)], .043, r, cloth, C, web); b = Batch(f"adj{sd}", bpy.data.materials["buckle"], C); q = Vector((sd * .092, .163, zt - .245)); [b.tube(q + Vector(a), q + Vector(e), .004, n=6) for a, e in (((-.028, 0, -.016), (.028, 0, -.016)), ((-.028, 0, .016), (.028, 0, .016)), ((-.028, 0, -.016), (-.028, 0, .016)), ((.028, 0, -.016), (.028, 0, .016)))]; o = b.done(); head_bind(o, r, "spine_03"); m = o.modifiers.new("sw", 'SHRINKWRAP'); m.target = cloth; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE'; m.offset = .013
    strap("belt", [(.17 * math.cos(t), .02 + .15 * math.sin(t), zw - .03) for t in np.linspace(-.5, math.pi + .5, 9)], .05, r, cloth, C, web); tails = scarf(C, r, base)
    for o in tails: o.parent = root; o.rotation_mode = 'XYZ'
    G = gun(C); G.parent = root; G.rotation_mode = 'QUATERNION'; G.scale = (.74,) * 3; fl = flash("gunflash", C, G, (1.02, 0, .03), .27, [FIRE_GUNNER], f0, f1, seed=2, stretch=1.8); fl.location.x = 1.12
    names = [n for n in r.order if n.startswith(("spine", "neck", "head", "upper", "lower", "hand", "thigh", "calf", "index", "middle", "ring", "pinky"))]
    # keys: t, gun up amount, gun x, y, z (grip, chase coords), barrel azimuth (0=+Y left, + toward nose), barrel elevation, head yaw, head pitch, reload reach, lean
    K = smooth(curve([(13, 0, -1.30, .20, .30, 25, 5, 4, 14, 0, 6), (17.6, 0, -1.30, .20, .30, 25, 5, 2, 12, 0, 6), (18.5, .8, -1.25, .22, .50, 24, 46, 6, 14, 0, 5), (20.6, .9, -1.235, .22, .54, 22, 50, 8, 15, 0, 4), (21.2, 1, -1.225, .24, .60, 20, 40, 9, 16, 0, 3), (22.1, 1, -1.225, .24, .60, 20, 40, 9, 16, 0, 3), (22.5, 1, -1.22, .22, .57, 24, 48, 26, -2, 0, 5), (23.6, 1, -1.22, .22, .57, 24, 50, 30, -6, .1, 6), (24.3, 1, -1.21, .20, .60, 26, 54, 28, -8, .5, 6), (24.9, 1, -1.20, .19, .62, 28, 56, 26, -6, 1, 5), (28.5, 1, -1.20, .19, .62, 28, 56, 22, -4, 1, 5)]), .22)
    for f in range(f0, f1 + 1):
        t = f / FPS; up, gx, gy, gz, ga, ge, hy, hp, rl, ln = K(t); w = lambda q, p: math.sin(2 * math.pi * q * t + p); fire = FIRE_GUNNER[0] <= t <= FIRE_GUNNER[1]; rec = .012 * ((f % 3) - 1) if fire else 0; shiver = .004 * w(7.3, 0) * rl + .003 * w(9.1, 1) * rl
        gp = Vector((gx - .10 + .010 * w(.31, 1), gy - rec, gz + .24 + .010 * w(.43, 0) - abs(rec) * .5 + shiver)); a = (ga + 1.2 * w(.37, 2)) * D2R; e = (ge + 1.5 * w(.29, 0) + rec * 60) * D2R; bd = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); zup = Vector((0, 0, 1)); yy = zup.cross(bd).normalized(); zz = bd.cross(yy); GM = Matrix((bd, yy, zz)).transposed(); G.location = gp; q = GM.to_quaternion(); q = -q if q.dot(G.rotation_quaternion) < 0 else q; G.rotation_quaternion = q; G.keyframe_insert("location", frame=f); G.keyframe_insert("rotation_quaternion", frame=f)
        loc = lambda v: Matrix.Rotation(-math.pi, 3, 'Z') @ (Vector(v) - base)       # chase -> armature
        dl = lambda v: Matrix.Rotation(-math.pi, 3, 'Z') @ Vector(v)
        D = spine(ln + 2.0 * w(.27, 0), 2.0 * w(.19, 1)); tx = (4 + 3 * w(.23, 1)) * D2R
        for side, sg in (("l", 1), ("r", -1)): D[f"thigh_{side}"] = fwd(62, 14, sg); D[f"calf_{side}"] = fwd(6, 2, sg)
        yw = -(hy + 3 * w(.21, 0)) * D2R; pt = (hp + 1.5 * w(.33, 1)) * D2R; up_ = Vector((-math.sin(yw) * -math.sin(pt), math.cos(yw) * math.sin(pt), math.cos(pt))); D["neck_01"] = up_ * .5 + Vector((0, -.1, .6)); D["head"] = up_; P, _ = r.solve(D)
        gr = loc(gp + GM @ Vector((-.03, .0, -.06))); fore = loc(gp + GM @ Vector((.30, 0, -.03))); mag = loc(gp + GM @ Vector((.13 + .02 * w(1.9, 0), -.11, .07 + .025 * w(1.3, 1)))); rest_l = loc(SEAT + Vector((-.16, .40, .47))); rest_r = loc(SEAT + Vector((.20, .38, .46)))
        # armature left hand is chase -X (aft): it takes the grip once the gun is up; the right (forward) hand steadies it, then tries the magazine
        tl = rest_l.lerp(gr, min(1, up * 1.15)); fr = rest_r.lerp(fore, min(1, up * 1.15)); tr = fr.lerp(mag, rl); tr += Vector((.004 * w(8.3, 0), .004 * w(7.7, 2), .02 * w(1.1, 0) + .004 * w(9.3, 1))) * rl
        for side, tg, pole in (("l", tl, (.9, .35, -.6)), ("r", tr, (-.9, .25, -.55))): u_, l_ = r.ik(P, side, tg, pole); D[f"upperarm_{side}"] = u_; D[f"lowerarm_{side}"] = l_; hd = (l_ + dl(bd) * .35 * up).normalized(); D[f"hand_{side}"] = hd; curl(P, r, side, 26 + 10 * up - 14 * rl * (side == "r"), D, hd, dl(-zz) if side == "l" else dl(yy))
        P, Q = r.solve(D, {"head": yw * .9, "neck_01": yw * .35}); r.key(Q, f, names)
        nk = P["neck_01"].translation; nw = base + Matrix.Rotation(math.pi, 3, 'Z') @ (nk + Vector((.06, .055, .045)))
        for i, o in enumerate(tails): o.location = nw + Vector((-.02, .02 * i, -.012 * i)); o.rotation_euler = ((8 + 5 * w(.6, i)) * D2R, (-8 + 5 * w(.8, i * 2) + 6 * i) * D2R, math.pi + (6 * w(.5, 1 + i) + 10 - 8 * i) * D2R); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    return r

def seat_pilot(root):
    C = coll("PILOT_KIT"); r = Rig("PILOT"); r.o.parent = root; r.o.rotation_mode = 'XYZ'; r.o.rotation_euler = (0, 0, math.pi / 2); r.o.location = (-.22, 0, -.02 - r.R["pelvis"].translation.z); helmet("ph", r, C, True); D = spine(-4)
    for side, sg in (("l", 1), ("r", -1)): D[f"thigh_{side}"] = fwd(80, 8, sg); D[f"calf_{side}"] = fwd(28, 0, sg); D[f"upperarm_{side}"] = fwd(28, 10, sg); D[f"lowerarm_{side}"] = fwd(70, -14, sg); D[f"hand_{side}"] = fwd(74, -10, sg)
    P, Q = r.solve(D)
    for n in D: r.o.pose.bones[n].rotation_quaternion = Q[n]
    return r
