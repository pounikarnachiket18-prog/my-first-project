"""usage: look.py out.png "px,py,pz,tx,ty,tz,fov" [--w --spp --pre --train x --kind diesel --cat]   look-development stills; several cameras may be given"""
import argparse, time, math, os
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('cams', nargs='+'); ap.add_argument('--w', type=int, default=360); ap.add_argument('--spp', type=int, default=4); ap.add_argument('--pre', action='store_true'); ap.add_argument('--train', type=float); ap.add_argument('--kind', default='diesel'); ap.add_argument('--cat', action='store_true'); ap.add_argument('--trees', type=int, default=90000); a = ap.parse_args()
from konkan import *; from studio import setup, aim
t = time.time(); W = Konkan(a.trees, a.pre, catenary=a.cat); co = setup(W.sc, a.w, a.spp)
if a.train is not None: from train import Train; Train(10, a.kind).at(a.train)
print('built', round(time.time() - t, 1), flush=True)
for i, c in enumerate(a.cams): v = [float(x) for x in c.split(',')]; t = time.time(); aim(co, v[:3], v[3:6], v[6]); W.sc.render.filepath = f'{a.out}_{i}.png'; bpy.ops.render.render(write_still=True); print(i, round(time.time() - t, 1), flush=True)
