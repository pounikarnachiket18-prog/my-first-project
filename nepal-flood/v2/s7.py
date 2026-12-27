"""Shot 7: a hidden meltwater channel inside the glacier, opening towards the lake."""
from macro import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);s.cycles.max_bounces=3;NF=90;r=np.random.default_rng(8);LEN=64.;cx=lambda y:1.7*np.sin(y*.13)+.7*np.sin(y*.31+1);cz=lambda y:.5*np.sin(y*.17+2)-.045*y;R0=lambda y:1.55+.35*np.sin(y*.23+.5)+.2*np.sin(y*.61)+2.2*np.clip((y-52)/12,0,1)**2
ny,nt=1400,420;ys=np.linspace(-4,LEN,ny);th=np.linspace(0,2*np.pi,nt,endpoint=False);TH,YY=np.meshgrid(th,ys);dy=ys[1]-ys[0]
def tile(sc,asp=1.):
    n=_perlin(ny,nt+80,dy/sc,r.uniform(0,6.283,(256,256)));m=n[:,:nt].copy();w=np.linspace(0,1,80)[None];m[:,:80]=n[:,:80]*w+n[:,nt:nt+80]*(1-w);return m
# scalloped, polished walls (flowing water cuts these cups into the ice)
from scipy.spatial import cKDTree
ns=5200;py,pt=r.uniform(-4.5,LEN+.5,ns),r.uniform(0,2*np.pi,ns);tr=cKDTree(np.concatenate([np.stack([py,np.cos(pt)*1.7,np.sin(pt)*1.7],1)]));d,_=tr.query(np.stack([YY.ravel(),np.cos(TH.ravel())*1.7,np.sin(TH.ravel())*1.7],1),k=2);cup=(d[:,1]-d[:,0]).reshape(YY.shape);cup=np.clip(cup/.32,0,1)
rad=R0(YY)*(1+.10*np.cos(TH*2+YY*.2))+tile(3.)*.55+tile(1.1)*.18+cup*.13-.03*np.abs(tile(.35));V=np.stack([cx(YY)+np.cos(TH)*rad,YY,cz(YY)+np.sin(TH)*rad*.92],-1).reshape(-1,3);i=np.arange(ny*nt).reshape(ny,nt);j=np.roll(i,-1,1);F=np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4)
me=bpy.data.meshes.new("ice");me.vertices.add(len(V));me.vertices.foreach_set("co",V.astype(np.float32).ravel());me.loops.add(F.size);me.loops.foreach_set("vertex_index",F.ravel().astype(np.int32));me.polygons.add(len(F));me.polygons.foreach_set("loop_start",np.arange(0,F.size,4,dtype=np.int32));me.polygons.foreach_set("use_smooth",np.ones(len(F),bool));me.update(calc_edges=True);ic=bpy.data.objects.new("ice",me);bpy.context.collection.objects.link(ic)
a=me.attributes.new("cup",'FLOAT','POINT');a.data.foreach_set("value",cup.astype(np.float32).ravel())
m=Mat("BlueIce");cu=m.attr("cup");p=m.pos();n1=m.noise(.55,5,.62,p,.6);n2=m.noise(5.,4,.65,p);py_=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs;ban=m.smooth(m.math('SINE',m.math('ADD',m.math('MULTIPLY',py_[2],5.),m.math('ADD',m.math('MULTIPLY',py_[1],1.3),m.math('MULTIPLY',n1,7.)))),.72,1.)
c=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.75),m.math('MULTIPLY',cu,.28)),[(.25,(.006,.07,.20)),(.5,(.03,.26,.50)),(.72,(.16,.58,.78)),(.92,(.62,.90,.98))]);c=m.mix(m.math('MULTIPLY',ban,.40),c,(.03,.05,.07));bub=m.smooth(n2,.62,.74);c=m.mix(m.math('MULTIPLY',bub,.35),c,(.85,.95,1.))
gl=m.math('ADD',.05,m.math('MULTIPLY',m.smooth(py_[1],20.,60.),.42));mt=m.done(m.N('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.10,'Specular IOR Level':.65,'Coat Weight':.6,'Coat Roughness':.03,'Emission Color':c,'Emission Strength':gl,'Normal':m.N('ShaderNodeBump',{'Height':n2,'Strength':.25,'Distance':.03}).outputs[0]}).outputs[0],None);me.materials.append(mt);mt.cycles.emission_sampling='NONE'
wx=np.linspace(-3.4,3.4,150);wy=np.linspace(-4,LEN,1500);WX,WY=np.meshgrid(wx,wy);wz=_perlin(1500,150,(wy[1]-wy[0])/.55,r.uniform(0,6.28,(256,256)))*.09+_perlin(1500,150,(wy[1]-wy[0])/.2,r.uniform(0,6.28,(256,256)))*.03;wa=grid_mesh("stream",wx,wy,wz+0);co=np.stack([WX+cx(WY),WY,cz(WY)-.80+wz],-1).reshape(-1,3);setco(wa,co)
w=Mat("Melt");fv=w.N('ShaderNodeVectorMath',{0:w.N('ShaderNodeVectorMath',{0:w.pos(),1:(1.6,.5,1.)},operation='MULTIPLY').outputs[0]},operation='ADD');fv.name='FLOW';f1_=w.noise(2.2,4,.65,fv.outputs[0],1.);f2_=w.noise(3.,5,.75,fv.outputs[0],1.8);fo=w.math('MULTIPLY',w.smooth(f2_,.57,.70),.8);g=w.bsdf((.012,.16,.24),.03,f1_,.55,.10,spec=.9);wa.data.materials.append(w.done(w.N('ShaderNodeMixShader',{0:fo,1:g,2:w.bsdf((.80,.94,.98),.45)}).outputs[0],None))
pano_world(0,1.15,math.radians(200))
def lamp(loc,e,col,sz):l=bpy.data.lights.new("l",'POINT');l.energy=e;l.color=col;l.shadow_soft_size=sz;o=bpy.data.objects.new("l",l);bpy.context.collection.objects.link(o);o.location=loc;return o
HL=lamp((0,0,0),60,(.70,.90,1.),.3);[lamp((cx(y),y,cz(y)+.9),e,c,.35) for y,e,c in((17,240,(.25,.72,1.)),(33,330,(.45,.85,1.)),(47,520,(.80,.95,1.)),(59,1400,(1.,.93,.80)))]
cam=camera((0,0,0),(0,1,0),17,3000);cam.data.clip_start=.03;Yc=np.interp(np.arange(NF),[0,20,60,90],[0,7,28,51]);Yc=gaussian_filter(Yc,4,mode='nearest')
def frame(f):
    y=Yc[f];q=lambda y,h:np.array([cx(y),y,cz(y)+h]);p=q(y,.12+.10*math.sin(f*.09));look(cam,p+[.25*math.sin(f*.06),0,0],q(y+5.,.02),.42*math.sin(f*.055));HL.location=p+[.2,.4,.5]
    for n in wa.data.materials[0].node_tree.nodes:
        if n.name.startswith('FLOW'):n.inputs[1].default_value=(0,-f/30*2.4,0)
def post(rgb,z,c,Rm,fl,f):
    a=(1-np.exp(-np.minimum(z,90)/70.))[...,None];rgb=rgb*(1-a)+np.array([.25,.62,.85])*.55*a;k=ss((6-f)/6);w=ss((f-80)/10);return (rgb*(1-k)+np.array([.10,.42,.62])*1.1*k)*(1-w)+np.array([.9,.95,1.])*1.6*w,dict(expo=.25,sat=1.10,con=1.10,bloom=.25)
loop(frame,post,NF,cam)
