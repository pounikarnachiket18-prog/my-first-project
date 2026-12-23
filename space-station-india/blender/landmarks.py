from city import *
class B:
    """multi-material mesh accumulator"""
    def __init__(s): s.bm=bmesh.new(); s.ms=[]
    def _m(s,vs,m):
        if m not in s.ms: s.ms.append(m)
        i=s.ms.index(m)
        for f in {f for v in vs for f in v.link_faces}: f.material_index=i
    def bar(s,a,b,r,m,seg=8,r2=None):
        a,b=Vector(a),Vector(b); d=b-a; M=Matrix.Translation((a+b)/2)@d.to_track_quat("Z","Y").to_matrix().to_4x4(); s._m(bmesh.ops.create_cone(s.bm,segments=seg,radius1=r,radius2=r2 or r,depth=d.length,cap_ends=True,matrix=M)["verts"],m)
    def beam(s,a,b,w,h,m,w2=None,h2=None):
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); x=(Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0))).cross(d).normalized(); y=d.cross(x); w2=w2 or w; h2=h2 or h
        v=[s.bm.verts.new(p+x*i*ww/2+y*j*hh/2) for p,ww,hh in((a,w,h),(b,w2,h2)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): s.bm.faces.new([v[k] for k in f])
        s._m(v,m)
    def box(s,c,sz,m,yaw=0): 
        r=bmesh.ops.create_cube(s.bm,size=1,matrix=Matrix.Translation(c)@Matrix.Rotation(yaw,4,"Z")@Matrix.Diagonal((*sz,1)))["verts"]; s._m(r,m)
    def ball(s,c,r,m,sc=(1,1,1),sub=3): s._m(bmesh.ops.create_icosphere(s.bm,subdivisions=sub,radius=r,matrix=Matrix.Translation(c)@Matrix.Diagonal((*sc,1)))["verts"],m)
    def done(s,name,loc=(0,0,0),yaw=0,smooth=False,bev=0):
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); me=bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free(); [me.materials.append(m) for m in s.ms]; o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler[2]=yaw
        if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.6)
        if bev: q=o.modifiers.new("b","BEVEL"); q.width=bev; q.segments=2
        return o
def stone(name,c,sc=1.,dirt=.5,blocks=0):
    m=mat(name,c,.85); n=NT(m); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeTexCoord").outputs["Object"]; z=n.add("ShaderNodeTexNoise",inp={"Vector":p,"Scale":.35*sc,"Detail":10,"Roughness":.65}).outputs[0]
    col=n.mix(n.m("MULTIPLY",n.m("SUBTRACT",z,.38),2.2,clamp=True),c,tuple(x*(1-dirt) for x in c)); h=n.add("ShaderNodeTexNoise",inp={"Vector":p,"Scale":4*sc,"Detail":6}).outputs[0]
    if blocks:
        sp=n.add("ShaderNodeSeparateXYZ",inp={0:p}); u=n.m("ADD",sp.outputs[0],sp.outputs[1]); br=n.add("ShaderNodeTexBrick",inp={"Vector":n.add("ShaderNodeCombineXYZ",inp={0:u,1:sp.outputs[2]}).outputs[0],"Scale":1/blocks,"Mortar Size":.012,"Color1":(1,1,1,1),"Color2":(.86,.86,.86,1),"Mortar":(.45,.42,.4,1)}); col=n.mix(1.,col,br.outputs[0],"MULTIPLY")
    n.l(col,b.inputs["Base Color"]); n.l(n.add("ShaderNodeBump",inp={"Strength":.35,"Distance":.06/sc,"Height":h}).outputs[0],b.inputs["Normal"]); return m

# ---------------- Narendra Modi Stadium: OSM outline 312 x 287 m, ~40 m roof level, 30 m PTFE cantilever, Y-columns 30 m
SLAT,SLON=23.0917936,72.597333
def ering(name,prof,mt,seg=360,loc=(0,0,0),attr=None,smooth=False):
    """profile of (a,b,z) semi-axes lofted round the oval"""
    v=[];f=[]; th=np.linspace(0,2*np.pi,seg,endpoint=False)
    for a,b,z in prof: v+=[(a*math.cos(t),b*math.sin(t),z) for t in th]
    for i in range(len(prof)-1):
        for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(mt); me.polygons.foreach_set("use_smooth",[smooth]*len(f)); o=link(bpy.data.objects.new(name,me)); o.location=loc; return o
def stadium(loc=(0,0,0)):
    X=lambda k:(156*k,143.7*k)
    con=stone("conc",(.52,.50,.47),.6,.25); white=mat("st_white",(.78,.78,.76),.5); steel=mat("st_steel",(.62,.63,.65),.4,.6); dk=mat("st_dark",(.05,.05,.055),.6)
    # turf
    tf=mat("turf",(.06,.16,.03),.9); n=NT(tf); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:p}); x,y=sp.outputs[0],sp.outputs[1]
    st=n.m("GREATER_THAN",n.m("FRACT",n.m("DIVIDE",x,11.)),.5); st2=n.m("GREATER_THAN",n.m("FRACT",n.m("DIVIDE",y,11.)),.5); ck=n.m("ABSOLUTE",n.m("SUBTRACT",st,st2)); nz=n.add("ShaderNodeTexNoise",inp={"Vector":p,"Scale":.35,"Detail":9}).outputs[0]
    c=n.mix(ck,(.050,.135,.022),(.072,.175,.032)); c=n.mix(n.m("MULTIPLY",nz,.45),c,(.045,.10,.02)); r=n.m("SQRT",n.m("ADD",n.m("POWER",n.m("DIVIDE",x,79.),2),n.m("POWER",n.m("DIVIDE",y,72.),2)))
    rope=n.m("LESS_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",r,1)),.006); ax,ay=n.m("ABSOLUTE",x),n.m("ABSOLUTE",y)
    sq=n.m("MULTIPLY",n.m("LESS_THAN",ax,17),n.m("LESS_THAN",ay,13)); str_=n.m("GREATER_THAN",n.m("FRACT",n.m("DIVIDE",x,3.4)),.12); c=n.mix(n.m("MULTIPLY",n.m("MULTIPLY",sq,str_),.55),c,(.13,.175,.055))
    pit=n.m("MULTIPLY",n.m("LESS_THAN",ax,1.55),n.m("LESS_THAN",ay,11)); c=n.mix(pit,c,n.mix(n.add("ShaderNodeTexNoise",inp={"Vector":p,"Scale":1.6,"Detail":10}).outputs[0],(.30,.215,.115),(.47,.36,.215))); cre=n.m("MULTIPLY",n.m("LESS_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",ay,8.84)),.09),n.m("LESS_THAN",ax,1.8)); c=n.mix(n.m("MAXIMUM",rope,cre),c,(.85,.85,.85)); n.l(c,b.inputs["Base Color"])
    ering("field",[(.01,.01,.25),(88,80,.25)],tf,loc=loc); ering("apron_track",[(88,80,.24),(94,86,.24)],mat("trk_",(.30,.29,.27),.8),loc=loc)
    ads=mat("ads",(.03,.06,.16),.4); ering("adboards",[(86,78,.2),(86,78,1.25)],ads,loc=loc)
    # seats: every row is a real step; colour blocks per bay, aisles every 24th segment
    def seats(nm,base,alt):
        m=mat(nm,base,.55); n=NT(m); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:p}); an=n.m("ARCTAN2",n.m("DIVIDE",sp.outputs[1],143.7),n.m("DIVIDE",sp.outputs[0],156))
        bay=n.m("MULTIPLY",an,52/(2*math.pi)); fr=n.m("FRACT",bay); wn=n.add("ShaderNodeTexWhiteNoise",inp={"Vector":n.add("ShaderNodeVectorMath",operation="SNAP",inp={0:p,1:(.55,.55,.55)}).outputs[0]}).outputs[0]
        nx=n.add("ShaderNodeSeparateXYZ",inp={0:n.add("ShaderNodeNewGeometry").outputs["Normal"]}).outputs[2]; riser=n.m("LESS_THAN",nx,.5)
        c=n.mix(n.m("GREATER_THAN",wn,.80),base,alt); c=n.mix(n.m("LESS_THAN",fr,.055),c,(.42,.41,.39)); c=n.mix(n.m("MULTIPLY",riser,.45),c,(.10,.09,.085)); n.l(c,b.inputs["Base Color"]); return m
    low=seats("seat_low",(.66,.17,.018),(.75,.30,.05)); up=seats("seat_up",(.66,.17,.018),(.05,.16,.42))
    def tier(nm,a0,b0,z0,rows,dr,dz,m):
        P=[]
        for i in range(rows): P+=[(a0+i*dr,b0+i*dr,z0+i*dz),(a0+(i+1)*dr,b0+(i+1)*dr,z0+i*dz)] if i==0 else [(a0+i*dr,b0+i*dr,z0+i*dz),(a0+(i+1)*dr,b0+(i+1)*dr,z0+i*dz)]
        ering(nm,P,m,416,loc); return a0+rows*dr,b0+rows*dr,z0+(rows-1)*dz
    a,b_,z=tier("lower",94,86,2.0,32,.82,.44,low); ering("wall0",[(94,86,.2),(94,86,2.)],con,loc=loc)
    ering("concourse",[(a,b_,z),(a,b_,z+1.1),(a+.3,b_+.3,z+1.1),(a+.3,b_+.3,z),(a+5,b_+5,z),(a+5,b_+5,z+4.6)],con,loc=loc); boxg=mat("boxglass",(.02,.03,.04),.08); ering("suites",[(a+4.9,b_+4.9,z+.6),(a+4.9,b_+4.9,z+4.0)],boxg,loc=loc)
    a2,b2=a-2,b_-2; ering("fascia",[(a2+7,b2+7,z+4.4),(a2,b2,z+4.4),(a2,b2,z+5.9),(a2+.3,b2+.3,z+5.9)],white,loc=loc)
    a3,b3,z3=tier("upper",a2+.3,b2+.3,z+4.9,36,.80,.62,up); ering("backwall",[(a3,b3,z3),(a3,b3,z3+3)],con,loc=loc)
    # outer concourse slabs, Y-columns, roof
    q=B(); NB=52; zr=43.
    for zz in(0.4,7.5,14.5,21.5,28.5): ering("slab",[(a3-14,b3-14,zz-.7),(150,138,zz-.7),(150,138,zz),(149.7,137.7,zz+1.1),(149.5,137.5,zz),(a3-14,b3-14,zz)],con,loc=loc)
    ering("coreglass",[(141,129,.3),(141,129,34)],boxg,loc=loc)
    for i in range(NB):
        t=2*math.pi*(i+.5)/NB; e=lambda k,dz,dt=0:(k*156*math.cos(t+dt),k*143.7*math.sin(t+dt),dz); dt=.034
        q.beam(e(.985,0),e(.99,13),2.7,1.6,white); q.beam(e(.99,13),e(1.0,31,dt),2.0,1.2,white,1.2,1.); q.beam(e(.99,13),e(1.0,31,-dt),2.0,1.2,white,1.2,1.)
        for d in(dt,-dt): q.bar(e(1.0,31,d),e(.985,zr-2.6,d),.45,steel)
        t2=math.pi/NB
        q.bar(e(.992,zr+2.6,-t2),e(.80,zr-1.0,-t2),.16,steel,6); q.bar(e(.985,zr-2.6,-t2),e(.80,zr-1.0,-t2),.13,steel,6)
        for j in range(2):
            u0,u1=(j/2-.5)*2*t2,(j/2)*2*t2; q.bar(e(.992,zr+2.6,u0),e(.985,zr-2.6,u1),.2,steel,6); q.bar(e(.985,zr-2.6,u0),e(.985,zr-2.6,u1),.35,steel,6); q.bar(e(.992,zr+2.6,u0),e(.992,zr+2.6,u1),.35,steel,6)
    q.done("stadium_frame",loc)
    # scalloped PTFE membrane
    mem=mat("ptfe",(.88,.88,.86),.55); bb=mem.node_tree.nodes["Principled BSDF"]; bb.inputs["Transmission Weight"].default_value=0; bb.inputs["Subsurface Weight"].default_value=.0
    seg=NB*12; v=[];f=[]; K=9
    for i in range(K):
        s_=i/(K-1); k=.997+(.80-.997)*s_; 
        for j in range(seg):
            t=2*math.pi*j/seg; fr=(j%12)/12; sag=math.sin(math.pi*fr); zz=zr+2.9-3.6*s_+1.5*sag*math.sin(math.pi*min(1,s_*1.0+.12))-.6; v.append((k*156*math.cos(t),k*143.7*math.sin(t),zz))
    for i in range(K-1):
        for j in range(seg): f.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    me=bpy.data.meshes.new("membrane"); me.from_pydata(v,[],f); me.materials.append(mem); me.polygons.foreach_set("use_smooth",[True]*len(f)); link(bpy.data.objects.new("membrane",me)).location=loc
    led=mat("led",(1,1,1),.4,emit=(1,.97,.9),es=6); q=B()
    for i in range(NB*6): t=2*math.pi*i/(NB*6); q.box((.802*156*math.cos(t),.802*143.7*math.sin(t),zr-1.9),(.9,.5,.5),led,t)
    q.done("led_ring",loc); ering("catwalk",[(.80*156,.80*143.7,zr-1.3),(.806*156,.806*143.7,zr-1.3),(.806*156,.806*143.7,zr-2.6),(.80*156,.80*143.7,zr-2.6),(.80*156,.80*143.7,zr-1.3)],steel,loc=loc)
    ering("plinth",[(152,140,.15),(176,164,.15)],stone("pl",(.42,.39,.35),.3,.2),loc=loc)
def shot_stadium():
    global CITY; CITY=c=City("ahmedabad",SLAT,SLON,1700,focus=(0,0),near=900,skip=lambda n,g:"Narendra Modi" in n or g.centroid.distance(Point(0,0))<150,notree=lambda x,y:np.hypot(x/1.1,y)<172)
    stadium(); global MATCH; MATCH=__import__('live').Match(c); sky(33,205,(.86,.84,.80),15000,strength=.11,sun_e=6.2); cam((-110,-395,190),(0,70,30),25)

def shot_match():
    shot_stadium(); c=bpy.context.scene.camera; c.location=(-4.3,-28.5,2.7); c.data.lens=58; aim(c,(-.75,4,5.3))
# ---------------- Bandra-Worli Sea Link
def sealink(c):
    con=stone("sl_conc",(.62,.60,.55),.25,.22); road=mat("sl_road",(.07,.07,.07),.85); wt=mat("stay",(.82,.80,.70),.45); wl=mat("ln",(.8,.8,.8),.6)
    L=sorted([shapely.line_merge(g) for g,r in c.R if "Sea Link" in ((r["names"] or {}).get("primary") or "") and "Flyover" not in r["names"]["primary"] and g.length>2500],key=lambda g:-g.length)[:2]; zd=lambda y:np.interp(y,Y0,Z0); Y0,Z0=(-2200,-1300,600,1350,1700,2600),(9,14,22,22,14,6)
    q=B(); tw=[]
    for g in L:
        P=np.array(g.coords)[:,:2]; P=P if P[0,1]<P[-1,1] else P[::-1]; g=shapely.LineString(P); n=int(g.length//10); S=[g.interpolate(i*10) for i in range(n+1)]
        for i in range(n):
            a,b=S[i],S[i+1]; A=(a.x,a.y,float(zd(a.y))); Bb=(b.x,b.y,float(zd(b.y))); e=Vector((b.x-a.x,b.y-a.y,0)).normalized(); r=Vector((e.y,-e.x,0)); up=lambda p,z,o=0:(p[0]+r.x*o,p[1]+r.y*o,p[2]+z); q.beam(up(A,-1.4),up(Bb,-1.4),17.5,.7,con); q.beam(up(A,-2.6),up(Bb,-2.6),9,2.,con); q.beam(up(A,-1.0),up(Bb,-1.0),15.8,.14,road)
            for o in(-8.3,8.3): q.beam(up(A,-.6,o),up(Bb,-.6,o),.35,1.1,con)
            if i%2==0:
                for o in(-3.6,0,3.6): q.beam(up(A,-.90,o),(A[0]+e.x*4+r.x*o,A[1]+e.y*4+r.y*o,A[2]-.90),.2,.03,wl)
            if i%4==0: q.bar(up(A,-1,8.4),up(A,9,8.4),.12,con,6); q.beam(up(A,9,8.4),up(A,9.2,6),.25,.2,con)
        for (yT,HT,span,half) in((TY,128,250,22),(TW,55,75,9)):   # Bandra main pylons + Worli channel towers
            sT=min(range(n+1),key=lambda i:abs(S[i].y-yT)); p=S[sT]; e=Vector((S[sT+1].x-S[sT-1].x,S[sT+1].y-S[sT-1].y,0)).normalized(); r=Vector((e.y,-e.x,0)); o=Vector((p.x,p.y,0)); z=float(zd(p.y)); mg=HT*.72
            for sx in(-1,1):
                for se in(-1,1): q.beam(o+r*sx*13+e*se*HT*.13+Vector((0,0,-2)),o+r*sx*1.6+e*se*1.8+Vector((0,0,mg)),4.2*HT/128+1.4,5*HT/128+1.2,con,3.0,3.4)
                q.beam(o+r*sx*12.0+e*-HT*.12+Vector((0,0,z-4)),o+r*sx*12.0+e*HT*.12+Vector((0,0,z-4)),2.4,3,con)
            q.beam(o+Vector((0,0,mg-3)),o+Vector((0,0,HT)),6.2,7.0,con,4.2,4.6); q.box(o+Vector((0,0,-1)),(40*HT/128+6,44*HT/128+6,5),con,math.atan2(e.y,e.x))
            for sd in(-1,1):
                N=33 if HT>100 else 20
                for k in range(N):
                    dist=14+(span-20)*k/(N-1); j=sT+sd*dist/10; i0=int(j); fr=j-i0
                    if i0<0 or i0+1>n: continue
                    D_=Vector((S[i0].x*(1-fr)+S[i0+1].x*fr,S[i0].y*(1-fr)+S[i0+1].y*fr,z-1)); hz=mg+2+(HT-mg-6)*(k/(N-1))
                    for sx in(-1,1): q.bar(D_+r*sx*8.6,o+r*sx*1.4+Vector((0,0,hz)),.17,wt,5)
        for i in range(0,n,5):
            p=S[i]
            if min(abs(p.y-TY)-245,abs(p.y-TW)-70)<0 and (abs(p.y-TY)<245 or abs(p.y-TW)<70): continue
            z=float(zd(p.y)); q.bar((p.x,p.y,-4),(p.x,p.y,z-3.2),2.2,con,12); q.box((p.x,p.y,0),(9,9,2.4),con)
    q.done("sealink")
TY,TW=960,-700
SLY,SLZ=(-2200,-1300,600,1350,1700,2600),(9,14,22,22,14,6)
def shot_sealink():
    global CITY; CITY=c=City("mumbai",19.0275,72.8180,2700,focus=(700,1500),near=700,seed=4,deck=lambda r,y:float(np.interp(y,SLY,SLZ))-.88); sealink(c); sky(16,245,(.80,.70,.60),16000,sun_col=(1,.76,.50),sun_e=7.0,strength=.11); cam((-330,560,70),(60,985,52),24)
MD=shapely.LineString([(136,-1588),(247,-1371),(322,-1153),(386,-772),(373,-460),(289,-125),(159,175),(-130,598),(-463,984),(-836,1288)])
def marine_h(c0,h,r):
    if r["height"] or r["num_floors"]: return h
    d=MD.distance(c0); return min(h,20)+2 if d<260 else h*(1.5 if h>35 else 1)
def tetrapods(c,line,rad=70):
    con=stone("tetra",(.30,.28,.25),1.5,.5); b=B(); C=Vector((0,0,.9))
    for d in((0,0,1),(.94,0,-.33),(-.47,.82,-.33),(-.47,-.82,-.33)): b.bar(C,C+Vector(d)*1.25,.48,con,10,.34)
    o=b.done("tetrapod",smooth=True); w=c.wmask>127; e=cv2.dilate(w.astype(np.uint8),np.ones((3,3)))-w; ys,xs=np.where(e>0); k=2*c.H/c.TX; T=[]
    for i,j in zip(ys,xs):
        x,y=j*k-c.H,c.H-i*k
        if line.distance(Point(x,y))<rad:
            for _ in range(3): T.append((x+c.rng.normal(0,3.2),y+c.rng.normal(0,3.2),c.rng.uniform(-.8,1.0),c.rng.uniform(0,6.3),c.rng.uniform(.9,1.5)))
    print("TETRA",len(T)); c.scatter("tetrapods",o,T)
def shot_marine():
    global CITY; CITY=c=City("mumbai",18.944,72.8205,2400,focus=(300,-700),near=1000,hfun=marine_h); palms(c,"Netaji|Marine Drive"); tetrapods(c,MD); sky(22,240,(.84,.80,.74),15000,sun_col=(1,.83,.62),sun_e=6.5,strength=.11); cam((235,-1330,120),(165,120,0),24)
def palm_mesh():
    """Coconut-type palm: ringed leaning trunk, 20 arching fronds, each a rib with hanging leaflets."""
    lf=mat("palm",(.045,.095,.018),.45); lf2=mat("palm2",(.09,.12,.025),.5); tr=mat("palmtr",(.20,.17,.125),.9); q=B(); H=9.; rg=np.random.default_rng(4)
    for i in range(18): f=lambda i:(.035*(i/3)**2*.5,0,H*i/18); q.bar(f(i),f(i+1),.215-.0055*i,tr,9,.185-.0055*i)
    top=Vector((.035*36*.5,0,H))
    for k in range(20):
        a=k*2.399+rg.normal(0,.1); up=1.05-1.35*(k/19); D=Vector((math.cos(a),math.sin(a),0)); S_=Vector((-D.y,D.x,0)); L=rg.uniform(3.0,3.8); p=top.copy(); th=up; P=[p.copy()]
        for i in range(12): p=p+(D*math.cos(th)+Vector((0,0,math.sin(th))))*(L/12); th-=.10+.012*i; P.append(p.copy())
        for i in range(12): q.bar(P[i],P[i+1],.028-.002*i,lf2,4)
        m=lf if k%6 else lf2; vs=[]
        for i in range(34):
            t=i/33*11.6; b=int(t); o=P[b].lerp(P[b+1],t-b); d=(P[b+1]-P[b]).normalized(); l=.85*math.sin(math.pi*min(1,.16+.84*i/33))**.6+.08
            for g in(-1,1): e=(S_*g*.80+d*.55+Vector((0,0,-.42-.25*rg.random()))).normalized(); w=d*.042; vs+=(v:=[q.bm.verts.new(x) for x in(o-w,o+w,o+e*l*.6+w*.8+Vector((0,0,.03)),o+e*l+Vector((0,0,-.05)),o+e*l*.6-w*.8)]); q.bm.faces.new(v)
        q._m(vs,m)
    for k in range(7): q.ball((top.x+.22*math.cos(k),.22*math.sin(k),H-.18),.13,mat("coco",(.12,.13,.03),.5),(1,1,1.2),1)
    return q.done("palm_m",smooth=False)
def palms(c,pat,gap=14):
    import re; T=[]
    for q,cl,wd,r in c.roads:
        nm=((r["names"] or {}).get("primary") or "")
        if not re.search(pat,nm): continue
        for i in range(int(q.length//gap)):
            a,b=q.interpolate(i*gap),q.interpolate(i*gap+1); y=math.atan2(b.y-a.y,b.x-a.x)
            for sg in(-1,1): 
                x_,y_=a.x-math.sin(y)*sg*(wd/2+2.5),a.y+math.cos(y)*sg*(wd/2+2.5); i_,j_=int((c.H-y_)/(2*c.H)*c.TX),int((x_+c.H)/(2*c.H)*c.TX)
                if 0<=i_<c.TX and 0<=j_<c.TX and c.road[i_,j_]<90 and c.wat[i_,j_]<40: T.append((x_,y_,0,c.rng.uniform(0,6.3),c.rng.uniform(.8,1.2)))
    print("PALMS",len(T)); c.scatter("palms",palm_mesh(),T)

# ---------------- Pune: Katraj-Dehu Road (Mumbai-Bengaluru) bypass at Baner, real relief
def shot_pune():
    global CITY; CITY=c=City("pune",18.5600,73.7720,2600,focus=(-500,500),near=900,relief=True,seed=5); c.apron.location.z=-90
    sky(38,150,(.80,.84,.88),13000,sun_col=(1,.95,.87),sun_e=5.8,strength=.12,dust=1.); cam((-1050,1750,float(c.z(-1050,1750))+190),(-420,250,20),26)
def low(c,near,h=6.5,back=1,side=0.,lens=30,cls=("motorway","trunk","primary"),look=110,drop=1.0):
    """Drop the camera over the nearest main carriageway, looking along the real road."""
    P=shapely.Point(near); q,k,w,r=min((x for x in c.roads if x[1] in cls and x[0].length>90),key=lambda x:x[0].distance(P)); L=q if back>0 else shapely.LineString(list(q.coords)[::-1]); d=min(L.project(P),L.length-60); a,b=L.interpolate(d),L.interpolate(min(L.length,d+look)); t=Vector((b.x-a.x,b.y-a.y,0)).normalized(); n=Vector((-t.y,t.x,0)); p=Vector((a.x,a.y,0))+n*side; z=float(c.z(p.x,p.y)); c.crisp((a.x+t.x*170,a.y+t.y*170)); c.lowdir=t; c.lowaxis,c.lowat,c.lowwd=L,d,w; c.signal(t,(a.x+t.x*250,a.y+t.y*250)); print("LOW",k,round(L.length),tuple(p),r["names"] and r["names"]["primary"]); cam((p.x,p.y,z+h),tuple(p+t*look+Vector((0,0,z+h*drop))),lens)
def shot_pune_low(): shot_pune(); low(CITY,(-700,1100),7.5,-1,side=5,lens=32)
def shot_marine_low(): shot_marine(); low(CITY,(330,-900),11.5,1,side=-9,lens=30,drop=.35)
# ---------------- Nagpur: Zero Mile Stone (hexagonal-base sandstone pillar, four stucco horses) + city
def horse(q,o,yaw,m):
    c,s=math.cos(yaw),math.sin(yaw); T=lambda x,y,z:(o[0]+x*c-y*s,o[1]+x*s+y*c,o[2]+z)
    def blob(pts,seg=10):
        for (a,ra),(b,rb) in zip(pts,pts[1:]): q.bar(T(*a),T(*b),ra,m,seg,rb); q.ball(T(*b),rb*1.0,m,sub=2)
    q.ball(T(-.72,0,1.45),.36,m,sub=3); blob([((-.72,0,1.45),.36),((0,0,1.42),.34),((.55,0,1.52),.37)]); blob([((.62,0,1.62),.30),((.98,0,2.12),.20),((1.12,0,2.42),.16),((1.38,0,2.26),.115),((1.62,0,2.02),.085)])
    for sy in(-.09,.09): q.bar(T(1.08,sy,2.52),T(1.06,sy*1.3,2.72),.05,m,6,.01)
    for x,sy,l in((.55,.17,1),(.55,-.17,0),(-.80,.18,0),(-.80,-.18,1)):
        if x>0 and l: blob([((x,sy,1.3),.17),((x+.42,sy,1.12),.085),((x+.40,sy,.72),.06),((x+.30,sy,.62),.075)])
        else: blob([((x,sy,1.3),.19),((x+(.03 if x>0 else -.14),sy,.78),.085),((x,sy,.12),.055),((x+.05,sy,.04),.085)])
    blob([((-1.02,0,1.6),.09),((-1.25,0,1.25),.11),((-1.28,0,.7),.05)]); 
    for k in range(7): t=k/6; q.ball(T(.55+.5*t,0,1.95+.62*t),.09,m,(1.,.5,1.3),2)
def zero_mile(o):
    sand=stone("sandstone",(.50,.36,.22),1.6,.45,1.1); pl=stone("stucco",(.72,.69,.62),2.,.35); base=stone("zbase",(.40,.30,.21),1.2,.4,.7); q=B(); o=Vector(o)
    hexa=lambda r,z0,z1,m,r2=None: q._m(bmesh.ops.create_cone(q.bm,segments=6,radius1=r,radius2=r2 or r,depth=z1-z0,cap_ends=True,matrix=Matrix.Translation(o+Vector((0,0,(z0+z1)/2))))["verts"],m)
    hexa(3.1,0,.35,base); hexa(2.6,.35,.7,base); hexa(2.1,.7,1.05,base); hexa(1.25,1.05,2.3,sand,1.18); hexa(1.38,2.3,2.5,sand); hexa(.62,2.5,6.3,sand,.50); hexa(.74,6.3,6.48,sand); hexa(.60,6.48,6.62,sand); hexa(.5,6.62,7.0,sand,.05)
    for k,(dx,dy) in enumerate(((3.9,1.5),(3.9,-1.5),(5.6,.9),(5.6,-.9))):
        p=o+Vector((dx,dy*1.5,0)); q.box(p+Vector((0,0,.3)),(3.0,1.0,.6),base); horse(q,p+Vector((0,0,.6)),.0,pl)
    q.done("zero_mile",smooth=True,bev=.02); rl=mat("rail",(.05,.05,.055),.5,.4); q=B(); R_=9.5
    for i in range(72):
        a=2*math.pi*i/72; b=2*math.pi*(i+1)/72; P=lambda t,z:o+Vector((R_*math.cos(t)+2,R_*.8*math.sin(t),z)); q.bar(P(a,.3),P(a,1.25),.018,rl,5); q.bar(P(a,1.2),P(b,1.2),.025,rl,5); q.bar(P(a,.45),P(b,.45),.02,rl,5); q.beam(P(a,.15),P(b,.15),.3,.35,base)
    q.done("railing"); g=mat("lawn",(.055,.11,.022),.95); n=NT(g); q=B(); q._m(bmesh.ops.create_cone(q.bm,segments=48,radius1=9.4,radius2=9.4,depth=.1,cap_ends=True,matrix=Matrix.Translation(o+Vector((2,0,.02)))@Matrix.Diagonal((1,.8,1,1)))["verts"],g); q.done("lawn")
def deekshabhoomi(o):
    w=stone("marble",(.80,.79,.76),.3,.12); d=mat("dk",(.05,.045,.04),.7); q=B(); o=Vector(o); R_=22
    q._m(bmesh.ops.create_uvsphere(q.bm,u_segments=96,v_segments=48,radius=R_,matrix=Matrix.Translation(o+Vector((0,0,9)))@Matrix.Diagonal((1,1,1.02,1)))["verts"],w); q.bar(o,o+Vector((0,0,9)),R_+2.5,w,96); q.bar(o+Vector((0,0,9)),o+Vector((0,0,10.2)),R_+3.4,w,96)
    for i in range(48): a=2*math.pi*i/48; q.bar(o+Vector((27*math.cos(a),27*math.sin(a),0)),o+Vector((27*math.cos(a),27*math.sin(a),6)),.45,w,10)
    q.bar(o+Vector((0,0,6)),o+Vector((0,0,6.9)),28.2,w,96); q.box(o+Vector((0,0,33.2)),(7,7,3.6),w)
    for i in range(5): q.bar(o+Vector((0,0,35+i*1.0)),o+Vector((0,0,35.5+i*1.0)),2.6-.42*i,w,32)
    for k in range(4):   # toran gateways
        a=k*math.pi/2; e=Vector((math.cos(a),math.sin(a),0)); t=Vector((-e.y,e.x,0)); p=o+e*37
        for s_ in(-3.2,3.2): q.box(p+t*s_+Vector((0,0,5)),(1.3,1.3,10),w)
        for z in(8.2,10.2,12.2): q.beam(p-t*6.2+Vector((0,0,z)),p+t*6.2+Vector((0,0,z)),.9,1.0,w)
    q.done("stupa",smooth=True)
NL=(21.14989,79.08061)
def shot_nagpur():
    global CITY; CITY=c=City("nagpur",*NL,1500,focus=(0,150),near=600,seed=3,tex=6144,notree=lambda x,y:np.hypot(x,y)<34,skip=lambda n,g:g.centroid.distance(Point(0,0))<22); zero_mile((0,0,.05)); pv=stone("paving",(.34,.27,.21),1.,.35); n=NT(pv); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeTexCoord").outputs["Object"]; br=n.add("ShaderNodeTexBrick",inp={"Vector":p,"Scale":1.6,"Mortar Size":.018,"Color1":(1,1,1,1),"Color2":(.74,.70,.68,1),"Mortar":(.4,.38,.36,1)}); src=b.inputs["Base Color"].links[0].from_socket; n.l(n.mix(1.,src,br.outputs[0],"MULTIPLY"),b.inputs["Base Color"])
    b_=B(); b_._m(bmesh.ops.create_cone(b_.bm,segments=96,radius1=30,radius2=30,depth=.1,cap_ends=True)["verts"],pv); b_.done("plaza",(2,0,-.01))
    gm=mat("blade",(.075,.15,.028),.7); g_=B()
    for _ in range(260):
        x,y=c.rng.uniform(-.5,.5,2); d=Vector((*c.rng.normal(0,.05,2),c.rng.uniform(.05,.13))); w=Vector((*c.rng.normal(0,1,2),0)).normalized()*.008; o=Vector((x,y,0)); g_._m([v for v in(g_.bm.verts.new(o-w),g_.bm.verts.new(o+w),g_.bm.verts.new(o+d))],gm); g_.bm.verts.ensure_lookup_table(); g_.bm.faces.new(g_.bm.verts[-3:])
    gt=g_.done("grass"); gt.data.materials.clear(); gt.data.materials.append(gm); T=[]
    for i in range(-10,11):
        for j in range(-8,9):
            if (i*.9/9.0)**2+(j*.9/7.1)**2<1: T.append((2+i*.9,j*.9,.10,c.rng.integers(4)*math.pi/2,1.))
    c.scatter("grassp",gt,T); sky(31,250,(.86,.82,.74),9000,sun_col=(1,.88,.70),sun_e=6.2,strength=.115); cam((17.5,-12.0,1.9),(1.2,0,5.4),24)
def shot_deeksha():
    global CITY; CITY=c=City("nagpur",21.1282,79.06695,1700,focus=(0,0),near=800,seed=3,skip=lambda n,g:"Deeksha" in n or g.centroid.distance(Point(0,0))<42,notree=lambda x,y:np.hypot(x,y)<48); deekshabhoomi((0,0,0)); sky(31,250,(.86,.82,.74),11000,sun_col=(1,.88,.70),sun_e=6.0,strength=.115); cam((-150,-215,95),(8,30,12),26)
# ---------------- New Delhi: India Gate, chhatri, Kartavya Path, Raisina Hill
def india_gate(o):
    s=stone("bharatpur",(.52,.385,.25),.7,.32,1.25); red=stone("redsand",(.36,.17,.10),.7,.3,1.0); q=B(); o=Vector(o); W_,D_=27.6,13.8; aw,ah=9.1,21.3   # passage runs along x; W along y
    P=lambda x,y,z:o+Vector((x,y,z)); pw=(W_-aw)/2
    q.box(P(0,0,.6),(D_+5,W_+6,1.2),red); q.box(P(0,0,1.6),(D_+2.4,W_+2.6,.9),red)
    for sg in(-1,1): q.box(P(0,sg*(aw/2+pw/2),(2+27.5)/2),(D_,pw,25.5),s)
    N=28; r=aw/2; zc=ah-r+2                                                   # true semicircular arch, voussoir slices
    for i in range(N):
        a0,a1=math.pi*i/N,math.pi*(i+1)/N; y0,y1=r*math.cos(a0),r*math.cos(a1); z0,z1=zc+r*math.sin(a0),zc+r*math.sin(a1)
        v=[q.bm.verts.new(P(x,y,z)) for x in(-D_/2,D_/2) for y,z in((y0,z0),(y1,z1),(y1,27.5),(y0,27.5))]
        for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): q.bm.faces.new([v[k] for k in f])
        q._m(v,s)
        for x in(-D_/2-.12,D_/2+.12): q.beam(P(x,y0*1.09,zc+(z0-zc)*1.09),P(x,y1*1.09,zc+(z1-zc)*1.09),.35,.9,s)
    for x in(-1,1):                                                           # side niches + inscriptions panels
        for sg in(-1,1): q.box(P(x*(D_/2+.05),sg*(aw/2+pw/2),14.5),(.35,pw*.62,.5),s); q.box(P(x*(D_/2+.02),sg*(aw/2+pw/2),20.8),(.3,pw*.78,.5),s)
    dk=mat("niche",(.10,.07,.05),.9)
    for sg in(-1,1):
        q.box(P(0,sg*(W_/2+.02),8.5),(4.2,.12,11.5),dk); q._m(bmesh.ops.create_cone(q.bm,segments=32,radius1=2.1,radius2=2.1,depth=.12,cap_ends=True,matrix=Matrix.Translation(P(0,sg*(W_/2+.02),14.25))@Matrix.Rotation(math.pi/2,4,"X"))["verts"],dk)
    for z,e,h in((27.7,1.9,.6),(28.4,2.9,.8),(29.2,2.0,.5)): q.box(P(0,0,z),(D_+e,W_+e,h),s)
    q.box(P(0,0,32),(D_-.6,W_-.6,5.2),s); q.box(P(0,0,34.9),(D_+1.1,W_+1.1,.7),s); q.box(P(0,0,36.4),(D_-2.2,W_-3.4,2.4),s); q.box(P(0,0,38.3),(D_-4,W_-8,1.5),s); q.box(P(0,0,39.7),(D_-5.6,W_-13,1.4),s); q.bar(P(0,0,40.3),P(0,0,41.6),3.4,s,32,3.9); q.bar(P(0,0,41.6),P(0,0,42.0),4.0,s,32)
    q.done("india_gate",bev=.05)
    for sx in(-1,1):
        cu=bpy.data.curves.new("txt","FONT"); cu.body="INDIA"; cu.size=3.6; cu.extrude=.12; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.materials.append(dk); t=link(bpy.data.objects.new("INDIA",cu)); t.matrix_world=Matrix.Translation(P(sx*(D_/2-.3+.06),0,32.1))@Matrix.Rotation(math.pi/2*sx,4,"Z")@Matrix.Rotation(math.pi/2,4,"X")
def chhatri(o):
    s=stone("chh",(.55,.42,.29),.7,.3,1.); gr=mat("granite",(.02,.02,.022),.3); q=B(); o=Vector(o); q.box(o+Vector((0,0,1.5)),(9,9,3),s)
    for x in(-3.2,3.2):
        for y in(-3.2,3.2): q.box(o+Vector((x,y,9)),(1.4,1.4,12),s)
    q.box(o+Vector((0,0,15.6)),(9.6,9.6,1.3),s); q.box(o+Vector((0,0,16.9)),(8,8,1.6),s); q.ball(o+Vector((0,0,17.5)),3.7,s,(1,1,1.05)); q.bar(o+Vector((0,0,21)),o+Vector((0,0,22.4)),.4,s,8,.05); q.bar(o+Vector((0,0,3)),o+Vector((0,0,9.6)),1.05,gr,12,.75); q.ball(o+Vector((0,0,10.6)),.75,gr,(1,1,1.3)); q.done("chhatri",bev=.04)
def dome(q,o,r,m,m2,drum):
    o=Vector(o); q.bar(o,o+Vector((0,0,drum)),r*1.02,m,48); q.bar(o+Vector((0,0,drum)),o+Vector((0,0,drum+.6)),r*1.14,m,48); q.ball(o+Vector((0,0,drum+.6)),r,m2,(1,1,1.02),4); q.bar(o+Vector((0,0,drum+r)),o+Vector((0,0,drum+r*1.35)),r*.08,m2,8,.05)
    for i in range(24): a=2*math.pi*i/24; q.bar(o+Vector((r*1.08*math.cos(a),r*1.08*math.sin(a),0)),o+Vector((r*1.08*math.cos(a),r*1.08*math.sin(a),drum)),r*.05,m,8)
def raisina(c):
    cr=stone("dholpur",(.60,.47,.32),.4,.25,1.6); rd=stone("rds",(.38,.17,.10),.4,.3,1.6); cop=mat("copper",(.10,.115,.11),.55,.5); q=B(); X=lambda lo,la:Vector((*[float(v) for v in c.xy(lo,la)],0))
    p=X(77.1996,28.61436); zt=0
    q.box(p+Vector((-30,0,5)),(120,195,10),rd); q.box(p+Vector((-30,0,15)),(116,190,12),cr); q.box(p+Vector((-30,0,21.6)),(120,195,1.3),rd)
    for i in range(20): q.bar(p+Vector((36,(i-9.5)*5.4,10)),p+Vector((36,(i-9.5)*5.4,21)),1.05,cr,14)
    q.box(p+Vector((33,0,22)),(10,108,1.6),cr); dome(q,p+Vector((-18,0,22)),12.5,cr,cop,15)
    for lo,la in((77.2071,28.6150),(77.2070,28.6130)):
        o=X(lo,la)+Vector((0,0,20)); q.box(o+Vector((0,0,4)),(22,22,16),cr); dome(q,o+Vector((0,0,12)),7.2,cr,cr,9)
    q.done("raisina",smooth=True)
def shot_delhi():
    global CITY; CITY=c=City("delhi",28.6135,77.2155,2300,focus=(1300,-60),near=700,seed=8,tex=6144,skip=lambda n,g:"Gate" in n or g.centroid.distance(Point(1366,-62))<40 or g.centroid.distance(Point(-1555,95))<60,notree=lambda x,y:(np.abs(y-20)<52)&(np.abs(x)<1500)|(np.hypot(x-1366,y+62)<120))
    x,y=[float(v) for v in c.xy(77.22949,28.61293)]; print("GATE",x,y); india_gate((x,y,0)); chhatri((x+158,y,0)); raisina(c)
    lf=mat("jamun",(.035,.068,.016),.8); tr=mat("bark2",(.09,.065,.045),.9); T=[]
    for i in range(150):
        for off in(-88,-74,-60,60,74,88): xx=x-150-i*11; T.append((xx+c.rng.uniform(-1.5,1.5),y+(20-y)*min(1,i/25)*0+off+c.rng.uniform(-1.5,1.5),0,c.rng.uniform(0,6.3),c.rng.uniform(.9,1.3)))
    c.scatter("avenue",c.tree_mesh(9,lf,tr,9),T); sky(24,215,(.86,.79,.68),6500,sun_col=(1,.84,.62),sun_e=6.4,strength=.11,dust=3.); cam((x+118,y-52,58),(x-60,y+6,17),25)
# ---------------- Ahmedabad: Sabarmati Riverfront + Atal Bridge
def shot_riverfront():
    global CITY; CITY=c=City("ahmedabad",23.0215,72.5750,1900,focus=(0,-300),near=900,seed=6); x0,y=[float(v) for v in c.xy(72.57405,23.0164)]; x1=float(c.xy(72.57707,23.0164)[0]); wt=mat("atal_w",(.8,.8,.8),.4); q=B(); L=x1-x0; cols=[mat("kite%d"%i,k,.5) for i,k in enumerate(((.70,.05,.03),(.80,.35,.02),(.75,.60,.05),(.05,.30,.55),(.45,.05,.30),(.05,.40,.25)))]
    n=60; w=lambda t:7+7*math.sin(math.pi*t)**2; hh=lambda t:3.5+9*math.sin(math.pi*t)**.8 if 0<t<1 else 3.5
    q.box((x0+L/2,y,8),(L,11,.8),wt)
    for i in range(n+1):
        t=i/n; xx=x0+L*t; tw=.55*math.sin(t*math.pi*3); pts=[Vector((xx,y+w(t)*math.cos(a+tw*.4),8+hh(t)*max(0,math.sin(a))*(1+.18*math.sin(t*9)))) for a in np.linspace(0,math.pi,9)]
        for a,b in zip(pts,pts[1:]): q.bar(a,b,.16,wt,6)
        if i:
            for k,(a,b,d,e) in enumerate(zip(pp,pp[1:],pts,pts[1:])):
                q.bar(a,d,.11,wt,5); q.bar(a,e,.08,wt,5)
                if (k+i//3)%3!=0 and k in(1,2,5,6,3): v=[q.bm.verts.new(p) for p in(a,b,e,d)]; q.bm.faces.new(v); q._m(v,cols[(k+i//4)%6])
        pp=pts
    for t in(.02,.25,.5,.75,.98): q.bar((x0+L*t,y,-3),(x0+L*t,y,8),1.5,wt,14)
    q.done("atal_bridge"); sky(27,235,(.86,.80,.70),11000,sun_col=(1,.86,.66),sun_e=6.2,strength=.11); cam((-120,-1080,95),(35,-420,2),25)
