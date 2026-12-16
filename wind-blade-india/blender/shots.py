"""Per-shot cameras, events and effects.  Each shot keys only its own frames."""
import bpy, math, json
import numpy as np
from mathutils import Vector, Matrix, Euler
import road as R, world as W, motion as Mo, vehicle as V
from common import mat, box, sphere, empty

FPS = 30
_rng = np.random.default_rng(1)


def sm(t):
    return Mo.ease(t)


class Ctx:
    def __init__(self, shot):
        self.shot = shot
        self.f0, self.f1 = Mo.SHOT[shot]
        self.sc = bpy.context.scene
        self.rig = V.Rig()
        self.mats = {}
        self.labels = []          # (name, text, f_in, f_out, anchor_fn)
        cam = bpy.data.objects.new("ShotCam", bpy.data.cameras.new("ShotCam"))
        self.sc.collection.objects.link(cam)
        cam.data.clip_start = 0.05
        cam.data.clip_end = 12000
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.sensor_width = 36
        self.sc.camera = cam
        self.cam = cam
        cl = bpy.data.objects["ClearLine"]
        cl.parent = cam
        cl.location = (0, 0, 0)
        cl.rotation_euler = (0, 0, 0)
        self.cache = {}
        self.clear_frac = 0.8

    def frames(self):
        return range(self.f0, self.f1)

    def u(self, f):
        return (f - self.f0) / max(1, self.f1 - 1 - self.f0)

    def state(self, f):
        if f not in self.cache:
            st = Mo.state(f)
            Mt, Mtr = V.rig_matrices(st["s"], st["lane"], st["roll"], st["roll_side"], st["roll_drop"])
            self.cache[f] = (st, Mt, Mtr)
        return self.cache[f]

    def key_rig(self):
        for f in self.frames():
            st, Mt, Mtr = self.state(f)
            self.rig.key(f, st["s"], st["tilt"], st["spin"], Mt=Mt, Mtr=Mtr,
                         spinner=Mo.spinner_angle(f))

    def blade(self, f, d):
        st, Mt, Mtr = self.state(f)
        return V.blade_point(Mtr, st["tilt"], st["spin"], d)

    def T(self, f, v):
        return self.state(f)[1] @ Vector(v)

    def TR(self, f, v):
        return self.state(f)[2] @ Vector(v)

    def key_cam(self, f, loc, tgt, lens=24.0, roll=0.0, shake=0.0):
        loc = Vector(loc); tgt = Vector(tgt)
        if shake:
            t = f / FPS
            loc = loc + Vector((math.sin(t * 7.1) * 0.6 + math.sin(t * 13.3) * 0.3,
                                math.sin(t * 5.3 + 1) * 0.5, math.sin(t * 9.7 + 2) * 0.4)) * shake
        q = (tgt - loc).to_track_quat("-Z", "Y")
        if roll:
            q = q @ Euler((0, 0, roll)).to_quaternion()
        c = self.cam
        c.location = loc
        c.rotation_mode = "QUATERNION"
        prev = c.get("_q")
        if prev is not None:
            from mathutils import Quaternion
            q.make_compatible(Quaternion(prev))
        c["_q"] = list(q)
        c.rotation_quaternion = q
        c.data.lens = lens
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_quaternion", frame=f)
        c.data.keyframe_insert("lens", frame=f)
        cl = bpy.data.objects["ClearLine"]
        cl.scale = (1, 1, max(1.0, (tgt - loc).length * self.clear_frac))
        cl.keyframe_insert("scale", frame=f)

    def label(self, text, f_in, f_out, anchor_fn):
        self.labels.append((text, f_in, f_out, anchor_fn))


# ----------------------------------------------------------------- helpers
def show(name, visible):
    V.set_visible(name, visible)


def key_visible(name, fn, frames):
    ob = bpy.data.objects[name]
    stack = [ob]
    allobs = []
    while stack:
        o = stack.pop(); allobs.append(o); stack.extend(o.children)
    for f in frames:
        v = fn(f)
        for o in allobs:
            o.hide_render = not v
            o.keyframe_insert("hide_render", frame=f)


def pop_scale(name, f_pop, frames, base=1.0):
    ob = bpy.data.objects[name]
    for f in frames:
        u = (f - f_pop) / 7.0
        if u <= 0:
            s = 0.001
        elif u >= 1:
            s = 1.0
        else:
            s = 1 + math.sin(u * math.pi) * 0.35 - (1 - u) ** 3
            s = max(0.001, min(1.35, u * 1.0 + math.sin(u * math.pi) * 0.35))
        ob.scale = (s * base,) * 3
        ob.keyframe_insert("scale", frame=f)


def wind_streaks(ctx, centre_fn, wind_dir, n=70, box_size=(60, 40, 70), speed=55.0, f_start=None,
                 f_end=None, length=7.0):
    wmat = mat("Streak", (1, 1, 1), rough=0.5, emit=(1, 1, 1), emit_strength=2.0, alpha=0.75)
    me = None
    wd = Vector(wind_dir).normalized()
    streaks = []
    rng = np.random.default_rng(9)
    import bmesh
    from common import bm_obj
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((-length / 2, -0.06, 0), (length / 2, -0.03, 0), (length / 2, 0.03, 0), (-length / 2, 0.06, 0))]
    bm.faces.new(v)
    proto = bm_obj("StreakProto", bm, wmat, ctx.sc.collection)
    proto.hide_render = True
    f_start = ctx.f0 if f_start is None else f_start
    f_end = ctx.f1 if f_end is None else f_end
    yaw = math.atan2(wd.y, wd.x)
    for i in range(n):
        ob = bpy.data.objects.new(f"Streak{i}", proto.data)
        ctx.sc.collection.objects.link(ob)
        off = Vector((rng.uniform(-0.5, 0.5) * box_size[0], rng.uniform(-0.5, 0.5) * box_size[1],
                      rng.uniform(-0.5, 0.5) * box_size[2]))
        ph = rng.uniform(0, 1)
        sp = speed * rng.uniform(0.8, 1.25)
        for f in ctx.frames():
            c = centre_fn(f)
            t = f / FPS
            along = ((ph * box_size[0] + sp * t) % box_size[0]) - box_size[0] / 2
            perp = Vector((-wd.y, wd.x, 0))
            p = c + wd * along + perp * off.y + Vector((0, 0, off.z))
            ob.location = p
            ob.rotation_euler = (0, 0, yaw)
            # face camera-ish: rotate around wind axis to stay visible
            ob.rotation_euler.rotate_axis("X", math.radians(70))
            vis = f_start <= f < f_end
            edge = min(1.0, (box_size[0] / 2 - abs(along)) / 8.0)
            s = max(0.001, edge) if vis else 0.001
            ob.scale = (s, 1, 1)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
        streaks.append(ob)
    return streaks


def dust_burst(ctx, centres, f_hit, n=26, colour=(0.62, 0.48, 0.33), size=2.0, rise=3.0, spread=6.0):
    dm = mat(f"Dust{f_hit}", colour, rough=1.0, alpha=0.55)
    rng = np.random.default_rng(f_hit)
    for i in range(n):
        c = Vector(centres[i % len(centres)])
        ob = sphere(f"Dust{f_hit}_{i}", 1.0, (0, 0, 0), dm, ctx.sc.collection, None, 10, 6)
        vel = Vector((rng.normal(0, 1), rng.normal(0, 1), 0)).normalized() * rng.uniform(0.4, 1.0) * spread
        for f in ctx.frames():
            t = (f - f_hit) / FPS
            if t < 0:
                ob.scale = (0.001,) * 3
                ob.location = c
            else:
                k = 1 - math.exp(-t * 2.5)
                ob.location = c + vel * k + Vector((0, 0, rise * k + 0.5))
                s = size * (0.4 + 1.6 * k) * rng.uniform(0.7, 1.3)
                fade = max(0.0, 1 - t / 2.2)
                ob.scale = (s * fade + 0.001,) * 3
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


def drive_prop(ctx, name, s_fn, lane, z_off=0.0, reverse=False):
    ob = bpy.data.objects[name]
    ob.rotation_mode = "XYZ"
    for f in ctx.frames():
        s = s_fn(f)
        p, h, n = R.at(s)
        q = p[:2] + n * lane
        ob.location = (q[0], q[1], p[2] + z_off)
        ob.rotation_euler = (0, 0, h - math.pi / 2 + (math.pi if reverse else 0))
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)


def driver_pose(ctx, head_yaw=0.0, head_tilt=0.0, mouth=1.0, f=None, arm_up=0.0):
    o = bpy.data.objects
    h = o["DRV_HEAD"]
    h.rotation_euler = (head_tilt, 0, head_yaw)
    h.keyframe_insert("rotation_euler", frame=f)
    m = o["DRV_MOUTH"]
    m.scale = (1, 1, mouth)
    m.keyframe_insert("scale", frame=f)
    for sx in (-1, 1):
        sh = o[f"DRV_SHOULDER{sx}"]
        el = o[f"DRV_ELBOW{sx}"]
        up = arm_up if sx == 1 else 0.0
        sh.rotation_euler = (math.radians(70 + 20 * up), 0, sx * -0.15 - 0.25 * up)
        el.rotation_euler = (math.radians(35 + 75 * up), 0, 0)
        sh.keyframe_insert("rotation_euler", frame=f)
        el.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------ smash debris
def smash_sim(ctx, chunk_names, f_from, f_to):
    """Chunks struck by the blade get thrown; unsupported chunks fall."""
    obs = [bpy.data.objects[n] for n in chunk_names]
    root = obs[0].parent
    mw = root.matrix_world.copy()
    pos = {o.name: mw @ o.location for o in obs}
    rot0 = {o.name: (mw.to_3x3() @ o.matrix_basis.to_3x3()).to_euler() for o in obs}
    vel = {}; angv = {}; active = {}
    rng = np.random.default_rng(3)
    g = Vector((0, 0, -9.81))
    dt = 1 / FPS
    # world-space ownership for keying
    for o in obs:
        o.parent = None
        o.matrix_world = Matrix.Translation(pos[o.name]) @ rot0[o.name].to_matrix().to_4x4()
        o.rotation_mode = "XYZ"
    rotacc = {o.name: Vector((0, 0, 0)) for o in obs}
    hit_any_f = None
    for f in range(f_from, f_to):
        if f >= ctx.f0 - 200:
            tip_now = [ctx.blade(f, d) for d in range(28, 63, 3)]
            tip_next = [ctx.blade(f + 1, d) for d in range(28, 63, 3)]
            for o in obs:
                n = o.name
                if active.get(n):
                    continue
                p = pos[n]
                for a, b in zip(tip_now, tip_next):
                    if (Vector((p.x - a.x, p.y - a.y, (p.z - a.z) * 0.8))).length < 1.9:
                        v = (b - a) / dt
                        vel[n] = v * rng.uniform(0.45, 0.95) + Vector((rng.normal(0, 2), rng.normal(0, 2), rng.uniform(2, 6)))
                        angv[n] = Vector(rng.normal(0, 6, 3))
                        active[n] = True
                        hit_any_f = hit_any_f or f
                        break
            # unsupported chunks collapse shortly after the first hit
            if hit_any_f is not None and f > hit_any_f + 2:
                hits = [pos[k] for k in active]
                for o in obs:
                    n = o.name
                    if active.get(n):
                        continue
                    p = pos[n]
                    near = any((Vector((p.x - h.x, p.y - h.y, 0))).length < 2.6 and p.z > h.z - 1.5 for h in hits)
                    if near and rng.uniform() < 0.35:
                        vel[n] = Vector((rng.normal(0, 1.2), rng.normal(0, 1.2), 0))
                        angv[n] = Vector(rng.normal(0, 3, 3))
                        active[n] = True
        for o in obs:
            n = o.name
            if active.get(n):
                vel[n] += g * dt
                pos[n] = pos[n] + vel[n] * dt
                gz = W.tz(pos[n].x, pos[n].y) + 0.15
                if pos[n].z < gz:
                    pos[n].z = gz
                    vel[n] = Vector((vel[n].x * 0.45, vel[n].y * 0.45, abs(vel[n].z) * 0.2))
                    angv[n] *= 0.5
                    if vel[n].length < 0.6:
                        vel[n] = Vector((0, 0, 0)); angv[n] = Vector((0, 0, 0))
                rotacc[n] += angv[n] * dt
            if f >= ctx.f0:
                e = rot0[n].copy()
                e.x += rotacc[n].x; e.y += rotacc[n].y; e.z += rotacc[n].z
                o.location = pos[n]
                o.rotation_euler = e
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_euler", frame=f)
    return hit_any_f


# ================================================================== SHOTS
def setup_common(ctx):
    ctx.key_rig()
    fr = list(ctx.frames())
    key_visible("HORNS", Mo.horns_visible, fr)
    key_visible("ODC_SIGN", Mo.sign_visible, fr)
    key_visible("SANDWICH", lambda f: ctx.shot == "S17", fr)
    ring_vis = lambda f: Mo.ring_open(f) is not None
    key_visible("TURNING_RING", ring_vis, fr)
    for f in fr:
        driver_pose(ctx, f=f)
    # jeep + bikes parked far away unless a shot uses them
    for n in ("EscortJeep", "Bike0", "Bike1"):
        if n in bpy.data.objects:
            bpy.data.objects[n].location = (0, 0, -500)


def S01(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        st, Mt, Mtr = ctx.state(f)
        tip = ctx.blade(f, 61)
        fwd = (ctx.blade(f, 0) - tip); fwd.z = 0; fwd.normalize()
        left = Vector((-fwd.y, fwd.x, 0))
        loc = tip - fwd * (5.0 - 0.8 * u) + left * 1.3
        loc.z = tip.z - 1.3
        tgt = ctx.blade(f, 30)
        tgt.z -= 4.5
        ctx.key_cam(f, loc, tgt, lens=19, roll=math.radians(2), shake=0.03)
    # oncoming bike in the right lane
    drive_prop(ctx, "Bike0", lambda f: Mo.state(f)["s"] - 30 - (f / FPS) * 9.0, -2.0, reverse=True)


def S02(ctx):
    lay = json.load(open(ctx.layout_path))
    hx, hy, hdir = lay["smash_house"]
    hz = W.tz(hx, hy)
    hc = Vector((hx, hy, hz + 3.0))
    # blade direction at impact defines the camera's right vector
    f_imp = int(Mo.SMASH_T * FPS)
    b = (ctx.blade(f_imp, 60) - ctx.blade(f_imp, 0)); b.z = 0; b.normalize()
    fwd = Vector((0, 0, 1)).cross(b).normalized()
    for f in ctx.frames():
        u = ctx.u(f)
        loc = hc - fwd * (12.5 - 2 * u) - b * 2.0 + Vector((0, 0, -1.9 + 0.3 * u))
        tgt = hc + b * 1.0 + Vector((0, 0, 0.4))
        shake = 0.05 + (0.5 if f_imp - 2 <= f <= f_imp + 10 else 0.0)
        ctx.key_cam(f, loc, tgt, lens=20, shake=shake)
    ctx.smash_hit = smash_sim(ctx, lay["smash_chunks"], 120, ctx.f1)
    centres = [tuple(hc + Vector((0, 0, -2))), tuple(hc + b * 3 + Vector((0, 0, -2)))]
    dust_burst(ctx, centres, f_imp + 1, n=18, colour=(0.85, 0.78, 0.62), size=1.6, rise=2.5, spread=5)


def S03(ctx):
    lay = json.load(open(ctx.layout_path))
    smash_sim(ctx, lay["smash_chunks"], 120, ctx.f1)
    for f in ctx.frames():
        u = ctx.u(f)
        tip = ctx.blade(f, 58)
        root = ctx.blade(f, 0)
        side = (tip - root); side.z = 0; side.normalize()
        perp = Vector((side.y, -side.x, 0))
        loc = tip + side * 10 + perp * (-5 + 4 * u) + Vector((0, 0, 15 - 2 * u))
        tgt = ctx.T(f, (0, 0, 1)) * 0.75 + ctx.blade(f, 30) * 0.25
        ctx.key_cam(f, loc, tgt, lens=18, shake=0.04)


def S04(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.T(f, (-0.25 + 0.1 * u, 5.55, 3.45))
        tgt = ctx.T(f, (0.58, 4.68, 2.85))
        ctx.key_cam(f, loc, tgt, lens=17, shake=0.004)
        t = f / FPS
        yaw = Mo.ramp(t, 8.35, 8.75, 0.0, math.radians(-55)) if t < 9.3 else Mo.ramp(t, 9.3, 9.8, math.radians(-55), 0.15)
        mouth = 1.0 + 1.6 * Mo.ramp(t, 8.3, 8.6, 0, 1)
        driver_pose(ctx, head_yaw=yaw, head_tilt=math.radians(-8), mouth=mouth, f=f)


def S05(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.TR(f, (-15, 2 - 8 * u, 12.5))
        tgt = ctx.TR(f, (0, -8 - 6 * u, 1.5))
        ctx.key_cam(f, loc, tgt, lens=20, shake=0.03)


def S06(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.TR(f, (-6.2 + 1.2 * u, -14.5 - 2.0 * u, 3.4 + 2.5 * sm(u)))
        root = ctx.blade(f, 2.5)
        tgt = ctx.TR(f, (0, -19.5, 3.0)) * (1 - sm(u) * 0.6) + (root + Vector((0, 0, 3))) * (sm(u) * 0.6)
        ctx.key_cam(f, loc, tgt, lens=19, shake=0.02)


def S07(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.TR(f, (-9.5, -12 - 3 * u, 1.5))
        tgt = ctx.blade(f, 26)
        ctx.key_cam(f, loc, tgt, lens=17, roll=math.radians(-4), shake=0.02)
    ctx.label("BLADE LIFTER", int(15.5 * FPS), ctx.f1, lambda f: ctx.blade(f, 12))


def S08(ctx):
    lay = json.load(open(ctx.layout_path))
    hs = lay["h1_houses"]
    cx = sum(h[0] for h in hs) / len(hs); cy = sum(h[1] for h in hs) / len(hs)
    cz = W.tz(cx, cy)
    for f in ctx.frames():
        u = ctx.u(f)
        loc = Vector((cx - 16 + 8 * u, cy - 26, cz + 15 - 3 * u))
        tgt = Vector((cx + 4, cy + 6, cz + 11))
        ctx.key_cam(f, loc, tgt, lens=17, shake=0.04)


def S09(ctx):
    s0, centre, r = R.arc_s(3)
    cz = W.tz(centre[0], centre[1])
    for f in ctx.frames():
        u = ctx.u(f)
        ang = math.radians(-115 + 25 * u)
        loc = Vector((centre[0] + math.cos(ang) * 95, centre[1] + math.sin(ang) * 95, cz + 52 - 6 * u))
        tgt = ctx.T(f, (0, -8, 2)) * 0.6 + ctx.blade(f, 30) * 0.4
        ctx.key_cam(f, loc, tgt, lens=20, shake=0.03)


WIND_DIR = None


def _wind_dir(ctx, f):
    st, Mt, Mtr = ctx.state(f)
    r = Mtr.to_3x3() @ Vector((1, 0, 0))   # trailer right = roll direction
    r.z = 0
    return r.normalized()


def S10(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.TR(f, (-11 + 2 * u, -31 + 2 * u, 2.4))
        tgt = ctx.blade(f, 22)
        ctx.key_cam(f, loc, tgt, lens=16, roll=math.radians(3), shake=0.03)
    wd = _wind_dir(ctx, ctx.f0)
    wind_streaks(ctx, lambda f: ctx.blade(f, 25) - wd * 10, wd, n=60, box_size=(70, 30, 60),
                 f_start=int(22.3 * FPS), length=8)


def S11(ctx):
    st0, Mt0, Mtr0 = ctx.state(ctx.f0)
    wd = _wind_dir(ctx, ctx.f0)
    fwd = (Mtr0.to_3x3() @ Vector((0, 1, 0))); fwd.z = 0; fwd.normalize()
    base = Mtr0 @ Vector((0, -6, 0))
    for f in ctx.frames():
        u = ctx.u(f)
        loc = base + fwd * (24 - 3 * u) - wd * (24 - 2 * u) + Vector((0, 0, 14 - 2 * u))
        tgt = ctx.TR(f, (0, -12, 2)) * 0.75 + ctx.blade(f, 25) * 0.25
        tgt.z = max(tgt.z, base.z + 4)
        shake = 0.05 + (0.45 if int(26.0 * FPS) <= f <= int(26.6 * FPS) else 0)
        ctx.key_cam(f, loc, tgt, lens=18, shake=shake)
    wind_streaks(ctx, lambda f: ctx.blade(f, 25) - wd * 8, wd, n=70, box_size=(90, 50, 70),
                 f_end=int(26.1 * FPS), length=9)
    f_hit = int(26.05 * FPS)
    cs = [tuple(ctx.blade(f_hit, d)) for d in range(10, 62, 6)] + [tuple(ctx.TR(f_hit, (2, y, 0)) ) for y in (-4, -12, -20)]
    dust_burst(ctx, cs, f_hit, n=40, size=2.6, rise=3.5, spread=7)


def S12(ctx):
    o = bpy.data.objects
    # crane parked in the opposite lane beside the lifter
    st, Mt, Mtr = ctx.state(ctx.f0)
    crane = o["Crane"]
    pc = Mtr @ Vector((-8.5, -8.0, 0))
    crane.location = (pc.x, pc.y, W.tz(pc.x, pc.y) + 0.1)
    yaw = math.atan2((Mtr.to_3x3() @ Vector((0, 1, 0))).y, (Mtr.to_3x3() @ Vector((0, 1, 0))).x) - math.pi / 2
    crane.rotation_euler = (0, 0, yaw + math.pi)
    piv = o["CraneBoomPivot"]
    piv.rotation_euler = (math.radians(42), 0, math.radians(-22))
    bpy.context.view_layer.update()
    hook = o["CraneHook"]
    tip = o["CraneBoomTip"].matrix_world.translation
    ring_top = ctx.blade(ctx.f0, 1.05) + (Mtr.to_3x3() @ Vector((0, 0, 0)))
    for f in ctx.frames():
        a = Mo.ring_open(f) or 0.0
        o["RING_HALF_A"].rotation_euler = (0, a, 0)
        o["RING_HALF_B"].rotation_euler = (0, -a, 0)
        o["RING_HALF_A"].keyframe_insert("rotation_euler", frame=f)
        o["RING_HALF_B"].keyframe_insert("rotation_euler", frame=f)
        rt = ctx.blade(f, 1.05)
        hp = rt * 0.0 + Vector((rt.x, rt.y, rt.z + 2.6)) * 1.0
        hook.location = tip * 0.0 + Vector((tip.x * 0.15 + hp.x * 0.85, tip.y * 0.15 + hp.y * 0.85, hp.z + 0.6))
        hook.keyframe_insert("location", frame=f)
        u = ctx.u(f)
        e = sm(min(1, u * 1.6))
        loc = ctx.TR(f, (14 - 9.0 * e, -10 - 6 * e, 9 - 2.5 * e))
        tgt = ctx.TR(f, (0, -19.5, 4.5)) * (1 - e) + ctx.blade(f, 1.0) * e
        ctx.key_cam(f, loc, tgt, lens=18 + 6 * e, shake=0.02)
    _crane_cable(ctx, tip, hook)
    ctx.label("TURNING RING", int(27.4 * FPS), ctx.f1, lambda f: ctx.blade(f, 1.0) + Vector((0, 0, 2.0)))


def _crane_cable(ctx, tip, hook):
    cm = mat("Cable", (0.02, 0.02, 0.02), rough=0.5)
    from common import cyl
    cab = cyl("CraneCable", 0.03, 1.0, (0, 0, 0), material=cm, c=ctx.sc.collection, verts=6)
    for f in ctx.frames():
        bpy.context.scene.frame_set(f)
        h = hook.matrix_world.translation + Vector((0, 0, 1.0))
        d = tip - h
        cab.location = (tip + h) / 2
        cab.rotation_mode = "QUATERNION"
        cab.rotation_quaternion = d.to_track_quat("Z", "Y")
        cab.scale = (1, 1, d.length)
        cab.keyframe_insert("location", frame=f)
        cab.keyframe_insert("rotation_quaternion", frame=f)
        cab.keyframe_insert("scale", frame=f)


def S13(ctx):
    wd = None
    for f in ctx.frames():
        u = ctx.u(f)
        st, Mt, Mtr = ctx.state(f)
        if wd is None:
            r = Mtr.to_3x3() @ Vector((1, 0, 0)); r.z = 0; wd = r.normalized()
            fwd = Mtr.to_3x3() @ Vector((0, 1, 0)); fwd.z = 0; fwd.normalize()
        p_hi = ctx.blade(f, 46 - 6 * u)
        loc = p_hi - wd * 11 + fwd * (7 - 3 * u) + Vector((0, 0, 5))
        tgt = ctx.blade(f, 8) * 0.55 + ctx.TR(f, (0, 30, -10)) * 0.45
        ctx.key_cam(f, loc, tgt, lens=17, roll=math.radians(-6), shake=0.05)
    wind_streaks(ctx, lambda f: ctx.blade(f, 38) - wd * 4, wd, n=60, box_size=(70, 30, 50), length=4)


def S14(ctx):
    st, Mt, Mtr = ctx.state(ctx.f0)
    r = Mtr.to_3x3() @ Vector((1, 0, 0)); r.z = 0; wd = r.normalized()
    for f in ctx.frames():
        u = ctx.u(f)
        tip = ctx.blade(f, 61)
        mid = ctx.blade(f, 50)
        axis = (tip - mid).normalized()
        loc = tip + axis * 2.2 - wd * (3.4 - 0.6 * u) + Vector((0, 0, 0.6))
        tgt = tip - axis * 7.0
        ctx.key_cam(f, loc, tgt, lens=24, shake=0.03)
    wind_streaks(ctx, lambda f: ctx.blade(f, 58), wd, n=26, box_size=(40, 14, 20), length=3)


def S15(ctx):
    nd = bpy.data.objects["GAUGE_NEEDLE"]
    for f in ctx.frames():
        u = ctx.u(f)
        t = f / FPS
        e = sm(Mo.ramp(t, 39.7, 40.3, 0, 1, fn=lambda x: x))
        loc = ctx.T(f, (-0.22 + 0.15 * e, 5.25, 3.02))
        tgt = ctx.T(f, (0.05, 5.62, 2.74)) * (1 - e) + ctx.T(f, (0.58, 5.0, 2.85)) * e
        ctx.key_cam(f, loc, tgt, lens=15, shake=0.006)
        a = math.radians(-110) + math.radians(150) * sm(Mo.ramp(t, 38.9, 39.8, 0, 1, fn=lambda x: x)) \
            + math.radians(6) * math.sin(t * 9)
        nd.rotation_euler = (0, 0, -a)
        nd.keyframe_insert("rotation_euler", frame=f)
        driver_pose(ctx, head_yaw=math.radians(-25) * e, head_tilt=math.radians(-12), mouth=1.0 + 0.6 * e, f=f)


def _escort(ctx, ahead=38.0):
    drive_prop(ctx, "EscortJeep", lambda f: Mo.state(f)["s"] + ahead, 1.4)


def S16(ctx):
    _escort(ctx)
    for f in ctx.frames():
        u = ctx.u(f)
        e = sm(u)
        loc = ctx.T(f, (0.5 + 7 * e, 11 + 3 * e, 15 - 7 * e))
        tgt = ctx.T(f, (0, 1.5 - 2 * e, 2.5))
        ctx.key_cam(f, loc, tgt, lens=17, shake=0.03)
    pop_scale("HORNS", int(42.35 * FPS), ctx.frames())


def S17(ctx):
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.T(f, (-0.25, 5.55, 3.3))
        tgt = ctx.T(f, (0.55, 4.75, 2.92))
        ctx.key_cam(f, loc, tgt, lens=16, shake=0.005)
        t = f / FPS
        driver_pose(ctx, head_yaw=math.radians(-18), head_tilt=math.radians(-4),
                    mouth=1.0 + 0.8 * abs(math.sin(t * 9)), f=f, arm_up=1.0)


def S18(ctx):
    _escort(ctx, 46.0)
    for f in ctx.frames():
        u = ctx.u(f)
        loc = ctx.T(f, (0.6, 13.5 + 2 * u, 2.3 + 0.6 * u))
        tgt = ctx.T(f, (0, 5, 2.8 + 0.6 * u))
        ctx.key_cam(f, loc, tgt, lens=19, shake=0.02)
    pop_scale("ODC_SIGN", int(44.35 * FPS), ctx.frames())


def S19(ctx):
    _escort(ctx, 40.0)
    drive_prop(ctx, "Bike1", lambda f: Mo.state(f)["s"] + 90 - (f - ctx.f0) / FPS * 8.0, -2.0, reverse=True)
    for f in ctx.frames():
        u = ctx.u(f)
        st, Mt, Mtr = ctx.state(f)
        p, h, n = R.at(st["s"] + 62 + 6 * u)
        loc = Vector((p[0] + n[0] * 14, p[1] + n[1] * 14, p[2] + 34 + 26 * sm(u)))
        tgt = ctx.T(f, (0, -6, 0)) * 0.7 + ctx.blade(f, 30) * 0.3
        ctx.key_cam(f, loc, tgt, lens=19, shake=0.03)
    ctx.label("70+ METERS", int(48.0 * FPS), ctx.f1, lambda f: ctx.blade(f, 40))


def S20(ctx):
    _escort(ctx, 40.0)
    s0, centre, r = R.arc_s(9)
    for f in ctx.frames():
        u = ctx.u(f)
        st, Mt, Mtr = ctx.state(f)
        p, h, n = R.at(st["s"] + 30)
        loc = Vector((p[0] - n[0] * 13 + 0, p[1] - n[1] * 13, p[2] + 21 - 2 * u))
        tgt = ctx.T(f, (0, -3, 3.0)) * 0.8 + ctx.blade(f, 20) * 0.2
        ctx.key_cam(f, loc, tgt, lens=18, shake=0.02)


SHOT_FN = {k: globals()[k] for k, _, _ in Mo.SHOTS}
