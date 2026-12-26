from kit import *
from s7b import handcart
def build():
    F=Film(8);world(SKY,.75,rot=2.0);sun((.75,.2,-.35),3.0,(1,.88,.72),.03);r=random.Random(14)
    fh=2.5;N=14;W=8.6;b=B();wh=mat('slab',(.90,.86,.78),.5);bk=[mat('w0',(.80,.62,.42),.7),mat('w1',(.38,.55,.55),.7),mat('w2',(.76,.44,.34),.7),mat('w3',(.80,.74,.62),.7)]
    wd=mat('desk',(.40,.21,.10),.4,noise=4);dk=mat('dk',(.03,.03,.035),.35,coat=.4);gl=mat('winl',(.55,.80,.95),.1,emit=1.1);fl=mat('fl',(.46,.33,.22),.4,noise=3);sh=mat('shaft',(.10,.13,.14),.5);lt=mat('lamp',(1,.86,.62),emit=9);lf=mat('leaf',(.05,.24,.06),.6);pt=mat('pot',(.85,.82,.76),.4)
    X0=-2.75
    for i in range(N):
        z=i*fh;m=bk[i%4];b.box((0,1.9,z),(W,4.2,.16),wh);b.box((.95,1.9,z+.09),(W-2.0,4.0,.03),fl)
        b.box((.95,3.9,z+fh/2),(W-2,.12,fh),m);b.box((W/2-.06,1.9,z+fh/2),(.12,4.2,fh),wh)
        for k in(-.8,1.3,3.1):
            b.box((k,3.82,z+1.45),(1.35,.05,1.1),gl);b.box((k,3.79,z+1.45),(.05,.05,1.1),wh);b.box((k,3.78,z+.88),(1.5,.12,.07),wh)
        b.box((1.3,1.9,z+fh-.13),(2.6,.28,.05),lt)
        if i==0:continue
        for k,x in enumerate((.35,2.75)):
            if i==11 and k==0:pass
            y=1.15 if i==11 and k==0 else 1.9
            b.box((x-(.2 if i==11 and k==0 else 0),y,z+.92),(2.15 if i==11 and k==0 else 1.75,.95,.08),wd,.015)
            for sx in(-.78,.78):
                for sy in(-.38,.38):b.box((x+sx,y+sy,z+.5),(.07,.07,.8),dk)
            if not(i==11 and k==0):b.box((x+.35,y+.15,z+1.28),(.75,.05,.48),dk,.01);b.box((x+.35,y+.2,z+1.02),(.1,.1,.16),dk);b.box((x-.4,y-.1,z+.98),(.4,.3,.05),r.choice(bk))
            else:b.box((x+.62,y+.27,z+1.24),(.62,.05,.42),dk,.01);b.box((x+.62,y+.3,z+1.0),(.1,.1,.12),dk)
            b.box((x-.1,y+.95,z+.55),(.6,.55,.1),r.choice(bk),.03);b.box((x-.1,y+1.2,z+.95),(.6,.08,.7),r.choice(bk),.03);b.tube((x-.1,y+.95,z+.1),(x-.1,y+.95,z+.5),.05,dk)
        b.lathe([(.16,z+.1),(.22,z+.5)],pt,14,(3.95,1.0,0))
        for k in range(18):
            a=r.uniform(0,TAU);l=r.uniform(.4,.8);b.tube((3.95,1.0,z+.5),(3.95+l*.5*math.cos(a),1.0+l*.5*math.sin(a),z+.6+l),.045,lf,4)
    # lift shaft
    b.box((X0-.77,1.88,N*fh/2),(.14,4.32,N*fh),wh);b.box((X0,3.2,N*fh/2),(1.5,.1,N*fh),sh)
    for x in(-.6,.6):b.tube((X0+x,2.9,0),(X0+x,2.9,N*fh),.05,steel())
    b.tube((X0,2.0,0),(X0,2.0,N*fh),.03,steel());b.box((0,1.9,N*fh+.15),(W+.4,4.6,.3),wh,.05);b.obj()
    s=B();s.box((0,-6,-.2),(80,20,.2),mat('road',(.09,.085,.085),.75,noise=2));s.box((0,-1.1,-.07),(80,2.0,.14),pbr('pav','concrete_floor_02',.2,(1,.92,.82)));s.obj()
    R12=11*fh
    # lift car
    zl=lambda t:lerp(.1,R12+.1,seg(t,2.2,5.5));car=B();car.box((0,0,0),(1.25,1.8,.1),steel(),.01);car.box((0,0,2.0),(1.25,1.8,.1),steel(),.01);car.box((0,.86,1),(1.2,.05,2),mat('carb',(.62,.004,.012),.3,coat=.8));car.box((0,0,1.93),(.8,.5,.04),lt)
    car=car.obj();F.move(car,lambda t:((X0,1.3,zl(t)),None,None))
    # handcart rolls up
    hc,wh2=handcart(None,sc=1.05);xc=lambda t:-9+7.6*(1-(1-min(1,t/1.35))**2);F.move(hc,lambda t:((xc(t),-1.9,0),(0,0,0),None))
    for w in wh2:
        l=tuple(w.location);F.move(w,lambda t,l=l:(l,(0,xc(t)/.69,0),None))
    for i in range(7):
        x=-1.35+(i%4)*.62;y=-.3 if i<4 else .33;he=i==2
        if he:continue
        d=dabba((x,y,1.07),False,r,hc,.55)
    # hero: cart -> lift -> desk -> opens
    s=.62;D=(.22,1.0,R12+.965);st=(-1.35+2*.62,-.3)
    def hp(t):
        c0=(xc(t)+st[0]*1.05,-1.9+st[1]*1.05,1.125);L=(X0,.95,zl(t)+.06)
        if t<1.45:return c0
        if t<2.2:k=sm((t-1.45)/.75);return hop(c0,(X0,.95,.16),k,.5)
        if t<5.6:return L
        return hop((X0,.95,R12+.16),D,sm((t-5.6)/.75),.22)
    bd=link('body',dabba_mesh(None,True,lid=False));bd.color=(.62,.004,.012,1);F.move(bd,lambda t:(hp(t),(0,0,0),s))
    ld=link('lid',dabba_mesh(None,True,body=False));k=lambda t:seg(t,6.55,7.15)
    def lf_(t):
        p=hp(t);q=k(t);A=(p[0]-.0*q,p[1],p[2]);E=(p[0]-.68,p[1]-.08,p[2]-.815*s);z=hop(A,E,q,.14);return z,(0,-.9*math.sin(math.pi*q)*.6,0),s
    F.move(ld,lf_)
    fd=B();fd.lathe([(.47,.74),(.45,.77),(.0001,.79)],mat('rice',(.93,.88,.76),.7),36,cap=False);dal=mat('dal',(.85,.42,.03),.15,coat=.8);fd.lathe([(.25,.76),(.24,.81),(.0001,.83)],dal,30,(.12,-.12,0),cap=False)
    ro=mat('roti',(.72,.47,.22),.75,noise=7)
    for q in range(3):fd.lathe([(.262,.80+q*.02),(.27,.806+q*.02),(.262,.814+q*.02),(.25,.815+q*.02),(.0001,.815+q*.02)],ro,30,(-.13,.12+q*.01,0),cap=False)
    for q in range(26):
        a=r.uniform(0,TAU);d=r.uniform(.02,.2);fd.box((.12+d*math.cos(a),-.12+d*math.sin(a),.835),(.03,.02,.02),mat('cor',(.06,.32,.04),.6))
    fd=fd.obj();F.move(fd,lambda t:(hp(t),(0,0,0),s))
    def cam(t):
        z=zl(t);g=seg(t,1.9,3.0);h=seg(t,5.2,6.7)
        a=((-2.2,-15,3.6),(-1.6,-1,2.7));m=((1.6,-12.5,z+3.0),(-.45,1,z+1.35));e=((.62,-1.75,R12+3.05),(-.08,.98,R12+1.2))
        o=lerp(lerp(a[0],m[0],g),e[0],h);q=lerp(lerp(a[1],m[1],g),e[1],h);return o,q
    F.cam(cam,36);return F
