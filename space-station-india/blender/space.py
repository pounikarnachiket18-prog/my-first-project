"""Shared orbital toolkit: ISS, Earth over India, crew spacecraft, sun, render setup. Units = metres (Earth at 1/20 scale & distance)."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
D="/home/user/data/"
import os; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ES=1/20; RE=6371000*ES

def reset(w=720,h=1280,spp=64,exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine="CYCLES"; c=s.cycles
    c.device="CPU"; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
    c.use_denoising=True
    try: c.denoiser="OPENIMAGEDENOISE"
    except Exception as e: print("denoiser",e)
    c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=16; c.sample_clamp_indirect=4
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.fps=30
    s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.view_settings.exposure=exposure
    s.render.use_persistent_data=True; s.render.compositor_device="CPU"; s.render.compositor_denoise_device="CPU"
    wd=bpy.data.worlds.new("W"); s.world=wd; wd.use_nodes=True
    return s

def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o

def load_iss():
    with bpy.data.libraries.load(D+"iss/iss.blend") as (a,b): b.objects=a.objects
    for o in b.objects: link(o)
    r=bpy.data.objects["ISS_ROOT"]; r.scale.y=-abs(r.scale.y)   # NASA frame has a negative axis: undo the mirror (port = -Y, text reads correctly)
    return r

# ---------- material helpers
def mat(name,col=(.8,.8,.8),rough=.5,metal=0.,emit=None,es=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=es
    return m
class NT:
    def __init__(s,m): s.t=m.node_tree; s.n=s.t.nodes
    def add(s,ty,**k):
        n=s.n.new(ty)
        for a,v in k.items():
            if a=="inp":
                for i,x in v.items():
                    if isinstance(x,bpy.types.NodeSocket): s.t.links.new(x,n.inputs[i])
                    else: n.inputs[i].default_value=x
            else: setattr(n,a,v)
        return n
    def m(s,op,a,b=0.,c=0.,clamp=False): return s.add("ShaderNodeMath",operation=op,use_clamp=clamp,inp={0:a,1:b,2:c}).outputs[0]
    def v(s,op,a,b=(0,0,0)):
        n=s.add("ShaderNodeVectorMath",operation=op,inp={0:a,1:b}); return n.outputs[1] if op in("DOT_PRODUCT","LENGTH") else n.outputs[0]
    def img(s,path,vec,cs="sRGB",ext="EXTEND"):
        i=bpy.data.images.load(path,check_existing=True); i.colorspace_settings.name=cs
        return s.add("ShaderNodeTexImage",image=i,extension=ext,interpolation="Cubic",inp={"Vector":vec})
    def mix(s,f,a,b,ty="MIX"):
        n=s.add("ShaderNodeMix",data_type="RGBA",blend_type=ty); L=s.t.links
        for sock,x in((n.inputs[0],f),(n.inputs[6],a),(n.inputs[7],b)):
            if isinstance(x,bpy.types.NodeSocket): L.new(x,sock)
            else: sock.default_value=x if not isinstance(x,tuple) or len(x)==4 else (*x,1)
        return n.outputs[2]
    def l(s,a,b): s.t.links.new(a,b)

# ---------- Earth
def _patch(name,R,lon0,lon1,lat0,lat1,nx,ny):
    lo=np.radians(np.linspace(lon0,lon1,nx+1)); la=np.radians(np.linspace(lat0,lat1,ny+1)); LO,LA=np.meshgrid(lo,la)
    v=np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1).reshape(-1,3)*R
    i=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); uv=me.uv_layers.new(name="UV")
    U,V=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1)); uvv=np.stack([U,V],-1).reshape(-1,2)[f.reshape(-1)]
    uv.data.foreach_set("uv",uvv.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    return bpy.data.objects.new(name,me)

def earth(lat=17,lon=73,heading=0,alt_km=408,sun=Vector((0,0,1)),clouds=.75,cloud_rot=0.,limb=1.0):
    """Places the globe so (lat,lon) is directly under the world origin; world +Y points `heading` deg from north."""
    e=bpy.data.objects.new("EARTH",None); link(e)
    g=_patch("globe",RE*.9995,-180,180,-90,90,360,180); p=_patch("india",RE,60,98,2,38,304,288); c=_patch("clouds",RE*1.0012,-180,180,-90,90,360,180)
    a=_patch("atmo",RE*(1+70/6371),-180,180,-90,90,360,180)
    for o in(g,p,c,a): link(o,e)
    la,lo=math.radians(lat),math.radians(lon)
    up=Vector((math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la))); north=(Vector((0,0,1))-up*up.z).normalized(); east=north.cross(up)
    h=math.radians(heading); fwd=north*math.cos(h)+east*math.sin(h); right=fwd.cross(up)
    e.matrix_world=Matrix.Translation((0,0,-(RE+alt_km*1000*ES)))@Matrix((right,fwd,up)).to_4x4()
    C=Vector((0,0,-(RE+alt_km*1000*ES))); sun=sun.normalized()
    def surf(name,tex,water,invert):
        m=mat(name,rough=.9); n=NT(m); b=n.n["Principled BSDF"]; uv=n.add("ShaderNodeUVMap").outputs[0]
        t=n.img(tex,uv).outputs[0]; w=n.img(water,uv,"Non-Color").outputs[0]
        if invert: w=n.m("LESS_THAN",w,.5)
        n.l(t,b.inputs["Base Color"]); n.l(n.m("ADD",.92,n.m("MULTIPLY",w,-.55)),b.inputs["Roughness"]); n.l(n.m("MULTIPLY",w,.35),b.inputs["Specular IOR Level"])
        return m
    g.data.materials.append(surf("globe",D+"earth_color_4096x2048.jpg",D+"earth_landocean_4050x2025.png",True)); p.data.materials.append(surf("india",D+"india_tex.png",D+"india_water.png",False))
    # clouds: real global map broken up with fractal detail
    m=mat("clouds",(.93,.95,.98),1.); n=NT(m); b=n.n["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value=0
    uv=n.add("ShaderNodeUVMap").outputs[0]; mp=n.add("ShaderNodeMapping",inp={"Vector":uv,"Location":(cloud_rot,0,0)}).outputs[0]
    pos=n.v("SCALE",n.add("ShaderNodeTexCoord").outputs["Object"]); pos.node.inputs["Scale"].default_value=1/RE
    warp=n.add("ShaderNodeTexNoise",inp={"Vector":pos,"Scale":60,"Detail":6}).outputs["Color"]; wv=n.add("ShaderNodeVectorMath",operation="MULTIPLY_ADD",inp={0:warp,1:(.006,.006,0),2:mp}).outputs[0]
    base=n.img(D+"earth_clouds_4096x2048.jpg",wv,"Non-Color","REPEAT").outputs[0]
    d1=n.add("ShaderNodeTexNoise",inp={"Vector":pos,"Scale":140,"Detail":12,"Roughness":.62,"Distortion":.5}).outputs[0]
    dens=n.m("MULTIPLY",n.m("ADD",base,n.m("MULTIPLY",n.m("SUBTRACT",d1,.52),1.7)),n.m("SMOOTHSTEP",.06,.35,base) if False else n.m("MULTIPLY",base,3.0,clamp=True))
    al=n.m("MULTIPLY",n.m("MULTIPLY",n.m("SUBTRACT",dens,.30),1.7,clamp=True),clouds); n.l(al,b.inputs["Alpha"])
    c.data.materials.append(m)
    # atmosphere: exact impact-parameter limb + aerial haze
    m=mat("atmo"); n=NT(m); n.n.clear(); out=n.add("ShaderNodeOutputMaterial"); geo=n.add("ShaderNodeNewGeometry")
    rel=n.v("SUBTRACT",geo.outputs["Position"],tuple(C)); rel=n.v("SCALE",rel); rel.node.inputs["Scale"].default_value=1/RE
    bimp=n.v("LENGTH",n.v("CROSS_PRODUCT",rel,geo.outputs["Incoming"]))
    out_h=n.m("SUBTRACT",bimp,1.0); space=n.m("GREATER_THAN",out_h,0)
    aL=n.m("MULTIPLY",n.m("EXPONENT",n.m("MULTIPLY",n.m("MAXIMUM",out_h,0),-6371/11.)),.96*limb)
    cosg=n.m("SQRT",n.m("MAXIMUM",n.m("SUBTRACT",1.0,n.m("MULTIPLY",bimp,bimp)),.0009))
    aH=n.m("SUBTRACT",1.0,n.m("EXPONENT",n.m("DIVIDE",-.055,cosg)))
    alp=n.m("ADD",n.m("MULTIPLY",space,aL),n.m("MULTIPLY",n.m("SUBTRACT",1,space),aH),clamp=True)
    hi=n.m("MULTIPLY",out_h,6371/45.,clamp=True)
    col=n.mix(hi,(.36,.62,1.0),(.05,.20,.95)); dayl=n.m("MULTIPLY",n.m("ADD",n.v("DOT_PRODUCT",n.v("NORMALIZE",rel),tuple(sun)),.12),2.2,clamp=True)
    em=n.add("ShaderNodeEmission",inp={"Color":col,"Strength":n.m("MULTIPLY",dayl,1.15)}); tr=n.add("ShaderNodeBsdfTransparent")
    front=n.m("SUBTRACT",1,geo.outputs["Backfacing"]) # single-count the shell
    mx=n.add("ShaderNodeMixShader",inp={0:n.m("MULTIPLY",alp,front),1:tr.outputs[0],2:em.outputs[0]}); n.l(mx.outputs[0],out.inputs[0]); a.data.materials.append(m)
    a.visible_shadow=False; a.visible_diffuse=False; a.visible_glossy=False; c.visible_shadow=True
    return e

def sun_light(dirv,strength=4.2,angle=.6,col=(1,.965,.91)):
    l=bpy.data.lights.new("SUN","SUN"); l.energy=strength; l.angle=math.radians(angle); l.color=col
    o=link(bpy.data.objects.new("SUN",l)); o.rotation_mode="QUATERNION"; o.rotation_quaternion=dirv.normalized().to_track_quat("Z","Y"); return o

def stars(strength=.6):
    w=bpy.context.scene.world; n=NT(w); bg=n.n.get("Background") or n.add("ShaderNodeBackground")
    if not n.n.get("World Output"): n.l(bg.outputs[0],n.add("ShaderNodeOutputWorld").inputs[0])
    tc=n.add("ShaderNodeTexCoord").outputs["Generated"]
    vo=n.add("ShaderNodeTexVoronoi",inp={"Vector":tc,"Scale":170}); wn=n.add("ShaderNodeTexWhiteNoise",inp={"Vector":vo.outputs["Position"]}).outputs[0]
    pt=n.m("MULTIPLY",n.m("LESS_THAN",vo.outputs["Distance"],.055),n.m("POWER",wn,9.)); lp=n.add("ShaderNodeLightPath").outputs[0]
    n.l(n.m("MULTIPLY",n.m("MULTIPLY",pt,lp),strength*6),bg.inputs[1]); bg.inputs[0].default_value=(.85,.9,1,1)

# ---------- crew spacecraft (NASA Commercial Crew style capsule + trunk). Local +Z = docking axis, origin = docking face
def lathe(name,prof,seg,mt,parent,smooth=True):
    v=[];f=[]
    for r,z in prof:
        for k in range(seg): a=2*math.pi*k/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mt); o=link(bpy.data.objects.new(name,me),parent)
    for p in me.polygons: p.use_smooth=smooth
    me.validate(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.set_sharp_from_angle(angle=math.radians(32))
    return o
def box(name,size,loc,mt,parent,bev=0,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges,offset=bev,segments=3,affect="EDGES")
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mt); o=link(bpy.data.objects.new(name,me),parent); o.location=loc
    if rot: o.rotation_euler=rot
    return o

def hull_mat(name,col,rough=.45,panel=1.):
    m=mat(name,col,rough); n=NT(m); b=n.n["Principled BSDF"]; tc=n.add("ShaderNodeTexCoord").outputs["Object"]
    no=n.add("ShaderNodeTexNoise",inp={"Vector":tc,"Scale":3.5,"Detail":8,"Roughness":.65}).outputs[0]
    n.l(n.mix(n.m("MULTIPLY",n.m("SUBTRACT",no,.42),1.3,clamp=True),(*col,1),tuple(x*.72 for x in col)+(1,)),b.inputs["Base Color"])
    n.l(n.m("ADD",rough-.12,n.m("MULTIPLY",no,.25)),b.inputs["Roughness"])
    n.l(n.add("ShaderNodeBump",inp={"Strength":.06*panel,"Distance":.02,"Height":n.add("ShaderNodeTexNoise",inp={"Vector":tc,"Scale":22,"Detail":3}).outputs[0]}).outputs[0],b.inputs["Normal"])
    return m

def nasa_worm(parent,width,mt):
    before=set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=D+"nasa.svg"); new=[o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update(); vs=[];fs=[]
    for o in new:
        o.data.dimensions="2D"; o.data.fill_mode="BOTH"; o.data.resolution_u=8; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); k=len(vs)
        vs+=[tuple(o.matrix_world@v.co) for v in me.vertices]; fs+=[tuple(i+k for i in p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
    V=np.array(vs); V-=(V.max(0)+V.min(0))/2; V*=width/np.ptp(V[:,0]); return V,fs

def wrap_logo(name,V,F,mt,parent,radius_at,z0,ang,off=.012,vertical=False,flip=False):
    """Bend a flat logo around the hull."""
    if vertical: V=np.stack([-V[:,1],V[:,0],V[:,2]],1)*(np.array([-1,-1,1]) if flip else 1)
    # subdivide long faces so the wrap follows curvature
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=bm.faces)
    for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.12],cuts=1); bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts:
        z=z0+v.co.y; r=radius_at(z); a=ang+v.co.x/r; v.co=((r+off)*math.cos(a),(r+off)*math.sin(a),z)
    bm.to_mesh(me); bm.free(); me.materials.append(mt); return link(bpy.data.objects.new(name,me),parent)

def crew_ship():
    R=bpy.data.objects.new("SHIP",None); link(R)
    white=hull_mat("ship_white",(.82,.82,.80)); grey=hull_mat("ship_grey",(.33,.34,.36)); dark=mat("ship_dark",(.018,.02,.024),.35); metal=mat("ship_metal",(.62,.62,.6),.28,1.); blk=mat("ship_black",(.01,.01,.012),.25)
    glass=mat("ship_glass",(.004,.006,.01),.04); glass.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=1.; gold=mat("gold",(.75,.5,.16),.3,1.)
    cone=lambda z: 1.28+(-z-.55)/(3.75-.55)*(1.98-1.28)           # hull radius at z (z<0 aft of docking face)
    PODS=[math.radians(x) for x in(38,142,218,322)]
    ss=lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    def hull():
        NA,NZ=1440,560; z=np.concatenate([np.linspace(-.55,-3.75,NZ),[-3.80,-3.88,-3.97,-4.05,-4.12]]); an=np.linspace(0,2*np.pi,NA,endpoint=False); AA,ZZ=np.meshgrid(an,z)
        r=1.28+(-ZZ-.55)/(3.75-.55)*.70; tail=ZZ<-3.75; r[tail]=np.interp(-ZZ[tail],[3.75,3.80,3.97,4.05,4.12],[1.98,1.985,1.96,1.92,1.86])
        r=np.where(ZZ>-.75,r-.05*(1-ss(-ZZ,.55,.75))**2,r); dark=np.zeros_like(r); glass=np.zeros_like(r)
        rr=lambda x,y,w,h,c: np.hypot(np.maximum(np.abs(x)-w+c,0),np.maximum(np.abs(y)-h+c,0))-c  # rounded-rect SDF
        for a in PODS:
            d=(AA-a+np.pi)%(2*np.pi)-np.pi; x=d*r
            side=1-ss(np.abs(x),.40,.66); prof=ss(-ZZ,1.75,3.1)*(1-ss(-ZZ,3.42,3.60)); r=r+.34*side*prof
            for dx in(-.21,.21):                                   # paired SuperDraco exits, scarfed into the pod
                q=np.hypot((x-dx)/.155,(ZZ+3.44)/.20); r=r-.13*(1-ss(q,.55,1.0)); dark=np.maximum(dark,1-ss(q,.86,1.0))
            for dx,dz in((-.20,-2.62),(0,-2.62),(.20,-2.62)):       # Draco RCS
                q=np.hypot(x-dx,ZZ-dz)/.066; r=r-.04*(1-ss(q,.6,1.)); dark=np.maximum(dark,1-ss(q,.85,1.))
        for a in(68,112,248,292):
            d=(AA-math.radians(a)+np.pi)%(2*np.pi)-np.pi; x=d*r; f=rr(x,ZZ+1.95,.235,.33,.11); g=rr(x,ZZ+1.95,.19,.285,.08)
            r=r-.022*(1-ss(f,-.02,.004)); dark=np.maximum(dark,1-ss(f,-.006,.004)); glass=np.maximum(glass,1-ss(g,-.004,.003))
        seam=np.zeros_like(r)
        for z0 in(-1.22,-3.02): seam=np.maximum(seam,1-ss(np.abs(ZZ-z0),.004,.011))
        for a in range(0,360,45):
            d=(AA-math.radians(a+.1)+np.pi)%(2*np.pi)-np.pi; seam=np.maximum(seam,(1-ss(np.abs(d*r),.004,.010))*(ZZ<-1.22)*(ZZ>-3.72))
        d=(AA-math.radians(180)+np.pi)%(2*np.pi)-np.pi; h=rr(d*r,ZZ+2.05,.42,.46,.16); seam=np.maximum(seam,1-ss(np.abs(h),.006,.016))   # side hatch
        r=r-.008*seam; dark=np.maximum(dark,seam*.55); dark=np.maximum(dark,(ZZ<-3.79)*1.)
        V=np.stack([r*np.cos(AA),r*np.sin(AA),ZZ],-1).reshape(-1,3); n=len(z); i=np.arange(n*NA).reshape(n,NA); j=np.roll(i,-1,1); F=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4)
        me=bpy.data.meshes.new("capsule"); me.from_pydata(V.tolist(),[],F.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(F))
        for nm,q in(("dark",dark),("glass",glass)): me.attributes.new(nm,"FLOAT","POINT").data.foreach_set("value",q.astype(np.float32).ravel())
        m=hull_mat("hull_paint",(.80,.80,.78),.42); n=NT(m); b=n.n["Principled BSDF"]; src=b.inputs["Base Color"].links[0].from_socket; rs=b.inputs["Roughness"].links[0].from_socket
        dk=n.add("ShaderNodeAttribute",attribute_name="dark").outputs["Fac"]; gl=n.add("ShaderNodeAttribute",attribute_name="glass").outputs["Fac"]
        n.l(n.mix(gl,n.mix(dk,src,(.022,.022,.024)),(.004,.006,.012)),b.inputs["Base Color"]); n.l(n.m("ADD",n.m("MULTIPLY",rs,n.m("SUBTRACT",1,gl)),.03),b.inputs["Roughness"])
        me.materials.append(m); return link(bpy.data.objects.new("capsule",me),R)
    hull(); lathe("collar",[(1.05,-.42),(1.18,-.44),(1.235,-.55)],128,white,R)
    lathe("heatshield",[(1.86,-4.12),(1.80,-4.2),(1.2,-4.36),(.01,-4.44)],96,dark,R)
    # docking system: soft-capture ring, petals, hooks, tunnel
    lathe("tunnel",[(.72,-.62),(.72,-.02),(.80,0),(.98,0),(1.02,-.05),(1.05,-.42)],96,metal,R); lathe("hatch",[(.72,-.45),(.6,-.40),(.15,-.36),(.01,-.36)],64,white,R)
    lathe("seal",[(.90,.0),(.905,.016),(.925,.016),(.93,.0)],96,blk,R); lathe("scs_ring",[(.62,.10),(.62,.17),(.69,.17),(.69,.10),(.62,.10)],96,metal,R)
    for k in range(6): a=k*math.pi/3; box("scs_leg",(.035,.035,.30),(.68*math.cos(a+.12),.68*math.sin(a+.12),-.02),metal,R,rot=(.25*math.sin(a),-.25*math.cos(a),a))
    for k in range(3):
        a=k*2*math.pi/3; p=box("petal",(.03,.34,.26),(.60*math.cos(a),.60*math.sin(a),.27),metal,R,bev=.012); p.rotation_euler=(0,-.38,a); p.rotation_mode="XYZ"
    for k in range(12): a=k*math.pi/6+.13; box("hook",(.09,.07,.05),(.86*math.cos(a),.86*math.sin(a),.012),gold if k%2 else metal,R,bev=.01,rot=(0,0,a))
    # nose cone, hinged open
    h=bpy.data.objects.new("NOSE_HINGE",None); link(h,R); h.location=(0,1.22,-.42); h.rotation_euler=(math.radians(-112),0,0)
    prof=[(1.24,0),(1.20,.22),(1.05,.55),(.80,.85),(.45,1.05),(.01,1.13)]; nc=lathe("nosecone",prof,96,white,h); nc.location=(0,-1.22,0); ni=lathe("nose_in",[(r*.95,z*.93) for r,z in prof],96,grey,h); ni.location=(0,-1.22,0)
    # trunk, half radiator / half solar, fins
    T0,T1=-4.18,-7.85; lathe("trunk",[(1.80,T0),(1.88,T0-.05),(1.88,T1),(1.78,T1),(1.78,T0-.3)],128,white,R)
    cell=mat("ship_cells",(.012,.016,.035),.16,.3); n=NT(cell); b=n.n["Principled BSDF"]; tc=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:tc}); an=n.m("MULTIPLY",n.m("ARCTAN2",sp.outputs[1],sp.outputs[0]),1.9)
    g=n.m("MAXIMUM",n.m("LESS_THAN",n.m("FRACT",n.m("MULTIPLY",an,6.)),.06),n.m("LESS_THAN",n.m("FRACT",n.m("MULTIPLY",sp.outputs[2],4.)),.05)); n.l(n.mix(g,(.010,.014,.036),(.32,.33,.35)),b.inputs["Base Color"])
    v=[];f=[];N=60
    for i in range(N+1):
        a=math.radians(2)+math.radians(176)*i/N; v+= [(1.895*math.cos(a),1.895*math.sin(a),T0-.12),(1.895*math.cos(a),1.895*math.sin(a),T1+.06)]
    f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N)]; me=bpy.data.meshes.new("cells"); me.from_pydata(v,[],f); me.materials.append(cell); o=link(bpy.data.objects.new("cells",me),R)
    for p in me.polygons: p.use_smooth=True
    for a in(math.radians(k) for k in(45,135,225,315)):   # trapezoid fins
        q=[(1.86,T1+.1),(2.62,T1+.1),(2.62,T1+1.1),(1.86,T1+2.3)]; v=[(x*math.cos(a)-t*math.sin(a),x*math.sin(a)+t*math.cos(a),z) for t in(-.035,.035) for x,z in q]
        me=bpy.data.meshes.new("fin"); me.from_pydata(v,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(white); link(bpy.data.objects.new("fin",me),R)
    for z in(T0-.6,T1+.55): lathe("trunkseam",[(1.884,z+.01),(1.884,z-.01)],128,grey,R)
    # the channel's full logo, printed straight on the capsule's white hull, both sides
    lg=mat("jki_print",(.62,.006,.012),.42); n=NT(lg); b=n.n["Principled BSDF"]; t=n.img(HERE+"/assets/justknowit-white.png",n.add("ShaderNodeUVMap").outputs[0],ext="CLIP"); n.l(t.outputs[1],b.inputs["Alpha"]); LL,LH,MX,MZ=1.55,.670,24,16
    for a0 in(270,90):
        v=[];uv=[]
        for i in range(MX+1):
            for k in range(MZ+1): y=(i/MX-.5)*LH; z=-2.95+(k/MZ-.5)*LL; q=cone(z); a=math.radians(a0)-y/q; v.append(((q+.012)*math.cos(a),(q+.012)*math.sin(a),z)); uv.append((k/MZ,i/MX))
        f=[(i*(MZ+1)+k,i*(MZ+1)+k+1,(i+1)*(MZ+1)+k+1,(i+1)*(MZ+1)+k) for i in range(MX) for k in range(MZ)]; me=bpy.data.meshes.new("jki_caps"); me.from_pydata(v,[],f); u=me.uv_layers.new(name="UV")
        for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
        for p in me.polygons: p.use_smooth=True
        me.materials.append(lg); link(bpy.data.objects.new("jki_caps",me),R)
    # JUST KNOW IT livery panel (channel artwork) on the white half of the trunk
    lm=mat("jki",(.53,.002,.006),.38); n=NT(lm); b=n.n["Principled BSDF"]; t=n.img(HERE+"/assets/justknowit-white.png",n.add("ShaderNodeMapping",vector_type="POINT",inp={"Vector":n.add("ShaderNodeUVMap").outputs[0],"Location":(-.09,-.125,0),"Scale":(1.18,1.25,1)}).outputs[0],ext="CLIP"); n.l(n.mix(t.outputs[1],(.53,.002,.006),(.9,.9,.9)),b.inputs["Base Color"])
    L,H,NX=2.9,1.30,40; z0=(T0+T1)/2; v=[];f=[];uv=[]
    for i in range(NX+1):
        for k in range(2):
            y=(i/NX-.5)*H; a=math.radians(270)-y/1.89; v.append((1.892*math.cos(a),1.892*math.sin(a),z0+(k-.5)*L)); uv.append((k,i/NX))
    f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(NX)]; me=bpy.data.meshes.new("jki"); me.from_pydata(v,[],f); u=me.uv_layers.new(name="UV")
    for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
    for p in me.polygons: p.use_smooth=True
    me.materials.append(lm); link(bpy.data.objects.new("jki_panel",me),R)
    return R

def cam(loc,target,lens=35,roll=0,dof=None,fstop=4):
    c=bpy.data.cameras.new("CAM"); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.clip_start=.05; c.clip_end=5e6
    o=link(bpy.data.objects.new("CAM",c)); o.location=loc; o.rotation_mode="QUATERNION"; aim(o,target,roll); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=fstop
    return o
def aim(o,target,roll=0,up=Vector((0,0,1))):
    f=(Vector(target)-Vector(o.location)).normalized(); r=f.cross(up).normalized(); u=r.cross(f); q=Matrix((r,u,-f)).transposed().to_quaternion(); o.rotation_quaternion=q@Quaternion((0,0,1),math.radians(roll))
def dock_pose(ship,dist,roll=0):
    """Ship on the forward port (IDA-2) axis, `dist` metres short of contact. ISS forward = -X."""
    ship.matrix_world=Matrix.Translation((-18.0-dist,.05,-6.0))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(math.radians(roll),4,'Z')
def render(path):
    s=bpy.context.scene; s.render.filepath=path; s.render.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True)
