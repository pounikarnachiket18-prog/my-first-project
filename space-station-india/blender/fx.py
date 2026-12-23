"""Effects kit: burning fragments cut from the real NASA ISS parts, volumetric trails, plasma, impact plumes, tumbling debris."""
from space import *
import bmesh
def val(n,x=0.): v=n.add("ShaderNodeValue"); v.outputs[0].default_value=x; return v
def ss(n,a,b,x):
    """smoothstep a..b"""
    q=n.add("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP"); q.inputs[1].default_value=a; q.inputs[2].default_value=b; n.l(x,q.inputs[0]) if hasattr(x,"links") else None; return q.outputs[0]
def dombox(name,lo,hi,m):
    lo,hi=Vector(lo),Vector(hi); v=[(x,y,z) for z in(lo.z,hi.z) for x,y in((lo.x,lo.y),(hi.x,lo.y),(hi.x,hi.y),(lo.x,hi.y))]; me=bpy.data.meshes.new(name); me.from_pydata(v,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(m); o=link(bpy.data.objects.new(name,me)); o.rotation_mode="QUATERNION"; return o
def volmat(name): m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m); n.n.clear(); return m,n,n.add("ShaderNodeOutputMaterial")
def noise(n,vec,sc,det=6,ro=.6,out=0,dist=0.): return n.add("ShaderNodeTexNoise",inp={"Vector":vec,"Scale":sc,"Detail":det,"Roughness":ro,"Distortion":dist}).outputs[out]

# ---------- fragments: real station parts, scorched
def iss_objects(): return [o for o in bpy.data.objects if o.type=="MESH"]
def scorch(o,soot=.6,glow=0.):
    """burnt paint and heat-glow on copies of the original materials. returns the glow controls"""
    G=[]
    for i,sl in enumerate(o.data.materials):
        if not sl: continue
        m=sl.copy(); o.data.materials[i]=m; n=NT(m); b=next((x for x in n.n if x.type=="BSDF_PRINCIPLED"),None)
        if not b: continue
        p=n.add("ShaderNodeTexCoord").outputs["Object"]; a=noise(n,p,.35,9,.7); s_=n.m("MULTIPLY",ss(n,.62-soot*.45,.72-soot*.30,a),.94); bc=b.inputs["Base Color"]
        src=bc.links[0].from_socket if bc.links else tuple(bc.default_value)[:3]; n.l(n.mix(s_,src,(.018,.015,.013)),bc)
        g=val(n,glow); h=n.m("POWER",ss(n,.50,.78,noise(n,p,.9,6,.65)),2.); b.inputs["Emission Color"].default_value=(1,.22,.035,1); n.l(n.m("MULTIPLY",h,g.outputs[0]),b.inputs["Emission Strength"]); G.append(g)
    return G
def fragment(name,keys,soot=.6,glow=0.,keep=False):
    """join every ISS object whose name starts with one of keys; origin at its centre"""
    if "ISS_ROOT" not in bpy.data.objects: load_iss(); bpy.context.view_layer.update()
    src=[o for o in iss_objects() if o.name.startswith(tuple(keys)) and not o.get("fr")]; new=[]
    cs=[np.array([o.matrix_world@Vector(q) for q in o.bound_box]).mean(0) for o in src]; md=np.median(cs,0); src=[o for o,c in zip(src,cs) if np.linalg.norm(c-md)<14]
    for o in src:
        me=o.data.copy(); me.transform(o.matrix_world)
        if o.matrix_world.determinant()<0: me.flip_normals()
        q=link(bpy.data.objects.new(name,me)); q["fr"]=1; new.append(q)
    with bpy.context.temp_override(active_object=new[0],object=new[0],selected_objects=new,selected_editable_objects=new): bpy.ops.object.join()
    o=new[0]; P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",P); P=P.reshape(-1,3); c=(P.min(0)+P.max(0))/2; o.data.transform(Matrix.Translation(-Vector(c.tolist()))); o["home"]=c.tolist(); o.rotation_mode="QUATERNION"
    GL[o.name]=scorch(o,soot,glow); print("FRAG",name,len(src),"parts size",np.round(np.ptp(P,0),1)); return o
GL={}
def clear_iss():
    for o in list(bpy.data.objects):
        if not o.get("fr") and (o.name=="ISS_ROOT" or o.name in ISSN): bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
ISSN=set()
def frag_only(specs,**k):
    """load the station, cut out the named fragments, drop the rest"""
    before={o.name for o in bpy.data.objects}; load_iss(); bpy.context.view_layer.update(); ISSN.update(o.name for o in bpy.data.objects if o.name not in before); r=[fragment(n,ks,**k) for n,ks in specs]; clear_iss(); return r
F_MOD=("Columbus","Node2"); F_LAB=("USLab","Node1"); F_TRUSS=("Truss_S1","Truss_S3","S1_Radiator"); F_WING=("S4_Array_3A","S4_3A"); F_RUS=("Zarya","FGB","Zvezda","SM_")

# ---------- volumes
FIRE=[(0,(.9,.10,.01)),(.45,(1,.32,.04)),(1,(1,.78,.42))]
class Trail:
    """smoke/fire wake. local +X points backwards along the path; noise is pinned to the world through `adv`."""
    def __init__(s,name,L,r0,r1,dens=.10,col=(.20,.185,.17),fire=0.,Lf=30.,scale=None,fade=1.):
        m,n,out=volmat(name); W=(r0+r1)*1.25+2; s.o=dombox(name,(-r0*1.2,-W,-W),(L,W,W),m); s.adv=val(n); s.k=val(n,1.); s.f=val(n,fire); p=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:p}); x,y,z=sp.outputs; pa=n.add("ShaderNodeCombineXYZ",inp={0:n.m("SUBTRACT",x,s.adv.outputs[0]),1:y,2:z}).outputs[0]
        t=n.m("DIVIDE",x,L,clamp=True); R=n.m("ADD",r0,n.m("MULTIPLY",n.m("POWER",t,.62),r1)); sc=scale or .9/(r0+.35*r1)
        wv=n.v("SUBTRACT",noise(n,pa,sc*.30,2,.5,"Color"),(.5,.5,.5)); ws=n.add("ShaderNodeSeparateXYZ",inp={0:wv}); amp=n.m("MULTIPLY",R,n.m("MULTIPLY",ss(n,0,.35,t),2.6)); yy=n.m("ADD",y,n.m("MULTIPLY",ws.outputs[1],amp)); zz=n.m("ADD",z,n.m("MULTIPLY",ws.outputs[2],amp)); rr=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",yy,yy),n.m("MULTIPLY",zz,zz)))
        nz=noise(n,pa,sc,7,.62); d=n.m("ADD",n.m("SUBTRACT",1,n.m("DIVIDE",rr,R)),n.m("MULTIPLY",n.m("SUBTRACT",nz,.55),2.4)); d=n.m("MULTIPLY",d,2.6,clamp=True); d=n.m("MULTIPLY",d,n.m("POWER",n.m("SUBTRACT",1,t),fade)); d=n.m("MULTIPLY",d,ss(n,-r0*1.2,r0*.8,x))
        dn=n.m("MULTIPLY",n.m("MULTIPLY",d,dens),s.k.outputs[0]); v=n.add("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value=(*col,1); v.inputs["Anisotropy"].default_value=.25; n.l(dn,v.inputs["Density"])
        if fire: 
            q=n.m("POWER",n.m("SUBTRACT",1,n.m("DIVIDE",n.m("MAXIMUM",x,0),Lf),clamp=True),1.6); e=n.m("MULTIPLY",n.m("MULTIPLY",d,q),ss(n,.40,.66,noise(n,pa,sc*1.7,5,.6))); cr=n.add("ShaderNodeValToRGB",inp={0:n.m("MULTIPLY",e,1.2)}); E_=cr.color_ramp; E_.elements[0].color=(*FIRE[0][1],1); E_.elements[1].color=(*FIRE[2][1],1); w=E_.elements.new(.45); w.color=(*FIRE[1][1],1); n.l(cr.outputs[0],v.inputs["Emission Color"]); n.l(n.m("MULTIPLY",e,s.f.outputs[0]),v.inputs["Emission Strength"])
        n.l(v.outputs[0],out.inputs["Volume"])
    def put(s,p,vel,dist): s.o.location=p; s.o.rotation_quaternion=(-Vector(vel)).to_track_quat("X","Z"); s.adv.outputs[0].default_value=dist
class Plume:
    """ground/water impact: rising column, rolling base skirt, brief fireball. update(t seconds after impact)"""
    def __init__(s,name,c,H=110,R=44,S=150,col=(.88,.79,.66),dens=.13,fire=60.,tau=1.5,skirt=9.,sharp=1.7,wind=(0,0)):
        m,n,out=volmat(name); s.H,s.R,s.S,s.tau,s.fire=H,R,S,tau,fire; s.o=dombox(name,(-S,-S,-.6),(S,S,H*1.25),m); s.o.location=c; s.v={k:val(n) for k in("h","r","s","rise","f","k")}; V=lambda k:s.v[k].outputs[0]
        p=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:p}); x,y,z=sp.outputs; x=n.m("SUBTRACT",x,n.m("MULTIPLY",z,wind[0])); y=n.m("SUBTRACT",y,n.m("MULTIPLY",z,wind[1])); r=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",x,x),n.m("MULTIPLY",y,y)))
        rn=n.m("MAXIMUM",r,.5); s_=n.m("DIVIDE",V("s"),rn); pn=n.add("ShaderNodeCombineXYZ",inp={0:x,1:y,2:n.m("SUBTRACT",z,V("rise"))}).outputs[0]; nz=noise(n,pn,1/(R*.62),8,.62,0,.3)
        h=n.m("MINIMUM",n.m("DIVIDE",z,V("h")),1.25); prof=n.m("MULTIPLY",V("r"),n.m("ADD",.42,n.m("MULTIPLY",n.m("POWER",n.m("MAXIMUM",h,0),1.3),.75))); top=n.m("ADD",n.m("MULTIPLY",ss(n,.55,1.08,h),1.7),n.m("MULTIPLY",ss(n,1.0,1.2,h),6))
        a=n.m("SUBTRACT",n.m("ADD",n.m("SUBTRACT",1,n.m("DIVIDE",r,prof)),n.m("MULTIPLY",n.m("SUBTRACT",nz,.52),2*sharp)),top)
        pr=n.add("ShaderNodeCombineXYZ",inp={0:n.m("MULTIPLY",x,n.m("SUBTRACT",1,n.m("MULTIPLY",.25,s_))),1:n.m("MULTIPLY",y,n.m("SUBTRACT",1,n.m("MULTIPLY",.25,s_))),2:n.m("SUBTRACT",z,n.m("MULTIPLY",V("rise"),.25))}).outputs[0]; n2=noise(n,pr,1/(skirt*1.6),7,.6)
        dr=n.add("ShaderNodeCombineXYZ",inp={0:n.m("DIVIDE",x,rn),1:n.m("DIVIDE",y,rn),2:0}).outputs[0]; q=n.m("DIVIDE",r,n.m("MULTIPLY",V("s"),n.m("ADD",.42,n.m("MULTIPLY",noise(n,dr,2.3,5,.6),.95)))); sh=n.m("MULTIPLY",skirt,n.m("ADD",.35,n.m("MULTIPLY",n.m("POWER",n.m("MINIMUM",q,1),2.),1.5))); b=n.m("ADD",n.m("SUBTRACT",1,n.m("DIVIDE",z,sh)),n.m("MULTIPLY",n.m("SUBTRACT",n2,.5),4.2)); b=n.m("SUBTRACT",b,n.m("ADD",n.m("MULTIPLY",ss(n,.55,1.10,q),4),n.m("MULTIPLY",ss(n,1.1,2.,n.m("DIVIDE",z,n.m("MULTIPLY",skirt,2.2))),6)))
        d=n.m("MAXIMUM",n.m("MULTIPLY",a,2.2,clamp=True),n.m("MULTIPLY",n.m("MULTIPLY",b,1.8,clamp=True),.62)); v=n.add("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value=(*col,1); v.inputs["Anisotropy"].default_value=.3; n.l(n.m("MULTIPLY",n.m("MULTIPLY",d,dens),V("k")),v.inputs["Density"])
        if fire: e=n.m("MULTIPLY",n.m("MULTIPLY",n.m("MULTIPLY",a,1.4,clamp=True),ss(n,.45,.68,nz)),n.m("SUBTRACT",1,n.m("DIVIDE",z,H*.62),clamp=True)); v.inputs["Emission Color"].default_value=(1,.20,.022,1); n.l(n.m("MULTIPLY",e,V("f")),v.inputs["Emission Strength"])
        n.l(v.outputs[0],out.inputs["Volume"]); s.update(-1)
    def update(s,t):
        s.o.hide_render=t<=0; t=max(t,.01); g=1-math.exp(-t/s.tau); q=lambda k,x:setattr(s.v[k].outputs[0],"default_value",x)
        q("h",max(3,s.H*g)); q("r",s.R*(.30+.70*(1-math.exp(-t/(s.tau*.8))))); q("s",max(4,s.S*.97*(1-math.exp(-t/(s.tau*1.25))))); q("rise",s.H*.55*g+3*t); w=min(s.S,max(1.12*s.S*.97*(1-math.exp(-t/(s.tau*1.25)))*1.05,s.R*1.9*(.30+.70*(1-math.exp(-t/(s.tau*.8)))))+3); hh=min(s.H*1.25,max(s.H*g*1.22,16.)+4); s.o.data.vertices.foreach_set("co",np.array([(x*w,y*w,z) for z in(-.6,hh) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],np.float32).ravel()); s.o.data.update()   # tight box: far fewer volume steps
        q("f",s.fire*math.exp(-t*2.6)*min(1,t*12)); q("k",min(1,t*8)*1/(1+.05*t))
class Plasma:
    """re-entry sheath: glowing bow layer hugging the body and a streaming ionised wake (emission only)"""
    def __init__(s,name,a,b,L,k=1.):
        m,n,out=volmat(name); s.o=dombox(name,(-a*2.0,-b*4.2,-b*4.2),(L,b*4.2,b*4.2),m); s.adv=val(n); s.k=val(n,k); p=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:p}); x,y,z=sp.outputs; r=n.m("SQRT",n.m("ADD",n.m("MULTIPLY",y,y),n.m("MULTIPLY",z,z)))
        pa=n.add("ShaderNodeCombineXYZ",inp={0:n.m("MULTIPLY",n.m("SUBTRACT",x,s.adv.outputs[0]),.16),1:y,2:z}).outputs[0]; nz=noise(n,pa,1.7/b,7,.65); n3=noise(n,pa,.6/b,3,.5)
        q=n.m("SQRT",n.m("ADD",n.m("POWER",n.m("DIVIDE",x,a*1.22),2),n.m("POWER",n.m("DIVIDE",r,b*1.35),2))); bow=n.m("EXPONENT",n.m("MULTIPLY",n.m("POWER",n.m("DIVIDE",n.m("SUBTRACT",q,1.06),.13),2),-1)); bow=n.m("MULTIPLY",bow,n.m("SUBTRACT",1,ss(n,-a*.5,a*.8,x)))
        wr=n.m("MULTIPLY",b,n.m("ADD",1.25,n.m("MULTIPLY",n.m("DIVIDE",n.m("MAXIMUM",x,0),L),1.9))); wk=n.m("MULTIPLY",n.m("ADD",n.m("SUBTRACT",1,n.m("DIVIDE",r,wr)),n.m("MULTIPLY",n.m("SUBTRACT",nz,.52),2.6)),1.5,clamp=True); wk=n.m("MULTIPLY",n.m("MULTIPLY",wk,ss(n,-a*.9,a*.2,x)),n.m("POWER",n.m("SUBTRACT",1,n.m("DIVIDE",x,L),clamp=True),1.5)); wk=n.m("MULTIPLY",wk,ss(n,.30,.66,n.m("ADD",n.m("MULTIPLY",n3,.55),n.m("MULTIPLY",nz,.45)))); wk=n.m("MULTIPLY",wk,n.m("ADD",.30,n.m("MULTIPLY",.7,ss(n,.25,1.0,n.m("DIVIDE",r,wr)))))
        hot=n.m("DIVIDE",r,n.m("MULTIPLY",wr,1.1),clamp=True); c=n.mix(ss(n,.15,.75,hot),(1,.62,.26),(1,.20,.045)); c=n.mix(n.m("MULTIPLY",ss(n,.65,1.1,hot),.75),c,(.55,.10,.42)); c=n.mix(bow,c,(1,.70,.46)); e=n.m("ADD",n.m("MULTIPLY",bow,.0),n.m("MULTIPLY",wk,.85)); em=n.add("ShaderNodeEmission",inp={"Color":c}); n.l(n.m("MULTIPLY",n.m("MULTIPLY",e,s.k.outputs[0]),1.1/b),em.inputs["Strength"]); n.l(em.outputs[0],out.inputs["Volume"])
    def put(s,p,vel,dist): s.o.location=p; s.o.rotation_quaternion=(-Vector(vel)).to_track_quat("X","Z"); s.adv.outputs[0].default_value=dist

# ---------- instanced debris
class Swarm:
    """N tumbling shards. pos(t)->(N,3) supplied by the shot; hidden when alive(t) is False"""
    def __init__(s,name,ob,N,size,seed=0):
        r=s.r=np.random.default_rng(seed); s.N=N; s.sz=size*np.exp(r.normal(0,.45,N)); s.ax=r.normal(size=(N,3)); s.ax/=np.linalg.norm(s.ax,axis=1)[:,None]; s.w=r.uniform(-6,6,N); s.p0=r.uniform(0,6.28,N); me=bpy.data.meshes.new(name); me.from_pydata(np.zeros((4*N,3)).tolist(),[],np.arange(4*N).reshape(N,4).tolist()); par=s.par=link(bpy.data.objects.new(name,me)); par.instance_type="FACES"; par.use_instance_faces_scale=True; par.instance_faces_scale=1; par.show_instancer_for_render=False; ob.parent=par; ob.location=(0,0,0); s.set(np.zeros((N,3)),0,np.zeros(N,bool))
    def set(s,P,t,alive=None):
        a=s.p0+s.w*t; c,n_=np.cos(a)[:,None],np.sin(a)[:,None]; k=s.ax; rot=lambda v:v*c+np.cross(k,v)*n_+k*(k@v[0])[:,None]*(1-c); X=rot(np.tile([1.,0,0],(s.N,1))); Y=rot(np.tile([0,1.,0],(s.N,1))); h=(s.sz*(1 if alive is None else np.where(alive,1,1e-4)))[:,None]/2; X,Y=X*h,Y*h; v=np.stack([P-X-Y,P+X-Y,P+X+Y,P-X+Y],1).reshape(-1,3); s.par.data.vertices.foreach_set("co",v.astype(np.float32).ravel()); s.par.data.update()
def shard(kind="metal"):
    r=np.random.default_rng(5); bm=bmesh.new()
    if kind=="rock":
        bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: v.co=Vector((v.co.x*(1+r.uniform(-.4,.4)),v.co.y*(.6+r.uniform(-.3,.3)),v.co.z*.8*(1+r.uniform(-.4,.6))))
    else:   # torn, buckled sheet metal with a stub of frame
        n=7; E_=r.uniform(.55,1.,4*n); g=[[None]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                u,v=i/(n-1)-.5,j/(n-1)-.5; a=math.atan2(v,u); k=.62+.38*E_[int((a/6.2832%1)*4*n)%(4*n)] if max(abs(u),abs(v))>.49 else 1.; x,y=u*k,v*.62*k; g[i][j]=bm.verts.new((x,y,.20*math.sin(5.2*x+1.3)*math.cos(4.1*y)+.55*x*y+.05*r.normal()))
        for i in range(n-1):
            for j in range(n-1): (i,j) in((0,0),(5,5),(0,5),(4,0)) or bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
        q=bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((.05,.24,.05))@Matrix.Rotation(.2,4,"Z")@Matrix.Diagonal((1.15,.05,.06,1)))
    me=bpy.data.meshes.new("shard"); bm.to_mesh(me); bm.free(); m=dict(metal=lambda:mat("sh_m",(.5,.5,.5),.3,.8),cell=lambda:mat("sh_c",(.020,.014,.030),.2,.3),foil=lambda:mat("sh_f",(.7,.42,.12),.25,.9),rock=lambda:mat("sh_r",(.16,.125,.09),.95),hot=lambda:mat("sh_h",(.1,.03,.01),.6,0,(1,.35,.06),14.))[kind](); me.materials.append(m); return link(bpy.data.objects.new("shard_"+kind,me))
class Ejecta:
    def __init__(s,c,N=260,v=42,size=.9,kind="rock",seed=1,up=1.):
        s.c=np.array(c,float); s.w=Swarm("ej"+kind,shard(kind),N,size,seed); r=s.w.r; a=r.uniform(0,6.283,N); e=r.uniform(.35,1.45,N); m=v*r.uniform(.3,1,N)**.8; s.v=np.stack([m*np.cos(e)*np.cos(a),m*np.cos(e)*np.sin(a),m*np.sin(e)*up],1)
    def update(s,t):
        T=max(t,0); P=s.c+s.v*T*(1/(1+.12*T)); P[:,2]-=4.9*T*T; s.w.set(P,T,(t>0)&(P[:,2]>s.c[2]-.3))
def shake(t,amp,seed=0): return Vector([amp*(math.sin(t*37.1+seed+i*2.1)+.6*math.sin(t*61.7+seed*1.7+i*4.4)+.4*math.sin(t*23.3+i))/2 for i in range(3)])

class Rain:
    """wreckage coming down all through a shot: each piece has its own landing point and moment, bounces once and lies still"""
    def __init__(s,name,c,rad,N,size,T0,T1,kind="metal",v=(6,2,-46),seed=3,z=None,inner=0.):
        g=np.random.default_rng(seed); a=g.uniform(0,6.283,N); r=np.sqrt(g.uniform((inner/rad)**2,1,N))*rad; s.w=Swarm(name,shard(kind),N,size,seed); s.L=np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(N,float(c[2]))],1); s.tl=g.uniform(T0,T1,N); s.v=np.array(v,float)*g.uniform(.75,1.2,(N,1))+g.normal(0,2.5,(N,3))*(1,1,0); s.h=g.uniform(.5,2.2,N)
        if z: s.L[:,2]=[z(x,y) for x,y in s.L[:,:2]]
    def update(s,t):
        d=t-s.tl; P=s.L+s.v*np.minimum(d,0)[:,None]; b=np.clip(d,0,.75); up=d>0; P[:,2]+=np.where(up,s.h*4*(b/.75)*(1-b/.75),0)+.06; P[:,:2]+=np.where(up,b,0)[:,None]*s.v[:,:2]*.5; s.w.set(P,np.minimum(t,(s.tl+.75).max()),d>-3.); return s
def floodlit(hz=(.020,.022,.034)):
    """turn the open sky to night: stars, city glow on the horizon, lit windows are set by the caller"""
    sc=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type=="LIGHT": bpy.data.objects.remove(o)
    w=sc.world; n=NT(w); n.n.clear(); out=n.add("ShaderNodeOutputWorld"); bg=n.add("ShaderNodeBackground"); n.l(bg.outputs[0],out.inputs[0]); tc=n.add("ShaderNodeTexCoord").outputs["Generated"]; el=n.add("ShaderNodeSeparateXYZ",inp={0:tc}).outputs[2]; n.l(n.mix(ss(n,-.02,.55,el),(.050,.042,.055),(.0045,.0085,.024)),bg.inputs[0]); sc.compositing_node_group=None
    for nm,cl,e in(("lampb",(1,.62,.26),26.),("v_lamp",(1,.93,.78),26.),("v_tail",(1,.03,.015),7.)):
        for m in bpy.data.materials:
            if m.name.startswith(nm): b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*cl,1); b.inputs["Emission Strength"].default_value=e
def ptlight(name,col,r=2.,e=0.): l=bpy.data.lights.new(name,"POINT"); l.color=col; l.shadow_soft_size=r; l.energy=e; o=link(bpy.data.objects.new(name,l)); return o
