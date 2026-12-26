from kit import *
def handcart(parent,loc=(0,0,0),sc=1):
    r=empty(loc,parent);r.scale=(sc,)*3;wd=mat('cartw',(.40,.20,.08),.6,noise=5);ir=mat('iron',(.03,.03,.035),.4,.5);b=B()
    for y in range(5):b.box((0,-.72+y*.36,1.02),(3.6,.32,.09),wd,.01)
    for y in(-.62,.62):b.box((-.4,y,.90),(5.0,.12,.14),wd,.01)
    for x in(-1.4,0,1.4):b.box((x,0,.9),(.14,1.7,.1),wd)
    b.tube((-2.85,-.75,.90),(-2.85,.75,.90),.06,wd);b.tube((.2,-1.02,.66),(.2,1.02,.66),.05,ir);b.obj(parent=r)
    w=B().torus((0,0,0),.6,.06,ir).lathe([(.13,-.09),(.13,.09)],wd,14,ax='y')
    for i in range(10):a=TAU*i/10;w.tube((0,0,0),(.58*math.cos(a),0,.58*math.sin(a)),.035,wd,6)
    w=w.mesh();return r,[link('w',w,(.2,y,.66),parent=r) for y in(-.98,.98)]
def build():
    """the world turns, the dabba and its code stay"""
    F=Film(6);world(STUDIO,.75,rot=.4);sun((.6,.3,.2),2.4,(1,.9,.76),.04);r=random.Random(9)
    B().box((0,0,-1.2),(200,200,.1),mat('floor1',(.006,.075,.085),.3,coat=.3,noise=6)).obj()
    T=empty();RR=5.4;b=B();b.lathe([(8.7,-1.0),(8.8,-.9),(8.8,-.25),(8.7,-.12)],mat('tt',(.62,.004,.012),.25,coat=1),96);b.lathe([(8.86,-.62),(8.86,-.5)],steel(),96)
    cols=[mat('sec0',(.72,.60,.42),.7,noise=3),mat('sec1',(.56,.54,.50),.7,noise=3),mat('sec2',(.30,.27,.25),.9,noise=8),mat('sec3',(.12,.12,.13),.7,noise=3)]
    for q in range(4):
        n=len(b.v);N=18;b.v+=[(0,0,0)]+[(8.5*math.cos(a),8.5*math.sin(a),0) for a in [(-.75+q*.5)*math.pi+i/N*math.pi/2 for i in range(N+1)]]
        b.v+=[(x,y,-.12) for x,y,_ in b.v[n+1:]];b.add([tuple(range(0,N+2))],n,cols[q],False);b.add([(1+i,1+N+1+i,2+N+1+i,2+i) for i in range(N)],n,cols[q],False)
    b.obj(parent=T)
    S=[empty(parent=T) for _ in range(4)]
    for q in range(4):S[q].rotation_euler=(0,0,q*math.pi/2)   # sector q faces camera (-y) when T turns -q*90
    Y=-RR
    cy,_=cycle(S[0],(1.35*1.35,Y,0));cy.scale=(1.35,)*3;h0=1.53*1.35
    # platform crate
    wd=mat('crate',(.42,.22,.09),.6,noise=5);c=B();c.box((0,Y,.35),(5.6,1.9,.7),mat('plt',(.75,.70,.62),.7,noise=3),.05);c.box((0,Y-.86,.71),(5.6,.18,.02),mat('yel',(.85,.5,.02),.5));c.box((0,Y,.76),(4.2,1.2,.08),wd)
    for y in(-.6,.6):c.box((0,Y+y,.9),(4.2,.07,.24),wd)
    for x in(-2.1,2.1):c.box((x,Y,.9),(.07,1.2,.24),wd)
    c.obj(parent=S[1]);h1=.80
    for x in(-1.55,1.55):dabba((x,Y,h1),False,r,S[1],.92)
    # train doorway / flat floor
    cr=mat('cream',(.88,.70,.34),.32,coat=.7);mr=mat('maroon',(.24,.02,.018),.28,coat=.9);dk=mat('under',(.03,.03,.035),.5);c=B()
    c.box((0,Y+.2,.95),(6.4,2.6,.22),dk);c.box((0,Y+.2,1.1),(6.4,2.6,.1),mat('tfloor',(.30,.21,.14),.55,noise=4))
    c.box((0,Y+1.55,2.6),(6.4,.14,3.1),cr);c.box((0,Y+1.47,1.75),(6.4,.04,.9),mr)
    for x in(-2.1,0,2.1):c.box((x,Y+1.46,3.1),(1.3,.06,.95),mat('win',(.05,.08,.10),.1,coat=1))
    for x in(-2.2,2.2):c.tube((x,Y-.7,1.1),(x,Y-.7,3.6),.05,steel())
    for y in(-1.1,1.1):c.box((0,Y+.2+y*.8,.02),(7,.12,.12),steel())
    for x in(-2.0,-.9,.9,2.0):
        for y in(-.88,.88):c.lathe([(.48,-.09),(.48,.09)],steel(),30,(x,Y+.2+y,.5),ax='y')
    c.box((0,Y+1.63,1.75),(6.4,.04,.9),mr)
    for x in(-2.1,0,2.1):c.box((x,Y+1.64,3.1),(1.3,.06,.95),M['win'])
    c.obj(parent=S[2]);h2=1.15
    for x in(-1.5,1.5):dabba((x,Y,h2),False,r,S[2],.92)
    hc,_=handcart(S[3],(.0,Y,0),1.15);h3=1.07*1.15
    for x in(-1.4,1.4):dabba((x,Y,h3),False,r,S[3],.92)
    hs=[h0,h1,h2,h3];stp=[(1.05,1.75),(2.5,3.2),(3.95,4.65)]
    def ang(t):return -math.pi/2*sum(seg(t,a,b) for a,b in stp)
    F.move(T,lambda t:((0,0,0),(0,0,ang(t)),None))
    d=dabba((0,0,0),True,rz=0)
    def fn(t):
        z=hs[0]
        for i,(a,b) in enumerate(stp):
            k=max(0,min(1,(t-a+.2)/(b-a+.4)));k=k*k*(3-2*k);z=lerp(z,hs[i+1],k)+1.5*4*k*(1-k)
        return (0,Y,z+.02),(0,0,0),1.12
    F.move(d,fn)
    def cam(t):
        a=lerp(-.16,.16,sm(t/6));h=lerp(10.2,9.2,t/6);return (math.sin(a)*8.5,Y-8.2,h),(0,Y+.35,1.5)
    F.cam(cam,38);return F
