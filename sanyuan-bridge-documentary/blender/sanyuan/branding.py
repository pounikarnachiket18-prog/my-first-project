"""Branded buildings (the channel's own JUST KNOW IT brand) and Chinese national flags.

Shared master-scene assets, built once in assemble.build() so every shot shows them in the
same places:
  * a large roof logo beside the bridge (seen in the top-down opening and the night ending)
  * rooftop wordmark signs and red LED facade screens facing the junction (lit at night)
  * waving flags of the People's Republic of China: a trio in the south-west park
    (S02/S03 foreground) and flags on two tower roofs.
Only the user's own brand is used; no third-party brands or trademarks.
"""
import math
import os
import bmesh
import bpy
from mathutils import Vector
from . import geo, materials

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOGO_RED = os.path.join(ROOT, "public", "brand", "justknowit-logo-source.png")
LOGO_WHITE = os.path.join(ROOT, "public", "brand", "justknowit-white.png")
FLAG = os.path.join(ROOT, "blender", "assets", "flag_prc.png")

# target points: the nearest tower to each is used (towers come from the seeded city layout)
ROOF_LOGO = (66, -49)                  # SE of the bridge: inside the top-down frames
ROOF_SIGNS = [(193, 49), (191, 259)]   # east (night carrier shot), north-east (site shot)
SCREENS = [(-61, 256), (192, -52)]     # north along the ring road (S12/S13), east (S07)
ROOF_FLAGS = [(66, -49), (193, 49)]
PARK_FLAGS = [(-56.0, -28.0), (-56.0, -32.5), (-56.0, -37.0)]
PARK_CLEAR = ("Blk_4_4_Park_T37", "Blk_4_4_Park_T72",   # trees standing where the flag plaza goes
              "Blk_4_4_Park_T13", "Blk_4_4_Park_T3")    # and in front of the S03 descent


def _towers():
    bpy.context.view_layer.update()
    out = []
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith("Blk") and "_Twr" in ob.name:
            bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            lo = Vector([min(v[i] for v in bb) for i in range(3)])
            hi = Vector([max(v[i] for v in bb) for i in range(3)])
            out.append((ob, lo, hi))
    return out


def _nearest(towers, pt, used):
    best = None
    for t in towers:
        if t[0].name in used:
            continue
        c = (t[1] + t[2]) / 2
        d = (c.x - pt[0]) ** 2 + (c.y - pt[1]) ** 2
        if best is None or d < best[0]:
            best = (d, t)
    used.add(best[1][0].name)
    return best[1]


def _face_toward(lo, hi, target=(0.0, 0.0)):
    """Building face (snapped to an axis) that looks toward ``target``: (normal, face centre xy, face width)."""
    c = (lo + hi) / 2
    dx, dy = target[0] - c.x, target[1] - c.y
    if abs(dx) > abs(dy):
        n = Vector((math.copysign(1, dx), 0, 0))
        return n, Vector((hi.x if dx > 0 else lo.x, c.y, 0)), hi.y - lo.y
    n = Vector((0, math.copysign(1, dy), 0))
    return n, Vector((c.x, hi.y if dy > 0 else lo.y, 0)), hi.x - lo.x


def _image(path):
    return bpy.data.images.load(path, check_existing=True)


def image_material(name, path, emit_day, emit_night, alpha=False, rough=0.5):
    """Image-textured surface; emission = image * (emit_day + emit_night * LightState.Night)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m, nt, out = materials._new(name)
    b = materials._bsdf(nt, (1, 1, 1), rough)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = _image(path)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    ls = materials._ls(nt)
    s = materials._math(nt, "MULTIPLY", ls.outputs["Night"], None, 0, emit_night)
    s = materials._math(nt, "ADD", s, None, 0, emit_day)
    nt.links.new(s, b.inputs["Emission Strength"])
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def _plane(name, w, h, mat, coll, loc, normal, uv_flip=False, subdiv=(1, 1)):
    """Vertical (or horizontal if normal is +Z) image plane; UV (0,0) bottom-left as seen from the front."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    nx, ny = subdiv
    verts = [[bm.verts.new((-w / 2 + w * i / nx, 0.0, -h / 2 + h * j / ny)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]))
            for lp in f.loops:
                co = lp.vert.co
                lp[uvl].uv = ((co.x + w / 2) / w, (co.z + h / 2) / h)
    ob = geo.obj_from_bm(name, bm, [mat], coll, loc=loc)
    # local -Y is the front; rotate so the front faces ``normal``
    if abs(normal.z) > 0.9:
        ob.rotation_euler = (-math.pi / 2, 0, 0)            # lying flat, front up, image top = +Y
    else:
        ob.rotation_euler = (0, 0, math.atan2(normal.y, normal.x) + math.pi / 2)
    return ob


def roof_logo(t, coll, M):
    ob, lo, hi = t
    size = 0.78 * min(hi.x - lo.x, hi.y - lo.y)
    c = (lo + hi) / 2
    mat = image_material("RoofLogo", LOGO_RED, 0.15, 1.6, rough=0.7)
    geo.box_obj(f"{ob.name}_RoofPad", (c.x, c.y, hi.z + 0.1), (size + 1.2, size + 1.2, 0.2), M["concrete_dark"], coll)
    return _plane(f"{ob.name}_RoofLogo", size, size, mat, coll, (c.x, c.y, hi.z + 0.22), Vector((0, 0, 1)))


def roof_sign(t, coll, M):
    """Wordmark channel-letter sign on a steel frame at the roof edge facing the junction."""
    ob, lo, hi = t
    n, fc, fw = _face_toward(lo, hi)
    w = 0.8 * fw
    h = w * 342.0 / 791.0
    mat = image_material("RoofSignWord", LOGO_WHITE, 0.35, 7.0, alpha=True, rough=0.4)
    base = Vector((fc.x, fc.y, hi.z)) - n * 3.0
    sign = _plane(f"{ob.name}_RoofSign", w, h, mat, coll, base + Vector((0, 0, 2.0 + h / 2)), n)
    bm = bmesh.new()
    side = Vector((-n.y, n.x, 0))
    for k in range(5):                                   # posts + two rails behind the letters
        p = base - n * 0.6 + side * (-w / 2 + w * k / 4)
        geo.add_box(bm, (p.x, p.y, hi.z + (2.0 + h) / 2), (0.35, 0.35, 2.0 + h), 0)
    for zz in (2.0 + h * 0.2, 2.0 + h * 0.8):
        p = base - n * 0.6
        geo.add_box(bm, (p.x, p.y, hi.z + zz), (abs(side.x) * w + 0.3, abs(side.y) * w + 0.3, 0.3), 0)
    geo.obj_from_bm(f"{ob.name}_RoofSignFrame", bm, [M["steel_dark"]], coll)
    return sign


def facade_screen(t, coll, M, z_frac=None, tag="Screen"):
    """Red LED logo screen on the face looking at the junction: near the top, or at ``z_frac`` of the height."""
    ob, lo, hi = t
    n, fc, fw = _face_toward(lo, hi)
    s = min(0.7 * fw, 0.3 * hi.z)
    mat = image_material("FacadeScreen", LOGO_RED, 1.1, 3.2, rough=0.25)
    z = hi.z - s / 2 - 0.08 * hi.z if z_frac is None else z_frac * hi.z
    p = Vector((fc.x, fc.y, z)) + n * 0.45
    geo.box_obj(f"{ob.name}_{tag}Bezel", (p.x - n.x * 0.45, p.y - n.y * 0.45, z),   # front face 0.25 m behind the screen
                (abs(n.y) * (s + 1.0) + abs(n.x) * 0.4, abs(n.x) * (s + 1.0) + abs(n.y) * 0.4, s + 1.0), M["steel_dark"], coll)
    return _plane(f"{ob.name}_{tag}", s, s, mat, coll, (p.x, p.y, z), n)


def flag(name, coll, M, pos, pole_h, flag_w=3.0, wind_deg=20.0, phase=0.0):
    """Flagpole with a waving PRC flag (Wave modifier, hoist edge pinned)."""
    x, y, z = pos
    bm = bmesh.new()
    geo.add_cyl(bm, (x, y, z + pole_h / 2), 0.09, pole_h, 10, 0)
    geo.add_ico(bm, (x, y, z + pole_h + 0.12), 0.16, 1, 1)
    pole = geo.obj_from_bm(f"{name}_Pole", bm, [M["steel"], M["yellow_paint"]], coll)
    fh = flag_w * 2.0 / 3.0
    mat = image_material("FlagPRC", FLAG, 0.0, 0.0, rough=0.75)
    mat.use_backface_culling = False
    ob = _plane(f"{name}_Flag", flag_w, fh, mat, coll, (0, 0, 0), Vector((0, -1, 0)), subdiv=(24, 12))
    # hoist edge at the pole: shift the mesh so local x=0 is the hoist
    for v in ob.data.vertices:
        v.co.x += flag_w / 2
    ob.location = (x, y, z + pole_h - fh / 2 - 0.15)
    ob.rotation_euler = (0, 0, math.radians(wind_deg))
    vg = ob.vertex_groups.new(name="fly")
    for v in ob.data.vertices:
        vg.add([v.index], min(1.0, (v.co.x / flag_w) ** 0.8), "REPLACE")
    wv = ob.modifiers.new("Wave", "WAVE")
    wv.use_normal = True
    wv.use_y = False
    wv.use_x = True
    wv.vertex_group = "fly"
    wv.height = 0.22 * flag_w / 3.0
    wv.width = 0.9 * flag_w / 3.0
    wv.narrowness = 1.2
    wv.speed = 0.06
    wv.time_offset = phase
    wv.start_position_x = -0.5
    wv.falloff_radius = 0.0
    ob.modifiers.new("Smooth", "SUBSURF").levels = 1
    return pole, ob


def build(M):
    coll = geo.collection("Branding")
    towers = _towers()
    used = set()
    made = dict(roof_logo=None, signs=[], screens=[], flags=[])
    t = _nearest(towers, ROOF_LOGO, used)
    made["roof_logo"] = roof_logo(t, coll, M)
    roof_flag_towers = {ROOF_LOGO: t}
    for p in ROOF_SIGNS:
        tt = _nearest(towers, p, used)
        made["signs"].append(roof_sign(tt, coll, M))
        roof_flag_towers[p] = tt
    for p in SCREENS:
        made["screens"].append(facade_screen(_nearest(towers, p, used), coll, M))
    # mid-height screen on the east sign tower: in the day skyline (S02/S03) and the night carrier shot (S07)
    made["screens"].append(facade_screen(roof_flag_towers[ROOF_SIGNS[0]], coll, M, z_frac=0.36, tag="MidScreen"))
    # flags on the roof-logo tower and the east sign tower (on the far corner from the junction)
    for k, p in enumerate(ROOF_FLAGS):
        ob, lo, hi = roof_flag_towers[p]
        cx = hi.x - 2.0 if (lo.x + hi.x) / 2 > 0 else lo.x + 2.0
        cy = hi.y - 2.0 if (lo.y + hi.y) / 2 > 0 else lo.y + 2.0
        made["flags"].append(flag(f"RoofFlag{k}", coll, M, (cx, cy, hi.z), 9.0, flag_w=4.5, phase=k * 7.0))
    # park flag plaza in the south-west park, right of the S02/S03 eye-line
    for n in PARK_CLEAR:
        tr = bpy.data.objects.get(n)
        if tr:
            tr.hide_render = True
            tr.hide_viewport = True
    for k, (x, y) in enumerate(PARK_FLAGS):
        # wind toward the south-east: the cloth faces the S02/S03 eye-line (looking north-east)
        made["flags"].append(flag(f"ParkFlag{k}", coll, M, (x, y, 0.2), 11.0 if k == 1 else 10.0, flag_w=3.6,
                                  wind_deg=-52.0, phase=k * 3.0))
    bm = bmesh.new()
    geo.add_box(bm, (-56.0, -32.5, 0.3), (3.2, 12.5, 0.2), 0)
    geo.obj_from_bm("ParkFlagPlinth", bm, [M["pavement"]], coll)
    return made
