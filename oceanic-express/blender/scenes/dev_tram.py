"""Look-dev turntable frames for the tram (fast check, not a deliverable)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from core import *; import tram, time
sc = reset(); T = time.time(); col, root, M, B = tram.build(lit=.3); print("build", time.time()-T, sum(len(o.data.polygons) for o in col.objects if o.type == 'MESH'))
w = bpy.data.worlds.new("w"); sc.world = w
if not w.node_tree: w.use_nodes = True
t = NT(w.node_tree); bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]; t.set(bg.inputs[0], t.n('ShaderNodeTexEnvironment', image=bpy.data.images.load(PH+"/belfast_sunset_puresky.hdr")))
g = MB(); g.box((0, 0, -.06), (80, 80, .1), simple("g", (.12, .12, .12), .8)); g.obj("g")
cams = {"q": ((11, -9, 2.6), (1.5, 0, 1.75), 38), "s": ((0, -13, 2), (0, 0, 1.9), 40), "d": ((3.2, -3.6, 1.7), (4.6, -1, 1.5), 28)}
for k, (a, b, l) in cams.items():
    camera(a, b, l); cycles(960, 640, 100, 24); sc.render.filepath = sys.argv[-1] + f"/tram_{k}.png"; T = time.time(); bpy.ops.render.render(write_still=True); print(k, time.time()-T)
