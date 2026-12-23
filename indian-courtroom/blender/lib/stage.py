"""Builds each set with its cast once and caches it as a .blend"""
import bpy, os, sys, time
from . import cast, characters as ch, sets as S
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "build")); os.makedirs(B, exist_ok=True)
IMG = lambda k: os.path.join(B, f"scr_{k}.png")
def build(which):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if which.startswith("chr_"):
        import bmesh
        ch.build(getattr(cast, which[4:]))
        for o in [o for o in bpy.data.objects if o.name.endswith("_shoes")]:  # drop the sock tops hidden by the trouser hem
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world@v.co).z > .125], context='VERTS'); bm.to_mesh(o.data); bm.free()
    else: getattr(S, which)(IMG)
    bpy.ops.wm.save_as_mainfile(filepath=f"{B}/{which}.blend", compress=False); print("SAVED", which)
if __name__ == "__main__": build(sys.argv[1])
