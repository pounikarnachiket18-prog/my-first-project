from kit import *
CC=[(.02,.16,.45),(.85,.42,.03),(.62,.004,.012),(.03,.30,.16)]
def numdisc(p,n,col,R=1.0):
    B().lathe([(R,0),(R,.012),(R-.01,.014)],mat(f'disc{n}',col,.45,coat=.4),56,p).obj()
    q=R*.95;z=p[2]+.02;b=B();b.quad([(p[0]-q,p[1]-q,z),(p[0]+q,p[1]-q,z),(p[0]+q,p[1]+q,z),(p[0]-q,p[1]+q,z)],imgmat('n'+n,ART+f'num_{n}.png',.5));b.obj()
def hexpts(n,s=1.09):
    P=[(i*s+(j%2)*s/2,j*s*.866) for i in range(-4,5) for j in range(-4,5)];P.sort(key=lambda p:(p[0]**2+p[1]**2,p));return P[:n]
def build():
    F=Film(6);world(STUDIO,.6,rot=1);sun((.55,.45,0),3,(1,.9,.76),.03);r=random.Random(11);area((-8,9,34),(0,0,0),26,7500,(1,.96,.9))
    b=B();b.box((-2.6,0,-.15),(16.3,40,.3),paving('plat'));b.box((5.8,0,-.12),(.55,40,.27),mat('yel',(.85,.50,.02),.5,noise=4))
    b.box((10,0,-1.6),(8,40,.2),mat('ball',(.10,.085,.075),.9,noise=9))
    for x in(8.6,11):b.box((x,0,-1.2),(.14,40,.25),steel())
    for i in range(40):b.box((9.8,-19+i,-1.4),(4,.42,.18),mat('slp',(.20,.17,.15),.8))
    b.obj()
    C=[(-2.7,4.2),(2.75,4.2),(2.75,-3.6),(-2.7,-3.6)];N=11
    for i,c in enumerate(C):numdisc((c[0],c[1]+3.7 if c[1]>0 else c[1]-3.7,.0),str(i+1),CC[i],1.15)
    n=N*4;start=[(x*.92-.4,y*1.1+.4) for x,y in hexpts(n,1.18)];r.shuffle(start);H=hexpts(N,1.12);idx=[(g,k) for g in range(4) for k in range(N)]
    for j,(g,k) in enumerate(idx):
        he=g==2 and k==0;s0=start[j];e=(C[g][0]+H[k][0],C[g][1]+H[k][1]);d=dabba((0,0,0),he,r,rz=None);d.color=(*CC[g],1);rz=d.rotation_euler.z;t0=.55+r.uniform(0,1.5) if not he else .5
        def fn(t,s0=s0,e=e,rz=rz,t0=t0):
            q=seg(t,t0,t0+1.9);w=math.sin(math.pi*q)*.0;return (lerp(s0[0],e[0],q),lerp(s0[1],e[1],q),.02+ (.9*math.sin(math.pi*q))),(0,0,rz+(1-q)*(1.2 if rz else 1.1)),None
        F.move(d,fn)
    # local train glides in beside the platform
    T=empty((0,0,0));tb=B();cr=mat('cream',(.86,.70,.38),.35,coat=.6);mr=mat('maroon',(.23,.025,.02),.3,coat=.8);gy=mat('roof',(.34,.34,.33),.6)
    for q in range(3):
        y=q*17;tb.box((9.9,y,.55),(4.9,16.4,3.5),cr,.25);tb.box((9.9,y,.4),(4.96,16.3,1.0),mr);tb.box((9.9,y,2.36),(4.3,16.2,.16),gy,.05)
        for i in range(6):tb.box((9.9,y-6.4+i*2.55,2.52),(1.7,1.25,.24),gy,.06)
        for i in range(4):tb.box((7.43,y-5.6+i*3.7,.75),(.08,1.3,2.1),mat('dark',(.02,.02,.025),.4))
    tb.obj(parent=T);F.move(T,lambda t:((-.95,-64+52*(1-(1-max(0,min(1,(t-1.6)/3.9)))**2.2),0),(0,0,0),None))
    def cam(t):
        a=lerp(-.10,.05,sm(t/6));h=lerp(28,26,sm(t/6));return (.75+math.sin(a)*3,-3.0,h),(.75,.3,0),(math.sin(a),1,0)
    F.cam(cam,40);return F
