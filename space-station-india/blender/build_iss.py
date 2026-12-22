"""NASA IGOAL ISS (public NASA-3D-Resources) -> metres, 2K-capped textures, one .blend library."""
import bpy, os
from mathutils import Matrix, Vector
D="/home/user/data/iss/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=D+"D.glb")
S=109.0/10.1
root=bpy.data.objects.new("ISS_ROOT",None); bpy.context.scene.collection.objects.link(root)
for o in list(bpy.data.objects):
    if o.parent is None and o is not root: o.parent=root
root.scale=(S,)*3
for i in bpy.data.images:
    w,h=i.size
    if max(w,h)>2048: i.scale(w*2048//max(w,h),h*2048//max(w,h))
    i.pack()
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=="MESH":
        b=[o.matrix_world@Vector(c) for c in o.bound_box]; c=sum(b,Vector())/8
        r=max((x-c).length for x in b)
        print("P|%s|%.1f %.1f %.1f|%.1f|%d|%s"%(o.name,*c,r,len(o.data.polygons),o.parent.name if o.parent else ""))
bpy.ops.wm.save_as_mainfile(filepath=D+"iss.blend",compress=False)
