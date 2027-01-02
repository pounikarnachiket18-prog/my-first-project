"""build.py NAME ... : characters (RIYA MUMMY CHOR SAAYA GUARD) or sets (bedroom mother corridor gate)"""
import base, sys, bpy
for w in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if w.isupper():
        import bmesh, cast2; from lib import characters as ch
        ch.build(cast2.people.CAST[w])
        for o in [o for o in bpy.data.objects if o.name.endswith("_shoes")]: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world@v.co).z > .125], context='VERTS'); bm.to_mesh(o.data); bm.free()
        n = "chr_"+w
    else: import rooms, thana; (getattr(rooms, w, None) or getattr(thana, w))(); n = w
    bpy.ops.wm.save_as_mainfile(filepath=f"{base.B}/{n}.blend", compress=False); print("SAVED", n, flush=True)
