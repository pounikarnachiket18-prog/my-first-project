import bpy,numpy as np,math,sys,os
from mathutils import Vector
SIM=os.environ["SIM"]; CELL=4.0
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","sim"))
from terrain import river_x,bed,NX,NY,X,Y
from scipy.ndimage import zoom,gaussian_filter,map_coordinates
HAZE=[.50,.66,.86,.75]
def reset(res=(1080,1920),pct=50,spp=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2
    c.transmission_bounces=3;c.volume_bounces=1;c.transparent_max_bounces=6;c.caustics_reflective=c.caustics_refractive=False
    r=s.render;r.resolution_x,r.resolution_y=res;r.resolution_percentage=pct;r.use_persistent_data=True;r.fps=30
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    return s
def sky(elev=52,rot=200,strength=.24,sun=5.2,color=(1,.94,.84)):
    w=bpy.data.worlds.new("W");bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links
    n.clear();o=n.new('ShaderNodeOutputWorld');b=n.new('ShaderNodeBackground');t=n.new('ShaderNodeTexSky')
    t.sky_type=[k for k in ('MULTIPLE_SCATTERING','NISHITA') if k in t.bl_rna.properties['sky_type'].enum_items.keys()][0]
    t.sun_disc=False;t.sun_elevation=math.radians(elev);t.sun_rotation=math.radians(rot);t.altitude=2500
    b.inputs[1].default_value=strength;l.new(t.outputs[0],b.inputs[0]);l.new(b.outputs[0],o.inputs[0])
    d=bpy.data.lights.new("Sun",'SUN');d.energy=sun;d.angle=.01;d.color=color;ob=bpy.data.objects.new("Sun",d);bpy.context.collection.objects.link(ob)
    ob.rotation_euler=(math.radians(90-elev),0,math.radians(180-rot));return ob
def camera(loc,look,lens=35,clip=30000):
    c=bpy.data.cameras.new("C");o=bpy.data.objects.new("C",c);bpy.context.collection.objects.link(o)
    c.lens=lens;c.clip_end=clip;c.clip_start=.1;c.sensor_fit='VERTICAL';c.sensor_height=36
    aim(o,loc,look);bpy.context.scene.camera=o;return o
def aim(o,loc,look):
    o.location=loc;o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def grid_mesh(name,Xs,Ys,Z,mask=None,attrs={},smooth=True):
    ny,nx=Z.shape;xx,yy=np.meshgrid(Xs,Ys)
    co=np.stack([xx,yy,Z],-1).reshape(-1,3).astype(np.float32)
    i=np.arange(ny*nx).reshape(ny,nx);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1)
    if mask is not None:q=q[mask[:-1,:-1]|mask[:-1,1:]|mask[1:,1:]|mask[1:,:-1]]
    q=q.reshape(-1,4)
    if mask is not None:
        u,inv=np.unique(q,return_inverse=True);co=co[u];q=inv.reshape(-1,4)
    else:u=None
    me=bpy.data.meshes.new(name);me.vertices.add(len(co));me.vertices.foreach_set("co",co.ravel())
    me.loops.add(q.size);me.loops.foreach_set("vertex_index",q.ravel().astype(np.int32));me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start",np.arange(0,q.size,4,dtype=np.int32))
    if smooth:me.polygons.foreach_set("use_smooth",np.ones(len(q),bool))
    me.update(calc_edges=True)
    for k,v in attrs.items():
        a=me.attributes.new(k,'FLOAT','POINT');v=v.reshape(-1);a.data.foreach_set("value",(v[u] if u is not None else v).astype(np.float32))
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
class Mat:
    """tiny node helper"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.n=s.t.nodes;s.n.clear()
        s.out=s.n.new('ShaderNodeOutputMaterial')
    def N(s,ty,inp={},**kw):
        x=s.n.new(ty)
        for k,v in kw.items():setattr(x,k,v)
        for k,v in inp.items():s.L(v,x.inputs[k])
        return x
    def L(s,v,sock):
        if hasattr(v,'links') or hasattr(v,'is_linked'):s.t.links.new(v,sock)
        elif isinstance(v,bpy.types.Node):s.t.links.new(v.outputs[0],sock)
        else:sock.default_value=v
    def math(s,op,a,b=0.,clamp=False):
        return s.N('ShaderNodeMath',{0:a,1:b},operation=op,use_clamp=clamp).outputs[0]
    def ramp(s,f,stops):
        x=s.N('ShaderNodeValToRGB',{0:f});e=x.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1) if len(c)==3 else c
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.N('ShaderNodeMix',data_type='RGBA');s.L(f,x.inputs[0]);
        for v,k in((a,6),(b,7)):s.L(v if not isinstance(v,tuple) else (*v[:3],1),x.inputs[k])
        return x.outputs[2]
    def noise(s,scale,detail=6,rough=.6,vec=None,dist=0.):
        x=s.N('ShaderNodeTexNoise',{'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist})
        s.L(vec or s.pos(),x.inputs['Vector']);return x.outputs[0]
    def pos(s):return s.N('ShaderNodeNewGeometry').outputs['Position']
    def attr(s,k):return s.N('ShaderNodeAttribute',attribute_name=k).outputs['Fac']
    def smooth(s,v,a,b):
        return s.N('ShaderNodeMapRange',{0:v,1:a,2:b,3:0.,4:1.},interpolation_type='SMOOTHSTEP').outputs[0]
    def bsdf(s,col,rough=.9,bump=None,bs=1.,bd=1.,spec=.25,**kw):
        i={'Base Color':col if not isinstance(col,tuple) else (*col[:3],1),'Roughness':rough,'Specular IOR Level':spec}
        i.update(kw)
        if bump is not None:i['Normal']=s.N('ShaderNodeBump',{'Height':bump,'Strength':bs,'Distance':bd}).outputs[0]
        return s.N('ShaderNodeBsdfPrincipled',i).outputs[0]
    def done(s,sh,haze=None):
        hc=HAZE
        if haze:                      # cheap aerial perspective
            d=s.N('ShaderNodeCameraData').outputs['View Distance']
            dv=s.math('DIVIDE',d,-haze);dv.node.name='HAZED';f=s.math('SUBTRACT',1.,s.math('POWER',2.718,dv))
            f=s.math('MULTIPLY',f,s.N('ShaderNodeLightPath').outputs['Is Camera Ray'])
            e=s.N('ShaderNodeEmission',{0:(*hc[:3],1),1:hc[3]});e.name='HAZEE'
            sh=s.N('ShaderNodeMixShader',{0:f,1:sh,2:e}).outputs[0]
        s.L(sh,s.out.inputs[0]);return s.m
def terrain_mat(haze=9000,snow=820,wet=None):
    m=Mat("Terrain");g=m.N('ShaderNodeNewGeometry');p=g.outputs['Position']
    sp=m.N('ShaderNodeSeparateXYZ',{0:p}).outputs;nz=m.N('ShaderNodeSeparateXYZ',{0:g.outputs['Normal']}).outputs[2]
    big=m.noise(.006,8,.62);mid=m.noise(.045,10,.68);fine=m.noise(.35,8,.7)
    strat=m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',sp[0],.0025),1:m.math('MULTIPLY',sp[1],.0025),2:m.math('MULTIPLY',sp[2],.05)}).outputs[0]
    st=m.noise(1.,9,.65,strat,.6)
    rock=m.ramp(st,[(.3,(.075,.068,.062)),(.45,(.21,.18,.155)),(.55,(.12,.108,.10)),(.7,(.31,.27,.23))])
    rock=m.mix(m.math('MULTIPLY',m.smooth(mid,.4,.7),.5),rock,(.24,.19,.14))
    green=m.mix(m.smooth(mid,.35,.65),(.035,.06,.016),(.12,.135,.04))
    green=m.mix(m.smooth(sp[2],450,900),green,(.17,.135,.07))
    j=m.math('MULTIPLY',m.math('SUBTRACT',mid,.5),.5)
    sl=m.math('ADD',nz,j)
    c=m.mix(m.smooth(sl,.46,.64),rock,green)
    h=m.math('ADD',sp[2],m.math('MULTIPLY',m.math('SUBTRACT',big,.5),700))
    sn=m.math('MULTIPLY',m.smooth(h,snow-60,snow+130),m.smooth(m.math('ADD',nz,m.math('MULTIPLY',m.math('SUBTRACT',mid,.5),.7)),.20,.40))
    c=m.mix(sn,c,(.86,.90,.96))
    rb=m.attr('river');grav=m.mix(m.smooth(fine,.4,.62),(.16,.15,.135),(.42,.40,.37));c=m.mix(rb,c,grav)
    db=m.attr('debris');dc=m.mix(m.smooth(fine,.35,.65),(.10,.085,.07),(.33,.29,.25));dc=m.mix(m.smooth(mid,.57,.66),dc,(.62,.68,.74));c=m.mix(db,c,dc)
    bh=m.math('ADD',m.math('MULTIPLY',mid,7.),m.math('MULTIPLY',fine,1.3));bh=m.math('ADD',bh,m.math('MULTIPLY',st,2.2))
    return m.done(m.bsdf(c,.92,bh,m.math('SUBTRACT',1.,m.math('MULTIPLY',sn,.75)),1.),haze)
def water_mat(haze=9000,clean=(.05,.20,.21),mud=(.20,.135,.085)):
    m=Mat("Water");sp=m.attr('speed');mu=m.attr('mud')
    fv=m.N('ShaderNodeVectorMath',{0:m.pos()},operation='ADD');fv.inputs[1].default_value=(0,0,0);fv.name='FLOW'
    w=m.noise(.16,6,.6,fv.outputs[0],dist=.8);f=m.noise(.16,11,.74,fv.outputs[0],dist=.55)
    c=m.mix(mu,clean,mud)
    fo=m.math('MULTIPLY',m.smooth(sp,4.,15.),m.smooth(m.math('ADD',f,m.math('MULTIPLY',sp,.004)),.50,.66));fo=m.math('MULTIPLY',fo,m.math('SUBTRACT',1.,m.math('MULTIPLY',mu,.45)));c=m.mix(fo,c,m.mix(mu,(.88,.93,.95),(.56,.46,.36)))
    r=m.math('ADD',.08,m.math('MULTIPLY',fo,.6));r=m.math('ADD',r,m.math('MULTIPLY',mu,.12))
    bh=m.math('ADD',w,m.math('MULTIPLY',f,.6))
    return m.done(m.bsdf(c,r,bh,m.math('ADD',.12,m.math('MULTIPLY',m.smooth(sp,1.,12.),.85)),1.6,spec=.5),haze)
def up(a,k=2,o=1):return zoom(a.astype(np.float32),k,order=o)
def fine_terrain(z,k=2):
    from terrain import _perlin
    Z=zoom(z,k,order=3);ny,nx=Z.shape;Xs=np.linspace(X[0],X[-1],nx);Ys=np.linspace(Y[0],Y[-1],ny)
    gy,gx=np.gradient(Z,Ys[1]-Ys[0]);s=np.clip(np.hypot(gx,gy)-.35,0,1.2)
    r=np.random.default_rng(5)
    for sc,a in((45,5.),(19,2.6),(9,1.2)):Z=Z+(np.abs(_perlin(ny,nx,(Ys[1]-Ys[0])/sc,r.uniform(0,6.283,(256,256))))-.25)*a*s*2
    return Xs,Ys,Z.astype(np.float32)
def backdrop(haze=9000,join=True):
    from terrain import _perlin
    n=420;Xs=np.linspace(-9000,9000,n);Ys=np.linspace(3950,17000,n);r=np.random.default_rng(21);yy,xx=np.meshgrid(Ys,Xs,indexing='ij')
    Z=np.zeros((n,n));a=1.;w=1.
    for i in range(7):
        q=np.clip(1-np.abs(_perlin(n,n,43/(3600/2**i),r.uniform(0,6.283,(256,256))))*1.7,-.4,1);Z+=a*q*w;w=np.clip(q*1.4,.2,1);a*=.5
    Z=(Z-Z.min())/np.ptp(Z);d=np.abs(xx-river_x(4000));t=np.clip((yy-3950)/5500,0,1)
    Z=150+.02*yy+Z*(500+2900*t)*np.clip(d/900+t*.9,0,1)+np.clip(d-60,0,1600)*.75*(1-t)*join
    edge=np.interp(Xs,X,gaussian_filter(np.load(SIM+'/terrain.npy')[-1],3))-4;edge=np.where(np.abs(Xs)>1270,edge+np.clip(np.abs(Xs)-1270,0,2500)*.35,edge)
    b=np.clip((yy-3990)/1500,0,1);b=b*b*(3-2*b);Z=(edge[None]*(1-b)+Z*b) if join else Z
    o=grid_mesh("backdrop",Xs,Ys,Z,attrs={'river':Z*0,'debris':Z*0});o.data.materials.append(terrain_mat(haze*1.7,1150));return o
def pine_collection():
    m=Mat("Pine");i=m.N('ShaderNodeObjectInfo').outputs['Random'];m1=m.done(m.bsdf(m.mix(i,(.012,.035,.014),(.045,.085,.025)),.9),9000)
    col=bpy.data.collections.new("Pines")
    for k in range(4):
        r=np.random.default_rng(k);v=[];f=[]
        for t in range(9):
            u=t/9;z0=2+u*13;R=(1-u)**.85*3.4+.25;n=11
            b=len(v);v.append((0,0,z0+2.6))
            for a in range(n*2):
                th=a*math.pi/n+t;q=R*(1. if a%2 else .5)*r.uniform(.75,1.15);v.append((q*math.cos(th),q*math.sin(th),z0-(.9 if a%2 else 0)*r.uniform(.5,1.4)))
            f+=[(b,b+1+a,b+1+(a+1)%(2*n)) for a in range(2*n)]
        me=bpy.data.meshes.new("pine%d"%k);me.from_pydata(v,[],f);me.materials.append(m1);o=bpy.data.objects.new("pine%d"%k,me);col.objects.link(o)
    return col
def scatter(name,pts,scale,col,tilt=0.):
    me=bpy.data.meshes.new(name);me.vertices.add(len(pts));me.vertices.foreach_set("co",np.asarray(pts,np.float32).ravel())
    a=me.attributes.new("sc",'FLOAT','POINT');a.data.foreach_set("value",np.asarray(scale,np.float32))
    r=np.random.default_rng(1);e=np.zeros((len(pts),3),np.float32);e[:,2]=r.uniform(0,6.28,len(pts));e[:,:2]=r.uniform(-tilt,tilt,(len(pts),2))
    a=me.attributes.new("ro",'FLOAT_VECTOR','POINT');a.data.foreach_set("vector",e.ravel())
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket("G",in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket("G",in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes.new;L=g.links.new;i=N('NodeGroupInput');ou=N('NodeGroupOutput');p=N('GeometryNodeInstanceOnPoints');c=N('GeometryNodeCollectionInfo')
    c.inputs['Collection'].default_value=col;c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True
    s=N('GeometryNodeInputNamedAttribute');s.data_type='FLOAT';s.inputs[0].default_value="sc";q=N('GeometryNodeInputNamedAttribute');q.data_type='FLOAT_VECTOR';q.inputs[0].default_value="ro"
    L(i.outputs[0],p.inputs['Points']);L(c.outputs[0],p.inputs['Instance']);p.inputs['Pick Instance'].default_value=True
    er=N('FunctionNodeEulerToRotation');L([x for x in q.outputs if x.enabled][0],er.inputs[0]);L(er.outputs[0],p.inputs['Rotation']);L([x for x in s.outputs if x.enabled][0],p.inputs['Scale']);L(p.outputs[0],ou.inputs[0])
    md=o.modifiers.new("g",'NODES');md.node_group=g;return o
def rocks_collection(name="Rocks",cols=((.13,.12,.105),(.36,.33,.29)),haze=9000,n=6):
    from terrain import _perlin
    m=Mat(name);i=m.N('ShaderNodeObjectInfo').outputs['Random'];co=m.N('ShaderNodeTexCoord').outputs['Object']
    f=m.noise(3.,9,.7,co);c=m.mix(m.smooth(m.math('ADD',f,m.math('MULTIPLY',m.math('SUBTRACT',i,.5),.35)),.3,.7),*cols)
    mt=m.done(m.bsdf(c,.85,f,.7,.12),haze);col=bpy.data.collections.new(name)
    import bmesh
    for k in range(n):
        r=np.random.default_rng(100+k);b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=4,radius=1)
        pl=[(Vector(r.normal(size=3)).normalized(),r.uniform(.55,.85)) for _ in range(13)]
        for v in b.verts:
            for nn,d in pl:
                e=v.co.dot(nn)-d
                if e>0:v.co-=nn*e*.93
            v.co*=1+.03*math.sin(9*v.co.x+k)*math.sin(8*v.co.y)
        me=bpy.data.meshes.new("rk%d"%k);b.to_mesh(me);me.materials.append(mt)
        for p in me.polygons:p.use_smooth=True
        o=bpy.data.objects.new("rk%d"%k,me);o.scale=(1,r.uniform(.7,1),r.uniform(.6,.9));col.objects.link(o)
    return col
def valley(zbase,debris=None,haze=9000,trees=60000,riverw=None):
    """terrain + optional debris thickness + pines"""
    Xs,Ys,Z=fine_terrain(zbase);k=2
    D=up(gaussian_filter(debris,.9),k) if debris is not None else np.zeros_like(Z);rr=np.random.default_rng(8)
    rough=gaussian_filter(rr.standard_normal(Z.shape),1.3)*2.4+gaussian_filter(rr.standard_normal(Z.shape),4)*12
    Z2=Z+D+np.clip(D/6,0,1)*rough
    d=np.abs(Xs[None,:]-river_x(Ys)[:,None]);riv=np.clip((Z<bed(Ys)[:,None]+9)*np.clip((60-d)/14,0,1),0,1)
    o=grid_mesh("terrain",Xs,Ys,Z2,attrs={'river':gaussian_filter(riv.astype(np.float32),1.5),'debris':np.clip(D/3,0,1)});o.data.materials.append(terrain_mat(haze))
    backdrop(haze)
    if trees:
        gy,gx=np.gradient(gaussian_filter(Z,2),2.);sl=np.hypot(gx,gy);den=gaussian_filter(rr.standard_normal(Z.shape),18);den/=den.std()
        ok=(sl<1.5)&(Z>bed(Ys)[:,None]+10)&(Z<780+den*110)&(D<.5)&(den>-.9);jj,ii=np.nonzero(ok);s=rr.choice(len(jj),min(trees,len(jj)),False)
        scatter("trees",np.stack([Xs[ii[s]],Ys[jj[s]],Z2[jj[s],ii[s]]-.8],1),rr.uniform(.55,1.25,len(s)),pine_collection(),.06)
    return Xs,Ys,Z2
def water(zg,h,v,mud,haze=9000,thr=.25,k=2):
    zg=zg.astype(np.float32);h=h.astype(np.float32);m=h>thr
    s=np.where(m,zg+h,np.nan);t=m.astype(np.float32)          # extend surface past the bank so it cuts into terrain
    num=np.where(m,zg+h,0);a=gaussian_filter(num,1.6);b=gaussian_filter(t,1.6);ext=np.where(b>1e-3,a/np.maximum(b,1e-3),zg-5)
    S=np.where(m,.35*(zg+h)+.65*ext,np.minimum(ext,zg-.3));S=up(S,k,1);M=up(b,k)>.12;sp=up(gaussian_filter(np.hypot(*v.astype(np.float32)),1),k)
    mu=np.broadcast_to(np.asarray(mud,np.float32),h.shape);mu=up(gaussian_filter(mu,1),k)
    ny,nx=S.shape;o=grid_mesh("water",np.linspace(X[0],X[-1],nx),np.linspace(Y[0],Y[-1],ny),S,M,{'speed':sp,'mud':mu});o.data.materials.append(water_mat(haze));return o
def render(path):
    s=bpy.context.scene;s.render.filepath=path;s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
