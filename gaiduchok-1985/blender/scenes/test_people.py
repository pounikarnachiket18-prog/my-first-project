import bpy,sys,math,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
import people as P
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;c=sc.collection
g=(9,9,9.3)
S=[dict(kind='coat',top='dgrey',hat='fedora',hatc='grey',old=.8,hairt=g,bag=('R','case','dbrown')),dict(kind='babushka',top='burg',hat='scarf',hatc='blue',old=.9,weight=.6,bag=('L','shop','brown')),
dict(kind='woman',top='beige',hat='beret',hatc='burg',hair='bob01',old=.2,bag=('R','shop','black')),dict(kind='suit',top='brown',hat='cap',hatc='dgrey',bottom='dgrey',old=.4,weight=.3),
dict(kind='girl',weight=-.5,top='brown',hair='short03',scale=1.),dict(kind='boy',weight=-.5,top='navy',bottom='navy',hair='short01'),dict(kind='man',top='olive',bottom='brown',old=.3,hair='short04',check='brown')]
for i,s in enumerate(S):
    p=P.person(c,f'p{i}',**s);p.arm.location.x=i*.9
    p.walk(i*.17+.05,hold=s.get('bag',[None])[0]) if i%2==0 else p.stand()
    p.arm.rotation_euler.z=math.radians(25)
import mathutils
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.objects.link(cam);sc.camera=cam;cam.data.lens=60;cam.location=(2.7,-9.5,1.2);cam.rotation_euler=(math.radians(88.5),0,0)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));l.data.energy=3;l.rotation_euler=(.8,.4,-.3);c.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=40)
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.resolution_x=1500;sc.render.resolution_y=640;sc.render.filepath=os.path.abspath('renders/tmp/people.png');bpy.ops.render.render(write_still=True)

cam.location=(-.55,-2.2,1.62);cam.data.lens=85;cam.rotation_euler=((mathutils.Vector((.02,0,1.52))-cam.location).to_track_quat('-Z','Y')).to_euler();sc.render.resolution_x=700
sc.render.filepath=os.path.abspath('renders/tmp/close.png');bpy.ops.render.render(write_still=True)
