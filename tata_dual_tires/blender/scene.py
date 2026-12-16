"""Procedural scene for the TATA "Why two tires?" recreation.

Coordinate system (metres):
  X = along the trailer, rear end at X=0, front towards -X
  Y = lateral, camera side (the side seen in most shots) is -Y
  Z = up, road at Z=0

Everything (trailer, tandem slider, wheels, road, lights) is built here so
every shot uses exactly the same assets and materials.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# ---------------------------------------------------------------- constants
TRAILER_LEN = 16.15
HALF_W = 1.295
FLOOR_Z = 1.13          # underside of the bottom rail
RAIL_H = 0.24           # bottom rail height
BOX_TOP = 4.10
AXLES_X = (-1.95, -3.20)  # rear axle, front axle
AXLE_Z = 0.505          # loaded radius of an 11R22.5
TIRE_R = 0.527
TIRE_W = 0.282
DUAL_SPACING = 0.345    # centre-to-centre of the two tires of a dual set
OUTER_Y = 1.07          # |Y| of the outer tire centre

TATA_BLUE = (0.010, 0.060, 0.300)   # linear RGB of ~#1A4592 metallic blue


# ---------------------------------------------------------------- helpers
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_obj(name, verts, faces, mat=None, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat:
        ob.data.materials.append(mat)
    return link(ob, coll)


def box(name, center, size, mat=None, coll=None, bevel=0.0):
    cx, cy, cz = center
    sx, sy, sz = (s / 2 for s in size)
    v = [(cx + x * sx, cy + y * sy, cz + z * sz)
         for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = mesh_obj(name, v, f, mat, coll=coll)
    if bevel:
        m = ob.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 2
    return ob


def revolve(name, profile, segs, mat=None, coll=None, smooth=True, cap=False):
    """Revolve a list of (radius, axial) points around the local Y axis."""
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * ca, y, r * sa)) for r, y in profile])
    n = len(profile)
    for i in range(segs):
        r0, r1 = rings[i], rings[(i + 1) % segs]
        for j in range(n - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    if mat:
        ob.data.materials.append(mat)
    return link(ob, coll)


def cylinder(name, radius, depth, segs=32, mat=None, coll=None, axis="Y"):
    prof = [(0.0, -depth / 2), (radius, -depth / 2), (radius, depth / 2), (0.0, depth / 2)]
    ob = revolve(name, prof, segs, mat, coll, smooth=False)
    if axis == "X":
        ob.rotation_euler = (0, 0, math.pi / 2)
    elif axis == "Z":
        ob.rotation_euler = (math.pi / 2, 0, 0)
    return ob


# ---------------------------------------------------------------- materials
def principled(name, color, metallic=0.0, rough=0.5, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    return m


def node(nt, kind, loc=(0, 0), **inputs):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def mat_paint(name="TataBluePaint", color=TATA_BLUE, rough=0.36):
    """Automotive metallic paint with clear coat and subtle panel variation."""
    m = principled(name, color, metallic=0.55, rough=rough, coat=0.35)
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.18
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0))
    noise = node(nt, "ShaderNodeTexNoise", (-700, 0), Scale=3.0, Detail=4.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-450, 0)
    ramp.color_ramp.elements[0].color = (*[c * 0.85 for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[c * 1.12 for c in color], 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def mat_rubber():
    m = principled("TireRubber", (0.010, 0.010, 0.011), rough=0.72)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.3
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    # tread pattern in cylindrical coordinates of the tire (axle = local Y)
    tc = node(nt, "ShaderNodeTexCoord", (-1400, 0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (-1200, 0))
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    at = node(nt, "ShaderNodeMath", (-1000, 100))
    at.operation = "ARCTAN2"
    nt.links.new(sep.outputs["Z"], at.inputs[0])
    nt.links.new(sep.outputs["X"], at.inputs[1])
    u = node(nt, "ShaderNodeMath", (-850, 100))
    u.operation = "MULTIPLY"
    u.inputs[1].default_value = 44 / (2 * math.pi)   # 44 blocks around
    nt.links.new(at.outputs[0], u.inputs[0])
    v = node(nt, "ShaderNodeMath", (-850, -50))
    v.operation = "MULTIPLY"
    v.inputs[1].default_value = 1 / 0.075
    nt.links.new(sep.outputs["Y"], v.inputs[0])
    comb = node(nt, "ShaderNodeCombineXYZ", (-700, 0))
    nt.links.new(u.outputs[0], comb.inputs["X"])
    nt.links.new(v.outputs[0], comb.inputs["Y"])
    brick = node(nt, "ShaderNodeTexBrick", (-500, 0), Scale=1.0, **{"Mortar Size": 0.11, "Bias": 0.0})
    brick.offset = 0.5
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Color1"].default_value = (1, 1, 1, 1)
    brick.inputs["Color2"].default_value = (1, 1, 1, 1)
    brick.inputs["Mortar"].default_value = (0, 0, 0, 1)
    nt.links.new(comb.outputs[0], brick.inputs["Vector"])
    # mask to the tread band: radius > 0.49
    r2 = node(nt, "ShaderNodeVectorMath", (-1000, -250))
    r2.operation = "LENGTH"
    comb2 = node(nt, "ShaderNodeCombineXYZ", (-1150, -250))
    nt.links.new(sep.outputs["X"], comb2.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb2.inputs["Z"])
    nt.links.new(comb2.outputs[0], r2.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-800, -250)
    mr.inputs["From Min"].default_value = 0.47
    mr.inputs["From Max"].default_value = 0.50
    nt.links.new(r2.outputs["Value"], mr.inputs["Value"])
    mul = node(nt, "ShaderNodeMath", (-300, -100))
    mul.operation = "MULTIPLY"
    nt.links.new(brick.outputs["Fac"], mul.inputs[0])
    nt.links.new(mr.outputs["Result"], mul.inputs[1])
    inv = node(nt, "ShaderNodeMath", (-150, -100))
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(mul.outputs[0], inv.inputs[1])
    bump = node(nt, "ShaderNodeBump", (0, -200), Strength=0.9, Distance=0.02)
    nt.links.new(inv.outputs[0], bump.inputs["Height"])
    # fine grain
    gn = node(nt, "ShaderNodeTexNoise", (-300, -400), Scale=400.0)
    bump2 = node(nt, "ShaderNodeBump", (150, -300), Strength=0.08)
    nt.links.new(gn.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], b.inputs["Normal"])
    # grooves are darker
    mixc = node(nt, "ShaderNodeMix", (0, 200))
    mixc.data_type = "RGBA"
    mixc.inputs[6].default_value = (0.003, 0.003, 0.003, 1)
    mixc.inputs[7].default_value = (0.013, 0.013, 0.014, 1)
    nt.links.new(inv.outputs[0], mixc.inputs[0])
    nt.links.new(mixc.outputs[2], b.inputs["Base Color"])
    return m


def mat_asphalt():
    m = principled("Asphalt", (0.09, 0.09, 0.09), rough=0.92)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    # aggregate speckle
    v1 = node(nt, "ShaderNodeTexVoronoi", (-900, 200), Scale=160.0)
    n1 = node(nt, "ShaderNodeTexNoise", (-900, 0), Scale=1.2, Detail=6.0)
    nt.links.new(tc.outputs["Object"], v1.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-650, 200)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.022, 0.022, 0.023, 1)
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = (0.13, 0.13, 0.13, 1)
    nt.links.new(v1.outputs["Distance"], ramp.inputs["Fac"])
    # large-scale tone variation
    mixt = node(nt, "ShaderNodeMix", (-400, 100))
    mixt.data_type = "RGBA"
    mixt.blend_type = "MULTIPLY"
    mixt.inputs[0].default_value = 0.6
    nt.links.new(ramp.outputs["Color"], mixt.inputs[6])
    nt.links.new(n1.outputs["Color"], mixt.inputs[7])
    # cracks: voronoi edges, distorted, masked sparsely
    dist = node(nt, "ShaderNodeTexNoise", (-1050, -300), Scale=2.5, Detail=3.0)
    mixv = node(nt, "ShaderNodeMix", (-850, -300))
    mixv.data_type = "VECTOR"
    mixv.inputs[0].default_value = 0.25
    nt.links.new(tc.outputs["Object"], mixv.inputs[4])
    nt.links.new(dist.outputs["Color"], mixv.inputs[5])
    vc = node(nt, "ShaderNodeTexVoronoi", (-650, -300), Scale=0.45)
    vc.feature = "DISTANCE_TO_EDGE"
    nt.links.new(mixv.outputs[1], vc.inputs["Vector"])
    crk = nt.nodes.new("ShaderNodeMapRange")
    crk.location = (-450, -300)
    crk.inputs["From Min"].default_value = 0.0
    crk.inputs["From Max"].default_value = 0.010
    crk.inputs["To Min"].default_value = 1.0
    crk.inputs["To Max"].default_value = 0.0
    nt.links.new(vc.outputs["Distance"], crk.inputs["Value"])
    mask = node(nt, "ShaderNodeTexNoise", (-650, -550), Scale=0.6)
    mk = nt.nodes.new("ShaderNodeMapRange")
    mk.location = (-450, -550)
    mk.inputs["From Min"].default_value = 0.47
    mk.inputs["From Max"].default_value = 0.53
    nt.links.new(tc.outputs["Object"], mask.inputs["Vector"])
    nt.links.new(mask.outputs["Fac"], mk.inputs["Value"])
    cm = node(nt, "ShaderNodeMath", (-250, -400))
    cm.operation = "MULTIPLY"
    nt.links.new(crk.outputs["Result"], cm.inputs[0])
    nt.links.new(mk.outputs["Result"], cm.inputs[1])
    mixc = node(nt, "ShaderNodeMix", (-100, 0))
    mixc.data_type = "RGBA"
    mixc.inputs[7].default_value = (0.012, 0.012, 0.012, 1)
    nt.links.new(cm.outputs[0], mixc.inputs[0])
    nt.links.new(mixt.outputs[2], mixc.inputs[6])
    nt.links.new(mixc.outputs[2], b.inputs["Base Color"])
    bump = node(nt, "ShaderNodeBump", (0, -300), Strength=0.35, Distance=0.01)
    nt.links.new(v1.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_tape():
    """DOT conspicuity tape: red/white segments along X."""
    m = principled("DotTape", (1, 1, 1), rough=0.3)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (-700, 0))
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    d = node(nt, "ShaderNodeMath", (-550, 0))
    d.operation = "DIVIDE"
    d.inputs[1].default_value = 0.76
    nt.links.new(sep.outputs["X"], d.inputs[0])
    fr = node(nt, "ShaderNodeMath", (-400, 0))
    fr.operation = "FRACT"
    nt.links.new(d.outputs[0], fr.inputs[0])
    lt = node(nt, "ShaderNodeMath", (-250, 0))
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = 0.6
    nt.links.new(fr.outputs[0], lt.inputs[0])
    mixc = node(nt, "ShaderNodeMix", (-100, 0))
    mixc.data_type = "RGBA"
    mixc.inputs[6].default_value = (0.70, 0.70, 0.70, 1)
    mixc.inputs[7].default_value = (0.42, 0.002, 0.004, 1)
    nt.links.new(lt.outputs[0], mixc.inputs[0])
    nt.links.new(mixc.outputs[2], b.inputs["Base Color"])
    return m


def mat_image(name, path, rough=0.35, metallic=0.0, alpha=True, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    tex.location = (-400, 0)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "DITHERED"
        except Exception:
            pass
    if emission:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


class Mats:
    def __init__(self):
        self.paint = mat_paint()
        self.post = mat_paint("TataBluePost", tuple(c * 0.75 for c in TATA_BLUE), rough=0.40)
        self.rubber = mat_rubber()
        self.alu = principled("PolishedAlu", (0.86, 0.86, 0.87), metallic=1.0, rough=0.14)
        self.alu_rail = principled("RailAlu", (0.62, 0.63, 0.65), metallic=1.0, rough=0.38)
        self.chrome = principled("Chrome", (0.95, 0.95, 0.96), metallic=1.0, rough=0.03)
        self.steel = principled("DarkSteel", (0.045, 0.045, 0.048), metallic=0.4, rough=0.55)
        self.grey_steel = principled("GreySteel", (0.32, 0.33, 0.35), metallic=0.5, rough=0.5)
        self.hole = principled("HandHole", (0.004, 0.004, 0.004), rough=0.9)
        self.flap = principled("MudFlap", (0.012, 0.012, 0.013), rough=0.7)
        self.asphalt = mat_asphalt()
        self.tape = mat_tape()
        self.line = principled("LaneCream", (0.62, 0.58, 0.38), rough=0.7)
        self.redlamp = principled("RedLamp", (0.9, 0.12, 0.08), rough=0.2)
        self.redlamp.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.15, 0.1, 1)
        self.redlamp.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
        self.patch = principled("ContactPatch", srgb("#F2D2A8"), rough=0.6)
        self.patch.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb("#F2D2A8"), 1)
        self.patch.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.9
        self.tata_white = mat_image("TataLogoWhite", os.path.join(ASSETS, "tata_logo_white.png"), rough=0.3)
        self.plate = mat_image("PlateJKI", os.path.join(ASSETS, "plate_justknowit.png"), rough=0.35, alpha=False)
        self.underside = principled("UndersideGrey", (0.40, 0.40, 0.41), rough=0.85)


# ---------------------------------------------------------------- wheel / tire
def tire_profile(width=TIRE_W, r_out=TIRE_R, r_bead=0.290, bulge=0.012):
    h = width / 2
    pts = []
    # inner bead -> sidewall -> shoulder -> tread -> other side (axial from -h to +h)
    side = [(r_bead, -h + 0.035), (0.33, -h - 0.004), (0.39, -h - bulge), (0.44, -h - bulge * 0.7),
            (0.48, -h + 0.002), (0.505, -h + 0.014), (0.519, -h + 0.034), (r_out, -h + 0.06)]
    pts += side
    pts += [(r_out + 0.002, 0.0)]
    pts += [(r, -y) for r, y in reversed(side)]
    return pts


def make_tread(name, mats, coll, width=TIRE_W, r_top=TIRE_R + 0.004, n=44):
    """Geometric tread blocks (drive pattern): staggered rows of lugs around the crown."""
    h = width / 2 - 0.012
    nrows = 4 if width < 0.35 else 6
    edges = [(-h + i * (2 * h) / nrows) for i in range(nrows + 1)]
    bm = bmesh.new()
    pitch = 2 * math.pi / n
    for k in range(nrows):
        y0, y1 = edges[k] + 0.006, edges[k + 1] - 0.006
        shoulder = k in (0, nrows - 1)
        rt = r_top - (0.006 if shoulder else 0.0)
        rb = rt - 0.022
        off = (pitch / 2) if k % 2 else 0.0
        for i in range(n):
            a0 = i * pitch + off
            a1 = a0 + pitch * (0.62 if not shoulder else 0.74)
            vs = []
            for r in (rb, rt):
                for a in (a0, a1):
                    for y in (y0, y1):
                        vs.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
            # vs index: r(0/1)*4 + a(0/1)*2 + y(0/1)
            q = lambda r, a, y: vs[r * 4 + a * 2 + y]
            for f in ((q(1, 0, 0), q(1, 1, 0), q(1, 1, 1), q(1, 0, 1)),
                      (q(0, 0, 0), q(0, 0, 1), q(0, 1, 1), q(0, 1, 0)),
                      (q(0, 0, 0), q(1, 0, 0), q(1, 0, 1), q(0, 0, 1)),
                      (q(0, 1, 0), q(0, 1, 1), q(1, 1, 1), q(1, 1, 0)),
                      (q(0, 0, 0), q(0, 1, 0), q(1, 1, 0), q(1, 0, 0)),
                      (q(0, 0, 1), q(1, 0, 1), q(1, 1, 1), q(0, 1, 1))):
                bm.faces.new(f)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mats.rubber)
    m = ob.modifiers.new("bev", "BEVEL")
    m.width = 0.003
    m.segments = 1
    return link(ob, coll)


def make_tire(name, mats, coll, width=TIRE_W):
    t = revolve(name, tire_profile(width, r_out=TIRE_R - 0.012), 96, mats.rubber, coll)
    tr = make_tread(name + "_tread", mats, coll, width)
    tr.parent = t
    return t


def make_wheel(name, mats, coll, face_out=True, dish=0.02, width=0.21):
    """Polished aluminium hub-piloted wheel; face toward -Y when face_out.
    Returns a parent empty; children: rim, disc, hand holes, nuts, hub cap."""
    root = bpy.data.objects.new(name, None)
    link(root, coll)
    s = -1 if face_out else 1   # axial sign towards the visible face
    h = width / 2
    # rim barrel + flange (open cylinder with lips)
    rim_prof = [(0.268, s * h * 0.95), (0.300, s * (h + 0.004)), (0.306, s * (h - 0.010)), (0.287, s * (h - 0.020)),
                (0.276, s * (h - 0.06)), (0.262, 0.0), (0.262, -s * (h - 0.05)), (0.286, -s * (h - 0.012)),
                (0.300, -s * h)]
    rim = revolve(name + "_rim", rim_prof, 72, mats.alu, coll)
    rim.parent = root
    # disc face: from rim to centre, recessed by dish
    fz = s * (h - 0.02 - dish)
    disc_prof = [(0.262, s * (h - 0.05)), (0.24, fz - s * 0.004), (0.20, fz), (0.115, fz), (0.105, fz + s * 0.006),
                 (0.0, fz + s * 0.006)]
    disc = revolve(name + "_disc", disc_prof, 72, mats.alu, coll)
    disc.parent = root
    # hand holes (10) as dark recessed discs
    for i in range(5):
        a = 2 * math.pi * (i + 0.25) / 5
        hole = cylinder(f"{name}_hole{i}", 0.042, 0.004, 24, mats.hole, coll)
        hole.location = (0.198 * math.cos(a), fz + s * 0.002, 0.198 * math.sin(a))
        hole.parent = root
    # 10 wheel nuts
    for i in range(10):
        a = 2 * math.pi * i / 10
        nut = cylinder(f"{name}_nut{i}", 0.016, 0.03, 6, mats.chrome, coll)
        nut.location = (0.1429 * math.cos(a), fz + s * 0.018, 0.1429 * math.sin(a))
        nut.parent = root
    # hub cap dome (only on the visible outer wheel)
    if face_out:
        cap_prof = [(0.0, fz + s * 0.115), (0.03, fz + s * 0.112), (0.06, fz + s * 0.10), (0.08, fz + s * 0.075),
                    (0.088, fz + s * 0.04), (0.09, fz + s * 0.01), (0.095, fz + s * 0.006)]
        cap = revolve(name + "_cap", cap_prof, 48, mats.chrome, coll)
        cap.parent = root
    return root


def make_dual_set(name, mats, coll, x, side):
    """side = -1 for the camera side (-Y), +1 for the far side."""
    root = bpy.data.objects.new(name, None)
    root.location = (x, side * (OUTER_Y - DUAL_SPACING / 2), AXLE_Z)
    link(root, coll)
    parts = {}
    for k, off in (("outer", DUAL_SPACING / 2), ("inner", -DUAL_SPACING / 2)):
        t = make_tire(f"{name}_{k}_tire", mats, coll)
        t.parent = root
        t.location = (0, side * off, 0)
        w = make_wheel(f"{name}_{k}_wheel", mats, coll, face_out=(k == "outer"))
        w.parent = root
        w.location = (0, side * off, 0)
        if side > 0:
            w.scale = (1, -1, 1)
        parts[k] = (t, w)
    drum = cylinder(f"{name}_drum", 0.21, 0.30, 32, mats.steel, coll)
    drum.parent = root
    drum.location = (0, -side * 0.05, 0)
    return root, parts


def make_wide_single(name, mats, coll, x, side):
    root = bpy.data.objects.new(name, None)
    root.location = (x, side * (OUTER_Y - DUAL_SPACING / 2), AXLE_Z + 0.008)
    link(root, coll)
    t = revolve(f"{name}_tire", tire_profile(0.445, 0.523, 0.29, 0.010), 96, mats.rubber, coll)
    t.parent = root
    tr = make_tread(f"{name}_tread", mats, coll, 0.445, r_top=0.539, n=46)
    tr.parent = t
    w = make_wheel(f"{name}_wheel", mats, coll, face_out=True, dish=0.035, width=0.36)
    w.parent = root
    if side > 0:
        w.scale = (1, -1, 1)
    return root


# ---------------------------------------------------------------- trailer
def build_trailer(mats, coll):
    L0, L1 = -TRAILER_LEN, 0.0
    zr0 = FLOOR_Z
    zr1 = FLOOR_Z + RAIL_H
    for side in (-1, 1):
        y = side * HALF_W
        # side skin (thin panel), slightly inset from the rail
        box(f"skin_{side}", ((L0 + L1) / 2, y - side * 0.004, (zr1 + BOX_TOP) / 2),
            (TRAILER_LEN - 0.06, 0.006, BOX_TOP - zr1), mats.paint, coll)
        # bottom rail + top rail
        box(f"rail_{side}", ((L0 + L1) / 2, y + side * 0.012, (zr0 + zr1) / 2),
            (TRAILER_LEN, 0.03, RAIL_H), mats.alu_rail, coll)
        box(f"tape_{side}", ((L0 + L1) / 2, y + side * 0.029, zr0 + 0.135),
            (TRAILER_LEN - 0.1, 0.003, 0.055), mats.tape, coll)
        box(f"toprail_{side}", ((L0 + L1) / 2, y + side * 0.01, BOX_TOP - 0.06),
            (TRAILER_LEN, 0.03, 0.12), mats.post, coll)
        box(f"toptape_{side}", ((L0 + L1) / 2, y + side * 0.026, BOX_TOP - 0.06),
            (TRAILER_LEN - 0.1, 0.003, 0.03), mats.tape, coll)
        # logistic posts every ~0.74 m
        n = int(TRAILER_LEN / 0.74)
        for i in range(1, n):
            x = L1 - 0.12 - i * (TRAILER_LEN - 0.2) / n
            box(f"post_{side}_{i}", (x, y + side * 0.006, (zr1 + BOX_TOP - 0.12) / 2),
                (0.06, 0.014, BOX_TOP - zr1 - 0.12), mats.post, coll)
        # rivet lines on the posts (one object with two array modifiers)
        rv = revolve(f"rivets_{side}", [(0, side * 0.0), (0.006, 0), (0.005, side * 0.004), (0.0, side * 0.006)],
                     8, mats.post, coll)
        rv.location = (L1 - 0.12 - (TRAILER_LEN - 0.2) / n, y + side * 0.013, zr1 + 0.08)
        a1 = rv.modifiers.new("a1", "ARRAY")
        a1.use_relative_offset = False
        a1.use_constant_offset = True
        a1.constant_offset_displace = (0, 0, 0.12)
        a1.count = int((BOX_TOP - zr1 - 0.25) / 0.12)
        a2 = rv.modifiers.new("a2", "ARRAY")
        a2.use_relative_offset = False
        a2.use_constant_offset = True
        a2.constant_offset_displace = (-(TRAILER_LEN - 0.2) / n, 0, 0)
        a2.count = n - 1
        # TATA logo decal on the side, above the tandem
        lg = logo_decal(f"tata_side_{side}", mats.tata_white, coll, height=0.95)
        lg.location = (-2.75, y + side * 0.0125, 2.55)
        lg.rotation_euler = (math.pi / 2, 0, 0 if side < 0 else math.pi)
    # roof
    box("roof", ((L0 + L1) / 2, 0, BOX_TOP), (TRAILER_LEN, 2 * HALF_W, 0.02), mats.paint, coll)
    # floor / underside
    box("floor", ((L0 + L1) / 2, 0, zr0 + 0.08), (TRAILER_LEN, 2 * HALF_W - 0.02, 0.16), mats.steel, coll)
    # cross members
    for i in range(int(TRAILER_LEN / 0.3)):
        x = L1 - 0.15 - i * 0.3
        box(f"xm_{i}", (x, 0, zr0 - 0.05), (0.05, 2 * HALF_W - 0.7, 0.10), mats.steel, coll)
    build_rear(mats, coll)
    build_slider(mats, coll)


def logo_decal(name, mat, coll, height=1.0):
    img = mat.node_tree.nodes["Image Texture"].image
    aspect = img.size[0] / img.size[1]
    w = height * aspect
    v = [(-w / 2, -height / 2, 0), (w / 2, -height / 2, 0), (w / 2, height / 2, 0), (-w / 2, height / 2, 0)]
    ob = mesh_obj(name, v, [(0, 1, 2, 3)], mat, coll=coll)
    uv = ob.data.uv_layers.new()
    for loop, co in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop.uv = co
    return ob


def build_rear(mats, coll):
    zr0 = FLOOR_Z
    # rear frame: corner posts, header, sill
    for side in (-1, 1):
        box(f"rear_post_{side}", (-0.06, side * (HALF_W - 0.06), (zr0 + BOX_TOP) / 2), (0.12, 0.12, BOX_TOP - zr0),
            mats.grey_steel, coll)
    box("rear_header", (-0.06, 0, BOX_TOP - 0.12), (0.12, 2 * HALF_W, 0.24), mats.grey_steel, coll)
    box("rear_sill", (-0.07, 0, zr0 + 0.08), (0.16, 2 * HALF_W, 0.42), mats.grey_steel, coll)
    # doors (painted) with seam + lock rods
    zd0, zd1 = zr0 + 0.29, BOX_TOP - 0.24
    for side in (-1, 1):
        box(f"door_{side}", (-0.01, side * (HALF_W - 0.06) / 2, (zd0 + zd1) / 2),
            (0.02, HALF_W - 0.075, zd1 - zd0), mats.paint, coll)
        for k in (0.28, 0.72):
            yy = side * (HALF_W - 0.06) * k
            rod = cylinder(f"lockrod_{side}_{k}", 0.014, zd1 - zd0 - 0.1, 12, mats.alu, coll, axis="Z")
            rod.location = (0.022, yy, (zd0 + zd1) / 2)
            for zz in (zd0 + 0.6, zd1 - 0.5, (zd0 + zd1) / 2):
                box(f"hinge_{side}_{k}_{zz:.2f}", (0.012, side * (HALF_W - 0.12), zz), (0.02, 0.18, 0.06),
                    mats.grey_steel, coll)
    box("door_seam", (0.0, 0, (zd0 + zd1) / 2), (0.03, 0.012, zd1 - zd0), mats.steel, coll)
    # TATA logo on the right-hand door (viewer's left when behind), small
    lg = logo_decal("tata_rear", mats.tata_white, coll, height=0.50)
    lg.location = (0.006, 0.62, zd0 + 0.62)
    lg.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    # tail lights and plate on the sill
    for side in (-1, 1):
        lamp = cylinder(f"tail_{side}", 0.07, 0.03, 32, mats.redlamp, coll, axis="X")
        lamp.location = (0.025, side * (HALF_W - 0.22), zr0 + 0.10)
    plate = logo_decal("plate", mats.plate, coll, height=0.20)
    plate.location = (0.014, 0.0, zr0 + 0.10)
    plate.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    # rear impact guard (ICC bar)
    box("rear_bracket", (-0.45, 0, 0.78), (0.10, 0.80, 0.16), mats.steel, coll)
    for side in (-1, 1):
        box(f"bracket_leg_{side}", (-0.45, side * 0.35, 1.0), (0.08, 0.08, 0.34), mats.steel, coll)
        box(f"bracket_lamp_{side}", (-0.395, side * 0.27, 0.80), (0.01, 0.07, 0.035), mats.redlamp, coll)


def build_slider(mats, coll):
    # longitudinal slider rails
    for side in (-1, 1):
        box(f"slider_{side}", (-2.6, side * 0.48, FLOOR_Z - 0.22), (3.8, 0.10, 0.22), mats.grey_steel, coll)
    for x in AXLES_X:
        axle = cylinder(f"axle_{x}", 0.065, 2 * OUTER_Y - 0.25, 24, mats.steel, coll)
        axle.location = (x, 0, AXLE_Z)
        for side in (-1, 1):
            # hanger + air spring + trailing arm
            box(f"hanger_{x}_{side}", (x - 0.45, side * 0.48, FLOOR_Z - 0.55), (0.12, 0.10, 0.5), mats.steel, coll)
            box(f"arm_{x}_{side}", (x - 0.22, side * 0.48, AXLE_Z + 0.05), (0.62, 0.08, 0.10), mats.steel, coll)
            bag = cylinder(f"airbag_{x}_{side}", 0.13, 0.30, 24, mats.steel, coll, axis="Z")
            bag.location = (x + 0.28, side * 0.48, AXLE_Z + 0.32)
            for e in ("brake",):
                bc = cylinder(f"{e}_{x}_{side}", 0.09, 0.22, 20, mats.steel, coll, axis="X")
                bc.location = (x - 0.2, side * 0.72, AXLE_Z + 0.12)
    # mud flaps behind the rear axle
    for side in (-1, 1):
        box(f"mudflap_{side}", (AXLES_X[0] + 0.78, side * (OUTER_Y - DUAL_SPACING / 2), 0.68),
            (0.012, 0.64, 0.86), mats.flap, coll)
        box(f"flapbar_{side}", (AXLES_X[0] + 0.78, side * 0.80, 1.13), (0.05, 0.9, 0.05), mats.grey_steel, coll)


# ---------------------------------------------------------------- road / world
def build_road(mats, coll):
    v = [(-60, -40, 0), (40, -40, 0), (40, 40, 0), (-60, 40, 0)]
    road = mesh_obj("road", v, [(0, 1, 2, 3)], mats.asphalt, coll=coll)
    lines = {}
    lines["near"] = box("line_near", (-10, -4.48, 0.002), (100, 0.16, 0.003), mats.line, coll)
    lines["far"] = box("line_far", (-10, 4.6, 0.002), (100, 0.12, 0.003), mats.line, coll)
    lines["center"] = box("line_center", (5, 0.0, 0.002), (40, 0.16, 0.003), mats.line, coll)
    return road, lines


def setup_world():
    w = bpy.data.worlds.new("World") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except Exception:
        pass
    try:
        sky.sun_elevation = math.radians(48)
        sky.sun_rotation = math.radians(150)
        sky.altitude = 200
        sky.air_density = 1.2
        sky.dust_density = 2.5
    except Exception:
        pass
    bg.inputs["Strength"].default_value = 0.10
    nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def setup_lights():
    sun_d = bpy.data.lights.new("Sun", "SUN")
    sun_d.energy = 2.6
    sun_d.angle = math.radians(2.5)
    sun_d.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("Sun", sun_d)
    sun.rotation_euler = (math.radians(42), math.radians(-8), math.radians(-35))
    link(sun)
    # soft fill from the camera side so the shaded side of the trailer stays readable
    fill_d = bpy.data.lights.new("Fill", "AREA")
    fill_d.energy = 500
    fill_d.size = 12
    fill = bpy.data.objects.new("Fill", fill_d)
    fill.location = (-2, -12, 3.5)
    fill.rotation_euler = (math.radians(75), 0, 0)
    link(fill)
    return sun, fill


# ---------------------------------------------------------------- cutaway set
def build_cutaway(mats, coll):
    """Underside view: grey floor panel, two axles, 8 tires with contact patches."""
    panel = box("cut_panel", (-2.57, 0, FLOOR_Z - 0.20), (4.2, 2.3, 0.02), mats.underside, coll)
    patches = []
    for x in AXLES_X:
        for side in (-1, 1):
            for k in (DUAL_SPACING / 2, -DUAL_SPACING / 2):
                y = side * (OUTER_Y - DUAL_SPACING / 2) + side * k
                p = box(f"patch_{x}_{side}_{k:.2f}", (x, y, -0.045), (0.19, 0.17, 0.004), mats.patch, coll)
                patches.append(p)
    return panel, patches


# ---------------------------------------------------------------- top level
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build(engine="BLENDER_EEVEE"):
    reset()
    sc = bpy.context.scene
    mats = Mats()
    coll_tr = bpy.data.collections.new("Trailer")
    sc.collection.children.link(coll_tr)
    coll_env = bpy.data.collections.new("Env")
    sc.collection.children.link(coll_env)
    coll_cut = bpy.data.collections.new("Cutaway")
    sc.collection.children.link(coll_cut)
    coll_wide = bpy.data.collections.new("WideSingles")
    sc.collection.children.link(coll_wide)

    build_trailer(mats, coll_tr)
    duals = {}
    for i, x in enumerate(AXLES_X):
        for side in (-1, 1):
            duals[(i, side)] = make_dual_set(f"dual_{i}_{side}", mats, coll_tr, x, side)
    wides = {}
    for i, x in enumerate(AXLES_X):
        for side in (-1, 1):
            wides[(i, side)] = make_wide_single(f"wide_{i}_{side}", mats, coll_wide, x, side)
    road, lines = build_road(mats, coll_env)
    panel, patches = build_cutaway(mats, coll_cut)
    setup_world()
    sun, fill = setup_lights()

    sc.render.engine = engine
    sc.render.fps = 30
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0
    try:
        ee = sc.eevee
        ee.taa_render_samples = 48
        ee.use_raytracing = True
        ee.ray_tracing_options.resolution_scale = "1"
        ee.use_shadows = True
        ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    except Exception as e:
        print("eevee settings:", e)
    sc.render.film_transparent = False
    return dict(mats=mats, duals=duals, wides=wides, road=road, lines=lines, panel=panel, patches=patches,
                sun=sun, fill=fill, colls=dict(trailer=coll_tr, env=coll_env, cut=coll_cut, wide=coll_wide))
