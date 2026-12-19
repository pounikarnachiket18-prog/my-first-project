"""The 21 shots of the film, on the reference's timeline (30 fps, 2380 frames, 79.32 s).

Each shot: (name, first global frame, end frame (exclusive), scene mode, stages, time of day, setup).
setup(ctx) returns update(fg) which poses everything for global frame fg. No keyframes: the render
driver calls update() and renders frame by frame. Overlay anchors (cutaway labels, crash/fix markers)
are recorded into ctx.anchors for the compositing pass.
"""
import bpy, math, random
from mathutils import Vector
from lib import roads as R, interchange as X, rig, vehicles, machines
from lib.rig import ease, ease_io, seg, lerp, vlerp, lane_change, clamp

FPS = 30
V = 20.0                                   # hero cruise speed, m/s (72 km/h: reads well in chase shots)

ST_AG = ("A_ground", "B_atgrade")
ST_BR = ("A_ground", "B_bridge")
ST_OUT = ST_BR + ("outer",)
ST_LOOP = ST_OUT + ("loops",)
ST_CD = ST_LOOP + ("cd",)
ST_EX = ST_CD + ("exitlane",)


# =============================================================================== helpers
def core(p, half=600):
    q = R.slice_path(p, p.sc - half, p.sc + half)
    q.sc = half
    return q


def lanes_for(P, stages, exclude=(), density=1.0):
    """moving traffic for a stage set. exclude: {(key, lateral)} lanes kept free for the action."""
    L = []

    def add(key, lat, v, n, path=None):
        if (key, lat) in exclude or key in exclude:
            return
        L.append((path or P[key], lat, v, n))
    roads = ["NB", "SB"] + (["EB", "WB"] if "B_bridge" in stages else [])
    for key in roads:
        c = core(P[key])
        add(key, 3.5, 17.0, 3, c)
        add(key, 0.0, 22.0, 2, c)
        add(key, -3.5, 27.0, 2, c)
    if "outer" in stages:
        for k in range(4):
            add(f"outer{k}", 0.0, 16.0, 1)
    if "loops" in stages:
        for k in range(4):
            add(f"loop{k}", 0.0, 13.0, 1)
    if "cd" in stages:
        for k in (0, 2):
            add(f"cd{k}", 1.75, 16.0, 1)
            add(f"cd{k}", -1.75, 18.0, 1)
    return [(p, lat, v, max(1, int(round(n * density)))) for p, lat, v, n in L]


def s_near(path, xy):
    """distance along path of the sample nearest to plan point xy"""
    best, bi = 1e18, 0
    for i, p in enumerate(path.p):
        d = (p.x - xy[0]) ** 2 + (p.y - xy[1]) ** 2
        if d < best:
            best, bi = d, i
    return path.d[bi]


def pose(path, s, lat=0.0):
    p, t = path.at(s)
    L = Vector((-t.y, t.x, 0))
    p2, _ = path.at(s + 2.0)
    p1, _ = path.at(s - 2.0)
    return p + L * lat, math.atan2(t.y, t.x) - math.pi / 2, math.atan2(p2.z - p1.z, 4.0)


def set_pose(obj, loc, yaw, pitch=0.0, roll=0.0):
    obj.location = loc
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = (pitch, roll, yaw)


def joined(*parts, step=1.5):
    """smooth path through a list of point lists (Catmull-Rom), heights linearly carried over"""
    pts = [p for part in parts for p in part]
    clean = [pts[0]]
    for p in pts[1:]:
        if (Vector(p).to_2d() - Vector(clean[-1]).to_2d()).length > 2.5:
            clean.append(p)
    path = R.catmull([(p[0], p[1]) for p in clean], step=step)
    zs = [(Vector(p).to_2d(), p[2] if len(p) > 2 else 0.0) for p in clean]
    for v in path.p:
        best = min(zs, key=lambda q: (q[0] - v.to_2d()).length_squared)
        v.z = best[1]
    path = R.Path(path.p)
    return path


def pts_of(path, s0, s1, lat=0.0, step=3.0):
    out = []
    s = s0
    while s <= s1:
        p, _, _ = pose(path, s, lat)
        out.append((p.x, p.y, p.z))
        s += step
    return out


def first_contact(fa, fb, f0, f1, dist):
    """first frame in [f0, f1) where plan distance between fa(f) and fb(f) < dist"""
    for f in range(f0, f1):
        if (fa(f).to_2d() - fb(f).to_2d()).length < dist:
            return f
    return None


class Skid:
    """post-impact motion: slide on with deceleration, spin and a sideways shove"""

    def __init__(self, loc, vel, yaw, spin, push, decel=9.0):
        self.loc, self.vel, self.yaw, self.spin, self.push, self.decel = Vector(loc), Vector(vel), yaw, spin, Vector(push), decel

    def at(self, t):
        v0 = self.vel.length
        tt = min(t, v0 / self.decel) if v0 > 0 else 0
        d = v0 * tt - 0.5 * self.decel * tt * tt
        dirv = self.vel.normalized() if v0 > 0 else Vector((0, 0, 0))
        loc = self.loc + dirv * d + self.push * (1 - math.exp(-5 * t))
        loc.z = self.loc.z
        return loc, self.yaw + self.spin * (1 - math.exp(-3.2 * t))


def cam_aim(ctx, loc, tgt, lens=None, roll=0.0):
    if lens:
        ctx.cam.data.lens = lens
    rig.aim(ctx.cam, loc, tgt, roll)


def anchor(ctx, fg, key, world):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    co = world_to_camera_view(ctx.sc, ctx.cam, Vector(world))
    ctx.anchors.setdefault(str(fg), {})[key] = [round(co.x, 4), round(co.y, 4), round(co.z, 2)]


class Grower:
    """per-frame partially built roads (blueprint lines run ahead, asphalt follows)"""

    def __init__(self, ctx, name):
        self.ctx = ctx
        self.col = bpy.data.collections.new("grow_" + name)
        ctx.sc.collection.children.link(self.col)

    def frame(self, items):
        rig.clear_collection(self.col)
        for path, spec, f_line, f_road, name, kw in items:
            if f_line > 0.002:
                sl = R.slice_path(path, 0.0, path.length * min(f_line, 1.0))
                if f_road < 0.999:
                    rig.blueprint_outline(sl, spec.half_left, spec.half_right, self.col, name + "_bp", z=0.35)
            if f_road > 0.002:
                sr = R.slice_path(path, 0.0, path.length * min(f_road, 1.0))
                R.build_road(sr, spec, self.ctx.M, self.col, name, **kw)


def machines_at(objs, path, s_front, lat=0.0):
    """paver at the growth front, roller behind, dozer preparing ahead"""
    paver, roller, dozer = objs
    vehicles.place_on_path(paver, path, max(s_front - 3, 0), lat)
    vehicles.place_on_path(roller, path, max(s_front - 16, 0), lat + 1.2)
    vehicles.place_on_path(dozer, path, s_front + 12, lat - 0.8)


def make_machines(ctx, tag):
    col = bpy.data.collections.new("machines_" + tag)
    ctx.sc.collection.children.link(col)
    return [machines.paver(tag + "_paver", col), machines.roller(tag + "_roller", col),
            machines.bulldozer(tag + "_dozer", col)]


def hide_hero(ctx):
    vehicles.set_visible(ctx.hero.root, False)
    for o in ctx.hero.root.children_recursive:
        o.hide_render = True


def chase_cam(ctx, path, s, lat=0.0, back=8.5, height=2.3, ahead=16.0, lens=28):
    rig.chase(ctx.cam, path, s, lateral=lat, back=back, height=height, ahead=ahead, look_h=0.9, lens=lens)


# =============================================================================== shots
def s01(ctx):
    """aerial descent over the at-grade crossroads (map intro composited on top for 0-1.4 s), then
    machines pave the widened junction"""
    hide_hero(ctx)
    col = bpy.data.collections.new("pad")
    ctx.sc.collection.children.link(col)
    fresh = vehicles._mat("fresh_asphalt", (0.018, 0.018, 0.02), 0.9)
    mach = []
    rnd = random.Random(2)
    kinds = [machines.bulldozer, machines.roller, machines.paver, machines.roller, machines.bulldozer, machines.roller]
    for i, k in enumerate(kinds):
        mach.append(k(f"pave{i}", col))
    pad = R.box_oriented("junction_pad", Vector((0, 0, 0.004)), Vector((0, 1, 0)), Vector((-1, 0, 0)), 1, 1, 0.01, fresh, col)
    pad.scale = (0.001, 1, 1)
    lanes_x = [-27, -16, -5, 6, 17, 27]

    def update(fg):
        t = fg / FPS
        if fg < 42:
            f = ease_io(fg / 42)
            cam_aim(ctx, vlerp((60, -430, 640), (34, -190, 270), f), (0, 0, 0), 24)
            pad.hide_render = True
            for m in mach:
                m.hide_render = True
            return
        f = (fg - 42) / 66.0
        cam_aim(ctx, vlerp((38, -84, 92), (30, -72, 80), ease(f)), (0, 2, 0), 24)
        pad.hide_render = False
        pad.location = (0, 0, 0)
        w = 64 * ease(min(1, f * 1.3))
        pad.scale = (64, max(w, 0.01), 1)
        pad.location = (0, -32 + w / 2, 0)
        for i, m in enumerate(mach):
            m.hide_render = False
            x = lanes_x[i]
            phase = (i % 2) * 0.5
            y = -30 + 60 * (0.5 - 0.5 * math.cos(math.pi * 2 * (f * 0.7 + phase)))
            heading = 0 if math.sin(math.pi * 2 * (f * 0.7 + phase)) >= 0 else math.pi
            set_pose(m, (x, y, 0.01), heading)
    return update


def crossroads_crash(ctx):
    """S02a/S02b shared: hero NB, the silver car on the at-grade cross road; side impact + flip"""
    P = ctx.P
    nb, eb0 = P["NB"], P["EB0"]
    silver = vehicles.spawn("liga", "silver_car", bpy.data.collections["Traffic"])
    FI = 228
    s_imp = nb.sc + 8.0
    s_sil = s_near(eb0, (-8.0 - 1.2, 8.0))
    VS = 17.0

    def hero_s(fg):
        return s_imp + V * (fg - FI) / FPS

    def sil_s(fg):
        return s_sil + VS * (fg - FI) / FPS
    hp, hyaw, _ = pose(nb, s_imp, 0.0)
    fwd = Vector((0, 1, 0))
    side = Vector((1, 0, 0))
    sil_skid = Skid(pose(eb0, sil_s(FI))[0], side * 6.0 + fwd * 3.0, pose(eb0, s_sil)[1], math.radians(35), (0, 0, 0))

    def update(fg):
        t = (fg - FI) / FPS
        if fg <= FI:
            ctx.hero.on_path(nb, hero_s(fg), 0.0)
            vehicles.place_on_path(silver, eb0, sil_s(fg), 0.0)
            vehicles.spin_wheels(silver, sil_s(fg))
        else:
            # tumble: shoved east and forward, rolls over onto the roof, slides to a stop
            tf = min(t, 1.05)
            loc = hp + fwd * (V * 0.55 * tf) + side * (8.0 * tf)
            z = max(0.0, 4.2 * tf - 4.0 * tf * tf)
            roll = math.pi * ease(t / 1.0)
            if t > 1.05:
                ts = t - 1.05
                slide = min(ts, 0.9)
                loc = loc + (fwd * 0.4 + side) .normalized() * (6.0 * slide - 3.3 * slide * slide)
            h = 0.66
            loc = Vector((loc.x, loc.y, z + h * (1 - math.cos(roll))))
            yaw = hyaw - math.radians(40) * ease(t / 1.4)
            ctx.hero.free(loc, yaw, 0.0, roll, odo=hero_s(FI) + 30 * min(t, 1.0))
            sl, sy = sil_skid.at(t)
            set_pose(silver, sl, sy)
        if FI - 3 <= fg <= FI + 25:
            anchor(ctx, fg, "crash", hp + Vector((0, 0, 1.0)))
    return update


def s02a(ctx):
    base = crossroads_crash(ctx)

    def update(fg):
        base(fg)
        nb = ctx.P["NB"]
        s = ctx.P["NB"].sc + 8.0 + V * (fg - 228) / FPS
        chase_cam(ctx, nb, s, 0.0, back=8.5, height=2.2)
    return update


def s02b(ctx):
    base = crossroads_crash(ctx)

    def update(fg):
        base(fg)
        f = ease_io(seg(fg, 222, 258))
        cam_aim(ctx, vlerp((4.5, -1.0, 1.3), (22, -26, 5.5), f), vlerp((-9.0, 7.0, 0.9), (-4, 10, 0.8), f), lerp(22, 26, f))
    return update


def s03(ctx):
    """cranes lower the bridge span; a road-layer cutaway rises beside it; slow orbiting aerial"""
    hide_hero(ctx)
    span = bpy.data.collections["B_span"]
    col = bpy.data.collections.new("build_s03")
    ctx.sc.collection.children.link(col)
    cranes = [machines.Crane("craneN", col, boom_len=40.0), machines.Crane("craneS", col, boom_len=40.0)]
    cranes[0].place((-27, 33, 0), 200)
    cranes[1].place((27, -33, 0), 20)
    # cutaway: concrete pavement layers (Samruddhi is a cement-concrete road), exaggerated thickness
    layers = [("pqc", 0.70, (0.62, 0.61, 0.58)), ("dlc", 0.55, (0.45, 0.44, 0.42)),
              ("gsb", 0.65, (0.55, 0.45, 0.30)), ("subgrade", 1.10, (0.36, 0.25, 0.16))]
    blocks = []
    cx, cy = -34.0, -46.0                         # in the verge beside the bridge, clear of the lanes
    z = 0.0
    for key, th, rgb in layers:
        m = vehicles._mat("layer_" + key, rgb, 0.85)
        b = R.box_oriented("cut_" + key, Vector((0, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), 9.0, 15.5, th, m, col)
        blocks.append((b, th, z))
        z -= th

    def update(fg):
        t = (fg - 258) / FPS
        dz = 16.0 * (1 - ease_io(seg(t, 0.0, 2.4)))
        for o in span.objects:
            o.location.z = dz
        for c, sy in zip(cranes, (8.0, -8.0)):
            c.aim((0.0, sy, X.Z_B + dz + 0.4))
            c.aim((0.0, sy, X.Z_B + dz + 0.4))
        rise = ease_io(seg(t, 0.3, 0.9)) * (1 - ease_io(seg(t, 2.6, 3.3)))
        expl = ease_io(seg(t, 0.9, 1.4)) * (1 - ease_io(seg(t, 2.4, 2.9)))
        z_top = -3.2 + 7.6 * rise                     # stack top: from underground to 4.4 m up
        for i, (b, th, z0) in enumerate(blocks):
            zc = z_top + z0 - th / 2 + (3 - i) * 1.1 * expl
            b.location = (cx, cy, zc)
            b.hide_render = rise < 0.001
            if 1.1 < t < 2.8:
                anchor(ctx, fg, "layer_" + str(i), (cx - 7.75, cy, zc))
        ang = math.radians(lerp(-128, -98, t / 3.6))
        cam_aim(ctx, (130 * math.cos(ang), -10 + 130 * math.sin(ang), 78), (-4, -14, 2), 24)
    return update


def s04(ctx):
    """low ground camera north of the bridge: a truck comes through under the overpass"""
    hide_hero(ctx)
    truck = vehicles.make_truck("s04_truck", (0.85, 0.35, 0.05), (0.9, 0.75, 0.1), bpy.data.collections["Traffic"])
    nb = ctx.P["NB"]

    def update(fg):
        t = (fg - 366) / FPS
        s = nb.sc - 46 + 17.0 * t
        vehicles.place_on_path(truck, nb, s, 3.5)
        cam_aim(ctx, (-19.5, 30.0, 1.3), (-10.0, -14.0, 3.0), 24)
    return update


def s05(ctx):
    """chase on the upper road (EB) with a truck alongside"""
    eb = ctx.P["EB"]
    truck = vehicles.make_truck("s05_truck", (0.1, 0.35, 0.7), (0.85, 0.85, 0.85), bpy.data.collections["Traffic"])

    def update(fg):
        t = (fg - 438) / FPS
        s = eb.sc - 230 + V * t
        ctx.hero.on_path(eb, s, 0.0)
        vehicles.place_on_path(truck, eb, eb.sc - 214 + 18.0 * t, 3.5)
        chase_cam(ctx, eb, s, 0.0)
    return update


def s06(ctx):
    """gag: the car can't turn, so it flies off the side of the overpass"""
    eb = ctx.P["EB"]
    s_l = eb.sc - 36.0
    lp, lyaw, _ = pose(eb, s_l, 1.5)
    v0 = Vector((18.0, 6.5, 3.2))

    def update(fg):
        t = (fg - 519) / FPS
        tl = 0.45
        if t < tl:
            s = s_l - V * (tl - t)
            ctx.hero.on_path(eb, s, 1.5 * ease(t / tl), extra_yaw=math.radians(12) * ease(t / tl))
        else:
            tt = t - tl
            loc = lp + Vector((v0.x * tt, v0.y * tt, v0.z * tt - 4.9 * tt * tt))
            yaw = lyaw + math.radians(12) + math.radians(8) * tt
            pitch = -math.radians(28) * ease(tt / 1.1)
            ctx.hero.free(loc, yaw, pitch, math.radians(-10) * ease(tt), odo=s_l + 30 * tt)
        hl = ctx.hero.root.location
        tgt = vlerp((-34.0, 10.0, 7.6), (hl.x, hl.y, hl.z + 0.6), 0.75)
        cam_aim(ctx, (-22.0, 46.0, 4.5), tgt, 26)
    return update


def build_shot(ctx, key, spec_name, t0, t1, fg0, line_lead=0.35, kw=None, lines=False):
    """grow road `key` over shot seconds t0..t1: real asphalt laid from one end (no blueprint
    lines unless lines=True, the user rejected the blueprint look)"""
    spec = R.RoadSpec(**getattr(X, spec_name))
    g = Grower(ctx, key)
    path = ctx.P[key]
    kw = kw or dict(start_taper=10, end_taper=10)

    def frame(fg):
        t = (fg - fg0) / FPS
        if lines:
            f_road = ease_io(seg(t, t0 + line_lead * (t1 - t0), t1))
            f_line = ease_io(seg(t, t0, t0 + (1 - line_lead) * (t1 - t0)))
        else:
            f_road = f_line = smooth_lay(seg(t, t0, t1))
        g.frame([(path, spec, max(f_line, f_road) if lines else 0.0, f_road, key + "_g", kw)])
        return path, f_line, f_road
    return frame


def smooth_lay(f):
    """paving progress: eases in and out, but keeps moving through the middle"""
    return clamp(0.5 * ease_io(f) + 0.5 * f)


def s07(ctx):
    """oblique aerial, as in the reference: an empty field, then a paver lays the first ramp
    (outer0) as real asphalt. The camera looks along the ramp's curve, so the road enters at the
    bottom of frame and snakes up toward the cross road at the top."""
    hide_hero(ctx)
    path = ctx.P["outer0"]
    spec = R.RoadSpec(**X.RAMP)
    g = Grower(ctx, "outer0")
    mach = make_machines(ctx, "s07")
    inf = bpy.data.objects.get("ground_infield")
    if inf:                                  # keep the far field plain green, as in the reference
        inf.scale = (1.9, 1.9, 1.0)
    L = path.length
    s_a, s_b = 250.0, L                      # s < 250 runs beside NB behind the camera
    d = Vector((-1.0, 1.0, 0.0)).normalized()
    perp = Vector((-1.0, -1.0, 0.0)).normalized()    # outside of the ramp's arc
    tgt0 = Vector((-135.0, -140.0, 0.0))

    def update(fg):
        t = (fg - 567) / FPS
        f = smooth_lay(seg(t, 0.5, 2.95))
        s_front = s_a + (s_b - s_a) * f
        done = s_front >= L - 0.5
        g.frame([(path, spec, 0.0, s_front / L, "outer0_g",
                  dict(start_taper=10, end_taper=10 if done else 0.0))])
        for m in mach:
            m.hide_render = done
        if not done:
            machines_at(mach, path, s_front)
        k = t / 3.1
        tgt = tgt0 + d * (14.0 * k)
        eye = tgt - d * (150.0 - 12.0 * k) + perp * 5.0 + Vector((0, 0, 235.0 - 10.0 * k))
        cam_aim(ctx, eye, tgt, 24)
        if done:
            anchor(ctx, fg, "fix", pose(path, L * 0.5)[0])
    return update


def s08(ctx):
    """chase on the new ramp's curve"""
    o = ctx.P["outer0"]

    def update(fg):
        t = (fg - 660) / FPS
        s = 170 + V * t
        ctx.hero.on_path(o, s, 0.0)
        chase_cam(ctx, o, s, 0.0)
    return update


def merge_path(P):
    o, wb = P["outer0"], P["WB"]
    s_wb0 = s_near(wb, (-600.0, -8.0))
    return joined(pts_of(o, o.length - 250, o.length - 70, 0.0), pts_of(wb, s_wb0, s_wb0 + 420, 3.5))


def s09_common(ctx):
    mp = merge_path(ctx.P)
    ctx.P["merge"] = mp
    wb = ctx.P["WB"]
    truck = vehicles.make_truck("s09_truck", (0.75, 0.1, 0.08), (0.95, 0.6, 0.1), bpy.data.collections["Traffic"])
    return mp, wb, truck


def s09a(ctx):
    """merging onto the cross road from the ramp; light poles; a truck ahead"""
    mp, wb, truck = s09_common(ctx)
    s_truck0 = s_near(wb, (-560.0, -8.0)) + 70

    def update(fg):
        t = (fg - 768) / FPS
        s = 10 + V * t
        ctx.hero.on_path(mp, s, 0.0)
        vehicles.place_on_path(truck, wb, s_truck0 + 16.0 * t, 0.0)
        chase_cam(ctx, mp, s, 0.0)
        if t < 2.4:
            anchor(ctx, fg, "keepdist", pose(mp, s + 18)[0])
    return update


def s09b(ctx):
    """near miss: the truck drifts towards the car at the merge (front three-quarter)"""
    mp, wb, truck = s09_common(ctx)
    s_h0 = s_near(wb, (-760.0, -8.0))

    def update(fg):
        t = (fg - 900) / FPS
        s = s_h0 + V * 0.8 * t
        drift = math.sin(math.pi * clamp(t / 1.5)) * 2.4
        lat_h = 3.5 + 1.0 * math.sin(math.pi * clamp((t - 0.25) / 1.3))
        ctx.hero.on_path(wb, s, lat_h)
        vehicles.place_on_path(truck, wb, s + 1.5, drift - 0.2)
        p, tt = wb.at(s)
        L = Vector((-tt.y, tt.x, 0))
        hp = p + L * lat_h
        tp_ = p + L * (drift - 0.2) + tt * 1.5
        mid = (hp + tp_) / 2
        cam_aim(ctx, hp + tt * 14.0 + L * 2.0 + Vector((0, 0, 2.6)), mid + Vector((0, 0, 1.0)) - tt * 3.0, 22)
        if 0.4 < t < 1.3:
            anchor(ctx, fg, "crash", hp + Vector((0, 0, 1.2)) - L * 1.2)
    return update


def s10(ctx):
    """aerial: the first loop appears"""
    hide_hero(ctx)
    grow = build_shot(ctx, "loop0", "RAMP", 0.0, 1.15, 954, line_lead=0.3)

    def update(fg):
        t = (fg - 954) / FPS
        path, fl, fr = grow(fg)
        cam_aim(ctx, vlerp((70, -90, 150), (62, -80, 140), t / 1.2), (-70, 70, 0), 24)
    return update


def s11a(ctx):
    """aerial follow: the car runs the loop and merges onto the overpass road"""
    lp = ctx.P["loop0"]
    s0, s1 = ctx.P["loop0_s"]

    def update(fg):
        t = (fg - 990) / FPS
        s = (s1 - 150) + 31.0 * t
        ctx.hero.on_path(lp, s, 0.0)
        p, tt = lp.at(s - 26)
        hp, _ = lp.at(s)
        cam_aim(ctx, p + Vector((0, 0, 42)) + Vector((-tt.y, tt.x, 0)) * 10, hp + Vector((0, 0, 0)), 26)
    return update


def s11b(ctx):
    """trucks cross the overpass, the other three loops appear, camera rises over the trees"""
    hide_hero(ctx)
    gs = [build_shot(ctx, f"loop{k}", "RAMP", 0.15 + 0.25 * i, 1.35 + 0.25 * i, 1155, line_lead=0.3)
          for i, k in enumerate((1, 2, 3))]

    def update(fg):
        t = (fg - 1155) / FPS
        for g in gs:
            g(fg)
        f = ease_io(t / 2.0)
        cam_aim(ctx, vlerp((-95, -70, 38), (-60, -120, 190), f), vlerp((0, 10, 6), (0, 0, 0), f), 24)
    return update


def s11c(ctx):
    """rise to top-down over the full cloverleaf"""
    hide_hero(ctx)

    def update(fg):
        f = ease_io((fg - 1215) / 36.0)
        if f > 0.985:
            rig.topdown(ctx.cam, (0, 0), 760, 0.0, lens=24)
            return
        cam_aim(ctx, vlerp((-60, -120, 190), (0, -0.01, 760), f), (0, 0, 0), 24)
    return update


def grid_rise(fg0, fg1, h0, h1, roll0=0.0, roll1=0.0):
    def make(ctx):
        def update(fg):
            f = ease_io((fg - fg0) / (fg1 - fg0))
            rig.topdown(ctx.cam, (0, 0), h0 * (h1 / h0) ** f, lerp(roll0, roll1, f), lens=24)
        return update
    return make


def weave(ctx, fi_target, shot):
    """S12/S13: the hero moves left into the aux lane for loop0 while a truck from loop1 moves right
    out of it: they collide under the bridge"""
    P = ctx.P
    nb, l1 = P["NB"], P["loop1"]
    tpath = joined([(p.x, p.y, p.z) for p in l1.p[::3]], [(-X.AUX, y, 0.0) for y in range(-36, 120, 3)])
    truck = vehicles.make_truck("weave_truck", (0.15, 0.5, 0.2), (0.9, 0.9, 0.8), bpy.data.collections["Traffic"])
    s_h_imp = nb.sc - 10.0
    s_t_imp = s_near(tpath, (-X.AUX, -7.0))
    VT = 17.0

    def hs(fg):
        return s_h_imp + V * (fg - fi_target) / FPS

    def ts(fg):
        return s_t_imp + VT * (fg - fi_target) / FPS

    def hlat(fg):
        return lane_change(fg, fi_target - 60, fi_target + 25, 0.0, 9.0)

    def tlat(fg):
        return lane_change(fg, fi_target - 30, fi_target + 30, 0.0, -5.5)

    def hpos(fg):
        return pose(nb, hs(fg), hlat(fg))[0]

    def tpos(fg):
        return pose(tpath, ts(fg), tlat(fg))[0]
    FI = first_contact(hpos, tpos, fi_target - 90, fi_target + 60, 2.9) or fi_target
    hp, hy, _ = pose(nb, hs(FI), hlat(FI))
    tp, ty, _ = pose(tpath, ts(FI), tlat(FI))
    hv = (hpos(FI + 1) - hpos(FI - 1)) * (FPS / 2)
    tv = (tpos(FI + 1) - tpos(FI - 1)) * (FPS / 2)
    left = Vector((-1, 0, 0))
    h_skid = Skid(hp, hv * 0.8, hy, math.radians(65), left * 2.6, decel=10.0)
    t_skid = Skid(tp, tv * 0.9, ty, math.radians(-8), -left * 0.5, decel=7.0)
    ctx.weave_fi = FI

    def update(fg):
        if fg <= FI:
            ctx.hero.on_path(nb, hs(fg), hlat(fg))
            vehicles.place_on_path(truck, tpath, ts(fg), tlat(fg))
        else:
            t = (fg - FI) / FPS
            l, y = h_skid.at(t)
            ctx.hero.free(l, y, odo=hs(FI) + 10 * min(t, 0.6))
            l2, y2 = t_skid.at(t)
            set_pose(truck, l2, y2)
        if FI - 4 <= fg <= FI + 30:
            anchor(ctx, fg, "crash", hp + Vector((0, 0, 1.2)))
    return update, hs, hlat


def s12(ctx):
    base, hs, hlat = weave(ctx, 1476, "s12")
    nb = ctx.P["NB"]

    def update(fg):
        base(fg)
        s = hs(fg)
        if fg < 1335:
            chase_cam(ctx, nb, s, hlat(fg))
        else:
            p, tt = nb.at(s)
            L = Vector((-tt.y, tt.x, 0))
            hp = p + L * hlat(fg)
            f = ease_io(seg(fg, 1335, 1365))
            side = hp - L * lerp(1.0, 6.2, f) - tt * lerp(8.0, 1.5, f) + Vector((0, 0, lerp(2.3, 1.4, f)))
            cam_aim(ctx, side, hp + tt * lerp(14, 2.5, f) + Vector((0, 0, 0.8)), lerp(28, 24, f))
    return update


def s13(ctx):
    base, hs, hlat = weave(ctx, 1476, "s13")

    def update(fg):
        base(fg)
        cam_aim(ctx, (-24.5, 14.0, 0.8), (-13.0, -14.0, 1.4), 22)
    return update


def s14(ctx):
    """aerial: machines build the collector-distributor road"""
    hide_hero(ctx)
    grow = build_shot(ctx, "cd0", "CD", -0.6, 3.6, 1515, line_lead=0.25,
                      kw=dict(embank=False, piers=False))
    mach = make_machines(ctx, "cd")

    def update(fg):
        t = (fg - 1515) / FPS
        path, fl, fr = grow(fg)
        machines_at(mach, path, path.length * fr, 0.0)
        cam_aim(ctx, vlerp((46, -175, 74), (42, -150, 70), t / 3.0), (-24, 0, 0), 24)
        if fr > 0.6:
            anchor(ctx, fg, "fix", pose(path, s_near(path, (-21.5, -60)))[0])
    return update


def s15(ctx):
    """chase on the collector road, under the bridge and out into the light"""
    cd = ctx.P["cd0"]
    s_a = s_near(cd, (-21.5, -62.0))

    def update(fg):
        t = (fg - 1605) / FPS
        s = s_a + V * t
        ctx.hero.on_path(cd, s, 1.75)
        chase_cam(ctx, cd, s, 1.75)
    return update


def s16(ctx):
    """aerial: the car takes the loop from the collector road"""
    lp = ctx.P["loop0"]
    s0, s1 = ctx.P["loop0_s"]

    def update(fg):
        t = (fg - 1704) / FPS
        s = s0 - 30 + 24.0 * t
        ctx.hero.on_path(lp, s, 0.0)
        cam_aim(ctx, (22, -48, 92), (-60, 60, 0), 24)
    return update


def cd_weave(ctx, fi_target):
    """S17: on the collector road the hero moves left for loop0 while a silver car from loop1 moves right"""
    P = ctx.P
    cd, l1 = P["cd0"], P["loop1"]
    spath = joined([(p.x, p.y, p.z) for p in l1.p[::3]], [(-X.CD_OFF, y, 0.0) for y in range(-36, 140, 3)])
    silver = vehicles.spawn("liga", "silver_car2", bpy.data.collections["Traffic"])
    s_h_imp = s_near(cd, (-X.CD_OFF, -12.0))
    s_s_imp = s_near(spath, (-X.CD_OFF, -10.0))
    VS = 15.0

    def hs(fg):
        return s_h_imp + V * 0.85 * (fg - fi_target) / FPS

    def ss(fg):
        return s_s_imp + VS * (fg - fi_target) / FPS

    def hlat(fg):
        return lane_change(fg, fi_target - 45, fi_target + 20, -1.75, 1.75)

    def slat(fg):
        return lane_change(fg, fi_target - 25, fi_target + 25, 0.0, -1.75)
    FI = first_contact(lambda f: pose(cd, hs(f), hlat(f))[0], lambda f: pose(spath, ss(f), slat(f))[0],
                       fi_target - 60, fi_target + 45, 2.2) or fi_target
    hp, hy, _ = pose(cd, hs(FI), hlat(FI))
    sp, sy, _ = pose(spath, ss(FI), slat(FI))
    h_skid = Skid(hp, Vector((0, V * 0.6, 0)), hy, math.radians(-50), Vector((-1.6, 0, 0)), decel=11)
    s_skid = Skid(sp, Vector((0, VS * 0.6, 0)), sy, math.radians(80), Vector((1.4, 0, 0)), decel=9)
    ctx.cd_fi = FI

    def update(fg):
        if fg <= FI:
            ctx.hero.on_path(cd, hs(fg), hlat(fg))
            vehicles.place_on_path(silver, spath, ss(fg), slat(fg))
            vehicles.spin_wheels(silver, ss(fg))
        else:
            t = (fg - FI) / FPS
            l, y = h_skid.at(t)
            ctx.hero.free(l, y, odo=hs(FI) + 8 * min(t, 0.6))
            l2, y2 = s_skid.at(t)
            set_pose(silver, l2, y2)
        if FI - 4 <= fg <= FI + 28:
            anchor(ctx, fg, "crash", hp + Vector((0, 0, 1.1)))
    return update


def s17(ctx):
    base = cd_weave(ctx, 1822)

    def update(fg):
        base(fg)
        cam_aim(ctx, (-15.5, -1.0, 1.6), (-21.5, -27.0, 0.9), 26)
    return update


def s18(ctx):
    """aerial: machines build the separate exit lane to the loop"""
    hide_hero(ctx)
    grow = build_shot(ctx, "exitc0", "RAMP", 0.1, 2.9, 1851, line_lead=0.3, kw=dict(embank=False, piers=False))
    mach = make_machines(ctx, "ex")

    def update(fg):
        t = (fg - 1851) / FPS
        path, fl, fr = grow(fg)
        machines_at(mach, path, path.length * fr, 0.0)
        cam_aim(ctx, vlerp((34, -285, 66), (30, -265, 62), t / 3.3), (-28, -170, 0), 26)
        if fr > 0.9:
            anchor(ctx, fg, "fix", pose(path, path.length * 0.6)[0])
    return update


def s19(ctx):
    """it works: under the overpass and out, passing traffic safely"""
    nb = ctx.P["NB"]

    def update(fg):
        t = (fg - 1950) / FPS
        s = nb.sc - 46 + V * t
        ctx.hero.on_path(nb, s, 0.0)
        chase_cam(ctx, nb, s, 0.0)
    return update


def s20(ctx):
    """aerial over the finished interchange, traffic flowing, night falls"""
    hide_hero(ctx)

    def update(fg):
        t = (fg - 2058) / FPS
        ang = math.radians(lerp(-62, -54, t / 1.9))
        cam_aim(ctx, (300 * math.cos(ang), 300 * math.sin(ang), 175), (0, 0, 0), 24)
    return update


def s21a(ctx):
    """rise to top-down and rotate"""
    hide_hero(ctx)

    def update(fg):
        f = ease_io((fg - 2115) / 114.0)
        if f > 0.985:
            rig.topdown(ctx.cam, (0, 0), 760, 0.0, lens=24)
            return
        ang = math.radians(lerp(-54, -90, f))
        r = 300 * (1 - f) + 0.01
        cam_aim(ctx, (r * math.cos(ang), r * math.sin(ang), lerp(175, 760, f)), (0, 0, 0), 24)
    return update


# name, f0, f1, mode, stages, tod (or (tod_a, tod_b) blended across the shot), setup, extra lanes exclude
SHOTS = [
    ("S01", 0, 108, "main", ST_AG, "day", s01, "none"),
    ("S02a", 108, 219, "main", ST_AG, "day", s02a, "crossroads"),
    ("S02b", 219, 258, "main", ST_AG, "day", s02b, "crossroads"),
    ("S03", 258, 366, "main", ST_BR, "day", s03, "under"),
    ("S04", 366, 438, "main", ST_BR, "day", s04, "all"),
    ("S05", 438, 519, "main", ST_BR, "day", s05, "eb"),
    ("S06", 519, 567, "main", ST_BR, "day", s06, "eb"),
    ("S07", 567, 660, "main", ST_BR + ("outer",), "day", s07, "all"),
    ("S08", 660, 768, "main", ST_OUT, "day", s08, "outer0"),
    ("S09a", 768, 900, "main", ST_OUT, "day", s09a, "wbmerge"),
    ("S09b", 900, 954, "main", ST_OUT, "day", s09b, "wbmerge"),
    ("S10", 954, 990, "main", ST_OUT + ("loops",), "day", s10, "all"),
    ("S11a", 990, 1155, "main", ST_LOOP, "day", s11a, "loop0"),
    ("S11b", 1155, 1215, "main", ST_OUT + ("loops",), "day", s11b, "loop0only"),
    ("S11c", 1215, 1251, "main", ST_LOOP, "day", s11c, "all"),
    ("S11d", 1251, 1287, "grid", ST_LOOP, "day", grid_rise(1251, 1287, 760, 2600), "all"),
    ("S12", 1287, 1455, "main", ST_LOOP, "golden", s12, "weave"),
    ("S13", 1455, 1515, "main", ST_LOOP, "golden", s13, "weave"),
    ("S14", 1515, 1605, "main", ST_CD, "golden", s14, "nocd"),
    ("S15", 1605, 1704, "main", ST_CD, "golden", s15, "cd0"),
    ("S16", 1704, 1755, "main", ST_CD, ("golden", "dusk"), s16, "loop0"),
    ("S17", 1755, 1851, "main", ST_CD, "dusk", s17, "cdweave"),
    ("S18", 1851, 1950, "main", ST_EX, "dusk", s18, "all"),
    ("S19", 1950, 2058, "main", ST_EX, "dusk", s19, "nb0"),
    ("S20", 2058, 2115, "main", ST_EX, ("dusk", "night"), s20, "all"),
    ("S21a", 2115, 2229, "main", ST_EX, "night", s21a, "all"),
    ("S21b", 2229, 2380, "grid", ST_EX, "night", grid_rise(2229, 2380, 760, 3200, 0.0, 35.0), "all"),
]

EXCLUDES = {
    "none": None,                       # no traffic at all
    "crossroads": {("NB", 0.0), ("NB", 3.5), "EB", "WB"},
    "under": {"EB", "WB"},
    "all": set(),
    "eb": {("EB", 0.0)},
    "outer0": {"outer0"},
    "wbmerge": {"outer0", ("WB", 3.5), ("WB", 0.0)},
    "loop0": {"loop0"},
    "loop0only": {"loop0", "loop1", "loop2", "loop3"},
    "weave": {("NB", 0.0), ("NB", 3.5), "loop1", "loop0"},
    "nocd": {"cd0"},
    "cd0": {("cd0", 1.75)},
    "cdweave": {"cd0", "loop1", "loop0"},
    "nb0": {("NB", 0.0)},
}
