import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, materials as M
import bpy
sc = core.reset()
core.set_world_color((0.35, 0.37, 0.4), 0.6)
ids = sys.argv[sys.argv.index("--")+1].split(",") if "--" in sys.argv else ["B05","B08","EK"]
cs = human.cast(ids)
for i,(k,c) in enumerate(cs.items()):
    c.place((i*0.9 - (len(cs)-1)*0.45, 0, 0), 0)
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(M.plain((0.3,0.3,0.3),0.8,name="Floor"))
core.light("AREA",(2.5,-2.5,2.5),500,size=1.2,target=(0,0,1.2))
core.light('AREA',(-3,-1,2),150,color=(0.8,0.9,1),size=3,target=(0,0,1))
core.light('AREA',(0,3,3),300,size=2,target=(0,0,1.2))
cam = core.camera((0,-4.2,1.0), look_at=(0,0,0.85), lens=45)
sc.render.filepath = os.path.join(core.RENDERS,"_preview","chars_front.jpg"); bpy.ops.render.render(write_still=True)
# face close-up of first
c0 = list(cs.values())[0]; hc = c0.arm.matrix_world @ c0.head_center
cam.location = (hc.x+0.0, hc.y-0.75, hc.z+0.02); core.aim(cam, hc); cam.data.lens=85
sc.render.filepath = os.path.join(core.RENDERS,"_preview","chars_face.jpg"); bpy.ops.render.render(write_still=True)
cam.location = (hc.x+0.5, hc.y+0.55, hc.z+0.05); core.aim(cam, hc)
sc.render.filepath = os.path.join(core.RENDERS,"_preview","chars_back.jpg"); bpy.ops.render.render(write_still=True)
