"""Ground, Maharashtra countryside (fields, trees, Deccan-trap hills), sky and sun."""
import bpy, bmesh, math, random
from mathutils import Vector, kdtree


def _plane(name, size, z, mat, col, verts=None):
    if verts is None:
        h = size / 2
        verts = [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [tuple(range(len(verts)))])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def ground(col, M, infield_r=430):
    _plane("ground_fields", 9000, -0.08, M["fields"], col)
    n = 72
    disk = [(infield_r * math.cos(2 * math.pi * i / n), infield_r * math.sin(2 * math.pi * i / n) * 0.85, -0.06) for i in range(n)]
    _plane("ground_infield", 0, 0, M["grass"], col, verts=disk)


def _tree_templates(M, col):
    """three low-poly tree types: round neem, umbrella babul, tall slim (eucalyptus-like roadside)"""
    tcol = bpy.data.collections.get("TreeTemplates") or bpy.data.collections.new("TreeTemplates")
    if tcol.name not in col.children:
        col.children.link(tcol)
    tcol.hide_render = True
    tcol.hide_viewport = True
    temps = []

    def make(name, trunk_h, trunk_r, crown, leaf, squash=1.0, subdiv=1):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=trunk_r, radius2=trunk_r * 0.7, depth=trunk_h,
                              matrix=__import__("mathutils").Matrix.Translation((0, 0, trunk_h / 2)))
        me_t = bpy.data.meshes.new(name + "_trunk")
        bm.to_mesh(me_t)
        bm.free()
        bm = bmesh.new()
        rnd = random.Random(hash(name) & 0xffff)
        for (dx, dy, dz, r) in crown:
            res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
            for v in res["verts"]:
                v.co.z *= squash
                v.co += Vector((dx, dy, trunk_h + dz))
                v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * r * 0.08
        me_c = bpy.data.meshes.new(name + "_crown")
        bm.to_mesh(me_c)
        bm.free()
        me_c.materials.append(leaf)
        me_t.materials.append(M["trunk"])
        for p in me_c.polygons:
            p.use_smooth = False
        ot = bpy.data.objects.new(name + "_t", me_t)
        oc = bpy.data.objects.new(name + "_c", me_c)
        sub = bpy.data.collections.new(name)
        tcol.children.link(sub)
        sub.objects.link(ot)
        sub.objects.link(oc)
        temps.append(sub)

    make("neem", 2.2, 0.22, [(0, 0, 1.6, 2.4), (1.2, 0.4, 1.2, 1.6), (-1.1, -0.5, 1.3, 1.7), (0.2, -0.9, 2.4, 1.5)], M["leaf_a"])
    make("babul", 2.6, 0.18, [(0, 0, 0.8, 2.8), (1.4, 0.6, 0.6, 1.8), (-1.3, -0.4, 0.7, 1.9)], M["leaf_c"], squash=0.45)
    make("roadside", 4.5, 0.2, [(0, 0, 2.2, 1.6), (0.2, 0.3, 3.6, 1.2), (-0.3, -0.1, 1.2, 1.3)], M["leaf_b"], squash=1.4)
    return temps


def trees(col, M, road_paths, count=3200, radius=1300, clear=18.0, seed=7, inner_count=260):
    """scatter tree instances, keeping `clear` metres from every road sample"""
    temps = _tree_templates(M, col)
    kd_pts = []
    for p in road_paths:
        for i in range(0, len(p.p), 3):
            kd_pts.append(p.p[i])
    kd = kdtree.KDTree(len(kd_pts))
    for i, v in enumerate(kd_pts):
        kd.insert(Vector((v.x, v.y, 0)), i)
    kd.balance()
    tc = bpy.data.collections.get("Trees") or bpy.data.collections.new("Trees")
    if tc.name not in col.children:
        col.children.link(tc)
    rnd = random.Random(seed)
    placed = 0
    tries = 0

    def put(x, y):
        nonlocal placed
        co, idx, dist = kd.find(Vector((x, y, 0)))
        if dist < clear + (kd_pts[idx].z * 2.0):
            return
        inst = bpy.data.objects.new(f"tree{placed}", None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = rnd.choice(temps)
        inst.location = (x, y, -0.08)
        inst.rotation_euler.z = rnd.uniform(0, math.tau)
        s = rnd.uniform(1.6, 2.6)          # stylised chunky trees like the reference
        inst.scale = (s, s, s * rnd.uniform(0.9, 1.15))
        tc.objects.link(inst)
        placed += 1

    # clustered rows along field edges + random
    while placed < count and tries < count * 6:
        tries += 1
        if rnd.random() < 0.5:
            # clusters (farm groves / village)
            cx, cy = rnd.uniform(-radius, radius), rnd.uniform(-radius, radius)
            for _ in range(rnd.randint(3, 9)):
                put(cx + rnd.gauss(0, 14), cy + rnd.gauss(0, 14))
        else:
            put(rnd.uniform(-radius, radius), rnd.uniform(-radius, radius))
    for _ in range(inner_count):                    # sparse trees inside the interchange infield
        put(rnd.uniform(-380, 380), rnd.uniform(-380, 380))
    return tc


def hills(col, M, seed=3, n=30, r_min=4200, r_max=6500):
    """flat-topped Deccan-trap mesas on the horizon"""
    rnd = random.Random(seed)
    hc = bpy.data.collections.get("Hills") or bpy.data.collections.new("Hills")
    if hc.name not in col.children:
        col.children.link(hc)
    for i in range(n):
        ang = rnd.uniform(0, math.tau)
        rr = rnd.uniform(r_min, r_max)
        cx, cy = rr * math.cos(ang), rr * math.sin(ang)
        w = rnd.uniform(350, 900)
        h = rnd.uniform(90, 260)
        seg = 14
        bm = bmesh.new()
        base, top = [], []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rx = w * (1 + rnd.uniform(-0.15, 0.15))
            ry = w * 0.45 * (1 + rnd.uniform(-0.15, 0.15))
            base.append(bm.verts.new((cx + rx * math.cos(a), cy + ry * math.sin(a), -2)))
            tt = rnd.uniform(0.45, 0.7)
            top.append(bm.verts.new((cx + rx * tt * math.cos(a), cy + ry * tt * math.sin(a), h * rnd.uniform(0.92, 1.05))))
        for k in range(seg):
            bm.faces.new((base[k], base[(k + 1) % seg], top[(k + 1) % seg], top[k]))
        bm.faces.new(list(reversed(top)))
        me = bpy.data.meshes.new(f"hill{i}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(M["hill_far"] if rr > 3400 else M["hill"])
        ob = bpy.data.objects.new(f"hill{i}", me)
        hc.objects.link(ob)
    return hc


def sky_and_sun(scene, sun_elev=42, sun_rot=150, sun_strength=3.2, sky_strength=0.16):
    w = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        if n.type not in ("BACKGROUND", "OUTPUT_WORLD"):
            nt.nodes.remove(n)
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        pass
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg = nt.nodes["Background"]
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = sky_strength
    sun = bpy.data.objects.get("SUN")
    if not sun:
        sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN"))
        scene.collection.objects.link(sun)
    sun.data.energy = sun_strength
    sun.data.angle = math.radians(2.0)
    sun.data.color = (1.0, 0.96, 0.9)
    sun.rotation_euler = (math.radians(90 - sun_elev), 0, math.radians(sun_rot + 90))
    return sky, sun
