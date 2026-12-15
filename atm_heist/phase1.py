"""PHASE 1 — ATM ROBBERY (reference 00:00–00:06), 1080x1920, 30 fps, 180 frames.

Run with Blender 5.x:   blender -b --python phase1.py -- [--preview] [--stills 1,30,...] [--frames 1-180]
or with the bpy module: python phase1.py [same args]
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import assets as A          # noqa: E402

FPS = 30
F_END = 180

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in argv
STILLS = None
FRAMES = (1, F_END)
OUT = os.path.join(HERE, "renders", "phase1")
for i, a in enumerate(argv):
    if a == "--stills":
        STILLS = [int(x) for x in argv[i + 1].split(",")]
    if a == "--frames":
        s, e = argv[i + 1].split("-")
        FRAMES = (int(s), int(e))
    if a == "--out":
        OUT = argv[i + 1]

H = A.build_scene(preview=PREVIEW)
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, F_END
rng = random.Random(7)


def T(f):
    return (f - 1) / FPS


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


# ---------------------------------------------------------------- timing ---
T_PULL = 1.00      # truck starts (wheelspin)
T_RIP = 1.73       # ATM rips free of its base
T_STOP = 5.00      # truck stops, chain goes slack
T_SETTLE = 5.35    # ATM drops back flat


def truck_speed(t):
    if t < T_PULL:
        return 0.0
    if t < T_RIP:
        return 0.10 * smooth((t - T_PULL) / 0.25)
    if t < 2.45:
        return lerp(0.10, 1.55, smooth((t - T_RIP) / (2.45 - T_RIP)))
    if t < 4.45:
        return 1.55
    if t < T_STOP:
        return 1.55 * (1 - smooth((t - 4.45) / (T_STOP - 4.45)))
    if t < 5.55:
        # truck rocks back on its springs as the driver lets off -> chain slack
        return -0.75 * math.sin(math.pi * (t - T_STOP) / 0.55)
    return 0.0


def wheel_slip(t):
    """Extra rear-wheel spin (rad/s) during the burnout."""
    if T_PULL <= t < 2.3:
        return 32.0 * smooth((t - T_PULL) / 0.12) * (1 - smooth((t - 1.95) / 0.35))
    return 0.0


# truck displacement table
D = [0.0] * (F_END + 2)
SUB = 8
for f in range(2, F_END + 2):
    d = D[f - 1]
    for k in range(SUB):
        t = T(f - 1) + (k + 0.5) / (FPS * SUB)
        d += truck_speed(t) / (FPS * SUB)
    D[f] = d

# ------------------------------------------------------- ATM pose helpers ---
HW = A.ATM_W / 2 + 0.04          # pivot at the plinth's left bottom edge
pivot, body, root = H["atm_pivot"], H["atm_body"], H["atm_root"]
pivot.location = (-HW, 0, 0)
body.location = (HW, 0, 0)
ANCHOR = A.atm_anchor_local()


def atm_matrix(pos, yaw, tilt):
    Mr = Matrix.Translation((pos.x, pos.y, 0)) @ Matrix.Rotation(yaw, 4, "Z")
    Mp = Matrix.Translation((-HW, 0, 0)) @ Matrix.Rotation(-tilt, 4, "Y")
    Mb = Matrix.Translation((HW, 0, 0))
    return Mr @ Mp @ Mb


def anchor_world(pos, yaw, tilt):
    return atm_matrix(pos, yaw, tilt) @ ANCHOR


def hitch_world(f, home):
    return Vector((home.x - D[f], home.y, 0)) + A.HITCH_LOCAL


# chain length = whole number of link units; truck placed so the chain starts
# with a gentle sag and goes taut just before the rip.
UNITS = 14
LC = UNITS * 2 * A.LINK_PITCH
a0 = anchor_world(A.ATM_HOME, 0.0, 0.0)
# solve truck home x so that |hitch - anchor| == LC exactly at the rip frame
f_rip = int(T_RIP * FPS) + 1
truck_home = Vector(A.TRUCK_HOME)
lo, hi = -12.0, -3.0
tilt_rip = math.radians(4.0)
for _ in range(60):
    mid = (lo + hi) / 2
    truck_home.x = mid
    d = (hitch_world(f_rip, truck_home) - anchor_world(A.ATM_HOME, 0.0, tilt_rip)).length
    if d > LC:
        lo = mid
    else:
        hi = mid
H["truck_root"].location = truck_home

# --------------------------------------------------------- ATM simulation ---
atm_pos = Vector(A.ATM_HOME)
yaw = 0.0
vel = Vector((0, 0, 0))
POSE = {}
for f in range(1, F_END + 1):
    t = T(f)
    # tilt profile
    if t < 1.45:
        tilt = 0.0
    elif t < T_RIP:
        tilt = math.radians(4.0) * smooth((t - 1.45) / (T_RIP - 1.45)) + math.radians(0.6) * math.sin(t * 90)
    elif t < T_STOP:
        k = smooth((t - T_RIP) / 0.32)
        tilt = math.radians(lerp(4.0, 16.0, k)) + math.radians(2.2) * math.sin((t - T_RIP) * 13.0) * k
    else:
        x = (t - T_STOP) / (T_SETTLE - T_STOP)
        last = math.radians(16.0) + math.radians(2.2) * math.sin((T_STOP - T_RIP) * 13.0)
        if x < 1:
            tilt = last * (1 - x) ** 2
        else:
            # small bounce on landing
            y = (t - T_SETTLE)
            tilt = math.radians(2.2) * math.exp(-y * 9) * abs(math.sin(y * 22))
    # yaw: anchor corner leads during the drag, relaxes on settle
    if t < T_RIP:
        yaw_t = 0.0
    elif t < T_STOP:
        yaw_t = math.radians(-9.0) * smooth((t - T_RIP) / 0.8) + math.radians(1.5) * math.sin(t * 7)
    else:
        yaw_t = math.radians(-9.0 + 1.5 * math.sin(T_STOP * 7)) * (1 - smooth((t - T_STOP) / 0.45)) + math.radians(-2)
    yaw = yaw_t
    hw = hitch_world(f, truck_home)
    if t >= T_RIP:
        prev = Vector(atm_pos)
        coast = t > 4.45
        if coast:
            # inertia: the kiosk slides on while the truck brakes -> chain slackens
            atm_pos += vel * (1.0 / FPS)
            vel *= 0.90
        before = Vector(atm_pos)
        for _ in range(6):
            aw = anchor_world(atm_pos, yaw, tilt)
            dv = hw - aw
            ex = dv.length - LC
            if ex > 0:
                dxy = Vector((dv.x, dv.y, 0))
                if dxy.length > 1e-6:
                    atm_pos += dxy.normalized() * ex
        if not coast:
            vel = (atm_pos - prev) * FPS
        else:
            vel += (atm_pos - before) * FPS
    POSE[f] = (Vector(atm_pos), yaw, tilt)
print("D total", D[F_END], "ATM end", POSE[F_END][0], "truck home", truck_home, "LC", LC)

# --------------------------------------------------------------- keyframes ---
truck_root = H["truck_root"]
truck_body = H["truck_body"]
wheels = H["wheels"]
spin = 0.0
for f in range(1, F_END + 1):
    t = T(f)
    truck_root.location = (truck_home.x - D[f], truck_home.y, 0)
    truck_root.keyframe_insert("location", frame=f)
    acc = (truck_speed(t + 0.02) - truck_speed(t - 0.02)) / 0.04
    shake = 0.004 * math.sin(t * 80) if T_PULL <= t < 2.4 else 0.0
    truck_body.rotation_euler = (0.0, 0.012 * acc + shake, 0.0)
    truck_body.location = (0, 0, 0.01 * min(acc, 1.5) * 0.3 + abs(shake) * 0.5)
    truck_body.keyframe_insert("rotation_euler", frame=f)
    truck_body.keyframe_insert("location", frame=f)
    spin += wheel_slip(t) / FPS
    for w in wheels:
        rear = w.location.x > 0
        ang = -D[f] / A.WHEEL_R - (spin if rear else 0.0)
        w.rotation_euler = (0, ang, 0)
        w.keyframe_insert("rotation_euler", frame=f)
    pos, yw, tl = POSE[f]
    root.location = (pos.x, pos.y, 0)
    root.rotation_euler = (0, 0, yw)
    pivot.rotation_euler = (0, -tl, 0)
    root.keyframe_insert("location", frame=f)
    root.keyframe_insert("rotation_euler", frame=f)
    pivot.keyframe_insert("rotation_euler", frame=f)

# ------------------------------------------------------------- chain span ---
NPTS = 28
span_curve = A.make_poly_curve("Chain span curve", [(i * 0.1, 0, 1) for i in range(NPTS)])
span_curve.hide_render = True
span = A.chain_on_curve("Chain span", span_curve, LC)
span.modifiers["array"].count = UNITS
GROUND = 0.013


def chain_points(a, b, sag):
    pts = []
    for i in range(NPTS):
        u = i / (NPTS - 1)
        p = a.lerp(b, u)
        p.z -= sag * 4 * u * (1 - u)
        p.z = max(p.z, GROUND)
        pts.append(p)
    return pts


def plen(pts):
    return sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))


for f in range(1, F_END + 1):
    pos, yw, tl = POSE[f]
    a = anchor_world(pos, yw, tl)
    b = hitch_world(f, truck_home)
    lo, hi = 0.0, 3.0
    if plen(chain_points(a, b, 0.0)) >= LC:
        sag = 0.0
    else:
        for _ in range(40):
            mid = (lo + hi) / 2
            if plen(chain_points(a, b, mid)) < LC:
                lo = mid
            else:
                hi = mid
        sag = lo
    pts = chain_points(a, b, sag)
    # resample so that the polyline is exactly LC long from the anchor
    for i, p in enumerate(pts):
        sp = span_curve.data.splines[0].points[i]
        sp.co = (p.x, p.y, p.z, 1)
        sp.keyframe_insert("co", frame=f)

# brief warm glint along the chain at "a chain" (0.65–0.95 s), like the reference
steel = H["M"]["steel"].node_tree.nodes["Principled BSDF"]
steel.inputs["Emission Color"].default_value = (1.0, 0.62, 0.08, 1)
for f, s in ((1, 0.0), (19, 0.0), (23, 2.2), (27, 2.2), (31, 0.0)):
    steel.inputs["Emission Strength"].default_value = s
    steel.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)

# ----------------------------------------------------------------- effects ---
PUFF_MESH = None


def puff_mesh():
    global PUFF_MESH
    if PUFF_MESH is None:
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        PUFF_MESH = bpy.data.meshes.new("puff")
        bm.to_mesh(PUFF_MESH)
        bm.free()
    return PUFF_MESH


def spawn_puff(mat, f0, life, p0, v, r0, r1, peak=1.0, rise=0.18, drag=0.9):
    o = bpy.data.objects.new("Dust", puff_mesh().copy())
    o.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=1)
    o.keyframe_insert("hide_render", frame=max(1, f0 - 1))
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=f0)
    p = Vector(p0)
    vv = Vector(v)
    for k in range(life + 1):
        f = f0 + k
        x = k / life
        r = lerp(r0, r1, 1 - (1 - x) ** 2)
        o.location = p
        o.scale = (r * 1.15, r * 1.15, r * 0.8)
        fade = peak * (x / rise if x < rise else 1 - smooth((x - rise) / (1 - rise)))
        o.color = (fade, fade, fade, 1)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)
        o.keyframe_insert("color", frame=f)
        p = p + vv / FPS
        p.z = max(p.z, r * 0.35)
        vv *= drag
        vv.z += 0.01
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=f0 + life + 1)
    return o


Mx = H["M"]
# 1) rear-wheel burnout dust (both rear tyres, outer side reads on camera)
for f in range(int(T_PULL * FPS) + 2, int(2.45 * FPS)):
    t = T(f)
    inten = smooth((t - T_PULL) / 0.15) * (1 - smooth((t - 2.0) / 0.45))
    if inten < 0.05:
        continue
    for side in (-1, 1):
        if side == 1 and f % 2:
            continue
        wx = truck_home.x - D[f] + 1.55
        wy = truck_home.y + side * 0.83
        p0 = (wx + 0.25 + rng.uniform(-0.05, 0.1), wy + side * rng.uniform(0.0, 0.15), 0.12)
        v = (rng.uniform(1.6, 2.8), side * rng.uniform(0.1, 0.5), rng.uniform(0.15, 0.45))
        spawn_puff(Mx["dust_wheel"], f, rng.randint(34, 48), p0, v, 0.18, rng.uniform(0.7, 1.05),
                   peak=1.0 * inten, drag=0.93)

# 2) rip: debris chunks + dust at the ATM base
f_rip = int(T_RIP * FPS) + 1
base = Vector(A.ATM_HOME)
chunk_mesh = None
for i in range(16):
    s = rng.uniform(0.025, 0.06)
    c = A.box("Debris", (s * rng.uniform(0.8, 1.6), s, s * rng.uniform(0.6, 1.2)), (0, 0, 0), Mx["chunk"], bevel=0.004)
    side = 1 if i < 11 else -1
    p = Vector((base.x + side * rng.uniform(0.2, 0.45), base.y + rng.uniform(-0.1, 0.35), 0.05))
    v = Vector((side * rng.uniform(0.6, 2.2), rng.uniform(-1.4, -0.2), rng.uniform(1.2, 2.8)))
    w = Vector((rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(-12, 12)))
    rot = Vector((0, 0, 0))
    c.hide_render = True
    c.keyframe_insert("hide_render", frame=1)
    c.hide_render = False
    c.keyframe_insert("hide_render", frame=f_rip)
    resting = False
    for f in range(f_rip, F_END + 1):
        c.location = p
        c.rotation_euler = rot
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
        if resting:
            continue
        for _ in range(4):
            dt = 1 / (FPS * 4)
            v.z -= 9.81 * dt
            p = p + v * dt
            rot = rot + w * dt
            if p.z < s * 0.4:
                p.z = s * 0.4
                v.z = -v.z * 0.35
                v.x *= 0.6
                v.y *= 0.6
                w *= 0.6
                if abs(v.z) < 0.3 and Vector((v.x, v.y)).length < 0.15:
                    resting = True
    # chunks go out with the camera cut to the interior in later phases
for i in range(12):
    ang = rng.uniform(-0.6, 1.6)
    p0 = (base.x + 0.35 + rng.uniform(-0.1, 0.25), base.y + rng.uniform(0.0, 0.3), 0.15)
    v = (math.cos(ang) * rng.uniform(0.4, 1.0), -abs(math.sin(ang)) * 0.4 + 0.1, rng.uniform(0.2, 0.6))
    spawn_puff(Mx["dust_ground"], f_rip + rng.randint(0, 6), rng.randint(30, 44), p0, v, 0.08,
               rng.uniform(0.35, 0.6), peak=0.9, drag=0.9)

# 3) drag trail: dust where the leading plinth edge scrapes the pavement
for f in range(f_rip + 4, int(T_STOP * FPS) + 3, 2):
    pos, yw, tl = POSE[f]
    Mw = atm_matrix(pos, yw, tl)
    edge = Mw @ Vector((-HW, rng.uniform(-0.3, 0.3), 0.02))
    pv = POSE[f][0] - POSE[max(1, f - 1)][0]
    spd = pv.length * FPS
    if spd < 0.2:
        continue
    back = -pv.normalized()
    p0 = (edge.x, edge.y, 0.08)
    v = (back.x * 0.6 + rng.uniform(-0.2, 0.2), back.y * 0.6 + rng.uniform(-0.3, 0.1), rng.uniform(0.1, 0.35))
    spawn_puff(Mx["dust_ground"], f, rng.randint(22, 32), p0, v, 0.07, rng.uniform(0.28, 0.45),
               peak=min(1.0, 0.45 + spd * 0.3), drag=0.88)

# 4) landing puff when the kiosk drops flat
f_land = int(T_SETTLE * FPS) + 1
pos, yw, tl = POSE[f_land]
for i in range(9):
    a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
    p0 = (pos.x + math.cos(a) * 0.45, pos.y + math.sin(a) * 0.4, 0.06)
    v = (math.cos(a) * 0.9, math.sin(a) * 0.9, 0.12)
    spawn_puff(Mx["dust_ground"], f_land - 1, rng.randint(26, 34), p0, v, 0.08, 0.32, peak=0.7, drag=0.86)

# ------------------------------------------------------------------ camera ---
cam = H["cam"]
cam.rotation_mode = "QUATERNION"


def atm_at(f):
    return POSE[min(max(f, 1), F_END)][0]


def truck_rear(f):
    return Vector((truck_home.x - D[f] + 2.6, truck_home.y, 0))


# (time, position, look-at target, lens)
def cam_keys():
    end = atm_at(F_END)
    L = 15.0
    K = [
        (0.00, Vector((1.50, -2.90, 0.32)), Vector((-2.6, -0.05, 1.20)), L),
        (0.82, Vector((1.20, -3.00, 0.33)), Vector((-2.8, -0.15, 1.15)), L),
        # fast move to the burning rear wheel
        (0.98, truck_rear(31) + Vector((-0.10, -2.45, 0.34)), truck_rear(31) + Vector((-0.70, 2.3, 0.95)), L),
        (1.50, truck_rear(46) + Vector((0.25, -2.45, 0.35)), truck_rear(46) + Vector((-0.30, 2.3, 0.95)), L),
        # whip right onto the kiosk, front-on
        (1.68, Vector((0.00, -2.95, 0.62)), Vector((-0.05, 0.0, 1.15)), L),
        (2.40, Vector((-0.10, -3.05, 0.60)), Vector((-0.40, 0.0, 1.10)), L),
        (3.05, atm_at(92) + Vector((0.55, -2.95, 0.45)), atm_at(92) + Vector((-0.5, 0.3, 1.05)), L),
        # swing out to the right: facade recedes left, truck visible
        (3.60, atm_at(109) + Vector((1.25, -2.55, 0.36)), atm_at(109) + Vector((-1.6, 0.2, 1.0)), L),
        (4.30, atm_at(130) + Vector((0.55, -2.65, 0.40)), atm_at(130) + Vector((-1.3, 0.1, 0.95)), L),
        # kiosk is dragged toward the lens; truck exits frame left
        (4.95, end + Vector((-0.75, -2.45, 0.62)), end + Vector((0.20, 0.0, 1.0)), L),
        (6.00, end + Vector((-0.80, -1.75, 0.60)), end + Vector((0.20, 0.0, 0.95)), L),
    ]
    return K


def pchip(xs, ys, x):
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    dl = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = dl[0] * 0.0, dl[-1] * 0.0
    for i in range(1, n - 1):
        if dl[i - 1] * dl[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]
            w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
    i = max(j for j in range(n - 1) if xs[j] <= x)
    tt = (x - xs[i]) / h[i]
    h00 = 2 * tt ** 3 - 3 * tt ** 2 + 1
    h10 = tt ** 3 - 2 * tt ** 2 + tt
    h01 = -2 * tt ** 3 + 3 * tt ** 2
    h11 = tt ** 3 - tt ** 2
    return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]


K = cam_keys()
ts = [k[0] for k in K]
prevq = None
for f in range(1, F_END + 1):
    t = T(f)
    pos = Vector([pchip(ts, [k[1][j] for k in K], t) for j in range(3)])
    tgt = Vector([pchip(ts, [k[2][j] for k in K], t) for j in range(3)])
    lens = pchip(ts, [k[3] for k in K], t)
    q = (tgt - pos).to_track_quat("-Z", "Y")
    if prevq is not None and prevq.dot(q) < 0:
        q.negate()
    prevq = q
    cam.location = pos
    cam.rotation_quaternion = q
    cam.data.lens = lens
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)

# linear interpolation everywhere (data is already per-frame)
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:
            pass

# ------------------------------------------------------------------ output ---
os.makedirs(os.path.join(HERE, "blend"), exist_ok=True)
if not PREVIEW and STILLS is None:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "blend", "phase1.blend"))

os.makedirs(OUT, exist_ok=True)
if STILLS:
    for f in STILLS:
        scn.frame_set(f)
        scn.render.filepath = os.path.join(OUT, f"still_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    scn.frame_start, scn.frame_end = FRAMES
    scn.render.filepath = os.path.join(OUT, "frame_")
    bpy.ops.render.render(animation=True)
print("PHASE1 DONE")
