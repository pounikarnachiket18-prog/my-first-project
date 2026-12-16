import sys, time, math; sys.path.insert(0, '.')
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import world as W, road as R
from common import coll
t=time.time()
sc=bpy.context.scene
env=coll('ENV'); protos=coll('PROTOS')
W.build_sky(); W.build_sun(env)
W.build_terrain(env); W.build_road(env)
n=W.build_vegetation(env, protos)
W.build_plateaus(env)
vl=bpy.context.view_layer
vl.layer_collection.children['PROTOS'].exclude=True
print('built', time.time()-t, 'trees', n)
W.setup_render(sc, samples=6)
cam=bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); env.objects.link(cam); sc.camera=cam
import numpy as np
def look(loc, tgt, lens=24):
    cam.location=loc; d=np.array(tgt)-np.array(loc)
    from mathutils import Vector
    cam.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; cam.data.clip_end=9000
for name,loc,tgt,lens in [('road',(0,-420,1.4),(0,-300,4),24),('aerial',(60,-140,120),(90,90,20),20)]:
    look(loc,tgt,lens); sc.render.filepath=f'/tmp/claude-0/s/487507000360/scratchpad/env_{name}.jpg'
    t=time.time(); bpy.ops.render.render(write_still=True); print(name,'render',time.time()-t)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/487507000360/scratchpad/envtest.blend')
