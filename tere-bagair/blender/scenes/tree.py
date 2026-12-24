import sys,os,bpy; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.world import *
bpy.ops.wm.read_factory_settings(use_empty=True); O=model("jacaranda_tree"); x=0
for o in O:
    print(o.name,len(o.data.polygons),[m.name for m in o.data.materials],[m.type for m in o.modifiers])
    if o.name in("jacaranda_tree_LOD0","jacaranda_tree_trunk_LOD0","jacaranda_tree_geometry_nodes"): link(o); o.location=(x,0,0); x+=26
sky("citrus_orchard_puresky",1.); sun((50,0,20),4); s=bpy.context.scene; c=bpy.data.cameras.new("c"); co=link(bpy.data.objects.new("c",c)); s.camera=co; co.location=(26,-70,9); co.rotation_euler=(math.pi/2,0,0); c.lens=30; s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=1000,400; s.render.filepath=ROOT+"/tmp/tree.png"; bpy.ops.render.render(write_still=True)
