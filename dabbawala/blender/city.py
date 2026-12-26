"""Mumbai as cream paint on the red enamel lid of a giant dabba"""
from kit import *
def ll(lo,la,z=0):return((lo-72.85)*94.5,(la-19.08)*100,z)
COAST=[(72.808,18.893),(72.817,18.915),(72.814,18.924),(72.8215,18.932),(72.8225,18.945),(72.812,18.955),(72.795,18.943),(72.799,18.965),(72.809,18.982),(72.811,19.012),(72.817,19.027),(72.834,19.03),(72.838,19.043),(72.818,19.043),(72.822,19.075),(72.824,19.10),(72.807,19.135),(72.788,19.15),(72.797,19.19),(72.778,19.235),(72.79,19.285),(72.86,19.30),(72.93,19.27),(72.975,19.20),(72.965,19.14),(72.945,19.06),(72.955,19.02),(72.93,18.995),(72.90,19.012),(72.872,19.01),(72.858,18.985),(72.848,18.955),(72.843,18.93),(72.833,18.912)]
ST=[(72.844,19.099),(72.841,19.081),(72.840,19.055),(72.8465,19.041),(72.843,19.019),(72.831,18.996),(72.8205,18.969),(72.8255,18.948),(72.8275,18.9345)]
def smooth(p,n=2):
    for _ in range(n):
        q=[]
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)];q+=[tuple(.75*x+.25*y for x,y in zip(a,b)),tuple(.25*x+.75*y for x,y in zip(a,b))]
        p=q
    return p
def inside(x,y,P):
    r=False
    for i in range(len(P)):
        a,b=P[i-1],P[i]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:r=not r
    return r
def dseg(p,a,b):
    a,b,p=Vector(a[:2]),Vector(b[:2]),Vector(p[:2]);d=b-a;k=max(0,min(1,(p-a).dot(d)/max(d.dot(d),1e-9)));return (p-a-d*k).length
def along(P,u):
    L=[(Vector(b)-Vector(a)).length for a,b in zip(P,P[1:])];d=u*sum(L)
    for a,b,l in zip(P,P[1:],L):
        if d<=l:return tuple(Vector(a).lerp(Vector(b),d/l))
        d-=l
    return tuple(P[-1])
def curve(P,r,m,res=2):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(P)-1)
    for q,p in zip(s.points,P):q.co=(*p,1)
    c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True;c.materials.append(m);c.bevel_factor_mapping_end='SPLINE';return link('curve',c)
RAIL=[ll(*p,.42) for p in ST];END=RAIL[-1];TOW=ll(72.8205,18.9215);K=66.
def openchain(P):
    q=smooth(P,2);return [P[0]]+[x for x in q if True][1:-7]+[P[-1]]
def build_city(night=False,logo=False):
    r=random.Random(8);P=smooth([ll(*p)[:2] for p in COAST],2)
    land=mat('land',(.78,.70,.56),.55);cr=[mat('b0',(.86,.79,.66),.5),mat('b1',(.75,.66,.52),.5),mat('b2',(.90,.86,.78),.45)]
    if night:cr=[mat('b0',(.30,.25,.22),.4),mat('b1',(.22,.18,.18),.4),mat('b2',(.4,.33,.27),.4)]
    lit=mat('lit',(1,.55,.18),.5,emit=2.2)
    g=B();n=len(P);g.v=[(x,y,0) for x,y in P]+[(x,y,.22) for x,y in P];g.add([tuple(range(n,2*n))],0,land,False);g.add([(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],0,land,False);g.obj()
    b=B();c=0;gr=mat('park',(.12,.27,.10) if not night else (.03,.07,.04),.8);tr=B()
    while c<(2600):
        x,y=r.uniform(-8,12.5),r.uniform(-19,22)
        if not inside(x,y,P):continue
        w=r.uniform(.2,.46);d=r.uniform(.2,.46)
        if not all(inside(x+i*w*.6,y+j*d*.6,P) for i in(-1,1) for j in(-1,1)):continue
        if min(dseg((x,y),a,q) for a,q in zip(RAIL,RAIL[1:]))<.42 or math.hypot(x-TOW[0],y-TOW[1])<1.15 or (x>TOW[0]-.2 and x<END[0]+1.0 and y<END[1]+.5 and y>TOW[1]-1.2):continue
        c+=1
        if math.hypot((x-5.3)/3.6,(y-13.5)/5)<1:
            tr.lathe([(.02,.2),(w*.7,.3),(w*.75,.5),(w*.4,.72),(.02,.78)],gr,7,(x,y,0));continue
        so=max(0,min(1,(-y-1)/14));h=r.uniform(.12,.5)+so*r.random()**3*1.7
        b.box((x,y,.22+h/2),(w,d,h),r.choice(cr))
        if night and r.random()<.75:
            for q in range(r.randint(1,3)):
                zz=.22+h*r.uniform(.25,.92);b.box((x,y,zz),(w*1.02,d*r.uniform(.2,.7),.03),lit)
    b.obj()
    if tr.v:tr.obj()
    # tracks + stations
    t=B();dk=mat('rail',(.10,.09,.09) ,.4,.4);RS=openchain(RAIL)
    for a,q in zip(RS,RS[1:]):t.tube((a[0],a[1],.24),(q[0],q[1],.24),.10,dk,6)
    for p in RAIL:t.lathe([(.27,.22),(.27,.34),(.2,.37)],steel(),20,(p[0],p[1],0))
    t.obj()
    link('giant',dabba_mesh(None,True,parts=False) if False else giant_mesh(logo),(2,1,-1.0275*K),sc=K).color=(.62,.004,.012,1)
    return P,RS
def giant_mesh(logo):
    b=B();me=dabba_mesh(None,False);lab=mat('label',(.62,.004,.012),.25,coat=1)
    src=me;n=0;b.v=[tuple(v.co) for v in src.vertices];b.ms=list(src.materials)
    for p in src.polygons:b.f.append(tuple(p.vertices));b.mi.append(p.material_index);b.sm.append(p.use_smooth)
    b.lathe([(.375,1.0275),(.0001,1.0275)],mat('enamel',(.62,.004,.012),.22,coat=1),seg=96,cap=False)
    if logo:
        def patch(r,a,z0,z1,m,N=24):
            for i in range(N):
                n=len(b.v);p=[-math.pi/2+a*(2*q/N-1) for q in(i,i+1)]
                b.v+=[(r*math.cos(p[0]),r*math.sin(p[0]),z0),(r*math.cos(p[1]),r*math.sin(p[1]),z0),(r*math.cos(p[1]),r*math.sin(p[1]),z1),(r*math.cos(p[0]),r*math.sin(p[0]),z1)]
                b.add([(0,1,2,3)],n,m,True);b.uv[len(b.f)-1]=((i/N,0),((i+1)/N,0),((i+1)/N,1),(i/N,1))
        patch(.4905,1.02,.475,.795,lab);patch(.493,1.02,.51,.76,imgmat('logo',ART+'logo_band.png',.3,emit=.6))
    return b.mesh('giant')
