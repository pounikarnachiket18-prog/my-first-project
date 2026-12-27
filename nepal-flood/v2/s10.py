"""Shot 10: under the hillside. Rain soaks down through the soil, meets rock it cannot enter, pools along that surface; the soil lets go."""
from gorge import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);NF=105;r=np.random.default_rng(33);ny=1100;yf=np.linspace(-30,75,ny);c=yf[1]-yf[0];n1=lambda sc,a:gaussian_filter(r.normal(0,1,ny+200),sc/c)[100:-100]*math.sqrt(sc/c)*1.9*a
sl=.46;top=sl*yf+n1(6,.6)+n1(1.6,.16);roc=sl*yf-9.5+n1(8,.9)+n1(2.,.28)+n1(.5,.05);nx=420;xf=np.linspace(0,42,nx);XX,YY=np.meshgrid(xf,yf);T2=top[:,None]+_perlin(ny,nx,c/9,r.uniform(0,6.28,(256,256)))*1.6*np.clip(XX/6,0,1)+_perlin(ny,nx,c/2.2,r.uniform(0,6.28,(256,256)))*.35*np.clip(XX/2,0,1)+.02*XX**1.5
def strip2(name,rows,mat):
    v=np.zeros((ny*rows,3));j=np.arange(ny*rows).reshape(ny,rows);F=np.stack([j[:-1,:-1],j[1:,:-1],j[1:,1:],j[:-1,1:]],-1).reshape(-1,4)[:,::-1];me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],F.tolist());[me.attributes.new(q,'FLOAT','POINT') for q in('dep','wet','u0','v0')];me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
# soil face: colour from its own (moving) coordinates
m=Mat("SoilF");P3=m.N('ShaderNodeCombineXYZ',{0:0.,1:m.attr('u0'),2:m.attr('v0')}).outputs[0];dep=m.attr('dep');wet=m.attr('wet');a=m.noise(.35,8,.68,P3);b=m.noise(2.6,8,.74,P3,.4);v_=m.N('ShaderNodeTexVoronoi',{'Scale':1.15,'Vector':P3},feature='F1');idc=m.N('ShaderNodeSeparateColor',{0:v_.outputs[1]}).outputs;st_=m.math('MULTIPLY',m.smooth(m.math('ADD',v_.outputs[0],m.math('MULTIPLY',b,.22)),.46,.38),m.smooth(idc[0],.62,.66))
col=m.mix(m.smooth(m.math('ADD',m.math('MULTIPLY',a,.55),m.math('MULTIPLY',b,.45)),.36,.64),(.105,.058,.030),(.33,.205,.115));hum=m.smooth(m.math('ADD',dep,m.math('MULTIPLY',a,.10)),.20,.08);col=m.mix(hum,col,(.035,.022,.014));
pore=m.smooth(m.noise(1.5,8,.75,P3,2.4),.50,.60);wc=m.mix(.62,col,(.012,.016,.020));wc=m.mix(m.math('MULTIPLY',pore,.55),wc,(.03,.17,.24));col=m.mix(wet,col,wc);sb=m.bsdf(col,m.math('SUBTRACT',.9,m.math('MULTIPLY',wet,.62)),b,.8,.18,spec=.5);SF=strip2("soil",40,m.done(sb,None))
k=Mat("RockF");rr=k.pos();q=k.N('ShaderNodeSeparateXYZ',{0:rr}).outputs;ra=k.noise(.16,9,.66);rb=k.noise(1.2,8,.7);la=k.noise(1.,7,.6,k.N('ShaderNodeCombineXYZ',{0:0.,1:k.math('MULTIPLY',q[1],.05),2:k.math('SUBTRACT',k.math('MULTIPLY',q[2],.55),k.math('MULTIPLY',q[1],.10))}).outputs[0],.6);fr=k.N('ShaderNodeTexVoronoi',{'Scale':.13,'Vector':k.N('ShaderNodeVectorMath',{0:rr,1:k.N('ShaderNodeVectorMath',{0:k.N('ShaderNodeTexNoise',{'Scale':.45,'Detail':6.,'Vector':rr}).outputs[1],'Scale':5.5},operation='SCALE').outputs[0]},operation='ADD').outputs[0]},feature='DISTANCE_TO_EDGE').outputs[0];ck=k.math('MULTIPLY',k.smooth(fr,.014,.0),k.smooth(ra,.42,.56));cc=k.mix(k.smooth(k.math('ADD',k.math('MULTIPLY',la,.6),k.math('MULTIPLY',rb,.4)),.38,.62),(.030,.032,.037),(.155,.155,.160));cc=k.mix(ck,cc,(.02,.02,.022));RF=strip2("rock",60,k.done(k.bsdf(cc,.7,k.math('ADD',ra,rb),.8,.4),None))
w=Mat("Slip");wa=w.noise(1.4,7,.65,None,1.);wcol=w.mix(w.smooth(wa,.4,.62),(.02,.24,.36),(.35,.80,.92));wb=w.bsdf(wcol,.08,wa,.4,.1,spec=.8);w.L(wcol,wb.node.inputs['Emission Color']);wb.node.inputs['Emission Strength'].default_value=.55;WF=strip2("slip",3,w.done(wb,None))
# surface with grass and trees
tj=np.zeros((ny,nx));SU=grid_mesh("turf",xf,yf,T2);g=Mat("Turf");ga=g.noise(.5,7,.65);gb=g.noise(5.,6,.7);SU.data.materials.append(g.done(g.bsdf(g.mix(g.smooth(ga,.4,.62),(.028,.055,.014),(.10,.155,.040)),.85,g.math('ADD',ga,gb),.8,.4),None))
zt=lambda x,y:map_coordinates(T2,[np.interp(y,yf,np.arange(ny)),np.interp(x,xf,np.arange(nx))],order=1,mode='nearest')
nt=150;tx,ty=r.uniform(1.5,40,nt),r.uniform(-28,74,nt);PI=scatter("pines",np.stack([tx,ty,zt(tx,ty)-.4],1),r.uniform(.55,1.05,nt),pine_collection(),.05);ts=r.uniform(.55,1.05,nt)
gm=simple("Gr",(.07,.14,.03),.6);v=[];fa=[]
for _ in range(9000):
    y=r.uniform(-29,74);x=abs(r.normal(0,1.6));z=float(zt(np.array([x]),np.array([y]))[0]);L=r.uniform(.3,.95);dx,dy=r.normal(0,.22,2);b0=len(v);v+=[(x-.03,y,z-.05),(x+.03,y,z-.05),(x+dx,y+dy,z+L)];fa.append((b0,b0+1,b0+2))
me=bpy.data.meshes.new("gr");me.from_pydata(v,[],fa);me.materials.append(gm);GR=bpy.data.objects.new("gr",me);bpy.context.collection.objects.link(GR);g0=np.array(v)
# roots
rm=simple("Root",(.16,.095,.055),.9);RT=[]
def root(y,x,L,rad,dr):
    p=np.array([x,y,float(np.interp(y,yf,top))-.05]);d=np.array([0,dr,-1.]);P_=[];n=26
    for i in range(n):P_.append((*p,rad*(1-i/n)**1.1+.008));d=d+np.array([r.normal(0,.10)-p[0]*.4,r.normal(0,.38),r.normal(0,.12)-.05]);d/=np.linalg.norm(d);p=p+d*L/n
    cu=bpy.data.curves.new("r",'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(n-1)
    for q,(a_,b_,c_,d_) in zip(sp.points,P_):q.co=(a_,b_,c_,1);q.radius=d_
    cu.materials.append(rm);o=bpy.data.objects.new("root",cu);bpy.context.collection.objects.link(o);RT.append(o)
for y in np.arange(-24,70,5.5):
    y+=r.uniform(-1,1)
    for q in range(5):root(y+r.normal(0,.4),-.02,r.uniform(2.,5.5),r.uniform(.05,.16),r.normal(0,1.1))
# stones standing out of the face and water beads creeping down
rc=rocks_collection("Sto",((.12,.11,.10),(.42,.38,.33)),None,6);ns=520;sy=r.uniform(-29,74,ns);su=r.uniform(.12,.97,ns)**.8;ssz=np.minimum(.12*(1-r.random(ns))**-.65,1.0);ST=scatter("sto",np.zeros((ns,3)),ssz,rc,3.)
dm=Mat("Bead");be=dm.bsdf((.25,.70,.90),.03,spec=1.);be.node.inputs['Emission Color'].default_value=(.10,.62,.95,1);be.node.inputs['Emission Strength'].default_value=.5;dm.done(be,None);me=bpy.data.meshes.new("bd");bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.to_mesh(me);bm.free();me.materials.append(bpy.data.materials["Bead"]);dc=bpy.data.collections.new("B");dc.objects.link(bpy.data.objects.new("bd",me));nb=7000;ub=r.random((nb,6));BD=scatter("beads",np.zeros((nb,3)),np.zeros(nb),dc)
sd=storm_sky(1.25,3.4);cam=camera((0,0,0),(0,1,0),24,3000);cam.data.clip_start=.05
P=track([0,30,62,105],[(-15,2,6.5),(-15,4,-.5),(-17,8,-4.5),(-27,14,2.)],10,NF);A=track([0,30,62,105],[(0,13,7.5),(0,14,-.5),(0,17,.2),(0,22,6.5)],10,NF);TT=np.linspace(0,1,40)
def frame(f):
    u=ss((f-4)/58)*1.18;sli=np.clip((f-70)/35,0,1)**2.1*8.5;D=np.array([0,-1,-sl])/math.hypot(1,sl)*sli;ys_=yf+D[1];zt_=top+D[2];zr=np.interp(ys_,yf,roc)+.02;thick=np.maximum(zt_-zr,.05);dd=1-TT
    V=np.zeros((ny,40,3));V[...,1]=ys_[:,None];V[...,2]=zr[:,None]+thick[:,None]*TT;dep_=np.broadcast_to(dd,(ny,40));front=u+.10*np.sin(yf*.7)[:,None]+.07*np.sin(yf*1.9+1)[:,None]+n_[:,None];wet_=np.clip((front-dep_)/.05,0,1);wet_=np.maximum(wet_,np.clip((dep_-(1-.30*ss((f-52)/40)))/.05,0,1));setco(SF,V.reshape(-1,3))
    for q_,z_ in(('dep',dep_),('wet',wet_),('u0',np.broadcast_to(yf[:,None],(ny,40))),('v0',top[:,None]-dd[None]*(top-roc)[:,None])):SF.data.attributes[q_].data.foreach_set("value",np.ascontiguousarray(z_,np.float32).ravel())
    V=np.zeros((ny,60,3));V[...,1]=yf[:,None];V[...,2]=np.linspace(-1,0,60)**3*60*-1*-1+roc[:,None];setco(RF,V.reshape(-1,3))
    fw=.42*ss((f-46)/30)*(.75+.25*np.sin(yf*1.3+f*.3));V=np.zeros((ny,3,3));V[...,0]=[-.05,-.12,-.05];V[...,1]=yf[:,None];V[...,2]=roc[:,None]+fw[:,None]*np.array([-.08,.4,1.]);setco(WF,V.reshape(-1,3))
    for o in[SU,GR,*RT,PI]:o.location=(0,D[1],D[2])
    y=sy+D[1];zt1=np.interp(sy,yf,top)+D[2];zr1=np.interp(y,yf,roc);setco(ST,np.stack([-.02-ssz*.0,y,zt1-su*(zt1-zr1-ssz)],1)*[1,1,1])
    t=f/30;ph=(ub[:,0]+t*(.26+.22*ub[:,1]))%1.;dn=ph/.72;act=(ph*1.0<u*.72+.02);y0=-29+103*ub[:,2];on=ph>.72;al=np.where(on,(ph-.72)*34,0);y=y0+.35*np.sin(ph*30+ub[:,3]*6)*np.where(on,0,1)-al;zt1,zr1=np.interp(y,yf,top),np.interp(y,yf,roc);zz=np.where(on,zr1+.12+.25*ub[:,4],zt1-np.minimum(dn,1)*(zt1-zr1-.15));setco(BD,np.stack([-.10-.10*ub[:,5],y+D[1]*np.where(on,.3,1),zz+D[2]*np.where(on,.3,1)],1));setsc(BD,np.where(act,.016+.034*ub[:,4]**3,0)*(1 if f>2 else 0))
    k_=.03+.35*ss((f-68)/12);look(cam,P[f]+[sh(f,0,k_),0,sh(f,1,k_)],A[f],lerp(0,.05,ss(f/60)))
n_=n1(1.2,.05)
def post(rgb,z,c_,Rm,fl,f):
    sk=z>2.9e4;rgb=np.where(sk[...,None],np.array([.50,.56,.62]),rgb);rgb=shade_haze(rgb,z,c_,Rm,fl,0,scale=900,hs=300,col=(.40,.46,.52));L=[layer(16,60,.62,.02,60,14,.6,0.,(0,f*.3),f*.03)];o=clouds(z,c_,Rm,fl,L,sd,(.75,.74,.72),(.26,.30,.35),(.03,.03,.03),tmax=1500,ns=80);rgb=rgb*o[...,3:]+o[...,:3];rgb=rainfx(rgb,f,.55*np.clip((c_[2]-2)/4,0,1),.05,.35);return rgb*(1-ss((5-f)/5)*.9),dict(expo=.30,sat=1.12,con=1.12)
loop(frame,post,NF,cam)
