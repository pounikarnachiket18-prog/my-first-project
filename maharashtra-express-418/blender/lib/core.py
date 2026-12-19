"""Core helpers: scene reset, render setup, mesh-from-numpy, node-material helpers.

Every shot script does:  from lib import core; core.reset(); ... core.render(path)
"""
import math
import os

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "assets")


# ----------------------------------------------------------------------------- scene
def reset(res=(1080, 1920), fps=30, samples=64, engine="CYCLES"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.film_transparent = False
    if engine == "CYCLES":
        cy = sc.cycles
        cy.device = "CPU"
        cy.samples = samples
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.02
        cy.use_denoising = True
        try:
            cy.denoiser = "OPENIMAGEDENOISE"
        except TypeError:
            pass
        cy.max_bounces = 6
        cy.diffuse_bounces = 3
        cy.glossy_bounces = 3
        cy.transmission_bounces = 6
        cy.transparent_max_bounces = 16
        cy.caustics_reflective = False
        cy.caustics_refractive = False
        cy.blur_glossy = 1.0
        sc.render.threads_mode = "AUTO"
    if engine == "BLENDER_EEVEE":
        ee = sc.eevee
        ee.taa_render_samples = samples
        ee.use_raytracing = True
        ee.ray_tracing_method = "SCREEN"
        ee.use_shadows = True
        ee.shadow_ray_count = 2
        ee.shadow_step_count = 8
        ee.use_volumetric_shadows = True
        ee.volumetric_tile_size = "4"
        ee.volumetric_samples = 96
        ee.volumetric_end = 700
        ee.volumetric_light_clamp = 0
        ee.use_fast_gi = True
    vs = sc.view_settings
    try:
        vs.view_transform = "AgX"
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        vs.view_transform = "Filmic"
    sc.world = bpy.data.worlds.new("World")
    sc.world.use_nodes = True
    return sc


def render(path, frame=None):
    sc = bpy.context.scene
    if frame is not None:
        sc.frame_set(frame)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_anim(dirpath, start, end, skip_existing=True):
    sc = bpy.context.scene
    os.makedirs(dirpath, exist_ok=True)
    for f in range(start, end + 1):
        out = os.path.join(dirpath, f"{f:04d}.png")
        if skip_existing and os.path.exists(out):
            continue
        sc.frame_set(f)
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)


# ----------------------------------------------------------------------------- objects
def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or bpy.context.scene.collection).children:
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def mesh_object(name, verts, faces, mat=None, coll=None, smooth=False):
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, dtype=np.float32)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    faces = [list(f) for f in faces]
    n_loops = sum(len(f) for f in faces)
    me.loops.add(n_loops)
    me.polygons.add(len(faces))
    loop_start = np.cumsum([0] + [len(f) for f in faces[:-1]]).astype(np.int32)
    loop_total = np.array([len(f) for f in faces], dtype=np.int32)
    me.polygons.foreach_set("loop_start", loop_start)
    me.loops.foreach_set("vertex_index", np.concatenate([np.asarray(f) for f in faces]).astype(np.int32))
    _ = loop_total
    me.update(calc_edges=True)
    me.validate()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    link(ob, coll)
    return ob


def mesh_grid_faces(rows, cols, offset=0, closed_cols=False):
    """Quad faces for a rows x cols vertex grid (row-major)."""
    faces = []
    cmax = cols if closed_cols else cols - 1
    for r in range(rows - 1):
        for c in range(cmax):
            c2 = (c + 1) % cols
            a = offset + r * cols + c
            b = offset + r * cols + c2
            d = offset + (r + 1) * cols + c
            e = offset + (r + 1) * cols + c2
            faces.append((a, b, e, d))
    return faces


def prim(kind, name, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), mat=None, coll=None, **kw):
    """Primitive without bpy.ops context trouble."""
    fn = {
        "cube": bpy.ops.mesh.primitive_cube_add,
        "cyl": bpy.ops.mesh.primitive_cylinder_add,
        "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
        "ico": bpy.ops.mesh.primitive_ico_sphere_add,
        "plane": bpy.ops.mesh.primitive_plane_add,
        "cone": bpy.ops.mesh.primitive_cone_add,
        "torus": bpy.ops.mesh.primitive_torus_add,
    }[kind]
    fn(location=loc, rotation=rot, **kw)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    if mat:
        ob.data.materials.append(mat)
    if coll:
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return ob


def bevel(ob, width=0.02, segments=2, angle=40):
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = True
    ob.data.shade_smooth()
    return m


def apply_transform(ob):
    me = ob.data
    mw = ob.matrix_basis.copy()
    me.transform(mw)
    ob.matrix_basis.identity()


def join(obs, name):
    """Join objects (meshes) into the first one, keep modifiers applied."""
    dg = bpy.context.evaluated_depsgraph_get()
    verts_all, faces_all, mats_all, face_mat = [], [], [], []
    off = 0
    for ob in obs:
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        me.transform(ob.matrix_world)
        v = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", v)
        verts_all.append(v.reshape(-1, 3))
        mat_map = []
        for m in ob.data.materials:
            if m not in mats_all:
                mats_all.append(m)
            mat_map.append(mats_all.index(m))
        for p in me.polygons:
            faces_all.append([off + i for i in p.vertices])
            face_mat.append(mat_map[p.material_index] if mat_map else 0)
        off += len(me.vertices)
        ev.to_mesh_clear()
    for ob in obs:
        bpy.data.objects.remove(ob, do_unlink=True)
    new = mesh_object(name, np.vstack(verts_all), faces_all)
    for m in mats_all:
        new.data.materials.append(m)
    new.data.polygons.foreach_set("material_index", np.array(face_mat, dtype=np.int32))
    new.data.shade_smooth()
    return new


# ----------------------------------------------------------------------------- materials
class N:
    """Tiny node-tree builder."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.nodes = self.nt.nodes
        self.links = self.nt.links

    def add(self, typ, **props):
        n = self.nodes.new(typ)
        for k, v in props.items():
            if k.startswith("in_"):
                key = k[3:].replace("_", " ")
                n.inputs[key].default_value = v
            else:
                setattr(n, k, v)
        return n

    def link(self, a, b):
        self.links.new(a, b)


def new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, N(m)


def bsdf_of(mat):
    return mat.node_tree.nodes["Principled BSDF"]


def simple(name, color, rough=0.5, metal=0.0, spec=0.5, emit=None, emit_strength=0.0, alpha=1.0, coat=0.0):
    m, n = new_mat(name)
    if n is None:
        return m
    b = bsdf_of(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def emission(name, color, strength):
    m, n = new_mat(name)
    if n is None:
        return m
    nt = m.node_tree
    nt.nodes.remove(bsdf_of(m))
    e = n.add("ShaderNodeEmission", in_Color=(*color, 1), in_Strength=strength)
    n.link(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def grime_layer(n, b, base_rgb, grime_rgb, scale=3.0, amount=0.45, zmin=0.0, zmax=4.0, rough=(0.35, 0.8)):
    """Base colour with noise + height-gradient grime (dirt collects low down)."""
    tc = n.add("ShaderNodeTexCoord")
    sep = n.add("ShaderNodeSeparateXYZ")
    n.link(tc.outputs["Object"], sep.inputs[0])
    mr = n.add("ShaderNodeMapRange", in_From_Min=zmin, in_From_Max=zmax, in_To_Min=1.0, in_To_Max=0.0)
    n.link(sep.outputs["Z"], mr.inputs["Value"])
    noise = n.add("ShaderNodeTexNoise", in_Scale=scale, in_Detail=8.0, in_Roughness=0.62)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    streak = n.add("ShaderNodeTexNoise", in_Scale=1.0, in_Detail=4.0)
    mp = n.add("ShaderNodeMapping", in_Scale=(40.0, 40.0, 1.2))
    n.link(tc.outputs["Object"], mp.inputs["Vector"])
    n.link(mp.outputs[0], streak.inputs["Vector"])
    mul = n.add("ShaderNodeMath", operation="MULTIPLY")
    n.link(mr.outputs[0], mul.inputs[0])
    n.link(noise.outputs["Fac"], mul.inputs[1])
    add = n.add("ShaderNodeMath", operation="ADD")
    n.link(mul.outputs[0], add.inputs[0])
    sm = n.add("ShaderNodeMath", operation="MULTIPLY", in_Value=0.25)
    n.link(streak.outputs["Fac"], sm.inputs[0])
    sm.inputs[1].default_value = 0.35
    n.link(sm.outputs[0], add.inputs[1])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.35 + (1 - amount) * 0.6
    n.link(add.outputs[0], ramp.inputs["Fac"])
    mix = n.add("ShaderNodeMix", data_type="RGBA")
    mix.inputs["A"].default_value = (*base_rgb, 1)
    mix.inputs["B"].default_value = (*grime_rgb, 1)
    n.link(ramp.outputs["Color"], mix.inputs["Factor"])
    n.link(mix.outputs["Result"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=rough[0], in_To_Max=rough[1])
    n.link(ramp.outputs["Color"], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    return mix, ramp


def image_mat(name, path, rough=0.5, emit=0.0, alpha=True, metal=0.0):
    m, n = new_mat(name)
    if n is None:
        return m
    b = bsdf_of(m)
    img = bpy.data.images.load(path, check_existing=True)
    t = n.add("ShaderNodeTexImage", image=img, interpolation="Cubic")
    n.link(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        n.link(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit:
        n.link(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


# ----------------------------------------------------------------------------- camera
def camera(name="Cam", loc=(0, -10, 2), target=(0, 0, 1), lens=35, fstop=None, focus=None, sensor=36):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.clip_start = 0.05
    cd.clip_end = 20000
    ob = bpy.data.objects.new(name, cd)
    link(ob)
    ob.location = loc
    look_at(ob, target)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus or (np.linalg.norm(np.subtract(target, loc)))
    bpy.context.scene.camera = ob
    return ob


def look_at(ob, target):
    from mathutils import Vector

    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def motion_blur(on=True, shutter=0.5):
    sc = bpy.context.scene
    sc.render.use_motion_blur = on
    sc.render.motion_blur_shutter = shutter


def ground_z(x, y, top=3000.0, obj="terrain"):
    """Height of the terrain object's surface at (x, y)."""
    from mathutils import Vector

    ob = bpy.data.objects.get(obj)
    if ob is None:
        return 0.0
    mi = ob.matrix_world.inverted()
    o = mi @ Vector((x, y, top))
    d = (mi.to_3x3() @ Vector((0, 0, -1))).normalized()
    hit, loc, *_ = ob.ray_cast(o, d)
    return (ob.matrix_world @ loc).z if hit else 0.0


def line_of_sight(a, b):
    """True if nothing blocks the segment a->b (ignores fog boxes)."""
    from mathutils import Vector

    dg = bpy.context.evaluated_depsgraph_get()
    a, b = Vector(a), Vector(b)
    d = b - a
    dist = d.length
    d.normalize()
    origin = a
    travelled = 0.0
    while travelled < dist:
        hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, origin, d, distance=dist - travelled)
        if not hit:
            return True, None
        if ob.name.startswith("fog"):
            step = (loc - origin).length + 0.05
            origin = loc + d * 0.05
            travelled += step
            continue
        return False, ob.name
    return True, None
