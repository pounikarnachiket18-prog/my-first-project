"""Build the hero car asset from the user's Mustang OBJ.

- removes the studio lights / backdrop and the 660k-face bolt mesh
- scales to real size (~4.8 m long), wheels on z=0, front = +Y
- splits the four wheels into spin rigs (front wheels also steer)
- metallic-blue paint, glass, chrome, lights
- JUST KNOW IT texture on the rear (and a new front) number plate

Output: blender/car.blend  (collection "HeroCar", root empty "CAR_ROOT")
Run:   /root/bpyenv/bin/python blender/build_car.py
"""
import bpy, bmesh, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OBJ = os.path.join(ROOT, "assets/car_src/Mustang 13.04.2021 Compressed.obj")
PLATE_TEX = os.path.join(ROOT, "assets/textures/plate_jki.png")
OUT = os.path.join(HERE, "car.blend")

PAINT_RGB = (0.012, 0.085, 0.42)   # metallic blue (brief); change here if the user wants another colour

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ)
sc = bpy.context.scene

DROP_PREFIX = ("Background_Drape", "Light", "alights", "Bolt",
               # hidden boolean cutters left in the source export
               "Arches", "Brake_Vents", "Door_Panel_Gap", "Exhaust_Cut_Out", "Front_Bottom_Bumper",
               "Front_Bumper", "Rear_Number_Plate_slot", "Bonnet_gaps", "Wheels")
for o in list(sc.objects):
    if o.name.startswith(DROP_PREFIX):
        bpy.data.objects.remove(o, do_unlink=True)

# ---------------------------------------------------------------- scale/place
SCALE = 4.80 / 9.55
TYRE_BOTTOM = -1.51
for o in sc.objects:
    o.data.transform(o.matrix_world)          # bake importer axis conversion
    o.data.transform(Matrix.Translation((0, 0, -TYRE_BOTTOM)))
    o.data.transform(Matrix.Scale(SCALE, 4))
    o.matrix_world = Matrix.Identity(4)

# ---------------------------------------------------------------- materials
def principled(name, color, metallic=0.0, rough=0.5, coat=0.0, emit=None, emit_str=0.0,
               transmission=0.0, alpha=1.0, ior=1.45):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.04
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

M = {
    "paint":   principled("JKI_Paint_Blue", PAINT_RGB, metallic=0.75, rough=0.32, coat=1.0),
    "glass":   principled("JKI_Glass_Tint", (0.02, 0.025, 0.03), metallic=0.0, rough=0.03, coat=0.0, ior=1.5),
    "black_m": principled("JKI_Black_Matte", (0.018, 0.018, 0.02), rough=0.65),
    "black_g": principled("JKI_Black_Gloss", (0.01, 0.01, 0.012), rough=0.18, coat=0.6),
    "chrome":  principled("JKI_Chrome", (0.85, 0.86, 0.88), metallic=1.0, rough=0.08),
    "metal":   principled("JKI_Dark_Metal", (0.16, 0.165, 0.17), metallic=0.9, rough=0.3),
    "rim":     principled("JKI_Rim_Alloy", (0.55, 0.56, 0.58), metallic=1.0, rough=0.22),
    "tyre":    principled("JKI_Tyre", (0.025, 0.025, 0.027), rough=0.85),
    "disc":    principled("JKI_Brake_Disc", (0.35, 0.35, 0.36), metallic=0.9, rough=0.45),
    "caliper": principled("JKI_Caliper_Red", (0.55, 0.02, 0.02), rough=0.35, coat=0.5),
    "lens":    principled("JKI_Lens", (0.9, 0.92, 0.95), rough=0.02, transmission=1.0, ior=1.5),
    "headlamp": principled("JKI_Headlamp", (1, 1, 1), emit=(1.0, 0.97, 0.9), emit_str=3.0),
    "plastic": principled("JKI_Trim", (0.03, 0.03, 0.032), rough=0.55),
}

# plate material with the logo image, mapped on UVs
pm = bpy.data.materials.new("JKI_Plate")
pm.use_nodes = True
nt = pm.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.35
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(PLATE_TEX)
tex.image.name = "plate_jki"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
M["plate"] = pm

REMAP = {
    "Gloss_Red": "paint", "Windows.001": "glass", "Matte_Black": "black_m", "Gloss_Black": "black_g",
    "Mirror": "chrome", "Material.001": "metal", "None": "plastic", "Material.002": "black_m",
    "Material.005": "chrome", "Material.006": "black_g", "Material.007": "chrome",
    "Glass.001": "lens", "Glass.002": "lens", "White_Light.001": "headlamp", "White_Light.003": "headlamp",
    "Material": "disc",
}

def remap_object(o, override=None):
    for i, slot in enumerate(o.material_slots):
        n = slot.material.name if slot.material else "None"
        key = override.get(n) if override and n in override else REMAP.get(n, "plastic")
        o.material_slots[i].material = M[key] if isinstance(key, str) else key

for o in list(sc.objects):
    if o.name.startswith(("Rubber", "Spokes", "Wheels", "Hub")):
        continue
    remap_object(o)

# ---------------------------------------------------------------- wheels
rub = next(o for o in sc.objects if o.name.startswith("Rubber"))
# wheel centres from tyre geometry per quadrant
centres = {}
for sx in (1, -1):
    for sy in (1, -1):
        vs = [v.co for v in rub.data.vertices if v.co.x * sx > 0 and v.co.y * sy > 0]
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        centres[(sx, sy)] = (mn + mx) / 2
WHEEL_R = (max(v.co.z for v in rub.data.vertices) - min(v.co.z for v in rub.data.vertices)) / 2
print("wheel radius m", WHEEL_R, centres)

def split_quadrants(o, keep_static_mats=()):
    """Return {(sx,sy): [objects]} splitting o by face-centre quadrant.
    Faces whose material is in keep_static_mats go into a separate 'static' list (calipers)."""
    out = {}
    for sx in (1, -1):
        for sy in (1, -1):
            for static in (False, True):
                if static and not keep_static_mats:
                    continue
                me = o.data.copy()
                bm = bmesh.new(); bm.from_mesh(me)
                kill = []
                for f in bm.faces:
                    c = f.calc_center_median()
                    mname = o.material_slots[f.material_index].material.name if o.material_slots[f.material_index].material else "None"
                    is_static = mname in keep_static_mats
                    if not (c.x * sx > 0 and c.y * sy > 0) or is_static != static:
                        kill.append(f)
                bmesh.ops.delete(bm, geom=kill, context="FACES")
                if not bm.faces:
                    bm.free(); bpy.data.meshes.remove(me); continue
                bm.to_mesh(me); bm.free()
                no = bpy.data.objects.new(f"{o.name.split('_')[0]}_{'R' if sx>0 else 'L'}{'F' if sy>0 else 'B'}{'_static' if static else ''}", me)
                sc.collection.objects.link(no)
                out.setdefault((sx, sy, static), []).append(no)
    bpy.data.objects.remove(o, do_unlink=True)
    return out

parts = {}
wheel_objs = [o for o in sc.objects if o.name.startswith(("Rubber", "Spokes", "Hub"))]
for o in wheel_objs:
    base = o.name
    if base.startswith("Rubber"):
        remap_object(o, {"Matte_Black": "tyre", "Material": "disc", "Gloss_Red": "caliper"})
        res = split_quadrants(o, keep_static_mats=("JKI_Caliper_Red",))
    elif base.startswith("Spokes"):
        remap_object(o, {"Gloss_Black": "rim"})
        res = split_quadrants(o)
    elif base.startswith("Wheels"):
        remap_object(o, {"Material.001": "rim"})
        res = split_quadrants(o)
    else:  # Hub exists only on +X side in the source: mirror it for -X
        remap_object(o, {"Gloss_Black": "black_g"})
        mir = o.copy(); mir.data = o.data.copy(); sc.collection.objects.link(mir)
        mir.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        mir.data.flip_normals()
        res = split_quadrants(o)
        for k, v in split_quadrants(mir).items():
            res.setdefault(k, []).extend(v)
    for k, v in res.items():
        parts.setdefault(k, []).extend(v)

root = bpy.data.objects.new("CAR_ROOT", None)
sc.collection.objects.link(root)
root.empty_display_size = 2.5

body_objs = [o for o in sc.objects if o.type == "MESH" and not any(o in v for v in parts.values())]
for o in body_objs:
    o.parent = root

for (sx, sy), c in centres.items():
    tag = f"{'R' if sx>0 else 'L'}{'F' if sy>0 else 'B'}"
    steer = bpy.data.objects.new(f"WHEEL_STEER_{tag}", None)
    sc.collection.objects.link(steer)
    steer.parent = root
    steer.location = c
    steer.empty_display_size = 0.4
    spin = bpy.data.objects.new(f"WHEEL_SPIN_{tag}", None)
    sc.collection.objects.link(spin)
    spin.parent = steer
    spin.empty_display_size = 0.35
    spin.rotation_mode = "XYZ"
    for static in (False, True):
        for o in parts.get((sx, sy, static), []):
            o.data.transform(Matrix.Translation(-c))
            o.parent = steer if static else spin

# ---------------------------------------------------------------- plates
def map_plate(o, facing_sign):
    """UV-map the plate face that looks along facing_sign*Y to the full texture."""
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    me.materials.clear()
    me.materials.append(M["metal"])
    me.materials.append(M["plate"])
    for p in me.polygons:
        if p.normal.y * facing_sign > 0.9:
            p.material_index = 1
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                u = (co.x - x0) / (x1 - x0)      # rear: viewer's right is +X
                if facing_sign > 0:              # front: viewer's right is -X
                    u = 1 - u
                uv[li].uv = (u, (co.z - z0) / (z1 - z0))
        else:
            p.material_index = 0

rear = next(o for o in sc.objects if o.name.startswith("Rear_Number_Plate_Cube"))
map_plate(rear, -1)
# front plate: copy of the rear plate placed on the lower front bumper
front = rear.copy(); front.data = rear.data.copy(); front.name = "Front_Number_Plate"
sc.collection.objects.link(front)
front.data.transform(Matrix.Scale(-1, 4, (0, 1, 0)))
front.data.flip_normals()
fb = next(o for o in sc.objects if o.name.startswith("Grill_Smaller"))   # lower grille
fb_max_y = max(v.co.y for v in fb.data.vertices)
fb_zc = sum(v.co.z for v in fb.data.vertices) / len(fb.data.vertices)
fy = max(v.co.y for v in front.data.vertices)
fz = sum(v.co.z for v in front.data.vertices) / len(front.data.vertices)
front.data.transform(Matrix.Translation((0, fb_max_y + 0.012 - fy, fb_zc + 0.05 - fz)))
map_plate(front, 1)

# ---------------------------------------------------------------- tail-lights (original design)
# The source model has no tail-lamp geometry. Add a full-width LED light bar that hugs the rear
# panel: wider lamp blocks at the corners, a thin connecting strip in the middle.
M["tail"] = principled("JKI_Tail_LED", (0.5, 0.0, 0.0), rough=0.2, emit=(1.0, 0.02, 0.01), emit_str=2.5)
M["tail_housing"] = principled("JKI_Tail_Housing", (0.04, 0.0, 0.0), rough=0.1, coat=1.0)
body = next(o for o in sc.objects if o.name.startswith("Body"))
dg = bpy.context.evaluated_depsgraph_get()

def ribbon(name, xs, z0, z1, off, m):
    verts, faces = [], []
    for x in xs:
        for z in (z0, z1):
            hit, loc, n, *_ = sc.ray_cast(dg, Vector((x, -6.0, z)), Vector((0, 1, 0)))
            if not hit:
                loc, n = Vector((x, -2.40, z)), Vector((0, -1, 0))
            verts.append(loc + n * off)
    for i in range(len(xs) - 1):
        a = i * 2
        faces.append((a, a + 2, a + 3, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.parent = root
    return ob

N = 24
for side in (-1, 1):
    xs = [side * (0.40 + 0.48 * i / N) for i in range(N + 1)]
    if side < 0:
        xs = xs[::-1]
    ribbon(f"TailHousing_{side}", xs, 0.765, 0.865, 0.004, M["tail_housing"])
    ribbon(f"TailLamp_{side}", xs, 0.79, 0.84, 0.008, M["tail"])
xs = [-0.40 + 0.80 * i / 32 for i in range(33)]
ribbon("TailBar_C", xs, 0.812, 0.824, 0.008, M["tail"])

# smooth shading on big meshes for nicer reflections
for o in sc.objects:
    if o.type == "MESH" and len(o.data.polygons) > 200:
        for p in o.data.polygons:
            p.use_smooth = True

# collect into one collection
col = bpy.data.collections.new("HeroCar")
sc.collection.children.link(col)
for o in list(sc.collection.objects):
    sc.collection.objects.unlink(o)
    col.objects.link(o)

L = max(v[1] for o in body_objs for v in [o.matrix_world @ Vector(c) for c in o.bound_box]) - \
    min(v[1] for o in body_objs for v in [o.matrix_world @ Vector(c) for c in o.bound_box])
print("car length m", round(L, 3), "faces", sum(len(o.data.polygons) for o in col.objects if o.type == "MESH"))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT)
