"""All 3D shots of the reel (Script B timing). Each builder sets up a scene and returns its frame count.

Run through render_shot.py. Coordinates: track along +X at y=0, platform on +Y.
"""
import math
import random
import os
import bpy
from mathutils import Vector
import lib
import people
from lib import M

FPS = 30
SPACE = os.path.join(lib.ASSETS, "space")

SHIRTS = [(0.55, 0.08, 0.06), (0.05, 0.25, 0.45), (0.7, 0.5, 0.1), (0.85, 0.85, 0.82), (0.1, 0.35, 0.2),
          (0.45, 0.15, 0.35), (0.75, 0.4, 0.15), (0.2, 0.5, 0.55), (0.6, 0.6, 0.15), (0.35, 0.2, 0.55)]
BLOUSES = [(0.75, 0.1, 0.1), (0.9, 0.6, 0.1), (0.1, 0.45, 0.35), (0.5, 0.1, 0.45), (0.15, 0.25, 0.6)]
PANTS = [(0.03, 0.035, 0.06), (0.12, 0.1, 0.08), (0.05, 0.05, 0.05), (0.2, 0.22, 0.28), (0.55, 0.5, 0.4)]
YELLOW = (0.02, 0.30, 0.34)  # Ramesh's shirt (deep teal: reads clearly against warm skin and sunset)
WHITE = (0.86, 0.86, 0.84)
GREY_HAIR = (0.32, 0.31, 0.3)
WHITE_HAIR = (0.62, 0.62, 0.6)

# ---------------------------------------------------------------- helpers


def cam_keys(cam, keys):
    """keys: [(frame, loc, target)] with bezier ease between."""
    prev = None
    for f, loc, tgt in keys:
        cam.location = loc
        q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
        e = q.to_euler("XYZ", prev) if prev is not None else q.to_euler()
        prev = e
        cam.rotation_euler = e
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def lin_keys(obj, attr, keys):
    for f, v in keys:
        setattr(obj, attr, v)
        obj.keyframe_insert(attr, frame=f)
    lib._linear(obj)


def spin_wheels(wheels, metres_per_frame, frames):
    ang = metres_per_frame / 0.46
    for w in wheels:
        w.keyframe_insert("rotation_euler", frame=0)
        w.rotation_euler.y += ang * frames
        w.keyframe_insert("rotation_euler", frame=frames)
        w.rotation_euler.y -= ang * frames
        lib._linear(w)


def coach_proto(name="CoachProto", tail=False):
    """Build one lettered coach into its own (unlinked) collection for cheap instancing."""
    before = set(bpy.data.objects)
    root, bogies = lib.coach(name, 0.0, 0.0)
    lib.coach_lettering(root, 0.0, 0.0)
    if tail:
        tail_marks(0.0)
    new = [o for o in bpy.data.objects if o not in before]
    coll = bpy.data.collections.new(name)
    wheels = []
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        if "_ws" in o.name:
            wheels.append(o)
    return coll, wheels


def instance_train(coll, n, x0=0.0, y=0.0, gap=0.5, z=0.0, axis="X"):
    root = bpy.data.objects.new("TrainInst", None)
    lib.link(root)
    for i in range(n):
        e = bpy.data.objects.new("ci%d" % i, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = coll
        lib.link(e)
        d = x0 + i * (lib.COACH_LEN + gap)
        e.location = (d, y, z) if axis == "X" else (0, y, d)
        if axis == "Z":
            e.rotation_euler = (0, -math.pi / 2, 0)
        e.parent = root
    return root


def tail_marks(x0, y=0.0, d=-1):
    """Last-coach markers: yellow X board + red tail lamp on the coach end at x0 (d=-1: end faces -X, +1: faces +X)."""
    ym = lib.principled("TailYellow", (0.95, 0.75, 0.05), rough=0.5)
    red = lib.principled("TailLamp", (1, 0.05, 0.02), emit=(1, 0.05, 0.02), emit_str=25)
    for a in (1, -1):
        b = lib.box("TailX", (0.05, 0.12, 1.3), (x0 + d * 0.33, y, 2.6), ym)
        b.rotation_euler.x = math.radians(40 * a)
    lib.box("TailXPlate", (0.03, 1.0, 1.0), (x0 + d * 0.31, y, 2.6), M.paint_blue)
    lib.cyl("TailLampL", 0.12, 0.1, (x0 + d * 0.33, y - 0.9, 1.7), rot=(0, math.pi / 2, 0), mat=red)


def station(L=260, x0=-140, board=None, people=0, seed=4, canopy=True, crowd_box=(-38, 6, 3.0, 9.5)):
    lib.track(L, y=0, x0=x0)
    lib.track(L, y=-5.2, x0=x0)
    lib.platform(L, y_edge=1.75, x0=x0)
    if canopy:
        lib.canopy(70, y_edge=1.75, x0=x0 - 10)
    lib.catenary(L, y=0, x0=x0, side=-1)
    lib.box("Ground", (3000, 3000, 0.1), (0, 0, -0.42), M.ground)
    for i, (tx, ty, sc) in enumerate([(-60, -22, 1.4), (-30, -28, 1.1), (5, -35, 1.6), (40, -26, 1.2), (-95, -30, 1.5),
                                      (70, -40, 1.8), (-20, 30, 1.5), (30, 34, 1.3), (-70, 28, 1.6)]):
        lib.tree("Tree%d" % i, (tx, ty, -0.4), sc, seed=i)
    if board:
        lib.station_board(*board)
    return []


def crowd(n, box_, seed=4, f_end=120, avoid=None, speed=(0.035, 0.05)):
    """Platform walkers moving roughly along +/-X inside box_=(x0,x1,y0,y1)."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = rnd.uniform(box_[0], box_[1])
        y = rnd.uniform(box_[2], box_[3])
        if avoid and avoid[0] < x < avoid[1] and y > avoid[2]:
            x = rnd.uniform(box_[0], avoid[0])
        d = rnd.choice([-1, 1])
        v = rnd.uniform(*speed) * f_end
        dy = rnd.uniform(-0.15, 0.15) * v
        fem = rnd.random() < 0.35
        people.walker("W%d" % i, ((x, y, 0.75), (x + d * v, y + dy, 0.75)), 1, f_end, step_frames=3, female=fem,
                   shirt=rnd.choice(BLOUSES if fem else SHIRTS), pants=rnd.choice(PANTS), skin=rnd.randrange(4),
                   h=rnd.uniform(1.52, 1.66) if fem else rnd.uniform(1.62, 1.8))
    return out


def sunset(**kw):
    a = dict(sun_elev=5.0, sun_rot=25, strength=0.45, haze=0)
    a.update(kw)
    return lib.golden_hour_world(**a)


def cam(loc, tgt, lens=28, dof=None, fstop=4.0):
    return lib.camera(loc, tgt, lens=lens, dof_dist=dof, fstop=fstop)

# ---------------------------------------------------------------- S01 platform establishing (0-4 s)


def s01():
    N = 120
    station(board=((-7.0, 7.6, 3.4), 74))
    tr, wheels = lib.train(7, x0=-150, y=0)
    crowd(26, (-38, 6, 3.0, 9.5), seed=4, f_end=N, avoid=(-12, 8, 5.0))
    sunset()
    c = cam((12.5, 4.6, 1.3), (-25, -0.4, 2.6), lens=24, dof=16)
    cam_keys(c, [(1, (14.5, 4.9, 1.15), (-25, -0.4, 2.5)), (N, (9.0, 4.4, 1.45), (-25, -0.4, 2.7))])
    return N

# ---------------------------------------------------------------- S02 crowd from above (4-6 s)


def s02():
    N = 60
    station(board=((-7.0, 7.6, 3.4), 74), canopy=False)
    lib.train(8, x0=-160, y=0)
    crowd(70, (-45, 15, 2.6, 9.6), seed=9, f_end=N)
    sunset(sun_elev=7)
    c = cam((22, 22, 14), (-10, 3, 0), lens=30)
    cam_keys(c, [(1, (22, 22, 13), (-10, 3, 0)), (N, (18, 20, 16), (-12, 2.5, 0))])
    return N

# ---------------------------------------------------------------- S03 overhead open coach 39 -> 80 (6-8.5 s)


def open_coach_people(seed=3):
    rnd = random.Random(seed)
    seats = []
    for b in range(8):
        bx = 1.4 + b * 2.6
        for face, dx in ((1, 0.0), (-1, 1.7)):
            for k in range(3):
                seats.append((bx + dx, -1.25 + k * 0.5, face))
        for face, dx in ((1, 0.2), (-1, 1.5)):
            seats.append((bx + dx, 1.15, face))
    rnd.shuffle(seats)
    return seats


def s03():
    N = 75
    lib.box("Ground", (3000, 3000, 0.1), (0, 0, -0.42), M.ground)
    lib.track(300, y=0, x0=-120)
    L = 22.0
    zf = 1.25  # floor height
    floor = lib.grunge(lib.principled("CoachFloor", (0.28, 0.27, 0.26), rough=0.7), 8, 0.2)
    seatm = lib.grunge(lib.principled("SeatBlue", (0.03, 0.09, 0.32), rough=0.55), 12, 0.15)
    lib.box("CFloor", (L, 3.1, 0.1), (L / 2, 0, zf), floor)
    for sgn in (-1, 1):
        lib.box("CWall", (L, 0.08, 1.2), (L / 2, sgn * 1.56, zf + 0.6), M.paint_blue)
        lib.box("CWallTop", (L, 0.14, 0.06), (L / 2, sgn * 1.56, zf + 1.22), M.gold)
    for ex in (0, L):
        lib.box("CEnd", (0.08, 3.1, 1.2), (ex, 0, zf + 0.6), M.paint_blue)
    lib.box("CUnder", (L, 3.0, 1.0), (L / 2, 0, zf - 0.5), M.under)
    for b in range(8):
        bx = 1.4 + b * 2.6
        for dx in (0.0, 1.7):
            lib.box("Bench", (0.5, 1.6, 0.45), (bx + dx, -0.75, zf + 0.22), seatm, bevel=0.04)
            lib.box("BenchBack", (0.1, 1.6, 0.6), (bx + dx + (-0.25 if dx == 0 else 0.25), -0.75, zf + 0.7), seatm, bevel=0.03)
        for dx in (0.2, 1.5):
            lib.box("SideSeat", (0.5, 0.55, 0.45), (bx + dx, 1.15, zf + 0.22), seatm, bevel=0.04)
    seats = open_coach_people()
    rnd = random.Random(11)
    folk = []
    for i, (x, y, face) in enumerate(seats):
        fem = rnd.random() < 0.3
        p = people.person("S%d" % i, (x, y, zf + 0.45 - 0.86), shirt=rnd.choice(BLOUSES if fem else SHIRTS), pants=rnd.choice(PANTS),
                       skin=rnd.randrange(4), seated=True, female=fem, heading=0 if face > 0 else math.pi, h=rnd.uniform(1.6, 1.78))
        folk.append(p)
    # 39 seated first, the rest + standing appear at frame 32
    extra = folk[39:]
    for k in range(80 - len(folk)):
        x = 1.0 + (k % 16) * 1.3 + rnd.uniform(-0.2, 0.2)
        y = 0.45 + rnd.uniform(-0.12, 0.12)
        fem = rnd.random() < 0.3
        extra.append(people.person("St%d" % k, (x, y, zf + 0.05), shirt=rnd.choice(BLOUSES if fem else SHIRTS), pants=rnd.choice(PANTS),
                                skin=rnd.randrange(4), female=fem, heading=rnd.uniform(0, 6.28), h=rnd.uniform(1.6, 1.78)))
    for p in extra:
        lib.set_visible(p, 1, False)
        lib.set_visible(p, 32, True)
    lib._constant_all(extra)
    sunset(sun_elev=28, sun_rot=60, strength=0.55)
    c = cam((L / 2 - 5, -6.5, 12.5), (L / 2 - 2, 0, zf), lens=30)
    cam_keys(c, [(1, (L / 2 - 6.5, -6.0, 13.5), (L / 2 - 3, 0, zf)), (N, (L / 2 - 3.5, -4.5, 10.5), (L / 2 - 1.5, 0, zf))])
    return N

# ---------------------------------------------------------------- S04 endless train pull-back (8.5-12 s)


def s04():
    N = 105
    lib.box("Ground", (20000, 20000, 0.1), (0, 0, -0.42), M.ground)
    coll, wheels = coach_proto()
    instance_train(coll, 220, x0=-20, y=0)
    lib.box("BallastLong", (6000, 4.2, 0.35), (2800, 0, -0.2), M.ballast)
    for s in (-1, 1):
        lib.box("RailLong", (6000, 0.075, 0.22), (2800, s * 0.72, 0.08), M.rail)
    rnd = random.Random(2)
    for i in range(40):
        lib.tree("T%d" % i, (rnd.uniform(-30, 1500), rnd.choice([-1, 1]) * rnd.uniform(14, 120), -0.4), rnd.uniform(1.2, 2.2), seed=i)
    lib.catenary(1600, y=0, x0=-40, side=-1, spacing=60)
    sunset(sun_elev=4, sun_rot=40, haze=0)
    c = cam((-8, 6, 5), (20, 0, 2), lens=24)
    cam_keys(c, [(1, (-10, 7, 4.5), (25, 0, 2.2)), (N, (-45, 26, 32), (300, 0, 0))])
    return N

# ---------------------------------------------------------------- space shots


def space_world(stars=True, strength=1.0, sun_dir=(-0.55, -0.8, 0.25)):
    w = bpy.data.worlds.new("Space")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    tc = n.new("ShaderNodeTexCoord")
    v = n.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 300
    l.new(tc.outputs["Generated"], v.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.05
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    l.new(v.outputs["Distance"], ramp.inputs["Fac"])
    neb = n.new("ShaderNodeTexNoise")
    neb.inputs["Scale"].default_value = 2.0
    l.new(tc.outputs["Generated"], neb.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "ADD"
    mix.inputs["Factor"].default_value = 0.035
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    l.new(neb.outputs["Color"], mix.inputs["B"])
    bg = n["Background"]
    bg.inputs["Strength"].default_value = strength
    l.new(mix.outputs["Result"], bg.inputs["Color"])
    sun = bpy.data.lights.new("SpaceSun", "SUN")
    sun.energy = 5.0
    sun.color = (1.0, 0.96, 0.9)
    so = bpy.data.objects.new("SpaceSun", sun)
    lib.link(so)
    so.rotation_euler = Vector(sun_dir).to_track_quat("Z", "Y").to_euler()
    return so


def earth(radius=5.0, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=128, ring_count=64)
    e = bpy.context.active_object
    e.name = "Earth"
    bpy.ops.object.shade_smooth()
    m, n, l = lib.new_mat("EarthM")
    b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(SPACE, "earth_atmos_2048.jpg"))
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    sp = n.new("ShaderNodeTexImage")
    sp.image = bpy.data.images.load(os.path.join(SPACE, "earth_specular_2048.jpg"))
    sp.image.colorspace_settings.name = "Non-Color"
    inv = n.new("ShaderNodeMapRange")
    inv.inputs["To Min"].default_value = 0.85
    inv.inputs["To Max"].default_value = 0.25
    l.new(sp.outputs["Color"], inv.inputs["Value"])
    l.new(inv.outputs["Result"], b.inputs["Roughness"])
    e.data.materials.append(m)
    # clouds
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius * 1.008, location=loc, segments=128, ring_count=64)
    cl = bpy.context.active_object
    cl.name = "Clouds"
    bpy.ops.object.shade_smooth()
    cm, cn, cll = lib.new_mat("CloudM")
    cb = cn["Principled BSDF"]
    ct = cn.new("ShaderNodeTexImage")
    ct.image = bpy.data.images.load(os.path.join(SPACE, "earth_clouds_1024.png"))
    cb.inputs["Base Color"].default_value = (1, 1, 1, 1)
    cll.new(ct.outputs["Alpha"] if ct.image.channels == 4 else ct.outputs["Color"], cb.inputs["Alpha"])
    cl.data.materials.append(cm)
    # atmosphere rim
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius * 1.045, location=loc, segments=96, ring_count=48)
    at = bpy.context.active_object
    at.name = "Atmos"
    bpy.ops.object.shade_smooth()
    am, an, al = lib.new_mat("AtmosM")
    an.remove(an["Principled BSDF"])
    lw = an.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pw = an.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.5
    al.new(lw.outputs["Facing"], pw.inputs[0])
    em = an.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.55, 1.0, 1)
    em.inputs["Strength"].default_value = 3.0
    tr = an.new("ShaderNodeBsdfTransparent")
    mx = an.new("ShaderNodeMixShader")
    al.new(pw.outputs["Value"], mx.inputs["Fac"])
    al.new(tr.outputs["BSDF"], mx.inputs[1])
    al.new(em.outputs["Emission"], mx.inputs[2])
    al.new(mx.outputs["Shader"], an["Material Output"].inputs["Surface"])
    at.data.materials.append(am)
    at.visible_shadow = False
    for o in (cl, at):
        o.parent = e
        o.location = (0, 0, 0)
    return e, cl


def moon(radius=1.4, loc=(0, 0, 30)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=128, ring_count=64)
    mo = bpy.context.active_object
    mo.name = "Moon"
    bpy.ops.object.shade_smooth()
    m, n, l = lib.new_mat("MoonM")
    b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(SPACE, "moon_1024.jpg"))
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    l.new(t.outputs["Color"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.95
    mo.data.materials.append(m)
    return mo


def india_up(e, target=(0.0, -0.55, 0.835)):
    """Rotate the Earth so India (22N, 78E) points along `target` (world), with north kept roughly up."""
    u_t, v_t = (78 + 180) / 360.0, (22 + 90) / 180.0
    me = e.data
    uv = me.uv_layers.active.data
    best, q = 1e9, None
    for poly in me.polygons:
        for li in poly.loop_indices:
            u, v = uv[li].uv
            dd = (u - u_t) ** 2 + (v - v_t) ** 2
            if dd < best:
                best, q = dd, me.vertices[me.loops[li].vertex_index].co.normalized()
    t = Vector(target).normalized()
    rot = q.rotation_difference(t)
    # twist about t so the globe's north pole leans upward (+Z)
    n = rot @ Vector((0, 0, 1))
    n_proj = (n - t * n.dot(t)).normalized()
    z_proj = (Vector((0, 0, 1)) - t * t.z).normalized()
    ang = n_proj.angle(z_proj) if n_proj.length > 0 and z_proj.length > 0 else 0.0
    if n_proj.cross(z_proj).dot(t) < 0:
        ang = -ang
    from mathutils import Quaternion
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = Quaternion(t, ang) @ rot


def rake(n_coaches, proto="RakeProto"):
    """Loco + coaches in a root's local frame: loco nose at x=0, coaches behind along -X."""
    root = bpy.data.objects.new("Rake", None)
    lib.link(root)
    lo, lw = locomotive(-19.0, 0.0)
    lo.parent = root
    coll, cw = coach_proto(proto)
    for i in range(n_coaches):
        e = bpy.data.objects.new("rc%d" % i, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = coll
        lib.link(e)
        e.location = (-19.5 - (i + 1) * (lib.COACH_LEN + 0.5), 0, 0)
        e.parent = root
    return root, lw + cw


def space_track(length, x0=-50.0):
    """Railway laid through space: steel rails, glowing sleepers, lit girder and guide lights. Local +X."""
    root = bpy.data.objects.new("SpaceTrack", None)
    lib.link(root)
    glow = lib.principled("TrackGlow", (0.3, 0.6, 1.0), emit=(0.25, 0.55, 1.0), emit_str=12)
    gold = lib.principled("SleeperGlow", (1.0, 0.7, 0.3), emit=(1.0, 0.62, 0.25), emit_str=5)
    girder = lib.grunge(lib.principled("Girder", (0.08, 0.09, 0.11), rough=0.4, metal=0.9), 3, 0.2)
    objs = []
    objs.append(lib.box("SGirder", (length, 2.2, 0.8), (x0 + length / 2, 0, -0.45), girder))
    sl = lib.box("SSleeper", (0.26, 2.6, 0.12), (x0, 0, 0.03), gold)
    lib.array(sl, int(length / 1.3), (1.3, 0, 0))
    objs.append(sl)
    for sd in (-1, 1):
        objs.append(lib.box("SRail", (length, 0.075, 0.12), (x0 + length / 2, sd * 0.72, 0.13), M.rail))
        objs.append(lib.box("SEdgeLight", (length, 0.06, 0.06), (x0 + length / 2, sd * 1.15, -0.1), glow))
    # lattice ribs under the girder every 12 m
    rib = lib.box("SRib", (0.3, 3.2, 0.3), (x0, 0, -0.95), girder)
    lib.array(rib, int(length / 12), (12.0, 0, 0))
    objs.append(rib)
    for o in objs:
        o.parent = root
    return root


def orient(obj, d):
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector(d).normalized().to_track_quat("X", "Z")


def s05():
    """Earth departure: the train climbs a railway out of India; the camera pulls back to reveal the whole Earth."""
    N = 75
    space_world(strength=1.4)
    R = 600.0
    e, cl = earth(R, (0, 0, 0))
    india_up(e)
    p = Vector((0.0, -0.55, 0.835)).normalized()
    d = (p + Vector((0.55, 0.0, 0.25))).normalized()
    start = p * (R - 5)
    tr = space_track(3600, x0=0)
    tr.location = start
    orient(tr, d)
    root, wheels = rake(18)
    orient(root, d)
    v = 3.2
    s0 = 120.0
    lin_keys(root, "location", [(1, tuple(start + d * s0)), (N, tuple(start + d * (s0 + v * (N - 1))))])
    spin_wheels(wheels, v, N)
    motion_blur(True, 0.35)
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    nose1 = start + d * s0
    nose2 = start + d * (s0 + v * (N - 1))
    c1 = nose1 + d * 40 + side * 45 + up * 15
    c = cam(tuple(c1), tuple(nose1 - d * 120), lens=30, dof=None)
    far = p * 2900 + side * 700 + up * 300
    cam_keys(c, [(1, tuple(c1), tuple(nose1 - d * 120)),
                 (22, tuple(nose2 - d * 40 + side * 90 + up * 40), tuple(nose1 + d * 60 - p * 40)),
                 (N, tuple(far), tuple(p * 300 + d * 500))])
    c.data.clip_end = 100000
    return N


def s06():
    """Space run: along the space railway, Earth recedes behind, the Moon grows ahead; the train reaches it."""
    N = 105
    sun = space_world(strength=1.4, sun_dir=(0.5, 0.8, 0.35))
    # light flips at the cut (frame 26) so both the look-back and the chase views are front-lit
    sun.rotation_euler = Vector((0.5, 0.8, 0.35)).to_track_quat("Z", "Y").to_euler()
    sun.keyframe_insert("rotation_euler", frame=1)
    sun.rotation_euler = Vector((-0.55, 0.8, 0.3)).to_track_quat("Z", "Y").to_euler()
    sun.keyframe_insert("rotation_euler", frame=26)
    for fc in lib._iter_fcurves(sun):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    L = 4000.0
    space_track(L + 4, x0=-200)
    mr = 320.0
    mo = moon(mr, (L + mr - 6, 0, -40))
    mo.rotation_euler = (0.2, 0.0, 2.4)
    # lunar terminal: a glowing gold arch where the line meets the Moon
    bpy.ops.mesh.primitive_torus_add(major_radius=6.5, minor_radius=0.45, location=(L - 1.0, 0, 2.0),
                                     rotation=(0, math.radians(90), 0))
    arch = bpy.context.active_object
    arch.data.materials.append(lib.principled("ArchGlow", (1.0, 0.75, 0.35), emit=(1.0, 0.65, 0.25), emit_str=18))
    earth_loc = Vector((-2600.0, -1500.0, -300.0))
    e, cl = earth(600.0, tuple(earth_loc))
    x0, x1 = 0.0, L - 8.0
    xa = lambda f: x0 + (x1 - x0) * (1 - (1 - (f - 1) / (N - 1)) ** 2)
    cam1 = Vector((xa(1) + 40, 40, 12))
    india_up(e, tuple((cam1 - earth_loc).normalized()))
    root, wheels = rake(14)
    v = (x1 - x0) / (N - 1)
    lin_keys(root, "location", [(f, (xa(f), 0, 0)) for f in range(1, N + 1)])
    spin_wheels(wheels, v * 0.02, N)
    motion_blur(False)
    c = cam(tuple(cam1), (xa(1) - 120, 0, 0), lens=24)
    # camera follows the train frame by frame (no bezier lag): look-back until the cut, then a chase to the Moon
    def ss(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)
    chase = [(26, (-120, 30, 42), (400, 0, -25)), (60, (-140, 24, 50), (330, 0, -32)),
             (85, (-150, 40, 45), (260, 0, -30))]
    keys = []
    for f in range(1, N + 1):
        x = xa(f)
        if f <= 25:
            keys.append((f, (x + 40, 40, 12), (x - 120, 0, 0)))
            continue
        if f <= chase[-1][0]:
            for (fa, la, ta), (fb, lb, tb) in zip(chase, chase[1:]):
                if fa <= f <= fb:
                    t = ss((f - fa) / (fb - fa))
                    lo = [la[i] + (lb[i] - la[i]) * t for i in range(3)]
                    to = [ta[i] + (tb[i] - ta[i]) * t for i in range(3)]
                    break
            keys.append((f, (x + lo[0], lo[1], lo[2]), (x + to[0], to[1], to[2])))
        else:
            fa, la, ta = chase[-1]
            p0 = Vector((xa(fa) + la[0], la[1], la[2]))
            t0 = Vector((xa(fa) + ta[0], ta[1], ta[2]))
            p1, t1 = Vector((L - 170, 110, 40)), Vector((L - 10, 0, -20))
            t = ss((f - fa) / (N - fa))
            keys.append((f, tuple(p0.lerp(p1, t)), tuple(t0.lerp(t1, t))))
    cam_keys(c, keys)
    lib._linear(c)
    c.data.clip_end = 100000
    return N

# ---------------------------------------------------------------- S07 last coach (18-20 s)


def s07():
    N = 60
    station(board=((14.0, 7.2, 3.4), 205), canopy=False)
    # train extends to -X; its rear end (last coach) is at x=0
    root, wheels = lib.train(3, x0=-3 * 24 + 0.5, y=0)
    tail_marks(0.0, d=1)
    people.walker("Ramesh", ((9.0, 5.5, 0.75), (2.0, 2.6, 0.75)), 1, N, step_frames=3, shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1)
    crowd(6, (-30, -8, 4.5, 9), seed=21, f_end=N)
    sunset(sun_elev=6, sun_rot=60)
    c = cam((12, 9.5, 2.2), (-2, 0.5, 2.0), lens=28, dof=12)
    cam_keys(c, [(1, (13, 10, 2.0), (-2, 0.5, 2.0)), (N, (10.5, 8.6, 2.3), (-2, 0.5, 2.0))])
    return N

# ---------------------------------------------------------------- level crossing (20-29 s)


def locomotive(x0, y=0.0):
    """Original electric loco: royal blue, gold chevron, nose at +X end (x0 + 19)."""
    parts = []
    L = 19.0
    zc = lib.BODY_Z0 + lib.BODY_H / 2
    parts.append(lib.box("LocoBody", (L - 2.5, lib.COACH_W, lib.BODY_H), (x0 + (L - 2.5) / 2, y, zc), M.paint_blue, bevel=0.08))
    nose = lib.box("LocoNose", (2.5, lib.COACH_W - 0.1, lib.BODY_H), (x0 + L - 1.25, y, zc), M.paint_blue, bevel=0.25)
    for v in nose.data.vertices:
        if v.co.x > 0 and v.co.z > 0:
            v.co.x -= 1.0  # slope the windscreen
    parts.append(nose)
    for s in (-1, 1):
        for dz in (-0.05, 0.05):
            st = lib.box("Chev", (1.9, 0.08, 0.16), (x0 + L - 0.85 + 0.02, y + s * 0.65, lib.BODY_Z0 + 0.75 + dz * 0), M.gold)
            st.rotation_euler.z = 0
        cv = lib.box("ChevSide", (L - 2.0, lib.COACH_W + 0.03, 0.1), (x0 + (L - 2.0) / 2, y, lib.BODY_Z0 + 0.65), M.gold)
    parts.append(lib.box("LocoGlass", (0.06, lib.COACH_W - 0.6, 0.75), (x0 + L - 0.55, y, lib.BODY_Z0 + 2.15), M.glass))
    parts[-1].rotation_euler.y = math.radians(-24)
    head = lib.principled("Headlight", (1, 0.95, 0.8), emit=(1, 0.92, 0.75), emit_str=60)
    for s in (-1, 1):
        parts.append(lib.cyl("HL", 0.13, 0.08, (x0 + L + 0.02, y + s * 0.95, lib.BODY_Z0 + 0.9), rot=(0, math.pi / 2, 0), mat=head))
    parts.append(lib.cyl("HLtop", 0.16, 0.08, (x0 + L - 0.75, y, lib.BODY_Z0 + lib.BODY_H - 0.1), rot=(0, math.pi / 2, 0), mat=head))
    for i in range(5):
        parts.append(lib.box("Grille", (1.6, 0.04, 0.06), (x0 + 5 + (i % 2) * 6, y + lib.COACH_W / 2 + 0.01, lib.BODY_Z0 + 1.6 + (i // 2) * 0.18), M.under))
    parts.append(lib.box("LocoRoof", (L - 3, 2.2, 0.35), (x0 + (L - 3) / 2 + 0.5, y, lib.BODY_Z0 + lib.BODY_H + 0.1), M.roof, bevel=0.05))
    parts.append(lib.box("Panto", (0.08, 1.6, 0.08), (x0 + 4, y, lib.BODY_Z0 + lib.BODY_H + 1.4), M.steel))
    parts.append(lib.box("PantoArm", (1.6, 0.06, 0.06), (x0 + 4.6, y, lib.BODY_Z0 + lib.BODY_H + 0.8), M.steel))
    parts[-1].rotation_euler.y = math.radians(-35)
    parts.append(lib.box("LocoUF", (L - 2, lib.COACH_W - 0.5, 0.5), (x0 + L / 2, y, lib.BODY_Z0 - 0.2), M.under))
    body = lib.join(parts, "Loco")
    wheels = []
    for bx in (3.6, L - 3.6):
        b = lib.bogie("LocoBg", x0 + bx, y)
        wheels += [bpy.data.objects[w] for w in b["wheels"]]
        b.parent = body
        for w in b["wheels"]:
            bpy.data.objects[w].parent = body
    return body, wheels


def stripe_mat():
    m, n, l = lib.new_mat("BoomStripes")
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    mth = n.new("ShaderNodeMath")
    mth.operation = "MULTIPLY"
    mth.inputs[1].default_value = 1.6
    l.new(sep.outputs["X"], mth.inputs[0])
    fr = n.new("ShaderNodeMath")
    fr.operation = "FRACT"
    l.new(mth.outputs["Value"], fr.inputs[0])
    gt = n.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    l.new(fr.outputs["Value"], gt.inputs[0])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.75, 0.03, 0.02, 1)
    mix.inputs["B"].default_value = (0.9, 0.9, 0.88, 1)
    l.new(gt.outputs["Value"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    return m


def crossing(barrier_down_frame=None, f_lower=(1, 30)):
    lib.box("Ground", (3000, 3000, 0.1), (0, 0, -0.42), M.ground)
    lib.track(600, y=0, x0=-300)
    asphalt = lib.grunge(lib.principled("Asphalt", (0.05, 0.05, 0.055), rough=0.8), 6, 0.2)
    lib.box("Road", (7.0, 600, 0.1), (0, 0, -0.3), asphalt)
    lib.box("RoadPanel", (7.0, 3.2, 0.06), (0, 0, 0.17), lib.grunge(lib.principled("Panel", (0.25, 0.24, 0.22), rough=0.8), 6, 0.2))
    wm = lib.principled("RoadWhite", (0.85, 0.85, 0.82), rough=0.6)
    for i in range(40):
        yy = 5 + i * 4
        lib.box("Dash", (0.15, 2.0, 0.02), (0, yy, -0.24), wm)
        lib.box("Dash", (0.15, 2.0, 0.02), (0, -yy, -0.24), wm)
    lib.box("StopLine", (3.4, 0.35, 0.02), (1.7, 3.6, -0.24), wm)
    for s in (-1, 1):
        lib.box("Edge", (0.12, 600, 0.02), (s * 3.3, 0, -0.24), wm)
    # barrier on camera side (+Y), pivot at x=-4.2
    bm = stripe_mat()
    post = lib.box("BarrierPost", (0.4, 0.4, 1.3), (-4.2, 3.4, 0.4), lib.principled("PostW", (0.85, 0.85, 0.82), rough=0.5), bevel=0.04)
    pivot = bpy.data.objects.new("BoomPivot", None)
    lib.link(pivot)
    pivot.location = (-4.2, 3.4, 1.05)
    boom = lib.box("Boom", (8.4, 0.12, 0.12), (-4.2 + 4.2, 3.4, 1.05), bm, bevel=0.02)
    boom.parent = pivot
    boom.location = (4.2, 0, 0)
    cw = lib.box("Counterweight", (0.8, 0.25, 0.25), (-0.5, 0, 0), M.under)
    cw.parent = pivot
    cw.location = (-0.5, 0, 0)
    red = lib.principled("WarnRed", (1, 0.03, 0.02), emit=(1, 0.05, 0.02), emit_str=30)
    lamp = lib.cyl("WarnLamp", 0.16, 0.12, (-4.6, 3.4, 1.6), rot=(math.pi / 2, 0, 0), mat=red)
    lib.box("LampPole", (0.1, 0.1, 1.9), (-4.6, 3.55, 0.6), M.pole)
    if f_lower:
        pivot.rotation_euler.y = math.radians(-85)
        pivot.keyframe_insert("rotation_euler", frame=f_lower[0])
        pivot.rotation_euler.y = 0
        pivot.keyframe_insert("rotation_euler", frame=f_lower[1])
    # far-side barrier, already down
    fb = lib.box("BoomFar", (8.4, 0.12, 0.12), (4.2, -3.4, 1.05), bm, bevel=0.02)
    lib.box("BarrierPostFar", (0.4, 0.4, 1.3), (8.4, -3.4, 0.4), lib.principled("PostW2", (0.85, 0.85, 0.82), rough=0.5), bevel=0.04)
    lib.catenary(600, y=0, x0=-300, side=-1, spacing=50)
    rnd = random.Random(5)
    for i in range(24):
        lib.tree("CT%d" % i, (rnd.uniform(-160, 160), rnd.choice([-1, 1]) * rnd.uniform(12, 60), -0.4), rnd.uniform(1.1, 2.0), seed=40 + i)
    # dry grass tufts near the road
    gm = lib.principled("Grass", (0.22, 0.25, 0.07), rough=0.9)
    for i in range(60):
        x = rnd.choice([-1, 1]) * rnd.uniform(3.6, 12)
        yy = rnd.uniform(2.6, 14)
        g = lib.cyl("Tuft", rnd.uniform(0.15, 0.3), rnd.uniform(0.2, 0.5), (x, yy, -0.2), mat=gm, verts=6)
    return pivot, lamp


def moving_rake(x_start, speed, frames, n_coaches=30, y=0.0, loco=True):
    """Loco + coaches heading +X, nose at x_start at frame 1."""
    root = bpy.data.objects.new("Rake", None)
    lib.link(root)
    wheels = []
    if loco:
        lo, lw = locomotive(-19.0, y)
        lo.parent = root
        wheels += lw
    coll, cw = coach_proto("RakeProto")
    for i in range(n_coaches):
        e = bpy.data.objects.new("rc%d" % i, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = coll
        lib.link(e)
        e.location = (-19.5 - (i + 1) * (lib.COACH_LEN + 0.5), y, 0)
        e.parent = root
    lin_keys(root, "location", [(1, (x_start, 0, 0)), (frames, (x_start + speed * (frames - 1), 0, 0))])
    spin_wheels(wheels + cw, speed, frames)
    return root


def motion_blur(on=True, shutter=0.5):
    s = bpy.context.scene
    s.render.use_motion_blur = on
    s.render.motion_blur_shutter = shutter


def s08():
    """Wide: Ramesh waits, boom lowers, the loco thunders in (20-24 s)."""
    N = 120
    crossing(f_lower=(8, 40))
    people.person("Ramesh", (0.9, 6.0, -0.25), shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, heading=-math.pi / 2)
    speed = 0.93
    moving_rake(-95, speed * 1.4, N, n_coaches=10)
    motion_blur(True, 0.4)
    sunset(sun_elev=6, sun_rot=15)
    c = cam((1.4, 13.0, 1.7), (-0.8, 0, 2.1), lens=26, dof=7.5, fstop=5.6)
    cam_keys(c, [(1, (1.6, 14.0, 1.7), (-0.8, 0, 2.1)), (N, (1.2, 11.5, 1.6), (-0.8, 0, 2.2))])
    return N


def s09():
    """Close behind his shoulder: coaches streak past at 100 km/h (24-26 s)."""
    N = 60
    crossing(f_lower=None)
    people.person("Ramesh", (0.9, 5.0, -0.25), shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, heading=-math.pi / 2)
    moving_rake(40, 0.93, N, n_coaches=8, loco=False)
    motion_blur(True, 0.5)
    sunset(sun_elev=6, sun_rot=15)
    c = cam((1.5, 7.6, 1.8), (0.2, 0, 1.9), lens=30, dof=2.6, fstop=2.8)
    cam_keys(c, [(1, (1.6, 7.8, 1.75), (0.2, 0, 1.9)), (N, (1.4, 7.3, 1.8), (0.2, 0, 1.9))])
    return N


def s10():
    """Profile: the wait. Beard grows over 6 months, light cycles (26-29 s)."""
    N = 90
    crossing(f_lower=None)
    vers = [people.person("R%d" % i, (0.9, 5.2, -0.25), shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, heading=-math.pi / 2, beard=b)
            for i, b in enumerate((0.0, 0.5, 1.0))]
    for i, v in enumerate(vers):
        lib.set_visible(v, 1, i == 0)
        lib.set_visible(v, 30, i == 1)
        lib.set_visible(v, 60, i == 2)
    lib._constant_all(vers)
    moving_rake(60, 0.93, N, n_coaches=14, loco=False)
    motion_blur(True, 0.5)
    sun = sunset(sun_elev=6, sun_rot=15)
    # time passing: light dips at each month jump
    for f, e in ((1, 4.5), (26, 4.5), (30, 1.2), (34, 4.5), (56, 4.5), (60, 1.2), (64, 4.5)):
        sun.data.energy = e
        sun.data.keyframe_insert("energy", frame=f)
    c = cam((6.5, 5.6, 1.6), (0.0, 3.6, 1.6), lens=35, dof=5.6, fstop=2.8)
    cam_keys(c, [(1, (6.9, 5.7, 1.6), (0.0, 3.4, 1.6)), (N, (5.9, 5.5, 1.62), (0.0, 3.6, 1.62))])
    return N

# ---------------------------------------------------------------- interiors (29-32, 43-48 s)


def coach_interior(seat_len=3.0, long_bench=False):
    wallm = lib.grunge(lib.principled("IntWall", (0.72, 0.68, 0.6), rough=0.6), 4, 0.15)
    seatm = lib.grunge(lib.principled("SeatBlue2", (0.03, 0.09, 0.34), rough=0.5), 10, 0.15)
    floor = lib.grunge(lib.principled("IntFloor", (0.3, 0.29, 0.27), rough=0.5), 8, 0.2)
    W = 7.0 if long_bench else 4.0
    D = 11 if long_bench else 5   # long-bench shot's camera sits further back: keep floor/ceiling under it
    lib.box("IFloor", (W + 4, D, 0.1), (0, D / 2 - 2, -0.05), floor)
    lib.box("IBack", (W + 4, 0.1, 3.0), (0, -1.5, 1.5), wallm)
    lib.box("ICeil", (W + 4, D, 0.1), (0, D / 2 - 2, 3.0), wallm)
    lib.box("IFascia", (W + 4, 0.12, 0.25), (0, -1.38, 2.3), M.paint_blue)
    # window with moving landscape outside
    win_w = 1.6
    for wx in ([-1.8, 1.8] if long_bench else [0.0]):
        lib.box("IWinFrame", (win_w + 0.16, 0.06, 1.06), (wx, -1.44, 1.75), M.frame)
        for k in range(4):
            lib.box("IWinBar", (win_w, 0.05, 0.03), (wx, -1.41, 1.45 + k * 0.2), M.frame)
    land = lib.new_mat("Landscape")
    m, n, l = land
    b = n["Principled BSDF"]
    n.remove(b)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.6
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (1.0, 0.72, 0.4, 1)
    ramp.color_ramp.elements[1].color = (0.35, 0.5, 0.9, 1)
    l.new(sep.outputs["Z"], ramp.inputs["Fac"])
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.9
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    l.new(noise.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], em.inputs["Color"])
    l.new(em.outputs["Emission"], n["Material Output"].inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -1.75, 1.75), rotation=(math.pi / 2, 0, 0))
    lp = bpy.context.active_object
    lp.scale = (W + 4, 1.4, 1)
    lp.data.materials.append(m)
    lp.visible_shadow = False
    mp.inputs["Location"].keyframe_insert("default_value", frame=1)
    mp.inputs["Location"].default_value = (12.0, 0, 0)
    mp.inputs["Location"].keyframe_insert("default_value", frame=160)
    # cut the window holes: back wall split into pieces around the windows
    bpy.data.objects["IBack"].hide_render = True
    xs = [-1.8, 1.8] if long_bench else [0.0]
    edges = [-(W + 4) / 2] + sum([[x - win_w / 2, x + win_w / 2] for x in xs], []) + [(W + 4) / 2]
    for i in range(0, len(edges), 2):
        a_, b_ = edges[i], edges[i + 1]
        lib.box("IBackSeg", (b_ - a_, 0.1, 3.0), ((a_ + b_) / 2, -1.5, 1.5), wallm)
    for x in xs:
        lib.box("IBackLow", (win_w, 0.1, 1.22), (x, -1.5, 0.61), wallm)
        lib.box("IBackHigh", (win_w, 0.1, 0.72), (x, -1.5, 2.64), wallm)
    # bench + backrest
    bl = W - 0.4
    lib.box("Bench", (bl, 0.6, 0.12), (0, -0.95, 0.46), seatm, bevel=0.05)
    lib.box("BenchBase", (bl, 0.5, 0.4), (0, -1.0, 0.2), M.under, bevel=0.02)
    lib.box("Backrest", (bl, 0.12, 0.62), (0, -1.33, 0.88), seatm, bevel=0.05)
    for k in range(int(bl / 0.85)):
        lib.box("Seam", (0.02, 0.62, 0.02), (-bl / 2 + (k + 1) * 0.85, -0.95, 0.53), M.under)
    lib.box("Rack", (bl, 0.5, 0.04), (0, -1.2, 2.45), M.steel)
    bottle = lib.principled("Bottle", (0.1, 0.4, 0.8), rough=0.1, transmission=0.6)
    lib.cyl("BottleA", 0.04, 0.24, (bl / 2 - 0.3, -1.25, 1.3), mat=bottle)
    # interior light
    li = bpy.data.lights.new("Tube", "AREA")
    li.energy = 260
    li.size = 3.0
    li.color = (1.0, 0.92, 0.8)
    lo = bpy.data.objects.new("Tube", li)
    lib.link(lo)
    lo.location = (0, 0.5, 2.9)
    fill = bpy.data.lights.new("Fill", "AREA")
    fill.energy = 120
    fill.size = 4
    fo = bpy.data.objects.new("Fill", fill)
    lib.link(fo)
    fo.location = (0, 3.5, 1.8)
    fo.rotation_euler = (math.radians(90), 0, math.radians(180))
    w = bpy.data.worlds.new("IntWorld")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.2, 0.2, 0.22, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
    return bl


def seated(name, x, **kw):
    return people.person(name, (x, -0.95, 0.52 - 0.86), seated=True, heading=math.pi / 2, **kw)


def s11():
    """He finally sits — beard and all (29-32 s)."""
    N = 90
    coach_interior()
    seated("Ramesh", 0.0, shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, beard=1.0)
    c = cam((0, 3.2, 1.25), (0, -1, 1.15), lens=35, dof=4.1, fstop=4)
    cam_keys(c, [(1, (0.0, 3.6, 1.3), (0, -1, 1.15)), (N, (0.0, 2.6, 1.2), (0, -1, 1.15))])
    return N


def s15():
    """The bench gag: five seated, a sixth arrives with his bag (43-48 s)."""
    N = 150
    bl = coach_interior(long_bench=True)
    rnd = random.Random(7)
    cols = [(0.8, 0.35, 0.08), (0.15, 0.55, 0.45), (0.45, 0.2, 0.55), (0.5, 0.06, 0.15), (0.2, 0.55, 0.75)]
    xs = [-2.2, -1.25, -0.3, 0.65, 1.6]
    ppl = []
    for i, x in enumerate(xs):
        p = seated("B%d" % i, x, shirt=cols[i], pants=PANTS[i % len(PANTS)], skin=i, h=rnd.uniform(1.62, 1.76), female=(i == 1))
        ppl.append(p)
        # at "थोड़ा खिसकना" everyone shuffles left
        p.keyframe_insert("location", frame=95)
        p.location.x -= 0.28
        p.keyframe_insert("location", frame=115)
    people.walker("Guest", ((4.6, 0.4, 0.0), (2.6, 0.15, 0.0)), 30, 75, step_frames=3, shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, bag=True)
    g = bpy.data.objects["Guest"]
    # walker root scale trick to hide before entry/after sitting
    g.scale = (1, 1, 1)
    g.keyframe_insert("scale", frame=1)
    g.scale = (0.0001, 0.0001, 0.0001)
    g.keyframe_insert("scale", frame=118)
    g.scale = (1, 1, 1)
    g.keyframe_insert("scale", frame=117)
    lib._constant_all([g])
    sitter = seated("GuestSit", 2.3, shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, bag=True)
    lib.set_visible(sitter, 1, False)
    lib.set_visible(sitter, 118, True)
    lib._constant_all([sitter])
    c = cam((0.2, 5.4, 1.3), (0.2, -1, 1.1), lens=22, dof=6.3, fstop=5.6)
    cam_keys(c, [(1, (0.1, 5.6, 1.3), (0.1, -1, 1.1)), (N, (0.3, 5.1, 1.28), (0.3, -1, 1.1))])
    return N

# ---------------------------------------------------------------- father with the tiffin (32-39.5 s)


def trackside(L=400, x0=-100):
    lib.box("Ground", (3000, 3000, 0.1), (0, 0, -0.42), M.ground)
    lib.track(L, y=0, x0=x0)
    path = lib.grunge(lib.principled("Path", (0.42, 0.33, 0.22), rough=0.95), 3, 0.2)
    lib.box("Path", (L, 2.4, 0.08), (x0 + L / 2, 3.4, -0.34), path)
    lib.catenary(L, y=0, x0=x0, side=-1, spacing=45)
    rnd = random.Random(8)
    for i in range(18):
        lib.tree("PT%d" % i, (rnd.uniform(x0, x0 + L), rnd.uniform(14, 50), -0.4), rnd.uniform(1.2, 2.0), seed=60 + i)


def father_stage(name, hair, beard, stoop, f_vis, path, f0, f1, N):
    root, poses = people.walker(name, path, f0, f1, step_frames=3, shirt=WHITE, pants=WHITE, skin=3, kurta=True, style=3, glasses=False,
                             tiffin=True, hair=hair, beard=beard, h=1.68 - stoop)
    root.scale = (0.0001,) * 3
    root.keyframe_insert("scale", frame=1)
    root.scale = (1, 1, 1)
    root.keyframe_insert("scale", frame=f_vis[0])
    if f_vis[1] < N:
        root.scale = (0.0001,) * 3
        root.keyframe_insert("scale", frame=f_vis[1])
    lib._constant_all([root])
    for fc in lib._iter_fcurves(root):
        if fc.data_path == "location":
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    return root


def s12():
    N = 180
    trackside()
    coll, _ = coach_proto()
    instance_train(coll, 16, x0=-100, y=0)
    path = ((-6, 3.2, -0.3), (6.5, 3.2, -0.3))
    # three ages over the same walk: black hair -> grey -> white
    father_stage("Dad1", (0.02, 0.015, 0.01), 0.3, 0.0, (1, 60), path, 1, N, N)
    father_stage("Dad2", GREY_HAIR, 0.6, 0.03, (60, 120), path, 1, N, N)
    father_stage("Dad3", WHITE_HAIR, 1.0, 0.07, (120, N + 1), path, 1, N, N)
    sun = sunset(sun_elev=8, sun_rot=40)
    for f, e in ((1, 4.5), (56, 4.5), (60, 1.5), (64, 4.5), (116, 4.5), (120, 1.5), (124, 4.5)):
        sun.data.energy = e
        sun.data.keyframe_insert("energy", frame=f)
    c = cam((-6, 7.6, 1.5), (-6, 2.5, 1.25), lens=32, dof=4.4, fstop=4)
    cam_keys(c, [(1, (-5.6, 7.6, 1.5), (-5.6, 2.5, 1.25)), (N, (6.9, 7.6, 1.5), (6.9, 2.5, 1.25))])
    for fc in lib._iter_fcurves(c):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    return N


def s13():
    """Handover at the last coach door: both white-haired (38-39.5 s)."""
    N = 45
    trackside()
    lib.train(1, x0=-12, y=0)
    tail_marks(-12.0)
    people.person("DadGive", (-0.55, 3.1, -0.3), shirt=WHITE, pants=WHITE, skin=3, kurta=True, style=3, glasses=False, tiffin=True, reach=1.0,
               hair=WHITE_HAIR, beard=1.0, h=1.62, heading=0.0)
    people.person("RameshOld", (0.6, 3.1, -0.3), shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, beard=1.0, hair=WHITE_HAIR,
               heading=math.pi, reach=0.6)
    sunset(sun_elev=6, sun_rot=40)
    c = cam((0.0, 7.0, 1.5), (0, 3.0, 1.25), lens=40, dof=4.0, fstop=2.8)
    cam_keys(c, [(1, (-0.4, 7.4, 1.5), (0, 3.0, 1.3)), (N, (0.3, 6.6, 1.45), (0, 3.0, 1.3))])
    return N

# ---------------------------------------------------------------- S14 aerial endless train (39.5-43 s)


def s14():
    N = 105
    lib.box("Ground", (30000, 30000, 0.1), (0, 0, -0.42), M.ground)
    coll, _ = coach_proto()
    instance_train(coll, 260, x0=-30, y=0)
    lib.box("BallastLong", (7000, 4.2, 0.35), (3400, 0, -0.2), M.ballast)
    rnd = random.Random(12)
    for i in range(60):
        lib.tree("AT%d" % i, (rnd.uniform(-60, 2500), rnd.choice([-1, 1]) * rnd.uniform(15, 300), -0.4), rnd.uniform(1.4, 2.6), seed=90 + i)
    sunset(sun_elev=3.0, sun_rot=95)
    c = cam((-60, -40, 70), (400, 0, 0), lens=30)
    cam_keys(c, [(1, (-70, -45, 75), (400, 0, 0)), (N, (40, -30, 55), (600, 0, 0))])
    return N



# ---------------------------------------------------------------- kinnar blessing (48-51.5 s)
KINNAR_SAREE = (0.62, 0.02, 0.32)
KINNAR_BLOUSE = (0.05, 0.42, 0.22)


def s16():
    """After the squeeze, a kinnar walks down the coach clapping, stops, and blesses the bench; a note is offered."""
    N = 105
    coach_interior(long_bench=True)
    rnd = random.Random(7)
    cols = [(0.8, 0.35, 0.08), (0.15, 0.55, 0.45), (0.45, 0.2, 0.55), (0.5, 0.06, 0.15), (0.2, 0.55, 0.75)]
    xs = [-2.2, -1.25, -0.3, 0.65, 1.6]
    for i, x in enumerate(xs):   # the bench as it ends s15: shuffled left, guest squeezed in at the end
        seated("B%d" % i, x - 0.28, shirt=cols[i], pants=PANTS[i % len(PANTS)], skin=i, h=rnd.uniform(1.62, 1.76), female=(i == 1))
    seated("GuestSit", 2.3, shirt=YELLOW, style=0, glasses=False, pants=PANTS[0], skin=1, bag=True)
    kw = dict(female=True, shirt=KINNAR_BLOUSE, saree=KINNAR_SAREE, skin=2, h=1.74, style=0, glasses=False)
    root, poses = people.walker("Kinnar", ((5.4, 0.05, 0.0), (2.95, -0.3, 0.0)), 1, 48, step_frames=3, gesture=1, **kw)
    for p in poses:
        lib.set_visible(p, 49, False)
    lib._constant_all(poses)
    stand = people.person("KinnarBless", (2.9, -0.32, 0.0), heading=math.pi - 0.5, gesture=2, **kw)
    lib.set_visible(stand, 1, False)
    lib.set_visible(stand, 49, True)
    lib._constant_all([stand])
    # a ten-rupee note offered up from the guest's lap, taken at frame 88
    note = lib.box("Note", (0.15, 0.07, 0.004), (2.4, -0.5, 0.6), lib.principled("NoteGreen", (0.35, 0.55, 0.3), rough=0.6))
    lin_keys(note, "location", [(1, (2.4, -0.5, 0.6)), (58, (2.4, -0.5, 0.6)), (78, (2.62, -0.35, 1.02))])
    lib.set_visible(note, 1, True)
    lib.set_visible(note, 88, False)
    for fc in lib._iter_fcurves(note):
        if fc.data_path.startswith("hide"):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
    c = cam((2.0, 3.6, 1.3), (2.5, -0.6, 1.05), lens=30, dof=3.6, fstop=5.6)
    cam_keys(c, [(1, (2.2, 3.9, 1.3), (2.9, -0.6, 1.05)), (N, (2.5, 3.0, 1.25), (2.6, -0.6, 1.1))])
    return N


def lineup():
    """Test card: every character variant side by side (not used in the cut)."""
    lib.box("Floor", (30, 30, 0.1), (0, 0, -0.05), lib.principled("LF", (0.4, 0.38, 0.35), rough=0.7))
    sunset(sun_elev=30, sun_rot=40, strength=0.45)
    specs = [dict(style=0, shirt=YELLOW, glasses=False), dict(style=1), dict(style=2, glasses=True), dict(style=3, beard=1.0, hair=WHITE_HAIR),
             dict(female=True, shirt=BLOUSES[0]), dict(female=True, shirt=BLOUSES[2], saree=(0.12, 0.2, 0.6)),
             dict(female=True, shirt=KINNAR_BLOUSE, saree=KINNAR_SAREE, gesture=2, h=1.74),
             dict(kurta=True, shirt=WHITE, pants=WHITE, style=3, tiffin=True)]
    for i, sp in enumerate(specs):
        kw = dict(shirt=SHIRTS[i % len(SHIRTS)], pants=PANTS[i % len(PANTS)], skin=i % 4)
        kw.update(sp)
        people.person("L%d" % i, ((i - 3.5) * 0.75, 0, 0), heading=math.pi / 2 - 0.35, **kw)
    import os
    fx = float(os.environ.get("LX", "0"))
    if os.environ.get("LZOOM"):
        cam((fx, 2.6, 1.6), (fx, 0, 1.5), lens=50)
    else:
        cam((0, 9.5, 1.3), (0, 0, 1.0), lens=35)
    return 1

SHOTS = {
    "s01": s01, "s02": s02, "s03": s03, "s04": s04, "s05": s05, "s06": s06, "s07": s07, "s08": s08,
    "s09": s09, "s10": s10, "s11": s11, "s12": s12, "s13": s13, "s14": s14, "s15": s15, "s16": s16, "lineup": lineup,
}
