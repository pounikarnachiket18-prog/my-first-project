"""Shot 11: the forested slope collapses (granular flow simulation), trees and rocks riding it, dust boiling up."""
from gorge import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);NF=120;W=np.load(SIM+"/slope.npz");H,VX,VY=[W[k].astype(np.float32) for k in('h','vx','vy')];b0,z0,xs,ys=[W[k] for k in('b','z','x','y')];r=np.random.default_rng(12);sp=np.hypot(VX,VY);lim=np.minimum(1,46/np.maximum(sp,1e-3))*(H>.3);VX*=lim;VY*=lim;sp=np.minimum(sp,46)*(H>.3);TR=np.cumsum(sp,0)*.2
K=4;xf=np.linspace(xs[0],xs[-1],len(xs)*K);yf=np.linspace(ys[0],ys[-1],len(ys)*K);J,I=np.meshgrid(yf/4,(xf-xs[0])/4,indexing='ij');U=lambda a,o=1:map_coordinates(a,[J,I],order=o,mode='nearest');pp=lambda q:_perlin(len(yf),len(xf),1/q,r.uniform(0,6.28,(256,256)));dt=(1-2.4*np.abs(pp(26)))*2.6+(1-2.4*np.abs(pp(12)))*1.3+pp(5)*.5;B=U(b0,3);Z0=U(z0,3);H0=U(H[0])
SF=grid_mesh("slope",xf,yf,Z0,None,{'mud':Z0*0,'scar':Z0*0});m=Mat("Slope");a=m.noise(.03,8,.66);b=m.noise(.3,8,.7);mu,sc=m.attr('mud'),m.attr('scar');g=m.mix(m.smooth(m.math('ADD',m.math('MULTIPLY',a,.5),m.math('MULTIPLY',b,.5)),.4,.6),(.022,.045,.014),(.075,.115,.035));q=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;gu=m.noise(1.,7,.65,m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',q[0],.10),1:m.math('MULTIPLY',q[1],.012),2:0.}).outputs[0]);sca=m.mix(m.smooth(m.math('ADD',m.math('MULTIPLY',gu,.6),m.math('MULTIPLY',b,.4)),.4,.6),(.13,.080,.045),(.37,.255,.155));mud=m.mix(m.smooth(b,.36,.62),(.075,.045,.026),(.24,.155,.090));c=m.mix(sc,g,sca);c=m.mix(mu,c,mud);SF.data.materials.append(m.done(m.bsdf(c,.85,m.math('ADD',a,b),.8,1.4),None))
pc=pine_collection();zat=lambda Q,x,y:map_coordinates(Q,[np.clip(y/4,0,len(ys)-1),np.clip((x-xs[0])/4,0,len(xs)-1)],order=1,mode='nearest')
n=30000;tx,ty=r.uniform(-430,430,n),r.uniform(90,1190,n);h=zat(H[0],tx,ty);dens=zat(gaussian_filter(r.normal(0,1,z0.shape),6)*20,tx,ty);k=(h<.4)&(dens>-.9)&(np.abs(ty-150)>25);tz=zat(z0,tx,ty);runout=zat(H.max(0),tx,ty)>1.2;SA=k&~runout;scatter("p0",np.stack([tx,ty,tz-.8],1)[SA],r.uniform(.7,1.35,SA.sum()),pc,.05);HI=k&runout
# trees that the slide carries: own ones plus those it runs over
M=np.nonzero((h>1.5)|HI)[0][:7000];mx,my=tx[M].copy(),ty[M].copy();traj=[np.stack([mx,my],1)];mv=[np.zeros(len(M))]
for i in range(len(H)-1):
    vx,vy=zat(VX[i],mx,my),zat(VY[i],mx,my);mx=mx+vx*.2;my=np.clip(my+vy*.2,8,1190);traj.append(np.stack([mx,my],1));mv.append(mv[-1]+np.hypot(vx,vy)*.2)
traj=np.array(traj);mv=np.array(mv);ur=r.random((len(M),5));src=list(pc.objects)
def cluster(name,objs,n_):
    """points with their own rotation, instanced"""
    me=bpy.data.meshes.new(name);me.from_pydata([(0,0,0)]*n_,[],[]);me.attributes.new("sc",'FLOAT','POINT');me.attributes.new("rot",'FLOAT_VECTOR','POINT');o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket("G",in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket("G",in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes.new;L=g.links.new;i=N('NodeGroupInput');u=N('NodeGroupOutput');c=N('GeometryNodeCollectionInfo');c.inputs[0].default_value=objs;c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True;p=N('GeometryNodeInstanceOnPoints');p.inputs['Pick Instance'].default_value=True;A=N('GeometryNodeInputNamedAttribute');A.data_type='FLOAT';A.inputs[0].default_value="sc";R_=N('GeometryNodeInputNamedAttribute');R_.data_type='FLOAT_VECTOR';R_.inputs[0].default_value="rot";L(i.outputs[0],p.inputs['Points']);L(c.outputs[0],p.inputs['Instance']);L(R_.outputs[0],p.inputs['Rotation']);L(A.outputs[0],p.inputs['Scale']);L(p.outputs[0],u.inputs[0]);o.modifiers.new("g",'NODES').node_group=g;return o
MT=cluster("mt",pc,len(M));rc=rocks_collection("SlR",((.13,.105,.085),(.40,.34,.28)),None,6);nr=9000;hp=H[0].ravel()/H[0].sum();ix=r.choice(len(hp),nr,p=hp);jy,jx=np.unravel_index(ix,H[0].shape);rx,ry=xs[jx]+r.uniform(-2,2,nr),ys[jy]+r.uniform(-2,2,nr);rt=[np.stack([rx,ry],1)];rm_=[np.zeros(nr)]
for i in range(len(H)-1):
    vx,vy=zat(VX[i],rx,ry),zat(VY[i],rx,ry);rx=rx+vx*.2;ry=np.clip(ry+vy*.2,8,1190);rt.append(np.stack([rx,ry],1));rm_.append(rm_[-1]+np.hypot(vx,vy)*.2)
rt=np.array(rt);rm_=np.array(rm_);rs=np.minimum(.7*(1-r.random(nr))**-.55,7.5);RK=cluster("rk",rc,nr);ru=r.random((nr,3))
sd=storm_sky(.95,3.2);cam=camera((0,0,0),(0,1,0),24);kf=gaussian_filter(np.interp(np.arange(NF),[0,14,50,120],[0,6,52,176]),4,mode='nearest')
zg=lambda x,y:float(zat(z0,np.array([x]),np.array([y]))[0])
P=track([0,40,80,120],[(-235,330,zg(-235,330)+120),(-190,250,zg(-190,250)+135),(-150,120,zg(-150,120)+95),(-120,-60,zg(-120,20)+70)],14,NF);A=track([0,40,80,120],[(20,740,zg(20,740)-20),(15,600,zg(15,600)-10),(0,390,zg(0,390)),(-10,250,zg(-10,250)+10)],14,NF)
at=lambda Q,k:Q[min(int(k),len(Q)-2)]*(1-(k-min(int(k),len(Q)-2)))+Q[min(int(k),len(Q)-2)+1]*(k-min(int(k),len(Q)-2));cur={}
def frame(f):
    k=kf[f];h=U(gaussian_filter(at(H,k),.6));tr=U(gaussian_filter(at(TR,k),1.));mud=np.clip((tr-10)/22,0,1)*np.clip(h/.8,0,1);sc=np.maximum(np.clip((H0-h)/2.5,0,1)*np.clip((tr-4)/10,0,1),np.clip((tr-5)/12+pp0*.5,0,1)*(tr>5));rough=dt*np.clip(tr/40,0,1)*np.clip(h/4,0,1)*1.2-np.clip(tr/6,0,1)*np.clip(1-tr/40,0,1)*np.clip(pp0,0,1)*5;Z=B+h+rough+dt*.12*sc;Q=np.stack([np.broadcast_to(xf,Z.shape),np.broadcast_to(yf[:,None],Z.shape),Z],-1);setco(SF,Q.reshape(-1,3));SF.data.attributes['mud'].data.foreach_set("value",mud.astype(np.float32).ravel());SF.data.attributes['scar'].data.foreach_set("value",sc.astype(np.float32).ravel());zs_=b0+at(H,k);p=at(traj,k);d=at(mv,k);z=zat(zs_,p[:,0],p[:,1]);fall=np.clip((d-14*ur[:,0]-4)/45,0,1);bury=np.clip((d-120-260*ur[:,1])/160,0,1)
    setco(MT,np.stack([p[:,0],p[:,1],z-.8-fall*1.0-9*bury+2.5*np.sin(d*.09+ur[:,2]*6)*fall],1));hh_=zat(gaussian_filter(at(H,k),1.),p[:,0],p[:,1]);setsc(MT,(.7+.65*ur[:,3])*np.where(d>30,np.clip(hh_/1.2,0,1),1));ro=np.stack([fall*(1.15+.35*np.sin(d*.05+ur[:,2]*6)),fall*(ur[:,4]-.5)*1.2,ur[:,2]*6.28+d*.012*(ur[:,3]-.5)],1);MT.data.attributes['rot'].data.foreach_set("vector",ro.astype(np.float32).ravel())
    p=at(rt,k);d=at(rm_,k);z=zat(zs_,p[:,0],p[:,1]);on=np.clip((d-15)/25,0,1);setco(RK,np.stack([p[:,0],p[:,1],z+rs*.2+on*np.abs(np.sin(d*.06+ru[:,0]*6))*3.5*(ru[:,1]>.6)],1));setsc(RK,rs*on);RK.data.attributes['rot'].data.foreach_set("vector",np.stack([d*.10*ru[:,0]+ru[:,1]*6,d*.07*ru[:,2],ru[:,2]*6],1).astype(np.float32).ravel())
    hh=at(H,k);vv=at(sp,k);w=np.clip(hh-1,0,6)*np.clip(vv-6,0,20);cur['c']=None
    if w.sum()>200:cur['c']=((w.sum(0)@xs)/w.sum(),(w.sum(1)@ys)/w.sum());cur['r']=np.sqrt((w*((xs[None]-cur['c'][0])**2+(ys[:,None]-cur['c'][1])**2)).sum()/w.sum())
    k_=.15+1.2*ss((f-16)/14);look(cam,P[f]+[sh(f,0,k_),0,sh(f,1,k_)],A[f],.10*math.sin(f/35))
pp0=pp(70)
def post(rgb,z,c_,Rm,fl,f):
    rgb=storm_post(rgb,z,c_,Rm,fl,f,sd,None,0);e=ss((f-22)/26)
    if cur['c'] and e>0:
        x,y=cur['c'];y2=y-cur['r']*.45;zz=zg(x,y2);o=clouds(z,c_,Rm,fl,[layer(zz-70,zz+75+25*e,.70,.020*e,90,24,.65,0.,(0,-f*2.2),f*.30,(x,y2),max(70,cur['r']*1.25))],sd,(.36,.29,.22),(.20,.165,.125),(.05,.035,.02),tmax=2200,ns=100);rgb=rgb*o[...,3:]+o[...,:3]
    return rainfx(rgb,f,.5,.08,.30),dict(expo=.30,sat=1.10,con=1.12)
loop(frame,post,NF,cam)
