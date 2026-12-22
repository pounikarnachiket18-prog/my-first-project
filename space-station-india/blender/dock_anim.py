"""Docking sequence. args: outdir W spp fps [frame|a-b]"""
from space import *; import sys,os,time
O,W,SPP,FPS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); os.makedirs(O,exist_ok=True); s=reset(W,W*16//9,SPP); s.render.fps=FPS
DUR=10.; NF=int(DUR*FPS); rng=range(NF)
if len(sys.argv)>5: a=sys.argv[5].split("-"); rng=range(int(a[0]),int(a[-1])+1)
load_iss(); bpy.context.view_layer.update(); o=bpy.data.objects["IDA2"]; P=np.array([o.matrix_world@v.co for v in o.data.vertices]); xf=P[:,0].min(); cy,cz=(P[:,1].min()+P[:,1].max())/2,(P[:,2].min()+P[:,2].max())/2; print("IDA2 face",xf,cy,cz)
ring=P[P[:,0]<xf+.35]; cy,cz=[(ring[:,i].min()+ring[:,i].max())/2 for i in(1,2)]; print("ring centre",cy,cz,"r",np.ptp(ring[:,1])/2)
ship=crew_ship(); S=Vector((-.50,-.62,.52)); earth(lat=10.5,lon=69.0,heading=-24,alt_km=408,sun=S,clouds=.8,cloud_rot=.13); sun_light(S,5.0); stars()
fl=bpy.data.lights.new("earthshine","SUN"); fl.energy=.35; fl.color=(.55,.75,1); fl.angle=2.5; fo=link(bpy.data.objects.new("earthshine",fl)); fo.rotation_euler=(math.pi,0,0)
c=cam((0,0,0),(1,0,0),35); L=lambda a,b,t:a+(b-a)*t; E=lambda t:t*t*(3-2*t); V=Vector
def state(t):
    """-> ship distance, cam pos, target, lens, roll"""
    if t<2.8: k=t/2.8; d=L(60,43,k); return d,V((L(-128,-112,k),L(-27,-20,k),L(9,2,k))),V((L(-42,-38,k),2,L(-13,-10,k))),L(30,33,k),L(-8,-4,k)
    if t<4.8: k=(t-2.8)/2; d=L(24,13,k); x=xf-d-3.9; return d,V((x+L(-6.5,1.5,k),L(-15.5,-14,k),L(-1.5,-3.4,k))),V((x+L(.8,1.8,k),0,-6.6)),27,L(5,-2,k)
    if t<7.2: k=(t-4.8)/2.4; d=1.35*(1-E(min(1,k/.72))); return d,V((L(xf-.9,xf-.35,k),L(-5.0,-4.2,k),L(-4.4,-4.9,k))),V((xf-.55+.25*k,0,-6.15)),L(27,30,k),L(8,3,k)
    k=E((t-7.2)/2.8); a=math.radians(L(-105,-150,k)); r=L(14,112,k); return 0,V((-16*(1-k)+r*math.cos(a),r*math.sin(a),L(-3,46,k))),V((L(-20,0,k),0,L(-6,-13,k))),L(28,31,k),L(3,-7,k)
for f in rng:
    t=f/FPS; d,p,q,l,r=state(t); ship.matrix_world=Matrix.Translation((xf-.02-d,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); c.location=p; c.data.lens=l; aim(c,q,r); t0=time.time(); render(f"{O}/{f:04d}.png"); print("FRAME",f,round(time.time()-t0,1),flush=True)
