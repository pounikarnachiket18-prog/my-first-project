"""An original round-nosed Indian goods truck, 'Konkanchi Rani'. +X is forward, rear axle at the origin, ground z=0."""
from kit import *
AX=4.55; WR=.5
def se(cx,cy,cz,ry,rz,p=3.,n=40,zmin=None):
    r=[]
    for k in range(n):
        a=k*math.tau/n; c,s=math.cos(a),math.sin(a)
        y=cy+ry*math.copysign(abs(c)**(2/p),c); z=cz+rz*math.copysign(abs(s)**(2/p),s)
        r.append((cx,y,max(z,zmin) if zmin else z))
    return r
def plan(z,x0,x1,w,r=.16,n=8,bow=0):
    """rounded rectangle in plan, with a bowed front"""
    P=[]
    for cx,cy,a0 in ((x1-r,w-r,0),(x0+r,w-r,90),(x0+r,-w+r,180),(x1-r,-w+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); y=cy+r*math.sin(a); x=cx+r*math.cos(a)
            if cx>(x0+x1)/2: x-=bow*(y/w)**2
            P.append((x,y,z))
    return P
def wheel(par,loc,side,M,name):
    e=empty(name,par,loc); s=side; w=.13
    t=[(.29,-w*.9),(.36,-w),(.45,-w*1.02),(.485,-w*.85),(.5,-w*.62)]
    for g in (-.4,0,.4): t+=[(.5,w*(g-.13)),(.482,w*(g-.09)),(.482,w*(g+.09)),(.5,w*(g+.13))]
    t+=[(.5,w*.62),(.485,w*.85),(.45,w*1.02),(.36,w),(.29,w*.9)]
    lathe('tyre',t,M['rubber'],e,64)
    lathe('rim',[(.30,-w*.92),(.30,w*.95),(.275,w),(.25,w*.7),(.2,w*.25),(.12,w*.2),(.11,w*.75),(.085,w*.95),(.0001,w)] if s>0 else [(.30,w*.92),(.30,-w*.95),(.275,-w),(.25,-w*.7),(.2,-w*.25),(.12,-w*.2),(.11,-w*.75),(.085,-w*.95),(.0001,-w)],M['rim'],e)
    for k in range(8):
        a=k*math.tau/8; tube('nut',[(.16*math.cos(a),s*w*.2,.16*math.sin(a)),(.16*math.cos(a),s*w*.5,.16*math.sin(a))],.016,M['steel'],e,6)
    for k in range(44):
        a=k*math.tau/44
        for q in (-1,1): box('lug',(.489*math.cos(a+q*.03),q*w*.8,.489*math.sin(a+q*.03)),(.03,w*.36,.034),M['rubber'],e,0,(0,-a,0))
    return e
def fender(M,par,s):
    """swept front wing over the wheel"""
    R=[];n=26
    for i in range(n+1):
        t=i/n; a=math.radians(200-215*t); rr=.66+.05*math.sin(math.pi*t)
        x=AX+rr*1.02*math.cos(a); z=.52+rr*math.sin(a)
        if t<.18: x-=(.18-t)*1.6; z=min(z,.52+rr*math.sin(math.radians(200-215*.18)))-(.18-t)*.3
        ring=[]
        for k in range(12):
            b=math.pi*k/11; ring.append((x+.09*math.sin(b)*math.cos(a),s*(.62+.23*(1-math.cos(b))),z+.10*math.sin(b)*max(.35,math.sin(a))))
        R.append(ring)
    o=loft('fender',R,M['orange'],par,cap=False,closed=False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.025; return o
def tassel(par,loc,M,L=.34,s=1):
    e=empty('tassel',par,loc); tube('cord',[(0,0,0),(0,0,-.07*s)],.008,M['black'],e,6)
    sph('knot',(0,0,-.09*s),.035*s,M['red'],e,seg=12); random.seed(hash(loc)%999)
    for k in range(26):
        a=k*2.4; r=.045*s*math.sqrt(k/26); r2=r*1.7
        tube('th',[(r*.5*math.cos(a),r*.5*math.sin(a),-.1*s),(r*math.cos(a),r*math.sin(a),-.1*s-L*s*.4),(r2*math.cos(a),r2*math.sin(a),-.1*s-L*s*random.uniform(.85,1))],[.008*s,.009*s,.005*s],M['black'],e,5)
    return e
def garland(par,p0,p1,sag,M,n=30,r=.042):
    p0,p1=Vector(p0),Vector(p1); g=empty('garland',par,(p0+p1)/2)
    for i in range(n+1):
        t=i/n; p=p0.lerp(p1,t)-Vector((0,0,sag*4*t*(1-t)))-(p0+p1)/2
        f=sph('fl',p,(r*.8,r,r),M['marigold' if i%3 else 'marigold2'],g,seg=10); f.rotation_euler=(i,i*2,i*3)
    return g
def sack(par,loc,rot,M,sd):
    random.seed(sd); R=[]
    for i in range(15):
        t=i/14; x=(t-.5)*.84; e=(math.sin(math.pi*min(1,max(0,t*1.0)))**.32) if 0<t<1 else .12
        R.append([(x,.27*e*math.cos(k*math.tau/20)*(1+.05*math.sin(5*k+sd+i)),.17*e*math.sin(k*math.tau/20)*(1+.07*math.sin(3*k+i*.8+sd))) for k in range(20)])
    o=loft('sack',R,M['jute'],par); o.location=loc; o.rotation_euler=rot; o.modifiers.new('ss','SUBSURF').render_levels=1; return o
def grip(D,s,M):
    """forearm, palm and four fingers closed round the steering wheel rim"""
    c=Vector((.58,s*.2,.34)); t=Vector((.574,0,.819)); u=Vector((0,s,0)); w=t.cross(u)*(1 if s>0 else -1)
    wr=c-t*.03-w*.0+u*.055+Vector((-.075,0,-.02)); tube('fore',[(.36,s*.235,.27),tuple(Vector((.36,s*.235,.27)).lerp(wr,.5)),tuple(wr)],[.043,.036,.028],M['skin'],D,14)
    tube('palm',[tuple(wr-(c-wr)*.15),tuple(wr.lerp(c+u*.03,.45)),tuple(c+u*.034+t*.012)],[.027,.036,.030],M['skin'],D,14)
    for f in range(4):
        o=c+t*(-.030+f*.021); r=.026-(.002 if f in(0,3) else 0)
        tube('finger',[tuple(o+(u*math.cos(a)+Vector((-.819,0,.574))*math.sin(a))*r) for a in [math.radians(10+k*24) for k in range(11)]],[.0105]*9+[.0095,.006],M['skin'],D,9)
    tube('thumb',[tuple(c+u*.03-t*.035),tuple(c+Vector((-.026,0,.0))+u*.012-t*.010),tuple(c+Vector((-.028,0,0))-u*.006+t*.022)],[.013,.0115,.008],M['skin'],D,9)
def materials():
    M=dict(orange=painted('orange',(.56,.105,.012)),teal=painted('teal',(.012,.14,.13)),cream=painted('cream',(.66,.55,.36)),
      yellow=painted('yellow',(.72,.36,.03)),red=painted('redp',(.38,.02,.018)),
      crown=painted('crown',img='crown.png',wear=.3),door=painted('door',img='door.png',wear=.45),cowl=painted('cowl',img='cowl.png',wear=.45),
      tail=painted('tail',img='tail.png',wear=.5,rough=.5),plank=painted('plankp',img='plank.png',wear=.5,rough=.5),bumper=painted('bumper',img='bumper.png',wear=.5),
      wood=wood('wood',(.10,.04,.018),(.30,.135,.055)),woodv=wood('woodv',(.10,.04,.018),(.28,.12,.05),2),crate=wood('crate',(.30,.18,.085),(.55,.37,.19),1),
      steel=plain('steel',(.42,.40,.37),.35,1,.3),chrome=plain('chrome',(.72,.70,.66),.16,1,.12),dark=plain('dark',(.03,.027,.025),.6,.3),
      rubber=plain('rubber',(.022,.021,.02),.72,0,.5,bump=.3),rim=painted('rim',(.60,.20,.02),wear=.7),black=plain('thread',(.012,.011,.011),.75),
      marigold=plain('mar',(.85,.24,.006),.75,0,.4,120,.9),marigold2=plain('mar2',(.88,.42,.01),.75,0,.4,120,.9),
      skin=plain('skin',(.26,.12,.065),.5),shirt=plain('shirt',(.62,.60,.52),.85),hair=plain('hair',(.012,.01,.009),.6),seat=plain('seat',(.16,.02,.02),.45),
      lamp=emit('lamp',(1,.62,.24),16),tl=emit('taillamp',(.9,.03,.01),2.2),amber=emit('amber',(1,.32,.02),1.0),plate=painted('plate',(.72,.45,.03),wear=.3))
    t=NT('glass'); t.t.nodes.remove(t.p); o=t.t.nodes['Material Output']; mx=t.n('MixShader'); g=t.n('BsdfGlossy',_Roughness=.03); tr=t.n('BsdfTransparent',_Color=(.80,.86,.82,1)); fr=t.n('Fresnel',_IOR=1.5)
    t.l(fr.outputs[0],mx.inputs[0]);t.l(tr.outputs[0],mx.inputs[1]);t.l(g.outputs[0],mx.inputs[2]);t.l(mx.outputs[0],o.inputs[0]); M['glass']=t.m
    t=NT('tarp'); wn=t.n('TexCoord'); n=t.noise(2.2,8); weave=t.n('TexWave',_Scale=60.); t.l(wn.outputs['Object'],weave.inputs[0])
    t.bump(t.mix(.12,n,weave.outputs[0]),.55,.05); M['tarp']=t.set(Base_Color=t.ramp(t.noise(1.3,8),.3,.75,(.045,.05,.03,1),(.135,.125,.07,1)),Roughness=.55)
    t=NT('jute'); m=t.n('Mapping'); t.l(t.n('TexCoord').outputs['Object'],m.inputs[0]); w1=t.n('TexWave',_Scale=22.,_Distortion=1.); w2=t.n('TexWave',_Scale=22.,_Distortion=1.,bands_direction='Y'); [t.l(m.outputs[0],w.inputs[0]) for w in (w1,w2)]
    k=t.mix(.5,w1.outputs[0],w2.outputs[0]); t.bump(k,.7,.006); M['jute']=t.set(Base_Color=t.mix(t.noise(4),(.23,.135,.06),(.50,.34,.18)),Roughness=.9)
    t=NT('mango'); M['mango']=t.set(Base_Color=t.ramp(t.noise(7,3),.35,.7,(.22,.30,.02,1),(.86,.36,.02,1)),Roughness=.35,Subsurface_Weight=.1)
    return M
def build():
    M=materials(); root=empty('TRUCK'); ch=empty('chassis',root); B=empty('body',root)
    # frame, axles, tanks
    for s in(-1,1):
        box('rail',(1.7,s*.42,.80),(7.4,.09,.2),M['dark'],ch)
        for x in(0,AX):
            for k in range(5): box('leaf',(x,s*.55,.56+k*.022),(1.25-k*.2,.08,.018),M['dark'],ch,0)
    for x in(0,AX): tube('axle',[(x,-.95,WR),(x,.95,WR)],.06,M['dark'],ch)
    sph('diff',(0,0,WR),(.2,.24,.2),M['dark'],ch); tube('shaft',[(.1,0,.52),(3.6,0,.75)],.045,M['steel'],ch)
    tube('tank',[(1.7,-.72,.68),(1.72,-.72,.68),(2.68,-.72,.68),(2.7,-.72,.68)],[.2,.235,.235,.2],M['steel'],ch,28)
    box('toolbox',(2.2,.76,.68),(.9,.42,.38),M['teal'],ch,.02); tube('exhaust',[(3.4,.35,.6),(1.2,.35,.55),(-.6,.6,.55),(-1.5,.62,.5)],.045,M['steel'],ch)
    W=[wheel(root,(AX,s*.9,WR),s,M,'WF%d'%s) for s in(-1,1)]
    for s in(-1,1): W+=[wheel(root,(0,s*1.0,WR),s,M,'WRo%d'%s),wheel(root,(0,s*.69,WR),s,M,'WRi%d'%s)]
    # ---- cab lower shell
    x0,x1=2.52,4.02
    R=[plan(z,x0,x1-dx,w,.13,bow=.04) for z,w,dx in((.86,.98,0),(.92,1.03,0),(1.1,1.06,0),(1.55,1.07,0),(1.72,1.05,.02),(1.76,1.03,.03))]
    loft('cab',R,M['orange'],B,cap=True)
    loft('belt',[plan(z,x0-.012,x1+.0,w,.13,bow=.04) for z,w in((1.66,1.07),(1.675,1.085),(1.725,1.075),(1.735,1.055))],M['teal'],B,cap=False)
    WIP=[];GF=[]
    # pillars, roof
    pil=[((x1-.10,.98),(x1-.36,.93)),((x0+.62,1.03),(x0+.62,.965)),((x0+.05,1.0),(x0+.07,.94))]
    for s in(-1,1):
        for (a,b),(c,d) in pil: tube('pillar',[(a,s*b,1.70),(c,s*d,2.50)],.052,M['orange'],B,10)
    tube('mull',[(x1-.05,0,1.72),(x1-.31,0,2.48)],.026,M['orange'],B,8)
    tube('wtop',[(x1-.36,-.93,2.47),(x1-.31,0,2.49),(x1-.36,.93,2.47)],.045,M['orange'],B); tube('wbot',[(x1-.10,-.98,1.76),(x1-.05,0,1.77),(x1-.10,.98,1.76)],.04,M['teal'],B)
    loft('roof',[plan(z,x0-.02+i,x1-.28-i,w,.14,bow=.05) for z,w,i in((2.46,.99,0),(2.50,1.02,-.02),(2.56,1.02,-.02),(2.62,.97,.05),(2.655,.8,.18),(2.665,.4,.4))],M['orange'],B)
    box('backwall',(x0+.04,0,2.1),(.05,1.9,.76),M['orange'],B)
    for s in(-1,1):
        quad('ws',[(x1-.075,s*.02,1.78),(x1-.115,s*.94,1.78),(x1-.355,s*.90,2.45),(x1-.325,s*.02,2.45)],M['glass'],B)
        quad('wq',[(x0+.10,s*1.0,1.78),(x0+.58,s*1.02,1.78),(x0+.58,s*.95,2.45),(x0+.12,s*.94,2.45)],M['glass'],B)
        # painted door, handle, mirror, steps
        P=[(x0+.64,1.079,1.02),(x1-.13,1.079,1.02),(x1-.13,1.079,1.64),(x0+.64,1.079,1.64)]
        P=[(a,s*b,c) for a,b,c in P]; quad('doorart',P if s<0 else [P[1],P[0],P[3],P[2]],M['door'],B)
        tube('doorgap',[(x0+.62,s*1.074,.98),(x0+.62,s*1.074,1.67),(x1-.11,s*1.074,1.67),(x1-.11,s*1.074,.98)],.006,M['dark'],B,6)
        tube('handle',[(x0+.70,s*1.085,1.60),(x0+.72,s*1.12,1.60),(x0+.86,s*1.12,1.60)],.013,M['chrome'],B,8)
        box('step',(x0+.95,s*1.0,.62),(.75,.24,.035),M['steel'],B); 
        for xx in(.65,1.25): tube('stb',[(x0+xx,s*.98,.62),(x0+xx,s*.98,.9)],.014,M['dark'],B,6)
        tube('marm',[(x1-.14,s*1.0,1.80),(x1-.02,s*1.30,1.86),(x1-.02,s*1.32,2.30),(x1-.33,s*.98,2.42)],.011,M['dark'],B,8)
        box('mirror',(x1-.02,s*1.335,2.07),(.035,.17,.32),M['dark'],B,.015); quad('mglass',[(x1-.041,s*1.335-.07,1.93),(x1-.041,s*1.335+.07,1.93),(x1-.041,s*1.335+.07,2.21),(x1-.041,s*1.335-.07,2.21)],M['chrome'],B)
        g=empty('glassframe%d'%s,B,(x1-.050,s*.44,1.80)); u=Vector((-.245,0,.67)).normalized(); g.rotation_euler=Matrix((Vector((0,1,0)),u,Vector((0,1,0)).cross(u))).transposed().to_euler()
        piv=empty('wiper%d'%s,g,(0,0,.030)); piv['base']=(0.,0.); tube('warm',[(0,0,.0),(0,.18,.018),(0,.36,.006)],[.011,.008,.006],M['black'],piv,6); tube('blade',[(.012,.14,0),(.012,.36,.002),(.012,.60,0)],.0075,M['black'],piv,6); sph('wcap',(0,0,0),.02,M['chrome'],piv,seg=10); WIP.append(piv); GF.append(g)
    # ---- bonnet: rounded nose, lofted along x
    H=[(3.94,.80,.93),(4.2,.78,.915),(4.6,.735,.885),(5.0,.68,.84),(5.3,.62,.79),(5.46,.565,.735),(5.54,.49,.665),(5.57,.40,.58)]
    R=[]
    for x,ry,top in H:
        cz=1.20; R.append([(x,y,z if z>cz else cz-(cz-z)*.85) for _,y,z in se(x,0,cz,ry,top-.32,2.7,48)])
    loft('bonnet',R,M['orange'],B)
    tube('hinge',[(3.96,0,1.812),(4.6,0,1.768),(5.0,0,1.722),(5.3,0,1.672),(5.47,0,1.615)],.014,M['chrome'],B,8)
    for s in(-1,1):
        pts=[(4.0,1.22),(5.18,1.22),(5.18,1.58),(4.0,1.66)]; 
        def sy(x,z):
            for (a,ra,ta),(b,rb,tb) in zip(H,H[1:]):
                if a<=x<=b:
                    t=(x-a)/(b-a); ry=ra+(rb-ra)*t; rz=ta+(tb-ta)*t-.32; q=min(1,abs(z-1.2)/rz); return ry*(1-q**2.7)**(1/2.7)+.006
            return .8
        nx,ny=24,10; V=[];U=[];F=[]
        for j in range(ny+1):
            for i in range(nx+1):
                u,v=i/nx,j/ny; x=pts[0][0]+(pts[1][0]-pts[0][0])*u; z=(1.14)*(1-v)+(1.60-.10*u)*v
                V.append((x,s*sy(x,z),z)); U.append((u,v))
        for j in range(ny):
            for i in range(nx): k=j*(nx+1)+i; F.append((k,k+1,k+nx+2,k+nx+1))
        obj('cowlart',V,F,M['cowl'],B,True,uv=U)
        fender(M,B,s)
        # headlamp pod
        lx,ly,lz=5.22,s*.735,1.13
        tube('lampbowl',[(lx-.22,ly,lz),(lx-.16,ly,lz),(lx-.05,ly,lz),(lx+.02,ly,lz)],[.03,.095,.135,.14],M['orange'],B,28)
        tube('lamprim',[(lx+.015,ly,lz),(lx+.045,ly,lz)],[.145,.138],M['chrome'],B,28); sph('lamp',(lx+.03,ly,lz),(.045,.122,.122),M['lamp'],B)
        tube('visor',[(lx+.0,ly+.135*math.cos(a),lz+.135*math.sin(a)) for a in [math.pi*k/12 for k in range(13)]],.017,M['yellow'],B,8)
        sph('ind',(5.12,s*.92,1.29),(.04,.045,.045),M['amber'],B,seg=14); tube('indb',[(5.02,s*.92,1.27),(5.12,s*.92,1.29)],.05,M['chrome'],B,14)
    # grille: horizontal chrome bars in a tall rounded surround
    G=se(5.60,0,1.16,.40,.40,4,40); tube('gsur',G,.032,M['chrome'],B,10,closed=True); tube('gsur2',[(5.575,y*1.1,1.16+(z-1.16)*1.1) for _,y,z in G],.02,M['teal'],B,8,closed=True)
    obj('gback',[(5.585,y,z) for _,y,z in G],[tuple(range(40))],M['dark'],B)
    for i in range(10): z=.83+i*.073; w=.39*(1-(abs(z-1.16)/.41)**4)**.25; tube('gb',[(5.60,-w,z),(5.635,0,z),(5.60,w,z)],.0135,M['chrome'],B,8)
    for y in(-.2,0,.2): tube('gv',[(5.612,y,.79),(5.612,y,1.53)],.009,M['chrome'],B,6)
    lt=[(0.0,.07),(.03,.02),(.07,0),(.03,-.02),(0,-.07),(-.03,-.02),(-.07,0),(-.03,.02)]
    loft('badge',[[(x,a*1.0,1.60+b) for a,b in lt] for x in(5.585,5.615)],M['yellow'],B,smooth=False)
    # bumper
    bx=5.78; box('bumper',(bx,0,.66),(.09,2.12,.21),M['cream'],ch,.02); quad('bumperart',[(bx+.0465,-1.03,.575),(bx+.0465,1.03,.575),(bx+.0465,1.03,.745),(bx+.0465,-1.03,.745)],M['bumper'],ch)
    for s in(-1,1): box('bbr',(5.5,s*.42,.72),(.6,.07,.12),M['dark'],ch)
    box('plate',(bx+.06,0,.50),(.015,.52,.13),M['plate'],ch,.004)
    tas=[tassel(ch,(bx+.05,y,.57),M,.24) for y in(-.95,-.62,.62,.95)]
    # crown board + horns + roof rack
    box('crownb',(3.62,0,2.86),(.06,2.10,.40),M['teal'],B,.02,(0,-.10,0)); a=.10
    def cp(y,z): return (3.62+.034-(z)*math.sin(a),y,2.86+z)
    quad('crownart',[cp(-1.02,-.18),cp(1.02,-.18),cp(1.02,.18),cp(-1.02,.18)],M['crown'],B)
    for s in(-1,1):
        for y in(.35,.95): tube('cbr',[(3.6,s*y,2.62),(3.6,s*y,2.72)],.02,M['dark'],B,6)
        tube('horn',[(3.62,s*.62,2.665),(3.80,s*.62,2.665),(3.90,s*.62,2.665)],[.018,.022,.06],M['chrome'],B,16)
    for i in range(5): sph('mk',(3.59,-.8+i*.4,3.09),(.03,.035,.035),M['amber' if i%2 else 'marigold2'],B,seg=12)
    gar=[garland(B,(x1-.27,-.93,2.45),(x1-.27,.93,2.45),.15,M),garland(ch,(5.65,-.40,1.60),(5.65,.40,1.60),.20,M,17,.034)]
    # ---- interior: driver on the right (Indian RHD => -Y)
    box('dash',(3.72,0,1.70),(.30,1.84,.20),M['orange'],B,.04); box('bench',(2.85,0,1.38),(.5,1.8,.16),M['seat'],B,.05); box('benchb',(2.66,0,1.75),(.13,1.8,.62),M['seat'],B,.05,(0,-.12,0))
    # cab trim: dials, radio, headliner, fringe, nimbu-mirchi
    dk=box('dashtop',(3.70,0,1.80),(.34,1.86,.035),M['teal'],B,.015); xf=3.545
    for y,r in((-.62,.055),(-.45,.075),(-.28,.055)):
        tube('dial',[(xf+.03,y,1.715),(xf-.02,y,1.715)],[r,r*.96],M['chrome'],B,28); sph('dface',(xf-.018,y,1.715),(.006,r*.86,r*.86),M['cream'],B); tube('dneed',[(xf-.026,y,1.715),(xf-.026,y+r*.5,1.715+r*.55)],.003,M['red'],B,6)
    box('radio',(3.66,.27,1.875),(.15,.30,.12),M['wood'],B,.02); box('rface',(3.581,.31,1.875),(.012,.18,.085),M['cream'],B,.004); box('rdial',(3.573,.31,1.892),(.006,.15,.022),M['amber'],B,.002)
    for y in(.155,.195): tube('rk',[(3.585,y,1.855),(3.565,y,1.855)],.014,M['chrome'],B,16)
    tube('aer',[(3.72,.50,1.95),(3.80,.62,2.22)],.0035,M['chrome'],B,6)
    loft('liner',[plan(z,x0+.05,x1-.40,.90,.1,bow=.05) for z in(2.452,2.45)],M['red'],B,smooth=False)
    for i in range(61):
        y=-.88+i*1.76/60; xq=x1-.415-.05*(y/.9)**2; tube('fr',[(xq,y,2.452),(xq,y,2.40-.012*(i%2))],[.007,.010],M['yellow' if i%4<2 else 'marigold'],B,6)
    nm=empty('nimbu',B,(x1-.36,0,2.44)); tube('nms',[(0,0,0),(0,0,-.30)],.002,M['black'],nm,5); sph('lemon',(0,0,-.12),(.021,.021,.026),plain('lem',(.80,.58,.03),.4),nm,seg=16); chl=plain('chili',(.05,.16,.015),.3)
    for i in range(6): a=i*2.4; tube('ch',[(0,0,-.15-i*.02),(.022*math.cos(a),.022*math.sin(a),-.16-i*.02),(.034*math.cos(a),.034*math.sin(a),-.20-i*.02)],[.006,.007,.002],chl,nm,7)
    st=empty('steer',B,(3.50,-.45,1.80)); st.rotation_mode='ZYX'; st.rotation_euler=(0,math.radians(-55),0); tube('sw',[(.2*math.cos(k*math.tau/32),.2*math.sin(k*math.tau/32),0) for k in range(32)],.014,M['black'],st,8,closed=True); tube('sws',[(-.2,0,0),(.2,0,0)],.01,M['black'],st,6); tube('swc',[(0,0,0),(0,0,-.35)],.02,M['dark'],st,8)
    D=empty('driver',B,(2.92,-.45,1.46))
    loft('torso',[se(0,0,0,.17,.12,2.4,24)]and[[(p[1]*.62+x,p[2]*1.0 if 0 else y,z) for p,y in[((0,.17*math.cos(k*math.tau/24)*w,0),.21*w*math.sin(k*math.tau/24)) for k in range(24)]] for z,w,x in((0,.95,0),(.2,.95,0),(.42,1.08,.01),(.52,1.0,.01),(.58,.55,.02),(.61,.3,.03))],M['shirt'],D)
    tube('neck',[(.03,0,.56),(.045,0,.70)],.055,M['skin'],D); sph('head',(.06,0,.79),(.105,.085,.125),M['skin'],D); sph('hairo',(.035,0,.825),(.115,.094,.11),M['hair'],D); sph('nose',(.165,0,.775),(.02,.016,.026),M['skin'],D,seg=10); tube('mous',[(.158,-.035,.742),(.168,0,.75),(.158,.035,.742)],.010,M['hair'],D,6)
    for s in(-1,1): tube('arm',[(.02,s*.22,.50),(.20,s*.27,.28),(.36,s*.235,.27)],[.062,.052,.046],M['shirt'],D); grip(D,s,M)
    # ---- cargo body
    L0,L1,W2,z0,z1=-2.0,2.40,1.17,1.10,2.34
    box('floor',((L0+L1)/2,0,z0),(L1-L0,2*W2,.10),M['wood'],B)
    for i in range(7): box('cross',(L0+.3+i*.64,0,z0-.12),(.08,2.2,.13),M['wood'],B)
    nz=7; h=(z1-z0-.05)/nz
    for s in(-1,1):
        for i in range(nz):
            z=z0+.05+h*(i+.5); box('slat',((L0+L1)/2,s*W2,z),(L1-L0,.032,h-.030),M['wood'],B,.006)
            if i in(0,3,6):
                y=s*(W2+.0175); q=[(L0+.02,y,z-h/2+.022),(L1-.02,y,z-h/2+.022),(L1-.02,y,z+h/2-.022),(L0+.02,y,z+h/2-.022)]
                quad('plankart',q if s<0 else[q[1],q[0],q[3],q[2]],M['plank'],B)
        for i in range(8): x=L0+.05+i*(L1-L0-.1)/7; box('post',(x,s*(W2+.045),(z0+z1)/2-.02),(.075,.055,z1-z0+.14),M['teal' if i in(0,7) else 'woodv'],B,.01)
        tube('toprail',[(L0,s*W2,z1+.05),(L1,s*W2,z1+.05)],.035,M['yellow'],B,8)
        for i in range(12): x=L0+.2+i*.365; sph('hook',(x,s*(W2+.06),z0+.02),.022,M['steel'],B,seg=8)
    for i in range(nz): box('front',(L1,0,z0+.05+h*(i+.5)),(.03,2*W2,h-.02),M['wood'],B)
    box('tailgate',(L0,0,(z0+z1)/2+.01),(.05,2*W2,z1-z0),M['wood'],B); xx=L0-.028
    quad('tailart',[(xx,W2-.05,z0+.02),(xx,-W2+.05,z0+.02),(xx,-W2+.05,z1-.02),(xx,W2-.05,z1-.02)],M['tail'],B)
    for s in(-1,1):
        box('tlb',(L0-.02,s*.95,.93),(.05,.26,.13),M['dark'],ch); sph('tlamp',(L0-.05,s*1.0,.93),(.02,.05,.045),M['tl'],ch,seg=14); sph('tamb',(L0-.05,s*.88,.93),(.02,.045,.045),M['amber'],ch,seg=14)
        fl=box('flap',(-.72,s*.86,.52),(.015,.56,.50),M['rubber'],ch,.004); tas.append(tassel(ch,(L0-.03,s*.62,.90),M,.22))
        tube('chain',[(L0-.04,s*(W2-.02),z1-.08),(L0-.09,s*(W2-.05),z1-.45),(L0-.05,s*(W2-.02),z1-.78)],.011,M['steel'],B,6)
    box('rbar',(L0-.02,0,.72),(.08,2.1,.10),M['yellow'],ch); box('plateR',(L0-.066,0,.74),(.012,.5,.12),M['plate'],ch,.004)
    # load: sacks up front, mango crates over the cab, tarp behind
    random.seed(4); k=0
    for lay in range(3):
        for i in range(4): sack(B,(1.98-lay*.05+random.uniform(-.03,.03),-.84+i*.56,2.42+lay*.25),(random.uniform(-.1,.1),random.uniform(-.06,.06),math.pi/2+random.uniform(-.12,.12)),M,k); k+=1
    for i in range(3):
        c=empty('crate',B,(3.05,-.68+i*.68,2.70)); c.rotation_euler=(0,0,random.uniform(-.06,.06))
        for z in(.05,.15,.25):
            for q in(-1,1): box('cs',(q*.21,0,z),(.018,.62,.075),M['crate'],c,.003); box('ce',(0,q*.30,z),(.42,.018,.075),M['wood'],c,.003)
        box('cb',(0,0,0),(.42,.6,.02),M['crate'],c,0)
        for q in range(26):
            m=sph('mango',(random.uniform(-.15,.15),random.uniform(-.24,.24),random.uniform(.16,.31)),(.065,.05,.047),M['mango'],c,seg=14); m.rotation_euler=(random.random()*3,random.random(),random.random()*6)
    nx,ny=70,40; V=[]
    from mathutils import noise as N
    for i in range(nx+1):
        x=L0-.05+(1.72-L0+.05)*i/nx
        for j in range(ny+1):
            t=-1+2*j/ny; a=abs(t); hump=.70+.07*math.sin(x*3.1+.6)+.05*math.sin(x*6.7)
            if a<.86: b=a/.86; y=math.copysign((W2+.03)*math.sin(b*math.pi/2)**.85,t); z=z1+.06+hump*(1-b**2.8)
            else: y=math.copysign(W2+.085,t); z=z1+.06-(a-.86)/.14*(.30+.05*math.sin(x*9))
            nn=N.fractal(Vector((x*1.6,y*1.6,z*1.6)),1,2,4); rope=min(abs(((x-L0)%.74)-.37),.2)/.2
            f=.035*nn+.045*rope*(1 if a<.86 else .4)
            z+=f if a<.86 else 0; y+=math.copysign(abs(f)*.5,t); V.append((x,y,z))
    F=[(i*(ny+1)+j,(i+1)*(ny+1)+j,(i+1)*(ny+1)+j+1,i*(ny+1)+j+1) for i in range(nx) for j in range(ny)]
    tp=obj('tarp',V,F,M['tarp'],B,True); m=tp.modifiers.new('s','SOLIDIFY'); m.thickness=.012
    k=ny+1; obj('tarpback',[(V[j][0]+.03,V[j][1]*.985,V[j][2]-.01) for j in range(k)],[tuple(range(k))],M['tarp'],B)
    for r in range(5):
        i=min(nx,max(0,int(round((.37+r*.74+.05)/(1.72-L0+.05)*nx)))); tube('rope',[(V[i*(ny+1)+j][0],V[i*(ny+1)+j][1]*1.008,V[i*(ny+1)+j][2]+.012) for j in range(ny+1)],.013,M['crate'],B,7)
    return dict(root=root,body=B,chassis=ch,wheels=W,tassels=tas,garlands=gar+[nm],M=M,steer=st,wipers=WIP,glass=GF)

def wipe(t): return math.radians(6+50*math.sin(t*math.tau*.72))
def drops(T,t,on):
    """rebuild the raindrops on both windscreen halves; a drop returns a moment after the blade passes over it"""
    import numpy as np
    for q,g in enumerate(T['glass']):
        o=T.setdefault('drops',{}).get(q)
        if o is None:
            m=NT('drop'); m.t.nodes.remove(m.p); r=m.n('BsdfTransparent',_Color=(.62,.65,.68,1)); gl=m.n('BsdfGlossy',_Roughness=.03); mx=m.n('MixShader'); mx.inputs[0].default_value=.16; m.l(r.outputs[0],mx.inputs[1]); m.l(gl.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.t.nodes['Material Output'].inputs[0])
            o=obj('drops%d'%q,[],[],m.m,g); T['drops'][q]=o
        me=o.data; me.clear_geometry()
        if not on: continue
        r=np.random.default_rng(50+q); n=1500; s=1 if g.location.y>0 else -1; y0=abs(g.location.y)
        a=r.uniform(-.39,.45,n)*s; b=r.uniform(.0,.66,n); sz=.0016+.0050*r.random(n)**3; de=r.uniform(.02,.95,n)
        ph=np.arctan2(-a,b); rd=np.hypot(a,b); back=np.arange(0,1.6,1/96); th=np.array([wipe(t-k) for k in back]); age=np.full(n,9.)
        cr=(th[:-1,None]-ph[None])*(th[1:,None]-ph[None])<=0; hit=cr.any(0)&(rd>.13)&(rd<.61); age[hit]=back[cr.argmax(0)][hit]
        b=np.where(hit,b,(b-t*.035*(sz>.004))%.66); k=np.clip((age-de)/.12,0,1); ok=k>0; V=[];F=[]
        for x,y,z in zip(a[ok],b[ok],(sz*k)[ok]):
            i=len(V); V+=[(x+z*math.cos(j*math.tau/8),y+z*1.15*math.sin(j*math.tau/8),.006) for j in range(8)]+[(x+z*.62*math.cos(j*math.tau/8),y+z*.7*math.sin(j*math.tau/8),.006+z*.45) for j in range(8)]+[(x,y,.006+z*.6)]
            for j in range(8): l=(j+1)%8; F+=[(i+j,i+l,i+8+l,i+8+j),(i+8+j,i+8+l,i+16)]
        me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
