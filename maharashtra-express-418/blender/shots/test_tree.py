import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from lib import core, terrain, sky
out = sys.argv[sys.argv.index("--")+1]
core.reset(res=(540, 540), samples=32)
sky.gold(elev=25, rot=200)
g = core.prim("plane", "g", scale=(60, 60, 1), mat=terrain.ground_mat())
tc = terrain.tree_collection(); sc = terrain.tree_collection(n=3, seed=40, name="SHRUBS", shrub=True)
for i, ob in enumerate(list(tc.objects)[:3]):
    inst = bpy.data.objects.new(f"i{i}", ob.data); core.link(inst); inst.location = (i * 9 - 9, 0, 0)
    for m in ob.modifiers:
        mm = inst.modifiers.new(m.name, "NODES"); mm.node_group = m.node_group
for i, ob in enumerate(list(sc.objects)):
    inst = bpy.data.objects.new(f"s{i}", ob.data); core.link(inst); inst.location = (i * 4 - 4, -7, 0)
    for m in ob.modifiers:
        mm = inst.modifiers.new(m.name, "NODES"); mm.node_group = m.node_group
core.camera(loc=(0, -30, 5), target=(0, 0, 4.5), lens=35)
t0 = time.time(); core.render(out); print("RENDER_S", time.time() - t0)
