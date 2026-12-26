import bpy, math, random, os
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); PAINT=os.path.join(HERE,'..','assets','paint')
def coll(n):
    c=bpy.data.collections.get(n)
    if not c: c=bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
def obj(name,verts,faces,mat=None,parent=None,smooth=False,c='Truck',uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    if uv:
        l=me.uv_layers.new(name='UV')
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); coll(c).objects.link(o)
    if mat: me.materials.append(mat)
    if parent: o.parent=parent
    return o
def empty(name,parent=None,loc=(0,0,0),c='Truck'):
    o=bpy.data.objects.new(name,None); coll(c).objects.link(o); o.location=loc; o.parent=parent; return o
def bevel(o,w=.012,seg=2):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=.6; return o
def box(name,c,s,mat,parent=None,b=.01,rot=None,col='Truck'):
    x,y,z=[v/2 for v in s]
    V=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o=obj(name,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,parent,c=col)
    o.location=c
    if rot:o.rotation_euler=rot
    if b: bevel(o,min(b,min(s)*.4))
    return o
def loft(name,rings,mat,parent=None,cap=True,closed=True,c='Truck',smooth=True):
    n=len(rings[0]); V=[p for r in rings for p in r]; F=[]
    for i in range(len(rings)-1):
        for j in range(n if closed else n-1):
            k=(j+1)%n; F.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if cap: F+= [tuple(range(n))[::-1],tuple(range((len(rings)-1)*n,len(rings)*n))]
    return obj(name,V,F,mat,parent,smooth,c)
def tube(name,pts,r,mat,parent=None,n=10,c='Truck',closed=False):
    pts=[Vector(p) for p in pts]; R=[]
    for i,p in enumerate(pts):
        a=pts[i-1] if i or closed else p; b=pts[(i+1)%len(pts)] if i<len(pts)-1 or closed else p
        t=(b-a).normalized(); u=t.cross(Vector((0,0,1)) if abs(t.z)<.95 else Vector((1,0,0))).normalized(); v=t.cross(u)
        rr=r[i] if hasattr(r,'__len__') else r
        R.append([tuple(p+(u*math.cos(k*math.tau/n)+v*math.sin(k*math.tau/n))*rr) for k in range(n)])
    if closed: R.append(R[0])
    return loft(name,R,mat,parent,cap=not closed,c=c)
def lathe(name,prof,mat,parent=None,n=48,c='Truck'):
    """profile (radius, y) revolved about the Y axis"""
    R=[[(r*math.cos(k*math.tau/n),y,r*math.sin(k*math.tau/n)) for k in range(n)] for r,y in prof]
    return loft(name,R,mat,parent,cap=False,c=c)
def sph(name,loc,s,mat,parent=None,c='Truck',seg=24):
    R=[[(math.sin(math.pi*i/12)*math.cos(k*math.tau/seg),math.sin(math.pi*i/12)*math.sin(k*math.tau/seg),math.cos(math.pi*i/12)) for k in range(seg)] for i in range(13)]
    o=loft(name,R,mat,parent,cap=False,c=c); o.location=loc; o.scale=s if hasattr(s,'__len__') else (s,)*3; return o
def quad(name,pts,mat,parent=None,c='Truck',nx=1,ny=1):
    """bilinear panel, pts = bl,br,tr,tl as seen from the front; uv 0..1"""
    a,b,cc,d=[Vector(p) for p in pts]; V=[];U=[];F=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny; V.append(tuple((a*(1-u)+b*u)*(1-v)+(d*(1-u)+cc*u)*v)); U.append((u,v))
    for j in range(ny):
        for i in range(nx): k=j*(nx+1)+i; F.append((k,k+1,k+nx+2,k+nx+1))
    return obj(name,V,F,mat,parent,c=c,uv=U)
# ---------- materials
class NT:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.p=s.t.nodes['Principled BSDF']
    def n(s,ty,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,b in k.items():
            if a[0]=='_': x.inputs[a[1:].replace('_',' ')].default_value=b
            else: setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def noise(s,scale,detail=6,co='Object',rough=.6,vec=None):
        x=s.n('TexNoise',_Scale=scale,_Detail=detail,_Roughness=rough)
        s.l(vec or s.n('TexCoord').outputs[co],x.inputs['Vector']); return x.outputs[0]
    def ramp(s,f,a,b,ca=(0,0,0,1),cb=(1,1,1,1)):
        r=s.n('ValToRGB'); e=r.color_ramp.elements; e[0].position=a;e[1].position=b;e[0].color=ca;e[1].color=cb; s.l(f,r.inputs[0]); return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('MixRGB',blend_type=mode)
        for i,v in enumerate((f,a,b)):
            if hasattr(v,'links'): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v if i==0 else (*v[:3],1)
        return x.outputs[0]
    def img(s,path,vec=None,data=False):
        x=s.n('TexImage'); x.image=bpy.data.images.load(path,check_existing=True)
        if data: x.image.colorspace_settings.name='Non-Color'
        if vec: s.l(vec,x.inputs[0])
        return x.outputs[0]
    def bump(s,h,st=.3,d=.01):
        b=s.n('Bump',_Strength=st,_Distance=d); s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.p.inputs['Normal'])
    def set(s,**k):
        for a,v in k.items():
            i=s.p.inputs[a.replace('_',' ')]
            if hasattr(v,'links'): s.l(v,i)
            else: i.default_value=(*v,1) if hasattr(v,'__len__') and len(v)==3 else v
        return s.m
def painted(name,col=None,img=None,wear=.5,rough=.32):
    t=NT(name); base=t.img(os.path.join(PAINT,img)) if img else col
    w=t.ramp(t.noise(5,10),.50,.62); s=t.ramp(t.noise(38,8),.46,.6)
    k=t.mix(1.,w,s,'MULTIPLY'); k=t.mix(wear,(0,0,0),k)
    rust=t.ramp(t.noise(22),.35,.7,(.10,.035,.015,1),(.26,.10,.04,1))
    c=t.mix(k,base,rust); d=t.ramp(t.noise(1.7,5),.35,.75); c=t.mix(t.mix(.38,(0,0,0),d),c,(.23,.13,.075))
    t.bump(k,.25,-.003)
    return t.set(Base_Color=c,Roughness=t.ramp(t.noise(9),.2,.8,(rough-.1,)*3+(1,),(rough+.28,)*3+(1,)),Coat_Weight=.25,Coat_Roughness=.2)
def plain(name,col,rough=.5,metal=0,var=.25,sc=14,bump=0):
    t=NT(name); n=t.noise(sc); c=t.mix(n,[v*(1-var) for v in col],[min(1,v*(1+var)) for v in col])
    if bump: t.bump(n,bump,.01)
    return t.set(Base_Color=c,Roughness=rough,Metallic=metal)
def wood(name,a,b,axis=0,sc=3):
    t=NT(name); m=t.n('Mapping'); t.l(t.n('TexCoord').outputs['Object'],m.inputs[0]); v=[sc*9]*3; v[axis]=sc*.5; m.inputs['Scale'].default_value=v
    n=t.noise(1.6,9,vec=m.outputs[0]); o=t.n('ObjectInfo').outputs['Random']
    c=t.ramp(n,.3,.72,(*a,1),(*b,1)); h=t.n('HueSaturation'); t.l(c,h.inputs['Color'])
    mr=t.n('MapRange'); mr.inputs[3].default_value=.65; mr.inputs[4].default_value=1.3; t.l(o,mr.inputs[0]); t.l(mr.outputs[0],h.inputs['Value'])
    t.bump(n,.5,.008); return t.set(Base_Color=h.outputs[0],Roughness=.62)
def emit(name,col,s):
    t=NT(name); return t.set(Base_Color=col,Emission_Color=col,Emission_Strength=s)
