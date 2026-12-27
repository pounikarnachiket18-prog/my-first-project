"""One function per shot. usage: shots.py <shot> <out.png> [pct] [spp]"""
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from common import *
import bmesh
from terrain import _perlin
DUSTGLOW=.0;DUSTCOL=(.985,.98,.97,1)
ASSET=os.path.join(os.path.dirname(__file__),"..","assets")
L=lambda f:np.load(SIM+"/"+f)
def riverflow():
    w=L("river0.npy");return w,np.stack([w*0,np.where(w>.1,6,0)])
def simple(name,col,rough=.8,haze=9000,emit=0,**k):
    m=Mat(name);return m.done(m.bsdf(col,rough,**({'Emission Color':(*col[:3],1),'Emission Strength':emit} if emit else {}),**k),haze)
def box(name,loc,size,mat,rot=0,par=None):
    me=bpy.data.meshes.new(name);b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=size,verts=b.verts);b.to_mesh(me)
    o=bpy.data.objects.new(name,me);me.materials.append(mat);o.location=loc;o.rotation_euler[2]=rot;bpy.context.collection.objects.link(o)
    if par:o.parent=par
    return o
def tube(name,pts,r,mat,cyc=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(*q,1)
    o=bpy.data.objects.new(name,c);c.materials.append(mat);bpy.context.collection.objects.link(o);return o
def text(s,loc,size,mat,rot=(0,0,0)):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.size=size;c.align_x='CENTER';c.extrude=size*.03;o=bpy.data.objects.new(s,c);o.location=loc;o.rotation_euler=rot;c.materials.append(mat);bpy.context.collection.objects.link(o);o.visible_shadow=False;return o
# ---------------------------------------------------------------- valley shots
def s02_valley():
    valley(L("terrain.npy"));water(L("terrain.npy"),*riverflow(),0.)
    camera((river_x(150)-60,150,260),(270,2100,520),24);sky()
def concrete_dam(z,y0,mode):
    """arch dam; mode 'solid' or 'dissolve'"""
    m=Mat("Conc");p=m.pos();n=m.noise(.05,8,.65);f=m.noise(.6,6,.7);c=m.mix(n,(.36,.355,.34),(.60,.59,.56))
    sx=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs
    st=m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',sx[0],.12),1:0.,2:m.math('MULTIPLY',sx[2],.008)}).outputs[0];c=m.mix(m.math('MULTIPLY',m.smooth(m.noise(1.,6,.6,st),.5,.7),.5),c,(.17,.165,.155))
    li=m.math('FRACT',m.math('DIVIDE',sx[2],9.));lx=m.math('FRACT',m.math('DIVIDE',sx[0],16.));j=m.math('MAXIMUM',m.math('LESS_THAN',li,.05),m.math('LESS_THAN',lx,.025))
    c=m.mix(m.math('MULTIPLY',j,.45),c,(.12,.12,.12));sh=m.bsdf(c,.85,f,.3,.3)
    if mode=='dissolve':
        d=m.math('ADD',m.math('MULTIPLY',m.noise(.03,9,.7),1.),m.math('MULTIPLY',m.math('SUBTRACT',sx[2],180.),-.0016))
        edge=m.smooth(d,.53,.565);cut=m.math('GREATER_THAN',d,.53)
        em=m.N('ShaderNodeEmission',{0:(1.,.28,.05,1),1:9.}).outputs[0]
        sh=m.N('ShaderNodeMixShader',{0:edge,1:em,2:sh}).outputs[0]
        sh=m.N('ShaderNodeMixShader',{0:cut,1:m.N('ShaderNodeBsdfTransparent').outputs[0],2:sh}).outputs[0]
    mt=m.done(sh,9000);x0=river_x(y0);H=bed(y0)+150;zb=bed(y0)-8;v=[];f=[]
    A=np.linspace(-1,1,81);R=330;prof=[(0,1),(9,1),(9,.96),(16,.7),(24,.4),(30,0)]           # downstream thickness, height frac
    for a in A:
        th=a*1.05;x=x0+R*math.sin(th);yy=y0+R*math.cos(th)-R*.75
        for t,h in prof:v.append((x+(-math.sin(th))*t,yy-math.cos(th)*t,zb+(H-zb)*h))
    k=len(prof)
    for i in range(len(A)-1):
        for q in range(k-1):f.append((i*k+q,(i+1)*k+q,(i+1)*k+q+1,i*k+q+1))
    me=bpy.data.meshes.new("dam");me.from_pydata(v,[],f);me.materials.append(mt);o=bpy.data.objects.new("dam",me);bpy.context.collection.objects.link(o)
    for a in A[::2]:                                                      # crest piers and parapet
        th=a*1.05;x=x0+(R-10)*math.sin(th);yy=y0+(R-10)*math.cos(th)-R*.75;box("pier",(x,yy,H+3),(3,7,8),mt,-th)
    for r,h in((R-13,8),(R+1,8)):tube("rail",[(x0+r*math.sin(a*1.05),y0+r*math.cos(a*1.05)-R*.75,H+h) for a in A],1.5,mt)
    for a in(-.16,-.05,.06,.17):                                            # spill gates
        th=a*1.05;x=x0+(R-26)*math.sin(th);yy=y0+(R-26)*math.cos(th)-R*.75;box("gate",(x,yy,zb+(H-zb)*.55),(11,16,20),mt,-th)
    if mode=='dissolve':
        r=np.random.default_rng(4);e=simple("Ember",(1,.3,.05),emit=14,haze=None);col=bpy.data.collections.new("emb")
        me=bpy.data.meshes.new("em");b=bmesh.new();bmesh.ops.create_cube(b,size=1);b.to_mesh(me);me.materials.append(e);col.objects.link(bpy.data.objects.new("em",me))
        n=1500;t=r.uniform(-1,1,n);p=np.stack([x0+R*np.sin(t*.8)+r.normal(0,8,n),y0+R*np.cos(t*.8)-R*.75-r.exponential(26,n),zb+r.uniform(.35,1.35,n)*(H-zb)],1);scatter("embers",p,r.uniform(.3,1.1,n),col,3.)
def s03_rumour(mode='solid'):
    z=L("terrain.npy");valley(z);h,v=riverflow();water(z,h,v,0.);concrete_dam(z,1500,mode)
    camera((river_x(700)-15,760,150),(river_x(1500)+5,1500,205),25);sky()
def s04_fake():s03_rumour('dissolve')
DUSTECOL=(1.,.93,.84,1)
def volume_from_mesh(src,lo,hi,dims,cells):
    nx,ny,nz=dims;cell,_,hz=cells
    m=Mat("Dust");vi=m.N('ShaderNodeAttribute',attribute_name="density").outputs['Fac']
    vs=m.N('ShaderNodeVolumePrincipled',{'Color':DUSTCOL,'Density':m.math('MULTIPLY',vi,.13),'Anisotropy':.25,'Emission Color':DUSTECOL,'Emission Strength':m.math('MULTIPLY',vi,.13*DUSTGLOW)});m.L(vs.outputs[0],m.out.inputs['Volume'])
    g=bpy.data.node_groups.new("dust",'GeometryNodeTree');g.interface.new_socket("G",in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket("G",in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N_=g.nodes.new;K=g.links.new;ou=N_('NodeGroupOutput');vc=N_('GeometryNodeVolumeCube');vc.inputs['Min'].default_value=lo;vc.inputs['Max'].default_value=hi
    for s_,n_ in zip('XYZ',(nx,ny,nz)):vc.inputs['Resolution '+s_].default_value=n_
    po=N_('GeometryNodeInputPosition');sp=N_('ShaderNodeSeparateXYZ');K(po.outputs[0],sp.inputs[0])
    def mt(op,a,b):
        x=N_('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:K(v,x.inputs[i])
        return x.outputs[0]
    ix=[mt('ROUND',mt('DIVIDE',mt('SUBTRACT',sp.outputs[i],float(lo[i])),c),0.) for i,c in enumerate((cell,cell,hz))]
    idx=mt('ADD',ix[0],mt('MULTIPLY',nx,mt('ADD',ix[1],mt('MULTIPLY',ny,ix[2]))))
    oi=N_('GeometryNodeObjectInfo');oi.inputs[0].default_value=src;at=N_('GeometryNodeInputNamedAttribute');at.data_type='FLOAT';at.inputs[0].default_value="d"
    si=N_('GeometryNodeSampleIndex');si.data_type='FLOAT';si.domain='POINT';K([o for o in oi.outputs if o.name=='Geometry'][0],si.inputs['Geometry']);K([o for o in at.outputs if o.enabled][0],[i for i in si.inputs if i.name=='Value' and i.enabled][0])
    ti=N_('FunctionNodeFloatToInt');K(idx,ti.inputs[0]);K(ti.outputs[0],si.inputs['Index']);K([o for o in si.outputs if o.enabled][0],vc.inputs['Density'])
    sm=N_('GeometryNodeSetMaterial');sm.inputs['Material'].default_value=m.m;K(vc.outputs[0],sm.inputs[0]);K(sm.outputs[0],ou.inputs[0])
    me=bpy.data.meshes.new("dustm");me.from_pydata([(0,0,0)],[],[]);me.materials.append(m.m);o=bpy.data.objects.new("dust",me);bpy.context.collection.objects.link(o);md=o.modifiers.new("g",'NODES');md.node_group=g
def dust(k,zs,cell=10.):
    """airborne dust from the last seconds of the slide, as a density grid"""
    q=np.load(SIM+"/slide.npz");H=q['h'][:k+1].astype(np.float32);V=q['v'][:k+1].astype(np.float32);st=int(cell/CELL*1.0) or 1
    st=3;cell=CELL*st;zz=zs[::st,::st];ny,nx=zz.shape;nz=60;z0=0.;hz=12.;R=np.arange(nz)*hz+z0
    D=np.zeros((nz,ny,nx),np.float32)
    r=np.random.default_rng(2);N=np.zeros_like(D);am=1.
    for sc in(260,140,75,42):
        g=r.standard_normal((40,64,64)).astype(np.float32);c=np.meshgrid((R-k*6.)/sc,np.arange(ny)*cell/sc,np.arange(nx)*cell/sc,indexing='ij')
        N+=am*np.abs(map_coordinates(g,c,order=3,mode='grid-wrap'));am*=.66
    NN=np.clip(N/N.mean(),.15,2.6)
    for a in range(0,min(k,90),3):
        j=k-a;age=a*.5;E=np.minimum(H[j],14)*np.clip(V[j]-10,0,60)/300
        E=gaussian_filter(E,2.+a*.16)[::st,::st]*math.exp(-age/22);top=20+age*8.5
        gz=gaussian_filter(zz,1.5+a*.03);u=(R[:,None,None]-gz[None])/(top*NN);D+=E[None]*np.clip(1-u,0,1)**.7*(u>-.6)
    D=np.clip(D*2.6-.10-.35*np.clip(1.15-NN,0,1),0,1.2)
    ys,xs=np.nonzero(D.max(0)>.01);z_=np.nonzero(D.max((1,2))>.01)[0]
    y0,y1,x0,x1=max(ys.min()-1,0),ys.max()+2,max(xs.min()-1,0),xs.max()+2;D=D[:z_.max()+2,y0:y1,x0:x1]
    nz,ny,nx=D.shape;me=bpy.data.meshes.new("dg");me.vertices.add(D.size);a=me.attributes.new("d",'FLOAT','POINT');a.data.foreach_set("value",D.ravel().copy())
    src=bpy.data.objects.new("dg",me);bpy.context.collection.objects.link(src);src.hide_render=True
    lo=np.array([X[0]+x0*cell,Y[0]+y0*cell,z0]);hi=lo+np.array([(nx-1)*cell,(ny-1)*cell,(nz-1)*hz])
    volume_from_mesh(src,lo,hi,(nx,ny,nz),(cell,cell,hz))
    c=bpy.context.scene.cycles;c.volume_step_rate=2.;c.volume_max_steps=160;c.volume_bounces=5;c.max_bounces=8
def boulders(zs,h,n,smin=1.5,smax=9,seed=0,thr=2,yr=None):
    r=np.random.default_rng(seed);m=h>thr
    if yr:m=m&(Y[:,None]>yr[0])&(Y[:,None]<yr[1])
    jj,ii=np.nonzero(m);k=r.choice(len(jj),min(n,len(jj)*3));s=smin*(1-r.random(len(k)))**-.62;s=np.minimum(s,smax)
    p=np.stack([X[ii[k]]+r.uniform(-2,2,len(k)),Y[jj[k]]+r.uniform(-2,2,len(k)),(zs+h)[jj[k],ii[k]]+s*.15],1);scatter("boulders",p,s,rocks_collection(),3.)
def s07_slide(k=46):
    zs=L("zscar.npy");h=np.load(SIM+"/slide.npz")['h'][k].astype(np.float32);valley(zs,h);w,v=riverflow();water(zs,np.where(h>1,0,w),v,0.);boulders(zs,h,9000);dust(k,zs)
    camera((river_x(1050)-150,1000,420),(330,1850,430),24);sky()
def damstate(k=-1):
    W=np.load(SIM+"/last.npz");return L("zscar.npy"),W['dam'].astype(np.float32),W['h'].astype(np.float32),W['v'].astype(np.float32)
def s08_dam():
    zs,d,h,v=damstate();valley(zs,d);water(zs+d,h,v,.12);boulders(zs,d,14000,1.6,11)
    camera((river_x(1350)-70,1330,330),(river_x(1950)+10,1960,150),26);sky()
def s10_flood():
    W=np.load(SIM+"/pick.npz");zs=L("zscar.npy");d=W['dam'].astype(np.float32);h=W['h'].astype(np.float32);v=W['v'].astype(np.float32)
    y=float(W['front']);valley(zs,d);water(zs+d,h,v,np.full_like(h,.97));boulders(zs+d,h,420,.8,3.2,yr=(y-10,y+260))
    camera((river_x(y-120)+14,y-120,bed(y-120)+40),(river_x(y+90),y+90,bed(y)+34),24);sky()
def s09_cutaway():
    zs,d,h,v=damstate();cx=np.array([int(np.argmin(abs(X-river_x(y)))) for y in Y]);k=2
    Xs,Ys,Z=fine_terrain(zs);D=up(d);rr=np.random.default_rng(8);Z2=Z+D+np.clip(D/6,0,1)*gaussian_filter(rr.standard_normal(Z.shape),1.3)*2.4
    mk=(Xs[None]<river_x(Ys)[:,None]+3);dd=np.abs(Xs[None]-river_x(Ys)[:,None]);riv=((Z<bed(Ys)[:,None]+9)&(dd<55)).astype(np.float32)
    o=grid_mesh("terrain",Xs,Ys,Z2,mk,{'river':riv,'debris':np.clip(D/3,0,1)});o.data.materials.append(terrain_mat(9000));backdrop()
    j=np.arange(NY);g=zs[j,cx];t=g+d[j,cx];w=t+np.where(h[j,cx]>.3,h[j,cx],0)
    lv=np.where(h[j,cx]>.3,w,-1);pk=int(np.argmax(np.where((Y>1500)&(Y<2300),d[j,cx],0)));lake=(Y>Y[pk]-40)&(h[j,cx]>1.);w=np.where(lake,w,t)
    def curtain(name,lo,hi,mat,mask,off=0.):
        n=40;V=[];F=[];ys=np.nonzero(mask)[0]
        P=np.zeros((n,len(ys),3))
        for q in range(n):P[q,:,0]=river_x(Y[ys])+off;P[q,:,1]=Y[ys];P[q,:,2]=lo[ys]+(hi[ys]-lo[ys])*q/(n-1)
        i=np.arange(n*len(ys)).reshape(n,-1);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        me=bpy.data.meshes.new(name);me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist());me.materials.append(mat);ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);return ob
    m=Mat("Bedrock");s=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;st=m.N('ShaderNodeCombineXYZ',{0:0.,1:m.math('MULTIPLY',s[1],.012),2:m.math('MULTIPLY',s[2],.09)}).outputs[0]
    n=m.noise(1.,9,.65,st,.8);bm=m.done(m.bsdf(m.ramp(n,[(.3,(.05,.042,.038)),(.5,(.15,.12,.10)),(.7,(.27,.22,.18))]),.95,n,.8,6.),None)
    m=Mat("Fill");vo=m.N('ShaderNodeTexVoronoi',{'Scale':.16,'Vector':m.pos()},feature='F1');vd=m.N('ShaderNodeTexVoronoi',{'Scale':.16,'Vector':m.pos()},feature='DISTANCE_TO_EDGE').outputs[0]
    v2=m.N('ShaderNodeTexVoronoi',{'Scale':.6,'Vector':m.pos()},feature='F1');cr=m.N('ShaderNodeSeparateColor',{0:vo.outputs[1]}).outputs
    c=m.mix(cr[0],(.20,.17,.14),(.44,.40,.35));c=m.mix(m.math('GREATER_THAN',cr[1],.84),c,(.70,.80,.88));sm=m.mix(m.N('ShaderNodeSeparateColor',{0:v2.outputs[1]}).outputs[0],(.10,.075,.055),(.24,.19,.14));c=m.mix(m.smooth(vd,.05,.11),sm,c)
    wet=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs[1];c=m.mix(m.math('MULTIPLY',m.smooth(wet,1870.,2010.),.55),c,(.03,.09,.12));fm=m.done(m.bsdf(c,.8,m.smooth(vd,0.,.2),.8,3.),None)
    m=Mat("LakeCut");s=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;top=float(np.median(w[lake]));dp=m.smooth(s[2],top-55,top)
    c=m.mix(dp,(.004,.05,.10),(.06,.42,.50));ca=m.math('MULTIPLY',m.smooth(m.noise(.05,5,.6,dist=2.),.5,.72),.35);c=m.mix(ca,c,(.35,.75,.8))
    lm=m.done(m.bsdf(c,.15,**{'Emission Color':c,'Emission Strength':.55}),None)
    al=(Y>900)&(Y<3400);curtain("bed",g-420,g,bm,al);curtain("fill",g,t,fm,al&(d[j,cx]>.4),1.5);curtain("lake",t-1,w+.6,lm,al&lake,7.)
    water(zs+d,np.where(mk[::1,::1][:NY*2:2,:NX*2:2],h,0),v*.3,.05)
    r=np.random.default_rng(3);gm=simple("Seep",(.10,.55,.75),emit=1.6,haze=None);yy0=Y[pk]                    # seepage threads
    yy0=1960.;yu=yy0+75;yd=yy0-130
    for q in range(7):
        ys=np.linspace(yu-r.uniform(0,30),yd+r.uniform(0,60),60);gi=np.interp(ys,Y,g);ti=np.interp(ys,Y,t);f0=.10+.07*q
        zz=gi+(ti-gi)*np.clip(f0-.10*np.linspace(0,1,60)*q/3+.035*np.sin(ys/9+q*2)+.02*np.sin(ys/3.7+q),.03,.9);tube("seep",[(river_x(a)+2.6,a,b) for a,b in zip(ys,zz)],.38,gm)
    base=float(np.interp(yy0,Y,g));ex=2.1                       # cutaway: vertical scale exaggerated so the layers read
    for ob in list(bpy.context.collection.objects):
        if ob.type in('MESH','CURVE'):ob.scale[2]=ex
    camera((river_x(yy0)+760,yy0-10,base*ex+260),(river_x(yy0),yy0,base*ex+95),46);sky(48,120)
# ---------------------------------------------------------------- village
def house(x,y,z,rot,r,mats):
    e=bpy.data.objects.new("H",None);bpy.context.collection.objects.link(e);e.location=(x,y,z);e.rotation_euler[2]=rot
    w,d,h=r.uniform(7.5,10),r.uniform(5.5,7),r.choice([5.4,5.4,8.1]);wall,trim,win,roofs,wood=mats
    box("w",(0,0,h/2-1),(w,d,h+2),wall[r.choice(3,p=[.5,.36,.14])],par=e);box("plinth",(0,0,-.3),(w+.9,d+.9,1.4),wall[0],par=e)
    rf=roofs[r.integers(len(roofs))];o=.9;v=[(-w/2-o,-d/2-o,h-.35),(w/2+o,-d/2-o,h-.35),(w/2+o,0,h+1.9),(-w/2-o,0,h+1.9),(-w/2-o,d/2+o,h-.35),(w/2+o,d/2+o,h-.35)]
    v+=[(a,b,c+.18) for a,b,c in v];me=bpy.data.meshes.new("r");me.from_pydata(v,[],[(0,1,2,3),(3,2,5,4),(6,9,8,7),(9,10,11,8),(0,6,7,1),(4,5,11,10),(1,7,8,2),(2,8,11,5),(0,3,9,6),(3,4,10,9)]);me.materials.append(rf)
    ro=bpy.data.objects.new("roof",me);bpy.context.collection.objects.link(ro);ro.parent=e
    me=bpy.data.meshes.new("g");me.from_pydata([(s*w/2,-d/2,h-.3) for s in(1,-1)]+[(s*w/2,d/2,h-.3) for s in(1,-1)]+[(s*w/2,0,h+1.8) for s in(1,-1)],[],[(0,2,4),(1,5,3)]);me.materials.append(wall[1]);go=bpy.data.objects.new("g",me);bpy.context.collection.objects.link(go);go.parent=e
    for fl in range(int(h//2.7)):
        for a in(-.3,0,.3):
            for s in(-1,1):
                if fl==0 and a==0:box("door",(0,s*d/2,1.0),(1.2,.16,2.1),wood,par=e);continue
                box("fr",(a*w,s*d/2,1.6+fl*2.7),(1.45,.22,1.5),wood,par=e);box("wi",(a*w,s*(d/2+.1),1.6+fl*2.7),(1.0,.1,1.1),win,par=e)
    if h>6:
        box("balc",(0,-d/2-.7,2.75),(w,1.4,.15),wood,par=e)
        for t in np.linspace(-w/2,w/2,12):box("ba",(t,-d/2-1.35,3.25),(.08,.08,.95),wood,par=e)
        box("br",(0,-d/2-1.35,3.75),(w,.1,.1),wood,par=e)
def village(cy=470,flagsn=True,houses=True,sign=True):
    r=np.random.default_rng(12);zt=L("terrain.npy");f=lambda x,y:float(map_coordinates(zt,[[y/CELL],[(x-X[0])/CELL]],order=1)[0])
    def wallm(n,a,b,sc=1.2):
        m=Mat(n);v=m.N('ShaderNodeTexVoronoi',{'Scale':sc*2,'Vector':m.pos()},feature='F1');k=m.N('ShaderNodeSeparateColor',{0:v.outputs[1]}).outputs[0];c=m.mix(k,a,b);return m.done(m.bsdf(c,.95,v.outputs[0],.5,.1),9000)
    wall=[wallm("Stone",(.16,.14,.12),(.40,.36,.31)),wallm("Lime",(.70,.66,.58),(.80,.76,.68),.4),wallm("Ochre",(.50,.24,.10),(.58,.30,.13),.4)]
    def tin(n,c):
        m=Mat(n);t=m.N('ShaderNodeTexCoord').outputs['Object'];w=m.N('ShaderNodeTexWave',{'Scale':2.2,'Vector':t},bands_direction='X').outputs[1];return m.done(m.bsdf(m.mix(m.math('MULTIPLY',m.smooth(m.noise(.5,8,.7),.5,.75),.6),c,(.25,.12,.06)),.45,w,.5,.06),9000)
    mats=(wall,None,simple("Win",(.03,.045,.06),.1),[tin("Blue",(.05,.17,.38)),tin("Red",(.36,.06,.04)),wallm("Slate",(.10,.10,.11),(.24,.24,.25),.8)],simple("Wood",(.12,.055,.03),.7))
    P=[]
    for _ in range(3000 if houses else 0):
        y=cy+r.uniform(-105,105);s=r.uniform(56,135);x=river_x(y)+s
        if all((x-a)**2+(y-b)**2>15.5**2 for a,b in P) and len(P)<32:P.append((x,y));house(x,y,f(x,y),1.57+r.normal(0,.22)+(3.14 if r.random()<.5 else 0),r,mats)
    # suspension footbridge with prayer flags and one small sign
    yb=cy-72;x1=river_x(yb)-62;x2=river_x(yb)+56;zd=bed(yb)+17;st=simple("Steel",(.25,.26,.27),.5);wd=mats[4];xs=np.linspace(x1,x2,90);sag=lambda x,s:s*((2*(x-x1)/(x2-x1)-1)**2)
    for o in(-1,1):
        tube("deckc",[(x,yb+o,zd-2+sag(x,2.)) for x in xs],.07,st);tube("cab",[(x,yb+o,zd-.6+sag(x,10.)) for x in xs],.10,st)
        for x in xs[::2]:tube("h",[(x,yb+o,zd-2+sag(x,2.)),(x,yb+o,zd-.6+sag(x,10.))],.03,st)
        for x in(x1,x2):box("tw",(x,yb+o*1.4,zd+4),(1.,1.,12),wall[1])
    for x in np.linspace(x1,x2,230):box("pl",(x,yb,zd-1.95+sag(x,2.)),(.42,2.1,.07),wd)
    cols=[(.03,.12,.55),(.85,.85,.82),(.62,.03,.03),(.03,.33,.10),(.85,.55,.03)];fm=[]
    for i,c in enumerate(cols):
        m=Mat("F%d"%i);fm.append(m.done(m.bsdf(c,.9,**{'Subsurface Weight':0.}),9000))
    if flagsn:
        for a,b in(((x1,yb-1,zd+10),(x2,yb-1,zd+10)),((x2,yb+2,zd+11),(x2+30,yb+60,zd+13)),((x1,yb+1,zd+10),(x2-10,yb+30,zd+9))):
            a,b=np.array(a),np.array(b);n=int(np.linalg.norm(b-a)/.95);p=[a+(b-a)*t-np.array([0,0,6.5*4*t*(1-t)]) for t in np.linspace(0,1,n+1)];tube("ln",p,.025,st);dr=(b-a)/np.linalg.norm(b-a)
            for i in range(n):
                c=p[i];q=p[i+1]*.86+p[i]*.14;s=np.array([-dr[1],dr[0],0])*(.35*math.sin(i*.7));me=bpy.data.meshes.new("fl");me.from_pydata([c,q,q+s+[0,0,-.95],c+s+[0,0,-.95]],[],[(0,1,2,3)]);me.materials.append(fm[i%5]);o=bpy.data.objects.new("fl",me);bpy.context.collection.objects.link(o)
    if not sign:return zd,yb,x1,x2
    # the only branding: a small board on the bridge rail
    me=bpy.data.meshes.new("sign");w,h_=3.6,1.8;me.from_pydata([(-w/2,0,-h_/2),(w/2,0,-h_/2),(w/2,0,h_/2),(-w/2,0,h_/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for l_,c_ in zip(uv.data,((0,0),(1,0),(1,1),(0,1))):l_.uv=c_
    m=Mat("Sign");im=bpy.data.images.load(os.path.join(ASSET,"jki_logo_white_horizontal.png"));ar=im.size[0]/im.size[1];tc=m.N('ShaderNodeTexCoord').outputs['UV'];sy=ar/2./.8;mp=m.N('ShaderNodeMapping',{0:tc});mp.inputs['Scale'].default_value=(1.25,sy,1);mp.inputs['Location'].default_value=(-.125,.5-sy/2,0)
    t=m.N('ShaderNodeTexImage',{0:mp.outputs[0]},extension='CLIP');t.image=im;me.materials.append(m.done(m.bsdf(m.mix(t.outputs[1],(.50,.003,.008),(.95,.95,.95)),.5),None));o=bpy.data.objects.new("sign",me);bpy.context.collection.objects.link(o);xs_=(x1+x2)/2+9;o.location=(xs_,yb-1.15,zd-1.3+sag(xs_,2.))
    return zd,yb,x1,x2
def risen(rise,mud,y0=0,y1=1100):
    z=L("terrain.npy");m=(Y>=y0)&(Y<=y1);r=np.random.default_rng(6);n=_perlin(NY,NX,4/26.,r.uniform(0,6.28,(256,256)))*1.1+_perlin(NY,NX,4/11.,r.uniform(0,6.28,(256,256)))*.5
    s=bed(Y)[:,None]+rise+n*min(rise/6,1.);d=np.abs(X[None]-river_x(Y)[:,None]);h=np.where((d<75),np.clip(s-z,0,None),0);v=np.stack([h*0,np.where(h>0,(12 if mud>.5 else 6)+n*5,0)]);water(z,h,v,mud)
def s11_village():
    z=L("terrain.npy");valley(z,trees=60000);village();risen(9.5,.95);h=np.where(np.abs(X[None]-river_x(Y)[:,None])<38,9.,0)
    y=425;camera((river_x(y)-34,y,bed(y)+27),(river_x(520)+52,528,bed(520)+20),20);sky(46,150)
def s12_after():
    z=L("terrain.npy");valley(z);village();risen(2.4,.12)
    y=352;camera((river_x(y)-12,y,bed(y)+26),(river_x(700)+42,700,bed(700)+66),21);sky(33,165,.24,5.)
# ---------------------------------------------------------------- macro stream
def s01_pebbles():
    n,k=700,420;c=.0025;xs=(np.arange(k)-k/2)*c;ys=np.arange(n)*c;r=np.random.default_rng(9);xx,yy=np.meshgrid(xs,ys)
    P=lambda s:_perlin(n,k,c/s,r.uniform(0,6.28,(256,256)));cx=.03*np.sin(ys*4)[:,None];d=np.abs(xx-cx)
    Z=.05*yy+.10*np.clip((d-.17)/.2,0,1)**1.4+P(.3)*.02*np.clip(d/.2,.2,1)+P(.05)*.004
    o=grid_mesh("soil",xs,ys,Z);m=Mat("Soil");f=m.noise(90,9,.7);g=m.noise(9,6,.6);o.data.materials.append(m.done(m.bsdf(m.mix(m.smooth(f,.35,.65),(.09,.065,.045),(.27,.21,.15)),.7,f,.7,.006,spec=.4),None))
    z=lambda x,y:np.array([map_coordinates(Z,[np.atleast_1d(b)/c,(np.atleast_1d(a)-xs[0])/c],order=1,mode='nearest') for a,b in((x,y),)])[0]
    rk=rocks_collection("Grav",((.10,.095,.09),(.45,.41,.36)),None,8);q=26000;px=r.uniform(-.5,.5,q);py=r.uniform(0,1.72,q);s=np.minimum(.0028*(1-r.random(q))**-.55,.022);scatter("gravel",np.stack([px,py,z(px,py)+s*.15],1),s,rk,3)
    big=rocks_collection("Peb",((.20,.185,.17),(.40,.375,.34)),None,3)
    for i,(x,s) in enumerate(((-.115,.070),(.018,.076),(.150,.068))):
        o=big.objects[i];bpy.context.collection.objects.link(o);o.location=(x+.02,.80+.01*i,float(z(x,.80)[0])+s*.52);o.scale=(s,s*.92,s*.86);o.rotation_euler=(.3*i,.2,1.1*i)
        sm=o.modifiers.new("s",'SUBSURF');sm.render_levels=1;b=o.modifiers.new("sm",'SMOOTH');b.iterations=14;b.factor=.6
    t=1/(1+np.exp(-(yy-.80)/.014));lv=.05*yy+.030+t*(.05*(.80-yy)+.058)*(yy>.5);lv=np.where(yy>.80,np.maximum(lv,.05*.80+.066),lv)+P(.045)*.0022+P(.018)*.0011*(1+2*(1-t))
    S=grid_mesh("wat",xs,ys,lv,lv>Z-.004,{'speed':0*lv});m=Mat("W");f=m.noise(60,6,.6,dist=1.);fo=m.noise(120,8,.75,dist=2.)
    yy_=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs[1];xx_=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs[0];jet=0.
    for gx,wj in((-.032,.014),(.100,.013),(-.20,.012),(.232,.012)):
        u=m.math('DIVIDE',m.math('SUBTRACT',xx_,gx),m.math('ADD',wj,m.math('MULTIPLY',m.math('SUBTRACT',.80,yy_),.10)));jet=m.math('ADD',jet,m.math('POWER',2.718,m.math('MULTIPLY',m.math('MULTIPLY',u,u),-1.)))
    fz=m.math('MULTIPLY',m.math('MULTIPLY',m.smooth(yy_,.50,.79),m.math('SUBTRACT',1.,m.smooth(yy_,.80,.83))),m.math('MULTIPLY',m.smooth(m.math('MULTIPLY',jet,m.math('ADD',m.math('MULTIPLY',fo,1.7),-.12)),.40,.78),.88))
    gl=m.N('ShaderNodeBsdfGlass',{'Color':(.82,.95,.94,1),'Roughness':.02,'IOR':1.33,'Normal':m.N('ShaderNodeBump',{'Height':f,'Strength':.35,'Distance':.004}).outputs[0]}).outputs[0]
    tr=m.N('ShaderNodeBsdfTransparent',{0:(.75,.92,.92,1)}).outputs[0];sh=m.N('ShaderNodeMixShader',{0:m.N('ShaderNodeLightPath').outputs['Is Shadow Ray'],1:gl,2:tr}).outputs[0]
    sh=m.N('ShaderNodeMixShader',{0:fz,1:sh,2:m.bsdf((.9,.95,.96),.5)}).outputs[0];S.data.materials.append(m.done(sh,None))
    # grass blades on the banks
    gc=bpy.data.collections.new("gr");gm=Mat("Gr");i=gm.N('ShaderNodeObjectInfo').outputs['Random'];gmt=gm.done(gm.bsdf(gm.mix(i,(.05,.13,.02),(.22,.30,.06)),.6),None)
    for a in range(5):
        v=[];F=[]
        for b in range(9):
            th=r.uniform(0,6.28);L_=r.uniform(.5,1);bx,by=r.normal(0,.08,2);lean=r.uniform(.15,.6);q0=len(v)
            for t_ in np.linspace(0,1,6):
                w=.035*(1-t_**1.5);X_,Y_=bx+math.cos(th)*lean*t_*t_*L_,by+math.sin(th)*lean*t_*t_*L_;v+=[(X_-math.sin(th)*w,Y_+math.cos(th)*w,L_*t_),(X_+math.sin(th)*w,Y_-math.cos(th)*w,L_*t_)]
            F+=[(q0+2*e,q0+2*e+1,q0+2*e+3,q0+2*e+2) for e in range(5)]
        me=bpy.data.meshes.new("gr");me.from_pydata(v,[],F);me.materials.append(gmt);gc.objects.link(bpy.data.objects.new("gr%d"%a,me))
    q=5200;px=r.uniform(-.52,.52,q);py=r.uniform(0,1.72,q);dx=np.abs(px-.03*np.sin(py*4));ok=(dx>.25+.05*np.sin(py*23));px,py=px[ok],py[ok];scatter("grass",np.stack([px,py,z(px,py)-.002],1),r.uniform(.03,.075,len(px)),gc,.2)
    bd=grid_mesh("far",np.linspace(-9,9,120),np.linspace(1.7,14,120),.085+np.random.default_rng(1).random((120,120))*.05);bd.data.materials.append(simple("far",(.10,.17,.04),.9,None))
    cam=camera((.03,.16,.56),(.015,.80,.05),44);cam.data.clip_start=.01;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=.80;cam.data.dof.aperture_fstop=5.6;sky(42,150);bpy.context.scene.cycles.transmission_bounces=5
# ---------------------------------------------------------------- ice crack
def s06_crack():
    n,k=1100,800;c=.5;xs=(np.arange(k)-k/2)*c;ys=np.arange(n)*c;r=np.random.default_rng(31);xx,yy=np.meshgrid(xs,ys);P=lambda s:_perlin(n,k,c/s,r.uniform(0,6.28,(256,256)))
    Z=.34*yy+P(150)*22+P(55)*7+np.abs(P(24))*3.5+P(7)*.45
    pa=230+np.cumsum(r.normal(0,.55,k))+16*np.sin(xs/38)+7*np.sign(np.sin(xs/11+2*np.sin(xs/29)))*np.abs(np.sin(xs/11))**.4;pa=gaussian_filter(pa,1.2)
    wd=6.6+3.2*np.sin(xs/47)+1.2*np.sin(xs/13);d=np.abs(yy-pa[None])-wd[None];cr=np.clip(-d/1.1,0,1)
    for x0,dr,ln in((-60,.9,60),(35,-1.1,75),(90,.8,50),(-110,-.8,45)):                 # branches
        t=np.linspace(0,1,k);i0=int((x0-xs[0])/c);bx=xs-x0;b=pa[i0]+dr*np.abs(bx)*1.3+5*np.sin(xs/7);w=np.clip(1.9*(1-np.abs(bx)/ln),0,None)*(np.sign(dr)*0+1)*(bx>0);cr=np.maximum(cr,np.clip((w[None]-np.abs(yy-b[None]))/.9,0,1))
    Z2=Z-cr*46*(.75+.25*np.clip(P(9)+.5,0,1))-14*np.clip(1-np.abs(yy-pa[None])/70,0,1)*(yy<pa[None])*.5
    o=grid_mesh("ice",xs,ys,Z2,attrs={'cr':np.clip((Z-Z2-3)/30,0,1)});m=Mat("Ice");f=m.noise(.35,9,.65);g=m.noise(1.8,8,.7);q=m.attr('cr')
    nz=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];cc=m.mix(m.smooth(nz,.35,.75),(.22,.48,.68),(.88,.92,.97));cc=m.mix(q,cc,(.012,.13,.27))
    lay=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs[2];cc=m.mix(m.math('MULTIPLY',m.math('SUBTRACT',1.,m.smooth(nz,.3,.6)),m.smooth(m.math('SINE',m.math('ADD',m.math('MULTIPLY',lay,2.1),m.math('MULTIPLY',f,6.))),.3,1.)),cc,(.08,.24,.38))
    o.data.materials.append(m.done(m.bsdf(cc,.5,m.math('ADD',f,m.math('MULTIPLY',g,.35)),.5,.9,spec=.4),5000))
    bd=backdrop(join=False);bd.location=(-100,-3300,-420);rk=rocks_collection("IceB",((.45,.66,.80),(.90,.94,.98)),5000);N=1800;px=r.uniform(-190,190,N);i=((px-xs[0])/c).astype(int);py=pa[i]+r.normal(0,1,N)*(9+wd[i]);s=np.minimum(.28*(1-r.random(N))**-.6,3.2);jy=np.clip((py/c).astype(int),0,n-1);ok=cr[jy,i]<.05;scatter("blk",np.stack([px,py,Z2[jy,i]+s*.2],1)[ok],s[ok],rk,3)
    camera((-52,150,float(Z[300,300])+40),(16,250,float(Z[500,430])-12),22);sky(27,100,.15,3.1)
# ---------------------------------------------------------------- map
def s05_map():
    lo0,lo1,la0,la1=77,104,19.,42.;S=10.;k,n=1400,1330;xs=np.linspace(0,(lo1-lo0)*S,k);ys=np.linspace(0,(la1-la0)*S*1.12,n);LO=lo0+xs/S;LA=la0+ys/S/1.12;lo,la=np.meshgrid(LO,LA);r=np.random.default_rng(3)
    # Himalayan arc: latitude of the crest by longitude
    crest=np.interp(LO,[77,82,84,86,88,90,92,94,95.3,97,104],[32.4,29.6,28.7,28.0,27.8,28.0,28.1,28.9,29.6,28.6,25.5])[None];d=la-crest
    pl=1/(1+np.exp(-(d+.1)/.18));ft=np.exp(-((d+.55)/.5)**2);main=np.exp(-(d/.42)**2);c=xs[1];P=lambda s:_perlin(n,k,c/s,r.uniform(0,6.28,(256,256)));R=np.zeros((n,k));a=1.;w=1.
    for i in range(6):
        q=np.clip(1-np.abs(P(15/2**i))*1.7,-.3,1);R+=a*q*w;w=np.clip(q*1.4,.2,1);a*=.52
    R=(R-R.min())/np.ptp(R);H=.25*P(20)*.1+pl*(4.4+R*R*4.6)+main*R*8.5+ft*R*4.2+.1
    kyi=[(85.2,29.1),(85.3,28.75),(85.36,28.35),(85.18,27.98),(84.85,27.82),(84.42,27.72),(84.1,27.45),(84.0,26.9),(84.6,26.2),(85.2,25.7)]
    yar=[(82.4,30.3),(84.,29.65),(85.5,29.35),(87.2,29.2),(88.9,29.3),(90.6,29.3),(92.2,29.2),(93.6,29.15),(94.5,29.45),(95.05,29.85),(95.3,29.5),(95.05,28.95),(95.0,28.4),(95.25,27.9),(94.3,27.2),(93.,26.6),(91.7,26.2),(90.2,25.9),(89.7,24.9),(89.8,24.0)]
    from scipy.interpolate import splprep,splev
    def path(p,e=.035):
        t,_=splprep(np.array(p).T,s=0);x,y=splev(np.linspace(0,1,900),t);w=np.sin(np.linspace(0,150,900))*e;x=x+w;y=y+np.cos(np.linspace(0,110,900))*e;return (np.array(x)-lo0)*S,(np.array(y)-la0)*S*1.12
    A,B=path(kyi,.02),path(yar);from_=[]
    for q in(A,B):
        im=np.zeros((n,k),np.float32);im[np.clip((q[1]/ys[1]).astype(int),0,n-1),np.clip((q[0]/xs[1]).astype(int),0,k-1)]=1
        from scipy.ndimage import distance_transform_edt as edt
        D=edt(im==0)*c;H=np.where(D<4,H*(.25+.75*np.clip((D-.45)/3.2,0,1)**.7),H)
    H=gaussian_filter(H,.7);ob=grid_mesh("relief",xs,ys,H,attrs={'d':np.clip((d+3)/6,0,1)});m=Mat("Relief");s=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;nz=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];f=m.noise(1.2,8,.65);dd=m.attr('d')
    c_=m.ramp(m.math('ADD',dd,m.math('MULTIPLY',m.math('SUBTRACT',f,.5),.12)),[(.0,(.23,.27,.10)),(.34,(.13,.21,.06)),(.44,(.05,.12,.03)),(.52,(.20,.17,.13)),(.62,(.40,.31,.21)),(1.,(.47,.37,.25))]);c_=m.mix(m.smooth(m.math('ADD',s[2],m.math('MULTIPLY',f,2.5)),8.8,10.4),c_,(.92,.95,.98))
    vf=m.N('ShaderNodeTexVoronoi',{'Scale':.55,'Vector':m.pos()},feature='F1');fk=m.N('ShaderNodeSeparateColor',{0:vf.outputs[1]}).outputs[0];c_=m.mix(m.math('MULTIPLY',m.math('SUBTRACT',1.,m.smooth(s[2],.6,1.6)),.6),c_,m.mix(fk,(.10,.17,.04),(.34,.32,.13)))
    ob.data.materials.append(m.done(m.bsdf(c_,.95,f,.35,.5),None))
    hz=lambda q:map_coordinates(H,[q[1]/ys[1],q[0]/xs[1]],order=1,mode='nearest')
    red=simple("RA",(1.,.22,.05),emit=5,haze=None);blu=simple("RB",(.05,.55,1.),emit=4.5,haze=None)
    for q,mt,rr in((A,red,.42),(B,blu,.5)):h=gaussian_filter(hz(q),6)+.55;tube("riv",list(zip(q[0],q[1],h)),rr,mt)
    # the Medog site: a small concrete dam pin; flood site: red beacon
    con=simple("PinC",(.75,.74,.70),.7,None)
    px,py=(95.05-lo0)*S,(29.0-la0)*S*1.12;hh=float(hz((np.array([px]),np.array([py])))[0])
    for i in range(9):t=(i-4)/4;box("p",(px+t*9,py-1.3*(1-t*t),hh+7),(2.4,2.6,14),con,-t*.35)
    wh=simple("Lab",(1,1,1),emit=1.6,haze=None);qx,qy=(85.36-lo0)*S,(28.35-la0)*S*1.12;hq=float(hz((np.array([qx]),np.array([qy])))[0]);tube("bc",[(qx,qy,hq),(qx,qy,hq+13)],.22,red)
    me=bpy.data.meshes.new("b");b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=24,v_segments=12,radius=1.5);b.to_mesh(me);me.materials.append(red);o=bpy.data.objects.new("b",me);o.location=(qx,qy,hq+13.5);bpy.context.collection.objects.link(o)
    cam=camera((126,-40,322),(126,104,0),57);rt=cam.rotation_euler
    for t,(a,b_),z_,sz in(("NEPAL",(87.3,26.3),9,7.),("INDIA",(93.6,24.3),6,8.),("TIBET",(89.8,32.6),16,9.)):text(t,((a-lo0)*S,(b_-la0)*S*1.12,z_),sz,wh,rt)
    sky(35,300,.18,4.2);w=bpy.context.scene.world.node_tree;bg=w.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(.012,.03,.06,1);mx=w.nodes.new('ShaderNodeMixShader');lp=w.nodes.new('ShaderNodeLightPath')
    o_=[q for q in w.nodes if q.type=='OUTPUT_WORLD'][0];b_=[q for q in w.nodes if q.type=='BACKGROUND' and q!=bg][0];w.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);w.links.new(b_.outputs[0],mx.inputs[1]);w.links.new(bg.outputs[0],mx.inputs[2]);w.links.new(mx.outputs[0],o_.inputs[0])
if __name__=="__main__":
    n,out=sys.argv[1],sys.argv[2];reset(pct=int(sys.argv[3]) if len(sys.argv)>3 else 40,spp=int(sys.argv[4]) if len(sys.argv)>4 else 20)
    fn=[v for k,v in globals().items() if k.startswith(n) and callable(v)][0];fn();render(out)
