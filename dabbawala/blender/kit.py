import bpy,math,random,os,sys
from mathutils import Vector,Matrix,Euler
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ART=R+'/assets/art/';TEX=R+'/assets/tex/'
FPS=24;TAU=math.tau
def reset(w=720,h=1280,spp=20):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST'
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=2;c.transparent_max_bounces=16
    c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=FPS
    s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.45
    s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e:print(e)
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    M.clear();DM.clear();return s
M={};DM={}
def mat(n,col=(.8,.8,.8),rough=.5,metal=0,emit=0,coat=0,objcol=False,noise=0):
    if n in M:return M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.08
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    if objcol:
        o=t.nodes.new('ShaderNodeObjectInfo');t.links.new(o.outputs['Color'],b.inputs['Base Color'])
    if noise:
        x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=noise;x.inputs['Detail'].default_value=3
        r=t.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=max(.03,rough-.1);r.inputs['To Max'].default_value=rough+.14
        t.links.new(x.outputs['Fac'],r.inputs['Value']);t.links.new(r.outputs['Result'],b.inputs['Roughness'])
    M[n]=m;return m
def steel():
    if 'steel' in M:return M['steel']
    m=mat('steel',(.76,.77,.78),.24,1);t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Anisotropic'].default_value=.55
    g=t.nodes.new('ShaderNodeTangent');g.direction_type='RADIAL';g.axis='Z';t.links.new(g.outputs[0],b.inputs['Tangent']);return m
def imgmat(n,path,rough=.4,emit=0,metal=0,coat=0,reveal=False):
    if n in M:return M[n]
    m=mat(n,rough=rough,metal=metal,coat=coat);t=m.node_tree;b=t.nodes['Principled BSDF']
    i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path,check_existing=True);i.extension='CLIP'
    t.links.new(i.outputs['Color'],b.inputs['Base Color']);al=i.outputs['Alpha']
    if reveal:
        u=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(u.outputs['UV'],s.inputs[0])
        c=t.nodes.new('ShaderNodeMath');c.operation='LESS_THAN';c.name='reveal';c.inputs[1].default_value=0;t.links.new(s.outputs[0],c.inputs[0])
        k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';t.links.new(al,k.inputs[0]);t.links.new(c.outputs[0],k.inputs[1]);al=k.outputs[0]
    t.links.new(al,b.inputs['Alpha'])
    if emit:t.links.new(i.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
def pbr(n,base,scale=1,tint=None):
    if n in M:return M[n]
    m=mat(n);t=m.node_tree;b=t.nodes['Principled BSDF'];c=t.nodes.new('ShaderNodeTexCoord');p=t.nodes.new('ShaderNodeMapping');p.inputs['Scale'].default_value=(scale,)*3
    t.links.new(c.outputs['Object'],p.inputs[0])
    def im(s,nc):
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(TEX+base+s,check_existing=True);i.projection='BOX';i.projection_blend=.2
        if nc:i.image.colorspace_settings.name='Non-Color'
        t.links.new(p.outputs[0],i.inputs[0]);return i.outputs['Color']
    d=im('_diff_1k.jpg',0)
    if tint:
        x=t.nodes.new('ShaderNodeMixRGB');x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[2].default_value=(*tint,1);t.links.new(d,x.inputs[1]);d=x.outputs[0]
    t.links.new(d,b.inputs['Base Color']);t.links.new(im('_rough_1k.jpg',1),b.inputs['Roughness']);return m
def paving(n,col=(.62,.56,.47),size=1.6):
    if n in M:return M[n]
    m=mat(n,col,.55);t=m.node_tree;b=t.nodes['Principled BSDF'];c=t.nodes.new('ShaderNodeTexCoord');k=t.nodes.new('ShaderNodeTexBrick')
    k.offset=.5;k.inputs['Scale'].default_value=1/size;k.inputs['Mortar Size'].default_value=.012;k.inputs['Brick Width'].default_value=1;k.inputs['Row Height'].default_value=1
    k.inputs['Color1'].default_value=(*col,1);k.inputs['Color2'].default_value=(*(x*.86 for x in col),1);k.inputs['Mortar'].default_value=(*(x*.45 for x in col),1)
    t.links.new(c.outputs['Object'],k.inputs['Vector']);t.links.new(k.outputs['Color'],b.inputs['Base Color']);return m
def link(name,data,loc=(0,0,0),rot=(0,0,0),sc=1,parent=None):
    o=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    o.scale=(sc,)*3 if isinstance(sc,(int,float)) else sc
    if parent:o.parent=parent
    return o
def empty(loc=(0,0,0),parent=None):return link('e',None,loc,parent=parent)
class B:
    """tiny multi-material mesh builder"""
    def __init__(s):s.v=[];s.f=[];s.mi=[];s.ms=[];s.sm=[];s.uv={}
    def m(s,x):
        if x not in s.ms:s.ms.append(x)
        return s.ms.index(x)
    def box(s,c,d,mt,ch=0):
        x,y,z=c;a,b,h=(q/2 for q in d);n=len(s.v);ch=min(ch,a*.9,b*.9,h*.9)
        if ch<=0:
            s.v+=[(x+i*a,y+j*b,z+k*h) for k in(-1,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
            F=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
        else: # chamfered vertical + top edges
            ring=lambda e,zz:[(x+i,y+j,zz) for i,j in((-a+e+0,-b),(a-e,-b),(a,-b+e),(a,b-e),(a-e,b),(-a+e,b),(-a,b-e),(-a,-b+e))]
            r2=[(x+(px-x)*(1-ch/a),y+(py-y)*(1-ch/b),z+h) for px,py,_ in ring(ch,0)]
            s.v+=ring(ch,z-h)+ring(ch,z+h-ch)+r2
            F=[tuple(range(7,-1,-1)),tuple(range(16,24))]+[(q*8+i,q*8+(i+1)%8,q*8+8+(i+1)%8,q*8+8+i) for q in(0,1) for i in range(8)]
        s.add(F,n,mt,False);return s
    def add(s,F,n,mt,sm):
        k=s.m(mt)
        for q in F:s.f.append(tuple(n+i for i in q));s.mi.append(k);s.sm.append(sm)
    def lathe(s,pr,mt,seg=40,c=(0,0,0),cap=True,ax='z'):
        n=len(s.v);X,Y,Z=c
        for r,z in pr:
            for i in range(seg):
                a=TAU*i/seg;p=(r*math.cos(a),r*math.sin(a),z)
                if ax=='x':p=(p[2],p[0],p[1])
                if ax=='y':p=(p[0],-p[2],p[1])
                s.v.append((p[0]+X,p[1]+Y,p[2]+Z))
        s.add([(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(pr)-1) for i in range(seg)],n,mt,True)
        if cap:
            s.add([tuple(range(seg-1,-1,-1))],n,mt,False);s.add([tuple(range(seg))],n+(len(pr)-1)*seg,mt,False)
        return s
    def tube(s,p,q,r,mt,seg=10):
        p,q=Vector(p),Vector(q);d=(q-p).normalized();u=d.orthogonal().normalized();w=d.cross(u);n=len(s.v)
        for e in(p,q):
            for i in range(seg):a=TAU*i/seg;s.v.append(tuple(e+u*r*math.cos(a)+w*r*math.sin(a)))
        s.add([(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)],n,mt,True)
        s.add([tuple(range(seg-1,-1,-1)),tuple(range(seg,2*seg))],n,mt,False);return s
    def path(s,pts,r,mt,seg=8):
        for a,b in zip(pts,pts[1:]):s.tube(a,b,r,mt,seg)
        return s
    def torus(s,c,R,r,mt,ax='y',seg=36,k=8):
        n=len(s.v)
        for i in range(seg):
            for j in range(k):
                a=TAU*i/seg;b=TAU*j/k;x=(R+r*math.cos(b))*math.cos(a);y=(R+r*math.cos(b))*math.sin(a);z=r*math.sin(b)
                p={'z':(x,y,z),'y':(x,z,y),'x':(z,x,y)}[ax];s.v.append((c[0]+p[0],c[1]+p[1],c[2]+p[2]))
        s.add([(i*k+j,((i+1)%seg)*k+j,((i+1)%seg)*k+(j+1)%k,i*k+(j+1)%k) for i in range(seg) for j in range(k)],n,mt,True);return s
    def quad(s,pts,mt):
        n=len(s.v);s.v+=pts;s.add([(0,1,2,3)],n,mt,False);s.uv[len(s.f)-1]=((0,0),(1,0),(1,1),(0,1));return s
    def mesh(s,name='m'):
        me=bpy.data.meshes.new(name);me.from_pydata(s.v,[],s.f)
        for m in s.ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',s.mi);me.polygons.foreach_set('use_smooth',s.sm)
        if s.uv:
            l=me.uv_layers.new().data
            for fi,uv in s.uv.items():
                for k,li in enumerate(me.polygons[fi].loop_indices):l[li].uv=uv[k]
        me.update();return me
    def obj(s,**k):return link('o',s.mesh(),**k)
# ---------- dabba : radius .5, height ~1.02 ----------
LZ=1.031
def dabba_mesh(code=None,hero=False,lid=True,body=True,parts=False):
    key=(code,hero,lid,body,parts)
    if key in DM:return DM[key]
    b=B();st=steel();band=mat('band',rough=.28,coat=.6,objcol=True)
    if body:
        b.lathe([(.44,0),(.475,.02),(.485,.05),(.485,.10)],st)
        b.lathe([(.485,.10),(.492,.105),(.492,.36),(.485,.365)],band,cap=False)
        b.lathe([(.485,.365),(.485,.42),(.505,.43),(.51,.445),(.505,.46),(.485,.47),(.485,.80),(.5,.81),(.43,.81),(.43,.79)],st,cap=False)
        for sx in(-1,1):
            b.box((sx*.525,0,.55),(.022,.12,.72),st,.008);b.box((sx*.5,0,.915),(.07,.12,.03),st,.008);b.tube((sx*.54,-.075,.50),(sx*.54,.075,.50),.02,st)
    if lid:
        b.lathe([(.5,.815),(.515,.83),(.515,.93),(.505,.955),(.47,.97),(.44,.975),(.43,.99),(.41,1.0),(.40,1.02),(.385,1.026),(.0001,1.026)],st,cap=False)
        q=.36
        if hero:
            b.lathe([(.375,1.0275),(.0001,1.0275)],mat('enamel',(.62,.004,.012),.22,coat=1),cap=False)
        ims=[('h_'+k,ART+f'hero_{k}.png') for k in('vlp','st','dw','bl','fl')] if parts else [('hall',ART+'hero_all.png')] if hero else [(f'c{code}',ART+f'code_{code:02d}.png')] if code is not None else []
        for j,(n,p) in enumerate(ims):
            z=LZ-.002+.0006*j;b.quad([(-q,-q,z),(q,-q,z),(q,q,z),(-q,q,z)],imgmat(n,p,.35,reveal=parts))
    DM[key]=b.mesh('dabba');return DM[key]
PAL=[(.62,.004,.012),(.02,.13,.35),(.85,.42,.03),(.03,.28,.16),(.55,.56,.57),(.55,.56,.57),(.80,.76,.66),(.02,.30,.33)]
def dabba(loc=(0,0,0),hero=False,rng=random,parent=None,sc=1,rz=None,**k):
    o=link('dabba',dabba_mesh(None if hero else rng.randrange(20),hero,**k),loc,(0,0,0 if hero else rng.uniform(-.5,.5)) if rz is None else (0,0,rz),sc,parent)
    o.color=(*(PAL[0] if hero else rng.choice(PAL[1:])),1);return o
# ---------- cycle: x forward, ~3.4 long ----------
def cycle(parent=None,loc=(0,0,0)):
    r=empty(loc,parent);bk=mat('paintblk',(.012,.013,.016),.25,coat=.8);ch=mat('chrome',(.8,.8,.82),.12,1);rb=mat('rubber',(.015,.015,.015),.7);lt=mat('leather',(.16,.05,.02),.5);b=B()
    A,H,S,BB,C=(-1.15,0,.72),(.72,0,1.5),(-.42,0,1.5),(-.2,0,.66),(1.15,0,.72)
    b.tube(S,H,.05,bk).tube(BB,(.78,0,1.32),.055,bk).tube(BB,(-.5,0,1.72),.05,bk)
    for y in(-.09,.09):b.tube(A,BB,.03,bk);b.tube(A,S,.03,bk);b.tube((1.15,y,.72),(.82,y,1.22),.033,ch)
    for y in(-.09,.09):b.tube((A[0],y,A[2]),(BB[0],0,BB[2]),.028,bk);b.tube((A[0],y,A[2]),(S[0],0,S[2]),.028,bk)
    b.tube((.82,0,1.2),(.66,0,1.82),.045,ch);b.path([(.45,-.42,1.86),(.62,-.4,1.88),(.66,0,1.84),(.62,.4,1.88),(.45,.42,1.86)],.03,ch)
    for y in(-.4,.4):b.tube((.32,y,1.85),(.5,y,1.87),.045,rb)
    b.box((-.55,0,1.76),(.5,.3,.12),lt,.05);b.torus((-.2,.1,.66),.2,.02,ch);b.box((-.2,.17,.44),(.22,.16,.05),rb);b.box((-.2,-.17,.88),(.22,.16,.05),rb)
    b.box((-1.35,0,1.5),(1.25,.62,.05),bk,.01)
    for y in(-.28,.28):b.tube((A[0],y*.4,A[2]),(-1.7,y,1.48),.02,bk);b.tube((A[0],y*.4,A[2]),(-1.0,y,1.48),.02,bk)
    b.obj(parent=r)
    w=B().torus((0,0,0),.66,.055,rb).torus((0,0,0),.6,.025,ch).lathe([(.05,-.09),(.05,.09)],ch,12,ax='y')
    for i in range(18):
        a=TAU*i/18;w.tube((.05*math.cos(a+.6),.03*(-1)**i,.05*math.sin(a+.6)),(.6*math.cos(a),0,.6*math.sin(a)),.007,ch,5)
    me=w.mesh();W=[link('w',me,p,parent=r) for p in(A,C)];return r,W
# ---------- lights / camera ----------
def world(hdr=None,strength=1,col=(.5,.6,.7),rot=0,cam=None):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;b=t.nodes['Background'];b.inputs[1].default_value=strength;b.inputs[0].default_value=(*col,1)
    if hdr:
        e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(TEX+hdr);c=t.nodes.new('ShaderNodeTexCoord');p=t.nodes.new('ShaderNodeMapping');p.inputs['Rotation'].default_value=(0,0,rot)
        t.links.new(c.outputs['Generated'],p.inputs[0]);t.links.new(p.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],b.inputs[0])
        if cam:
            b2=t.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(*cam,1);mx=t.nodes.new('ShaderNodeMixShader');l=t.nodes.new('ShaderNodeLightPath')
            t.links.new(l.outputs['Is Camera Ray'],mx.inputs[0]);t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(b2.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['World Output'].inputs[0])
STUDIO='studio_small_09_1k.hdr';SKY='kloofendal_48d_partly_cloudy_puresky_1k.hdr'
def look(o,at,up=(0,0,1)):
    d=(Vector(at)-Vector(o)).normalized();z=-d;x=Vector(up).cross(z)
    x=x.normalized() if x.length>1e-5 else Vector((1,0,0));y=z.cross(x);return Matrix((x,y,z)).transposed().to_euler()
def area(loc,at,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=power;l.color=col;return link('a',l,loc,look(loc,at))
def sun(rot,power,col=(1,.94,.85),ang=.03):
    l=bpy.data.lights.new('s','SUN');l.energy=power;l.angle=ang;l.color=col;return link('s',l,(0,0,50),rot)
def sm(x):x=max(0,min(1,x));return x*x*x*(x*(x*6-15)+10)
def seg(t,a,b):return sm((t-a)/(b-a))
def lerp(a,b,k):return tuple(p+(q-p)*k for p,q in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*k
def track(keys,t):
    """keys: [(time,(tuple))] smooth hermite between them"""
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    for i in range(len(keys)-1):
        a,b=keys[i],keys[i+1]
        if a[0]<=t<=b[0]:
            h=b[0]-a[0];u=(t-a[0])/h;out=[]
            for k in range(len(a[1])):
                m=lambda j:0 if j in(0,len(keys)-1) else (keys[j+1][1][k]-keys[j-1][1][k])/(keys[j+1][0]-keys[j-1][0])
                p,q=a[1][k],b[1][k];out.append((2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*q+(u**3-u*u)*h*m(i+1))
            return tuple(out)
def hop(a,b,k,h):
    p=lerp(a,b,k);return(p[0],p[1],p[2]+4*h*k*(1-k))
class Film:
    def __init__(s,dur):s.n=round(dur*FPS);s.an=[];s.pr=[];s.f0=0;s.f1=s.n
    def move(s,o,fn):s.an.append((o,fn))      # fn(t)->(loc,rot|None,scale|None)
    def prop(s,o,path,fn,index=-1):s.pr.append((o,path,fn,index))
    def cam(s,fn,lens=40,fstop=None):          # fn(t)->(loc,target[,up[,lens]])
        c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=2000;o=link('cam',c);bpy.context.scene.camera=o
        prev=[None]
        def g(t):
            q=fn(t);e=look(q[0],q[1],q[2] if len(q)>2 else(0,0,1))
            if prev[0]:e.make_compatible(prev[0])
            prev[0]=e.copy();return q[0],e,None
        s.move(o,g)
        if fstop:
            c.dof.use_dof=True;c.dof.aperture_fstop=fstop;s.prop(c.dof,'focus_distance',lambda t:(Vector(fn(t)[1])-Vector(fn(t)[0])).length)
        if len(fn(0))>3:s.prop(c,'lens',lambda t:fn(t)[3])
        return o
    def bake(s,a,b):
        for f in range(a-1,b+2):
            t=f/FPS
            for o,fn in s.an:
                l,r,c=fn(t);o.location=l;o.keyframe_insert('location',frame=f)
                if r is not None:o.rotation_euler=r;o.keyframe_insert('rotation_euler',frame=f)
                if c is not None:o.scale=(c,)*3 if isinstance(c,(int,float)) else c;o.keyframe_insert('scale',frame=f)
            for o,p,fn,i in s.pr:
                if i<0:setattr(o,p,fn(t));o.keyframe_insert(p,frame=f)
    def render(s,out,a,b,step=1):
        os.makedirs(out,exist_ok=True);sc=bpy.context.scene;fr=[f for f in range(a,b,step) if not os.path.exists(f'{out}/{f:04d}.jpg')]
        if not fr:return
        if step==1:s.bake(min(fr),max(fr))
        import time
        for f in fr:
            if step>1:s.bake(f,f)
            sc.frame_set(f);sc.render.filepath=f'{out}/tmp_{f:04d}.jpg';t0=time.time();bpy.ops.render.render(write_still=True)
            os.replace(f'{out}/tmp_{f:04d}.jpg',f'{out}/{f:04d}.jpg');print('FRAME',f,round(time.time()-t0,1),flush=True)
