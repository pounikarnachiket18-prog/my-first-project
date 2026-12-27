"""Saves the jumbo of the volcano film, wheels down and engines off, as a library the airfield can place. usage: parked.py"""
import os, sys
TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, TOP + "/jwalamukhi_jet/blender")
from base import *
import jumbo
reset(); root, C, m, eng = jumbo.build(); jumbo.gear(C, m, root); root.location = (0, 0, -jumbo.GROUND)
for mt in bpy.data.materials:
    for n in mt.node_tree.nodes if mt.use_nodes else []:
        if n.name in ("CABIN", "DECK", "BURN"): n.outputs[0].default_value = 0.
bpy.context.view_layer.update(); D = [o for o in C.all_objects if o.type == 'MESH']; me = [o.matrix_world @ v.co for o in D for v in list(o.data.vertices)[::50]]; print("size", *[(round(min(p[i] for p in me), 2), round(max(p[i] for p in me), 2)) for i in range(3)])
C.name = "JUMBO_PARKED"; out = TOP + "/amazon_anaconda/assets/gen/jumbo.blend"; bpy.data.libraries.write(out, {C}, path_remap='ABSOLUTE', fake_user=True); print(os.path.getsize(out) // 1000000, "MB")
