import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import core as C, look, vehicles as VH, world as Wd
C.reset(); VH.clear_instances()
sc = look.render_settings(samples=int(sys.argv[-2]))
Wd.build("full", trucks=50)
cam = C.camera("Cam", 30)
C.cam_key(cam, 1, (55, -60, 70), (55, 55, 0), lens=28)
C.cam_key(cam, 6, (57, -60, 70), (57, 55, 0), lens=28)
look.compositor()
v=os.environ.get('VARIANT','')
e=sc.eevee
if 'shadow' in v: e.shadow_resolution_scale=0.5
if 'gi' in v:
    try: e.fast_gi_resolution='4'; e.fast_gi_step_count=4; e.horizon_quality=0.0
    except Exception as ex: print(ex)
if 'noshadowsoft' in v:
    for l in bpy.data.lights: l.shadow_soft_size=0.0 if hasattr(l,'shadow_soft_size') else 0
print('eevee props', [p for p in dir(e) if 'gi' in p or 'horizon' in p or 'shadow' in p][:30])
sc.frame_start=1; sc.frame_end=6
sc.render.filepath = sys.argv[-1]
t=time.time(); bpy.ops.render.render(animation=True); print("anim6", time.time()-t)
