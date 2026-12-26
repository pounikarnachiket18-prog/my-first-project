from kit import *
DOORS=[(x,z) for z in(0,3.5,7.0) for x in(-3,0,3)]
def house(x0,col,rng,doors=True):
    b=B();w=mat(f'wall{col}',col,.75,noise=3);tr=mat('trim',(.88,.84,.74),.6);ir=mat('iron',(.02,.05,.055),.4,coat=.4);wd=mat('shut',(.02,.20,.20),.45);dk=mat('dark',(.03,.02,.018),.8);tile=mat('tile',(.42,.09,.04),.6)
    b.box((x0,3.6,5.4),(9.6,3,10.8),w)
    for z in(3.4,6.9,10.5):
        b.box((x0,1.4,z),(9.8,1.7,.2),tr,.03)
    for z in(3.5,7.0):
        b.tube((x0-4.8,.62,z+1.0),(x0+4.8,.62,z+1.0),.045,ir)
        for i in range(33):b.tube((x0-4.8+i*.3,.62,z),(x0-4.8+i*.3,.62,z+1.0),.018,ir,6)
    for i in(-4.75,-1.5,1.5,4.75):b.tube((x0+i,.68,0),(x0+i,.68,10.5),.085,tr,12)
    for (x,z) in DOORS:
        x+=x0;b.box((x-.35,2.09,z+1.15),(1.25,.06,2.3),dk);b.box((x-1.04,2.02,z+1.2),(.12,.2,2.4),tr);b.box((x+.34,2.02,z+1.2),(.12,.2,2.4),tr);b.box((x-.35,2.02,z+2.42),(1.6,.24,.14),tr)
        b.box((x+1.0,2.06,z+1.5),(.85,.08,1.15),dk);
        for q in(-1,1):b.box((x+1.0+q*.62,1.98,z+1.5),(.42,.08,1.2),wd,.01)
        b.box((x+1.0,1.95,z+.88),(1.1,.3,.08),tr)
    n=26
    for i in range(n):b.tube((x0-5+i*10/(n-1),.2,10.75),(x0-5+i*10/(n-1),4,12.3),.21,tile,8)
    pot=mat('pot',(.45,.14,.06),.7);lf=mat('leaf',(.05,.22,.05),.6)
    for i in range(7):
        x=x0+rng.choice([-4.2,-2.2,-1.9,1.9,4.2])+rng.uniform(-.2,.2);z=rng.choice([0,3.5,7.0]);b.lathe([(.14,z),(.2,z+.3),(.22,z+.32)],pot,14,(x,1.0,0))
        for k in range(16):
            a=rng.uniform(0,TAU);l=rng.uniform(.2,.45);b.tube((x,1.0,z+.3),(x+l*.7*math.cos(a),1.0+l*.7*math.sin(a),z+.35+l),.045,lf,4)
    cl=[(.75,.12,.10),(.9,.6,.1),(.08,.25,.5),(.85,.85,.8),(.5,.1,.35)]
    z=rng.choice([5.9,9.4]);b.tube((x0-4.7,.4,z),(x0+4.7,.4,z),.015,ir,5)
    for i in range(7):
        x=x0-4+i*1.2;h=rng.uniform(.8,1.3);b.box((x,.4,z-h/2),(rng.uniform(.6,.95),.03,h),mat(f'cl{i%5}',cl[i%5],.8))
    return b.obj()
def build():
    F=Film(10);world(SKY,.75,rot=2.2);sun((.85,.12,-.5),3.6,(1,.86,.68),.02);r=random.Random(2)
    for i,c in enumerate([(.70,.42,.20),(.78,.55,.28),(.30,.50,.47),(.75,.36,.27),(.72,.62,.42)]):house((i-1)*10.2,c,r)
    st=B();st.box((10,-3.2,-.35),(90,9.5,.5),mat('road',(.085,.08,.08),.75,noise=2));st.box((10,1.2,-.05),(90,2.4,.12),mat('kerb',(.50,.44,.36),.8,noise=2))
    for i in range(24):st.box((-20+i*3,-5.2,-.095),(1.5,.14,.01),mat('lane',(.8,.75,.6),.7))
    st.obj()
    SC=1.75;cy,WH=cycle(loc=(0,0,0));cy.scale=(SC,)*3;CY=(1.0,-1.9,-.1+.06*SC-.05)
    go=lambda t:15*max(0,min(1,(t-6.9)/3.4))**2
    crate=mat('crate',(.36,.19,.08),.6);cb=B();cz=1.53
    cb.box((-1.35,0,cz+.02),(1.32,.70,.04),crate)
    for y in(-.35,.35):cb.box((-1.35,y,cz+.10),(1.36,.035,.12),crate)
    for x in(-2.02,-.68):cb.box((x,0,cz+.10),(.035,.70,.12),crate)
    cb.obj(parent=cy)
    F.move(cy,lambda t:((CY[0]+go(t),CY[1],CY[2]),(0,0,0),None))
    for w in WH:
        l=tuple(w.location);F.move(w,lambda t,l=l:(l,(0,go(t)/(.715*SC),0),None))
    order=[4,0,8,2,3,7,5,1];wd=mat('doorleaf',(.03,.26,.25),.4,coat=.3)
    for j,di in enumerate(order):
        x,z=DOORS[di];x-=.35;he=j==5;t0=.35+j*.68;zf=z+(.02 if z==0 else 0);
        h=empty((x-.58,2.0,z));B().box((.58,0,1.15),(1.14,.06,2.26),wd,.01).box((.98,-.06,1.15),(.05,.06,.2),mat('brass',(.8,.5,.15),.25,1)).obj(parent=h)
        F.move(h,lambda t,h=(x-.58,1.99,z),t0=t0:(h,(0,0,-1.75*seg(t,t0-.35,t0+.15)),None))
        d=dabba((0,0,0),he,r,rz=0 if he else None);s=.55;q=(-1.84+(j%4)*.325,-.165 if j>=4 else .165);rz=d.rotation_euler.z
        def fn(t,x=x,z=zf,t0=t0,q=q,rz=rz,s=s,he=he):
            A=(x,2.6,z+.03);Bp=(x,.95 if z<.1 else .92,z+.03);C=(CY[0]+go(t)+q[0]*SC,CY[1]+q[1]*SC,CY[2]+(cz+.045)*SC)
            if t<t0+.45:return lerp(A,Bp,seg(t,t0,t0+.45)),(0,0,rz),s
            k=min(1,max(0,(t-t0-.45)/.85));k2=k*k*(3-2*k);p=hop(Bp,C,k2,.55 if z<5 else .25);land=max(0,1-abs(t-t0-1.38)/.1)
            return p,(0,TAU*k2 if False else .0,rz+TAU*k2),(s*(1+.08*land),s*(1+.08*land),s*(1-.14*land))
        F.move(d,fn)
    def cam(t):
        g=go(max(0,t-.18))*.93;c=track([(0,(1.8,-16.5,5.6,0,1,5.6)),(3.5,(1.2,-15,5.0,.1,.5,4.6)),(6.6,(.6,-9.6,4.6,.15,-1.2,2.5)),(10,(1.0,-9.6,3.9,.6,-1.4,2.2))],t);return (c[0]+g,c[1],c[2]),(c[3]+g,c[4],c[5])
    F.cam(cam,38);return F
