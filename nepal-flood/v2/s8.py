"""Shot 8: geological cutaway of a moraine-dammed glacial lake: rock and ice fall in, the wave overtops, the loose dam is cut through."""
from macro import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);NF=150;W=np.load(SIM+"/glof.npz");H,A,E,VV,g,ice,ys,xs,lvl=[W[k].astype(np.float32) for k in('h','a','e','v','g','ice','y','x','lvl')];K=2;i0=100;r=np.random.default_rng(4)
xf=np.linspace(0,xs[-1],(200-i0)*K);yf=np.linspace(ys[0],ys[-1],len(ys)*K);JJ,II=np.meshgrid(yf/4.,xf/4.+i0,indexing='ij');U=lambda a,o=1:map_coordinates(a,[JJ,II],order=o,mode='nearest')
G=U(g,3);I=U(ice);pp=lambda sc:_perlin(len(yf),len(xf),2/sc,r.uniform(0,6.28,(256,256)));dt=sum((1-2.4*np.abs(pp(q)))*w for q,w in((150,14),(75,7),(36,3.6),(18,1.7),(9,.8)));dt-=dt.mean();gy,gx=np.gradient(gaussian_filter(G,2),2.);sl=np.clip(np.hypot(gx,gy),0,1.5);G=G+dt*np.where(I>1,.22,np.clip(sl-.12,.06,1.25));Rk=G-I
# ---- materials
def rockm():
    m=Mat("Rock");p=m.pos();q=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs;nz=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];a=m.noise(.02,9,.66);b=m.noise(.06,9,.7);ic=m.attr("ice");ti=m.attr("till");sn=m.attr("deb");rk=m.mix(m.smooth(m.math('ADD',m.math('MULTIPLY',a,.55),m.math('MULTIPLY',b,.45)),.38,.62),(.030,.029,.031),(.125,.112,.104));rk=m.mix(m.math('MULTIPLY',m.smooth(m.math('ADD',nz,m.math('MULTIPLY',m.math('SUBTRACT',a,.5),.9)),.52,.72),m.smooth(q[2],215,320)),rk,(.80,.85,.92));tl=m.mix(m.smooth(b,.35,.65),(.17,.145,.12),(.44,.40,.35));c=m.mix(ti,rk,tl)
    icc=m.mix(m.smooth(m.noise(.05,8,.7,None,1.),.42,.60),(.30,.55,.68),(.84,.92,.97));c=m.mix(ic,c,icc);c=m.mix(sn,c,m.mix(m.smooth(b,.4,.6),(.22,.19,.17),(.72,.78,.84)));return m.done(m.bsdf(c,m.math('SUBTRACT',.92,m.math('MULTIPLY',ic,.55)),m.math('ADD',m.math('MULTIPLY',a,1.6),m.math('MULTIPLY',b,.9)),.8,1.6),None)
def face(name,a,b,sc,lay=0.,rough=.85,em=0.,stones=0.):
    m=Mat(name);p=m.pos();q=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs;n=m.noise(sc,9,.68);L=m.N('ShaderNodeCombineXYZ',{0:0.,1:m.math('MULTIPLY',q[1],sc*.12),2:m.math('ADD',m.math('MULTIPLY',q[2],sc*1.6),m.math('MULTIPLY',q[1],sc*.25))}).outputs[0];l=m.noise(1.,8,.62,L,.5);t=m.smooth(m.math('ADD',m.math('MULTIPLY',n,1-lay),m.math('MULTIPLY',l,lay)),.36,.64);c=m.mix(t,a,b)
    if stones:v=m.N('ShaderNodeTexVoronoi',{'Scale':.11,'Vector':p,'Randomness':1.},feature='F1');k=m.N('ShaderNodeSeparateColor',{0:v.outputs[1]}).outputs[0];ins=m.math('MULTIPLY',m.smooth(v.outputs[0],.42,.36),m.smooth(k,.35,.45));c=m.mix(ins,c,m.mix(k,(.10,.09,.085),(.50,.47,.43)))
    b_=m.bsdf(c,rough,n,.6,2.);b_.node.inputs['Emission Strength'].default_value=em;m.L(c,b_.node.inputs['Emission Color']);return m.done(b_,None)
SF=grid_mesh("surf",xf,yf,G,None,{'ice':np.clip(I/8,0,1),'till':G*0,'deb':G*0});SF.data.materials.append(rockm());wm=Mat("LakeW");sp=wm.attr("speed");mu=wm.attr("mud");fv=wm.N('ShaderNodeVectorMath',{0:wm.pos()},operation='ADD');fv.name='FLOW';w1=wm.noise(.045,8,.65,fv.outputs[0],.8);w2=wm.noise(.11,9,.74,fv.outputs[0],1.2);fo=wm.math('MULTIPLY',wm.smooth(sp,5.,17.),wm.smooth(w2,.44,.62));c=wm.mix(mu,(.018,.165,.195),(.17,.115,.075));c=wm.mix(fo,c,wm.mix(mu,(.88,.95,.97),(.62,.52,.42)));wmat=wm.done(wm.bsdf(c,wm.math('ADD',.06,wm.math('MULTIPLY',fo,.5)),wm.math('ADD',w1,wm.math('MULTIPLY',w2,.6)),.55,2.4,spec=.5),None)
def strip(name,mat):
    n=len(yf);me=bpy.data.meshes.new(name);me.from_pydata([(0,y,0) for y in yf]+[(0,y,1) for y in yf],[],[(i+1,i,n+i,n+i+1) for i in range(n-1)]);me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
FR=strip("f0",face("BedF",(.045,.040,.040),(.15,.125,.108),.018,.85,.9,.10));FI=strip("f1",face("IceF",(.05,.32,.52),(.55,.82,.92),.03,.7,.25,.16));FT=strip("f2",face("TillF",(.20,.155,.11),(.40,.33,.25),.05,.2,.95,.12,1.));FA=strip("f3",face("SlideF",(.18,.16,.15),(.62,.66,.70),.09,0.,.9,.10));wf=Mat("WatF");q_=wf.N('ShaderNodeSeparateXYZ',{0:wf.pos()}).outputs;muF=wf.attr("mud");dpt=wf.smooth(q_[2],lvl-95,lvl+5);cw=wf.mix(dpt,(.003,.045,.08),(.035,.27,.31));cw=wf.mix(muF,cw,wf.mix(wf.smooth(wf.noise(.05,9,.7),.35,.65),(.065,.040,.024),(.20,.135,.085)));bw=wf.bsdf(cw,.12,wf.noise(.03,7,.6),.3,2.);wf.L(cw,bw.node.inputs['Emission Color']);bw.node.inputs['Emission Strength'].default_value=.38;FW=strip("f4",wf.done(bw,None));FW.data.attributes.new("mud",'FLOAT','POINT')
def seg(o,lo,hi,thr=.25):
    n=len(yf);h=np.maximum(hi,lo-.0);t=(hi-lo)>thr;co=np.empty((2*n,3),np.float32);co[:,0]=np.r_[np.zeros(2*n)]-.05;co[:,1]=np.r_[yf,yf];co[:n,2]=np.where(t,lo,lo-3);co[n:,2]=np.where(t,h,lo-3);setco(o,co)
common.HAZE[:]=[.5,.6,.75,.7];pano_world(0,.75,math.radians(150));sl=bpy.data.lights.new("s",'SUN');sl.energy=4.6;sl.angle=.012;sl.color=(1,.87,.68);so=bpy.data.objects.new("s",sl);bpy.context.collection.objects.link(so);SD=np.array([-.62,-.35,.70]);so.rotation_euler=Vector(SD).to_track_quat('Z','Y').to_euler();cam=camera((0,0,0),(0,1,0),34,60000);cam.data.clip_start=1.
SP=[ball("x",FA.data.materials[0],1.,8)];rc=rocks_collection("Blk",((.16,.14,.13),(.60,.64,.68)),None,6);nb=2600;ub=r.random((nb,5));BK=scatter("blk",np.zeros((nb,3)),np.zeros(nb),rc,3.);SP[0].hide_render=True
P=track([0,42,80,150],[(-620,560,470),(-520,700,390),(-440,610,330),(-330,330,300)],14,NF);AA=track([0,42,80,150],[(80,1300,300),(50,1220,278),(50,900,245),(60,620,190)],14,NF);kf=np.interp(np.arange(NF),[0,18,62,95,150],[8,16,120,190,330]);kf=gaussian_filter(kf,3,mode='nearest');wo=[None]
def at(Q,k):i=min(int(k),len(Q)-2);a=k-i;return Q[i]*(1-a)+Q[i+1]*a
mudy=[0.]
def frame(f):
    k=kf[f];h,a,e,v=at(H,k),at(A,k),at(E,k),at(VV,k);h2,a2,e2,v2=U(gaussian_filter(h,.7)),U(gaussian_filter(a,.6)),U(e),U(gaussian_filter(v,.8));rg=dt*.16*np.clip(e2/6,0,1)+dt*.35*np.clip(a2/3,0,1);Z=G+np.where(e2>.3,e2,0)+np.where(a2>.4,a2,0)+rg*0+np.where(e2+a2>.5,rg,0)
    co=np.stack([np.broadcast_to(xf,Z.shape),np.broadcast_to(yf[:,None],Z.shape),Z],-1).reshape(-1,3);setco(SF,co)
    for n_,q in(("till",np.clip(e2/3,0,1)),("deb",np.clip(a2/2,0,1))):SF.data.attributes[n_].data.foreach_set("value",q.astype(np.float32).ravel())
    if wo[0]:me=wo[0].data;bpy.data.objects.remove(wo[0]);bpy.data.meshes.remove(me)
    m=h2>.35;zw=G+e2+np.where(a2>.4,a2,0)+h2;rip=(dt*.16)*np.clip(v2/8,0,1.6);crest=yf[:,None]<905;mud=np.where(crest,ss((k-120)/40)*.95,ss((k-60)/160)*.45);mud=gaussian_filter(np.broadcast_to(mud,Z.shape).astype(np.float32),(14,0))
    wo[0]=grid_mesh("w",xf,yf,np.where(m,zw+rip,G-2),m,{'speed':v2,'mud':mud});wo[0].data.materials.append(wmat);fv.inputs[1].default_value=(0,f/30*30,0)
    c=0;gc,ic_,ec,ac,hc=Rk[:,c],G[:,c],G[:,c]+np.where(e2[:,c]>.3,e2[:,c],0),0,0;ac=ec+np.where(a2[:,c]>.4,a2[:,c],0);hc=ac+np.where(h2[:,c]>.35,h2[:,c],0);seg(FR,np.full(len(yf),-1600.),gc,-1);seg(FI,gc,ic_);seg(FT,ic_,ec);seg(FA,ec,ac,.4);seg(FW,ac,hc+rip[:,c]*(h2[:,c]>.35),.35);FW.data.attributes["mud"].data.foreach_set("value",np.r_[mud[:,0],mud[:,0]].astype(np.float32))
    # tumbling blocks ride on the slide
    pr=np.where(a2>1.2,a2,0).ravel();S_=pr.sum()
    if S_>50:
        q=np.cumsum(pr)/S_;ix=np.searchsorted(q,ub[:,0]);ix=np.minimum(ix,len(q)-1);jy,jx=np.unravel_index(ix,a2.shape);z=Z[jy,jx]+ub[:,1]**3*9;setco(BK,np.stack([xf[jx]+ub[:,2]*2+3,yf[jy]+ub[:,3]*2,z],1));setsc(BK,np.minimum(1.1*(1-ub[:,4])**-.5,8)*min(1,S_/4000))
    else:setsc(BK,np.zeros(nb))
    k_=1.5*ss((f-40)/10)*(1-ss((f-70)/40))+1.2*ss((f-85)/20);look(cam,P[f]+[sh(f,0,k_),0,sh(f,1,k_)],AA[f],.05*math.sin(f/40))
def post(rgb,z,c,Rm,fl,f):
    rgb=shade_haze(rgb,z,c,Rm,fl,0,scale=6500,hs=1500,sun=SD,col=(.34,.44,.58));k=kf[f];h=at(A,k);q=np.where(h>2,h,0).sum(1);L=[];cy=float((q*ys).sum()/max(q.sum(),1)) if q.sum()>50 else None
    if cy and 12<k<150:zc=float(g[min(int(cy/4),639),104]);L=[layer(max(zc-25,150),zc+110*ss((k-18)/40)+30,.80*(1-ss((k-95)/55)),.018,150,42,.6,0.,(0,f*2.),f*.25,(60,cy-20),190.)]
    if L and L[0][2]>.05:o=clouds(z,c,Rm,fl,L,SD,(1.0,.88,.72),(.18,.22,.30),(.03,.03,.03),tmax=5000,ns=90);rgb=rgb*o[...,3:]+o[...,:3]
    return rgb,dict(expo=.05,sat=1.12,con=1.12)
loop(frame,post,NF,cam)
