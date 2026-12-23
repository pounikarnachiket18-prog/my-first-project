import bpy,sys,math,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
import vehicles as VH
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;c=sc.collection
which=sys.argv[1];b=getattr(VH,which)(c);print(which,[tuple(round(x,2) for x in v) for v in (Vector([min((o.matrix_world@Vector(q))[i] for o in c.objects if o.type=='MESH' for q in o.bound_box) for i in range(3)]),Vector([max((o.matrix_world@Vector(q))[i] for o in c.objects if o.type=='MESH' for q in o.bound_box) for i in range(3)]))])
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.objects.link(cam);sc.camera=cam;cam.data.lens=60
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3;l.rotation_euler=(.8,.4,-.3);c.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=60)
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x=800;sc.render.resolution_y=560
D=float(sys.argv[2])
for i,a in enumerate((-35,215)):
    a=math.radians(a);cam.location=(D*math.cos(a),D*math.sin(a),D*.2);cam.rotation_euler=(Vector((0,0,D*.085))-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=os.path.abspath(f'renders/tmp/{which}_{i}.png');bpy.ops.render.render(write_still=True)
