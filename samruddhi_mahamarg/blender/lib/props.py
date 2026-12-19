"""Signs (gantry + post mounted), street lights."""
import bpy, json, os, math
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIGN_DIR = os.path.join(ROOT, "assets/textures/signs")
SIZES = json.load(open(os.path.join(SIGN_DIR, "sizes.json")))


def sign_mat(key):
    name = "sign_" + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(SIGN_DIR, key + ".png"), check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.25          # retro-reflective pop
    b.inputs["Roughness"].default_value = 0.45
    if tex.image.depth == 32 or tex.image.channels == 4:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    return m


def _box(name, c, size, mat, col, rot_z=0.0):
    sx, sy, sz = size
    V = []
    for dz in (-sz / 2, sz / 2):
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append((dx * sx / 2, dy * sy / 2, dz))
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = c
    ob.rotation_euler.z = rot_z
    col.objects.link(ob)
    return ob


def panel(key, centre, facing_deg, col, scale=1.0, name=None):
    """sign face: a plane facing direction facing_deg (direction a viewer looks FROM... i.e. normal)"""
    w, h = SIZES[key]
    w, h = w * scale, h * scale
    me = bpy.data.meshes.new(name or key)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(sign_mat(key))
    ob = bpy.data.objects.new(name or key, me)
    ob.location = centre
    # plane normal is -Y; rotate so it faces facing_deg
    ob.rotation_euler.z = math.radians(facing_deg + 90)
    col.objects.link(ob)
    back = bpy.data.materials.get("sign_back")
    if back:                                   # plain grey back so the face never shows mirrored
        f = math.radians(facing_deg)
        c = (centre[0] - math.cos(f) * 0.04, centre[1] - math.sin(f) * 0.04, centre[2])
        _box((name or key) + "_back", c, (w, 0.05, h), back, col, rot_z=f + math.pi / 2)
    return ob, w, h


def gantry(col, M, y, x0, x1, panels, height=6.2, facing_deg=-90):
    """full-width gantry across x0..x1 at road position y; panels [(key, x_centre)]
    facing_deg=-90: faces traffic heading +Y"""
    g = bpy.data.collections.new(f"gantry_{int(y)}")
    col.children.link(g)
    xm = (x0 + x1) / 2
    span = abs(x1 - x0)
    for x in (x0, x1):
        _box("post", (x, y, height / 2 + 0.4), (0.45, 0.45, height + 0.8), M["metal_grey"], g)
        _box("foot", (x, y, 0.3), (1.2, 1.2, 0.6), M["concrete"], g)
    _box("beam_top", (xm, y, height + 1.9), (span, 0.35, 0.3), M["metal_grey"], g)
    _box("beam_bot", (xm, y, height - 0.1), (span, 0.35, 0.3), M["metal_grey"], g)
    for k in range(int(span / 2.0) + 1):
        _box("truss", (x0 + k * span / int(span / 2.0), y, height + 0.9), (0.1, 0.3, 2.0), M["metal_grey"], g)
    for key, xc in panels:
        w, h = SIZES[key]
        off = -0.3 if facing_deg == -90 else 0.3
        panel(key, (xc, y + off, height + 0.9), facing_deg, g)
        _box("panel_back", (xc, y + off * 0.75, height + 0.9), (w, 0.06, h), M["sign_back"], g)
    return g


def post_sign(col, M, key, pos, facing_deg=-90, height=2.2, scale=1.0, extra=None):
    """single or double post roadside sign; extra = (key, dz) for a supplementary plate below"""
    g = bpy.data.collections.new(f"sign_{key}_{int(pos[1])}")
    col.children.link(g)
    w, h = SIZES[key]
    w, h = w * scale, h * scale
    cz = height + h / 2
    ob, _, _ = panel(key, (pos[0], pos[1], cz), facing_deg, g, scale)
    nposts = 2 if w > 1.8 else 1
    a = math.radians(facing_deg + 90)
    for k in range(nposts):
        dx = 0 if nposts == 1 else (-0.35 + 0.7 * k) * w
        px = pos[0] + dx * math.cos(a)
        py = pos[1] + dx * math.sin(a)
        _box("post", (px - 0.08 * math.sin(a) * 0, py + 0.08, (cz + h / 2) / 2), (0.1, 0.1, cz + h / 2), M["metal_grey"], g)
    if extra:
        k2, dz = extra
        panel(k2, (pos[0], pos[1], cz - h / 2 - dz), facing_deg, g, scale)
    return g


def street_lights(col, M, path, offset, spacing=40.0, s0=0.0, s1=None, height=12.0, double=True):
    """median lighting poles along a path (offset = lateral, left positive)"""
    g = bpy.data.collections.get("street_lights") or bpy.data.collections.new("street_lights")
    if g.name not in col.children:
        col.children.link(g)
    s1 = path.length if s1 is None else s1
    s = s0
    k = 0
    while s < s1:
        p, t = path.at(s)
        L = Vector((-t.y, t.x, 0))
        base = p + L * offset
        _box(f"lp{k}", (base.x, base.y, base.z + height / 2), (0.22, 0.22, height), M["metal_grey"], g)
        for side in ((-1, 1) if double else (1,)):
            arm_c = base + L * (side * 1.2) + Vector((0, 0, height - 0.1))
            arm = _box(f"la{k}{side}", arm_c, (0.12, 2.4, 0.12), M["metal_grey"], g, rot_z=math.atan2(L.y, L.x) - math.pi / 2)
            head_c = base + L * (side * 2.4) + Vector((0, 0, height - 0.25))
            _box(f"lh{k}{side}", head_c, (0.5, 0.9, 0.18), M["lamp_head"], g, rot_z=math.atan2(L.y, L.x) - math.pi / 2)
        s += spacing
        k += 1
    return g
