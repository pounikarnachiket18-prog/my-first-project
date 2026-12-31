"""build.py NAME ... : a character (RIDER LADKI AADMI OFFICER) or a set (shop room), cached in assets/build"""
import base, sys, bpy
for w in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if w.isupper():
        import bmesh, people; from lib import characters as ch
        ch.build(people.CAST[w])
        for o in [o for o in bpy.data.objects if o.name.endswith("_shoes")]: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world@v.co).z > .125], context='VERTS'); bm.to_mesh(o.data); bm.free()
        w = "chr_"+w
    else: import places; getattr(places, w)()
    bpy.ops.wm.save_as_mainfile(filepath=f"{base.B}/{w}.blend", compress=False); print("SAVED", w, flush=True)
