"""args: shot outdir W spp fps dur [frames a-b]   Moving previews of the living cities."""
import time; from city import *; import landmarks as LM
sh,O,W,SPP,FPS,DUR=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]); os.makedirs(O,exist_ok=True); reset(W,W*16//9,SPP); getattr(LM,"shot_"+sh)()
c=bpy.context.scene.camera; p0=c.location.copy(); f0=c.rotation_quaternion@Vector((0,0,-1)); L=lambda a,b,k:a+(b-a)*k; N=int(DUR*FPS); R_=range(N)
if len(sys.argv)>7: a=sys.argv[7].split("-"); R_=[int(x) for x in sys.argv[7].split(",")] if "," in sys.argv[7] else range(int(a[0]),int(a[-1])+1)
for f in R_:
    t=f/FPS; k=t/DUR; LM.CITY.drive(t)
    if getattr(LM,"MATCH",None): LM.MATCH.update(t)
    d=dict(stadium=Vector((25,95,-45)),match=Vector((-1.6,3,.2)),sealink=Vector((26,55,-6)),pune=Vector((35,-110,-14)),delhi=Vector((-26,8,-6)),marine=Vector((10,150,-12))).get(sh,Vector((0,0,0))); c.location=p0+d*k; tg=p0+f0*200; 
    if sh=="stadium": tg=Vector((0,L(70,20,k),L(30,14,k)))
    aim(c,tg); t0=time.time(); render(f"{O}/{f:04d}.png"); print("FRAME",f,round(time.time()-t0,1),flush=True)
