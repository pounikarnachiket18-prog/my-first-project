"""Shot 13: what stands in its way: houses, footbridge, mountain road."""
from gorge import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);NF=165;zs,zat=gorge(near=(230,620),ymin=120);n0=set(bpy.data.objects);zd,yb,x1,x2=village();new=[o for o in bpy.data.objects if o not in n0]
F=Flood(zs,.7,360,240,18000,0,90);F.bed(zat,y=(150,700));sd=storm_sky();cam=camera((0,0,0),(0,1,0),21)
houses=[(o,o.location.copy(),o.rotation_euler.copy(),float(o.location.x-river_x(o.location.y)),np.random.default_rng(i).random(4)) for i,o in enumerate(new) if o.type=='EMPTY']
# bridge parts: everything of the village that is not a house child, near the deck line
rest=[o for o in new if o.type!='EMPTY' and o.parent is None and o.type in('MESH','CURVE')];BR=[]
for o in rest:
    c=np.mean([np.array(o.matrix_world@Vector(b)) for b in o.bound_box],0) if o.type=='MESH' else None;BR.append((o,o.location.copy(),o.rotation_euler.copy(),c,np.random.default_rng(len(BR)).random(5)))
# mountain road on the far bank
asp=simple("Asph",(.055,.055,.06),.75);kerb=simple("Kerb",(.62,.60,.55),.8);RD=[]
ys=np.arange(300,640,4.);bx=river_x(ys)-57
for i,y in enumerate(ys):
    z=bed(y)+21;tn=math.atan2(river_x(y+2)-river_x(y-2),4.);e=bpy.data.objects.new("rd",None);bpy.context.collection.objects.link(e);e.location=(bx[i],y,z);e.rotation_euler[2]=-tn;box("r",(0,0,0),(6.4,4.15,.5),asp,par=e);box("w",(2.4,0,-4.2),(2.,4.15,8.),kerb if i%7==0 else rest[0].data.materials[0] if 0 else simple("Wall%d"%(i%3),(.26-.03*(i%3),.24-.03*(i%3),.21-.03*(i%3)),.95),par=e)
    if i%2==0:box("p",(2.95,0,.75),(.25,.35,1.),kerb,par=e)
    RD.append((e,e.location.copy(),e.rotation_euler.copy(),np.random.default_rng(900+i).random(5)))
Yf=np.interp(np.arange(NF),[0,58,100,165],[590,455,385,250])
P=track([0,50,70,110,165],[(river_x(415)+22,392,bed(400)+34),(river_x(415)+30,384,bed(400)+36),(river_x(350)+34,322,bed(400)+44),(river_x(330)+22,300,bed(400)+58),(river_x(300)+10,262,bed(400)+92)],8,NF)
A=track([0,50,70,110,165],[(river_x(500)+42,505,bed(470)+26),(river_x(480)+46,480,bed(470)+22),(river_x(400)+10,398,bed(400)+20),(river_x(400)+20,410,bed(400)+18),(river_x(470)+16,470,bed(400)+14)],8,NF)
def drop(o,l0,r0,a,u,vy=-15):
    """a = seconds since the wave hit"""
    o.location=(l0.x+(u[0]-.5)*7*a,l0.y+vy*a*(.7+.5*u[1]),l0.z+3.5*a*u[2]-3.2*a*a);o.rotation_euler=(r0.x+(u[3]-.5)*2.4*a,r0.y+(u[2]-.5)*2.2*a,r0.z+(u[1]-.5)*1.6*a)
v13=abs(np.gradient(Yf))
def frame(f):
    fy=F.pose(F.q_at(Yf[f]),f);T=lambda y:(np.interp(-(y+4),-Yf,np.arange(NF),left=0,right=1e6))
    for o,l,r,d,u in houses:
        a=(f-T(l.y)-6-10*u[0])/30;hit=d<86
        if hit and a>0:b=min(a,3.);o.location=(l.x-3.5*b*b*.5,l.y-9*b*b*.7,l.z-1.6*b*b);o.rotation_euler=(r.x+.22*b*b*(u[1]-.3),r.y-.30*b*min(b,1.5),r.z+.35*b*b*(u[2]-.5))
        else:o.location=l;o.rotation_euler=r
    ab=(f-T(yb)-1)/30
    for o,l,r,c,u in BR:
        if c is None:o.hide_render=bool(ab>.12);continue
        if abs(c[1]-yb)>40 or c[2]>zd+9.5 and 0:continue
        if ab>0:
            m=min(1,abs(c[0]-(x1+x2)/2)/60);drop(o,l,r,max(0,ab-.45*m),u)
        else:o.location=l+Vector((0,0,.25*math.sin(f*.9+c[0]*.2)*ss((f-70)/22)));o.rotation_euler=r
    for e,l,r,u in RD:
        a=(f-T(l.y)-8-26*u[0])/30
        if a>0:b=min(a,4);e.location=(l.x+5*b,l.y-3*b,l.z-3.6*b*b);e.rotation_euler=(r.x+(u[1]-.5)*b,r.y+.65*b,r.z)
        else:e.location=l;e.rotation_euler=r
    k=.05+.4*ss((f-30)/20)*(1-.5*ss((f-110)/30));look(cam,P[f]+[sh(f,0,k),0,sh(f,1,k)],A[f],.06*math.sin(f/27))
def post(rgb,z,c,Rm,fl,f):return storm_post(rgb,z,c,Rm,fl,f,sd,F.fy,.5,zw=float(bed(F.fy))+22),dict(expo=.45,sat=1.12,con=1.10)
loop(frame,post,NF,cam)
