import sys,re
src=open(sys.argv[1]).read()
src=src.replace("t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER_SECONDS',round(time.time()-t,1))",
"""sc.frame_start=1; sc.frame_end=6
cam=sc.camera; cam.keyframe_insert('location',frame=1); cam.location.y=-6; cam.keyframe_insert('location',frame=6)
sc.render.filepath='/home/user/my-first-project/thailand-cave-rescue/blender/bench/seq_'
t=time.time(); bpy.ops.render.render(animation=True); print('ANIM6_SECONDS',round(time.time()-t,1))""")
open(sys.argv[2],'w').write(src)
