"""Procedural character animation on the human.Character rig.

Bone convention (see human.py): +X rotation = flex forward for every bone;
knees bend with NEGATIVE X; abduction: .L +Z, .R -Z (for limbs hanging down).
Times are in seconds; frames come from core.secs().
"""
import bpy, math, random
from mathutils import Vector
from .core import secs, fcurves_of

R = math.radians

def _pb(ch, name): return ch.arm.pose.bones[name]

def pose(ch, t, rots, loc=None, interp='BEZIER'):
    """rots: {bone: (x,y,z) degrees}. loc: {bone: (x,y,z)} pose-space offsets (hips)."""
    f = secs(t) if not isinstance(t, float) or True else t
    f = _frame(t)
    for b, (x, y, z) in rots.items():
        pb = _pb(ch, b); pb.rotation_euler = (R(x), R(y), R(z)); pb.keyframe_insert("rotation_euler", frame=f)
    for b, v in (loc or {}).items():
        pb = _pb(ch, b); pb.location = v; pb.keyframe_insert("location", frame=f)

def _frame(t):
    fps = bpy.context.scene.render.fps
    return 1 + t * fps

REST = {b: (0, 0, 0) for b in ["hips", "spine", "chest", "neck", "head",
        "clavicle.L", "upperarm.L", "forearm.L", "hand.L", "thigh.L", "shin.L", "foot.L",
        "clavicle.R", "upperarm.R", "forearm.R", "hand.R", "thigh.R", "shin.R", "foot.R"]}

def merge(*ds):
    out = {}
    for d in ds: out.update(d)
    return out

# ---------------------------------------------------------------- static poses
STAND = merge(REST, {"upperarm.L": (2, 0, -4), "upperarm.R": (2, 0, 4), "forearm.L": (10, 0, 0), "forearm.R": (10, 0, 0),
                     "shin.L": (-3, 0, 0), "shin.R": (-3, 0, 0), "thigh.L": (2, 0, 1), "thigh.R": (2, 0, -1)})
STAND_TIRED = merge(STAND, {"spine": (8, 0, 0), "chest": (6, 0, 0), "neck": (8, 0, 0), "head": (6, 0, 0),
                            "upperarm.L": (6, 0, -2), "upperarm.R": (6, 0, 2), "forearm.L": (14, 0, 0), "forearm.R": (14, 0, 0)})
SIT_CROSS = merge(REST, {"thigh.L": (82, 0, 38), "thigh.R": (82, 0, -38), "shin.L": (-150, 0, -30), "shin.R": (-150, 0, 30),
                         "foot.L": (-10, 0, 0), "foot.R": (-10, 0, 0), "spine": (4, 0, 0), "chest": (2, 0, 0),
                         "upperarm.L": (22, 0, 12), "upperarm.R": (22, 0, -12), "forearm.L": (48, 0, -6), "forearm.R": (48, 0, 6),
                         "hand.L": (0, 0, 0), "hand.R": (0, 0, 0)})
SIT_CROSS_DROP = 0.405   # * H, armature z offset for SIT_CROSS
MEDITATE = merge(SIT_CROSS, {"spine": (0, 0, 0), "chest": (-2, 0, 0), "neck": (4, 0, 0), "head": (8, 0, 0),
                             "upperarm.L": (18, 0, 16), "upperarm.R": (18, 0, -16), "forearm.L": (55, 0, -20), "forearm.R": (55, 0, 20)})
HUDDLE = merge(REST, {"thigh.L": (112, 0, 10), "thigh.R": (112, 0, -10), "shin.L": (-128, 0, 0), "shin.R": (-128, 0, 0),
                      "foot.L": (10, 0, 0), "foot.R": (10, 0, 0), "spine": (16, 0, 0), "chest": (10, 0, 0), "neck": (10, 0, 0), "head": (6, 0, 0),
                      "upperarm.L": (62, 0, 8), "upperarm.R": (62, 0, -8), "forearm.L": (78, 0, -10), "forearm.R": (78, 0, 10)})
HUDDLE_DROP = 0.42
KNEEL = merge(REST, {"thigh.L": (95, 0, 6), "shin.L": (-95, 0, 0), "foot.L": (5, 0, 0),
                     "thigh.R": (-5, 0, -4), "shin.R": (-95, 0, 0), "foot.R": (-50, 0, 0), "spine": (10, 0, 0),
                     "upperarm.L": (30, 0, 0), "upperarm.R": (30, 0, 0), "forearm.L": (40, 0, 0), "forearm.R": (40, 0, 0)})
KNEEL_DROP = 0.21
SWIM = merge(REST, {"spine": (-6, 0, 0), "neck": (-28, 0, 0), "head": (-22, 0, 0),
                    "upperarm.L": (8, 0, -10), "upperarm.R": (8, 0, 10), "forearm.L": (55, 0, 20), "forearm.R": (55, 0, -20),
                    "thigh.L": (-8, 0, 4), "thigh.R": (-8, 0, -4), "shin.L": (-35, 0, 0), "shin.R": (-35, 0, 0), "foot.L": (-60, 0, 0), "foot.R": (-60, 0, 0)})
LIMP = merge(REST, {"upperarm.L": (5, 0, -6), "upperarm.R": (5, 0, 6), "forearm.L": (8, 0, 0), "forearm.R": (8, 0, 0),
                    "neck": (-4, 0, 0), "head": (-6, 0, 0), "shin.L": (-6, 0, 0), "shin.R": (-6, 0, 0), "foot.L": (-30, 0, 0), "foot.R": (-30, 0, 0)})

def hold(ch, t0, t1, p, drop=0.0, loc=None):
    """Hold a static pose (keys at both ends)."""
    for t in (t0, t1):
        pose(ch, t, p, loc={"hips": (0, 0, 0)})
    if drop:
        ch.arm.location.z -= drop * ch.H * getattr(ch, "drop_k", 1.0)
        # (caller sets armature location; drop applied once)

def heading(d):
    return math.atan2(d.x, -d.y)

def place_path(ch, t, p, face=None):
    f = _frame(t)
    ch.arm.location = p; ch.arm.keyframe_insert("location", frame=f)
    if face is not None:
        ch.arm.rotation_euler = (0, 0, face); ch.arm.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- locomotion
def walk(ch, t0, t1, pts, amp=1.0, tired=0.0, phase=0.0, arms=True, keep_face=None):
    """Walk along polyline pts (list of (x,y,z)) from t0 to t1 with stride matched to speed."""
    pts = [Vector(p) for p in pts]
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum((b - a).length for a, b in segs) or 1e-3
    dur = t1 - t0; v = L / dur
    leg = 0.47 * ch.H
    A = max(8.0, min(30.0, 22.0 * amp))
    stride = 4 * leg * math.sin(R(A)) * 0.92
    T = max(0.75, min(1.6, stride / max(v, 1e-3)))
    # re-fit amplitude so the feet don't slide at this period
    A = math.degrees(math.asin(max(0.05, min(0.6, v * T / (4 * leg * 0.92)))))
    # root travel (linear in arc length), heading per segment
    n = max(2, int(dur * 6))
    for i in range(n + 1):
        u = i / n; t = t0 + u * dur; s = u * L
        acc = 0
        for a, b in segs:
            sl = (b - a).length
            if acc + sl >= s - 1e-6:
                p = a.lerp(b, (s - acc) / sl if sl else 0); d = b - a; break
            acc += sl
        f = _frame(t)
        ch.arm.location = p; ch.arm.keyframe_insert("location", frame=f)
        ch.arm.rotation_euler = (0, 0, keep_face if keep_face is not None else heading(d)); ch.arm.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves_of(ch.arm.animation_data.action):
        if fc.data_path in ("location",):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # limb cycle
    lean = 4 + 10 * tired
    t = t0 - phase * T
    k = 0
    while t <= t1 + 1e-6:
        for q, (th, sh, ft, arm_a) in enumerate([(A, -6, 8, -1), (0, -18, 0, 0), (-A * 0.85, -12, -18, 1), (A * 0.25, -58, 2, 0)]):
            tq = t + q * T / 4
            if tq < t0 - 1e-6 or tq > t1 + 1e-6: continue
            # right leg is half a cycle out of phase
            q2 = (q + 2) % 4
            th2, sh2, ft2, arm2 = [(A, -6, 8, -1), (0, -18, 0, 0), (-A * 0.85, -12, -18, 1), (A * 0.25, -58, 2, 0)][q2]
            bob = -0.012 * ch.H if q in (0, 2) else 0.006 * ch.H
            rots = {"thigh.L": (th, 0, 2), "shin.L": (sh, 0, 0), "foot.L": (ft, 0, 0),
                    "thigh.R": (th2, 0, -2), "shin.R": (sh2, 0, 0), "foot.R": (ft2, 0, 0),
                    "hips": (0, 0, (4 if q < 2 else -4)), "spine": (lean, 0, (-3 if q < 2 else 3)), "chest": (2 + 4 * tired, 0, 0),
                    "neck": (2 + 6 * tired, 0, 0), "head": (-2, 0, 0)}
            if arms:
                sw = A * 0.9
                rots.update({"upperarm.L": (-arm_a * sw if arm_a else 0, 0, -5), "upperarm.R": (arm_a * sw if arm_a else 0, 0, 5),
                             "forearm.L": (18 + (10 if arm_a < 0 else 0), 0, 0), "forearm.R": (18 + (10 if arm_a > 0 else 0), 0, 0)})
            pose(ch, tq, rots, loc={"hips": (0, 0, bob)})
        t += T; k += 1
    return T

def swim(ch, t0, t1, pts, kick_period=1.4, arms_pose=None):
    """Prone swim along pts (head first). Armature rotated so the body lies horizontal."""
    pts = [Vector(p) for p in pts]
    L = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)) or 1e-3
    dur = t1 - t0; n = max(2, int(dur * 6))
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    ch.arm.rotation_mode = 'XYZ'
    for i in range(n + 1):
        u = i / n; s = u * L; acc = 0
        for a, b in segs:
            sl = (b - a).length
            if acc + sl >= s - 1e-6:
                p = a.lerp(b, (s - acc) / sl if sl else 0); d = b - a; break
            acc += sl
        f = _frame(t0 + u * dur)
        # body axis (+Z of rig) must point along d; rig front (-Y) points down
        ch.arm.location = p - d.normalized() * 0.5 * ch.H + Vector((0, 0, 0))
        hz = math.atan2(d.x, -d.y)
        pitch = math.atan2(d.z, math.hypot(d.x, d.y))
        ch.arm.rotation_euler = (R(90) + pitch, 0, hz)
        ch.arm.keyframe_insert("location", frame=f); ch.arm.keyframe_insert("rotation_euler", frame=f)
    base = merge(SWIM, arms_pose or {})
    t = t0; q = 0
    while t <= t1 + 1e-6:
        s = 1 if q % 2 == 0 else -1
        p = dict(base)
        p["thigh.L"] = (base["thigh.L"][0] + 14 * s, 0, 4); p["thigh.R"] = (base["thigh.R"][0] - 14 * s, 0, -4)
        p["shin.L"] = (-25 - 15 * (s > 0), 0, 0); p["shin.R"] = (-25 - 15 * (s < 0), 0, 0)
        pose(ch, t, p)
        t += kick_period / 2; q += 1

# ---------------------------------------------------------------- overlays
def breathe(ch, rate=0.25, amp=1.5, bones=("chest", "spine")):
    """Additive sine on chest/spine X: works on top of any keyed pose."""
    ensure_keys(ch, bones)
    for fc in fcurves_of(ch.arm.animation_data.action):
        for b in bones:
            if fc.data_path == f'pose.bones["{b}"].rotation_euler' and fc.array_index == 0:
                m = fc.modifiers.new('FNGENERATOR'); m.function_type = 'SIN'
                m.amplitude = R(amp) * (1 if b == "chest" else -0.5)
                m.phase_multiplier = 2 * math.pi * rate / bpy.context.scene.render.fps
                m.phase_offset = random.random() * 6; m.use_additive = True

def sway(ch, amp=1.0, rate=0.11):
    ensure_keys(ch, ("hips", "head"))
    for fc in fcurves_of(ch.arm.animation_data.action):
        if fc.data_path in ('pose.bones["hips"].rotation_euler', 'pose.bones["head"].rotation_euler') and fc.array_index in (1, 2):
            m = fc.modifiers.new('NOISE'); m.scale = 20; m.strength = R(amp); m.phase = random.random() * 50

def ensure_keys(ch, bones):
    if not (ch.arm.animation_data and ch.arm.animation_data.action):
        pose(ch, 0.0, {b: tuple(math.degrees(a) for a in _pb(ch, b).rotation_euler) for b in bones})
    have = {fc.data_path for fc in fcurves_of(ch.arm.animation_data.action)}
    for b in bones:
        if f'pose.bones["{b}"].rotation_euler' not in have:
            pb = _pb(ch, b); pb.keyframe_insert("rotation_euler", frame=1)

def blink(ch, t0, t1, every=(2.0, 4.5), seed=0, closed_lid=58, open_lid=-16):
    rnd = random.Random(seed or hash(ch.name))
    if not getattr(ch, "lids", None): return
    t = t0 + rnd.uniform(0.2, 1.5)
    for lid in ch.lids:
        lid.rotation_euler.x = R(open_lid); lid.keyframe_insert("rotation_euler", index=0, frame=_frame(t0))
    while t < t1 - 0.3:
        for lid in ch.lids:
            for dt, a in ((0, open_lid), (0.06, closed_lid), (0.16, open_lid)):
                lid.rotation_euler.x = R(a); lid.keyframe_insert("rotation_euler", index=0, frame=_frame(t + dt))
        t += rnd.uniform(*every)

def lids(ch, t, angle):
    for lid in getattr(ch, "lids", []):
        lid.rotation_euler.x = R(angle); lid.keyframe_insert("rotation_euler", index=0, frame=_frame(t))

def gaze(ch, t, yaw=0.0, pitch=0.0):
    for e in getattr(ch, "eyes", []):
        e.rotation_euler = (R(pitch), 0, R(yaw)); e.keyframe_insert("rotation_euler", frame=_frame(t))

def face(ch, t, smile=0.0, frown=0.0, open=0.0, wide=0.0, worry=0.0, raise_=0.0):
    if getattr(ch, "mouth", None) is not None:
        kb = ch.mouth.data.shape_keys.key_blocks
        for nm, v in (("smile", smile), ("frown", frown), ("open", open), ("wide", wide)):
            kb[nm].value = v; kb[nm].keyframe_insert("value", frame=_frame(t))
    for i, b in enumerate(getattr(ch, "brows", [])):
        sx = -1 if i == 0 else 1
        b.rotation_euler.y = R(-14 * worry * sx)
        b.location.z = b.get("z0", b.location.z)
        if "z0" not in b: b["z0"] = b.location.z
        b.location.z = b["z0"] + ch.head_r[2] * (0.05 * raise_ + 0.03 * worry)
        b.keyframe_insert("rotation_euler", index=1, frame=_frame(t)); b.keyframe_insert("location", index=2, frame=_frame(t))

def talk(ch, t0, t1, syllables_per_s=5.5, amount=0.55, seed=0):
    if getattr(ch, "mouth", None) is None: return
    kb = ch.mouth.data.shape_keys.key_blocks["open"]
    rnd = random.Random(seed or 7)
    t = t0
    kb.value = 0; kb.keyframe_insert("value", frame=_frame(t0))
    while t < t1:
        t += 1 / syllables_per_s * rnd.uniform(0.7, 1.3)
        kb.value = amount * rnd.uniform(0.4, 1.0); kb.keyframe_insert("value", frame=_frame(t))
        t += 0.06
        kb.value = 0.08; kb.keyframe_insert("value", frame=_frame(t))
    kb.value = 0; kb.keyframe_insert("value", frame=_frame(t1 + 0.1))


def ride(ch, bike_root, t0, t1, cadence=1.1, lean=14, phase=0.0):
    """Seat a character on a world.bicycle and pedal. Bike's +X is forward; the character faces -Y, so turn +90."""
    H = ch.H
    ch.arm.parent = bike_root
    ch.arm.location = (-0.2, 0.0, 0.95 - 0.505 * H)
    ch.arm.rotation_euler = (0, 0, math.radians(90))
    base = merge(REST, {"spine": (lean, 0, 0), "chest": (lean * 0.5, 0, 0), "neck": (-lean * 0.8, 0, 0), "head": (-lean * 0.6, 0, 0),
                        "upperarm.L": (62, 0, -6), "upperarm.R": (62, 0, 6), "forearm.L": (18, 0, 0), "forearm.R": (18, 0, 0)})
    T = 1.0 / cadence; t = t0; k = 0
    while t <= t1 + 1e-6:
        ph = 2 * math.pi * (k / 8.0) + phase
        p = dict(base)
        for s, off in (("L", 0.0), ("R", math.pi)):
            a = ph + off
            p[f"thigh.{s}"] = (58 + 24 * math.sin(a), 0, 3 if s == "L" else -3)
            p[f"shin.{s}"] = (-(78 + 22 * math.sin(a + 1.6)), 0, 0)
            p[f"foot.{s}"] = (8 * math.cos(a), 0, 0)
        pose(ch, t, p)
        t += T / 8.0; k += 1


def sit_down(ch, t0, t1, p, drop, hold_until=None, from_pose=None):
    """Lower from standing (wherever the walk left the armature at t0) into pose p with height drop, by t1."""
    f0, f1 = _frame(t0), _frame(t1)
    bpy.context.scene.frame_set(int(round(f0)))
    loc = ch.arm.location.copy()
    ch.arm.keyframe_insert("location", frame=f0)
    pose(ch, t0, from_pose or STAND)
    ch.arm.location = (loc.x, loc.y, loc.z - drop * ch.H * getattr(ch, "drop_k", 1.0)); ch.arm.keyframe_insert("location", frame=f1)
    pose(ch, t1, p)
    if hold_until: pose(ch, hold_until, p)


def seat(ch, loc, face_deg, p, drop, t0, t1):
    """Place a character already seated/huddled at loc (ground point) for the whole shot."""
    ch.place((loc[0], loc[1], loc[2] - drop * ch.H * getattr(ch, "drop_k", 1.0)), rot_z=face_deg)
    hold(ch, t0, t1, p)
