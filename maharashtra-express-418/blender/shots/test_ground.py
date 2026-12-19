import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, numpy as np
from lib import core, terrain, sky
out = sys.argv[sys.argv.index("--")+1]
core.reset(res=(400, 400), samples=16)
sky._world((0.3,0.35,0.45),(0.5,0.5,0.5),1.0)
sky.sun("s", 3.0, 0, 50)
ob,_ = terrain.heightfield("terrain", (200,200), (101,101), lambda X,Y: terrain.fbm(X,Y,0.01,5)*30, mat=terrain.ground_mat())
me = ob.data; print("normal0", me.polygons[0].normal[:], "n_faces", len(me.polygons))
tc = terrain.tree_collection(n=1, seed=3, name="T1")
t = list(tc.objects)[0]; print("tree polys", len(t.data.polygons), [m.name for m in t.data.materials])
core.camera(loc=(0,-150,120), target=(0,0,10), lens=35)
core.render(out)
