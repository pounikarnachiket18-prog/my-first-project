import bpy, sys, time
t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath="/home/user/my-first-project/samruddhi_mahamarg/assets/car_src/Mustang 13.04.2021 Compressed.obj")
print("import s", time.time()-t)
for o in sorted(bpy.context.scene.objects, key=lambda o:o.name):
    d=o.dimensions; me=o.data
    mats=[m.name for m in me.materials if m] if me else []
    bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
    print(f"{o.name:45s} faces={len(me.polygons):7d} min=({mn[0]:.2f},{mn[1]:.2f},{mn[2]:.2f}) max=({mx[0]:.2f},{mx[1]:.2f},{mx[2]:.2f}) mats={mats}")
bpy.ops.wm.save_as_mainfile(filepath="/home/user/my-first-project/samruddhi_mahamarg/blender/car_raw.blend")
