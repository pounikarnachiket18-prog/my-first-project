"""Shot 8: a moraine-dammed glacial lake seen from the valley below the dam: rock and ice fall in, the wave overtops, the loose dam is cut through."""
from macro import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);NF=150;W=np.load(SIM+"/glof.npz");H,A,E,VV,g,ice,ys,xs,lvl=[W[k].astype(np.float32) for k in('h','a','e','v','g','ice','y','x','lvl')];K=2;i0=100;r=np.random.default_rng(4)
xf=np.linspace(xs[0],xs[-1],200*K);yf=np.linspace(ys[0],ys[-1],len(ys)*K);JJ,II=np.meshgrid(yf/4.,(xf-xs[0])/4.,indexing='ij');U=lambda a,o=1:map_coordinates(a,[JJ,II],order=o,mode='nearest')
G=U(g,3);I=U(ice);pp=lambda sc:_perlin(len(yf),len(xf),2/sc,r.uniform(0,6.28,(256,256)));dt=sum((1-2.4*np.abs(pp(q)))*w for q,w in((150,14),(75,7),(36,3.6),(18,1.7),(9,.8)));dt-=dt.mean();gy,gx=np.gradient(gaussian_filter(G,2),2.);sl=np.clip(np.hypot(gx,gy),0,1.5);g0=G.copy();SLP=sl.copy();G=G+dt*np.where(I>1,.22,np.clip(sl-.12,.06,1.25));Rk=G-I
# ---- materials
def rockm():
    m=Mat("Rock");p=m.pos();q=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs;nz=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];a=m.noise(.02,9,.66);b=m.noise(.06,9,.7);ic=m.attr("ice");ti=m.attr("till");sn=m.attr("deb");rk=m.mix(m.smooth(m.math('ADD',m.math('MULTIPLY',a,.55),m.math('MULTIPLY',b,.45)),.38,.62),(.030,.029,.031),(.125,.112,.104));rk=m.mix(m.math('MULTIPLY',m.smooth(m.math('ADD',nz,m.math('MULTIPLY',m.math('SUBTRACT',a,.5),.9)),.52,.72),m.smooth(q[2],215,320)),rk,(.80,.85,.92));tl=m.mix(m.smooth(b,.35,.65),(.12,.105,.09),(.31,.275,.235));ti=m.smooth(m.math('ADD',ti,m.math('MULTIPLY',m.math('SUBTRACT',b,.5),1.3)),.15,.75);c=m.mix(ti,rk,tl)
    v=m.N('ShaderNodeTexVoronoi',{'Scale':.13,'Vector':p,'Randomness':1.},feature='F1');kc=m.N('ShaderNodeSeparateColor',{0:v.outputs[1]}).outputs[0];ins=m.math('MULTIPLY',ti,m.math('MULTIPLY',m.smooth(v.outputs[0],.46,.38),m.smooth(kc,.3,.4)));c=m.mix(ins,c,m.mix(kc,(.10,.095,.09),(.46,.44,.41)))
    icc=m.mix(m.smooth(m.noise(.05,8,.7,None,1.),.42,.60),(.30,.55,.68),(.84,.92,.97));c=m.mix(ic,c,icc);c=m.mix(sn,c,m.mix(m.smooth(b,.4,.6),(.22,.19,.17),(.72,.78,.84)));return m.done(m.bsdf(c,m.math('SUBTRACT',.92,m.math('MULTIPLY',ic,.55)),m.math('ADD',m.math('MULTIPLY',a,1.6),m.math('MULTIPLY',b,.9)),.8,1.6),None)
SF=grid_mesh("surf",xf,yf,G,None,{'ice':np.clip(I/8,0,1),'till':G*0,'deb':G*0});SF.data.materials.append(rockm());wm=Mat("LakeW");sp=wm.attr("speed");mu=wm.attr("mud");fv=wm.N('ShaderNodeVectorMath',{0:wm.pos()},operation='ADD');fv.name='FLOW';w1=wm.noise(.045,8,.65,fv.outputs[0],.8);w2=wm.noise(.20,10,.78,fv.outputs[0],.45);fo=wm.math('MULTIPLY',wm.smooth(sp,6.,20.),wm.smooth(w2,.47,.72));c=wm.mix(mu,(.020,.150,.170),(.098,.066,.043));c=wm.mix(fo,c,wm.mix(mu,(.85,.93,.95),(.33,.255,.19)));wmat=wm.done(wm.bsdf(c,wm.math('ADD',.06,wm.math('MULTIPLY',fo,.5)),wm.math('ADD',w1,wm.math('MULTIPLY',w2,.6)),.55,2.4,spec=.5),None)
common.HAZE[:]=[.5,.6,.75,.7];pano_world(0,.75,math.radians(150));sl=bpy.data.lights.new("s",'SUN');sl.energy=4.6;sl.angle=.012;sl.color=(1,.87,.68);so=bpy.data.objects.new("s",sl);bpy.context.collection.objects.link(so);SD=np.array([-.44,-.42,.79]);so.rotation_euler=Vector(SD).to_track_quat('Z','Y').to_euler();cam=camera((0,0,0),(0,1,0),24,60000);cam.data.clip_start=1.
SP=[ball("x",wmat,1.,8)];rc=rocks_collection("Blk",((.16,.14,.13),(.60,.64,.68)),None,6);nb=2600;ub=r.random((nb,5));BK=scatter("blk",np.zeros((nb,3)),np.zeros(nb),rc,3.);SP[0].hide_render=True
db=r.random((60000,2));db=np.stack([xs[0]+20+db[:,0]*760,150+db[:,1]*900],1);e0=E[0];w_=map_coordinates(e0,[db[:,1]/4,(db[:,0]-xs[0])/4],order=1);sg_=map_coordinates(np.clip(1-SLP/.9,0,1),[db[:,1]/2,(db[:,0]-xs[0])/2],order=1);kp=r.random(len(db))<np.clip(w_/6,0,1)*.75+.10*sg_;db=db[kp];e0b=w_[kp];gz=map_coordinates(G,[db[:,1]/4*len(yf)/len(ys)*1.,(db[:,0]-xs[0])/4*2.],order=1);DB=scatter("dam",np.zeros((len(db),3)),r.random(len(db))*6.28,rocks_collection("Dam",((.13,.12,.11),(.33,.31,.29)),None,6),3.);dsc=np.minimum(1.0*(1-r.random(len(db)))**-.55,6.5)
P=track([0,45,85,150],[(70,330,520),(50,400,430),(30,340,390),(-20,250,335)],14,NF);AA=track([0,45,85,150],[(0,1350,190),(0,1150,190),(0,1000,165),(0,930,150)],14,NF);kf=np.interp(np.arange(NF),[0,18,62,95,150],[8,16,120,190,330]);kf=gaussian_filter(kf,3,mode='nearest');wo=[None]
def _rid(sc,sy=1.):
    # ridged noise, periodic in y so it can be scrolled with the current
    n=_perlin(len(yf),len(xf),2/sc,r.uniform(0,6.28,(256,256)));w=np.clip(np.arange(len(yf))/160.,0,1)[:,None];n=n*w+np.roll(n,160,0)*(1-w)*0+n[-160:].repeat(8,0)[:len(yf)]*(1-w)*0;return 1-2*np.abs(n)
CH=[(_rid(70),5.5,4),(_rid(34),3.6,6),(_rid(17),2.0,7),(_rid(9),1.1,8)]
def churn(f):return sum(np.roll(n,-int(f*sp),0)*a for n,a,sp in CH)
def at(Q,k):i=min(int(k),len(Q)-2);a=k-i;return Q[i]*(1-a)+Q[i+1]*a
mudy=[0.]
def frame(f):
    k=kf[f];h,a,e,v=at(H,k),at(A,k),at(E,k),at(VV,k);h2,a2,e2,v2=U(gaussian_filter(h,.7)),U(gaussian_filter(a,.6)),U(e),U(gaussian_filter(v,.8));lk=np.clip((yf-860)/90,0,1)[:,None];h2=h2*lk+(1-lk)*26*(1-np.exp(-h2/26));rg=dt*.16*np.clip(e2/6,0,1)+dt*.35*np.clip(a2/3,0,1);Z=G+np.where(e2>.3,e2,0)+np.where(a2>.4,a2,0)+rg*0+np.where(e2+a2>.5,rg,0)
    co=np.stack([np.broadcast_to(xf,Z.shape),np.broadcast_to(yf[:,None],Z.shape),Z],-1).reshape(-1,3);setco(SF,co)
    for n_,q in(("till",np.clip(e2/28,0,1)),("deb",np.clip(a2/2,0,1))):SF.data.attributes[n_].data.foreach_set("value",q.astype(np.float32).ravel())
    if wo[0]:me=wo[0].data;bpy.data.objects.remove(wo[0]);bpy.data.meshes.remove(me)
    m=h2>.35;sm=np.maximum(np.clip((h2-8)/25,0,1),1-np.clip((v2-3)/6,0,1));sm=gaussian_filter(sm,2);zw=G-(G-g0)*sm+e2+np.where(a2>.4,a2,0)+h2;zs=gaussian_filter(np.where(m,zw,G+e2),2.2);zw=np.where(m,zw*.35+zs*.65,zw);m=m&(zw>G+np.where(e2>.3,e2,0)+rg-.5);ch=churn(f);fast=np.clip((v2-3)/14,0,1)*np.clip(h2/6,0,1);rip=(dt*.10)*np.clip(v2/8,0,1.6)+ch*fast*1.15;crest=yf[:,None]<905;mud=np.where(crest,ss((k-120)/40)*.95,ss((k-60)/160)*.45);mud=gaussian_filter(np.broadcast_to(mud,Z.shape).astype(np.float32),(14,0))
    wo[0]=grid_mesh("w",xf,yf,np.where(m,zw+rip,G-2),m,{'speed':v2*np.clip(.75+ch*.085,.15,1.8),'mud':mud});wo[0].data.materials.append(wmat);fv.inputs[1].default_value=(0,f/30*30,0)
    en=map_coordinates(e,[db[:,1]/4,(db[:,0]-xs[0])/4],order=1);hv=map_coordinates(v*(h>3),[db[:,1]/4,(db[:,0]-xs[0])/4],order=1);setco(DB,np.stack([db[:,0],db[:,1],gz+en],1));setsc(DB,dsc*(((e0b<.5)|(en>.55*e0b)))*(hv<9))
    # tumbling blocks ride on the slide
    pr=np.where(a2>1.2,a2,0).ravel();S_=pr.sum()
    if S_>50:
        q=np.cumsum(pr)/S_;ix=np.searchsorted(q,ub[:,0]);ix=np.minimum(ix,len(q)-1);jy,jx=np.unravel_index(ix,a2.shape);z=Z[jy,jx]+ub[:,1]**3*9;setco(BK,np.stack([xf[jx]+ub[:,2]*2+3,yf[jy]+ub[:,3]*2,z],1));setsc(BK,np.minimum(1.1*(1-ub[:,4])**-.5,8)*min(1,S_/4000))
    else:setsc(BK,np.zeros(nb))
    k_=1.5*ss((f-40)/10)*(1-ss((f-70)/40))+1.2*ss((f-85)/20);look(cam,P[f]+[sh(f,0,k_),0,sh(f,1,k_)],AA[f],.05*math.sin(f/40))
def post(rgb,z,c,Rm,fl,f):
    rgb=shade_haze(rgb,z,c,Rm,fl,0,scale=6500,hs=1500,sun=SD,col=(.34,.44,.58));k=kf[f];h=at(A,k);q=np.where(h>2,h,0).sum(1);L=[];cy=float((q*ys).sum()/max(q.sum(),1)) if q.sum()>50 else None
    if cy and 12<k<150:zc=float(g[min(int(cy/4),639),104]);L=[layer(max(zc-25,150),zc+110*ss((k-18)/40)+30,.80*(1-ss((k-95)/55)),.018,150,42,.6,0.,(0,f*2.),f*.25,(60,cy-20),190.)]
    hh=at(H,k);wet=(hh[:,60:140]>2).mean(1)>.10;yy=ys[wet&(ys<900)]
    if len(yy):
        fy=max(float(yy.min()),120.);am=ss((900-fy)/120);zf=float(g[int(fy/4),100]);L.append(layer(zf-10,zf+95,.72*am,.030,75,20,.75,0.,(0,-f*3.),f*.3,(0,fy+40),150.))
        zd=125.;L.append(layer(zd-20,zd+95,.50*am,.012,80,22,.75,0.,(0,-f*3.),f*.3,(0,800),190.))
    if L and max(l[2] for l in L)>.05:o=clouds(z,c,Rm,fl,L,SD,((1.0,.88,.72) if f<72 else (.80,.68,.54)),((.18,.22,.30) if f<72 else (.17,.16,.16)),(.03,.03,.03),tmax=5000,ns=90);rgb=rgb*o[...,3:]+o[...,:3]
    return rgb,dict(expo=.05,sat=1.12,con=1.12)
loop(frame,post,NF,cam)
