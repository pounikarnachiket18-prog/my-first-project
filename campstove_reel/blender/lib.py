"""Scene library for the camp-stove reel: helpers, materials, environment and props.

Everything is procedural (no downloaded models).  Units are metres; the cans are
modelled at real 355 ml size (66 mm x 122 mm).
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "assets", "textures")

# ---- world layout -----------------------------------------------------------
TABLE_TOP = 0.62          # top of the cutting mat
MAT_Z = TABLE_TOP
STOVE_SPOT = Vector((0.70, 0.30, 0.0))   # bare rock spot right of the table
SUN_DIR = Vector((-0.55, -0.62, 0.56)).normalized()  # towards the sun (behind-left of camera)

CAN_R = 0.033
CUT_B = 0.030      # height of the bottom cup cut from can 2 (outer half)
CUT_A = 0.028      # height of the cup cut from can 1 (inner, holed half)
STOVE_TOP = 0.040  # world height of the flipped inner half's rim (its chime)
N_HOLES = 20
HOLE_Z = 0.0058    # pinhole ring height on the chime, in cup-local coords
HOLE_R = 0.0306


# ---- generic helpers --------------------------------------------------------
def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def new_obj(name, mesh):
    return link(bpy.data.objects.new(name, mesh))


def smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def lathe(name, prof, seg=128, close_axis=True):
    """Revolve a list of (r, z) points around Z. Points with r==0 collapse to one vertex."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg),
                                        r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings[:-1], rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(seg):
                bm.faces.new((a[0], b[i], b[(i + 1) % seg]))
        elif len(b) == 1:
            for i in range(seg):
                bm.faces.new((a[i], a[(i + 1) % seg], b[0]))
        else:
            for i in range(seg):
                bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = new_obj(name, me)
    smooth(ob)
    return ob


def orient_outward(ob, probe_z):
    """Flip normals so that the side-wall face near probe_z points away from the Z axis."""
    me = ob.data
    best = None
    for p in me.polygons:
        c = p.center
        if abs(c.z - probe_z) < 0.004:
            best = p
            break
    if best is None:
        return
    c = best.center
    radial = Vector((c.x, c.y, 0)).normalized()
    if best.normal.dot(radial) < 0:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()


def solidify(ob, t=0.00035, offset_mat=1):
    m = ob.modifiers.new("solid", "SOLIDIFY")
    m.thickness = t
    m.offset = -1
    m.use_even_offset = True
    m.material_offset = offset_mat
    m.material_offset_rim = offset_mat
    return m


def set_parent(ch, par):
    ch.parent = par
    ch.matrix_parent_inverse = Matrix.Identity(4)


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    return link(e)


# ---- node helpers -----------------------------------------------------------
class NT:
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n = self.nt.nodes
        self.l = self.nt.links

    def node(self, t, **kw):
        nd = self.n.new(t)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def link(self, a, b):
        self.l.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        nd = self.n.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        self._feed(nd.inputs[0], a)
        if b is not None:
            self._feed(nd.inputs[1], b)
        return nd.outputs[0]

    def _feed(self, sock, v):
        if isinstance(v, (int, float)):
            sock.default_value = v
        else:
            self.l.new(v, sock)

    def mix(self, fac, a, b):
        nd = self.n.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        ins = [s for s in nd.inputs if s.type == "RGBA"]
        self._feed(nd.inputs[0], fac)
        for s, v in ((ins[0], a), (ins[1], b)):
            if isinstance(v, (tuple, list)):
                s.default_value = (*v[:3], 1.0)
            else:
                self.l.new(v, s)
        return [o for o in nd.outputs if o.type == "RGBA"][0]

    def value(self, name, v):
        nd = self.n.new("ShaderNodeValue")
        nd.name = name
        nd.label = name
        nd.outputs[0].default_value = v
        return nd.outputs[0]

    def objco(self):
        tc = self.n.new("ShaderNodeTexCoord")
        sep = self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(tc.outputs["Object"], sep.inputs[0])
        return sep.outputs[0], sep.outputs[1], sep.outputs[2], tc


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, NT(m), m.node_tree.nodes["Principled BSDF"]


def principled(name, col, metal=0.0, rough=0.5, **kw):
    m, t, p = new_mat(name)
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        p.inputs[k].default_value = v
    return m


def assign(ob, *mats):
    ob.data.materials.clear()
    for m in mats:
        ob.data.materials.append(m)


def set_val(mat, name, v):
    mat.node_tree.nodes[name].outputs[0].default_value = v


# ---- materials --------------------------------------------------------------
def mat_aluminium(name="alu", col=(0.86, 0.87, 0.88), rough=0.16):
    m, t, p = new_mat(name)
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = rough
    p.inputs["Anisotropic"].default_value = 0.3
    # very fine brushed bump
    x, y, z, tc = t.objco()
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900
    t.link(tc.outputs["Object"], nz.inputs["Vector"])
    bump = t.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    t.link(nz.outputs["Fac"], bump.inputs["Height"])
    t.link(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def can_mask_group():
    """Node group: object-space position -> alpha (0 where a pinhole / filler hole /
    rim notch has been cut).  Inputs are controlled by Value nodes in each material."""
    if "can_mask" in bpy.data.node_groups:
        return bpy.data.node_groups["can_mask"]
    g = bpy.data.node_groups.new("can_mask", "ShaderNodeTree")
    iface = g.interface
    for nm in ("X", "Y", "Z", "holes", "center_hole", "notches", "notch_top"):
        iface.new_socket(nm, in_out="INPUT", socket_type="NodeSocketFloat")
    iface.new_socket("Alpha", in_out="OUTPUT", socket_type="NodeSocketFloat")
    gi = g.nodes.new("NodeGroupInput")
    go = g.nodes.new("NodeGroupOutput")

    class T(NT):
        def __init__(self, nt):
            self.nt = nt
            self.n = nt.nodes
            self.l = nt.links
    t = T(g)
    X, Y, Z = gi.outputs["X"], gi.outputs["Y"], gi.outputs["Z"]
    ang = t.math("ARCTAN2", Y, X)                      # -pi..pi
    a01 = t.math("DIVIDE", t.math("ADD", ang, math.pi), 2 * math.pi)  # 0..1
    # --- pinholes on the chime ---
    k = t.math("MULTIPLY", a01, N_HOLES)
    idx = t.math("FLOOR", k)
    fr = t.math("SUBTRACT", t.math("FRACT", k), 0.5)
    arc = t.math("MULTIPLY", fr, 2 * math.pi * HOLE_R / N_HOLES)
    dz = t.math("SUBTRACT", Z, HOLE_Z)
    d2 = t.math("ADD", t.math("MULTIPLY", arc, arc), t.math("MULTIPLY", dz, dz))
    inhole = t.math("LESS_THAN", d2, 0.00075 ** 2)
    active = t.math("LESS_THAN", idx, gi.outputs["holes"])
    hole = t.math("MULTIPLY", inhole, active)
    # --- centre filler hole ---
    rr = t.math("ADD", t.math("MULTIPLY", X, X), t.math("MULTIPLY", Y, Y))
    ch = t.math("MULTIPLY", t.math("LESS_THAN", rr, 0.0032 ** 2),
                t.math("LESS_THAN", Z, 0.02))
    ch = t.math("MULTIPLY", ch, gi.outputs["center_hole"])
    # --- rim notches (16 V-notches along the cut rim) ---
    kn = t.math("MULTIPLY", a01, 16)
    nidx = t.math("FLOOR", kn)
    nfr = t.math("ABSOLUTE", t.math("SUBTRACT", t.math("FRACT", kn), 0.5))  # 0 centre .. .5
    depth = t.math("SUBTRACT", gi.outputs["notch_top"], Z)                  # distance below rim
    vshape = t.math("LESS_THAN", depth, t.math("MULTIPLY", t.math("SUBTRACT", 0.16, nfr), 0.05))
    nact = t.math("LESS_THAN", nidx, gi.outputs["notches"])
    notch = t.math("MULTIPLY", vshape, nact)
    cut = t.math("MAXIMUM", t.math("MAXIMUM", hole, ch), notch)
    alpha = t.math("SUBTRACT", 1.0, cut)
    g.links.new(alpha, go.inputs["Alpha"])
    return g


def mat_can(name, inner=False):
    """Printed can wrap (cylindrical object-space mapping) or the plain inner wall.
    Values driven per frame: cut_prog/cut_z (scored cut line), holes, center_hole,
    notches, notch_top, heat (glow for the working animation)."""
    m, t, p = new_mat(name)
    x, y, z, tc = t.objco()
    cut_prog = t.value("cut_prog", 0.0)
    cut_z = t.value("cut_z", CUT_B)
    holes = t.value("holes", 0.0)
    chole = t.value("center_hole", 0.0)
    notches = t.value("notches", 0.0)
    ntop = t.value("notch_top", CUT_A)
    heat = t.value("heat", 0.0)

    # alpha mask
    g = t.node("ShaderNodeGroup")
    g.node_tree = can_mask_group()
    for nm, s in (("X", x), ("Y", y), ("Z", z), ("holes", holes), ("center_hole", chole),
                  ("notches", notches), ("notch_top", ntop)):
        t.link(s, g.inputs[nm])
    t.link(g.outputs["Alpha"], p.inputs["Alpha"])

    alu = (0.86, 0.87, 0.88)
    if inner:
        col = t.mix(0.0, alu, alu)
        metal_s, rough_s = 1.0, 0.24
        p.inputs["Metallic"].default_value = 1.0
        p.inputs["Roughness"].default_value = 0.34
        p.inputs["Base Color"].default_value = (0.52, 0.51, 0.49, 1)
        base_col = None
    else:
        # cylindrical UV
        ang = t.math("ARCTAN2", y, x)
        u = t.math("DIVIDE", t.math("ADD", ang, math.pi), 2 * math.pi)
        v = t.math("DIVIDE", t.math("SUBTRACT", z, 0.012), 0.096)
        comb = t.node("ShaderNodeCombineXYZ")
        t.link(u, comb.inputs[0])
        t.link(v, comb.inputs[1])
        img = t.node("ShaderNodeTexImage")
        img.image = bpy.data.images.load(os.path.join(TEX, "can_label.png"), check_existing=True)
        img.extension = "EXTEND"
        ink = t.node("ShaderNodeTexImage")
        ink.image = bpy.data.images.load(os.path.join(TEX, "can_label_ink.png"), check_existing=True)
        ink.image.colorspace_settings.name = "Non-Color"
        ink.extension = "EXTEND"
        t.link(comb.outputs[0], img.inputs[0])
        t.link(comb.outputs[0], ink.inputs[0])
        inside = t.math("MULTIPLY", t.math("GREATER_THAN", v, 0.0), t.math("LESS_THAN", v, 1.0))
        col = t.mix(inside, alu, img.outputs["Color"])
        inkv = t.math("MULTIPLY", ink.outputs["Color"], inside)
        metal = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", inkv, 0.85))
        rough = t.math("ADD", 0.17, t.math("MULTIPLY", inkv, 0.16))
        # scored cut line: thin dark band at cut_z, growing round the can with cut_prog
        dzc = t.math("ABSOLUTE", t.math("SUBTRACT", z, cut_z))
        band = t.math("LESS_THAN", dzc, 0.00045)
        grow = t.math("LESS_THAN", u, cut_prog)
        line = t.math("MULTIPLY", band, grow)
        col = t.mix(line, col, (0.02, 0.02, 0.02))
        metal = t.math("MULTIPLY", metal, t.math("SUBTRACT", 1.0, line))
        t.link(col, p.inputs["Base Color"])
        t.link(metal, p.inputs["Metallic"])
        t.link(rough, p.inputs["Roughness"])
        p.inputs["Coat Weight"].default_value = 0.25
        p.inputs["Coat Roughness"].default_value = 0.05
    # heat glow (orange emission ramping with `heat`)
    p.inputs["Emission Color"].default_value = (1.0, 0.36, 0.08, 1)
    t.link(t.math("MULTIPLY", heat, 1.2), p.inputs["Emission Strength"])
    return m


def mat_flame(name, tip=(1.0, 0.55, 0.15), core=(0.15, 0.35, 1.0), strength=14.0, orange=0.35):
    """Emissive, partly transparent flame. Uses object Z (0 = base, 1 = tip) for the colour ramp."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = NT(m)
    t.n.clear()
    out = t.node("ShaderNodeOutputMaterial")
    x, y, z, tc = t.objco()
    zz = t.math("MINIMUM", t.math("MAXIMUM", z, 0.0), 1.0)
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 3.0
    mp = t.node("ShaderNodeMapping")
    mp.name = "flick"
    t.link(tc.outputs["Object"], mp.inputs["Vector"])
    t.link(mp.outputs["Vector"], nz.inputs["Vector"])
    # colour: core blue -> pale violet -> orange tip (above 1-orange)
    tipmix = t.math("SMOOTH_MIN", 1.0, t.math("MULTIPLY", t.math("SUBTRACT", zz, 1.0 - orange), 1.0 / max(orange, 1e-3)), 0.1) if False else \
        t.math("MAXIMUM", 0.0, t.math("DIVIDE", t.math("SUBTRACT", zz, 1.0 - orange), max(orange, 1e-3)))
    tipmix = t.math("MINIMUM", tipmix, 1.0)
    col = t.mix(tipmix, core, tip)
    # alpha: strong at the base, fading at the tip and at the silhouette (fresnel-ish via layer weight)
    lw = t.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    edge = t.math("SUBTRACT", 1.0, lw.outputs["Facing"])
    fade = t.math("POWER", t.math("SUBTRACT", 1.0, zz), 0.7)
    a = t.math("MULTIPLY", t.math("MULTIPLY", edge, fade), t.math("ADD", 0.55, t.math("MULTIPLY", nz.outputs["Fac"], 0.9)))
    a = t.math("MINIMUM", a, 1.0)
    em = t.node("ShaderNodeEmission")
    t.link(col, em.inputs["Color"])
    st = t.value("strength", strength)
    t.link(st, em.inputs["Strength"])
    tr = t.node("ShaderNodeBsdfTransparent")
    mx = t.node("ShaderNodeMixShader")
    t.link(a, mx.inputs[0])
    t.link(tr.outputs[0], mx.inputs[1])
    t.link(em.outputs[0], mx.inputs[2])
    t.link(mx.outputs[0], out.inputs["Surface"])
    return m


def mat_glow(name, col, strength, alpha=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = NT(m)
    t.n.clear()
    out = t.node("ShaderNodeOutputMaterial")
    em = t.node("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    st = t.value("strength", strength)
    t.link(st, em.inputs["Strength"])
    tr = t.node("ShaderNodeBsdfTransparent")
    mx = t.node("ShaderNodeMixShader")
    av = t.value("alpha", alpha)
    t.link(av, mx.inputs[0])
    t.link(tr.outputs[0], mx.inputs[1])
    t.link(em.outputs[0], mx.inputs[2])
    t.link(mx.outputs[0], out.inputs["Surface"])
    return m


def mat_steam(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = NT(m)
    t.n.clear()
    out = t.node("ShaderNodeOutputMaterial")
    tc = t.node("ShaderNodeTexCoord")
    mp = t.node("ShaderNodeMapping")
    mp.name = "rise"
    t.link(tc.outputs["UV"], mp.inputs["Vector"])
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.6
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Distortion"].default_value = 2.5
    mp.inputs["Scale"].default_value = (1.0, 0.45, 1.0)
    t.link(mp.outputs["Vector"], nz.inputs["Vector"])
    sep = t.node("ShaderNodeSeparateXYZ")
    t.link(tc.outputs["UV"], sep.inputs[0])
    # soft horizontal + vertical falloff
    hx = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", t.math("ABSOLUTE", t.math("SUBTRACT", sep.outputs[0], 0.5)), 2.0))
    vy = t.math("MULTIPLY", sep.outputs[1], t.math("SUBTRACT", 1.0, sep.outputs[1]))
    shape = t.math("MULTIPLY", t.math("POWER", t.math("MAXIMUM", hx, 0.0), 2.0), t.math("MULTIPLY", vy, 4.0))
    dens = t.math("MULTIPLY", shape, t.math("MAXIMUM", 0.0, t.math("SUBTRACT", nz.outputs["Fac"], 0.42)))
    amt = t.value("amount", 0.0)
    a = t.math("MINIMUM", 0.7, t.math("MULTIPLY", dens, t.math("MULTIPLY", amt, 3.0)))
    em = t.node("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    em.inputs["Strength"].default_value = 0.9
    tr = t.node("ShaderNodeBsdfTransparent")
    mx = t.node("ShaderNodeMixShader")
    t.link(a, mx.inputs[0])
    t.link(tr.outputs[0], mx.inputs[1])
    t.link(em.outputs[0], mx.inputs[2])
    t.link(mx.outputs[0], out.inputs["Surface"])
    return m


# ---- render / world ---------------------------------------------------------
def setup_render(w=1080, h=1920, samples=32, threads=0):
    sc = bpy.context.scene
    if threads:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = threads
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 6.0
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc.view_settings.exposure = -0.40


def build_sky():
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    t = NT(w)
    t.n.clear()
    out = t.node("ShaderNodeOutputWorld")
    sky = t.node("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    elev = math.asin(SUN_DIR.z)
    rot = math.atan2(SUN_DIR.x, SUN_DIR.y)  # Blender sky: rotation measured from +Y? tuned visually
    sky.sun_elevation = elev
    sky.sun_rotation = -rot + math.pi / 2 if False else math.atan2(SUN_DIR.y, SUN_DIR.x) - math.pi / 2
    sky.sun_disc = False
    sky.air_density = 1.0
    sky.aerosol_density = 0.6
    sky.altitude = 1800
    bg = t.node("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.22
    t.link(sky.outputs[0], bg.inputs[0])
    t.link(bg.outputs[0], out.inputs[0])
    # sun lamp
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = 4.8
    ld.angle = math.radians(1.2)
    ld.color = (1.0, 0.89, 0.74)
    sun = new_obj("sun", ld)
    sun.rotation_euler = (-SUN_DIR).to_track_quat("-Z", "Y").to_euler()
    return sky


def _terrain(name, x0, x1, y0, y1, nx, ny, hfun, mat):
    bm = bmesh.new()
    verts = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            row.append(bm.verts.new((x, y, hfun(x, y))))
        verts.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = new_obj(name, me)
    smooth(ob)
    assign(ob, mat)
    return ob


def mat_landscape():
    """Grass on gentle slopes, rock on steep ones, snow high up, blue haze with distance."""
    m, t, p = new_mat("landscape")
    geo = t.node("ShaderNodeNewGeometry")
    sepn = t.node("ShaderNodeSeparateXYZ")
    t.link(geo.outputs["Normal"], sepn.inputs[0])
    sepp = t.node("ShaderNodeSeparateXYZ")
    t.link(geo.outputs["Position"], sepp.inputs[0])
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.02
    nz.inputs["Detail"].default_value = 8
    t.link(geo.outputs["Position"], nz.inputs["Vector"])
    nz2 = t.node("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 0.4
    nz2.inputs["Detail"].default_value = 6
    t.link(geo.outputs["Position"], nz2.inputs["Vector"])
    grass = t.mix(nz.outputs["Fac"], (0.10, 0.22, 0.02), (0.30, 0.42, 0.05))
    grass = t.mix(t.math("MULTIPLY", nz2.outputs["Fac"], 0.5), grass, (0.22, 0.32, 0.05))
    nz3 = t.node("ShaderNodeTexNoise")
    nz3.inputs["Scale"].default_value = 0.006
    nz3.inputs["Detail"].default_value = 12
    nz3.inputs["Roughness"].default_value = 0.65
    t.link(geo.outputs["Position"], nz3.inputs["Vector"])
    rock = t.mix(nz3.outputs["Fac"], (0.13, 0.12, 0.11), (0.44, 0.41, 0.36))
    rock = t.mix(t.math("MULTIPLY", nz2.outputs["Fac"], 0.4), rock, (0.30, 0.27, 0.23))
    lbump = t.node("ShaderNodeBump")
    lbump.inputs["Strength"].default_value = 0.8
    lbump.inputs["Distance"].default_value = 25.0
    t.link(nz3.outputs["Fac"], lbump.inputs["Height"])
    t.link(lbump.outputs["Normal"], p.inputs["Normal"])
    steep = t.math("SUBTRACT", 1.0, sepn.outputs[2])
    st = t.math("MULTIPLY", t.math("SUBTRACT", t.math("ADD", steep, t.math("MULTIPLY", nz.outputs["Fac"], 0.25)), 0.38), 6.0, clamp=True)
    col = t.mix(st, grass, rock)
    # snow above ~ 900 m on not-too-steep faces
    snowh = t.math("MULTIPLY", t.math("SUBTRACT", t.math("ADD", sepp.outputs[2], t.math("MULTIPLY", nz.outputs["Fac"], 260)), 980), 0.01, clamp=True)
    snow = t.math("MULTIPLY", snowh, t.math("MULTIPLY", t.math("SUBTRACT", sepn.outputs[2], 0.35), 4.0, clamp=True))
    col = t.mix(snow, col, (0.92, 0.94, 0.97))
    # aerial perspective
    cam = t.node("ShaderNodeCameraData")
    hz = t.math("SUBTRACT", 1.0, t.math("EXPONENT", t.math("MULTIPLY", cam.outputs["View Distance"], -0.00022)))
    hz = t.math("MULTIPLY", hz, 0.62)
    col = t.mix(hz, col, (0.55, 0.66, 0.82))
    t.link(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    # haze also adds a little emission so far hills don't go dark in shadow
    t.link(col, p.inputs["Emission Color"])
    t.link(t.math("MULTIPLY", hz, 0.35), p.inputs["Emission Strength"])
    return m


def build_landscape():
    mat = mat_landscape()
    rnd = random.Random(7)

    def peaks(x, y):
        v = Vector((x * 0.00045, y * 0.00045, 0.3))
        h = noise.ridged_multi_fractal(v, 0.9, 2.1, 6, 1.0, 2.0, noise_basis="PERLIN_ORIGINAL")
        base = noise.fractal(Vector((x * 0.0012, y * 0.0012, 1.7)), 0.8, 2.0, 5)
        dist = max(0.0, (y - 1500) / 1800)
        amp = 60 + 1500 * min(1.0, dist) ** 0.9
        return h * amp * 0.85 + base * 160 + 40 * min(1.0, dist * 3)
    _terrain("peaks", -8000, 8000, 900, 7500, 340, 190, peaks, mat)

    def hills(x, y):
        # green rolling slopes between the campsite rock and the big peaks
        d = max(0.0, (y - 20) / 700)
        v = Vector((x * 0.004, y * 0.004, 4.2))
        h = noise.fractal(v, 0.7, 2.0, 6) * 55 * min(1.0, d) + d * d * 140
        # a valley that dips in front of the camera so the slopes rise on both sides
        h += (abs(x) / 1100) ** 1.6 * 70 * min(1.0, d * 1.5)
        return h - 6
    _terrain("hills", -1600, 1600, -60, 900, 220, 110, hills, mat)


def mat_rock(name="granite"):
    m, t, p = new_mat(name)
    geo = t.node("ShaderNodeTexCoord")
    v = geo.outputs["Object"]
    vor = t.node("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 18
    t.link(v, vor.inputs["Vector"])
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 10
    t.link(v, nz.inputs["Vector"])
    big = t.node("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 1.6
    big.inputs["Detail"].default_value = 6
    t.link(v, big.inputs["Vector"])
    grain = t.node("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 420
    grain.inputs["Detail"].default_value = 2
    t.link(v, grain.inputs["Vector"])
    c = t.mix(nz.outputs["Fac"], (0.30, 0.28, 0.25), (0.52, 0.49, 0.44))
    c = t.mix(t.math("MULTIPLY", t.math("GREATER_THAN", grain.outputs["Fac"], 0.62), 0.8), c, (0.12, 0.12, 0.12))
    c = t.mix(t.math("MULTIPLY", t.math("GREATER_THAN", grain.outputs["Fac"], 0.66), 0.0) , c, c)
    c = t.mix(t.math("MULTIPLY", big.outputs["Fac"], 0.6), c, (0.30, 0.27, 0.23))
    # lichen patches
    lich = t.node("ShaderNodeTexNoise")
    lich.inputs["Scale"].default_value = 9
    lich.inputs["Detail"].default_value = 8
    t.link(v, lich.inputs["Vector"])
    lm = t.math("MULTIPLY", t.math("SUBTRACT", lich.outputs["Fac"], 0.63), 12, clamp=True)
    c = t.mix(lm, c, (0.48, 0.50, 0.14))
    t.link(c, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.82
    bump = t.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.006
    hh = t.math("ADD", t.math("MULTIPLY", nz.outputs["Fac"], 0.6), t.math("MULTIPLY", vor.outputs["Distance"], 0.4))
    t.link(hh, bump.inputs["Height"])
    t.link(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def build_ground():
    """Granite outcrop: flat within ~1.8 m of the camp, breaking into bumps and a
    grassy meadow further out."""
    rock = mat_rock()
    meadow = principled("meadow", (0.17, 0.33, 0.07), rough=0.95)
    t = NT(meadow)
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3
    nz.inputs["Detail"].default_value = 8
    c = t.mix(nz.outputs["Fac"], (0.10, 0.22, 0.02), (0.30, 0.40, 0.05))
    t.link(c, meadow.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

    def h(x, y):
        r = math.hypot(x - 0.3, y - 0.2)
        flat = max(0.0, r - 1.8)
        return noise.fractal(Vector((x * 0.9, y * 0.9, 0.5)), 0.6, 2.0, 5) * 0.05 * min(1.0, flat) + \
            flat * flat * 0.02 - 0.002 * min(1, r)
    slab = _terrain("rock_slab", -5, 6, -4, 7, 160, 160, h, rock)
    # meadow plane under/around the slab
    def hm(x, y):
        return -0.25 + noise.fractal(Vector((x * 0.08, y * 0.08, 2.0)), 0.6, 2.0, 4) * 0.6 + max(0, y - 10) * 0.03
    _terrain("meadow", -60, 60, -40, 60, 120, 100, hm, meadow)
    # boulders
    rnd = random.Random(11)
    boulder_mat = mat_rock("boulder")
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(2.6, 6.5)
        x, y = 0.3 + d * math.cos(a), 0.2 + d * math.sin(a)
        if -1.2 < x < 1.8 and y < -1.0:  # keep the main camera side clear
            continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        ob = bpy.context.active_object
        ob.name = f"boulder{i}"
        s = rnd.uniform(0.15, 0.7)
        ob.scale = (s * rnd.uniform(1, 1.8), s * rnd.uniform(0.8, 1.4), s * rnd.uniform(0.4, 0.8))
        ob.location = (x, y, h(x, y) - s * 0.15)
        ob.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        tex = bpy.data.textures.new(f"bt{i}", "VORONOI")
        tex.noise_scale = 0.6
        dm = ob.modifiers.new("d", "DISPLACE")
        dm.texture = tex
        dm.strength = 0.25
        smooth(ob)
        assign(ob, boulder_mat)
    # pebbles and small stones on the slab (kept clear of the stove spot and table)
    pm = mat_rock("pebble")
    for k in range(3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co *= 1 + 0.25 * noise.noise(v.co * 1.7 + Vector((k, 0, 0)))
        me = bpy.data.meshes.new(f"pebble{k}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(pm)
        for pl in me.polygons:
            pl.use_smooth = True
        for i in range(140):
            x = rnd.uniform(-1.6, 2.4)
            y = rnd.uniform(-1.2, 3.0)
            if (Vector((x, y, 0)) - STOVE_SPOT).length < 0.22 or (abs(x) < 0.5 and abs(y) < 0.35):
                continue
            ob = bpy.data.objects.new(f"pb{k}_{i}", me)
            s = rnd.uniform(0.004, 0.03) * (1 + 2 * (rnd.random() < 0.08))
            ob.scale = (s * rnd.uniform(1, 1.6), s, s * rnd.uniform(0.4, 0.7))
            ob.location = (x, y, h(x, y) + s * 0.15)
            ob.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            link(ob)
    return slab


def build_grass():
    """Instanced grass tufts on the meadow and in the cracks at the slab edge."""
    rnd = random.Random(5)
    bm = bmesh.new()
    for b in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        lean = rnd.uniform(0.1, 0.5)
        hgt = rnd.uniform(0.07, 0.16)
        w = 0.004
        ox, oy = rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy * w, dx * w
        v0 = bm.verts.new((ox - px, oy - py, 0))
        v1 = bm.verts.new((ox + px, oy + py, 0))
        v2 = bm.verts.new((ox + dx * lean * hgt * 0.5 + px * 0.5, oy + dy * lean * hgt * 0.5 + py * 0.5, hgt * 0.6))
        v3 = bm.verts.new((ox + dx * lean * hgt * 0.5 - px * 0.5, oy + dy * lean * hgt * 0.5 - py * 0.5, hgt * 0.6))
        v4 = bm.verts.new((ox + dx * lean * hgt, oy + dy * lean * hgt, hgt))
        bm.faces.new((v0, v1, v2, v3))
        bm.faces.new((v3, v2, v4))
    me = bpy.data.meshes.new("tuft")
    bm.to_mesh(me)
    bm.free()
    gm = principled("grass", (0.22, 0.38, 0.04), rough=0.6, **{"Subsurface Weight": 0.0})
    me.materials.append(gm)
    coll = bpy.data.collections.new("grass")
    bpy.context.scene.collection.children.link(coll)
    n = 0
    for i in range(2600):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(1.9, 14) ** 1.0
        x, y = 0.3 + d * math.cos(a), 0.2 + d * math.sin(a)
        ob = bpy.data.objects.new(f"tuft{i}", me)
        ob.location = (x, y, -0.01 + (0 if d < 5 else -0.2))
        s = rnd.uniform(0.7, 1.6)
        ob.scale = (s, s, s)
        ob.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        coll.objects.link(ob)
        n += 1
    # small tufts poking out of cracks near the stove spot (as in a real granite slab)
    for i in range(40):
        x = STOVE_SPOT.x + rnd.uniform(-1.2, 1.2)
        y = STOVE_SPOT.y + rnd.uniform(-0.6, 1.4)
        if (Vector((x, y, 0)) - STOVE_SPOT).length < 0.35:
            continue
        ob = bpy.data.objects.new(f"crack{i}", me)
        ob.location = (x, y, -0.005)
        s = rnd.uniform(0.25, 0.5)
        ob.scale = (s, s, s)
        coll.objects.link(ob)
    return coll


def build_pines():
    """A few conifers on the mid slopes for scale (not a forest)."""
    rnd = random.Random(21)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=0.0, depth=3.2,
                          matrix=Matrix.Translation((0, 0, 2.4)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.15, radius2=0.15, depth=1.0,
                          matrix=Matrix.Translation((0, 0, 0.5)))
    me = bpy.data.meshes.new("pine")
    bm.to_mesh(me)
    bm.free()
    pm = principled("pine", (0.04, 0.12, 0.05), rough=0.9)
    me.materials.append(pm)
    coll = bpy.data.collections.new("pines")
    bpy.context.scene.collection.children.link(coll)
    hills = bpy.data.objects["hills"]
    for i in range(140):
        x = rnd.uniform(-500, 500)
        y = rnd.uniform(90, 600)
        if abs(x) < 60 and y < 250:
            continue
        # sample terrain height by ray cast
        hit, loc, *_ = hills.ray_cast(Vector((x, y, 2000)), Vector((0, 0, -1)))
        if not hit:
            continue
        ob = bpy.data.objects.new(f"pine{i}", me)
        ob.location = loc
        s = rnd.uniform(2.5, 5.0)
        ob.scale = (s * 0.7, s * 0.7, s)
        coll.objects.link(ob)


def build_tent():
    """Orange dome tent behind the table for the campsite read."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0)
    ob = bpy.context.active_object
    ob.name = "tent"
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.scale = (1.1, 0.9, 0.62)
    ob.location = (-2.6, 4.2, -0.02)
    ob.rotation_euler = (0, 0, math.radians(20))
    smooth(ob)
    solidify(ob, 0.01, 0)
    m, t, p = new_mat("tent")
    p.inputs["Base Color"].default_value = (0.85, 0.28, 0.05, 1)
    p.inputs["Roughness"].default_value = 0.65
    p.inputs["Sheen Weight"].default_value = 0.3
    assign(ob, m)
    # door panel
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.32, depth=0.02)
    d = bpy.context.active_object
    d.name = "tent_door"
    d.rotation_euler = (math.radians(90), 0, math.radians(20))
    d.scale = (1, 1.3, 1)
    d.location = (-2.6 + 0.35, 4.2 - 0.82, 0.2)
    assign(d, principled("door", (0.12, 0.14, 0.12), rough=0.8))


def mat_wood():
    m, t, p = new_mat("wood")
    tc = t.node("ShaderNodeTexCoord")
    mp = t.node("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 14, 1)
    t.link(tc.outputs["Object"], mp.inputs["Vector"])
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Distortion"].default_value = 2.5
    t.link(mp.outputs["Vector"], nz.inputs["Vector"])
    wav = t.node("ShaderNodeTexWave")
    wav.inputs["Scale"].default_value = 9
    wav.inputs["Distortion"].default_value = 6
    t.link(mp.outputs["Vector"], wav.inputs["Vector"])
    c = t.mix(nz.outputs["Fac"], (0.42, 0.20, 0.07), (0.66, 0.36, 0.14))
    c = t.mix(t.math("MULTIPLY", wav.outputs["Fac"], 0.35), c, (0.30, 0.13, 0.04))
    t.link(c, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.5
    p.inputs["Coat Weight"].default_value = 0.4
    p.inputs["Coat Roughness"].default_value = 0.25
    return m


def build_table():
    wood = mat_wood()
    legm = mat_aluminium("leg_alu", (0.7, 0.71, 0.72), 0.3)
    root = empty("table")
    L, W = 0.86, 0.58
    n = 7
    for i in range(n):
        bpy.ops.mesh.primitive_cube_add(size=1)
        s = bpy.context.active_object
        s.name = f"slat{i}"
        s.scale = (L, W / n - 0.006, 0.022)
        s.location = (0, -W / 2 + (i + 0.5) * W / n, TABLE_TOP - 0.011 - 0.003)
        bv = s.modifiers.new("bv", "BEVEL")
        bv.width = 0.004
        bv.segments = 3
        assign(s, wood)
        set_parent(s, root)
        s.location = s.location
    # rails + X legs
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.011, depth=W)
        r = bpy.context.active_object
        r.rotation_euler = (math.radians(90), 0, 0)
        r.location = (sx * (L / 2 - 0.07), 0, TABLE_TOP - 0.04)
        assign(r, legm)
        for sy in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.012, depth=0.72)
            g = bpy.context.active_object
            g.location = (sx * (L / 2 - 0.07), sy * 0.12, TABLE_TOP / 2 - 0.02)
            g.rotation_euler = (sy * math.radians(28), 0, 0)
            assign(g, legm)
    # cutting mat (30 x 30 cm, 3 mm thick)
    bpy.ops.mesh.primitive_cube_add(size=1)
    mat = bpy.context.active_object
    mat.name = "cutting_mat"
    mat.scale = (0.40, 0.40, 0.003)
    mat.location = (0.02, -0.02, MAT_Z - 0.0015)
    mat.rotation_euler = (0, 0, math.radians(-8))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m, t, p = new_mat("mat")
    tc = t.node("ShaderNodeTexCoord")
    mp = t.node("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    mp.inputs["Scale"].default_value = (1 / 0.40, 1 / 0.40, 1)
    t.link(tc.outputs["Object"], mp.inputs["Vector"])
    img = t.node("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX, "cutting_mat.png"))
    t.link(mp.outputs["Vector"], img.inputs[0])
    t.link(img.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    assign(mat, m)


# ---- props ------------------------------------------------------------------
def can_profile_bottom(h):
    """Outer surface of a can from the dome centre to height h."""
    return [(0.0, 0.0098), (0.006, 0.0096), (0.012, 0.0088), (0.017, 0.0072), (0.0205, 0.0052),
            (0.0228, 0.0030), (0.0240, 0.0012), (0.0250, 0.0002), (0.0262, 0.0), (0.0274, 0.0004),
            (0.0290, 0.0016), (0.0306, 0.0036), (0.0318, 0.0062), (0.0326, 0.0090), (0.0330, 0.0120),
            (0.0330, h)]


def can_profile_top(h):
    return [(0.0330, h), (0.0330, 0.1080), (0.0326, 0.1110), (0.0310, 0.1150), (0.0290, 0.1180),
            (0.0276, 0.1198), (0.0276, 0.1212), (0.0282, 0.1222), (0.0270, 0.1226), (0.0262, 0.1214),
            (0.0258, 0.1180), (0.0240, 0.1176), (0.0, 0.1178)]


def build_can(name, cut_h, mats):
    """Returns (root empty, bottom cup, upper body). The two pieces share the root so
    they read as one can until they are pulled apart."""
    root = empty(name)
    outer, inner = mats
    cup = lathe(name + "_cup", can_profile_bottom(cut_h))
    orient_outward(cup, cut_h * 0.6)
    solidify(cup)
    assign(cup, outer, inner)
    body = lathe(name + "_body", can_profile_top(cut_h))
    orient_outward(body, 0.06)
    solidify(body)
    assign(body, outer, inner)
    set_parent(cup, root)
    set_parent(body, root)
    # pull tab
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=0.0085)
    for v in bm.verts:
        v.co.x *= 1.45
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0007)
    me = bpy.data.meshes.new(name + "_tab")
    bm.to_mesh(me)
    bm.free()
    tab = new_obj(name + "_tab", me)
    tab.location = (0.006, 0, 0.1196)
    assign(tab, bpy.data.materials["alu"])
    set_parent(tab, root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0018, depth=0.001)
    rv = bpy.context.active_object
    rv.name = name + "_rivet"
    rv.location = (0, 0, 0.1185)
    assign(rv, bpy.data.materials["alu"])
    set_parent(rv, root)
    return root, cup, body


def _extrude_poly(name, pts, thick, z0=0.0):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = new_obj(name, me)
    bv = ob.modifiers.new("bv", "BEVEL")
    bv.width = 0.0005
    bv.segments = 2
    bv.limit_method = "ANGLE"
    return ob


def build_scissors():
    """Stainless all-metal scissors, ~19 cm. Root at the pivot, blades along +X.
    Children jawA / jawB rotate about local Z to open/close."""
    steel, t, p = new_mat("steel")
    p.inputs["Base Color"].default_value = (0.62, 0.64, 0.67, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.22
    p.inputs["Anisotropic"].default_value = 0.6
    satin, t2, p2 = new_mat("steel_satin")
    p2.inputs["Base Color"].default_value = (0.50, 0.52, 0.55, 1)
    p2.inputs["Metallic"].default_value = 1.0
    p2.inputs["Roughness"].default_value = 0.3
    root = empty("scissors")
    blade = [(-0.004, -0.0045), (0.012, -0.0050), (0.050, -0.0042), (0.085, -0.0022),
             (0.098, -0.0002), (0.096, 0.0012), (0.070, 0.0022), (0.030, 0.0040),
             (0.006, 0.0062), (-0.006, 0.0060), (-0.012, 0.0030)]
    shank = [(-0.010, -0.0040), (-0.030, -0.0090), (-0.052, -0.0160), (-0.058, -0.0115),
             (-0.034, -0.0035), (-0.010, 0.0030)]
    jaws = []
    for k, sgn in ((0, 1), (1, -1)):
        jaw = empty(f"jaw{'AB'[k]}")
        set_parent(jaw, root)
        zoff = 0.0 if k == 0 else -0.0026
        b = _extrude_poly(f"blade{k}", [(x, y * sgn) for x, y in blade] if sgn > 0 else
                          [(x, y * sgn) for x, y in reversed(blade)], 0.0025, zoff)
        assign(b, steel)
        set_parent(b, jaw)
        s = _extrude_poly(f"shank{k}", [(x, y * sgn) for x, y in shank] if sgn > 0 else
                          [(x, y * sgn) for x, y in reversed(shank)], 0.0025, zoff)
        assign(s, satin)
        set_parent(s, jaw)
        # finger loop
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0155 if k == 0 else 0.019, minor_radius=0.0032,
                                         major_segments=48, minor_segments=12)
        lp = bpy.context.active_object
        lp.name = f"loop{k}"
        lp.scale = (1.0, 0.72, 0.62)
        lp.location = (-0.070, -0.026 * sgn, zoff + 0.00125)
        smooth(lp)
        assign(lp, satin)
        set_parent(lp, jaw)
        jaws.append(jaw)
    # pivot screw
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0035, depth=0.0062)
    pv = bpy.context.active_object
    pv.name = "pivot"
    pv.location = (0, 0, -0.0001)
    bv = pv.modifiers.new("bv", "BEVEL")
    bv.width = 0.0008
    bv.segments = 3
    smooth(pv)
    assign(pv, steel)
    set_parent(pv, root)
    return root, jaws


def set_scissors_open(jaws, deg):
    jaws[0].rotation_euler = (0, 0, math.radians(deg / 2))
    jaws[1].rotation_euler = (0, 0, -math.radians(deg / 2))


def build_bottle():
    """Generic white, slightly translucent HDPE squeeze bottle with a tall cone nozzle."""
    m, t, p = new_mat("hdpe")
    p.inputs["Base Color"].default_value = (0.93, 0.93, 0.91, 1)
    p.inputs["Roughness"].default_value = 0.42
    p.inputs["Subsurface Weight"].default_value = 0.6
    p.inputs["Subsurface Radius"].default_value = (0.02, 0.02, 0.02)
    p.inputs["Subsurface Scale"].default_value = 0.5
    p.inputs["Transmission Weight"].default_value = 0.15
    root = empty("bottle")
    prof = [(0.0, 0.0), (0.024, 0.0), (0.029, 0.002), (0.030, 0.008), (0.030, 0.112), (0.028, 0.124),
            (0.020, 0.134), (0.0125, 0.139), (0.0125, 0.149), (0.0, 0.149)]
    body = lathe("bottle_body", prof, 64)
    assign(body, m)
    set_parent(body, root)
    # fuel level inside (seen through the translucent plastic)
    cap = [(0.0, 0.146), (0.0145, 0.146), (0.0148, 0.149), (0.0148, 0.162), (0.012, 0.165),
           (0.006, 0.170), (0.0035, 0.196), (0.0016, 0.214), (0.0, 0.2155)]
    c = lathe("bottle_cap", cap, 48)
    m2, t2, p2 = new_mat("hdpe_cap")
    p2.inputs["Base Color"].default_value = (0.97, 0.97, 0.96, 1)
    p2.inputs["Roughness"].default_value = 0.35
    p2.inputs["Subsurface Weight"].default_value = 0.4
    p2.inputs["Subsurface Radius"].default_value = (0.01, 0.01, 0.01)
    assign(c, m2)
    set_parent(c, root)
    # moulded ribs on the cap
    for i in range(24):
        bpy.ops.mesh.primitive_cube_add(size=1)
        r = bpy.context.active_object
        a = 2 * math.pi * i / 24
        r.scale = (0.0008, 0.0008, 0.012)
        r.location = (0.0149 * math.cos(a), 0.0149 * math.sin(a), 0.155)
        r.rotation_euler = (0, 0, a)
        assign(r, m2)
        set_parent(r, root)
    return root


def build_stream():
    """Fuel stream from the nozzle: a bevelled bezier whose visible length grows."""
    cu = bpy.data.curves.new("stream", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0011
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    ob = new_obj("stream", cu)
    m, t, p = new_mat("alcohol")
    p.inputs["Base Color"].default_value = (0.92, 0.97, 1.0, 1)
    p.inputs["Roughness"].default_value = 0.02
    p.inputs["Transmission Weight"].default_value = 1.0
    p.inputs["IOR"].default_value = 1.36
    assign(ob, m)
    return ob


def set_stream(ob, p0, p1, p2, grow0=0.0, grow1=1.0):
    sp = ob.data.splines[0]
    pts = sp.bezier_points
    for bp, co in zip(pts, (p0, p1, p2)):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob.data.bevel_factor_start = grow0
    ob.data.bevel_factor_end = grow1


def build_match():
    root = empty("match")
    bpy.ops.mesh.primitive_cube_add(size=1)
    s = bpy.context.active_object
    s.name = "match_stick"
    s.scale = (0.0024, 0.0024, 0.07)
    s.location = (0, 0, -0.035)
    assign(s, principled("matchwood", (0.85, 0.68, 0.42), rough=0.7))
    set_parent(s, root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.0026)
    h = bpy.context.active_object
    h.name = "match_head"
    h.scale = (1, 1, 1.5)
    h.location = (0, 0, 0.001)
    smooth(h)
    assign(h, principled("matchhead", (0.55, 0.05, 0.03), rough=0.6))
    set_parent(h, root)
    return root


def flame_mesh(name, seg=24):
    """Teardrop with base at z=0 and tip at z=1 (unit size; scale the object)."""
    prof = [(0.0, -0.05)]
    for i in range(1, 21):
        tt = i / 20
        r = 0.32 * math.sin(math.pi * min(1, tt * 1.15) ** 0.55) * (1 - tt) ** 0.6 + 0.0
        prof.append((max(r, 0.0005), tt))
    prof.append((0.0, 1.0))
    ob = lathe(name, prof, seg)
    ob.visible_shadow = False
    return ob


def build_flames():
    fm = mat_flame("flame_center", strength=2.6, orange=0.40)
    center = flame_mesh("flame_center")
    assign(center, fm)
    jm = mat_flame("flame_jet", tip=(0.55, 0.45, 1.0), core=(0.04, 0.18, 1.0), strength=3.2, orange=0.2)
    jet_mesh = flame_mesh("jet_proto").data
    bpy.data.objects.remove(bpy.data.objects["jet_proto"])
    jet_mesh.materials.append(jm)
    jroot = empty("jets")
    jets = []
    for i in range(N_HOLES):
        # pinhole i centre angle in the can_mask convention: a01 = (atan2(y,x)+pi)/(2pi)
        a01 = (i + 0.5) / N_HOLES
        ang = a01 * 2 * math.pi - math.pi
        ob = bpy.data.objects.new(f"jet{i}", jet_mesh)
        link(ob)
        ob.visible_shadow = False
        set_parent(ob, jroot)
        ob["ang"] = ang
        jets.append(ob)
    mf = mat_flame("flame_match", strength=2.4, orange=0.7, tip=(1.0, 0.55, 0.12), core=(0.35, 0.4, 1.0))
    mflame = flame_mesh("flame_match")
    assign(mflame, mf)
    # lights
    lc = bpy.data.lights.new("flame_light", "POINT")
    lc.energy = 0.0
    lc.color = (0.5, 0.6, 1.0)
    lc.shadow_soft_size = 0.01
    lo = new_obj("flame_light", lc)
    return center, jroot, jets, mflame, lo


def place_jets(jets, stove_loc, rot_z, scale, length=1.0, spread=1.0, t=0.0):
    """Jets sit on the pinhole ring of the flipped inner half and point out and up."""
    for i, ob in enumerate(jets):
        ang = ob["ang"] + rot_z
        # flipped cup: local (x, y, z) -> (x, -y, -z) then offset to STOVE_TOP
        ang_w = -ob["ang"] + rot_z
        r = HOLE_R + 0.0006
        pos = Vector((stove_loc.x + r * math.cos(ang_w), stove_loc.y + r * math.sin(ang_w),
                      stove_loc.z + STOVE_TOP - HOLE_Z))
        ob.location = pos
        out = Vector((math.cos(ang_w), math.sin(ang_w), 0))
        dirv = (out * 0.85 * spread + Vector((0, 0, 1.0))).normalized()
        ob.rotation_euler = dirv.to_track_quat("Z", "Y").to_euler()
        fl = 1.0 + 0.10 * math.sin(t * 2.3 + i * 1.7) + 0.06 * math.sin(t * 5.1 + i)
        s = scale * fl
        ob.scale = (0.009 * s, 0.009 * s, 0.026 * s * length)


def build_stove_extras():
    """Fuel pool, vapour particles and the bowl shine used in the working animation."""
    fuel_prof = [(0.0, 0.0115), (0.0318, 0.0115), (0.0318, 0.0105), (0.0300, 0.0040), (0.0262, 0.0012),
                 (0.0236, 0.0030), (0.0200, 0.0065), (0.012, 0.0098), (0.0, 0.0108)]
    fuel = lathe("fuel", fuel_prof, 96)
    m, t, p = new_mat("fuel_mat")
    p.inputs["Base Color"].default_value = (0.30, 0.62, 1.0, 1)
    p.inputs["Roughness"].default_value = 0.05
    p.inputs["Transmission Weight"].default_value = 0.85
    p.inputs["IOR"].default_value = 1.36
    p.inputs["Emission Color"].default_value = (0.2, 0.55, 1.0, 1)
    t.link(t.value("glow", 0.6), p.inputs["Emission Strength"])
    assign(fuel, m)
    vap = mat_glow("vapour", (0.72, 0.88, 1.0), 6.0, 0.75)
    proto = bpy.data.meshes.new("vap")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bm.to_mesh(proto)
    bm.free()
    proto.materials.append(vap)
    vroot = empty("vapour")
    parts = []
    for i in range(90):
        ob = bpy.data.objects.new(f"vp{i}", proto)
        link(ob)
        ob.visible_shadow = False
        set_parent(ob, vroot)
        parts.append(ob)
    # bubbles in the fuel
    bub = bpy.data.meshes.new("bub")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bm.to_mesh(bub)
    bm.free()
    bub.materials.append(mat_glow("bubble", (0.9, 0.97, 1.0), 2.5, 0.5))
    broot = empty("bubbles")
    bubbles = []
    for i in range(36):
        ob = bpy.data.objects.new(f"bb{i}", bub)
        link(ob)
        set_parent(ob, broot)
        bubbles.append(ob)
    return fuel, vroot, parts, broot, bubbles


def build_pot_and_stand():
    cop, t, p = new_mat("copper")
    p.inputs["Base Color"].default_value = (0.93, 0.45, 0.26, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.17
    t.link(t.value("heat", 0.0), p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value = (1.0, 0.75, 0.2, 1)
    root = empty("pot")
    R, H = 0.075, 0.095
    prof = [(0.0, 0.0), (0.066, 0.0), (0.073, 0.003), (R, 0.010), (R, H), (R + 0.003, H + 0.002),
            (R + 0.0035, H + 0.005)]
    pot = lathe("pot_body", prof, 96)
    orient_outward(pot, 0.05)
    solidify(pot, 0.0012, 0)
    assign(pot, cop)
    set_parent(pot, root)
    lid_prof = [(R + 0.005, H + 0.004), (R + 0.002, H + 0.008), (0.06, H + 0.016), (0.03, H + 0.024),
                (0.010, H + 0.026), (0.010, H + 0.030), (0.016, H + 0.036), (0.016, H + 0.040),
                (0.008, H + 0.046), (0.0, H + 0.047)]
    lid = lathe("pot_lid", lid_prof, 96)
    orient_outward(lid, H + 0.012)
    solidify(lid, 0.001, 0)
    assign(lid, cop)
    set_parent(lid, root)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.014, minor_radius=0.0028, major_segments=32, minor_segments=10)
        h = bpy.context.active_object
        h.name = f"pot_handle{sx}"
        h.rotation_euler = (math.radians(90), 0, 0)
        h.scale = (1.0, 0.7, 1.0)
        h.location = (sx * (R + 0.008), 0, H - 0.014)
        smooth(h)
        assign(h, cop)
        set_parent(h, root)
    # wire stand: ring + three bent legs
    wire = principled("wire", (0.03, 0.03, 0.03), metal=0.6, rough=0.35)
    sroot = empty("stand")
    ring_z = 0.066
    bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.0022, major_segments=64, minor_segments=8)
    ring = bpy.context.active_object
    ring.name = "stand_ring"
    ring.location = (0, 0, ring_z)
    smooth(ring)
    assign(ring, wire)
    set_parent(ring, sroot)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        cu = bpy.data.curves.new(f"leg{i}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0022
        cu.bevel_resolution = 3
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        d = Vector((math.cos(a), math.sin(a), 0))
        pts = [d * 0.062 + Vector((0, 0, ring_z)), d * 0.095 + Vector((0, 0, ring_z - 0.018)),
               d * 0.118 + Vector((0, 0, 0.001))]
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        lg = new_obj(f"stand_leg{i}", cu)
        assign(lg, wire)
        set_parent(lg, sroot)
    # steam puffs: soft spheres that rise, grow and fade (alpha from the object colour)
    m = bpy.data.materials.new("steam")
    m.use_nodes = True
    t = NT(m)
    t.n.clear()
    out = t.node("ShaderNodeOutputMaterial")
    oi = t.node("ShaderNodeObjectInfo")
    lw = t.node("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.6
    tc = t.node("ShaderNodeTexCoord")
    nz = t.node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 4
    t.link(tc.outputs["Object"], nz.inputs["Vector"])
    soft = t.math("POWER", t.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.2)
    a_ = t.math("MULTIPLY", t.math("MULTIPLY", soft, oi.outputs["Alpha"]),
                t.math("ADD", 0.4, nz.outputs["Fac"]))
    em = t.node("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    em.inputs["Strength"].default_value = 1.1
    tr = t.node("ShaderNodeBsdfTransparent")
    mx = t.node("ShaderNodeMixShader")
    t.link(a_, mx.inputs[0])
    t.link(tr.outputs[0], mx.inputs[1])
    t.link(em.outputs[0], mx.inputs[2])
    t.link(mx.outputs[0], out.inputs["Surface"])
    pm = bpy.data.meshes.new("puff")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    bm.to_mesh(pm)
    bm.free()
    for pl in pm.polygons:
        pl.use_smooth = True
    pm.materials.append(m)
    steams = []
    sroot2 = empty("steam")
    for i in range(28):
        o = bpy.data.objects.new(f"steam{i}", pm)
        link(o)
        o.visible_shadow = False
        o.color = (1, 1, 1, 0)
        set_parent(o, sroot2)
        steams.append(o)
    return root, sroot, steams


def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat_aluminium("alu")
    build_sky()
    build_landscape()
    build_ground()
    build_grass()
    build_pines()
    build_tent()
    build_table()
    can1 = build_can("can1", CUT_A, (mat_can("can1_out"), mat_can("can1_in", inner=True)))
    can2 = build_can("can2", CUT_B, (mat_can("can2_out"), mat_can("can2_in", inner=True)))
    build_scissors()
    build_bottle()
    build_stream()
    build_match()
    build_flames()
    build_stove_extras()
    build_pot_and_stand()
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36
    cd.dof.use_dof = True
    cd.clip_start = 0.002
    cd.clip_end = 30000
    cam = new_obj("cam", cd)
    bpy.context.scene.camera = cam
    return can1, can2
