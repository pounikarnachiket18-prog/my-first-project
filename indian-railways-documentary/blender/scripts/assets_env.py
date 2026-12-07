"""Indian countryside: ground, fields, scattered trees/shrubs, dry grass tufts."""
import math
import random
import bpy
import bmesh
from mathutils import Vector
from lib_core import M, mesh_obj, link, noisy, principled, _nodes


def ground(size=2000, z=-0.75, coll=None, name="ground", fields=False):
    """Large ground plane with a dusty-soil / dry-grass mix (Object coords)."""
    v = [(-size, -size, z), (size, -size, z), (size, size, z), (-size, size, z)]
    g = mesh_obj(name, v, [(0, 1, 2, 3)], coll=coll)
    m = bpy.data.materials.new(name + "_mat")
    m.use_nodes = True
    nt, ln = _nodes(m)
    b = nt["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = nt.new("ShaderNodeTexCoord")
    big = nt.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.012 if fields else 0.05
    big.inputs["Detail"].default_value = 4
    ln.new(tc.outputs["Object"], big.inputs["Vector"])
    small = nt.new("ShaderNodeTexNoise")
    small.inputs["Scale"].default_value = 1.5
    small.inputs["Detail"].default_value = 8
    ln.new(tc.outputs["Object"], small.inputs["Vector"])
    ramp = nt.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.42, (0.26, 0.2, 0.13, 1)     # dusty soil
    cr.elements[1].position, cr.elements[1].color = 0.75, (0.08, 0.13, 0.03, 1)    # green
    e = cr.elements.new(0.5)
    e.color = (0.25, 0.23, 0.11, 1)                                                  # dry grass
    mix = nt.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.35
    ln.new(small.outputs["Fac"], mix.inputs[0])
    ln.new(big.outputs["Fac"], mix.inputs[2])
    ln.new(mix.outputs[0], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if fields:
        # patchwork of crop fields: voronoi cells tint
        vor = nt.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 0.02
        ln.new(tc.outputs["Object"], vor.inputs["Vector"])
        r2 = nt.new("ShaderNodeValToRGB")
        r2.color_ramp.interpolation = "CONSTANT"
        r2.color_ramp.elements[0].color = (0.03, 0.10, 0.015, 1)
        r2.color_ramp.elements[1].color = (0.24, 0.2, 0.09, 1)
        for pos, col in ((0.25, (0.12, 0.22, 0.03, 1)), (0.5, (0.06, 0.16, 0.02, 1)), (0.75, (0.18, 0.24, 0.05, 1))):
            e2 = r2.color_ramp.elements.new(pos)
            e2.color = col
        ln.new(vor.outputs["Color"], r2.inputs["Fac"])
        mx = nt.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = 0.8
        ln.new(ramp.outputs["Color"], mx.inputs[6])
        ln.new(r2.outputs["Color"], mx.inputs[7])
        ln.new(mx.outputs[2], b.inputs["Base Color"])
    bp = nt.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    ln.new(small.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    g.data.materials.append(m)
    return g


def _blob(name, r, seed, subdiv=2, squash=0.8):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    for v in bm.verts:
        n = v.co.normalized()
        v.co *= 1 + rnd.uniform(-0.18, 0.18)
        v.co.z *= squash
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    for p in me.polygons:
        p.use_smooth = True
    return o


def tree_proto(name, seed, coll, h=7.0, kind="round"):
    """Neem/babool-like tree: trunk + a few foliage blobs."""
    rnd = random.Random(seed)
    parts = []
    tr = bpy.data.meshes.new(name + "_trunk")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.22, radius2=0.12, depth=h * 0.6)
    bm.to_mesh(tr)
    bm.free()
    t = bpy.data.objects.new(name + "_trunk", tr)
    t.location = (0, 0, h * 0.3)
    tr.materials.append(M.bark)
    coll.objects.link(t)
    parts.append(t)
    nb = 5 if kind == "round" else 3
    for i in range(nb):
        r = h * rnd.uniform(0.18, 0.28)
        b = _blob(f"{name}_f{i}", r, seed * 10 + i, 2, 0.7 if kind == "round" else 0.45)
        b.location = (rnd.uniform(-h * .2, h * .2), rnd.uniform(-h * .2, h * .2), h * rnd.uniform(0.62, 0.9))
        b.data.materials.append(M.leaf)
        coll.objects.link(b)
        parts.append(b)
    ctx = {"active_object": parts[0], "selected_editable_objects": parts, "selected_objects": parts}
    with bpy.context.temp_override(**ctx):
        bpy.ops.object.join()
    parts[0].name = name
    return parts[0]


_PROTOS = None


def protos():
    global _PROTOS
    if _PROTOS:
        return _PROTOS
    pc = bpy.data.collections.new("tree_protos")
    bpy.context.scene.collection.children.link(pc)
    objs = []
    for i in range(6):
        objs.append(tree_proto(f"tree{i}", i + 1, pc, h=random.Random(i).uniform(5, 10),
                               kind="round" if i % 3 else "flat"))
    shrubs = []
    for i in range(4):
        b = _blob(f"shrub{i}", 0.6, 100 + i, 2, 0.6)
        b.data.materials.append(M.leaf)
        b.location.z = 0.25
        pc.objects.link(b)
        shrubs.append(b)
    bpy.context.view_layer.layer_collection.children["tree_protos"].exclude = True
    _PROTOS = (objs, shrubs)
    return _PROTOS


def scatter(points, kind="tree", coll=None, seed=0, z=-0.75, scale=(0.8, 1.3)):
    """Place linked duplicates of prototype trees/shrubs at XY points."""
    trees, shrubs = protos()
    src = trees if kind == "tree" else shrubs
    rnd = random.Random(seed)
    out = []
    for i, (x, y) in enumerate(points):
        p = src[rnd.randrange(len(src))]
        o = bpy.data.objects.new(f"{kind}_{i}", p.data)
        o.location = (x, y, z)
        s = rnd.uniform(*scale)
        o.scale = (s, s, s)
        o.rotation_euler.z = rnd.uniform(0, 6.28)
        link(o, coll)
        out.append(o)
    return out


def random_points(n, xr, yr, seed=0, avoid=None):
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        x, y = rnd.uniform(*xr), rnd.uniform(*yr)
        if avoid and avoid(x, y):
            continue
        pts.append((x, y))
    return pts
