import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *; import truck
ph,out=sys.argv[1:3]; T=truck.build(); sc=bpy.context.scene
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(ph+'/hdri/kloofendal_overcast_puresky.hdr'); w.node_tree.links.new(e.outputs[0],w.node_tree.nodes['Background'].inputs[0])
box('g',(0,0,-.05),(60,60,.1),plain('gr',(.15,.14,.13)),b=0)
s=bpy.data.lights.new('s','SUN'); s.energy=3; s.angle=.03; so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(.9,0,.9)
cam=bpy.data.cameras.new('c'); cam.lens=45; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=800; sc.render.resolution_y=600; sc.view_settings.view_transform='AgX'
for n,p in dict(a=(10.5,-5,2.6),b=(10.5,.8,1.8),c=(-7.5,-4.5,2.4),d=(1.8,-10,2)).items():
    co.location=p; co.rotation_euler=(Vector((1.9,0,1.5))-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}/t_{n}.png'; bpy.ops.render.render(write_still=True)
print('polys',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
