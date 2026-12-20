"""Background crowds from real MakeHuman people.

A few varied adults are built with the film rig, posed, then frozen into single decimated static meshes
(one per variant). Crowd members are linked duplicates of those meshes: realistic silhouettes, clothes and
faces at crowd distance for a few thousand triangles each.
"""
import random, math
import bpy, bmesh
from mathutils import Vector, Matrix
from . import anim, materials as M

_LIB = {}

def _freeze(ch, name, ratio):
    """Join a posed character's visible meshes into one static mesh in the character's local space."""
    dg = bpy.context.evaluated_depsgraph_get()
    inv = ch.arm.matrix_world.inverted()
    bm = bmesh.new(); mats = []
    for o in ch.objects():
        if o.type != 'MESH' or o.hide_render or "_lash" in o.name.lower(): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(inv @ o.matrix_world)
        if me.uv_layers: me.uv_layers[0].name = "UVMap"
        off = len(mats); mats += [m for m in me.materials] or [None]
        n0 = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index += off
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free()
    for m in mats: out.materials.append(m)
    tmp = bpy.data.objects.new(name + "_tmp", out); bpy.context.scene.collection.objects.link(tmp)
    d = tmp.modifiers.new("dec", 'DECIMATE'); d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get()
    fin = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg)); fin.name = name
    bpy.data.objects.remove(tmp); bpy.data.meshes.remove(out)
    for p in fin.polygons: p.use_smooth = True
    return fin

def _hardhat(ch, color):
    rx, ry, rz = ch.head_r; hc = ch.head_center
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.05], context='VERTS')
    bmesh.ops.create_circle(bm, cap_ends=True, segments=20, radius=1.12, matrix=Matrix.Translation((0, -0.12, -0.02)))
    me = bpy.data.meshes.new(ch.name + "_hat"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(me.name, me); ch.col.objects.link(o)
    me.materials.append(M.plain(color, rough=0.35, coat=0.3, name=f"HardHat{color}"))
    ch._attach(o, "head", Matrix.Translation(hc + Vector((0, 0.0, 0.35 * rz))) @ Matrix.Diagonal((rx * 1.25, ry * 1.2, rz * 0.85, 1)))

def library(n=8, seed=1, helmets=False, colors=None, ratio=0.2):
    """List of n static person meshes (cached per argument set)."""
    from . import mhuman
    key = (n, seed, helmets, tuple(colors) if colors else None, ratio)
    if key in _LIB: return _LIB[key]
    r = random.Random(seed * 101 + 7)
    pal = colors or [(0.02, 0.2, 0.55), (0.75, 0.55, 0.05), (0.8, 0.25, 0.05), (0.1, 0.35, 0.12), (0.5, 0.05, 0.06),
                     (0.04, 0.04, 0.05), (0.55, 0.55, 0.52), (0.05, 0.12, 0.3), (0.35, 0.28, 0.18)]
    out = []
    for i in range(n):
        col = r.choice(pal)
        spec = dict(id=f"CR{i}", kind="adult", height=r.uniform(1.55, 1.8), build=r.uniform(0.9, 1.15),
                    skin=r.choice(["s1", "s2", "s3", "s4", "s5", "s6"] + (["pale"] if helmets else [])),
                    hair=r.choice(["crop", "side", "buzz", "crop"]), hair_color="black",
                    face=tuple(r.uniform(0.94, 1.06) for _ in range(10)),
                    outfit=dict(top=col, legs=r.choice([(0.05, 0.05, 0.06), (0.1, 0.12, 0.18), (0.2, 0.17, 0.12)])), coat=col)
        outfit = "raincoat" if r.random() < 0.55 else "adult"
        ch = mhuman.MHCharacter(spec, name=f"CR{seed}_{i}", lod=0, outfit=outfit, dirt=r.uniform(0.0, 0.4))
        pose = anim.merge(anim.STAND, {"head": (r.uniform(-12, 6), r.uniform(-20, 20), 0), "spine": (r.uniform(0, 8), 0, 0),
                                       "upperarm.L": (r.uniform(-5, 25), 0, r.uniform(-8, 0)), "upperarm.R": (r.uniform(-5, 25), 0, r.uniform(0, 8)),
                                       "forearm.L": (r.uniform(10, 70), 0, 0), "forearm.R": (r.uniform(10, 70), 0, 0)})
        anim.hold(ch, 0, 0.2, pose)
        if helmets and r.random() < 0.75: _hardhat(ch, r.choice([(0.9, 0.72, 0.04), (0.92, 0.92, 0.9), (0.85, 0.3, 0.04)]))
        bpy.context.scene.frame_set(1)
        out.append(_freeze(ch, f"CrowdPerson_{seed}_{i}", ratio))
        for o in list(ch.objects()): bpy.data.objects.remove(o)
    _LIB[key] = out
    return out
