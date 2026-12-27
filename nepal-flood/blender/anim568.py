"""Shots 5, 6, 8 animated. SHOT=5|6|8  anim568.py <out> <f0> <f1> <step> <pct> <spp>
5 = real Himalaya relief, two rivers; 6 = fall into the crevasse; 8 = dust clears on the debris dam"""
import sys,os,time;sys.path.insert(0,os.path.dirname(__file__))
from shots import *
import common
from terrain import _perlin
from mathutils import Matrix
SHOT=os.environ["SHOT"];out,f0,f1,fs=sys.argv[1],*map(int,sys.argv[2:5]);pct,spp=int(sys.argv[5]),int(sys.argv[6])
s=reset(pct=pct,spp=spp);s.cycles.max_bounces=4;ss=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1));sh=lambda f,k,a:a*(.6*math.sin(f*1.7+k)+.4*math.sin(f*2.9+2*k)+.25*math.sin(f*4.3+3*k))
def look(cam,L_,A_,roll=0.):aim(cam,L_,A_);cam.rotation_euler=(cam.rotation_euler.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def track(KF,KP,sg,n):
    t=np.arange(-40,n+41);KP=np.array(KP,float);return np.stack([gaussian_filter(np.interp(t,KF,KP[:,i]),sg,mode='nearest') for i in range(KP.shape[1])],1)[40:40+n]
def setco(o,co):o.data.vertices.foreach_set("co",co.astype(np.float32).ravel());o.data.update()
def setsc(o,sc):o.data.attributes['sc'].data.foreach_set("value",sc.astype(np.float32))
def haze_nodes(k):return [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.name.startswith(k)]
def world_mix(col,st):
    """second background that can be faded over the sky"""
    w=bpy.context.scene.world.node_tree;o=[q for q in w.nodes if q.type=='OUTPUT_WORLD'][0];b=[q for q in w.nodes if q.type=='BACKGROUND'][0];g=w.nodes.new('ShaderNodeBackground');g.inputs[0].default_value=(*col,1);g.inputs[1].default_value=st;x=w.nodes.new('ShaderNodeMixShader');w.links.new(b.outputs[0],x.inputs[1]);w.links.new(g.outputs[0],x.inputs[2]);w.links.new(x.outputs[0],o.inputs[0]);return x,g
if SHOT=="5":
    NF=180;W=np.load(SIM+"/geo.npz");LO,LA,H=W['LO'],W['LA'],W['H'];C=W['C'];KX,KY,VZ=8.83,10.,.00030;lo0,la0=89.,28.;RE=573.
    ux=lambda lo:(np.asarray(lo)-lo0)*KX;uy=lambda la:(np.asarray(la)-la0)*KY;cur=lambda x,y:-(x*x+y*y)/(2*RE)
    hs=lambda lo,la:map_coordinates(H,[(np.atleast_1d(la)-LA[0])/(LA[1]-LA[0]),(np.atleast_1d(lo)-LO[0])/(LO[1]-LO[0])],order=1,mode='nearest')*VZ
    m=Mat("Earth");a=m.N('ShaderNodeAttribute',attribute_name="col").outputs['Color'];sp=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];el=m.attr("el");n1=m.noise(1.6,9,.7);n2=m.noise(9.,6,.7)
    c=m.mix(m.math('MULTIPLY',m.smooth(n1,.35,.7),.35),a,m.N('ShaderNodeMix',{},data_type='RGBA',blend_type='MULTIPLY').outputs[2]) if False else a
    dt=m.math('ADD',.72,m.math('MULTIPLY',m.math('ADD',n1,n2),.30));vm=m.N('ShaderNodeVectorMath',{0:c,1:m.N('ShaderNodeCombineXYZ',{0:dt,1:dt,2:dt}).outputs[0]},operation='MULTIPLY').outputs[0]
    sn=m.math('MULTIPLY',m.smooth(m.math('ADD',el,m.math('MULTIPLY',m.math('SUBTRACT',n1,.5),1.6)),5.35,6.1),m.smooth(sp,.25,.55));c=m.mix(sn,vm,(.90,.94,.99));common.HAZE[:]=[.42,.62,.95,.75];em_=m.done(m.bsdf(c,.95,m.math('ADD',n2,m.noise(28.,6,.7)),.35,.05),200.)
    from numpy import s_
    def patch(lo,la,h,cc,mask=None,dz=0.):
        x=ux(lo);y=uy(la);h=np.maximum(h,0);xx,yy=np.meshgrid(x,y);o=grid_mesh("e",x,y,h*VZ+cur(xx,yy)-dz,mask,{'el':h/1000});g=cc.mean(-1,keepdims=True);cc=np.clip((g+(cc-g)*1.45)*1.26,0,1)**1.12
        if mask is not None:
            M=mask;q_=np.zeros_like(M);b_=M[:-1,:-1]|M[:-1,1:]|M[1:,1:]|M[1:,:-1];q_[:-1,:-1]|=b_;q_[:-1,1:]|=b_;q_[1:,1:]|=b_;q_[1:,:-1]|=b_;cc=cc[q_];g=g[q_]
        q=o.data.attributes.new("col",'FLOAT_COLOR','POINT');q.data.foreach_set("color",np.concatenate([cc,np.ones_like(g)],-1).astype(np.float32).ravel());o.data.materials.append(em_)
    G2=np.load(SIM+"/geo2.npz");LOf,LAf,Hf=G2['LOf'],G2['LAf'],G2['Hf'];patch(LOf,LAf,Hf,G2['Cf'])
    ins=lambda lo,la,m:((lo[None]>LOf[0]+m)&(lo[None]<LOf[-1]-m)&(la[:,None]>LAf[0]+m)&(la[:,None]<LAf[-1]-m));jj=lambda la:int(np.searchsorted(LA,la))
    for j0,j1,k in((0,jj(26.4)+1,3),(jj(26.4)-2,jj(30.4)+1,2),(jj(30.4)-3,len(LA),3)):patch(LO[::k],LA[j0:j1:k],H[j0:j1:k,::k],C[j0:j1:k,::k],~ins(LO[::k],LA[j0:j1:k],.03) if k==2 else None,.004)
    lc,ac=G2['LOc'],G2['LAc'];patch(lc,ac,G2['Hc'],G2['Cc'],~((lc[None]>LO[0]+.1)&(lc[None]<LO[-1]-.1)&(ac[:,None]>LA[0]+.1)&(ac[:,None]<LA[-1]-.1)),.03)
    hs0=hs;_ms=lambda lo,la:map_coordinates(Hf,[(np.atleast_1d(la)-LAf[0])/(LAf[1]-LAf[0]),(np.atleast_1d(lo)-LOf[0])/(LOf[1]-LOf[0])],order=1,mode='nearest')*VZ
    def hs(lo,la):
        lo,la=np.atleast_1d(lo),np.atleast_1d(la);i=(lo>LOf[0])&(lo<LOf[-1])&(la>LAf[0])&(la<LAf[-1]);return np.where(i,_ms(lo,la),hs0(lo,la))
    class River:
        def __init__(k,p,col,name):
            d=np.r_[0,np.cumsum(np.hypot(*(np.diff(p,axis=0)*[KX,KY]).T))];n=int(d[-1]/.12);q=np.linspace(0,d[-1],n);k.lo,k.la=np.interp(q,d,p[:,0]),np.interp(q,d,p[:,1]);k.len=d[-1];k.n=n;x,y=ux(k.lo),uy(k.la);h=hs(k.lo,k.la);k.P=np.stack([x,y,gaussian_filter(h,1.5)+cur(x,y)],1);t=np.gradient(k.P[:,:2],axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;k.N=np.stack([-t[:,1],t[:,0]],1);k.N=gaussian_filter(k.N,(2,0))
            i=np.arange(n*7).reshape(n,7);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);me=bpy.data.meshes.new(name);me.from_pydata(k.P.repeat(7,0).tolist(),[],F.tolist());a=me.attributes.new("u",'FLOAT','POINT');a.data.foreach_set("value",(q/k.len).repeat(7).astype(np.float32));me.polygons.foreach_set("use_smooth",np.ones(len(F),bool));k.o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(k.o)
            m=Mat(name);u=m.attr("u");k.pr=m.N('ShaderNodeValue');k.ph=m.N('ShaderNodeValue');on=m.math('LESS_THAN',u,k.pr.outputs[0]);w=m.math('FRACT',m.math('SUBTRACT',m.math('MULTIPLY',u,k.len/9.),k.ph.outputs[0]));w=m.math('POWER',w,5.);head=m.smooth(m.math('SUBTRACT',u,k.pr.outputs[0]),-4./k.len,0.)
            st=m.math('ADD',.85,m.math('ADD',m.math('MULTIPLY',w,3.),m.math('MULTIPLY',head,7.)));me.materials.append(m.done(m.N('ShaderNodeMixShader',{0:on,1:m.N('ShaderNodeBsdfTransparent').outputs[0],2:m.N('ShaderNodeEmission',{0:(*col,1),1:st}).outputs[0]}).outputs[0],None))
        def show(k,pr,ph,r):
            k.pr.outputs[0].default_value=pr;k.ph.outputs[0].default_value=ph;a=np.linspace(0,math.pi,7);co=k.P[:,None]+np.concatenate([k.N[:,None]*(np.cos(a)*r)[None,:,None],np.broadcast_to((np.sin(a)*r*.8+.02)[None,:,None],(k.n,7,1))],-1);setco(k.o,co.reshape(-1,3))
    KY_=River(W['kyi'],(1.,.06,.008),"kyi");YA=River(W['yar'],(.008,.25,1.),"yar")
    # dam in the Great Bend gorge (symbolic size)
    dlo,dla=95.02,28.98;i=int(np.argmin(np.hypot(YA.lo-dlo,YA.la-dla)));dp=YA.P[i];tn=YA.N[i];ang=math.atan2(tn[1],tn[0]);con=simple("Con",(.80,.79,.74),.7,None);root=bpy.data.objects.new("dam",None);bpy.context.collection.objects.link(root);root.location=dp;root.rotation_euler[2]=ang;root.scale=(.72,)*3
    for q in range(11):t=(q-5)/5;box("d",(t*1.0,.28*(1-t*t),.22),(.215,.16,.95-.25*abs(t)),con,-t*.5,par=root)
    wh=simple("Lab",(1,1,1),emit=1.5,haze=None);LB={}
    for t,(a,b),z_,sz in(("TIBET",(88.6,31.9),1.8,7.),("NEPAL",(86.75,27.0),1.6,4.4),("INDIA",(92.9,25.0),1.,5.6)):
        before=set(bpy.data.objects);x,y=float(ux(a)),float(uy(b));text(t,(x,y,float(hs(a,b)[0])+z_+cur(x,y)),sz,{'TIBET':wh,'NEPAL':simple('LN',(1,.13,.03),emit=2.6,haze=None),'INDIA':simple('LI',(.05,.36,1),emit=2.4,haze=None)}[t],(math.radians(52),0,0));LB[t]=[o for o in bpy.data.objects if o not in before]
    # glowing point where the flood began
    fb=simple("Bea",(1,.12,.02),emit=9,haze=None);fx,fy=float(ux(85.33)),float(uy(28.42));bpy.ops.mesh.primitive_uv_sphere_add(radius=1.,location=(fx,fy,float(hs(85.33,28.42)[0])+.6+cur(fx,fy)));bea=bpy.context.object;bea.data.materials.append(fb)
    cam=camera((0,0,9),(0,1,0),24,3000);cam.data.clip_start=.02;sky(36,300,.10,5.2,(1,.95,.87));x,g=world_mix((.02,.05,.13),1.);w=s.world.node_tree;lp=w.nodes.new('ShaderNodeLightPath');w.links.new(lp.outputs['Is Camera Ray'],x.inputs[0])
    gz=w.nodes.new('ShaderNodeSeparateXYZ');tc=w.nodes.new('ShaderNodeTexCoord');w.links.new(tc.outputs['Generated'],gz.inputs[0]);rp=w.nodes.new('ShaderNodeValToRGB');dip=w.nodes.new('ShaderNodeMath');dip.operation='ADD';w.links.new(gz.outputs[2],dip.inputs[0]);w.links.new(dip.outputs[0],rp.inputs[0]);e=rp.color_ramp.elements;e[0].position=0.;e[0].color=(.30,.52,.95,1);e[1].position=.24;e[1].color=(.004,.012,.045,1);k_=e.new(.07);k_.color=(.10,.25,.62,1);w.links.new(rp.outputs[0],g.inputs[0])
    KF=[0,30,62,82,150,180];P=track(KF,[(90.6,28.75,4.4),(92.6,28.75,4.0),(94.62,28.45,2.7),(94.75,28.1,4.4),(89.35,20.6,86),(89.3,20.2,89)],9,NF);A=track(KF,[(94.6,29.6,1.0),(95.1,29.5,.9),(95.05,29.05,1.1),(94.95,28.95,.9),(89.3,27.55,0),(89.3,27.55,0)],10,NF)
    def frame(f):
        p,a=P[f],A[f];X_=lambda q:(float(ux(q[0])),float(uy(q[1])),q[2]+float(cur(ux(q[0]),uy(q[1]))));look(cam,X_(p),X_(a),-.13*math.sin(min(f/75,1)*math.pi));far=ss((f-80)/60);dip.inputs[1].default_value=math.sin(math.atan(math.sqrt(2*p[2]/RE)))-.012;cam.data.lens=24-3*far
        for n in haze_nodes('HAZED'):n.inputs[1].default_value=-(95+720*far)
        YA.show(.44+.31*ss(f/58) if f<70 else .75+.26*ss((f-76)/62),f/30*1.6,.075+.42*far);KY_.show(1.02*ss((f-108)/46),f/30*1.6,.10+.42*far);bea.scale=(max(.001,.95*ss((f-98)/12)*(1+.18*math.sin(f*.35))),)*3
        for k,t0 in(("TIBET",92),("INDIA",118),("NEPAL",132)):
            for o in LB[k]:o.scale=(max(.001,ss((f-t0)/14)),)*3
elif SHOT=="6":
    NF=96;r=np.random.default_rng(31);ys=np.arange(-16,128,.17);DEP=78.;q=np.r_[np.linspace(6.9,0,115)**2*1.0,np.linspace(0,1,330)[1:]*DEP*-1];nt=115;ny,nq=len(ys),len(q);dep=np.clip(-q,0,None);qq=np.clip(q,0,None)
    st=.17;pn=lambda sc,a,b:_perlin(a,b,st/sc,r.uniform(0,6.28,(256,256)));cx=2.6*np.sin(ys/17)+1.1*np.sin(ys/6.1+1)+pn(3.,ny,ny)[0][:]*1.6+pn(.9,ny,ny)[0]*.45;dg=np.arange(nq)
    top=lambda x,y:.10*y+1.5*np.sin(x/13+1)*np.sin(y/19)+.45*np.sin(x/4.1+y/6.)+.16*np.sin(y/1.7+x/2.9)
    SH=[]
    for sg in(-1,1):
        big=np.abs(pn(9.,ny,nq))*2.6+pn(4.,ny,nq)*1.3;mid=np.abs(pn(1.6,ny,nq))*.75;fin=pn(.55,ny,nq)*.16;led=.30*np.sign(np.sin(dep/2.3+pn(20.,ny,nq)*4))*np.clip(pn(14.,ny,nq)+.35,0,1);Nw=(big*.55+mid+fin+led)*np.clip(dep/2.2,0,1)[None]*sg-0
        x0=cx[:,None]+sg*qq[None];z0=top(x0,ys[:,None])-dep[None]-.16*np.exp(-qq/.7)[None]*(dep==0)[None]+(pn(.8,ny,nq)*.05+pn(3.,ny,nq)*.12)*(dep==0)[None]
        i=np.arange(ny*nq).reshape(ny,nq);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1)
        if sg>0:F=F[...,::-1]
        F=F.reshape(-1,4);me=bpy.data.meshes.new("side");me.vertices.add(ny*nq);me.loops.add(F.size);me.loops.foreach_set("vertex_index",F.ravel().astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set("loop_start",np.arange(0,F.size,4,dtype=np.int32));me.polygons.foreach_set("use_smooth",np.ones(len(F),bool));me.update(calc_edges=True);a=me.attributes.new("dep",'FLOAT','POINT');a.data.foreach_set("value",np.broadcast_to(dep[None],(ny,nq)).astype(np.float32).ravel());o=bpy.data.objects.new("side",me);bpy.context.collection.objects.link(o);SH.append((o,sg,x0,z0,Nw))
    m=Mat("Ice");d=m.attr("dep");f=m.noise(.5,9,.65);g=m.noise(5.,8,.7);pz=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;lay=m.math('SINE',m.math('ADD',m.math('MULTIPLY',pz[2],4.2),m.math('MULTIPLY',f,9.)));dn=m.math('DIVIDE',m.math('ADD',d,m.math('MULTIPLY',m.math('SUBTRACT',f,.5),7.)),DEP)
    wl=m.ramp(dn,[(0.,(.86,.93,.97)),(.035,(.52,.80,.92)),(.14,(.13,.50,.78)),(.42,(.025,.22,.52)),(.9,(.003,.03,.11))]);wl=m.mix(m.math('MULTIPLY',m.smooth(lay,.55,1.),.35),wl,(.03,.14,.24));cr=m.smooth(m.math('ABSOLUTE',m.math('SUBTRACT',m.noise(.28,8,.6,dist=.8),.5)),.006,.0);wl=m.mix(m.math('MULTIPLY',cr,.16),wl,(.80,.93,1.))
    isw=m.smooth(d,.02,.5);col=m.mix(isw,m.mix(m.smooth(m.noise(.16,6,.6),.35,.7),(.70,.77,.86),(.86,.89,.93)),wl);sv=m.N('ShaderNodeVectorMath',{0:m.pos(),1:(.55,2.6,1.)},operation='MULTIPLY').outputs[0];bm=m.math('ADD',m.math('ADD',f,m.math('MULTIPLY',g,.35)),m.math('MULTIPLY',m.math('MULTIPLY',m.noise(1.1,8,.62,sv,.7),m.math('SUBTRACT',1.,isw)),2.4))
    mt=m.done(m.N('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':m.math('SUBTRACT',.75,m.math('MULTIPLY',isw,.55)),'Specular IOR Level':.5,'Emission Color':wl,'Emission Strength':m.math('MULTIPLY',isw,.16),'Normal':m.N('ShaderNodeBump',{'Height':bm,'Strength':.45,'Distance':.25}).outputs[0]}).outputs[0],None)
    for o,*_ in SH:o.data.materials.append(mt)
    fz=np.linspace(-30,140,60);fx_=np.linspace(-14,14,12);fo=grid_mesh('floor',fx_,fz,.10*np.meshgrid(fx_,fz)[1]-DEP*.86);fo.data.materials.append(simple('Abyss',(.002,.012,.04),.9,None))
    for yy_ in(-15.5,127.):box('cap',(0,yy_,.1*yy_-46),(40,.5,84),fo.data.materials[0])
    xb=np.linspace(-260,260,200);yb=np.linspace(-30,420,200);xx,yy=np.meshgrid(xb,yb);zb=top(xx,yy)-.9-np.clip((yy-128)/60,0,9)**2*1.5-np.clip((np.abs(xx)-44)/70,0,9)**2*3*0+np.clip(np.abs(xx)-44,0,300)*.05;far=grid_mesh("snowfar",xb,yb,zb,~((np.abs(xx)<44)&(yy>-13)&(yy<125)));far.data.materials.append(mt);common.HAZE[:]=[.60,.72,.90,.8];bd=backdrop(join=False);bd.location=(-100,-3300,-520)
    def width(f):
        tip=72-88*ss(f/40)**1.0 if f<40 else -40;W0=1.2+9.8*ss((f-14)/40)-2.6*ss((f-72)/24);return W0*np.clip((ys-tip)/46,0,1)**.8
    # bamboo marker with a red flag on the rim: the only human trace
    k0=int(np.argmin(np.abs(ys-15)));pole=bpy.data.objects.new("pole",None);bpy.context.collection.objects.link(pole);wood=simple("Bam",(.45,.28,.10),.6,None);rd=simple("RF",(.80,.02,.02),.7,None);tb=tube("pl",[(0,0,-.4),(0,0,2.3)],.022,wood);tb.parent=pole
    fl=grid_mesh("fl",np.linspace(0,.75,16),np.linspace(1.75,2.25,8),np.zeros((8,16)));fl.data.materials.append(rd);fl.parent=pole;fq=np.array([v.co[:] for v in fl.data.vertices])
    ic=rocks_collection("IceC",((.45,.68,.84),(.93,.97,1.)),None);n=1500;pt=r.uniform(24,90,n);py=r.uniform(2,44,n);pu=r.uniform(-.46,.46,n);ps_=np.minimum(.018*(1-r.random(n))**-.8,.65);pv=r.normal(0,.5,(n,3));CH=scatter("chunks",np.zeros((n,3)),np.zeros(n),ic,3.)
    fk=2600;ff=r.uniform(-1,1,(fk,3))*[5,16,30];fm=simple("Fleck",(1,1,1),.8,None);fc=bpy.data.collections.new("fc");me=bpy.data.meshes.new("fk");b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=1,radius=1);b.to_mesh(me);me.materials.append(fm);fc.objects.link(bpy.data.objects.new("fk",me));FK=scatter("fleck",np.zeros((fk,3)),r.uniform(.004,.016,fk),fc)
    cam=camera((0,-8,2),(0,50,2),20);cam.data.clip_start=.03;sky(47,28,.17,5.0,(1,.92,.80))
    cxs=gaussian_filter(cx,16);CX=lambda y:float(np.interp(y,ys,cxs));KF=[0,30,44,56,76,96];P=track(KF,[(-9,2.3),(4,2.5),(9,2.6),(11.5,-6),(15,-27),(18,-43)],4.5,NF);PI=track(KF,[(-9,),(-24,),(-62,),(-74,),(4,),(58,)],5.5,NF)
    def frame(f):
        w=width(f)
        for o,sg,x0,z0,Nw in SH:
            nar=1-.72*(dep/DEP)**1.25;x=x0+sg*w[:,None]*.5*nar[None]+Nw*np.clip(w/3.5,0,1)[:,None]*np.where(dep>0,1,0)[None];setco(o,np.stack([x,np.broadcast_to(ys[:,None],x.shape),z0],-1).reshape(-1,3))
        wk=w[k0];pole.location=(cx[k0]+wk/2+.9,ys[k0],float(top(cx[k0]+.9,ys[k0])));pole.rotation_euler=(.06*math.sin(f*.3),-.34*ss((f-30)/22)+sh(f,2,.02),0);c=fq.copy();c[:,2]=0;zz=fq[:,1];xx=fq[:,0];setco(fl,np.stack([xx,.10*np.sin(xx*9-f*.9)*xx/.4,zz],1))
        t=(f-pt)/30;on=t>0;ww=np.interp(py,ys,w);X3=np.interp(py,ys,cx)+pu*ww*.8+pv[:,0]*t*.6;Z3=top(X3,py)-4.6*t*t-.4*t;setco(CH,np.stack([X3,py+pv[:,1]*t*.6,Z3],1));setsc(CH,np.where(on&(ww>.8),ps_*np.minimum(1,ww/4),0))
        y,z=P[f];pi=math.radians(PI[f][0]);x=CX(y);L_=np.array([x+sh(f,0,.03),y,z+.10*y+sh(f,1,.03)]);d=np.array([CX(y+6)-x if abs(PI[f][0])<50 else (CX(y+6)-x)*.5,6*math.cos(pi),6*math.sin(pi)]);cc=(ff-[0,0,(f/30*6)])%(np.array([10,32,60]))-np.array([5,16,30]);setco(FK,cc+L_)
        dv=Vector(d).normalized();up=Vector((0,-math.sin(pi),math.cos(pi)));rt=dv.cross(up).normalized();up=rt.cross(dv);cam.location=L_;cam.rotation_euler=(Matrix((rt,up,-dv)).transposed()@Matrix.Rotation(.22*math.sin(ss((f-38)/58)*math.pi*1.0),3,'Z')).to_euler()
else:
    NF=125;K0,K1=22,118;p_=SIM+"/fill8.npz"
    if not os.path.exists(p_):W=np.load(SIM+"/water.npz");ks=list(range(K0,K1,3));np.savez(p_+".tmp.npz",h=W['h'][ks],v=W['v'][ks],d=W['dam'][130]);os.replace(p_+".tmp.npz",p_)
    W=np.load(p_);Hh,Vv=W['h'].astype(np.float32),W['v'].astype(np.float32);d=W['d'].astype(np.float32);zs=L("zscar.npy");common.HAZE[:]=[.66,.70,.78,.8]
    Xs,Ys,Z=fine_terrain(zs);D=up(gaussian_filter(d,.9),2);rr=np.random.default_rng(8);rough=gaussian_filter(rr.standard_normal(Z.shape),1.3)*2.4+gaussian_filter(rr.standard_normal(Z.shape),4)*12;Z2=Z+D+np.clip(D/6,0,1)*rough;dd=np.abs(Xs[None]-river_x(Ys)[:,None]);riv=gaussian_filter(np.clip((Z<bed(Ys)[:,None]+9)*np.clip((60-dd)/14,0,1),0,1).astype(np.float32),1.5);db=np.clip(D/3,0,1);tm=terrain_mat(9000)
    from scipy.ndimage import binary_erosion
    near=(Ys[:,None]>1480)&(Ys[:,None]<2350)&(dd<330);far=(~binary_erosion(near,iterations=4))&(Ys[:,None]>1450)
    for k,mk,dz in((1,near,0),(3,far,.8)):o=grid_mesh("t",Xs[::k],Ys[::k],Z2[::k,::k]-dz,mk[::k,::k],{'river':riv[::k,::k],'debris':db[::k,::k]});o.data.materials.append(tm)
    backdrop();gy,gx=np.gradient(gaussian_filter(Z,2),2.);sl=np.hypot(gx,gy);den=gaussian_filter(rr.standard_normal(Z.shape),18);den/=den.std();ok=(sl<1.5)&(Z>bed(Ys)[:,None]+10)&(Z<780+den*110)&(D<.5)&(den>-.9)&(Ys[:,None]>1480);j,i=np.nonzero(ok);q=rr.choice(len(j),min(55000,len(j)),False);j,i=j[q],i[q];scatter("trees",np.stack([Xs[i],Ys[j],Z2[j,i]-.8],1),rr.uniform(.55,1.25,len(q)),pine_collection(),.06)
    zat=lambda x,y:float(map_coordinates(Z2,[[y/2.*(Z2.shape[0]-1)/(2*NY-1) if False else (y-Ys[0])/(Ys[1]-Ys[0])],[(x-Xs[0])/(Xs[1]-Xs[0])]],order=1)[0])
    boulders(zs,d,16000,1.3,9,yr=(1480,2350));HY=1655.;HX=float(river_x(HY))+3;HZ=zat(HX,HY);bo_=bpy.data.objects["boulders"];q=np.empty(len(bo_.data.vertices)*3,np.float32);bo_.data.vertices.foreach_get("co",q);q=q.reshape(-1,3);z_=np.empty(len(q),np.float32);bo_.data.attributes['sc'].data.foreach_get("value",z_);cl=(np.abs(q[:,0]-HX+2)<17)&(q[:,1]>HY-48)&(q[:,1]<HY+9);z_=np.where(cl,np.minimum(z_,.9),z_);bo_.data.attributes['sc'].data.foreach_set("value",z_)
    # the house-size boulder, displaced finely because it fills the frame
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=7,radius=1);r=np.random.default_rng(77);pl=[(Vector(r.normal(size=3)).normalized(),r.uniform(.62,.9)) for _ in range(16)];from mathutils import noise as mn
    for v in b.verts:
        c=v.co.copy()
        for n_,d_ in pl:
            e=c.dot(n_)-d_
            if e>0:c-=n_*e*.93
        u=v.co.normalized();c+=u*(.05*mn.fractal(c*2.2,.8,2.1,6)+.018*mn.fractal(c*11,.7,2.1,4)-.03*max(0,1-abs(mn.noise(c*1.9+Vector((7,0,0))))*14));v.co=c
    me=bpy.data.meshes.new("hero");b.to_mesh(me);m=Mat("Hero");co_=m.N('ShaderNodeTexCoord').outputs['Object'];n1=m.noise(2.2,10,.68,co_);n2=m.noise(16.,9,.72,co_);n3=m.noise(70.,6,.7,co_);nz=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    c=m.mix(m.smooth(n1,.36,.64),(.15,.135,.12),(.38,.345,.30));c=m.mix(m.math('MULTIPLY',m.smooth(n2,.5,.72),.6),c,(.10,.09,.08));c=m.mix(m.math('MULTIPLY',m.smooth(m.math('ADD',nz,m.math('MULTIPLY',m.math('SUBTRACT',n2,.5),1.2)),.45,.85),.8),c,(.52,.46,.38));me.materials.append(m.done(m.bsdf(c,.92,m.math('ADD',n2,m.math('MULTIPLY',n3,.4)),.8,.35),9000))
    for q in me.polygons:q.use_smooth=True
    he=bpy.data.objects.new("hero",me);bpy.context.collection.objects.link(he);he.scale=(13,12,11.5);he.rotation_euler=(.3,.5,1.9);he.location=(HX,HY,HZ+6.5)
    # torn prayer-flag rope caught under it
    ws=simple("Rope",(.55,.50,.42),.8);FLG=[];cols=[(.03,.13,.55),(.85,.85,.82),(.62,.02,.03),(.02,.30,.09),(.85,.58,.03)];fm=[simple("pf%d"%k,c_,.8) for k,c_ in enumerate(cols)];A0=np.array([HX-9.5,HY-8.5,HZ+10.5]);A1=np.array([HX+15,HY-15,zat(HX+15,HY-15)+2.2]);rp=lambda t:A0*(1-t)+A1*t-np.array([0,0,3.2])*4*t*(1-t)*.8
    tube("rope",[tuple(rp(t)) for t in np.linspace(0,1,40)],.035,ws)
    for k,t in enumerate(np.linspace(.05,.95,19)):
        if k in(4,11,12):continue
        o=grid_mesh("pf",np.linspace(0,1,10),np.linspace(0,1,10),np.zeros((10,10)));o.data.materials.append(fm[k%5]);FLG.append((o,rp(t-.017),rp(t+.017),k))
    cam=camera((0,0,0),(0,1,0),20);warm=sky(50,300,.34,6.0,(1.,.86,.68));mx,g=world_mix((.62,.52,.40),.75);sun=bpy.data.lights["Sun"] if "Sun" in bpy.data.lights else None
    KF=[0,30,64,96,125];P=track(KF,[(-6,-33,5.0),(-5,-31,6.5),(-4,-18,34),(0,38,88),(2,84,118)],9,NF);A=track(KF,[(1,0,8.),(1,0,10.),(0,40,12.),(4,330,22),(6,430,18)],10,NF);wo=None;HN=haze_nodes('HAZED');HE=haze_nodes('HAZEE');u0=np.linspace(0,1,10);uu,vv=np.meshgrid(u0,u0)
    def frame(f):
        global wo
        a=ss(f/66);k=math.exp(math.log(16)*(1-a)+math.log(9000)*a);c=np.array([.72,.60,.46,.62])*(1-a**3)+np.array([.66,.70,.78,.8])*a**3
        for n in HN:n.inputs[1].default_value=-k*(1.7 if n.id_data.name.startswith('x') else 1)
        for n in HE:n.inputs[0].default_value=(*c[:3],1);n.inputs[1].default_value=c[3]
        mx.inputs[0].default_value=1-ss((f-30)/42);g.inputs[0].default_value=(.72,.60,.46,1);g.inputs[1].default_value=.62
        if wo:bpy.data.objects.remove(wo)
        q=min(f/NF*1.0,1)*(len(Hh)-1.001);i=int(q);t=q-i;h=Hh[i]*(1-t)+Hh[i+1]*t;v=Vv[i]*(1-t)+Vv[i+1]*t;mk=(Y[:,None]>1480);wo=water(zs+d,np.where(mk,h,0),v,.10)
        for n in [n for m_ in wo.data.materials for n in m_.node_tree.nodes if n.name.startswith('FLOW')]:n.inputs[1].default_value=(0,f/30*3,0)
        for o,p0,p1,kk in FLG:
            w=uu*0;pp=p0[None,None]*(1-uu[...,None])+p1[None,None]*uu[...,None];wv=np.sin(vv*4+uu*3-f*.55+kk)*.28*(1-vv);pp=pp+np.stack([wv*.4,-wv-.45*(1-vv),-(1-vv)*.95],-1);setco(o,pp.reshape(-1,3))
        o_=np.array([HX,HY,HZ]);look(cam,P[f]+o_+[sh(f,0,.06),0,sh(f,1,.06)],A[f]+o_,.06*math.sin(f/40))
os.makedirs(out,exist_ok=True)
for f in range(f0,min(f1,NF),fs):
    p=f"{out}/f{f:04d}.png"
    if os.path.exists(p):continue
    _a=time.time();frame(f);_b=time.time();render(p);print("FRAME",f,"prep %.1f render %.1f"%(_b-_a,time.time()-_b),flush=True)
