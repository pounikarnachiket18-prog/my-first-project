"""The asteroid, and what it does to metal: cratered rock, rock break-up, torn structure at every joint."""
from landmarks import *
from fx import *
def rockmat():
    m=mat("aster",(.10,.09,.082),.97); n=NT(m); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeTexCoord").outputs["Object"]; a=noise(n,p,.35,10,.68); f=noise(n,p,2.6,12,.72); g=n.add("ShaderNodeTexVoronoi",inp={"Vector":p,"Scale":1.5}).outputs["Distance"]
    c=n.mix(ss(n,.36,.66,a),(.050,.044,.040),(.165,.148,.130)); c=n.mix(n.m("MULTIPLY",ss(n,.60,.74,f),.55),c,(.27,.25,.225)); n.l(c,b.inputs["Base Color"]); b.inputs["Specular IOR Level"].default_value=.15
    h=n.m("ADD",n.m("MULTIPLY",f,1.),n.m("MULTIPLY",ss(n,0,.32,g),.35)); n.l(n.add("ShaderNodeBump",inp={"Strength":.85,"Distance":.32,"Height":h}).outputs[0],b.inputs["Normal"]); return m
def rock(name,R,seed=1,sub=6,craters=90,shape=(1.25,.92,.84)):
    """irregular small body: lumpy low frequencies, power-law craters with raised rims, boulders"""
    g=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",P); D_=P.reshape(-1,3).astype(float); D_/=np.linalg.norm(D_,axis=1)[:,None]; r=np.ones(len(D_))
    for f,a in((1.3,.17),(2.6,.085),(5.5,.036),(11,.016),(23,.008),(47,.004)):
        for _ in range(7): k=g.normal(size=3); k*=f/np.linalg.norm(k); r+=a*.55*np.sin(D_@k*2.2+g.uniform(0,6.28))*np.cos(D_@k[[1,2,0]]*1.7+g.uniform(0,6.28))
    for _ in range(craters):
        c=g.normal(size=3); c/=np.linalg.norm(c); w=min(.62,.055*(1/g.uniform(.01,1))**.55); x=np.arccos(np.clip(D_@c,-1,1))/w; r+=w*(.34*np.where(x<1,x*x-1,0)+.10*np.exp(-((x-1.02)/.17)**2))
    for _ in range(60): c=g.normal(size=3); c/=np.linalg.norm(c); w=g.uniform(.012,.035); x=np.arccos(np.clip(D_@c,-1,1))/w; r+=w*.8*np.sqrt(np.clip(1-x*x,0,1))
    P=D_*r[:,None]*np.array(shape)*R; me.vertices.foreach_set("co",P.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.materials.append(rockmat()); me.update(); o=link(bpy.data.objects.new(name,me)); o.rotation_mode="QUATERNION"; return o
def ripped(name,R=1.9,N=46,seed=1,ax=(0,1,0)):
    """a torn joint: snapped longerons splayed outward, crushed skin, hanging cable"""
    g=np.random.default_rng(seed); q=B(); al=mat("rip_al",(.62,.62,.63),.32,.85); dk=mat("rip_dk",(.035,.03,.028),.8); fo=mat("rip_fo",(.66,.40,.12),.28,.9); cb=mat("rip_cb",(.55,.52,.47),.7); A=Vector(ax).normalized(); U=A.orthogonal().normalized(); W=A.cross(U)
    for i in range(N):
        a=g.uniform(0,6.283); rr=R*g.uniform(.35,1.05); o=U*math.cos(a)*rr+W*math.sin(a)*rr; p=o-A*.8; k=g.integers(2,5); d=A.copy()
        for _ in range(k): d=(d+Vector(g.normal(0,.55,3).tolist())+o*.10).normalized(); e=p+d*g.uniform(.25,.75); q.bar(p,e,g.uniform(.022,.075),(al,al,dk,cb)[g.integers(0,4)],6); p=e
    for i in range(16):   # curled skin
        a=g.uniform(0,6.283); o=(U*math.cos(a)+W*math.sin(a)); t=A.cross(o); w=g.uniform(.35,.9); L_=g.uniform(.6,1.8); c=g.uniform(.5,1.7); prev=None; mt=(al,fo,dk)[g.integers(0,3)]
        for j in range(6): s=j/5; b=c*s; p=o*(R*.98+L_*(1-math.cos(b))/max(c,.3))+A*(L_*math.sin(b)/max(c,.3)-.2); ww=w*(1-.55*s*g.uniform(.5,1.4)); v=[q.bm.verts.new(p-t*ww),q.bm.verts.new(p+t*ww)]; prev and (q.bm.faces.new((prev[0],prev[1],v[1],v[0])),q._m(v,mt)); prev=v
    o=q.done(name); o.rotation_mode="QUATERNION"; return o
def zone(o):
    """which piece of the station an object belongs to once it breaks"""
    n=o.name; x,y,z=np.array([o.matrix_world@Vector(q) for q in o.bound_box]).mean(0); u=abs(y)
    if u>41: return "far"+("S" if y>0 else "P")
    if u>21 and "JEM" not in n: return "mid"+("S" if y>0 else "P")
    return None
