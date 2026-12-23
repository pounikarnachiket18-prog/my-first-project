"""THE FILM. args: shot W spp [frames a-b | a,b,c | half] [--out DIR]   24 fps; finished frames are skipped, so a run can be resumed."""
import shapely,sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fx; from fx import *
FPS=24
#  shot: (start, end) seconds on the film timeline
SHOTS=dict(dock=(0,13.0),hero=(13.0,16.6),asteroid=(16.6,19.2),strike=(19.2,23.0),breakup=(23.0,26.8),reentry=(26.8,29.8),fanout=(29.8,32.0),marine=(32.0,34.6),sealink=(34.6,37.8),pune=(37.8,40.4),crash=(40.4,43.6),zeromile=(43.6,45.4),delhi=(45.4,48.6),flee=(48.6,51.2),plumes=(51.2,53.8),match=(53.8,57.0),stadium=(57.0,61.4),pitch=(61.4,64.8),deorbit=(64.8,69.2),nemo=(69.2,73.4),night=(73.4,80.8),hook=(90,93),scale=(93,96.5),rewind=(96.5,99),skylab=(99,103),outback=(103,107.5),roof=(107.5,111),fall=(111,113.4),ride=(113.4,116.2),dash=(116.2,118.6),turf=(118.6,119.8),run=(119.8,121.8),usdv=(130,133),sea=(133,136.6),push=(137,140.3))
L=lambda a,b,k:a+(b-a)*k
E=lambda k:(lambda k:k*k*(3-2*k))(min(1,max(0,k)))
V=Vector
def lv(a,b,k): return V(a).lerp(V(b),k)
def world_soft(): sc=bpy.context.scene; BI=os.environ.get("BIAS"); sc.cycles.volume_bounces=2; sc.cycles.volume_biased=bool(BI); sc.cycles.volume_step_rate=float(BI or 1); sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=24
def earthshine(e=.35): fl=bpy.data.lights.new("earthshine","SUN"); fl.energy=e; fl.color=(.55,.75,1); fl.angle=2.5; fo=link(bpy.data.objects.new("earthshine",fl)); fo.rotation_euler=(math.pi,0,0)
def flash(p,col=(1,.75,.45),r=.3): l=bpy.data.lights.new("fl","POINT"); l.color=col; l.shadow_soft_size=r; l.energy=0; o=link(bpy.data.objects.new("fl",l)); o.location=p; return l
class Fly:
    """fragment + burning trail on a ballistic-looking path p0->p1 reached at t1 (extrapolates before/after)"""
    def __init__(s,f,p0,p1,t1,trail,sag=0.,spin=1.2,axis=(.3,.5,.8),t0=0.,comp=1.,back=7.):
        s.f,s.p0,s.p1,s.t0,s.t1,s.tr,s.sag,s.spin,s.ax=f,V(p0),V(p1),t0,t1,trail,sag,spin,V(axis).normalized(); s.D=(s.p1-s.p0).length; s.back=back; s.cw=[]
        if comp:
            for kd,N,sz,sd in(('metal',70,1.5*comp,31),('cell',50,1.9*comp,32),('foil',26,1.1*comp,33)):
                w=Swarm('cmp'+kd+f.name,shard(kd),N,sz,sd); s.cw.append((w,w.r.uniform(-.10,.55,N)**1.0,w.r.normal(size=(N,3))*np.array([11,11,9])*comp,w.r.normal(size=(N,3))*5))
    def pos(s,t): k=(t-s.t0)/(s.t1-s.t0); return s.p0.lerp(s.p1,k)+V((0,0,s.sag*k*(1-k)*4))
    def update(s,t):
        t_=min(t,s.t1); [w.set(np.array(s.p0)+np.array(s.p1-s.p0)*(((t-lg)-s.t0)/(s.t1-s.t0))[:,None]+of+dv*t+np.array((0,0,1.))*(s.sag*4*((t-lg-s.t0)/(s.t1-s.t0))*(1-(t-lg-s.t0)/(s.t1-s.t0)))[:,None],t,(t-lg)<s.t1) for w,lg,of,dv in s.cw]; p=s.pos(t_); v=s.pos(t_+.02)-s.pos(t_-.02); s.f.location=p; s.f.rotation_quaternion=Quaternion(s.ax,.6+s.spin*t_); 
        if s.tr: s.tr.put(p-v.normalized()*s.back,v,s.D*(t_-s.t0)/(s.t1-s.t0)); s.tr.k.outputs[0].default_value=1 if t<s.t1 else math.exp(-(t-s.t1)*.55); s.tr.f.outputs[0].default_value=s.tr.f0*(1 if t<s.t1 else math.exp(-(t-s.t1)*5))
def trail(*a,**k): T=Trail(*a,**k); T.f0=k.get("fire",0.); return T
def camrel(c,r,u,f):
    """metres right / up / forward of the camera, level with the horizon"""
    d=c.rotation_quaternion@V((0,0,-1)); h=V((d.x,d.y,0)).normalized(); return c.location+V((h.y,-h.x,0))*r+V((0,0,u))+h*f

# ===================================================== SPACE
def space(sun,lat,lon,head,alt=408,clouds=.8,rot=.13,e=5.0): r=load_iss(); bpy.context.view_layer.update(); earth(lat=lat,lon=lon,heading=head,alt_km=alt,sun=sun,clouds=clouds,cloud_rot=rot); sun_light(sun,e); stars(); earthshine(); return r
def ida():
    o=bpy.data.objects["IDA2"]; P=np.array([o.matrix_world@v.co for v in o.data.vertices]); xf=P[:,0].min(); ring=P[P[:,0]<xf+.35]; return (xf,*[(ring[:,i].min()+ring[:,i].max())/2 for i in(1,2)])
def shot_dock():
    space(V((-.50,-.62,.52)),10.5,69.,-24); xf,cy,cz=ida(); ship=crew_ship(); c=cam((0,0,0),(1,0,0),35); T1,T2,T3,T4=4.0,8.4-41/24,11.9-41/24,14.7-41/24
    def st(t):
        if t<T1: k=t/T1; return L(66,43,k),V((L(-134,-112,k),L(-30,-20,k),L(10,2,k))),V((L(-44,-38,k),2,L(-14,-10,k))),L(30,33,k),L(-8,-4,k)
        if t<T2: k=(t-T1)/(T2-T1); d=L(25,12,k); x=xf-d-3.9; return d,V((x+L(-6.5,1.5,k),L(-15.5,-14,k),L(-1.5,-3.4,k))),V((x+L(.8,1.8,k),0,-6.6)),27,L(5,-2,k)
        if t<T3: k=(t-T2)/(T3-T2); d=1.35*(1-E(k/.72)); return d,V((L(xf-.9,xf-.35,k),L(-5.0,-4.2,k),L(-4.4,-4.9,k))),V((xf-.55+.25*k,0,-6.15)),L(27,30,k),L(8,3,k)
        k=E((t-T3)/(T4-T3)); a=math.radians(L(-105,-150,k)); r=L(14,100,k); return 0,V((-16*(1-k)+r*math.cos(a),r*math.sin(a),L(-3,42,k))),V((L(-20,0,k),0,L(-6,-13,k))),L(28,31,k),L(3,-7,k)
    def up(t): d,p,q,l,r=st(t); ship.rotation_mode="QUATERNION"; ship.matrix_world=Matrix.Translation((xf-.02-d,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); hit=max(0,1-abs(t-(T2+.72*(T3-T2)))/.35); c.location=p+shake(t,.018*hit); c.data.lens=l; aim(c,q,r)
    return up,[c,ship],0.
def shot_hero():
    """the whole station from above, truss up the frame, India sliding underneath"""
    space(V((-.50,-.62,.60)),18.,75.,-50,rot=.45); xf,cy,cz=ida(); ship=crew_ship(); ship.matrix_world=Matrix.Translation((xf-.02,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); c=cam((0,0,0),(1,0,0),27)
    def up(t):
        k=t/5.2; c.location=lv((-46,-34,112),(-22,-16,100),k); d=(V((2,0,-4))-c.location).normalized(); u=V((math.sin(math.radians(L(-24,-8,k))),math.cos(math.radians(L(-24,-8,k))),0)); r=d.cross(u).normalized(); u=r.cross(d); c.rotation_mode="QUATERNION"; c.rotation_quaternion=Matrix((r,u,-d)).transposed().to_quaternion()
    return up,[c],0.
ARR=("S4_Array_1A","S4_1A","IROSA_Deployed_S41A")
def slices(o,nx,nz):
    """split a joined wing into nx*nz drifting panels"""
    P=np.empty(len(o.data.polygons)*3,np.float32); o.data.polygons.foreach_get("center",P); P=P.reshape(-1,3); lo,hi=P.min(0),P.max(0); ix=np.minimum((P[:,0]-lo[0])/(hi[0]-lo[0]+1e-6)*nx,nx-1).astype(int); iz=np.minimum((P[:,2]-lo[2])/(hi[2]-lo[2]+1e-6)*nz,nz-1).astype(int); out=[]
    for a in range(nx):
        for b in range(nz):
            keep=(ix==a)&(iz==b)
            if keep.sum()<3: continue
            me=o.data.copy(); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(~keep)[0]],context="FACES"); ctr=V(P[keep].mean(0).tolist()); bmesh.ops.translate(bm,verts=bm.verts,vec=-ctr); bm.to_mesh(me); bm.free(); q=link(bpy.data.objects.new("pan",me)); q.rotation_mode="QUATERNION"; q["fr"]=1; out.append((q,ctr,a/(nx-1 or 1)))
    return out
def cutwing(o,nx,nz):
    bm=bmesh.new(); bm.from_mesh(o.data); xs=[v.co.x for v in bm.verts]; zs=[v.co.z for v in bm.verts]
    for i in range(1,nx): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(L(min(xs),max(xs),i/nx),0,0),plane_no=(1,.1*math.sin(i*7),.18*math.cos(i*5)))
    for i in range(1,nz): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,L(min(zs),max(zs),i/nz)),plane_no=(.1,0,1))
    bm.to_mesh(o.data); bm.free(); return slices(o,nx,nz)
def drop(keys):
    bpy.context.view_layer.update(); W=[(o,o.matrix_world.copy()) for o in iss_objects() if o.parent and o.parent.name!="ISS_ROOT" and not o.name.startswith(tuple(keys))]
    for o,m in W: o.parent=None; o.matrix_world=m
    for o in list(iss_objects()):
        if o.name.startswith(tuple(keys)) and not o.get("fr"): bpy.data.objects.remove(o,do_unlink=True)
def shot_asteroid():
    """over the asteroid's shoulder: a dark mountain sliding toward the station"""
    import asteroid as AS; space(V((-.30,-.62,.60)),14.,70.,-35); xf,cy,cz=ida(); ship=crew_ship(); ship.matrix_world=Matrix.Translation((xf-.02,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); R=AS.rock("rockA",6.4,3,7); D_=ADIR; r=np.random.default_rng(5); sm=[(AS.rock(f"rk{i}",r.uniform(.35,1.3),20+i,4,20),V(r.normal(0,1,3).tolist())*V((1,1,1)).length*6,r.uniform(-1,1)) for i in range(9)]; gr=Swarm("grit",shard("rock"),420,.16,6); go=gr.r.normal(size=(420,3))*np.array([13,13,9]); c=cam((0,0,0),(1,0,0),30)
    def up(t):
        k=t/2.6; p=AW-D_*L(400,95,max(0,k)**1.15); R.location=p; R.rotation_quaternion=Quaternion(V((.3,.8,.5)).normalized(),.4+.42*t)
        for o,of,w in sm: o.location=p+of*1.25-D_*6; o.rotation_quaternion=Quaternion(V((w,.5,.4)).normalized(),t*(1+w))
        gr.set(np.array(p)+go,t); c.location=p; aim(c,AW)
    return up,[c,R]+[o for o,_,_ in sm],0.
ADIR=V((16,-9,-3.5)).normalized(); AW=V((-17,36,3.5)); AT=V((-1,27,0)); AV=36.
def shot_strike():
    """the asteroid goes through the solar wing and into the truss: glass, foil, rock and structure in one second"""
    import asteroid as AS; space(V((-.30,-.62,.60)),14.,70.,-35); xf,cy,cz=ida(); ship=crew_ship(); ship.matrix_world=Matrix.Translation((xf-.02,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); wing=fragment("wing",ARR,soot=.05); home=V(wing["home"]); drop(ARR); pan=cutwing(wing,8,3); bpy.data.objects.remove(wing); TH=.85; T2=TH+(AT-AW).length/AV-.10; D_=ADIR
    SHN={ship.name}|{c.name for c in ship.children_recursive}; PV=V((0,21,0)); out=link(bpy.data.objects.new("OUT",None)); out.rotation_mode="QUATERNION"; out.location=PV; bpy.context.view_layer.update()
    for o in list(iss_objects()):
        if o.get("fr") or o.name in SHN or o.name.startswith("shard") or max(o.dimensions)>120: continue
        if AS.zone(o) in("midS","farS"): w=o.matrix_world.copy(); o.parent=out; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=Matrix.Translation(-PV)@w
    rp=AS.ripped("ripO",2.1,60,3,(0,-1,0)); rp.parent=out; rp.location=(0,.3,0); ri=AS.ripped("ripI",2.1,60,4,(0,1,0)); ri.location=PV-V((0,.6,0)); gash=AS.ripped("gash",2.4,80,9,(-1,.1,.4)); gash.parent=out; gash.location=AT-PV+V((-.6,0,.2))
    R=AS.rock("rockA",6.4,3,7); CH=[]; r=np.random.default_rng(8)
    for i in range(16): o=AS.rock(f"ck{i}",r.uniform(.8,3.2),40+i,5,26,(1.3,.8,.7)); d=V(r.normal(0,1,3).tolist()); CH.append((o,d.normalized()*r.uniform(1.,4.5),D_*r.uniform(14,34)+d.normalized()*r.uniform(5,16),V(r.normal(size=3).tolist()).normalized(),r.uniform(-3,3)))
    def burst(nm,kd,N,sz,c0,sp,v0,sd): w=Swarm(nm,shard(kd),N,sz,sd); q=w.r.normal(size=(N,3)); q/=np.linalg.norm(q,axis=1)[:,None]; return w,np.array(c0)+w.r.normal(size=(N,3))*sp,q*w.r.uniform(.15,1,N)[:,None]*v0+np.array(D_)*w.r.uniform(0,.55,N)[:,None]*AV*.55
    B1=[burst("g1","cell",620,.34,AW,(4,3.5,1.2),17,2),burst("g2","foil",200,.26,AW,(3,3,1),15,3)]; B2=[burst("g3","metal",420,.50,AT,(1.6,1.6,1.6),21,4),burst("g4","rock",620,.42,AT,(2.5,2.5,2.5),24,5),burst("g5","hot",260,.13,AT,(1,1,1),34,6),burst("g6","metal",26,2.4,AT,(2,2,2),11,7)]
    F1=flash(AW-D_*2,(1,.85,.65)); F2=flash(AT+V((-2.5,-1,1.5)),(1,.70,.38)); du=trail("dust",46,2.2,9,dens=.055,col=(.42,.38,.34),fade=1.5); du2=trail("dust2",34,1.4,7,dens=.05,col=(.85,.87,.90),fade=1.4)
    pv=[(V((ct.x*.16+r.normal(0,.9),r.normal(-1.5,2.2),ct.z*.30+r.normal(0,1.))),V(r.normal(size=3).tolist()).normalized(),r.uniform(.2,1.0)) for _,ct,_ in pan]; c=cam((0,0,0),(1,0,0),27)
    def up(t):
        a=t-TH; b=t-T2; p=AW+D_*AV*a; hit=b>0; R.hide_render=hit; R.location=p; R.rotation_quaternion=Quaternion(V((.3,.8,.5)).normalized(),1.5+.42*t); T=max(b,0)
        for o,of,v,ax,w in CH: o.hide_render=not hit; o.location=AT-D_*3+of+v*T/(1+.12*T); o.rotation_quaternion=Quaternion(ax,w*T)
        for (q,ct,_),(v,ax,w) in zip(pan,pv):
            w0=home+ct; al=(w0-AW).dot(D_); la=((w0-AW)-D_*al).length; d=max(0,a-al/AV-max(0,la-6)*.022); e=d*d/(d+.12 if la<7 else d+.55); near=max(0,1-la/10); q.location=w0+(v*1.7+D_*AV*.42*near+(w0-AW-D_*al).normalized()*7*near)*e; q.rotation_quaternion=Quaternion(ax,w*e*(1.6+3*near))
        for w,q0,vv in B1: K=max(a,0); w.set(q0+vv*K/(1+.10*K),t,np.full(w.N,a>0))
        for w,q0,vv in B2: K=T; w.set(q0+vv*K/(1+.08*K),t,np.full(w.N,b>0) if w.par.name!="g5" else (b>0)&(w.p0/6.28*1.0+.12>K))
        F1.energy=60000*math.exp(-a*12) if a>0 else 0; F2.energy=420000*math.exp(-b*9)+(9000*max(0,math.sin(b*41)*math.sin(b*17))*math.exp(-b*.9)) if b>0 else 0
        e=T*T/(T+.30); out.location=PV+D_*7.5*e+V((-.5,2.6,-1.2))*e; out.rotation_quaternion=Quaternion(V((.35,.25,-1)).normalized(),.30*e+.05*math.sin(b*23)*math.exp(-T*2.2)*hit)@Quaternion(V((1,0,0)),-.16*e); ri.hide_render=rp.hide_render=gash.hide_render=not hit
        du.put(AT,-D_+V((0,.2,-.1)),-30*T); du.k.outputs[0].default_value=(1-math.exp(-T*14))*math.exp(-T*.55); du2.put(PV,V((.3,-1,-.5)),-26*T); du2.k.outputs[0].default_value=(1-math.exp(-max(0,T-.15)*9))*math.exp(-T*.45); c.location=(-33,8.5,11.5); aim(c,AT)
    return up,[c,R,out]+[p[0] for p in pan]+[o[0] for o in CH],0.
def shot_breakup():
    """truss folds and parts, then the modules let go one by one"""
    space(V((-.45,-.55,.62)),17.,71.,-45); G=[]; ship=crew_ship(); xf,cy,cz=ida(); ship.matrix_world=Matrix.Translation((xf-.02,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); drop(ARR)
    side=lambda o:(lambda P:P.mean(0))(np.array([o.matrix_world@V(q) for q in o.bound_box]))
    def grp(o):
        n=o.name; x,y,z=side(o); outer=abs(y)
        if outer>41: return "far"+("S" if y>0 else "P")
        if outer>21 and "JEM" not in n: return "mid"+("S" if y>0 else "P")
        if "Truss_S1" in n or "S1_" in n: return "inS"
        if "Truss_P1" in n or "P1_" in n: return "inP"
        if x>24 or n.startswith(("Zvezda","SM_","MLM")): return "sm"
        if x>11: return "fgb"
        if x<-8.6 and y<-4.5: return "jem"
        if x<-8.6 and y>4: return "col"
        if x<-6.8: return "n2"
        if y<-3.6: return "n3"
        return "core"
    g={}
    SH={ship.name}|{c.name for c in ship.children_recursive}
    for o in iss_objects():
        if o.name.startswith("shard") or max(o.dimensions)>120 or o.name in SH: continue
        g.setdefault(grp(o),[]).append(o)
    EG={}; import asteroid as AS
    #        break time, velocity m/s, spin axis, deg/s
    M=dict(farS=(-.9,(6,7.5,-1.5),(1,.2,.3),30),farP=(.35,(7.5,-7.0,-4.5),(1,-.3,.2),-30),midS=(-.8,(5,4.6,-2.2),(1,.1,-.6),22),midP=(.70,(4.5,-4.6,-3.2),(1,.2,.5),-22),inS=(1.0,(2,3.4,3.6),(.8,.3,.2),17),inP=(1.15,(-1,-3.2,3.8),(.9,-.2,.3),-15),sm=(1.05,(7.0,1.2,-1.5),(.2,1,.3),20),fgb=(1.35,(4.2,-1.2,-.4),(.1,1,-.4),-14),jem=(1.0,(-4.8,-4.2,-2.2),(.5,.4,1),22),col=(1.2,(-4.4,4.6,-2.6),(.4,.6,1),-24),n2=(1.45,(-4.6,.2,-1.),(.2,1,.2),12),n3=(1.55,(1,-3.6,-3.),(.7,.3,.5),18),core=(9,(0,0,0),(0,0,1),0))
    for k,os_ in g.items():
        P=np.array([side(o) for o in os_]); C=V(P.mean(0).tolist()); e=link(bpy.data.objects.new("G_"+k,None)); e.rotation_mode="QUATERNION"; e.location=C; bpy.context.view_layer.update()
        for o in os_: w=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=Matrix.Translation(-C)@w
        EG[k]=(e,C)
        G.append((e,C,M[k])); print("GROUP",k,len(os_))
        if k=="n2": sb=ship.matrix_world.copy(); shipG=(C,M[k])
    for i,(p,ax,ks,R_) in enumerate((((0,20.5,0),(0,1,0),("inS","midS"),2.1),((0,-20.5,0),(0,1,0),("midP","inP"),2.1),((0,41,0),(0,1,0),("midS","farS"),1.7),((0,-41,0),(0,1,0),("farP","midP"),1.7),((24,0,-4.6),(1,0,0),("fgb","sm"),1.7),((11,0,-4.6),(1,0,0),("core","fgb"),1.6),((-7,0,-5.3),(1,0,0),("n2","core"),1.8),((-9,4,-5.3),(0,1,0),("n2","col"),1.7),((-9,-4,-5.3),(0,1,0),("jem","n2"),1.7))):
        for j,kk in enumerate(ks):
            if kk not in EG: continue
            e,C=EG[kk]; q=AS.ripped(f"rp{i}{j}",R_,44,60+2*i+j,V(ax)*(1 if j==0 else -1)); q.parent=e; q.location=V(p)-C
    N=900; sw=Swarm("scrap",shard("metal"),N,.40,5); r=sw.r; joints=np.array([(0,20.5,0),(0,-20.5,0),(0,41,0),(0,-41,0),(24,0,-4.6),(11,0,-4.6),(-7,0,-5.3),(-9,4,-5.3),(-9,-4,-5.3)]); jt=np.array([.45,.70,.10,.35,1.05,1.35,1.45,1.2,1.0]); ji=r.integers(0,9,N); vv=r.normal(size=(N,3))*5.5; pp=joints[ji]+r.normal(size=(N,3))*1.1; tt=jt[ji]; hs=Swarm("spk",shard("hot"),360,.16,6); hj=hs.r.integers(0,9,360); hv=hs.r.normal(size=(360,3))*13; FL=[flash(tuple(j),(1,.72,.42)) for j in joints]
    vent=[]
    for i,(p,v,t0) in enumerate((((24,0,-4.6),(-.2,.5,.8),1.05),((-9,4,-5.3),(.2,-.7,.6),1.2),((0,20.5,0),(.4,0,-1),.45),((0,-20.5,0),(-.5,.2,-1),.7))): T=trail(f"vent{i}",24,.5,3.2,dens=.16,col=(.92,.94,.97),fade=1.3); vent.append((T,V(p),V(v),t0))
    c=cam((0,0,0),(1,0,0),27)
    def up(t):
        for e,C,(t0,v,ax,w) in G: d=max(0,t-t0); d=d*d/(d+.35); e.location=C+V(v)*d*1.25+V((0,0,-1.1))*d*d; e.rotation_quaternion=Quaternion(V(ax).normalized(),math.radians(w)*d)
        C,(t0,v,ax,w)=shipG; d=max(0,t-t0); d=d*d/(d+.35); ship.matrix_world=Matrix.Translation(C+V(v)*d*1.25+V((0,0,-1.1))*d*d)@Quaternion(V(ax).normalized(),math.radians(w)*d).to_matrix().to_4x4()@Matrix.Translation(-C)@sb
        T=np.maximum(t-tt,0)[:,None]; sw.set(pp+vv*T,t,t>tt); T=np.maximum(t-jt[hj],0); hs.set(joints[hj]+hv*T[:,None],t,(T>0)&(T<.2+hs.p0*.12))
        for l,a in zip(FL,jt): l.energy=160000*math.exp(-(t-a)*8) if t>a else 0
        for T,p,v,t0 in vent: T.put(p,-v,-26*t); T.k.outputs[0].default_value=max(0,min(1,(t-t0)*5))*math.exp(-max(0,t-t0)*.7)
        k=t/3; c.location=lv((-78,-66,38),(-88,-74,30),k)+shake(t,.12*math.exp(-t)); aim(c,lv((-1,1,-4),(-2,0,-5),k),L(-5,3,k))
    return up,[c,ship]+[e for e,_,_ in G],0.
def windward(o,D):
    """stagnation heating: faces turned into the flow glow white-orange"""
    for sl in o.data.materials:
        if not sl: continue
        n=NT(sl); b=next((x for x in n.n if x.type=="BSDF_PRINCIPLED"),None)
        if not b: continue
        L0=b.inputs["Emission Strength"].links; base=L0[0].from_socket if L0 else 0.; dn=n.add("ShaderNodeVectorMath",operation="DOT_PRODUCT",inp={0:n.add("ShaderNodeNewGeometry").outputs["Normal"],1:tuple(D)}).outputs["Value"]; nz=noise(n,n.add("ShaderNodeTexCoord").outputs["Object"],.8,6,.6); h=n.m("POWER",n.m("MULTIPLY",ss(n,.15,1.,dn),n.m("MULTIPLY",n.m("SUBTRACT",nz,.22),2.1),clamp=True),1.6); n.l(n.mix(h,(1,.13,.015),(1,.42,.13)),b.inputs["Emission Color"]); n.l(n.m("ADD",base,n.m("MULTIPLY",h,2.6)),b.inputs["Emission Strength"])
def shot_reentry():
    """plasma chase: module stack in front, truss and wing burning behind"""
    a,b,w=frag_only([("mods",("Node2","USLab","Node1")),("truss",F_TRUSS),("wing",F_WING)],soot=.75,glow=9.); sun=V((-.75,.35,.16)); earth(lat=19.,lon=70.,heading=62,alt_km=95,sun=sun,clouds=.85,cloud_rot=.13); sun_light(sun,2.6,col=(1,.80,.58)); stars(.25); earthshine(.12); D_=V((0,1,-.17)).normalized()
    for f in (a,b,w): windward(f,D_)
    cy=bpy.context.scene.cycles; BI=os.environ.get("PB","1"); cy.volume_biased=BI!="0"; cy.volume_step_rate=float(BI) or 1; cy.volume_bounces=0
    pa=Plasma("p1",12.,4.6,190,1.); pb=Plasma("p2",12,5,150,.8); pc=Plasma("p3",8,4,120,.7); sm=trail("s1",330,5,16,dens=.012,col=(.5,.46,.45),fire=0)
    hs=Swarm("emb",shard("hot"),420,.24,7); q0=hs.r.normal(size=(420,3))*np.array([5,6,5]); sp=hs.r.uniform(45,120,420); ph=hs.r.uniform(0,1.6,420); up_=hs.r.normal(size=(420,3))*np.array([7,0,7]); LG=flash((0,0,0),(1,.45,.15),5.); LGo=next(o for o in bpy.data.objects if o.data==LG); c=cam((0,0,0),(1,0,0),26)
    chunks=[(a,V((0,0,0)),.25,(1,.3,.2),pa),(b,V((-21,-46,13)),.6,(.4,1,.2),pb),(w,V((25,-66,21)),1.2,(.2,.5,1),pc)]
    def up(t):
        for i,(o,p,s,ax,pl) in enumerate(chunks):
            q=p+V((-1.6,-5,1.4))*i*t+V((math.sin(t*5+i)*.5,0,math.cos(t*4.2+i)*.4)); o.location=q; o.rotation_quaternion=Quaternion(V(ax).normalized(),(.35,1.4,2.3)[i]+s*t); pl.put(q,D_,t*420); pl.k.outputs[0].default_value=(1.,.8,.7)[i]*(1+.10*math.sin(t*47+i))*L(.55,1.25,min(1,t/1.6))
        sm.o.hide_render=bool(os.environ.get("NS")); sm.put((0,0,0),D_,t*420); T=(t+ph)%1.6; P=q0+up_*T[:,None]-np.array(D_)*(sp*T)[:,None]; hs.set(P,t*2,T<1.5); LGo.location=(0,7,-3); LG.energy=26000*(1+.2*math.sin(t*53))
        k=t/2.8; c.location=lv((-27,33,9),(-20,37,3.5),E(k))+shake(t,.16); aim(c,lv((2,-9,1),(3,-12,3),k)+shake(t+3,.30),L(11,4,k))
    return up,[c,a,b,w],0.
# ---------- orbit views with real target points
CITY5=dict(mumbai=(19.0,72.8),ahmedabad=(23.09,72.6),pune=(18.56,73.77),nagpur=(21.15,79.09),delhi=(28.61,77.23))
def geo(lat,lon,h=0.): la,lo=math.radians(lat),math.radians(lon); return bpy.data.objects["EARTH"].matrix_world@(V((math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)))*(RE+h*1000*ES))
def streak(name,pts,w0,w1,m):
    """camera-facing-ish tube with u along the path"""
    n=len(pts); V_=[];F=[];U=[]; S=8
    for i,p in enumerate(pts):
        d=(pts[min(n-1,i+1)]-pts[max(0,i-1)]).normalized(); a=d.cross(V((0,0,1))).normalized(); b=d.cross(a); r=L(w0,w1,i/(n-1))
        for k in range(S): V_.append(p+(a*math.cos(k*math.pi*2/S)+b*math.sin(k*math.pi*2/S))*r); U.append(i/(n-1))
    for i in range(n-1):
        for k in range(S): F.append((i*S+k,i*S+(k+1)%S,(i+1)*S+(k+1)%S,(i+1)*S+k))
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_],[],F); me.attributes.new("u","FLOAT","POINT").data.foreach_set("value",np.array(U,np.float32)); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.materials.append(m); o=link(bpy.data.objects.new(name,me)); o.visible_glossy=False; return o
def streakmat(name,glow,smoke=None,tail=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=NT(m); n.n.clear(); out=n.add("ShaderNodeOutputMaterial"); u=n.add("ShaderNodeAttribute",attribute_name="u").outputs["Fac"]; h=val(n); f=val(n,1.); d=n.m("SUBTRACT",h.outputs[0],u); on=n.m("GREATER_THAN",d,0); a=n.m("POWER",n.m("SUBTRACT",1,n.m("DIVIDE",d,tail),clamp=True),2.); nz=noise(n,n.add("ShaderNodeTexCoord").outputs["Object"],.004,6,.7); lw=n.add("ShaderNodeLayerWeight").outputs["Facing"]; core=n.m("POWER",n.m("SUBTRACT",1,lw),1.6); tr=n.add("ShaderNodeBsdfTransparent").outputs[0]
    em=n.add("ShaderNodeEmission"); n.l(n.mix(a,(1,.16,.03),(1,.66,.34)),em.inputs[0]); n.l(n.m("MULTIPLY",n.m("ADD",.05,a),glow),em.inputs[1]); al=n.m("MULTIPLY",n.m("MULTIPLY",on,core),n.m("MULTIPLY",a,f.outputs[0]),clamp=True); src=em.outputs[0]
    if smoke: di=n.add("ShaderNodeBsdfDiffuse",inp={"Color":(*smoke,1)}); src=di.outputs[0]; al=n.m("MULTIPLY",n.m("MULTIPLY",n.m("MULTIPLY",on,core),n.m("MULTIPLY",n.m("SUBTRACT",nz,.34),3.,clamp=True)),n.m("MULTIPLY",f.outputs[0],n.m("ADD",.25,n.m("MULTIPLY",u,.75))),clamp=True)
    mx=n.add("ShaderNodeMixShader"); n.l(al,mx.inputs[0]); n.l(tr,mx.inputs[1]); n.l(src,mx.inputs[2]); n.l(mx.outputs[0],out.inputs[0]); return m,h,f
def arcs(ent,hts=(118,14)): 
    out={}
    for i,(k,(la,lo)) in enumerate(CITY5.items()): e=(ent[0]+(i-2)*.45,ent[1]+(i%2)*.5); out[k]=[geo(L(e[0],la,s**1.05),L(e[1],lo,s**.95),L(hts[0],hts[1],s**1.7)) for s in np.linspace(0,1,70)]
    return out
def orbit_view(sun,e,lat=11.5,lon=71.5,head=14,alt=900,clouds=.55): earth(lat=lat,lon=lon,heading=head,alt_km=alt,sun=sun,clouds=clouds,cloud_rot=float(os.environ.get("CR",.45))); sun_light(sun,e); stars(.35); bpy.context.view_layer.update()
def shot_fanout():
    orbit_view(V((-.80,-.35,.30)),3.6); A=arcs((13.2,61.5)); H=[]
    for i,(k,p) in enumerate(A.items()): m,h,f=streakmat("st"+k,34.); streak("st_"+k,p,150,210,m); H.append((h,i*.10)); m2,h2,f2=streakmat("sm"+k,0,(.60,.50,.44)); streak("sk_"+k,p,190,330,m2); f2.outputs[0].default_value=.55; H.append((h2,i*.10+.02))
    c=cam((0,0,0),(1,0,0),30); tg=geo(20.5,74.)
    def up(t):
        for h,d in H: h.outputs[0].default_value=.12+.93*E((t+1.25-d)/3.3)
        k=t/2.8; c.location=lv((0,-2500,1500),(500,200,0),E(k)); aim(c,tg+V((0,0,L(300,-600,k))),L(-7,-2,k))
    return up,[c],0.
def shot_plumes():
    """THE DIVE: India after dark from orbit, one last burning piece; the camera falls after it toward the lights of Ahmedabad"""
    orbit_view(V((.60,.72,-.24)),.8,clouds=.05); earthshine(.05); H=[]; BL=[]
    for nm,tex in(("india","earth-night.jpg"),("globe","earth-night.jpg")):
        m=bpy.data.materials[nm]; print('NIGHT',m.name,m.users,[x.name for x in bpy.data.materials if x.name.startswith(nm)]); n=NT(m); b=n.n["Principled BSDF"]; geo_=n.add("ShaderNodeTexCoord").outputs["Object"]; sc=n.v("SCALE",geo_); sc.node.inputs["Scale"].default_value=1/RE; X=n.add("ShaderNodeSeparateXYZ",inp={0:n.v("NORMALIZE",geo_)}).outputs; u=n.m("ADD",.5,n.m("DIVIDE",n.m("ARCTAN2",X[1],X[0]),2*math.pi)); v_=n.m("ADD",.5,n.m("DIVIDE",n.m("ARCSINE",X[2]),math.pi)); im=n.img("/home/user/data/"+tex,n.add("ShaderNodeCombineXYZ",inp={0:u,1:v_}).outputs[0]).outputs[0]
        g=n.add("ShaderNodeSeparateXYZ",inp={0:im}).outputs[0]; base=n.m("POWER",n.m("MULTIPLY",n.m("SUBTRACT",g,.012),5.,clamp=True),1.15); vo=n.add("ShaderNodeTexVoronoi",inp={"Vector":sc,"Scale":2600}); wn=n.add("ShaderNodeTexWhiteNoise",inp={"Vector":vo.outputs["Position"]}).outputs[0]; bl=val(n,1.); BL.append(bl); sp=n.m("MULTIPLY",n.m("MULTIPLY",ss(n,.42,.10,vo.outputs["Distance"]),n.m("POWER",wn,3.)),bl.outputs[0]); vo2=n.add("ShaderNodeTexVoronoi",inp={"Vector":sc,"Scale":45000}); wn2=n.add("ShaderNodeTexWhiteNoise",inp={"Vector":vo2.outputs["Position"]}).outputs[0]; sp=n.m("ADD",sp,n.m("MULTIPLY",ss(n,.40,.08,vo2.outputs["Distance"]),n.m("MULTIPLY",n.m("POWER",wn2,3.),1.5))); n.l(n.mix(wn2,(1,.50,.18),(1,.80,.52)),b.inputs["Emission Color"]); n.l(n.m("ADD",.0025,n.m("MULTIPLY",base,n.m("ADD",2.2,n.m("MULTIPLY",sp,55.)))),b.inputs["Emission Strength"])
    p=arcs((15.5,64.5),(150,1))["ahmedabad"]; m,h,f=streakmat("dive",60.,tail=.40); st=streak("dive",p,60,9,m); H.append(h); FD=[f]; r=np.random.default_rng(4)
    for i in range(7): o=V(r.normal(0,1,3).tolist()); m,h,f=streakmat(f"dv{i}",26.,tail=.20); FD.append(f); streak(f"dv{i}",[q+o*L(500,25,(j/69)**.6) for j,q in enumerate(p)],22,3,m); H.append(h)
    c=cam((0,0,0),(1,0,0),30); amd=p[-1]; up0=(amd-bpy.data.objects["EARTH"].matrix_world.translation).normalized(); d0=(V((-5000,2500,-4000))-amd); D0=d0.length; d0.normalize(); sd=d0.cross(up0).normalized()
    def up(t):
        k=min(1.03,max(-.03,t/2.6)); w=.55*k+.45*k*k; Q=D0*(330/D0)**w; hd=.80+.22*k; q=p[min(69,int(hd*69))]
        for i,h in enumerate(H): h.outputs[0].default_value=hd-(0 if i==0 else .008*i)
        for b_ in BL: b_.outputs[0].default_value=1-E((k-.42)/.30)   # coarse city glows hand over to street lights
        for f in FD: f.outputs[0].default_value=1-E((k-.50)/.16)   # burnt out before the camera falls past them
        c.location=amd+d0.lerp(up0,E((k-.35)/.65)*.93).normalized()*Q+shake(t,Q*.004*k); aim(c,amd.lerp(q,.62*(1-k*k))+V((0,0,0)),L(-24,-20,k)); c.data.lens=L(34,27,k)
    return up,[c],0.
def shot_deorbit():
    """the real plan: intact station, a visiting vehicle at the forward port pushing it down over empty ocean"""
    space(V((-.55,-.55,.45)),-44.,-128.,20,clouds=.9,rot=0.); xf,cy,cz=ida(); ship=crew_ship(); ship.matrix_world=Matrix.Translation((xf-.02,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y'); J=[]
    for i,(y,z) in enumerate(((1.1,1.1),(-1.1,1.1),(1.1,-1.1),(-1.1,-1.1))):
        T=trail(f"jet{i}",15,.18,2.4,dens=.0004,col=(.8,.85,1),fire=0,fade=1.); m=T.o.data.materials[0]; n=NT(m); v=next(x for x in n.n if x.type=="PRINCIPLED_VOLUME"); src=v.inputs["Density"].links[0].from_socket; v.inputs["Emission Color"].default_value=(.45,.62,1,1); n.l(n.m("MULTIPLY",src,2200.),v.inputs["Emission Strength"]); J.append((T,V((xf-8.6,cy+y,cz+z))))
    c=cam((0,0,0),(1,0,0),28)
    def up(t):
        for T,p in J: T.put(p,(1,0,0),-90*t); T.k.outputs[0].default_value=E((t-.5)/.5)*(1+.12*math.sin(t*61+p.y))
        k=t/4.4; a=math.radians(L(-152,-128,k)); r=L(48,96,E(k)); c.location=(-12+r*math.cos(a),r*math.sin(a),L(-14,24,k)); aim(c,(L(-15,-3,k),0,L(-6,-8,k)),L(7,-3,k))
    return up,[c],0.
def shot_nemo():
    """controlled re-entry far out over the darkening South Pacific"""
    earth(lat=-40.,lon=-131.,heading=135,alt_km=520,sun=V((-.80,.45,.11)),clouds=.75,cloud_rot=0.); sun_light(V((-.80,.45,.11)),2.4,col=(1,.8,.62)); stars(.6); bpy.context.view_layer.update(); H=[]; r=np.random.default_rng(2)
    for i in range(9):
        o=r.normal(0,1,2)*(.0 if i==0 else .75); p=[geo(L(-43.5+o[0],-49.5+o[0]*1.4,s),L(-134+o[1],-121+o[1]*1.6,s),L(105,18,s**1.6)) for s in np.linspace(0,1,70)]; w=95 if i==0 else r.uniform(28,60); m,h,f=streakmat(f"n{i}",26 if i==0 else 15,tail=.30); streak(f"n_{i}",p,w,w*.6,m); H.append((h,r.uniform(0,.9) if i else 0,f))
    c=cam((0,0,0),(1,0,0),34); tg=geo(-47.,-126.5,40)
    def up(t):
        for h,d,f in H: h.outputs[0].default_value=.02+1.05*max(0,(t+.5-d)/5.); f.outputs[0].default_value=1-E((t-3.0)/1.2)
        k=t/4.2; c.location=lv((-600,-500,0),(400,300,300),k); aim(c,tg+V((0,0,L(-1100,-300,k))),L(4,-2,k))
    return up,[c],0.

# ===================================================== CITIES
def city(name): import landmarks as LM; getattr(LM,"shot_"+name)(); world_soft(); return LM,bpy.context.scene.camera
def shot_marine():
    LM,c=city("marine_low"); p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); h=LM.CITY.lowdir; W=lambda r,u,f:camrel(c,r,u,f); f,=frag_only([("mods",F_MOD)],soot=.45,glow=2.2); gz=float(LM.CITY.z(p0.x,p0.y)); nn=V((-h.y,h.x,0)); fly=Fly(f,V((p0.x,p0.y,gz+84))-h*12-nn*17,V((p0.x,p0.y,gz+10))+h*330+nn*105,2.5,trail("t",420,3.5,15,fire=3.5,Lf=60),sag=6,spin=1.0,back=12)
    def up(t): LM.CITY.drive(t+3); fly.update(t); k=t/2.6; c.location=p0+h*16*k+V((0,0,3*k)); aim(c,p0+f0*200+V((-h.y*-1,-h.x,0))*L(6,-10,E(k))+V((0,0,L(24,20,k))),L(1.5,-1.5,k))
    return up,[c,f],0.
def shot_sealink():
    LM,c=city("sealink"); p0=c.location.copy(); d0=(c.rotation_quaternion@V((0,0,-1))); I=V((-232,806,.3)); f,=frag_only([("mods",F_MOD)],soot=.45,glow=2.2); TH=.95; s0=I+V((-95,215,215)); fly=Fly(f,s0,I,TH,trail("t",380,5,16,fire=3.5,Lf=75),spin=2.2)
    P=Plume("spray",I,H=92,R=25,S=95,col=(.96,.97,.98),dens=.09,fire=2.5,tau=.8,skirt=10,sharp=1.5); ej=Ejecta(I,240,46,.55,"foil",3,1.3); ej.w.r; m=ej.w.par.children[0].data.materials; m.clear(); m.append(mat("drop",(.85,.9,.93),.2))
    def up(t):
        a=t-TH; LM.CITY.drive(t); fly.update(t); f.hide_render=a>.02; P.update(a); ej.update(a); k=t/3.2; c.location=p0+V((14,22,-10))*k+(shake(t,.9*math.exp(-max(0,a-.35)*2.2)) if a>.35 else V((0,0,0))); aim(c,p0+d0*500+V((L(-150,-122,E(k*1.6)),0,L(60,8,E(k*2)))))
    return up,[c,f],0.
def shot_river():
    LM,c=city("riverfront"); p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); W=lambda r,u,f:camrel(c,r,u,f); f,=frag_only([("truss",F_TRUSS)],glow=5.); fly=Fly(f,W(-120,250,300),W(70,150,560),1.6,trail("t",460,6,18,fire=3.5,Lf=80),spin=1.4); h=V((f0.x,f0.y,0)).normalized()
    def up(t): LM.CITY.drive(t); fly.update(t); k=t/1.6; c.location=p0+h*34*k; aim(c,c.location+f0*300+V((0,0,L(34,26,k))),L(-2,1,k))
    return up,[c,f],0.
def night_ground(LM,ball=False):
    """live match under floodlights: warm city night outside, a white ring of LED light on the turf"""
    floodlit(); C=LM.CITY; C.lit.outputs[0].default_value=.75; import city as CT; CT.HZ=((.018,.020,.030),5200,.9); sc=bpy.context.scene; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.25; sc.cycles.volume_bounces=0; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.transparent_max_bounces=8
    b=bpy.data.materials["led"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value=38; b.inputs["Emission Color"].default_value=(.90,.95,1,1)
    b=bpy.data.materials["ads"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(.02,.10,.55,1); b.inputs["Emission Strength"].default_value=1.4
    for k in range(20):
        a=2*math.pi*(k+.5)/20; l=bpy.data.lights.new("fld","SPOT"); l.energy=6.5e4; l.color=(.93,.97,1); l.spot_size=1.75; l.spot_blend=.5; l.shadow_soft_size=2.2; o=link(bpy.data.objects.new("fld",l)); o.location=(122*math.cos(a),112*math.sin(a),40.2); o.rotation_euler=(V((12*math.cos(a),12*math.sin(a),0))-o.location).to_track_quat("-Z","Y").to_euler()
    for k in range(10):   # spill on the stands
        a=2*math.pi*k/10; o=ptlight("spill",(1,.95,.88),6.,4.2e3); o.location=(74*math.cos(a),68*math.sin(a),34)
IMP=V((16,41,.3))
def shot_match():
    LM,c=city("match"); night_ground(LM); p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); W=lambda r,u,f:camrel(c,r,u,f); f,=frag_only([("truss",F_TRUSS)],glow=16.); fly=Fly(f,V((-330,1150,1030)),V((-110,385,350)),3.2,trail("t",420,6,17,fire=9.,Lf=110),spin=1.1); G=ptlight("glow",(1,.50,.18),8.)
    def up(t):
        LM.CITY.drive(t); LM.MATCH.update(t+.02); fly.update(t); G.location=f.location-V((0,20,6)); G.data.energy=4.0e5*E((t-.4)/2.4); k=t/3.2; c.location=p0+V((.4,2.2,.1))*k; aim(c,c.location+f0*34+V((0,0,L(-.4,4.6,E((t-1.1)/1.6)))),0)
    return up,[c,f],0.
def shot_stadium():
    """night, inside the bowl: the burning truss comes over the roof and hits the empty outfield while the match is live"""
    LM,c=city("stadium"); night_ground(LM); I=IMP; f,=frag_only([("truss",F_TRUSS)],glow=16.); TH=1.75; fly=Fly(f,V((-110,385,350)),I+V((0,0,2)),TH,trail("t",420,6,17,fire=9.,Lf=110),sag=10,spin=1.3); P=Plume("imp",I,H=66,R=22,S=88,tau=.85,skirt=7,wind=(-.06,-.10),fire=9.,col=(.70,.62,.50),dens=.12); ej=Ejecta(I,300,34,.7,"rock",2); em=Ejecta(I+V((0,0,2)),420,30,.20,"hot",8); RN=Rain("rain",(6,20,.3),74,46,.42,1.5,5.6,"hot",v=(9,-14,-52),inner=12); FL=flash(I+V((0,0,9)),(1,.55,.25),6.); G=ptlight("glow",(1,.50,.18),8.); B0=ptlight("burn",(1,.42,.12),5.); B0.location=I+V((0,-4,7))
    q=LM.B(); ck=mat("crater",(.055,.045,.035),.95); LM.ering("crater",[(.1,.1,-1.2),(7,6,-.9),(11,10,.9),(13,12,1.2),(18,16,.15),(22,20,-.1)],ck,60,loc=tuple(I)); cr=bpy.data.objects["crater"]
    def up(t):
        a=t-TH; LM.CITY.drive(t); LM.MATCH.update(t+3.0,(a,I,(0,-70,0))); fly.update(t); cr.hide_render=a<.03; P.update(a); ej.update(a); em.update(a); RN.update(t); FL.energy=1.6e6*math.exp(-a*3.5) if a>0 else 0; G.location=f.location-V((0,8,5)); G.data.energy=5.0e5*E(t/1.2)*(1 if a<0 else math.exp(-a*3)); B0.data.energy=(9.0e4*(1+.25*math.sin(t*31)+.2*math.sin(t*47+1))) if a>0 else 0
        if a>0: f.location=I+V((0,0,4.2)); f.rotation_quaternion=Quaternion(V((.3,.9,.2)).normalized(),1.15)
        k=t/4.4; c.data.lens=30; c.location=lv((-30,-98,27),(-22,-80,21),E(k))+(shake(t,.95*math.exp(-(a-.32)*1.7)) if a>.32 else V((0,0,0))); tr=fly.pos(min(t,TH)); w=E(t/TH); aim(c,V((4,60,38)).lerp(V((tr.x*.35,tr.y*.8,min(tr.z*.36,110))),.45*(1-w)).lerp(I+V((-10,-14,16)),w),L(-3,2,k))
    return up,[c,f],0.
def shot_pitch():
    """on the turf: the wreck burns behind, wreckage keeps falling, players and umpires sprint for the boundary"""
    LM,c=city("stadium"); night_ground(LM); I=IMP; f,=frag_only([("truss",F_TRUSS)],glow=11.); P=Plume("imp",I,H=62,R=21,S=60,tau=.95,skirt=6,wind=(-.06,-.10),fire=0,col=(.60,.52,.42),dens=.10); FR=[Plume(f"fr{i}",I+V(o),H=h,R=r,S=r*1.4,tau=.4,skirt=.5,fire=3.6,col=(.25,.22,.20),dens=.10) for i,(o,h,r) in enumerate((((-7,-5,.5),13,3.6),((6,-4,1),17,4.2),((0,3,1),11,3.2)))]; RN=Rain("rain",(0,8,.3),46,46,.30,-.6,4.4,"hot",v=(7,-9,-44),inner=7); R2=Rain("rain2",(0,6,.3),48,110,.55,-.6,4.4,"metal",v=(7,-9,-44),seed=8,inner=7); B0=ptlight("burn",(1,.42,.12),5.); B0.location=I+V((0,-6,8)); LM.ering("crater",[(.1,.1,-1.2),(7,6,-.9),(11,10,.9),(13,12,1.2),(18,16,.15),(22,20,-.1)],mat("crater",(.055,.045,.035),.95),60,loc=tuple(I)); f.location=I+V((0,0,4.2)); f.rotation_mode="QUATERNION"; f.rotation_quaternion=Quaternion(V((.3,.9,.2)).normalized(),1.15); [setattr(q.o,'visible_shadow',False) for q in FR]; I2=V((-13,17,.3)); p2=Plume("i2",I2,H=9,R=3.0,S=11,tau=.4,skirt=1.3,fire=5.,col=(.55,.46,.34),dens=.3); e2=Ejecta(I2,170,13,.22,"rock",5); TH=1.35; s2,=[Rain("big",(I2.x,I2.y,.3),.1,1,3.2,TH,TH+.001,"metal",v=(14,-10,-58),seed=2)]
    def up(t):
        LM.CITY.drive(t); LM.MATCH.update(4.6+t*.02,(t+1.05,I,(-3,-46,0))); P.update(t+1.4); RN.update(t); R2.update(t); [q.update(t+1.6) for q in FR]; [q.v["f"].outputs[0].__setattr__("default_value",3.4*(1+.2*math.sin(t*19+i))) for i,q in enumerate(FR)]; s2.update(t); p2.update(t-TH); e2.update(t-TH); B0.data.energy=6.5e4*(1+.22*math.sin(t*31)+.18*math.sin(t*47+1))+(5e4*math.exp(-(t-TH)*5) if t>TH else 0)
        k=t/3.4; c.data.lens=30; c.location=V((-3.2,-19-8*k,1.5))+V((.05*math.sin(t*7.3),0,.06*math.sin(t*11.9)))+(shake(t,.16*math.exp(-(t-TH-.1)*3)) if t>TH+.1 else V((0,0,0))); aim(c,V((1.5,14,L(10.5,8.6,k))),1.2*math.sin(t*2.3))
    return up,[c],0.
def shot_pune():
    LM,c=city("pune_low"); p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); h=LM.CITY.lowdir; n=V((-h.y,h.x,0)); g=p0+h*104+n*30; g.z=float(LM.CITY.z(g.x,g.y))+.5; w,=frag_only([("wing",F_WING)],soot=.35,glow=1.6); TH=1.2; fly=Fly(w,g+h*70+n*60+V((0,0,175)),g+V((0,0,2.)),TH,trail("t",300,4,12,dens=.08,fire=3.0,Lf=45),spin=2.0,axis=(.5,.8,.2)); P=Plume("d",g,H=52,R=22,S=78,tau=.8,skirt=7,fire=2.4,dens=.24,col=(.72,.61,.48)); ej=Ejecta(g+V((0,0,1)),300,30,.8,"cell",4); print("WING",tuple(g))
    LM.CITY.brake=1.2+TH+.35; RN=Rain('rain',tuple(p0+h*120),110,120,.8,.6,3.4,'metal',v=(-10,4,-50),z=lambda x,y:float(LM.CITY.z(x,y)))
    def up(t):
        RN.update(t); a=t-TH; LM.CITY.drive(t+1.2); fly.update(t); P.update(a); ej.update(a); k=t/2.6; b=E(t/TH); c.location=p0+h*20*k+V((0,0,4*k))+(shake(t,.35*math.exp(-(a-.3)*2.4)) if a>.3 else V((0,0,0))); aim(c,c.location+f0*150+n*L(8,20,b)+V((0,0,L(46,14,b))),L(-2,1,k))
    return up,[c,w],0.
def shot_crash():
    """same highway at bumper height: a burning panel lands on the carriageway, the cars behind cannot stop in time, people run clear"""
    LM,c=city("pune_low"); C=LM.CITY; import crash,people; ax,at=C.lowaxis,C.lowat; h=C.lowdir; X0=at+30; z=lambda x,y:float(C.z(x,y))+.075
    P_=lambda s: V((*ax.interpolate(X0+80-s).coords[0],0)); d=(P_(75)-P_(5)).normalized(); n=V((-d.y,d.x,0))      # s grows toward the camera
    def F(s_,lane,la):
        p=P_(s_); q=P_(s_+1)-p; m=V((-q.y,q.x,0)).normalized(); p=p+m*((lane-.5)*3.5+la); return V((p.x,p.y,z(p.x,p.y)))
    B_=ax.buffer(9); C.lanes=[l for l in C.lanes if not B_.intersects(shapely.LineString(l[1][:,:2]))]; C.drive(0); T0=.62; ST=66.
    pile=crash.Pile([("car2",0,46,15.5,.35,.9),("car",0,34,16.5,.62,-1.3),("car3",0,21,17.,.85,1.1),("truck",0,3,14.,.5,.12),("auto",1,56,11.5,.20,.75),("car",1,42,17.,.78,-1.2),("car2",1,28,17.5,.74,.9),("bus",1,2,14.,.55,-.1),("car3",0,-16,14,.4,.3),("car",1,-14,14,.4,.4),("car2",0,-30,14,.4,.3)],(F,d,n),ST,T0)
    w,=frag_only([("wing",F_WING)],soot=.5,glow=9.); g=F(ST+4.5,.1,0); w.scale=(.20,.20,.20); fly=Fly(w,g+V((0,0,60))-d*22+n*10,g+V((0,0,.9)),T0-.05,None,spin=1.5,comp=0); D=Plume("dl",g,H=4.5,R=2.2,S=8,tau=.5,skirt=.7,fire=0,col=(.72,.66,.58),dens=.12); FR=Plume("fr",g+V((0,0,.3)),H=3.4,R=.9,S=1.4,tau=.35,skirt=.2,fire=3.,col=(.12,.11,.11),dens=.25); ej=Ejecta(g+V((0,0,.4)),220,10,.13,"cell",4); RN=Rain("rain",tuple(F(40,.5,0)),42,90,.30,-.4,4,"metal",v=(5,3,-40),z=z); CR=people.Crowd(9,F(62,2.75,0),d,3.2,17,seed=4,z=lambda x,y:z(x,y)-.093); bg=ptlight("burn",(1,.45,.14),1.5); bg.location=g+V((0,0,2.5))
    p0=F(ST+17,1.55,0)+V((0,0,2.1))
    def up(t):
        a=t-T0; C.drive(t); pile.update(t); fly.update(t); D.update(a); FR.update(a); FR.v["f"].outputs[0].default_value=2.6*(1+.2*math.sin(t*21)) if a>0 else 0; ej.update(a); RN.update(t); CR.update(t-.35); bg.data.energy=(5000*(1+.3*math.sin(t*33))) if a>0 else 0; k=t/3.2
        c.location=p0-d*1.2*k+V((.03*math.sin(t*8),0,.03*math.sin(t*13)))+(shake(t,.13*math.exp(-(a-.03)*3)) if a>.03 else V((0,0,0))); aim(c,F(ST-8,.62,0)+V((0,0,2.5)),1.0*math.sin(t*2.1)); c.data.lens=33
    return up,[c,w]+pile.moving(),0.
def shot_zeromile():
    LM,c=city("nagpur"); p0=c.location.copy(); f,=frag_only([("rus",F_RUS)],soot=.45,glow=2.2); W=lambda r,u,f_:camrel(c,r,u,f_); fly=Fly(f,W(70,105,95),W(-70,40,165),2.2,trail("t",560,6,19,fire=3.5,Lf=85),spin=.9); g,=[f.copy()]; link(g); g["fr"]=1; g.name="far"; fl2=Fly(g,W(60,190,250),W(-130,95,330),2.2,trail("t2",620,5,19,fire=3.2,Lf=80),spin=1.5)
    def up(t): LM.CITY.drive(t); fly.update(t); fl2.update(t); k=t/2.2; c.location=p0+V((-.8,.5,-.25))*k; aim(c,V((L(1.2,.6,k),L(0,-.6,k),L(5.0,9.2,E(k)))),L(-1.5,1.5,k))
    return up,[c,f,g],0.
def shot_deeksha():
    LM,c=city("deeksha"); p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); I=camrel(c,120,0,1150); I.z=0; P=Plume("d",I,H=230,R=60,S=230,tau=1.6,skirt=18,fire=2.0); T=trail("t",900,6,30,dens=.05); T.put(I+V((0,0,8)),(-.35,.2,-1),900)
    def up(t): LM.CITY.drive(t); P.update(t+1.0); T.k.outputs[0].default_value=.8; k=t/1.4; c.location=p0+V((9,22,2))*k; aim(c,c.location+f0*250+V((0,0,30)),0)
    return up,[c],0.
def shot_delhi():
    LM,c=city("delhi"); p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); W=lambda r,u,f_:camrel(c,r,u,f_); I=V((1366-95,-62-32,.2)); f,=frag_only([("lab",F_LAB)],soot=.45,glow=2.2); TH=1.45; fly=Fly(f,V((1366+48,-62+30,190)),I,TH,trail("t",420,5,17,fire=3.5,Lf=70),spin=1.8); P=Plume("d",I,H=88,R=30,S=125,tau=.95,skirt=9,fire=3.0,dens=.24,col=(.74,.62,.47)); ej=Ejecta(I,280,40,.9,"rock",6); FL=flash(I+V((0,0,8)),(1,.6,.3),5.); LM.CITY.crisp((1366,-62),330); print("LAWN",tuple(I))
    def up(t):
        a=t-TH; LM.CITY.drive(t); fly.update(t); f.hide_render=a>.02; P.update(a); ej.update(a); FL.energy=1.6e6*math.exp(-a*5) if a>0 else 0; k=t/3.2; c.location=p0+V((-8,4,L(0,16,E(k))))+(shake(t,.55*math.exp(-(a-.5)*2.2)) if a>.5 else V((0,0,0))); aim(c,p0+f0*200+V((0,0,L(38,14,E(t/1.6))))+V((-10,-26,0))*E(t/1.6),L(-2,1,k))
    return up,[c,f],0.
def shot_flee():
    """Kartavya Path lawns: families and office-goers run toward us, India Gate and the rising dust behind, wreckage still coming down"""
    LM,c=city("delhi"); import people; W=lambda r,u,f_:camrel(c,r,u,f_); x,y=1366.,-62.; I=V((x-170,y+88,.2)); o=V((x+80.5,y-3.6,0)); d=V((1,.03,0)).normalized(); LM.CITY.crisp((x,y),330); P=Plume("d",I,H=88,R=30,S=125,tau=1.25,skirt=9,fire=0,col=(.86,.76,.62)); CR=people.Crowd(22,o,d,12.5,24,seed=1,z=lambda x_,y_:float(LM.CITY.z(x_,y_))-.018); RN=Rain("rain",(x+14,y+2,.1),46,120,.42,-.8,3.6,"metal",v=(11,3,-42),inner=0); R2=Rain("rain2",(x-34,y+4,.1),44,40,.30,-.8,3.6,"hot",v=(3,3,-42),seed=6); I2=V((x+50,y+9,.1)); TH=.95; p2=Plume("i2",I2,H=10,R=3.2,S=13,tau=.45,skirt=1.4,fire=4.,col=(.74,.62,.46),dens=.30); e2=Ejecta(I2,190,13,.24,"rock",5); big=Rain("big",tuple(I2),.1,1,3.4,TH,TH+.001,"metal",v=(14,-6,-58),seed=2)
    def up(t):
        LM.CITY.drive(t); P.update(t+2.0); CR.update(t); RN.update(t); R2.update(t); big.update(t); p2.update(t-TH); e2.update(t-TH); k=t/2.6; c.location=V((x+84+4.*k,y-4.5,1.6))+V((0,.05*math.sin(t*7.3),.06*math.sin(t*11.9)))+(shake(t,.13*math.exp(-(t-TH-.08)*3)) if t>TH+.08 else V((0,0,0))); aim(c,V((x+20,y-.5,L(8.4,7.4,k))),1.1*math.sin(t*2.3)); c.data.lens=27
    return up,[c],0.
def shot_night():
    """Marine Drive after dark, the Queen's Necklace lit, the real station crossing overhead as a point of light"""
    import landmarks as LM; LM.shot_marine_low(); c=bpy.context.scene.camera; C=LM.CITY; sc=bpy.context.scene; C.lit.outputs[0].default_value=.75
    for o in list(bpy.data.objects):
        if o.type=="LIGHT": bpy.data.objects.remove(o)
    w=sc.world; n=NT(w); n.n.clear(); out=n.add("ShaderNodeOutputWorld"); bg=n.add("ShaderNodeBackground"); n.l(bg.outputs[0],out.inputs[0]); tc=n.add("ShaderNodeTexCoord").outputs["Generated"]; el=n.add("ShaderNodeSeparateXYZ",inp={0:tc}).outputs[2]; sky=n.mix(ss(n,-.02,.55,el),(.050,.042,.055),(.0045,.0085,.024)); vo=n.add("ShaderNodeTexVoronoi",inp={"Vector":tc,"Scale":95}); wn=n.add("ShaderNodeTexWhiteNoise",inp={"Vector":vo.outputs["Position"]}).outputs[0]; pt=n.m("MULTIPLY",n.m("MULTIPLY",ss(n,.075,.02,vo.outputs["Distance"]),n.m("POWER",wn,7.)),ss(n,.05,.35,el)); sm=n.add("ShaderNodeVectorMath",operation="ADD",inp={0:sky,1:n.add("ShaderNodeCombineXYZ",inp={0:n.m("MULTIPLY",pt,1.5),1:n.m("MULTIPLY",pt,1.6),2:n.m("MULTIPLY",pt,1.8)}).outputs[0]}).outputs[0]; n.l(sm,bg.inputs[0])
    sc.compositing_node_group=None; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.55
    for nm,cl,e in(("lampb",(1,.62,.26),26.),("v_lamp",(1,.93,.78),26.),("v_tail",(1,.03,.015),7.)): 
        for m in bpy.data.materials:
            if m.name.startswith(nm): b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*cl,1); b.inputs["Emission Strength"].default_value=e
    me=bpy.data.objects["lamps"].data; P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",P); P=P.reshape(-1,4,3); ctr=P.mean(1); X=P[:,1]-P[:,0]; ang=np.arctan2(X[:,1],X[:,0])
    for (x,y,z),a in zip(ctr,ang): l=bpy.data.lights.new("sod","SPOT"); l.energy=5200; l.color=(1,.62,.27); l.spot_size=2.5; l.spot_blend=.6; l.shadow_soft_size=.35; o=link(bpy.data.objects.new("sod",l)); o.location=(x-.5*math.sin(a),y+.5*math.cos(a),z+9.0)
    p0=c.location.copy(); f0=c.rotation_quaternion@V((0,0,-1)); h=C.lowdir; n_=V((-h.y,h.x,0)); st=mat("isspt",(1,1,1),.5,0,(1,.96,.88),420.); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=5.); me=bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free(); me.materials.append(st); S_=link(bpy.data.objects.new("isspt",me)); S_.visible_diffuse=False; S_.visible_glossy=False
    def up(t):
        C.drive(t); k=t/7.4; c.location=p0+h*22*k; e=math.radians(L(20,37,t/7.4)); az=math.radians(L(17,-9,t/7.4)); d=h*math.cos(e)*math.cos(az)-n_*math.cos(e)*math.sin(az)+V((0,0,math.sin(e))); S_.location=c.location+d*2600; tl=E((t-.9)/5.0); aim(c,c.location+h*200+n_*4+V((0,0,L(10,118,tl))),L(1,-1,k))
    return up,[c,S_],0.

exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'story.py')).read(),'story.py','exec'))
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'action.py')).read(),'action.py','exec'))
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'deorbit.py')).read(),'deorbit.py','exec'))
import direct
def patch(sh,src,out,pad=26):
    """re-render only the part of a finished frame where the craft's livery is, and feather it in (SRC=folder of the finished frames)"""
    from PIL import Image; import shutil; sc=bpy.context.scene; c=sc.camera; W,H=sc.render.resolution_x,sc.render.resolution_y; bpy.context.view_layer.update(); R=bpy.data.objects["SHIP"].matrix_world; big="service" in bpy.data.objects; B=[]
    G=[[(2.45*math.cos(math.radians(a)),2.45*math.sin(math.radians(a)),z) for a in range(222,314,6) for z in np.linspace(-5.1,-10.6,10)]] if big else [[(q*math.cos(a),q*math.sin(a),z) for z in(-2.12,-2.6,-3.2,-3.74) for q in(1.28+(-z-.55)/3.2*.70,) for a in np.linspace(math.radians(m-15),math.radians(m+15),7)] for m in(270,90)]
    from bpy_extras.object_utils import world_to_camera_view as w2c
    if big: G+=[[(q*math.cos(a),q*math.sin(a),z) for z in(-2.12,-2.6,-3.2,-3.74) for q in(1.28+(-z-.55)/3.2*.70,) for a in np.linspace(math.radians(m-15),math.radians(m+15),7)] for m in(270,90)]
    for g in G:
        w=[(R@V(p),(R.to_3x3()@V((p[0],p[1],0))).normalized()) for p in g]
        if not any((c.matrix_world.translation-p).dot(n)>0 for p,n in w): continue
        q=[w2c(sc,c,p) for p,n in w]; q=[x for x in q if x.z>0]
        if not q: continue
        x0,x1,y0,y1=min(x.x for x in q)*W-pad,max(x.x for x in q)*W+pad,(1-max(x.y for x in q))*H-pad,(1-min(x.y for x in q))*H+pad; x0,x1,y0,y1=max(0,int(x0)),min(W,int(x1)),max(0,int(y0)),min(H,int(y1))
        if x1-x0>2 and y1-y0>2: B.append((x0,y0,x1,y1))
    if not B: shutil.copy(src,out); print("SAME",end=" "); return
    x0,y0,x1,y1=min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B); r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,1-y1/H,1-y0/H
    t=out+".p.png"; render(t); a=np.asarray(Image.open(src).convert("RGB"),np.float32); b=np.asarray(Image.open(t).convert("RGB"),np.float32); os.remove(t); m=np.ones((H,W),np.float32); X,Y=np.meshgrid(np.arange(W),np.arange(H)); ed=lambda d,on:np.clip((d-3)/14,0,1) if on else 1.
    m=ed(X-x0,x0>0)*ed(x1-1-X,x1<W)*ed(Y-y0,y0>0)*ed(y1-1-Y,y1<H)*(X>=x0)*(X<x1)*(Y>=y0)*(Y<y1); Image.fromarray(np.clip(a+(b-a)*m[...,None]+.5,0,255).astype(np.uint8)).save(out,"PNG"); print("PATCH",x0,y0,x1,y1,"edge diff",round(float(np.abs(b-a)[(m>0)&(m<1)].mean()) if ((m>0)&(m<1)).any() else 0,2),end=" ")
SRC=os.environ.get("SRC")
if __name__=="__main__":
    a=[x for x in sys.argv[1:]]; O="/home/user/data/film"
    if "--out" in a: i=a.index("--out"); O=a[i+1]; del a[i:i+2]
    sh,W,SPP=a[0],int(a[1]),int(a[2]); s0,s1=SHOTS[sh]; F0,F1=round(s0*FPS),round(s1*FPS); N=F1-F0; R=range(N)
    if len(a)>3 and a[3]=="half": R=sorted(set(range(0,N,2))|{N-1}|set(dict(dock=(95,160,244),strike=range(16,44),breakup=(39,),plumes=range(38,62),match=range(16,50),marine=range(0,20),stadium=range(26,56),sealink=range(14,32),pune=range(4,37),delhi=range(34,44),crash=range(12,40),flee=range(22,32),rewind=range(0,34),roof=range(16,36),skylab=range(16,56)).get(sh,())))   # smooth slow shots: every 2nd frame, tools/tween.py makes the rest
    elif len(a)>3: R=[int(x) for x in a[3].split(",")] if "," in a[3] else range(int(a[3].split("-")[0]),min(N,int(a[3].split("-")[-1])+1))
    O=f"{O}/{sh}"; os.makedirs(O,exist_ok=True); R=[f for f in R if not os.path.exists(f"{O}/{f:04d}.png")]
    if not R: print("NOTHING TO DO",sh); sys.exit()
    sc=reset(W,W*16//9,SPP); sc.render.fps=FPS; t0=time.time(); up,mov,_=globals()["shot_"+sh](); up=direct.recam(sh,up,globals()); [setattr(m.cycles,"emission_sampling","NONE") for m in bpy.data.materials]; CT=sys.modules.get("city"); CT and CT.HZ and sh!="night" and CT.haze_materials(); print("BUILD",sh,round(time.time()-t0),"s, frames",N,flush=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5;
    for f in R:
        t=f/FPS
        for o in mov: o.animation_data_clear()
        Q={}
        for fr,dt in((0,-1/FPS),(2,1/FPS)):
            tk=t+dt; cc=next((c for c in direct.CUTS.get(sh,()) if (t<c)!=(tk<c)),None)      # never blur across a camera cut inside a shot
            up(tk if cc is None else (cc if dt<0 else cc-1e-4))
            for o in mov:      # q and -q are the same pose: keep one sign, or the blur spins the long way round
                q=o.rotation_quaternion.copy(); q.negate() if o.name in Q and q.dot(Q[o.name])<0 else None; o.rotation_quaternion=q; Q[o.name]=q
            for o in mov: [o.keyframe_insert(p,frame=fr) for p in("location","rotation_quaternion")]
        up(t); sc.frame_set(1); t1=time.time(); (patch(sh,f"{SRC}/{sh}/{f:04d}.png",f"{O}/tmp_{f:04d}.png") if SRC else render(f"{O}/tmp_{f:04d}.png")); os.replace(f"{O}/tmp_{f:04d}.png",f"{O}/{f:04d}.png"); print("FRAME",sh,f,round(time.time()-t1,1),flush=True)
