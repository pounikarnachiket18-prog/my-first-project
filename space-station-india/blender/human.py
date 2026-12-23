"""Anatomical, clothed people from MakeHuman CC0 data (base mesh, targets, skin, clothes, shoes), linear-blend skinned
onto simple joint empties. Local frame: +X forward, +Y left, +Z up, metres."""
from space import *
import json, re, functools
MH="/home/user/data/mh/"; SYS=MH+"sys/"
BL=lambda a:np.stack([a[...,2],a[...,0],a[...,1]],-1)
@functools.lru_cache(None)
def obj(p):
    v,vt,f,fu,g,cur=[],[],[],[],{},""
    for l in open(p):
        q=l.split()
        if not q: continue
        if q[0]=="v": v.append([float(x) for x in q[1:4]])
        elif q[0]=="vt": vt.append([float(x) for x in q[1:3]])
        elif q[0]=="g": cur=q[1] if len(q)>1 else ""
        elif q[0]=="f": t=[x.split("/") for x in q[1:]]; g.setdefault(cur,[]).append(len(f)); f.append([int(x[0])-1 for x in t]); fu.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in t])
    return np.array(v),np.array(vt),f,fu,g
@functools.lru_cache(None)
def target(n):
    a=np.array([[float(x) for x in l.split()] for l in open(MH+n+".target") if l[0] not in "#\n"]).reshape(-1,4); return a[:,0].astype(int),a[:,1:4]
JN=["hip","spine","head","ual","fal","uar","far","thl","shl","thr","shr"]; PAR=dict(spine="hip",head="spine",ual="spine",fal="ual",uar="spine",far="uar",thl="hip",shl="thl",thr="hip",shr="thr")
def bone2joint(b):
    s=b[-1].lower() if b[-2:] in(".L",".R") else ""; k=b.split(".")[0]
    if k.startswith(("upperarm",)): return "ua"+s
    if k.startswith(("lowerarm","wrist","finger","metacarpal")): return "fa"+s
    if k.startswith("upperleg"): return "th"+s
    if k.startswith(("lowerleg","foot","toe")): return "sh"+s
    if k.startswith(("neck02","neck03","head","jaw","eye","tongue","oris","levator","risorius","temporalis","orbicularis","special")): return "head"
    if k.startswith(("root","pelvis","spine05","spine04")): return "hip"
    return "spine"
@functools.lru_cache(None)
def weights():
    w=json.load(open(MH+"default_weights.mhw"))["weights"]; W=np.zeros((len(obj(MH+"base.obj")[0]),len(JN)))
    for b,l in w.items(): a=np.array(l); W[a[:,0].astype(int),JN.index(bone2joint(b))]+=a[:,1]
    W[W.sum(1)<1e-6,0]=1; return W/W.sum(1,keepdims=True)
def clo(p):
    R,sc,dl,sec=[],{},set(),0
    for l in open(p):
        q=l.split()
        if not q or q[0][0]=="#": continue
        if q[0]=="verts": sec=1; continue
        if q[0]=="delete_verts": sec=2; continue
        if sec==1 and re.match(r"^\d",q[0]): R.append([int(q[0])]*3+[1,0,0,0,0,0] if len(q)==1 else [float(x) for x in q[:9]]); continue
        if sec==2:
            i=0
            while i<len(q):
                if i+2<len(q) and q[i+1]=="-": dl.update(range(int(q[i]),int(q[i+2])+1)); i+=3
                else: dl.add(int(q[i])); i+=1
            continue
        if q[0][1:]=="_scale": sc["xyz".index(q[0][0])]=(int(q[1]),int(q[2]),float(q[3]))
    return np.array(R,float),sc,dl
def tex(name,path,color=None,normal=None,rough=.6,ao=None,sss=0,tint=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=mat(name,color or (1,1,1),rough); n=NT(m); b=n.n["Principled BSDF"]; I=lambda p,nc:(lambda t:(setattr(t,"image",bpy.data.images.load(p,check_existing=True)),nc and setattr(t.image.colorspace_settings,"name","Non-Color"),t)[2])(n.add("ShaderNodeTexImage"))
    if path:
        c=I(path,False).outputs[0]
        if tint: x=n.add("ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY"); x.inputs[0].default_value=1; n.l(c,x.inputs[6]); x.inputs[7].default_value=(*tint,1); c=x.outputs[2]
        n.l(c,b.inputs["Base Color"])
    elif ao: c=n.mix(I(ao,True).outputs[0],tuple(x*.25 for x in color),color); n.l(c,b.inputs["Base Color"])
    if normal: nm=n.add("ShaderNodeNormalMap",inp={"Color":I(normal,True).outputs[0]}); n.l(nm.outputs[0],b.inputs["Normal"])
    if sss: b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Scale"].default_value=.01
    return m
class Human:
    def __init__(s,race,height,shirt,trouser,shoe,skin,muscle=.5,name="h",sex="male",suit="male_casualsuit06",jeans=False,hair=None):
        V,VT,F,FU,G=obj(MH+"base.obj"); V=V.copy()
        for n,k in((race+"-female-young",1),("universal-female-young-averagemuscle-averageweight",1)) if sex=="female" else ((race+"-male-young",1),("universal-male-young-averagemuscle-averageweight",1-muscle),("universal-male-young-maxmuscle-averageweight",muscle)): i,d=target(n); V[i]+=d*k
        W=weights(); jt=lambda n:V[sorted({v for f in G["joint-"+n] for v in F[f]})].mean(0); body=[f for f in G["body"]]; bv=np.array(sorted({v for f in body for v in F[f]})); h=np.ptp(V[bv,1]); k=height/h; z0=V[bv,1].min(); T=lambda a:(BL(a-np.array([0,z0,0])))*k
        J=dict(hip=T(jt("pelvis")),spine=T(jt("spine-3")),head=T(jt("neck")))
        for sd,l in(("l","l"),("r","r")): J["ua"+sd]=T(jt(l+"-shoulder")); J["fa"+sd]=T(jt(l+"-elbow")); J["wr"+sd]=T(jt(l+"-hand")); J["th"+sd]=T(jt(l+"-upper-leg")); J["sh"+sd]=T(jt(l+"-knee")); J["an"+sd]=T(jt(l+"-ankle"))
        # rest alignment: every limb is turned from the A-pose to hang straight down
        RA={}; 
        for j in JN:
            e=dict(ua="fa",fa="wr",th="sh",sh="an").get(j[:2]) if j[-1] in "lr" and j[:2] in("ua","fa","th","sh") else None
            q=Vector(J[e+j[-1]]-J[j]).normalized().rotation_difference(Vector((0,0,-1))) if e else Quaternion(); RA[j]=np.array(q.to_matrix())
            if j[:2]=="fa": RA[j]=np.array(Quaternion((0,0,1),math.radians(75 if j[-1]=="l" else -75)).to_matrix())@RA[j]*1.0 if False else RA[j]
        s.J=J; s.len=lambda a,b:float(np.linalg.norm(J[a]-J[b]))
        s.off=dict(spine=J["spine"]-J["hip"],head=J["head"]-J["spine"],ual=J["ual"]-J["spine"],uar=J["uar"]-J["spine"],thl=J["thl"]-J["hip"],thr=J["thr"]-J["hip"],fal=(0,0,-s.len("ual","fal")),far=(0,0,-s.len("uar","far")),shl=(0,0,-s.len("thl","shl")),shr=(0,0,-s.len("thr","shr"))); s.hipz=float(J["hip"][2])
        s.parts=[]; dele=set()
        def part(P,Wt,faces,fuv,uv,mats,mi,nm):
            me=bpy.data.meshes.new(name+nm); used=np.array(sorted({v for f in faces for v in f})); mp=np.full(len(P),-1); mp[used]=np.arange(len(used)); P,Wt=P[used],Wt[used]
            me.from_pydata([tuple(p) for p in P],[],[[int(mp[v]) for v in f] for f in faces]); u=me.uv_layers.new(); u.data.foreach_set("uv",np.array([uv[i] for f in fuv for i in f],np.float32).ravel())
            for m in mats: me.materials.append(m)
            me.polygons.foreach_set("material_index",np.array(mi,np.int32)); me.polygons.foreach_set("use_smooth",np.ones(len(faces),bool)); o=link(bpy.data.objects.new(name+nm,me)); loc=np.stack([(P-J[j])@RA[j].T for j in JN],1); s.parts.append((o,loc,Wt))
        def wear(d,file,mats,sel=None):
            R,sc,dl=clo(SYS+f"clothes/{d}/{file}.mhclo"); dele.update(dl); q=np.array([abs(V[sc[a][0],a]-V[sc[a][1],a])/sc[a][2] if a in sc else 1 for a in range(3)]); I=R[:,:3].astype(int); P=(V[I]*R[:,3:6,None]).sum(1)+R[:,6:9]*q; Wt=np.maximum((W[I]*R[:,3:6,None]).sum(1),0); Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-6)
            import glob; ov,ot,f,fu,_=obj(glob.glob(SYS+f"clothes/{d}/*.obj")[0]); P=T(P); mi=[sel(P[x].mean(0),x) if sel else 0 for x in f]; part(P,Wt,f,fu,ot,mats,mi,d)
        c=SYS+f"clothes/{suit}/{suit}_"; import os; N=lambda p:p if os.path.exists(p) else None
        # connected pieces of the suit: anything reaching below the knee is trousers
        ov,ot,f,fu,_=obj(__import__("glob").glob(SYS+f"clothes/{suit}/*.obj")[0]); par=np.arange(len(ov))
        def fd(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        for x in f:
            for y in x[1:]: par[fd(x[0])]=fd(y)
        rt=np.array([fd(i) for i in range(len(ov))]); lo={r:ov[rt==r,1].min() for r in set(rt)}; mid=(ov[:,1].min()+ov[:,1].max())*.5
        full=shirt[1] is None; wear(suit,suit,[tex("k_"+suit+shirt[0],c+"diffuse.png" if full else None,shirt[1],N(c+"normal.png"),.75,N(c+"ao.png")),tex("k_"+suit+trouser[0]+("j" if jeans else ""),c+"diffuse.png" if jeans or full else None,None if jeans or full else trouser[1],N(c+"normal.png"),.8,N(c+"ao.png"),tint=trouser[1] if jeans else None)],lambda p,x:int(lo[rt[x[0]]]<mid-3))
        d=SYS+"clothes/shoes05/shoes05_"; wear("shoes05","shoes05",[tex("k_"+shoe[0],None,shoe[1],N(d+"normal.png"),.5,N(d+"ao.png"))])
        if hair:
            hm=tex("hair_"+hair,SYS+f"hair/{hair}/{hair}_diffuse.png",rough=.55,tint=(.10,.075,.06)); n=NT(hm); im=next((x for x in n.n if x.type=="TEX_IMAGE"),None); n.l(im.outputs[1],n.n["Principled BSDF"].inputs["Alpha"]); keep=set(dele)
            R,sc,dl=clo(SYS+f"hair/{hair}/{hair}.mhclo"); q=np.array([abs(V[sc[a][0],a]-V[sc[a][1],a])/sc[a][2] if a in sc else 1 for a in range(3)]); I=R[:,:3].astype(int); P=(V[I]*R[:,3:6,None]).sum(1)+R[:,6:9]*q; Wt=np.maximum((W[I]*R[:,3:6,None]).sum(1),0); Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-6); ov,ot,f,fu,_=obj(SYS+f"hair/{hair}/{hair}.obj"); part(T(P),Wt,f,fu,ot,[hm],[0]*len(f),"hair")
        hidden=dele; faces=[i for i in body if not all(v in hidden for v in F[i])]; part(T(V),W,[F[i] for i in faces],[FU[i] for i in faces],VT,[tex("skin_"+skin[1],SYS+"skins/"+skin[0],rough=.5,sss=.08,tint=skin[2])],[0]*len(faces),"body"); s.pieces=len(lo); s.top=float(T(V)[bv,2].max())
    def skin(s,M):
        """M: joint name -> 4x4 world matrix."""
        A=np.stack([np.array(M[j]) for j in JN])
        for o,loc,W in s.parts:
            w=np.einsum("jab,vjb->vja",A[:,:3,:3],loc)+A[None,:,:3,3]; o.data.vertices.foreach_set("co",(w*W[...,None]).sum(1).astype(np.float32).ravel()); o.data.update()
