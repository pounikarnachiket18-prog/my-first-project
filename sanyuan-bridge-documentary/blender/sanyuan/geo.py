"""Low-level mesh helpers (bmesh, no bpy.ops: fast for thousands of objects)."""
import bpy
import bmesh
import math
from mathutils import Matrix, Vector


def collection(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def obj_from_bm(name, bm, mats, coll, loc=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    coll.objects.link(ob)
    return ob


def add_box(bm, center, size, mat_index=0, rot_z=0.0):
    """Axis-aligned (optionally z-rotated) box into an existing bmesh."""
    m = Matrix.Translation(Vector(center)) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((*size, 1))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    for v in r["verts"]:
        for f in v.link_faces:
            f.material_index = mat_index
    return r


def add_cyl(bm, center, radius, depth, segs=12, mat_index=0, axis="Z"):
    rot = {"Z": Matrix(), "X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(math.pi / 2, 4, "X")}[axis]
    m = Matrix.Translation(Vector(center)) @ rot
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=radius, radius2=radius, depth=depth, matrix=m)
    for v in r["verts"]:
        for f in v.link_faces:
            f.material_index = mat_index
    return r


def add_ico(bm, center, radius, subdiv=1, mat_index=0, scale=(1, 1, 1)):
    m = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*scale, 1))
    r = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius, matrix=m)
    for v in r["verts"]:
        for f in v.link_faces:
            f.material_index = mat_index
    return r


def box_obj(name, center, size, mat, coll, rot_z=0.0):
    bm = bmesh.new()
    add_box(bm, (0, 0, 0), size, 0, rot_z)
    return obj_from_bm(name, bm, [mat], coll, loc=center)


def strip(name, pts, width, mat, coll, thickness=0.0, uv_scale=1.0, v_offset=0.0):
    """Ribbon along a polyline ``pts`` [(x,y,z)...] with UVs in metres (u across, v along).

    The ribbon's left edge is at -width/2 relative to the travel direction.
    """
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rows = []
    vacc = v_offset
    for i, p in enumerate(pts):
        p = Vector(p)
        a = Vector(pts[max(i - 1, 0)])
        b = Vector(pts[min(i + 1, len(pts) - 1)])
        d = (b - a)
        d.z = 0
        d.normalize()
        n = Vector((-d.y, d.x, 0))
        if i > 0:
            vacc += (p - Vector(pts[i - 1])).length
        l = bm.verts.new(p + n * width / 2)
        r = bm.verts.new(p - n * width / 2)
        rows.append((l, r, vacc))
    for (l0, r0, v0), (l1, r1, v1) in zip(rows, rows[1:]):
        f = bm.faces.new((r0, r1, l1, l0))
        for loop in f.loops:
            vert = loop.vert
            u = 0.0 if vert in (r0, r1) else width
            vv = v0 if vert in (l0, r0) else v1
            loop[uvl].uv = (u * uv_scale, vv * uv_scale)
    if thickness:
        geom = bm.faces[:]
        ext = bmesh.ops.extrude_face_region(bm, geom=geom)
        verts = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=verts, vec=(0, 0, -thickness))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return obj_from_bm(name, bm, [mat], coll)


def link_copy(src, name, loc, rot_z=0.0, coll=None, scale=None, color=None):
    """Linked duplicate (shares mesh data), cheap instancing."""
    ob = src.copy()
    ob.name = name
    ob.location = loc
    ob.rotation_euler = (0, 0, rot_z)
    if scale:
        ob.scale = scale
    if color:
        ob.color = (*color, 1)
    (coll or src.users_collection[0]).objects.link(ob)
    return ob
