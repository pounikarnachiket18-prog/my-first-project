"""Build blender/traffic.blend from the user's low-poly traffic pack (assets/traffic_src/source/Ai.fbx).

Each vehicle becomes collection "TV_<key>" holding a root empty "TV_<key>" at ground level (front = +Y,
origin under the middle of the body), its body mesh, and its wheels as separate objects pivoting at the
wheel centre (custom prop wheel_r), so the traffic rig can spin them. Night head/tail light patches use
the shared veh_head / veh_tail materials that rig.apply_tod drives.

    /root/bpyenv/bin/python blender/build_traffic.py
"""
import bpy, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "assets/traffic_src")
OUT = os.path.join(HERE, "traffic.blend")

# body object -> (key, kind). kind "heavy" drives in the left (slow) lane and counts as a truck in shots.
BODIES = {
    "BodyAmbulance": ("ambulance", "heavy"),
    "BodyBus": ("schoolbus", "heavy"),
    "BodyCityBus": ("citybus", "heavy"),
    "BodyGarbageTruck": ("garbage", "heavy"),
    "BodyCubara": ("cubara", "car"),
    "BodyLiga": ("liga", "car"),
    "BodyPoliceSedan": ("police", "car"),
    "BodyPost_Van_Low": ("postvan", "car"),
    "BodyRdServTruck": ("servicetruck", "car"),
    "SedanBody": ("sedan", "car"),
    "Terra": ("terra", "car"),
}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, "source/Ai.fbx"))

# ---------------------------------------------------------------- materials: re-point textures, tidy nodes
tex_dir = os.path.join(SRC, "textures")
for img in bpy.data.images:
    base = os.path.basename(img.filepath)
    p = os.path.join(tex_dir, base)
    if os.path.exists(p):
        img.filepath = p
        img.reload()
    else:
        print("missing texture", base)


def has_alpha(img):
    if img.channels < 4 and not img.filepath.lower().endswith(("decal.png", "decals.png")):
        return False
    px = img.pixels[:]
    return min(px[3::4]) < 0.9 if img.channels == 4 else True


for m in bpy.data.materials:
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    for n in list(nt.nodes):
        if n.type == "NORMAL_MAP":
            nt.nodes.remove(n)
    texs = [n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image]
    decal = "decal" in m.name.lower()
    for n in texs:
        for l in list(n.outputs["Alpha"].links):
            nt.links.remove(l)
    if decal and texs:
        nt.links.new(texs[0].outputs["Alpha"], b.inputs["Alpha"])
        m.blend_method = "HASHED"
    else:
        b.inputs["Alpha"].default_value = 1.0
        m.blend_method = "OPAQUE"
    for n in texs[1:]:
        nt.nodes.remove(n)
    b.inputs["Roughness"].default_value = 0.35 if "optics" in m.name.lower() else 0.5
    b.inputs["Coat Weight"].default_value = 0.0 if decal else 0.35
    b.inputs["Specular IOR Level"].default_value = 0.5

head = bpy.data.materials.new("veh_head")
head.use_nodes = True
hb = head.node_tree.nodes["Principled BSDF"]
hb.inputs["Base Color"].default_value = (1, 1, 0.9, 1)
hb.inputs["Emission Color"].default_value = (1, 0.95, 0.85, 1)
hb.inputs["Emission Strength"].default_value = 0.3
tail = bpy.data.materials.new("veh_tail")
tail.use_nodes = True
tb = tail.node_tree.nodes["Principled BSDF"]
tb.inputs["Base Color"].default_value = (0.6, 0, 0, 1)
tb.inputs["Emission Color"].default_value = (1, 0.05, 0.02, 1)
tb.inputs["Emission Strength"].default_value = 0.3

# ---------------------------------------------------------------- bake transforms into the meshes
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)


def bbox(o):
    vs = [v.co for v in o.data.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return mn, mx


wheels = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in BODIES]
groups = {name: [] for name in BODIES}
for w in wheels:
    mn, mx = bbox(w)
    c = (mn + mx) / 2
    for name in BODIES:
        bmn, bmx = bbox(bpy.data.objects[name])
        if bmn.x - 0.3 <= c.x <= bmx.x + 0.3 and bmn.y - 0.3 <= c.y <= bmx.y + 0.3:
            groups[name].append(w)
            break
    else:
        print("unassigned wheel", w.name)

lib = bpy.data.collections.new("TrafficLibrary")
bpy.context.scene.collection.children.link(lib)


def light_patch(name, bvh, x, z, y_from, direction, mat, col, parent, w=0.34, h=0.14):
    hit = bvh.ray_cast(Vector((x, y_from, z)), Vector((0, direction, 0)), 30.0)
    if hit[0] is None:
        return None
    y = hit[0].y - direction * 0.025
    me = bpy.data.meshes.new(name)
    V = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
    me.from_pydata(V, [], [(0, 1, 2, 3) if direction < 0 else (3, 2, 1, 0)])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = parent
    return ob


report = []
for name, (key, kind) in BODIES.items():
    body = bpy.data.objects[name]
    ws = groups[name]
    bmn, bmx = bbox(body)
    ground = min(bbox(w)[0].z for w in ws)
    centre = Vector(((bmn.x + bmx.x) / 2, (bmn.y + bmx.y) / 2, ground))
    # front direction: the axle with the widest (dual) tyres is the rear; for cars the pack faces -Y
    front_neg_y = True
    if ws:
        ys = sorted(ws, key=lambda w: (bbox(w)[0].y + bbox(w)[1].y) / 2)
        wmin = max(bbox(w)[1].x - bbox(w)[0].x for w in ys[:2])
        wmax = max(bbox(w)[1].x - bbox(w)[0].x for w in ys[-2:])
        if wmin > wmax * 1.3:              # duals at the -Y end -> rear is -Y -> front is +Y
            front_neg_y = False
    M = Matrix.Translation(-centre)
    if front_neg_y:
        M = Matrix.Rotation(math.pi, 4, "Z") @ M
    col = bpy.data.collections.new("TV_" + key)
    lib.children.link(col)
    root = bpy.data.objects.new("TV_" + key, None)
    root.empty_display_type = "ARROWS"
    col.objects.link(root)
    for o in [body] + ws:
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
        o.data.transform(M)
    body.name = f"TV_{key}_body"
    body.parent = root
    radii = []
    for i, w in enumerate(sorted(ws, key=lambda w: bbox(w)[0].y)):
        mn, mx = bbox(w)
        c = (mn + mx) / 2
        w.data.transform(Matrix.Translation(-c))
        w.location = c
        w.parent = root
        w.name = f"TV_{key}_wheel{i}"
        w["wheel_r"] = (mx.z - mn.z) / 2
        radii.append(w["wheel_r"])
    bmn, bmx = bbox(body)
    root["kind"] = kind
    root["length"] = bmx.y - bmn.y
    root["width"] = bmx.x - bmn.x
    root["height"] = bmx.z
    # night light patches, found by ray casting onto the body's nose and tail
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    zl = min(0.78, 0.42 * bmx.z) if kind == "car" else 0.95
    xl = bmx.x - 0.38
    for sx in (-1, 1):
        light_patch(f"TV_{key}_head{sx}", bvh, sx * xl, zl, bmx.y + 2, -1, head, col, root)
        light_patch(f"TV_{key}_tail{sx}", bvh, sx * xl, zl + 0.05, bmn.y - 2, 1, tail, col, root)
    report.append((key, kind, round(bmx.y - bmn.y, 2), round(bmx.x - bmn.x, 2), round(bmx.z, 2), len(ws),
                   [round(r, 2) for r in radii], "front was -Y" if front_neg_y else "front was +Y"))

for o in list(bpy.data.objects):
    if not o.users_collection or (o.users_collection and o.users_collection[0] == bpy.context.scene.collection):
        bpy.data.objects.remove(o)
for r in report:
    print(*r)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT)
