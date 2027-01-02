"""Indian road traffic (carried over from this repo's space-station-india film). +X forward, wheels on z=0."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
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
    def l(s,a,b): s.t.links.new(a,b)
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
def link(o):
    bpy.context.scene.collection.objects.link(o); return o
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
def sup(t,n): c,s=math.cos(t),math.sin(t); return math.copysign(abs(c)**(2/n),c),math.copysign(abs(s)**(2/n),s)
def loft(q,rings,mf,cap=True):
    """rings: list of point lists; mf(ring index, point index) -> material"""
    vs=[[q.bm.verts.new(p) for p in r] for r in rings]; N=len(vs[0])
    def f(v,m):
        if m not in q.ms: q.ms.append(m)
        q.bm.faces.new(v).material_index=q.ms.index(m)
    for i in range(len(vs)-1):
        for k in range(N): f([vs[i][k],vs[i][(k+1)%N],vs[i+1][(k+1)%N],vs[i+1][k]],mf(i,k))
    if cap: f(vs[0],mf(0,0)); f(vs[-1],mf(len(vs)-2,0))
def xring(x,z0,z1,w,n=5,N=28): return [(x,w*sup(2*math.pi*k/N,n)[0],(z0+z1)/2+(z1-z0)/2*sup(2*math.pi*k/N,n)[1]) for k in range(N)]
def zring(z,x0,x1,w,n=5,N=28): return [((x0+x1)/2+(x1-x0)/2*sup(2*math.pi*k/N,n)[0],w*sup(2*math.pi*k/N,n)[1],z) for k in range(N)]
def mats():
    M=dict(gl=mat("v_glass",(.012,.016,.020),.05),ty=mat("v_tyre",(.012,.012,.012),.85),hub=mat("v_hub",(.45,.46,.48),.35,.8),bl=mat("v_black",(.018,.018,.02),.55),lamp=mat("v_lamp",(.85,.85,.80),.1),tail=mat("v_tail",(.45,.01,.008),.2),pl=mat("v_plate",(.80,.80,.78),.5),ply=mat("v_platey",(.75,.50,.03),.5),ch=mat("v_chrome",(.6,.6,.62),.2,.9),sk=mat("v_skin",(.24,.13,.075),.6))
    return M
def rand(name,cols,rough=.28,k=1.,coat=.6):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=mat(name,(1,1,1),rough); n=NT(m); b=n.n["Principled BSDF"]; r=n.m("FRACT",n.m("MULTIPLY",n.add("ShaderNodeObjectInfo").outputs["Random"],k)); c=n.add("ShaderNodeValToRGB",inp={0:r}); e=c.color_ramp; e.interpolation="CONSTANT"; e.elements[0].color=(*cols[0][1],1); e.elements[1].position=cols[1][0]; e.elements[1].color=(*cols[1][1],1)
    for p,q in cols[2:]: x=e.elements.new(p); x.color=(*q,1)
    n.l(c.outputs[0],b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value=coat; return m
PAINT=[(0,(.72,.72,.70)),(.40,(.42,.43,.45)),(.60,(.10,.105,.115)),(.72,(.34,.018,.015)),(.81,(.02,.055,.20)),(.90,(.20,.13,.08)),(.95,(.55,.30,.02))]
CLOTH=[(0,(.55,.55,.53)),(.25,(.05,.12,.30)),(.42,(.32,.05,.04)),(.55,(.10,.10,.11)),(.70,(.42,.30,.14)),(.82,(.05,.22,.12)),(.92,(.55,.22,.04))]
def wheel(q,M,x,y,r,w,hub=.6): 
    sg=1 if y>0 else -1; q.bar((x,y-sg*w,r),(x,y,r),r,M["ty"],20); q.bar((x,y-sg*.02,r),(x,y+sg*.012,r),r*hub,M["hub"],12)
def car(name,L,W,H,belt,bon,x0b,x1b,x0t,x1t,boot,gc=.20,r=.31,taxi=False):
    M=mats(); P=mat("tx_black",(.012,.012,.013),.25) if taxi else rand("v_paint",PAINT); RF=mat("tx_yellow",(.72,.43,.015),.35) if taxi else P; q=B(); h=W/2; F=L/2
    S=[(-F,gc+.18,belt-.22,h*.78),(-F+.07,gc+.04,belt-.10 if boot else belt-.04,h*.92),(-F+.35,gc,belt+(.0 if boot else .02),h*.985),(-F*.45,gc,belt,h),(F*.25,gc,belt,h),(x1b+.05,gc,belt-.02,h*.995),(F*.72,gc,bon+.05,h*.975),(F-.25,gc,bon-.03,h*.93),(F-.06,gc+.05,bon-.16,h*.84),(F,gc+.16,bon-.28,h*.72)]
    loft(q,[xring(*s,n=4.5) for s in S],lambda i,k:P)
    g=[(belt-.04,x0b,x1b,h*.93),(belt+(H-belt)*.55,x0b+(x0t-x0b)*.5,x1b+(x1t-x1b)*.5,h*.83),(H-.075,x0t,x1t,h*.73)]; loft(q,[zring(*z,n=6) for z in g],lambda i,k:M["gl"],False); loft(q,[zring(H-.08,x0t-.03,x1t+.03,h*.745,6),zring(H-.02,x0t+.05,x1t-.05,h*.70,6),zring(H,x0t+.25,x1t-.25,h*.55,6)],lambda i,k:RF); taxi and q.box((-.35,0,H+.06),(.16,.42,.12),M["lamp"])
    for s in(-1,1):
        for a,b in((x0b+.03,x0t),(x1b-.03,x1t),((x0b+x1b)/2-.12,(x0t+x1t)/2)): q.bar((a,s*h*.925,belt-.03),(b,s*h*.735,H-.07),.036,P,6)
        q.ball((x1b-.42,s*(h+.06),belt+.07),.085,P,(.7,1,.75),2); q.box((F-.17,s*h*.62,bon-.15),(.22,.30,.13),M["lamp"]); q.box((-F+.09,s*h*.72,belt-.20),(.12,.20,.20),M["tail"]); q.box((0,s*h*.985,gc+.05),(L*.52,.05,.09),M["bl"])
        for x in(F*.64,-F*.62): q.bar((x,s*(h*.72),r),(x,s*(h*1.004),r),r+.065,M["bl"],22); wheel(q,M,x,s*(h+.008),r,.19)
    q.box((F-.035,0,bon-.22),(.07,h*.85,.13),M["bl"]); q.box((F-.02,0,gc+.16),(.08,h*1.3,.12),M["bl"]); q.box((F+.012,0,gc+.17),(.02,.50,.11),M["pl"]); q.box((-F-.004,0,belt-.36),(.02,.50,.11),M["pl"]); return q.done(name,smooth=True)
def person(q,M,sh,tr,o,sit=True,helmet=None,arm=(.45,.30)):
    x,y,z=o; q.bar((x,y,z),(x+.04,y,z+.48),.14,sh,8,.18); q.ball((x+.04,y,z+.50),.175,sh,(.7,1.05,.5),2); q.ball((x+.07,y,z+.74),.105,M["sk"],(1,.9,1.15),2); q.ball((x+.05,y,z+.77),.135 if helmet else .11,helmet or M["bl"],(1.05,.95,1),2)
    for s in(-1,1): q.bar((x,y+s*.09,z+.02),(x+.42,y+s*.13,z+.03),.08,tr,7); q.bar((x+.42,y+s*.13,z+.03),(x+.36,y+s*.13,z-.38),.06,tr,7); q.box((x+.42,y+s*.13,z-.42),(.24,.09,.07),M["bl"]); q.bar((x+.05,y+s*.19,z+.45),(x+arm[0]*.55,y+s*.25,z+.24),.05,sh,6); q.bar((x+arm[0]*.55,y+s*.25,z+.24),(x+arm[0],y+s*.23,z+arm[1]),.038,M["sk"],6)
def auto(city):
    M=mats(); by=city in("mumbai","pune","nagpur"); lo=mat("a_lo",(.018,.018,.018) if by else (.012,.15,.05),.35); ye=mat("a_ye",(.72,.40,.015),.5); q=B(); sh=mat("a_khaki",(.36,.27,.14),.8)
    loft(q,[xring(*s,n=4) for s in((-1.30,.42,1.02,.52),(-1.22,.32,1.08,.62),(-.55,.28,1.02,.65),(-.50,.28,.55,.65),(.45,.28,.52,.62),(.50,.28,.90,.58),(.95,.30,.98,.46),(1.22,.40,.92,.30),(1.30,.55,.80,.18))],lambda i,k:lo)
    loft(q,[zring(1.52,-1.24,.80,.63,5),zring(1.66,-1.20,.72,.62,5),zring(1.74,-1.0,.5,.48,5)],lambda i,k:ye); loft(q,[xring(-1.27,1.0,1.6,.60,6),xring(-1.12,1.0,1.62,.63,6)],lambda i,k:ye)
    q.box((-1.29,0,1.35),(.03,.70,.24),M["gl"]); q.box((.76,0,1.22),(.03,1.02,.56),M["gl"])
    for s in(-1,1): q.bar((.92,s*.50,.90),(.70,s*.58,1.56),.025,lo,6); q.bar((-.30,s*.62,.95),(-.30,s*.62,1.56),.022,lo,6); q.box((-.85,s*.64,1.26),(.75,.02,.56),ye); wheel(q,M,-.85,s*.62,.23,.12,.5); q.box((-1.31,s*.45,.72),(.03,.12,.10),M["tail"]); q.bar((.72,s*.60,1.10),(.80,s*.74,1.14),.012,M["ch"],5); q.ball((.80,s*.76,1.17),.055,M["bl"],(.4,1,1),1)
    q.box((-.62,0,.78),(.50,1.05,.14),M["bl"]); q.box((.06,0,.76),(.36,.55,.12),M["bl"]); wheel(q,M,1.02,.06,.23,.12,.5); q.ball((1.20,0,.90),.09,M["lamp"],(.6,1,1),2); q.box((1.315,0,.62),(.02,.30,.10),M["ply"]); q.box((-1.315,0,.55),(.02,.30,.10),M["ply"]); person(q,M,sh,sh,(.06,0,.80),arm=(.48,.28)); person(q,M,rand("v_cloth",CLOTH,.8,7.3,0),M["bl"],(-.70,.22,.84),arm=(.3,.1)); return q.done("auto",smooth=True)
def bike(name,two):
    M=mats(); P=rand("v_bpaint",[(0,(.30,.012,.01)),(.35,(.02,.02,.022)),(.65,(.02,.06,.28)),(.85,(.4,.4,.42))],.25,3.1); C=rand("v_cloth",CLOTH,.8,7.3,0); D=rand("v_cloth2",CLOTH,.8,17.7,0); q=B()
    for x in(.66,-.62): q.bar((x,-.045,.30),(x,.045,.30),.30,M["ty"],22); q.bar((x,-.05,.30),(x,.05,.30),.19,M["hub"],14)
    q.bar((.66,.0,.30),(.42,0,.98),.045,M["ch"],8); q.ball((.12,0,.80),.20,P,(1.5,.75,.85),2); q.box((-.42,0,.80),(.80,.24,.10),M["bl"]); q.ball((-.55,0,.68),.15,P,(2,.75,.8),2); q.ball((.05,0,.45),.19,M["bl"],(1.2,.8,1),2); q.bar((-.1,-.14,.30),(-.85,-.16,.36),.045,M["ch"],8); q.ball((.52,0,.92),.10,M["lamp"],(.7,1,1),2); q.bar((.40,-.36,1.02),(.40,.36,1.02),.016,M["bl"],6); q.box((-.95,0,.72),(.05,.14,.07),M["tail"]); q.box((-1.0,0,.55),(.02,.22,.14),M["pl"]); q.box((-.75,0,.62),(.42,.13,.03),M["bl"])
    person(q,M,C,M["bl"],(-.16,0,.86),helmet=rand("v_helm",[(0,(.02,.02,.022)),(.45,(.35,.02,.015)),(.7,(.45,.45,.45))],.2,5.7),arm=(.55,.18))
    if two: person(q,M,D,mat("v_jean",(.03,.05,.12),.8),(-.56,0,.90),arm=(.28,.16))
    return q.done(name,smooth=True)
def bus(city):
    M=mats(); body=mat("b_body",dict(mumbai=(.46,.012,.012),delhi=(.02,.17,.05),ahmedabad=(.55,.11,.015),pune=(.40,.025,.02)).get(city,(.55,.12,.015)),.3); cr=mat("b_cream",(.70,.64,.50),.4); q=B(); L,h=5.4,1.25
    loft(q,[xring(x,.38+dz,3.0-dz,h*k,9) for x,k,dz in((-L,.92,.12),(-L+.12,1,0),(L-.18,1,0),(L,.93,.10))],lambda i,k:body)
    for s in(-1,1):
        q.box((-.15,s*h*1.001,2.02),(9.6,.02,.86),M["gl"]); q.box((0,s*h*1.004,1.42),(10.4,.02,.16),cr)
        for i in range(9): q.box((-4.7+i*1.16,s*h*1.006,2.02),(.09,.03,.90),body)
        for x in(3.25,-2.9): q.bar((x,s*h*.8,.5),(x,s*h*1.008,.5),.60,M["bl"],24); wheel(q,M,x,s*(h+.03),.49,.28,.55)
        q.box((L-.02,s*.88,.85),(.06,.30,.20),M["lamp"]); q.box((-L+.0,s*.98,1.1),(.05,.16,.42),M["tail"]); q.bar((L-.1,s*1.2,2.5),(L+.25,s*1.45,2.3),.02,M["bl"],5); q.box((L+.26,s*1.46,2.1),(.06,.20,.36),M["bl"])
    q.box((L+.004,0,1.92),(.03,2.15,1.10),M["gl"]); q.box((L+.012,0,2.70),(.03,1.7,.26),mat("b_dest",(.80,.38,.02),.4)); q.box((L+.01,0,.58),(.06,2.2,.22),M["bl"]); q.box((-L-.004,0,2.1),(.03,1.9,.75),M["gl"]); q.box((L+.03,0,.62),(.02,.5,.12),M["ply"]); q.box((.8,0,3.06),(2.2,1.5,.16),cr); return q.done("bus",smooth=True)
def truck():
    M=mats(); cab=rand("t_cab",[(0,(.60,.19,.015)),(.5,(.55,.36,.03)),(.8,(.02,.10,.32))],.4,2.3); bed=rand("t_bed",[(0,(.30,.075,.02)),(.5,(.05,.12,.24)),(.8,(.25,.17,.06))],.7,4.1); q=B(); tarp=mat("t_tarp",(.22,.20,.13),.9)
    loft(q,[xring(x,.62,z,w,7) for x,z,w in((1.85,2.75,1.16),(1.95,2.85,1.2),(3.65,2.78,1.2),(3.95,2.45,1.17),(4.02,1.75,1.14))],lambda i,k:cab); q.box((3.93,0,2.12),(.13,1.95,.62),M["gl"]); q.box((3.72,0,2.98),(.30,2.2,.34),mat("t_deco",(.62,.42,.03),.4)); q.box((4.03,0,1.25),(.04,1.7,.55),M["bl"]); q.box((4.12,0,.72),(.16,2.35,.28),mat("t_bump",(.68,.55,.05),.5)); q.box((4.21,0,.72),(.02,.55,.13),M["ply"])
    q.box((-1.05,0,.92),(5.7,.9,.22),M["bl"]); q.box((-1.10,0,1.10),(5.6,2.4,.12),bed)
    for s in(-1,1):
        q.box((-1.1,s*1.19,1.75),(5.6,.06,1.25),bed); q.box((2.85,s*1.205,2.15),(1.0,.02,.56),M["gl"]); q.box((4.03,s*.92,1.15),(.05,.26,.24),M["lamp"]); q.box((-3.93,s*.95,.95),(.04,.28,.14),M["tail"]); q.bar((3.7,s*1.2,2.3),(4.05,s*1.5,2.35),.018,M["bl"],5); q.box((4.06,s*1.5,2.15),(.05,.2,.38),M["bl"])
        for i in range(7): q.box((-3.85+i*.91,s*1.235,1.75),(.09,.05,1.27),mat("t_deco",(.62,.42,.03),.4))
        for x in(3.05,-1.95,-3.05): wheel(q,M,x,s*1.17,.50,.30 if x>0 else .55,.5)
    for x in(-3.9,1.7): q.box((x,0,1.75),(.06,2.4,1.25),bed)
    loft(q,[xring(x,1.4,z,1.12,4) for x,z in((-3.8,2.3),(-3.4,2.75),(-1.2,2.95),(1.2,2.7),(1.62,2.2))],lambda i,k:tarp); return q.done("truck",smooth=True)
def make(city):
    return dict(car=car("car",3.75,1.68,1.52,.94,.90,-1.72,1.12,-1.45,.42,False),car2=car("car2",4.35,1.72,1.47,.94,.88,-1.50,1.02,-.92,.32,True),car3=car("car3",4.30,1.80,1.70,1.06,1.04,-2.0,1.10,-1.72,.55,False,.26,.35),auto=car("auto",3.75,1.62,1.50,.94,.90,-1.72,1.12,-1.45,.42,False,taxi=True) if city=="mumbai" else auto(city),bike=bike("bike",False),bike2=bike("bike2",True),bus=bus(city),truck=truck())
