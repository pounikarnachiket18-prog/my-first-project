"""Species check sheet: each fish side-on in neutral light, plus a three-quarter view."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from core import *; import fish
sc = reset()
for i, sp in enumerate(('seabass', 'cunner', 'scup', 'tuna', 'shark')):
    if '--paint' in sys.argv: fish.paint(sp)
    M = fish.mats(sp); s = .55/fish.SP[sp]['L']
    for k in (0, 1):
        o = bpy.data.objects.new(sp, fish.mesh(sp, .15+.4*k, 0, 1, M)); o.scale = (s,)*3; o.location = (k*.95-.5, 0, -i*.36); o.rotation_euler = (0, 0, 0 if k == 0 else -.9); sc.collection.objects.link(o)
w = bpy.data.worlds.new("w"); sc.world = w
if not w.node_tree: w.use_nodes = True
[n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0].inputs[0].default_value = (.12, .25, .27, 1)
l = bpy.data.lights.new("a", 'AREA'); l.energy = 60; l.size = 2; o = bpy.data.objects.new("a", l); o.location = (0, -2, 2.2); o.rotation_euler = (.75, 0, 0); sc.collection.objects.link(o)
camera((0, -4, -.5), (0, 0, -.54), 88); cycles(1300, 1000, 100, 24); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
