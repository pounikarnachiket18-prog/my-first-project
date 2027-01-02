import sys,os,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import argparse; ap=argparse.ArgumentParser(); ap.add_argument('shot');ap.add_argument('--frames',default='all');ap.add_argument('--pct',type=int,default=67);ap.add_argument('--spp',type=int,default=12);ap.add_argument('--out');ap.add_argument('--tracks',action='store_true');ap.add_argument('--threads',type=int,default=0);ap.add_argument('--blur',type=int,default=1)
A=ap.parse_args()
import shots; from lib import *
n=shots.FULL.get(A.shot,dict(shots.SHOTS)[A.shot]); nf=n+shots.TAIL; sc=reset(); t=time.time(); getattr(shots,A.shot)(sc,nf); print('build',round(time.time()-t,1),flush=True)
sc.render.resolution_percentage=A.pct; sc.cycles.samples=A.spp; sc.render.use_motion_blur=bool(A.blur)
if A.threads: sc.render.threads_mode='FIXED'; sc.render.threads=A.threads
out=A.out or f'{ROOT}/render/{A.shot}'; os.makedirs(out,exist_ok=True)
if shots.TRACK:
    from bpy_extras.object_utils import world_to_camera_view as w2c; from mathutils import Vector; D={k:[] for k in shots.TRACK}
    for f in range(1,nf+1):
        sc.frame_set(f)
        for k,p in shots.TRACK.items(): q=w2c(sc,sc.camera,Vector(p)); D[k].append([round(q.x,5),round(1-q.y,5)])
    json.dump(D,open(f'{ROOT}/data/track_{A.shot}.json','w'))
F=range(1,nf+1) if A.frames=='all' else [max(1,round(float(x)*(nf-1))+1) if '.' in x else int(x) for x in A.frames.split(',')]
for f in F:
    p=f'{out}/{f:04d}.png'
    if os.path.exists(p) and A.frames=='all' and os.path.getsize(p)>1000: continue
    t=time.time(); sc.frame_set(f); sc.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print(A.shot,f,round(time.time()-t,1),flush=True)
