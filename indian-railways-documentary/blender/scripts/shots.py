"""Shot builders. Each build_<shot>() creates the scene and returns a dict:
   {"frames": N, "cam": camera, "anchors": {label: object_or_vector}, "data": extra json}

Shot frame 1 == first frame of that shot in the edit (see documentation/storyboard.md).
"""
import math
import random
import bpy
from mathutils import Vector
from lib_core import *
from lib_core import _fcurves
import assets_track as T
import assets_train as TR
import assets_env as E
import assets_interior as I

FPS = 30


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def anim_cam(cam, tgt, keys, interp="BEZIER"):
    """keys: list of (frame, cam_loc, tgt_loc)."""
    for f, cl, tl in keys:
        cam.location = cl
        cam.keyframe_insert("location", frame=f)
        tgt.location = tl
        tgt.keyframe_insert("location", frame=f)


def trackside_world(x0=-260, x1=260, rock_x=(-12, 12), rock_count=60000, second_track=True, trees=60, seed=4):
    build_materials()
    E.ground()
    T.track_section(x0, x1, 0.0, rock_x=rock_x, rock_count=rock_count, name="main")
    if second_track:
        T.track_section(x0, x1, 5.3, rocks=True, rock_x=rock_x, rock_count=rock_count // 3, name="up")
        T.ohe_line(x0, x1, 5.3, mast_y=9.6, spacing=54, name="ohe_up")
    T.ohe_line(x0, x1, 0.0, mast_y=-4.4, spacing=54, name="ohe_dn")
    pts = E.random_points(trees, (x0, x1), (16, 160), seed)
    pts += E.random_points(trees // 2, (x0, x1), (-160, -14), seed + 1)
    E.scatter(pts, "tree")
    E.scatter(E.random_points(trees, (x0, x1), (-30, -7), seed + 2), "shrub", scale=(0.5, 1.4))
    E.scatter(E.random_points(trees, (x0, x1), (12, 40), seed + 3), "shrub", scale=(0.5, 1.4))


def train_at(fn, f0, f1, n_cars=8, name="VB"):
    tr, axles = TR.vande_bharat(n_cars, name)
    drive_x(tr, fn, f0, f1)
    return tr, axles


# ============================================================ SH01: cabinet + train passing (300 f)
def build_sh01():
    sky_world(48, 150, 0.35, 4.0)
    trackside_world(rock_x=(-30, 14), rock_count=90000)
    cab = T.axle_cabinet((0.0, -3.35, 0.0))
    det, gl = T.axle_detector(-2.4, 0.0, -1)
    cable_to_cabinet(gl, (0.0, -3.35))
    # train: front passes the cabinet (x=0) at frame 120, 31 m/s (~112 km/h)
    v = 31.0 / FPS
    tr, _ = train_at(lambda f: (f - 120) * v + 6, 1, 300)
    cam, tgt = camera((3.9, -5.15, 0.48), (-1.0, -2.6, 0.95), lens=30, fstop=2.2, focus=cab)
    anim_cam(cam, tgt, [(1, (3.9, -5.15, 0.48), (-1.0, -2.6, 0.95)),
                        (300, (2.35, -4.55, 0.62), (-0.8, -2.5, 1.0))])
    return {"frames": 300, "cam": cam, "anchors": {"cabinet": Vector((0, -3.35, 1.0))}}


def cable_to_cabinet(gland, cab_xy):
    cx, cy = cab_xy
    pts = [gland, (gland.x - 0.12, gland.y - 0.12, RAIL_TOP - 0.17), (gland.x - 0.05, gland.y - 0.5, -0.03),
           (cx - 0.6, cy + 1.0, -0.02), (cx - 0.1, cy + 0.36, -0.01), (cx, cy + 0.33, 0.1), (cx, cy + 0.15, 0.2),
           (cx, cy + 0.13, 0.4), (cx, cy + 0.13, 0.6)]
    c = T.cable(pts, 0.013, M.conduit, name="cable_main")
    return c


# ============================================================ SH02: cabinet base / cable (60 f)
def build_sh02():
    sky_world(48, 150, 0.35, 4.0)
    trackside_world(rock_x=(-14, 8), rock_count=90000)
    cab = T.axle_cabinet((0.0, -3.35, 0.0))
    det, gl = T.axle_detector(-2.4, 0.0, -1)
    cable_to_cabinet(gl, (0.0, -3.35))
    v = 31.0 / FPS
    # continuation of SH01: frames 301..360 of the train run
    tr, _ = train_at(lambda f: (f + 300 - 120) * v + 6, 1, 60)
    cam, tgt = camera((0.55, -4.35, 0.02), (-1.1, -1.9, 0.18), lens=22, fstop=2.0, focus=Vector((-0.15, -3.0, 0.08)))
    anim_cam(cam, tgt, [(1, (0.55, -4.35, 0.02), (-1.1, -1.9, 0.18)), (60, (0.35, -4.15, 0.05), (-1.2, -1.9, 0.2))])
    return {"frames": 60, "cam": cam, "anchors": {"cable": Vector((-0.55, -2.4, 0.0)),
                                                   "cabinet": Vector((0.0, -3.35, 0.4))}}


# ============================================================ SH03: detector macro, wheels pass (120 f)
def build_sh03():
    sky_world(52, 160, 0.35, 4.0)
    trackside_world(-120, 120, rock_x=(-5, 5), rock_count=60000, trees=40)
    det, gl = T.axle_detector(0.0, 0.0, -1)
    T.cable([gl, (gl.x - 0.15, gl.y - 0.1, RAIL_TOP - 0.17), (gl.x - 0.2, gl.y - 0.4, -0.03),
             (-1.4, -2.6, -0.02), (-2.0, -3.4, -0.02)], 0.013, M.conduit)
    # first bogie of car 2 reaches the detector ~ frame 40; train at 9 m/s
    v = 9.0 / FPS
    tr, axles = TR.vande_bharat(3, "VB")
    off = -axles[4]                       # a mid-train axle (car 2 leading bogie)
    drive_x(tr, lambda f: off + (f - 45) * v, 1, 120)
    cam, tgt = camera((0.75, -1.75, 0.36), (-0.05, -0.82, 0.3), lens=32, fstop=2.8,
                      focus=Vector((0, -0.95, 0.13)))
    anim_cam(cam, tgt, [(1, (0.75, -1.75, 0.36), (-0.05, -0.82, 0.3)), (120, (0.6, -1.62, 0.34), (-0.05, -0.82, 0.3))])
    return {"frames": 120, "cam": cam, "anchors": {"detector": Vector((0, -RAIL_Y - 0.075, RAIL_TOP - 0.09))}}


# ============================================================ SH04: tracking + speed ramp (150 f)
def build_sh04():
    sky_world(52, 160, 0.35, 4.0)
    trackside_world(-160, 120, rock_x=(-40, 6), rock_count=110000, trees=40)
    det, gl = T.axle_detector(0.0, 0.0, -1)
    T.cable([gl, (gl.x - 0.15, gl.y - 0.1, RAIL_TOP - 0.17), (gl.x - 0.2, gl.y - 0.4, -0.03),
             (-1.4, -2.6, -0.02), (-2.0, -3.4, -0.02)], 0.013, M.conduit)
    tr, axles = TR.vande_bharat(3, "VB")
    ax = axles[2]                         # leading axle of car 1's rear bogie
    # speed profile (m/frame): 10 m/s, ramps to 0.9 m/s as the axle reaches the detector (frame 95),
    # holds slow-motion, then picks back up a little at the end.
    def speed(f):
        if f < 60:
            return 10.0 / FPS
        if f < 95:
            return lerp(10.0, 0.9, ease((f - 60) / 35)) / FPS
        if f < 135:
            return 0.9 / FPS
        return lerp(0.9, 3.0, ease((f - 135) / 15)) / FPS
    pos = {}
    x = 0.0
    for f in range(1, 151):
        pos[f] = x
        x += speed(f)
    shift = -pos[100] - ax                # axle centre over the detector at frame 100
    drive_x(tr, lambda f: pos[f] + shift, 1, 150)
    # camera tracks the bogie, then settles beside the detector
    cam, tgt = camera((0, -3.3, 0.55), (0, 0, 0.6), lens=30, fstop=2.4, focus=Vector((0, -0.9, 0.5)))
    for f in range(1, 151, 2):
        axw = pos[f] + shift + ax         # world x of that axle
        k = ease((f - 70) / 30)
        cx = lerp(axw - 0.9, -0.7, k)
        cam.location = (cx, lerp(-3.3, -2.0, k), lerp(0.55, 0.38, k))
        cam.keyframe_insert("location", frame=f)
        tgt.location = (lerp(axw, 0.05, k), -0.7, lerp(0.6, 0.25, k))
        tgt.keyframe_insert("location", frame=f)
    return {"frames": 150, "cam": cam,
            "anchors": {"detector": Vector((0, -RAIL_Y - 0.075, RAIL_TOP - 0.09))},
            "data": {"detect_frame": 100}}


# ============================================================ SH05: monitored section, A/B counts (270 f)
SEC_A, SEC_B = 0.0, 95.0


def build_sh05():
    sky_world(46, 120, 0.35, 4.0)
    trackside_world(-140, 360, rock_x=(-12, 110), rock_count=120000, trees=110, seed=9)
    pts = {}
    for nm, x in (("A", SEC_A), ("B", SEC_B)):
        det, gl = T.axle_detector(x, 0.0, -1, name=f"det{nm}")
        T.axle_cabinet((x + 1.6, -3.4, 0.0), name=f"cab{nm}")
        cable_to_cabinet(gl, (x + 1.6, -3.4))
        pts[nm] = Vector((x, -RAIL_Y - 0.075, RAIL_TOP - 0.09))
    tr, axles = TR.vande_bharat(8, "VB")
    v = 40.0 / FPS                        # 144 km/h
    x_start = -26.0
    fn = lambda f: x_start + (f - 1) * v
    drive_x(tr, fn, 1, 270)
    counts = []
    for f in range(1, 271):
        fx = fn(f)
        xs = [fx + a for a in axles]
        counts.append({"in": sum(1 for x in xs if x > SEC_A), "out": sum(1 for x in xs if x > SEC_B)})
    cam, tgt = camera((-24, -7.5, 12), (42, 0.5, 0), lens=27)
    anim_cam(cam, tgt, [(1, (-24, -7.5, 12), (42, 0.5, 0)), (270, (-20, -8.5, 14), (46, 0.5, 0))])
    return {"frames": 270, "cam": cam, "anchors": pts,
            "data": {"counts": counts, "total_axles": len(axles)}}


# ============================================================ SH06: colour-light signal (2 x 60 f)
def build_signal(aspect):
    sky_world(4, 260, 0.18, 1.2)
    build_materials()
    E.ground()
    T.track_section(-120, 200, 0.0, rock_x=(-6, 25), rock_count=40000, name="main")
    T.ohe_line(-120, 200, 0.0, mast_y=-4.4, name="ohe")
    E.scatter(E.random_points(60, (-120, 200), (14, 120), 3), "tree")
    E.scatter(E.random_points(30, (-120, 200), (-120, -12), 4), "tree")
    sig = T.colour_light_signal((0.0, -2.6, 0.0), aspect)
    cam, tgt = camera((-5.5, -3.8, 3.4), (0.0, -2.6, 4.25), lens=40, fstop=2.0, focus=Vector((-0.2, -2.6, 4.4)))
    anim_cam(cam, tgt, [(1, (-5.5, -3.8, 3.4), (0.0, -2.6, 4.25)), (60, (-4.6, -3.6, 3.55), (0.0, -2.6, 4.3))])
    return {"frames": 60, "cam": cam, "anchors": {"signal": Vector((-0.2, -2.6, 4.4))}, "exposure": 0.0}


def build_sh06g():
    return build_signal("green")


def build_sh06r():
    return build_signal("red")


# ============================================================ SH07: interior (150 f)
def build_sh07():
    build_materials()
    sky_world(30, 120, 0.5, 4.5)
    objs = I.interior(-10, 10)
    # outer shell so no light leaks except through windows
    for o in (box("shell_top", (22, 3.6, 0.1), (0, 0, 2.45), M.white),
              box("shell_end1", (0.1, 3.6, 2.6), (-11, 0, 1.2), M.white),
              box("shell_end2", (0.1, 3.6, 2.6), (11, 0, 1.2), M.white)):
        pass
    # passenger in the window seat of row 4, looking out (-y)
    p = I.passenger("pax", (0.8 + 4 * 1.0 - 0.1, -1.08, 0.54), look=math.radians(-80))
    # the world outside slides past at 28 m/s (train frame of reference)
    outside = empty("outside")
    g = E.ground(400, -1.3)
    g.parent = outside
    pts = E.random_points(140, (-400, 400), (-160, -9), 7)
    for t in E.scatter([(x, y) for x, y in pts], "tree", z=-1.3):
        t.parent = outside
    for t in E.scatter(E.random_points(120, (-400, 400), (-12, -5), 8), "shrub", z=-1.3):
        t.parent = outside
    for i, x in enumerate(range(-400, 400, 54)):
        m = T.ohe_mast(x, -4.6, 0.0, name=f"omast{i}")
        m.location.z -= 1.3
        m.parent = outside
    v = 28.0 / FPS
    drive_x(outside, lambda f: 200 - (f - 1) * v, 1, 150)
    px = 0.8 + 4 * 1.0 - 0.1
    cam, tgt = camera((px + 0.55, 0.55, 1.3), (px - 0.25, -1.5, 1.15), lens=28, fstop=2.0,
                      focus=Vector((px + 0.05, -1.05, 1.42)))
    anim_cam(cam, tgt, [(1, (px + 0.6, 0.6, 1.32), (px - 0.25, -1.5, 1.15)),
                        (150, (px + 0.45, 0.42, 1.3), (px - 0.3, -1.5, 1.17))])
    # soft fill inside
    ld = bpy.data.lights.new("fill", "AREA")
    ld.energy = 35
    ld.size = 4
    lo = bpy.data.objects.new("fill", ld)
    link(lo)
    lo.location = (5, 0.3, 2.2)
    return {"frames": 150, "cam": cam, "anchors": {}, "exposure": 0.0}


# ============================================================ SH08: aerial curve, golden hour (210 f)
def arc_path(n=400):
    """S-curve centre line in XY, returns list of points (x, y)."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = -900 + 1800 * t
        y = 140 * math.sin((x + 200) / 420.0) - 0.00008 * x * x * 0
        pts.append((x, y))
    return pts


def offset_line(pts, d):
    out = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty)
        out.append((x - ty / L * d, y + tx / L * d))
    return out


def curve_obj(name, pts, z=0.0, bevel_obj=None, mat=None, use_path=False):
    cd = bpy.data.curves.new(name, "CURVE")
    cd.dimensions = "3D"
    sp = cd.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x, y, z, 1)
    if bevel_obj:
        cd.bevel_mode = "OBJECT"
        cd.bevel_object = bevel_obj
        cd.use_fill_caps = True
    if use_path:
        cd.use_path = True
    o = bpy.data.objects.new(name, cd)
    link(o)
    if mat:
        cd.materials.append(mat)
    return o


def profile_curve(name, pts):
    cd = bpy.data.curves.new(name, "CURVE")
    sp = cd.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts):
        p.co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cd)
    link(o)
    o.hide_render = True
    o.hide_viewport = True
    return o


def build_sh08():
    build_materials()
    sky_world(6, 250, 0.45, 2.6, dust=2.0)
    E.ground(3000, -0.75, fields=True)
    center = arc_path()
    path = curve_obj("path", center, 0.0, use_path=True)
    L = sum(math.dist(center[i], center[i + 1]) for i in range(len(center) - 1))
    # ballast bed profile (in curve-normal plane: x = lateral, y = up)
    bal = profile_curve("bal_prof", [(-4.6, -0.75), (-1.85, -0.06), (1.85, -0.06), (4.6, -0.75)])
    curve_obj("ballast_curve", center, 0.0, bal, M.ballast)
    rp = profile_curve("rail_prof", [(py, pz + RAIL_TOP - RAIL_H) for py, pz in T.rail_profile()])
    for s in (-1, 1):
        curve_obj(f"rail{s}", offset_line(center, s * RAIL_Y), 0.0, rp, M.railhead)
    # sleepers: plain PSC sleepers arrayed and bent along the path
    sl = box("sleeper_c", (0.2, 2.75, 0.2), (0, 0, -0.1), M.concrete)
    arr = sl.modifiers.new("arr", "ARRAY")
    arr.fit_type = "FIT_LENGTH"
    arr.fit_length = L - 1
    arr.use_relative_offset = False
    arr.use_constant_offset = True
    arr.constant_offset_displace = (0.6, 0, 0)
    sl.location = (0, 0, 0)
    cm = sl.modifiers.new("crv", "CURVE")
    cm.object = path
    cm.deform_axis = "POS_X"
    # OHE masts and wires along the curve
    zc = RAIL_TOP + 5.6
    curve_obj("contact", center, zc, None, M.wire).data.bevel_depth = 0.02
    curve_obj("messenger", center, zc + 1.4, None, M.wire).data.bevel_depth = 0.02
    mast_line = offset_line(center, -4.4)
    step = 0
    acc = 0.0
    for i in range(1, len(center)):
        acc += math.dist(center[i], center[i - 1])
        if acc >= 54:
            acc = 0
            mx, my = mast_line[i]
            cx, cy = center[i]
            ang = math.atan2(center[min(i + 1, len(center) - 1)][1] - center[i - 1][1],
                             center[min(i + 1, len(center) - 1)][0] - center[i - 1][0])
            m = T.ohe_mast(0, -4.4, 0.0, name=f"am{step}")
            m.location = (cx, cy, 0)
            m.rotation_euler.z = ang
            step += 1
    # vegetation: dense trees off the track corridor
    def near_track(x, y):
        return abs(y - 140 * math.sin((x + 200) / 420.0)) < 14
    pts = E.random_points(3200, (-900, 900), (-700, 700), 21, avoid=near_track)
    E.scatter(pts, "tree", scale=(0.8, 1.6))
    E.scatter(E.random_points(600, (-900, 900), (-500, 500), 22, avoid=near_track), "shrub", scale=(1.0, 2.5))
    # train following the path
    tr, axles = TR.vande_bharat(8, "VB")
    cars = [c for c in tr.children if c.name.startswith("VB_c")]
    gws = [c for c in tr.children if c.name.startswith("VB_gw")]
    v = 34.0 / FPS
    s_front0 = 820.0
    for c in cars + gws:
        lx = c.location.x
        c.parent = None
        c.location = (0, 0, 0)
        con = c.constraints.new("FOLLOW_PATH")
        con.target = path
        con.use_curve_follow = True
        con.use_fixed_location = True
        con.forward_axis = "FORWARD_X"
        for f in (1, 210):
            con.offset_factor = (s_front0 + (f - 1) * v + lx) / L
            con.keyframe_insert("offset_factor", frame=f)
        for fc in _fcurves(c.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    # camera: starts low and close ahead of the train, rises and pulls back for the final wide
    cum = [0.0]
    for i in range(1, len(center)):
        cum.append(cum[-1] + math.dist(center[i], center[i - 1]))

    def cpos(sv):
        for i in range(1, len(cum)):
            if cum[i] >= sv:
                t = (sv - cum[i - 1]) / (cum[i] - cum[i - 1])
                return (lerp(center[i - 1][0], center[i][0], t), lerp(center[i - 1][1], center[i][1], t))
        return center[-1]
    s1 = s_front0 + 209 * v
    a0, t0 = cpos(s_front0 + 70), cpos(s_front0 - 70)
    a1, t1 = cpos(s1 + 260), cpos(s1 - 40)
    cam, tgt = camera((a0[0] + 15, a0[1] - 60, 28), (t0[0], t0[1], 0), lens=32)
    anim_cam(cam, tgt, [(1, (a0[0] + 15, a0[1] - 60, 28), (t0[0], t0[1], 0)),
                        (210, (a1[0] + 40, a1[1] - 260, 210), (t1[0], t1[1] + 40, 0))])
    cam.data.clip_end = 6000
    return {"frames": 210, "cam": cam, "anchors": {}}


SHOTS = {
    "sh01": build_sh01, "sh02": build_sh02, "sh03": build_sh03, "sh04": build_sh04,
    "sh05": build_sh05, "sh06g": build_sh06g, "sh06r": build_sh06r, "sh07": build_sh07, "sh08": build_sh08,
}
