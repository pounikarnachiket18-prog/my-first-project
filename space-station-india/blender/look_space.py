import sys,time; sys.path.insert(0,"/home/user/my-first-project/space-station-india/blender")
from space import *
which=sys.argv[1]; O=sys.argv[2]; W=int(sys.argv[3]); spp=int(sys.argv[4])
s=reset(W,W*16//9,spp); S=Vector((-.45,-.55,.62))
if which=="ship":
    r=crew_ship(); sun_light(S); stars(); s.world.node_tree.nodes["Background"]; fl=bpy.data.lights.new("f","AREA"); fl.energy=1500; fl.size=20; fo=link(bpy.data.objects.new("f",fl)); fo.location=(0,-5,-14); fo.rotation_euler=(math.pi,0,0)
    r.matrix_world=Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(math.radians(0),4,"Z"); cam((7.5,-15,4.5),(-3.4,0,0),36)
else:
    load_iss(); r=crew_ship(); dock_pose(r,dict(wide=60,dock=1.2,top=0)[which],0); earth(lat=17.5,lon=71,heading=-60 if which=="wide" else -40,alt_km=408,sun=S); sun_light(S); stars()
    if which=="wide": cam((-95,-75,34),(2,2,-9),30)
    if which=="dock": cam((-23.5,-6.5,-3.6),(-18.2,0,-6.1),32)
    if which=="top": cam((-35,-30,95),(3,3,0),32)
t=time.time(); render(O); print("RENDER",which,round(time.time()-t,1))
