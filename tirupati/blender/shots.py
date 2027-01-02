"""All shots, in film order. Every location is the real one (see docs/GEOGRAPHY.md). t in camera keys is 0..1 over the shot."""
from assets import *
from people import *
import temple
from temple import tw,wt
FPS=30
SHOTS=[('s01',150),('s02',165),('s03',132),('s04',165),('s05',135),('sc',156),('sp',162),('sb',150),('s06',222),('s06b',108),('s07',120),('s08',123),('s09',156),('s10',192),('s10b',78),('s11',183),('sm',135),('mk',285),('s12a',84),('s12',135),('s13',160),('sq',156),('sqd',162),('s13b',96),('si1',66),('si2',270),('s13c',96),('sl',138),('sd',144),('gt',210),('gn',192),('sn1',144),('sn2',150),('s13e',158)]
FULL={'s13':318}            # frames to render when a shot is used in two pieces
ALIAS={'s13e':('s13',160)}  # s13e = s13 from frame 161 on
TAIL=8     # extra frames rendered past the cut, used by the whip/dissolve joins
TRACK={}   # label anchors -> world points, projected per frame for the overlay
V=lambda *a:np.array(a,'f8')
_w={}
def way_path():
    if 'p' not in _w: _w['p']=Way(next(c for s,c in geo.lines(lambda s:s['class']=='steps') if abs(c[0][0]-6264)<5),4.6,1.,smooth=7,zsmooth=14,blend=6)
    return _w['p']
def way_mok():
    if 'm' not in _w: _w['m']=Way(next(c for s,c in geo.lines(lambda s:s['class']=='steps') if abs(c[0][0]-823)<5),4.6,1.,smooth=7,zsmooth=14,blend=6)
    return _w['m']
def way_up():
    if 'u' not in _w:
        S=[c for s,c in geo.lines(lambda s:'Second Ghat' in (s['name'] or '') and s['class']=='primary')]; a=next(c for c in S if abs(c[0][0]-5067)<5);b=next(c for c in S if abs(c[0][0]-690)<5); _w['u']=Way(np.r_[a[:-1],b],8.2,2.,smooth=5,zsmooth=36,blend=9); _w['u'].cut=.45
    return _w['u']
def way_down():
    if 'd' not in _w:
        S=[c for s,c in geo.lines(lambda s:'First Ghat' in (s['name'] or ''))]; a=next(c for c in S if abs(c[0][0]-495)<5 and len(c)>100); _w['d']=Way(a,7.6,2.,smooth=5,zsmooth=36,blend=8); _w['d'].cut=.45
    return _w['d']
def walkers(way,n,d0,d1,seed=0,up=.85,vox=.03,climb=.5,v=.62,lib=None,zoff=.02,who=None,name='crowd',edge=.55):
    """pilgrims climbing (most) or descending along a way"""
    r=np.random.default_rng(seed); who=r.integers(0,NC,n) if who is None else np.asarray(who); n=len(who); d=r.uniform(d0,d1,n); lane=r.uniform(-1,1,n)*(way.w/2-edge); u=np.where(r.random(n)<up,1,-1); sp=v*r.uniform(.8,1.15,n); idle=r.random(n)<.05; o=r.uniform(0,5,n)
    # families: pull some walkers next to the previous one
    for k in range(1,n):
        if r.random()<.45: d[k]=d[k-1]+r.uniform(-.7,.7);u[k]=u[k-1];sp[k]=sp[k-1];lane[k]=np.clip(lane[k-1]+r.choice([-1,1])*r.uniform(.55,.8),-way.w/2+.4,way.w/2-.4)
    def base(f):
        t=(f-1)/FPS; dd=d+u*sp*t*(~idle); P,H=way.at(dd,0); P2=np.array([way.at(np.array([a]),l)[0][0] for a,l in zip(dd,lane)]); P2[:,2]+=zoff; return P2,H+np.where(u<0,np.pi,0),dd*u+o,idle
    return Crowd(lib or library(vox,climb),who,base,name)
def standard(hdr='kloofendal_48d_partly_cloudy_puresky.hdr',**k): world(hdr,**k)
def mask_avoid(x0,x1,y0,y1,pad=3,extra=()):
    """raster of building footprints and roads for keeping trees out"""
    im=Image.new('L',(int(x1-x0),int(y1-y0)));d=ImageDraw.Draw(im);f=lambda c:[(a-x0,b-y0) for a,b in c]
    for b,c in geo.buildings():
        if x0<c[:,0].mean()<x1 and y0<c[:,1].mean()<y1: d.polygon(f(c),fill=255);d.line(f(c),fill=255,width=pad*2)
    for s,c in geo.lines(lambda s:s['class']!='standard_gauge'): d.line(f(c),fill=255,width=12 if s['class']=='pedestrian' else 10)
    for c in extra:d.polygon(f(c),fill=255)
    a=np.asarray(im)>0
    def fn(x,y): i=np.clip((x-x0).astype(int),0,a.shape[1]-1);j=np.clip((y-y0).astype(int),0,a.shape[0]-1);return a[j,i]&(x>x0)&(x<x1)&(y>y0)&(y<y1)
    return fn
def city(T,x0,x1,y0,y1,name='city'):
    return town_buildings(T.h,lambda m:x0<m[0]<x1 and y0<m[1]<y1,hfn=lambda m,A,r:int(r.integers(1,4)),detail=lambda c:False,name=name)
SUNRISE=dict(strength=1.05,rot=0,sun=4.2,sun_col=(1,.72,.45),angle=1.)
# ---------------------------------------------------------------- 01 seven hills, sunrise, flying west up the real gorge
def s01(sc,nf):
    T=Terrain(6100,350,R=12000,N=1150,sharp=4.2)
    L1=forest_lib(1)[0];L2=forest_lib(2)[0]
    forest(T,6100,350,1700,1.2,1,1,lib=L1,scale=1.25); forest(T,6900,350,4300,.5,2,2,lib=L2,scale=1.6,avoid=lambda x,y:np.hypot(x-6100,y-350)<1700)
    world('qwantani_sunrise_puresky.hdr',1.5,0,(88,9),9.,(1,.64,.34),.8,horizon=((1.05,.66,.38),.36),glow=((1.,.58,.24),1.0))
    haze((.74,.55,.42),700,7500,height=(200,1300),floor=.30,mist=(330,540,.8,.0022,900))
    camera([(0,V(4300,330,1060),V(6900,500,640)),(.35,V(5100,330,880),V(7700,560,520)),(.72,V(6000,330,700),V(8600,650,430)),(1,V(6700,380,600),V(9300,720,400))],nf,25)
# ---------------------------------------------------------------- 02 Alipiri street
ST0=V(6262,-4040);STH=math.radians(112)
def st(u,v,z=0.):
    """street frame: u metres before(-)/after(+) the gopuram, v left"""
    c,s=math.cos(STH),math.sin(STH);u=np.asarray(u,'f8');v=np.asarray(v,'f8');return np.stack(np.broadcast_arrays(ST0[0]+u*c-v*s,ST0[1]+u*s+v*c,205.+np.asarray(z,'f8')),-1)
def alipiri_gate(loc,rz,scale=1.,h=7):
    fg=temple.Figs();G,zt=temple.gopuram(5.4,3.4,h,0,figs=fg,base_h=4.4,top=(2.5,1.25),vh=1.7,th0=2.5,th1=1.55,nk=7,col=(.58,.64,.74),basecol=(.62,.58,.52),door=False); o=G.build('aligate');q=fg.build('figa','plaster')
    for x in(o,q): x.location=loc;x.rotation_euler=(0,0,rz);x.scale=(scale,)*3
def flower_stall(g,st,u0,u1):
    """Counter under the awnings: marigold, rose, jasmine and tulsi garlands, baskets, coconuts, laddus on brass plates."""
    r=np.random.default_rng(77);um=(u0+u1)/2;L=u1-u0;v=4.75
    M,Y,R_,J,G_=(.85,.30,.02),(.88,.58,.04),(.55,.03,.06),(.86,.84,.74),(.06,.20,.04)
    g.box(st(um,v,.5),(L,.85,1.0),'cloth',(.42,.05,.05),rz=STH); g.box(st(um,v,1.02),(L+.1,1.0,.06),'wood' if 0 else 'plain',(.30,.16,.07),rz=STH); g.box(st(um,v-.44,.93),(L,.03,.12),'goldpaint',(1,1,1),rz=STH)
    for q in range(int(L/.45)):                                            # zari border flowers on the cloth
        g.lathe(st(u0+(q+.5)*.45,v-.45,.72),[(.01,-.07),(.07,0),(.01,.07)],'plain',Y,n=6)
    g.box(st(um,5.75,1.6),(L,.05,1.5),'cloth',(.50,.22,.07),rz=STH); [g.lathe(st(u0+(q+.5)*1.1,4.85,2.12),[(.01,-.07),(.07,0),(.01,.07)],'emit',(1,.80,.50),n=8) for q in range(int(L/1.1))]; g.box(st(um,5.2,2.42),(L,.10,.03),'emit',(1,.78,.48),rz=STH)
    ball=lambda p,rr,c,n=7:g.lathe(p,[(.01,-rr),(rr*.72,-rr*.7),(rr,0),(rr*.72,rr*.7),(.01,rr)],'plain',c,n=n)
    u=u0+.5;k=0
    while u<u1-.4:
        t=k%4
        if t in(0,2):                                                      # cane basket heaped with flowers
            g.lathe(st(u,v,1.05),[(.24,0),(.36,.16),(.38,.17),(.34,.15),(.01,.12)],'plain',(.36,.20,.08),n=14); c=[M,R_,J,Y][(k//2)%4]
            for q in range(60):
                a=r.uniform(0,6.28);d=.32*math.sqrt(r.random()); ball(st(u+d*math.cos(a),v+d*math.sin(a),1.20+.16*(1-(d/.32)**2)),.045,np.array(c)*r.uniform(.8,1.1),5)
        elif t==1:                                                         # brass plate stacked with laddus
            g.lathe(st(u,v,1.05),[(.01,0),(.34,.01),(.38,.05),(.36,.05),(.33,.025),(.01,.025)],'goldpaint',(1,1,1),n=18)
            for lay,nn,rr in((0,8,.25),(0,3,.1),(1,5,.16),(2,1,0)):
                for q in range(nn): a=q/nn*6.28+lay; ball(st(u+rr*math.cos(a),v+rr*math.sin(a),1.15+lay*.13),.088,np.array((.66,.33,.06))*r.uniform(.9,1.1),9)
        else:                                                              # coconuts
            for q in range(9): ball(st(u+r.uniform(-.28,.28),v+r.uniform(-.25,.25),1.14+(q>5)*.14),.10,(.22,.12,.06),8)
        u+=.88;k+=1
    n=int(L/.34)
    for q in range(n):                                                     # hanging garlands, mixed lengths
        uu=u0+(q+.5)*L/n; c=[M,Y,G_,R_,M,J][q%6]; ln=r.uniform(.25,.55); m=int(ln/.055)
        for w in range(m): ball(st(uu+.012*math.sin(w),4.42,2.16-w*.055),.045 if c is not G_ else .038,np.array(c if w%7 else J)*r.uniform(.85,1.1),5)
        ball(st(uu,4.42,2.16-m*.055-.03),.065,M if c is not M else R_,6)
def s02(sc,nf):
    c,s=math.cos(STH),math.sin(STH)
    def fd(x,y): dx,dy=x-ST0[0],y-ST0[1];u=dx*c+dy*s;v=-dx*s+dy*c;return np.maximum(np.abs(u+75)-100,np.abs(v)-85)
    T=Terrain(*ST0,R=9000,N=900,sharp=5.2,flats=[(fd,205.-.05,40)],ways=[way_path()])
    av=mask_avoid(5900,6700,-4500,-3700); inside=lambda x,y:(fd(x,y)<3)|av(x,y)
    forest(T,6150,-3700,420,1.2,1,3,avoid=inside); forest(T,5900,-3300,2600,.8,2,4,avoid=lambda x,y:(np.hypot(x-6150,y+3700)<420)|(y<-4050),scale=1.35)
    alipiri_gate(st(0,0),STH+math.pi)
    town_buildings(T.h,lambda m:np.hypot(m[0]-ST0[0],m[1]-ST0[1])<1500 and fd(*m)>6,hfn=lambda m,A,r:int(r.integers(2,5)),detail=lambda m:False,name='tpt'); town_roads(T.h,lambda q:np.hypot(*(q-ST0))<1300 and fd(*q)>6)
    g=Geo();r=np.random.default_rng(5)
    for sd in(1,-1):          # second row of blocks behind the shops, with lanes and roof clutter
        for row in range(3):
            u=-165.
            while u<-6+row*-8:
                L=r.uniform(9,17);D=r.uniform(9,13);H=r.choice([3.6,6.8,9.9,13.]);cu,cv=u+L/2,sd*(23+row*17+r.uniform(-1,1));cl=np.array(PAL[r.integers(len(PAL))])*r.uniform(.8,1.); p=st(cu,cv,H/2); g.box(p,(L,D,H),'plaster',cl,rz=STH); g.box(st(cu,cv,H+.3),(L+.2,D+.2,.7),'plaster',cl*.9,rz=STH); g.box(st(cu,cv,H+.42),(L-.5,D-.5,.5),'steps',(.75,.7,.64),rz=STH); g.box(st(cu+L*.28,cv,H+1.6),(3,3.2,2.6),'plaster',cl,rz=STH); g.lathe(st(cu-L*.25,cv+1,H+.6),[(.01,0),(.65,0),(.65,1.1),(.45,1.35),(.01,1.4)],'plain',(.015,.015,.017) if r.random()<.7 else (.1,.2,.45),n=10)
                for f in range(int(H/3.1)):
                    for q in range(int(L/2.6)): g.box(st(u+(q+.5)*L/int(L/2.6),cv-sd*(D/2+.02),1.6+f*3.15),(1.2,.08,1.3),'glass',rz=STH)
                u+=L+r.choice([.4,.4,3.,5.])
    def B(u,v,z,d,m,col): g.box(st(u,v,z),d,m,col,rz=STH)
    B(-45,0,-.05,(125,9.4,.2),'pave',(.98,.92,.84)); [B(-45,sd*5.3,.05,(125,1.4,.3),'steps',(.85,.8,.74)) for sd in(1,-1)]
    names=[('ప్రసాదం స్టాల్','PRASADAM',(150,28,24)),('హోటల్ శ్రీనివాస','HOTEL SRINIVASA',(18,92,60)),('పూలు • కొబ్బరికాయలు','FLOWERS & COCONUTS',(170,92,10)),('వసతి గృహం','PILGRIM LODGE',(24,70,140)),('టీ స్టాల్','TEA STALL',(120,30,90)),('పుస్తకాలు • క్యాసెట్లు','BOOKS',(16,100,110)),('సామాను గది','LUGGAGE ROOM',(20,60,120)),('చెప్పుల స్టాండ్','FOOTWEAR STAND',(140,60,16))]
    B(-150,0,-.06,(85,30,.2),'asphalt',(1,1,1)); [B(-112-q*6,0,.05,(3,.16,.02),'plain',(.75,.74,.7)) for q in range(13)]; [B(-150,sd*16,.05,(85,2,.3),'steps',(.85,.8,.74)) for sd in(1,-1)]
    k=0
    for sd in(1,-1):
        u=-104.
        while u<-16:
            L=r.uniform(7,10.5);H=r.choice([6.6,9.8,9.8,12.9]);D=10.;v=sd*(6.1+D/2);col=np.array(PAL[r.integers(len(PAL))]);um=u+L/2; ac=[c8('a33a24'),c8('1f5f8a'),c8('2f7a4a'),c8('c98a22')][r.integers(4)]
            B(um,v,H/2,(L-.15,D,H),'plaster',col*.95); B(um,v,H+.35,(L,D+.2,.7),'plaster',col*1.05); B(um,sd*6.05,H+.05,(L+.1,.9,.18),'plaster',ac)
            for q in range(3): u1=um+(q-1)*L*.3; B(u1,sd*6.0,1.35,(L*.27,.15,2.5),'dark',(1,1,1)); 
            for q in range(14): # goods: sacks, garlands, fruit, brass
                cc=[(.8,.35,.03),(.75,.55,.05),(.55,.05,.05),(.1,.3,.08),(.7,.66,.5),(.35,.12,.3)][r.integers(6)]; B(um+r.uniform(-.44,.44)*L,sd*r.uniform(5.2,5.8),r.uniform(.3,.9),(r.uniform(.3,.8),.5,r.uniform(.2,.55)),'plain',cc)
            # striped awning
            m=int(L/.55)
            for q in range(m):
                a0=u+L*q/m;a1=u+L*(q+1)/m;P=np.array([st(a0,sd*6.05,3.05),st(a1,sd*6.05,3.05),st(a1,sd*4.35,2.45),st(a0,sd*4.35,2.45)]);P2=np.array([P[3],P[2],P[2]-[0,0,.28],P[3]-[0,0,.28]]);cc=ac if q%2 else (.80,.77,.68);g.add(P,[[0,1,2,3][::-sd]],'cloth',cc);g.add(P2,[[0,1,2,3]],'cloth',cc)
            nm=names[k%len(names)];k+=1; quad(f'sg{k}',st(um,sd*5.95,3.72),L*.82,1.05,sign(nm[0],nm[1],nm[2],(255,240,200),1024,160),STH-sd*math.pi/2,.25)
            fl=int((H-.3)/3.15)
            for f in range(1,fl):
                zz=.3+f*3.15
                B(um,sd*5.75,zz+.12,(L-.3,.9,.14),'plaster',ac);B(um,sd*5.35,zz+1.0,(L-.3,.05,.06),'metal',(.3,.3,.3));[B(um+(q/(L/.3)-.5)*(L-.3),sd*5.35,zz+.6,(.03,.03,.85),'metal',(.3,.3,.3)) for q in range(int(L/.3)+1)]
                for q in range(3): B(um+(q-1)*L*.3,sd*6.05,zz+1.5,(1.15,.12,1.5 if q!=1 else 2.3),'glass' if q!=1 else 'plain',(.10,.22,.25));B(um+(q-1)*L*.3,sd*6.0,zz+2.45,(1.45,.5,.08),'plaster',(.75,.72,.66))
            g.lathe(st(um+1.5,v,H+.7),[(.01,0),(.7,0),(.7,1.2),(.5,1.45),(.01,1.5)],'plain',(.015,.015,.017),n=12); u+=L+r.choice([0,0,1.2])
        for q in range(7): B(-13.5+q*1.9,sd*6.4,1.7,(.45,.55,3.4),'carved',(.8,.72,.6))    # stone pillared arcade by the gate (ref ali00)
        B(-7.6,sd*7.6,3.7,(13.6,3.6,.6),'carved',(.85,.76,.64)); [temple.sala(g,tuple(st(-13+q*1.9,sd*6.3,4.0)),1.5,.8,1.3,'plaster',(.58,.64,.74),STH-sd*math.pi/2) for q in range(7)]
    # marigold strings and mango-leaf torana across the street
    for j,u in enumerate((-88,-70,-52,-34,-18)):
        for q in range(90):
            t=q/89;v=-6+12*t;z=5.6+j%2*.8-1.0*math.sin(t*math.pi); cc=[(.85,.33,.02),(.9,.6,.05)][q//6%2]; g.lathe(st(u,v,z),[(.01,-.10),(.11,0),(.01,.10)],'plain',cc,n=5)
            if q%6==3:P=st(u,v,z-.1);g.add([P,P+[.16*c*0+.14*-s,.14*c,-.42],P-[.14*-s,.14*c,.42]],[[0,1,2]],'plain',(.12,.28,.05) if q%12==3 else (.75,.12,.03))
    for u in(-98,-76,-54,-32): 
        for sd in(1,-1): B(u,sd*4.9,2.6,(.09,.09,5.2),'metal',(.3,.3,.32));B(u,sd*4.5,5.2,(.3,.9,.1),'emit',(1,.85,.6))
    flower_stall(g,st,-87,-69)
    g.build('street')
    for q,(u,v) in enumerate(((-60,4.1),)):pass
    # banner: Alipiri
    g=Geo();[g.box(st(-24,sd*5.,3.6),(.3,.3,7.2),'metal',(.6,.12,.08),rz=STH) for sd in(1,-1)];g.box(st(-24,0,6.75),(.25,10.2,1.75),'plain',(.25,.03,.02),rz=STH);g.build('arch'); quad('ban',st(-24.14,0,6.75),9.9,1.6,sign('అలిపిరి','ALIPIRI  •  STEPS TO TIRUMALA',(150,22,20),(255,214,120),1536,250),STH+math.pi,.35)
    r=np.random.default_rng(8);n=120;who=r.integers(0,NC,n);u0=r.uniform(-100,-4,n);v0=r.uniform(-3.6,3.6,n);d=np.where(r.random(n)<.72,1,-1);sp=r.uniform(.9,1.25,n);idle=r.random(n)<.22;v0[idle]=np.sign(v0[idle])*r.uniform(3.2,4.3,idle.sum());o=r.uniform(0,5,n)
    for k in range(1,n):
        if r.random()<.4 and not idle[k] and not idle[k-1]:u0[k]=u0[k-1]+r.uniform(-.5,.5);d[k]=d[k-1];sp[k]=sp[k-1];v0[k]=np.clip(v0[k-1]+.7,-3.8,3.8)
    who[:3]=[4,0,9];u0[:3]=[-64.,-64.1,-63.6];v0[:3]=[.42,-.38,-1.1];d[:3]=1;sp[:3]=1.12;idle[:3]=False
    clear=(np.abs(v0)<1.9)&(u0<-50)&(u0>-90);clear[:3]=False;v0[clear]=np.sign(v0[clear]+1e-3)*r.uniform(2.3,3.7,clear.sum())
    nr=(u0>-96)&(u0<-62)&(v0>1.); v0[nr]*=-1; v0[3:8]=5.9; u0[3:8]=[-84.5,-81.,-77.5,-74.,-71.]; idle[3:8]=True
    fh=r.uniform(-.4,.4,n); fh[3:8]=math.pi
    def base(f): t=(f-1)/FPS;u=u0+d*sp*t*~idle; return st(u,v0,.06),STH+np.where(idle,-np.sign(v0)*math.pi/2*-1+fh,np.where(d<0,math.pi,0)),d*u+o,idle
    Crowd(library(.02),who,base)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.35,150,(150,38),4.6,(1,.84,.62),.8,horizon=((.86,.88,.92),.10)); haze((.68,.77,.88),150,6000)
    camera([(0,st(-168,-14,58),st(-40,0,4)),(.20,st(-122,-3,24),st(-44,0,4)),(.38,st(-96,.6,5.2),st(-66,2.6,2.4)),(.50,st(-87.5,2.35,1.95),st(-83.2,5.0,1.15)),(.70,st(-79.5,2.3,1.85),st(-74.6,4.9,1.2)),(.82,st(-74,1.3,2.4),st(-58,2.4,3.4)),(1,st(-62,0,4.2),st(-6,0,12))],nf,27,mono=True)
# ---------------------------------------------------------------- 03 - 05 the stairway above Alipiri
ROOF=[(45,110),(250,300),(600,630),(705,735),(840,890),(1010,1060)]
def path_set(cx,cy,d0,d1,N=1000,sharp=5.,R=9000,near=260,dens=1.6,wide=2300,gali=True,lod0=None,seed=10,scale=1.1,rail=True):
    w=way_path(); T=Terrain(cx,cy,R=R,N=N,sharp=sharp,ways=[w,way_up()] if d0<250 else [w]); Stairs(w,d0,d1,roof=[(a,b) for a,b in ROOF if a>=d0-5 and b<=d1+5],rail=rail)
    L1=forest_lib(1)[0];c=lambda x,y:np.hypot(x-cx,y-cy)
    if lod0: forest(T,*lod0[:2],lod0[2],2.0,0,seed+3,scale=.95); q=lambda x,y:np.hypot(x-lod0[0],y-lod0[1])<lod0[2]
    else: q=None
    forest(T,cx,cy,near,dens,1,seed,lib=L1,avoid=q,scale=scale,clear=2.5); forest(T,cx,cy,near*3,.95,1,seed+1,rmin=near,lib=L1,scale=1.25); forest(T,cx,cy,wide,.55,2,seed+2,rmin=near*3,scale=1.5,shape=lambda x,y:y>-3950)
    if gali: p,h=w.at(w.near((5582,-3040))); alipiri_gate(p-[0,0,.3],h+math.pi,1.,6)
    return w,T
def s03(sc,nf):
    w,T=path_set(6010,-3640,0,760,N=1000,sharp=4.4,near=330); alipiri_gate(w.at(6.)[0]-[0,0,.2],w.at(6.)[1]+math.pi); walkers(w,420,15,750,3,vox=.045)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.5,150,(140,46),5.8,(1,.9,.74),.6); haze((.66,.78,.90),450,13000)
    a=lambda d,z,l=0.:w.at(np.array([d]),l)[0][0]+V(0,0,z); up=lambda d,e:a(d+e,0)
    camera([(0,a(190,620,-40),up(190,60)),(.4,a(300,390,-20),up(300,60)),(.75,a(430,170,-5),up(430,62)),(1,a(545,62,-4),up(545,46))],nf,30)
def s04(sc,nf):
    w=way_path();d=655.;p=w.at(d)[0]
    w,T=path_set(p[0],p[1],430,1000,N=1000,sharp=6.2,near=150,wide=1500,dens=1.9,lod0=(p[0],p[1],62),seed=20,scale=1.)
    r=np.random.default_rng(4);who=[0,4,9,6,7,2,13,5,8,1,16,12,3,10,11,14,15,17,18,19]
    d0=np.array([656.4,656.9,655.9,659.6,660.3,663.,663.6,666.5,667.,669,670,653.6,672,674,677,680,683,686,689,651]);ln=np.array([.35,-.45,-1.15,1.3,.6,-.9,-.1,.9,.2,-1.2,.5,1.2,-.5,1.1,-.9,.3,1.2,-.6,.7,-.9])
    who=np.array(who);sp=np.full(20,.62);sp[3:5]=.5;o=r.uniform(0,3,20)
    def base(f): t=(f-1)/FPS;dd=d0+sp*t;P=np.array([w.at(np.array([a]),l)[0][0] for a,l in zip(dd,ln)]);tr=.62;k=(dd-430)/tr;P[:,2]=w.at(dd,0)[0][:,2]*.0+w.at(430+(np.floor(k)+ss(.15,.7,k-np.floor(k)))*tr+tr*.5,0)[0][:,2]+.03;return P,w.at(dd)[1],dd*2.05+o,np.zeros(20,bool)
    Crowd(library(.018,.5,'hero'),who,base,'hero'); walkers(w,130,700,980,6,vox=.03,name='far'); walkers(w,16,645,700,9,up=0.,vox=.02,name='down',lib=library(.02,.0,'dn'),edge=.5) if 0 else None
    P,H=w.at(np.array([676.]),-3.1);water_kiosk(P[0]-[0,0,.1],float(H[0])+math.pi/2+.0,'kiosk'); P,H=w.at(np.array([690.]),3.25);board(P[0],float(H[0])+math.pi,'తిరుమల నడక దారి','FOOTPATH TO TIRUMALA')
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.4,150,(118,44),5.,(1,.88,.68),.7); haze((.64,.77,.86),90,5200)
    a=lambda d,l,z:w.at(np.array([d]),l)[0][0]+V(0,0,z)
    camera([(0,a(653.6,-1.1,.62),a(657.0,-.1,.30)),(.26,a(654.0,-1.4,.85),a(658.4,-.1,.55)),(.5,a(654.0,-2.3,2.7),a(660,.0,.9)),(.75,a(651.5,-1.8,5.6),a(664,.0,.8)),(1,a(652.,.6,9.2),a(676,.0,1.2))],nf,28)
def s05(sc,nf):
    w=way_path();dg=w.near((5582,-3040));p=w.at(dg-190)[0]; print('gali at',dg)
    w,T=path_set(p[0],p[1],dg-620,dg+40,N=1100,sharp=4.6,near=330,wide=2600,seed=30); walkers(w,330,dg-600,dg-5,7,vox=.04)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.3,150,(160,42),4.8,(1,.9,.74),.6,horizon=((.80,.86,.95),.10)); haze((.62,.76,.90),350,8500)
    camera([(0,V(p[0]+300,p[1]-330,p[2]-10),V(p[0]-20,p[1]+10,p[2]-10)),(.5,V(p[0]+215,p[1]-235,p[2]+60),V(p[0]-20,p[1]+55,p[2]+12)),(1,V(p[0]+40,p[1]-260,p[2]+150),V(p[0]-50,p[1]+110,p[2]+30))],nf,27)
# ---------------------------------------------------------------- 06 ghat road
def ghat(sc,shift=0.):
    u,dn=way_up(),way_down(); T=Terrain(170,-1880,R=10000,N=1250,sharp=3.9,ways=[u,dn])
    i0=u.near((300,-2420));road_mesh(u,i0-900,u.L-4,'up');road_mesh(dn,0,2000,'down')
    db=next(d for d in np.arange(i0,u.L,2.) if u.at(d)[0][0]>90 and u.at(d)[0][1]>-1965 and u.at(d)[0][1]<-1870 and math.cos(u.at(d)[1])>.5 and d>i0+900)
    db+=shift; Q=u.at(np.arange(db-40,db+110,4.),-9.)[0][:,:2]; near=lambda x,y:(((np.asarray(x)[...,None]-Q[:,0])**2+(np.asarray(y)[...,None]-Q[:,1])**2).min(-1)<13**2)
    L1=forest_lib(1)[0]; forest(T,150,-1870,760,1.5,1,40,lib=L1,clear=3.2,avoid=near); forest(T,150,-1870,2000,.75,1,41,rmin=760,lib=L1,scale=1.25); forest(T,300,-1900,5200,.35,2,42,rmin=2000,scale=1.7)
    r=np.random.default_rng(3);k=[0];d0=[db];v=[9.];dd=i0-700
    while dd<u.L-950:
        dd+=r.uniform(38,95)
        if abs(dd-db)>26:k.append(int(r.choice([0,1,2,3,4,5,6,7,8],p=[.12,.1,.08,.17,.13,.1,.15,.08,.07])));d0.append(dd);v.append(9.)
    tr=Traffic(u,k,d0,v,np.full(len(k),1.95),1,name='tu'); bus_boards(tr,0)
    dd=np.arange(60,1950,70)+r.uniform(-18,18,27); Traffic(dn,r.integers(0,9,27),dd,np.full(27,9.),np.full(27,-1.8),1,name='td')
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.35,170,(205,50),4.8,(1,.93,.82),.55,horizon=((.78,.86,.97),.10)); haze((.60,.75,.92),500,13000)
    print('bus at',db,u.at(db)[0]); return u,db
def s06(sc,nf):
    u,db=ghat(sc)
    at=lambda t,l,z,ah=0.:u.at(np.array([db+9*t*nf/FPS+ah]),l)[0][0]+V(0,0,z)
    camera([(0,V(60,-1930,1750),V(110,-1835,760)),(.16,V(40,-2010,1420),V(140,-1850,740)),(.35,at(.35,-9.5,6.5,17),at(.35,1.8,1.6,3)),(.47,at(.47,-7.6,3.1,5),at(.47,1.95,1.75,.5)),(.58,at(.58,-7.2,3.3,-10),at(.58,1.95,1.8,1)),(.68,at(.68,-9,8.5,-25),at(.68,1.5,2,12)),(.83,V(-130,-2160,930),V(250,-1830,800)),(1,V(-620,-2560,1120),V(300,-1700,790))],nf,27,mono=True,clear=1.7)
def s06b(sc,nf):
    u,db=ghat(sc,150.)
    at=lambda t,l,z,ah=0.:u.at(np.array([db+9*t*nf/FPS+ah]),l)[0][0]+V(0,0,z)
    camera([(0,at(0,-13,3.6,-9),at(0,1.9,2.0,1)),(.42,at(.42,-14,4.6,-13),at(.42,1.9,2.3,1)),(.70,at(.70,-34,38,-6),at(.70,2,4,2)),(1,at(1,-95,150,-20),at(1,25,10,6))],nf,30,mono=True,clear=1.7)
# ---------------------------------------------------------------- 07 forest dive, northern gorge
def s07(sc,nf):
    T=Terrain(4700,800,R=11000,N=1150,sharp=4.2); L1=forest_lib(1)[0]
    forest(T,4800,800,900,1.9,1,50,lib=L1,scale=1.25); forest(T,4700,800,1900,.95,1,51,rmin=900,lib=L1,scale=1.4); forest(T,4700,800,5200,.4,2,52,rmin=1900,scale=1.8)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.35,140,(150,40),4.4,(1,.9,.74),.6,horizon=((.80,.87,.94),.12)); haze((.70,.80,.88),300,6000,mist=(560,700,.38,.003,900))
    z=lambda x,y,h:V(x,y,float(T.h(V(x),V(y))[0])+h)
    camera([(0,V(6500,1000,1230),V(5400,820,600)),(.38,z(5450,830,210),z(4700,760,60)),(.62,z(5080,800,130),z(4300,760,120)),(1,V(5900,500,1120),V(4100,900,690))],nf,25)
# ---------------------------------------------------------------- 08 misty steps at Mokalla Parvatham (the "knee" hill)
def s08(sc,nf):
    w=way_mok();d=150.;p=w.at(d+60)[0]; T=Terrain(p[0],p[1],R=8000,N=1050,sharp=5.6,ways=[w,way_down()]); Stairs(w,20,560,wet=True,roof=[(330,400)]); road_mesh(way_down(),900,way_down().L-4,'down')
    L1=forest_lib(1)[0]; q=w.at(d+25)[0]; forest(T,q[0],q[1],60,2.,0,60); forest(T,p[0],p[1],300,1.8,1,61,lib=L1,avoid=lambda x,y:np.hypot(x-q[0],y-q[1])<60); forest(T,p[0],p[1],1200,.95,1,62,rmin=300,lib=L1,scale=1.3); forest(T,p[0],p[1],3000,.4,2,63,rmin=1200,scale=1.7)
    walkers(w,64,d+2.5,d+95,12,up=1.,vox=.02,name='n'); walkers(w,120,d+120,550,13,up=.9,vox=.035,name='f')
    r=np.random.default_rng(1);B=boulders();n=70;dd=r.uniform(d-20,d+200,n);sd=r.choice([-1,1],n);P=np.array([w.at(np.array([a]),s*r.uniform(4.,11))[0][0] for a,s in zip(dd,sd)]);P[:,2]=T.h(P[:,0],P[:,1]);scatter('bl',B,P,r.integers(0,6,n),r.uniform(0,6,n),r.uniform(.5,1.8,n))
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.5,60,(75,30),5.2,(1,.84,.62),2.,horizon=((.80,.87,.95),.35)); g=haze((.80,.86,.92),6,900,mist=(p[2]+30,p[2]+130,.55,.0065,80))
    def mv(sc,*a): g.nodes['mistflow'].inputs[1].default_value=(sc.frame_current*.22,sc.frame_current*.10,-sc.frame_current*.03)
    bpy.app.handlers.frame_change_pre.append(mv)
    a=lambda d,l,z:w.at(np.array([d]),l)[0][0]+V(0,0,z)
    camera([(0,a(d-1.5,-.5,1.25),a(d+12,.1,1.5)),(.35,a(d+.3,-.4,1.6),a(d+18,.1,1.9)),(.64,a(d-2,-3,9),a(d+45,0,2.5)),(1,a(d-26,-16,46),a(d+115,0,4))],nf,26)
# ---------------------------------------------------------------- 09 satellite map to 3D terrain (Sentinel-2 + DEM)
def s09(sc,nf):
    N=1500;u=np.linspace(-1,1,N);X,Y=np.meshgrid(2450+u*9600,-900+u*8200);EX=1.45;Z=geo.height(X,Y)*EX
    c=s2col(X,Y);c=np.clip((c-.03)*1.75,0,1)**1.45; lum=c.mean(-1,keepdims=True);c=lum+(c-lum)*1.0; c=c*np.array([1.06,1.05,.86]);i=np.arange(N*(N-1)).reshape(N-1,N)[:,:-1].ravel()
    m=NT('sat');m.base(m.attr('Col').outputs[0]);m.set(Roughness=.95,Specular_IOR_Level=.05)
    mesh('sat',np.stack([X,Y,Z],-1),np.stack([i,i+1,i+N+1,i+N],1),[m.mat],None,np.clip(c,0,1).reshape(-1,3),True)
    def line(nm,c,col,w,a,b):
        c=densify(c,25.);z=(geo.height(c[:,0],c[:,1])+14)*EX;P=np.c_[c,z];t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;Nn=np.c_[-t[:,1],t[:,0],np.zeros(len(t))]*w;n=len(P);k=np.arange(n-1);pr=np.linspace(a,b,n)
        m=NT('ln'+nm);e=m.n('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=1.6;tr=m.n('ShaderNodeBsdfTransparent');mx=m.n('ShaderNodeMixShader');th=m.math('LESS_THAN',m.attr('pr').outputs[2],0.);th.node.name='th';m.l(th,mx.inputs[0]);m.l(tr.outputs[0],mx.inputs[1]);m.l(e.outputs[0],mx.inputs[2]);m.l(mx.outputs[0],m.out.inputs[0])
        o=mesh(nm,np.r_[P+Nn,P-Nn],np.stack([k,k+n,k+n+1,k+1],1),[m.mat],attrs=dict(pr=np.r_[pr,pr]));o.visible_shadow=False;return m.mat
    ms=[line('foot',np.r_[way_path().P[:,:2],way_down().P[::-1][:0,:2]],(1,.62,.10),20,0,.62),line('foot2',way_mok().P[:,:2],(1,.62,.10),20,.72,1.),line('road',way_up().P[:,:2],(.95,.95,.95),11,0,1.)]
    FG=[c for s,c in geo.lines(lambda s:(s['name'] or '').startswith('First Ghat'))]; g0=min(FG,key=lambda c:min(np.hypot(*(c[0]-[823,-1858])),np.hypot(*(c[-1]-[823,-1858])))+(0 if len(c)*0+max(np.hypot(*(c[0]-[823,-1858])),np.hypot(*(c[-1]-[823,-1858])))>1500 else 1e5))
    e=way_path().P[-1,:2]; g0=densify(g0 if np.hypot(*(g0[0]-[823,-1858]))>np.hypot(*(g0[-1]-[823,-1858])) else g0[::-1],15.); j=int(np.argmin(np.hypot(*(g0-e).T))); ms.append(line('foot3',np.r_[[e],g0[j:]],(1,.62,.10),20,.62,.72))
    def up(sc,*a):
        t=ss(20,105,sc.frame_current)*1.02
        for q in ms:q.node_tree.nodes['th'].inputs[1].default_value=t
    bpy.app.handlers.frame_change_pre.append(up)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.1,150,(128,34),5.,(1,.90,.74),.5,horizon=((.72,.80,.90),.12)); haze((.66,.76,.88),21000,30000)
    f=lambda lon,lat,dz=60:(lambda x,y:V(x,y,float(geo.height(x,y))*EX+dz))(*[float(q) for q in geo.ll(lon,lat)])
    TRACK.update(tirupati=f(79.4203,13.6296),alipiri=f(79.4047,13.6470),tirumala=f(79.34726,13.68323),hills=f(79.400,13.690,300))
    camera([(0,V(4150,-3600,15000),V(4150,-2700,0)),(.34,V(4150,-5000,13600),V(4100,-2800,0)),(.70,V(5600,-10300,8600),V(3100,-2400,400)),(1,V(3300,-7000,4900),V(900,-1300,650))],nf,38,mono=True)
# ---------------------------------------------------------------- 10 Akasa Ganga
AG=V(*[float(q) for q in geo.ll(79.34096,13.70622)])
def s10(sc,nf):
    zb=float(geo.height(*AG))-14; H=19.; ang=math.radians(205) # fall faces SSW, open side toward camera
    ca,sa=math.cos(ang),math.sin(ang); loc=lambda x,y:((x-AG[0])*ca+(y-AG[1])*sa,-(x-AG[0])*sa+(y-AG[1])*ca)   # a = out of the face, b = along it
    W=lambda a,b,z:np.stack(np.broadcast_arrays(AG[0]+np.asarray(a)*ca-np.asarray(b)*sa,AG[1]+np.asarray(a)*sa+np.asarray(b)*ca,zb+np.asarray(z)),-1).astype('f8')
    def ex(x,y,z):
        a,b=loc(x,y); ab=np.abs(b); k=np.exp(-(np.hypot(a*.8,b*.8)/130)**4); curve=(ab/34)**2*16   # horseshoe alcove
        up=zb+H+2+ss(0,70,-a)*16+fbm(x,y,30,3,2)*2.5*ss(3,15,-a)+ss(20,70,ab)*8; fl=zb-.5-np.clip(a,0,90)*.10+ss(9,40,ab-np.clip(a,0,60)*.12)*(17+.1*np.clip(a,0,99))+fbm(x,y,12,3,4)*1.1*ss(4,14,ab); f=ss(curve-2.6,curve-3.2,a) if 0 else 1-ss(-3.4,-2.2,a-curve)
        return z+(fl+(up-fl)*f-z)*k
    T=Terrain(*AG,R=7000,N=1100,sharp=6.3,extra=ex)
    # rock amphitheatre wall with bedding, over-lapping the terrain step
    b=np.linspace(-46,46,520);h=np.linspace(-2.5,H+2.6,170);B,HH=np.meshgrid(b,h);cur=(np.abs(B)/34)**2*16
    bed=strata(B,HH*0+B*.2,HH*.8,7); lip=-1.1*ss(H-1.5,H+2.4,HH); A=cur-1.9+bed*1.15+fbm(B,HH,11,4,3)*1.9+fbm(B,HH*.35,3.2,2,13)*.5+lip-np.exp(-(B/2.6)**2)*1.1+(1-ss(0,5,HH))*1.2
    P=W(A,B,HH); i=np.arange(520*169).reshape(169,520)[:,:-1].ravel(); wet=np.exp(-(B/4.6)**2); n=noise(HH*3+B*.2,B*.1,1.,5)[...,None]; moss=ss(.05,.5,fbm(B,HH,5,3,31)+.25*(HH/H-.5))[...,None]
    C=np.array([1.02,.84,.80])*(1+.30*n)*(1+.35*noise(B,HH*3,7.,9))[...,None]; C=C*(1-.62*wet[...,None]); C=C*(1-moss*.8)+moss*.8*np.array([.30,.48,.14]); mesh('wall',P,np.stack([i,i+1,i+521,i+520],1)[:,::1],[MAT('rock')],None,C.reshape(-1,3),True)
    a0=float(A[150,260]); Falls([(W(a0+.3,0,H+.2),W(1.15,0,0)-W(0,0,0),H*.52,1.05),(W(a0+1.5,.1,H*.49),W(1.0,.22,0)-W(0,0,0),H*.49,1.5)],9000,.030,0,1.15)
    r=np.random.default_rng(2);BL=boulders(3);n=900;a=r.uniform(1.5,62,n);bb=r.normal(0,1,n)*(4.5+a*.13);P=W(a+1,bb,0);P[:,2]=T.h(P[:,0],P[:,1]);keep=~((np.abs(bb)<1.0)&(a>6))&~((bb<-4.8)&(a<20)&(bb>-22));scatter('bo',BL,P[keep],r.integers(0,6,n)[keep],r.uniform(0,6,n)[keep],(.3+1.5*r.random(n)[keep]**3))
    g=Geo();aa=np.linspace(-1,75,60);ww=1.8+1.6*np.exp(-((aa-5)/4)**2)+.5*np.sin(aa*.6);c0=.9*np.sin(aa*.16);L=W(aa,c0-ww,0);R=W(aa,c0+ww,0);zz=T.h(L[:,0]*.5+R[:,0]*.5,L[:,1]*.5+R[:,1]*.5)+.42;L[:,2]=zz;R[:,2]=zz;k=np.arange(59);g.add(np.r_[L,R],np.stack([k,k+1,k+61,k+60],1),'water')
    q=r.uniform(-34,34,420);hh=r.uniform(3,H+1,420);kk=(np.abs(q)>2.6);ii=np.clip(((hh+2.5)/(H+5.1)*169).astype(int),0,169);jj=((q+46)/92*519).astype(int);scatter('ferns',forest_lib(1)[0],W(A[ii,jj]+.1,q,hh)[kk],r.choice([9,10],kk.sum()),r.uniform(0,6,kk.sum()),r.uniform(.18,.5,kk.sum()))
    # masonry viewing platform with bathers' railing at the foot of the fall, as in the reference photograph
    g.box(W(9,-12,1.0),(14,13,3.2),'stone',(.9,.84,.76),rz=ang); g.box(W(9,-12,2.66),(14.4,13.4,.16),'steps',(.9,.85,.78),rz=ang)
    for q in range(17):g.box(W(15.9,-5.8-q*.78,3.2),(.06,.06,1.),'metal',(.5,.52,.54),rz=ang)
    for z in(3.7,3.3):g.box(W(15.9,-12,z),(.06,13,.06),'metal',(.5,.52,.54),rz=ang)
    for q in range(16):
        g.box(W(17.+q*.55,-15,2.4-q*.24),(.6,3.,.5),'steps',(.9,.85,.78),rz=ang)
    g.build('ag'); n=46;who=r.integers(0,NC,n);a=r.uniform(3.2,15.3,n);bb=r.uniform(-18,-6.2,n);hd=ang+math.pi-.4+r.uniform(-.7,.7,n);PP=W(a,bb,2.74); Crowd(library(.025),who,lambda f:(PP,hd,a*0,np.ones(n,bool)))
    forest(T,AG[0],AG[1],85,2.3,0,70,avoid=lambda x,y:(lambda a,b:((a>-1)&(a<75)&(np.abs(b)<5+a*.10))|((a>-3)&(a<26)&(b<-3)&(b>-22))|(np.abs(a-(np.abs(b)/34)**2*16)<2.5))(*loc(x,y)),scale=.9)
    L1=forest_lib(1)[0];forest(T,AG[0],AG[1],420,1.7,1,71,rmin=85,lib=L1,scale=1.15);forest(T,AG[0],AG[1],1800,.8,1,72,rmin=420,lib=L1,scale=1.35);forest(T,AG[0],AG[1],4500,.35,2,73,rmin=1800,scale=1.7)
    world('kloofendal_overcast_puresky.hdr',1.0,0,(215,48),3.6,(1,.93,.80),1.6,tint=(.86,.94,1.05),horizon=((.62,.68,.74),.25)); haze((.60,.67,.73),35,2600,mist=(zb+60,zb+190,.28,.006,260))
    camera([(0,W(430,-60,250),W(40,0,10)),(.30,W(215,-52,120),W(10,0,10)),(.58,W(74,-27,35),W(2,0,10)),(.80,W(42,-11,15),W(0,0,10)),(1,W(31,2,9.5),W(0,-.5,9.8))],nf,27)
# ---------------------------------------------------------------- 10b Papavinasanam: carved spouts below the reservoir
PV=V(*[float(q) for q in geo.ll(79.34385,13.72016)])
def s10b(sc,nf):
    z0=float(geo.height(*PV));fl=lambda x,y:np.hypot(x-PV[0],y-PV[1])-24; T=Terrain(*PV,R=6000,N=900,sharp=6.4,flats=[(fl,z0,45)]); ang=math.radians(60);ca,sa=math.cos(ang),math.sin(ang)
    W=lambda a,b,z:np.stack(np.broadcast_arrays(PV[0]+np.asarray(a)*ca-np.asarray(b)*sa,PV[1]+np.asarray(a)*sa+np.asarray(b)*ca,z0+np.asarray(z)),-1).astype('f8')   # a toward camera
    g=Geo();B=lambda a,b,z,d,m,c=(1,1,1):g.box(W(a,b,z),d,m,c,rz=ang)
    B(-1.2,0,2.6,(2.4,21,5.6),'plaster',(.58,.49,.38));B(-1.1,0,5.5,(2.9,21.6,.35),'plaster',(.86,.82,.7));B(-.2,0,5.95,(.3,21.4,.6),'plaster',(.85,.55,.15))
    B(4,0,-.05,(9,22,.3),'wetsteps',(.9,.9,.9));B(8.6,0,.25,(.4,22,.7),'plaster',(.8,.55,.2));B(14,0,-.12,(11,26,.3),'pave',(.9,.86,.8)); [B(a,11.2,1.3,(.1,.1,2.6),'metal',(.5,.5,.5)) for a in(0,3,6,8)]
    S=[]
    for k in range(9):
        b=-8.8+k*2.2; B(.05,b,3.55,(.5,.95,1.2),'carved',(.8,.66,.5))
        for q in range(7): t=q/6;rr=.36-.13*t; B(.3+t*1.05,b,3.62+.42*math.sin(t*2.6)-.55*t*t,(.34,rr*1.5,rr*1.7),'carved',(.86*(1-.3*t),.62*(1-.3*t),.38))   # curved makara spout (ref papa01)
        S.append((W(1.42,b,3.22),W(1.25,0,-.1)-W(0,0,0),3.1,.20)); g.box(W(.02,b,1.5),(.06,1.1,3.0),'plaster',(.35,.45,.36),rz=ang)
    quad('pv',W(.16,0,4.95),6.5,.78,sign('పాపవినాశనం','PAPAVINASANAM',(120,24,22),(255,224,150),1400,168),ang,.2); g.build('pv'); Falls(S,5200,.017,1,.9,2)
    r=np.random.default_rng(6);who=[];P=[];H=[]
    for k in range(9):
        if k in(1,5):continue
        who.append([2,15,12,8,0,13,16,2,7][k]);P.append(W(2.55+r.uniform(-.1,.15),-8.8+k*2.2+r.uniform(-.15,.15),.1));H.append(ang+r.choice([0,math.pi])+r.uniform(-.4,.4))
    for k in range(22):who.append(int(r.integers(0,NC)));P.append(W(r.uniform(4.6,8.),r.uniform(-10,10),.1));H.append(ang+math.pi+r.uniform(-.6,.6))
    P=np.array(P);H=np.array(H);Crowd(library(.018),who,lambda f:(P,H,H*0,np.ones(len(H),bool)))
    forest(T,*PV,70,2.2,0,80,rmin=13,avoid=lambda x,y:((x-PV[0])*ca+(y-PV[1])*sa>-3)&(np.hypot(x-PV[0],y-PV[1])<44)&(np.abs(-(x-PV[0])*sa+(y-PV[1])*ca)<19));L1=forest_lib(1)[0];forest(T,*PV,420,1.7,1,81,rmin=70,lib=L1,scale=1.15);forest(T,*PV,3000,.5,2,82,rmin=420,scale=1.7)
    world('sunflowers_puresky.hdr',1.3,40,(95,42),4.4,(1,.90,.74),1.,horizon=((.72,.78,.80),.2));haze((.66,.74,.78),30,2200)
    camera([(0,W(21,-15,9.5),W(0,-1,3.6)),(.5,W(15.5,-8.,6.2),W(0,-.5,3.1)),(1,W(11.3,-2.2,4.2),W(0,.8,2.9))],nf,26)
# ---------------------------------------------------------------- 11-13 Tirumala
SIL=V(*[float(q) for q in geo.ll(79.34084,13.68686)])
def tirumala(cx,cy,N=1150,sharp=4.3,near=650,sil=False,crowd=420,det=420,vox=.03,seed=90,r1=700,plaza=True,night=False,fest=True,queue=False):
    Z=temple.Z0
    def fd(x,y): a,b=wt(x,y); return np.hypot(np.maximum(np.abs(a-70)-175,0),np.maximum(np.abs(b-20)-165,0))-5
    pk=V(71.,122.)
    def ex(x,y,z):
        q=np.maximum(np.abs((x-pk[0])*.985-(y-pk[1])*.17)-20,np.abs((x-pk[0])*.17+(y-pk[1])*.985)-58); return np.where(q<1.5,np.minimum(z,Z-4.),z)
    T=Terrain(cx,cy,R=9000,N=N,sharp=sharp,green=1.3,flats=[(fd,Z,130)]+([(lambda x,y:np.hypot(x-SIL[0],y-SIL[1])-36,931.5,60)] if sil else []),extra=ex); temple.build()
    Zq=lambda x,y:T.h(np.asarray(x,'f8'),np.asarray(y,'f8')); pl=lambda m:(lambda a,b:(-45<a<118 and -62<b<48) or (80<a<262 and -42<b<58))(*[float(q) for q in wt(*m)])
    pu=lambda m:abs(m[0]-71)<34 and abs(m[1]-122)<74
    if queue:
        import qline;pl0=pl;pl=lambda m:pl0(m) or qline.yard(*[float(q) for q in wt(*m)])
    import tirtham
    ED=tirtham.town(Zq,lambda m:np.hypot(*m)<near and not pl(m) and not pu(m) and not (sil and np.hypot(m[0]-SIL[0],m[1]-SIL[1])<190),lambda m:np.hypot(m[0]-60,m[1]-20),night=night); town_roads(Zq,lambda c:np.hypot(*c)<near+80 and not pl(c) and not pu(c))
    pushkarini(Z)
    if fest: import festive;festive.dress(night);festive.plaza(night)
    g=Geo();                                                   # brick-paved front plaza with red bands (ref gop10), and mada-street paving
    def R(a0,a1,b0,b1,z,mat,col): P=np.array([tw(a0,b0,z),tw(a1,b0,z),tw(a1,b1,z),tw(a0,b1,z)]);g.add(P,[[0,1,2,3]],mat,col)
    R(-62,118,-62,64,.10,'pave',(.86,.84,.81));R(118,262,-44,60,.10,'pave',(1.06,.96,.82))
    for b in(-10.9,10.9): R(112,262,b-.45,b+.45,.13,'pave',(.86,.22,.13));R(112,262,b-.75,b-.5,.128,'pave',(1.25,1.2,1.1));R(112,262,b+.5,b+.75,.128,'pave',(1.25,1.2,1.1))
    for a in range(125,262,22): R(a-.7,a+.7,-44,60,.125,'pave',(.86,.34,.20))
    R(112,262,-1.6,1.6,.135,'pave',(.74,.66,.64))
    for s in(-1,1):   # lamp masts and flag poles lining the approach
        for a in range(122,262,18):
            p=tw(a,s*21,0);g.box(p+[0,0,4.5],(.16,.16,9.),'metal',(.55,.5,.4));g.box(p+[0,0,9.],(.5,1.6,.16),'emit',(1,.86,.62));g.lathe(p,[(.5,0),(.5,.6),(.2,.8),(.01,.81)],'granite',(.9,.85,.75),n=10)
            q=tw(a+9,s*21,0);g.box(q+[0,0,4.],(.07,.07,8.),'goldpaint',(1,1,1));g.add([q+[0,0,7.9],q+[0,0,6.3],q+[-.3,s*2.4,6.9]],[[0,1,2]],'cloth',(.80,.30,.02));g.add([q+[.01,0,7.9],q+[.01,0,6.3],q+[-.29,s*2.4,6.9]],[[2,1,0]],'cloth',(.80,.30,.02))
    Q0=np.array([[42,66],[83,63],[100,180],[60,182]],'f8');cq=Q0.mean(0);A_=cq+(Q0-cq)*1.30;B_=cq+(Q0-cq)*[2.1,1.5]
    for k in range(4): j=(k+1)%4;g.add([[*A_[k],Z+.11],[*B_[k],Z+.11],[*B_[j],Z+.11],[*A_[j],Z+.11]],[[0,1,2,3]],'pave',(.86,.84,.80))
    g.build('plaza')
    av=mask_avoid(-900,900,-900,900,3,([tw([-112,8,8,-112],[-136,-136,-56,-56])[:,:2]] if queue else [])+[tw([-64,265,265,-64],[-64,-46,64,64])[:,:2],[(36,60),(106,60),(106,186),(36,186)]]);L1=forest_lib(1)[0]
    tirtham.grounds(Z,Zq,av)
    if fest: import mela;mela.tirumala_fest(night,ED,queue,vox)
    near_sil=lambda x,y:np.hypot(x-SIL[0],y-SIL[1])<62
    forest(T,0,0,300,2.2,1,seed+7,rmin=60,lib=L1,avoid=lambda x,y:av(x,y)|(near_sil(x,y)&bool(sil)),scale=.75); forest(T,0,0,r1,1.5,1,seed,lib=L1,avoid=lambda x,y:av(x,y)|(near_sil(x,y)&bool(sil)),scale=.95); forest(T,-200,0,2300,.85,1,seed+1,lib=L1,avoid=lambda x,y:av(x,y)|(np.hypot(x,y)<r1)|(near_sil(x,y)&bool(sil)),scale=1.25); forest(T,-500,0,5200,.35,2,seed+2,rmin=2400,scale=1.8)
    cl=lib_coll('palms');r=np.random.default_rng(4);[palm(r).build(f'pm{i}',coll=cl) for i in range(3)];n=420;x=r.uniform(-380,420,n);y=r.uniform(-330,330,n);k=~av(x,y);scatter('palms',cl,np.c_[x,y,Zq(x,y)][k],r.integers(0,3,n)[k],r.uniform(0,6,n)[k],r.uniform(.8,1.2,n)[k])
    if sil: silathoranam((SIL[0],SIL[1],float(Zq(V(SIL[0]),V(SIL[1]))[0])-.2),sil)
    if crowd:
        n=crowd;who=r.integers(0,NC,n);a0=r.uniform(112,250,n)**1.;a0=112+(a0-112)**1.0;b0=r.normal(0,1,n)*15;b0=np.where(np.abs(b0)>10.6,r.uniform(-10.2,10.2,n),b0);hd=np.where(r.random(n)<.62,math.pi,0)+r.normal(0,.35,n);sp=r.uniform(.75,1.15,n);idle=r.random(n)<.34;hd[idle]=math.pi+r.normal(0,.5,idle.sum());o=r.uniform(0,5,n)
        who[idle]=r.choice([2,6,0,13,15,15,13,10,3,7],idle.sum())
        for k in range(1,n):
            if r.random()<.5:a0[k]=a0[k-1]+r.uniform(-1,1);b0[k]=b0[k-1]+r.choice([-.75,.75]);hd[k]=hd[k-1];sp[k]=sp[k-1];idle[k]=idle[k-1]
        a0=np.maximum(a0,np.where(np.abs(b0)<12,110.5,101))
        if fest:
            import mela;k=mela.free(a0,b0);a0,b0,hd,sp,idle,o,who=[q[k] for q in(a0,b0,hd,sp,idle,o,who)]
            if mela.CLEAR: idle=idle|np.array([any(abs(y-Y)<R and abs(x-X)<9 for X,Y,R in mela.CLEAR) for x,y in zip(a0,b0)])
        T0_=__import__('mela').T0[0] if fest else 0
        def base(f): t=(f-1+T0_)/FPS;a=a0+np.cos(hd)*sp*t*~idle;b=b0+np.sin(hd)*sp*t*~idle;a=np.where((a<109)&(np.abs(b)<13),109,a);return tw(a,b,.14),hd+temple.ANG,sp*t+o,idle
        Crowd(library(vox),who,base)
        m=170;wh=r.integers(0,NC,m);ss_=r.uniform(-1,1,m);a1=r.uniform(95.5,97.,m);b1=np.where(ss_>0,13.5+ss_*23,-13.5+ss_*23);Crowd(library(.04,0,'q'),wh,lambda f,a1=a1,b1=b1,ss_=ss_,m=m:(tw(a1,b1,.1),temple.ANG-np.sign(ss_)*math.pi/2,a1*0+(f/FPS)*0,np.ones(m,bool)),'queue')
        m=90;wh=r.integers(0,NC,m);u=r.uniform(0,1,m);p=V(41,70)+np.outer(u,V(17,106))+np.c_[r.uniform(-9,-4,m),r.uniform(-1,1,m)];Crowd(library(.04,0,'q2'),wh,lambda f,p=p,u=u,m=m:(np.c_[p,np.full(m,Z+.14)],u*6.28,u*0,np.ones(m,bool)),'tank')
    return T
GOLD=dict(hdr='belfast_sunset_puresky.hdr')
def golden(sunaz=70,el=20,s=5.2): world('kloofendal_48d_partly_cloudy_puresky.hdr',1.35,200,(sunaz,el),s*1.1,(1,.83,.62),.9,tint=(.90,.98,1.12),horizon=((.80,.84,.90),.20)); haze((.66,.75,.86),350,11000,mist=(900,990,.0))
def s11(sc,nf):
    T=tirumala(-330,200,N=1250,sharp=3.9,near=800,sil=math.radians(118),crowd=300,det=520,vox=.045); z=float(T.h(V(SIL[0]),V(SIL[1]))[0])
    L0=forest(T,SIL[0],SIL[1],60,1.5,0,97,rmin=17,avoid=lambda x,y:(lambda a,b:(a>-9)&(a<50)&(np.abs(b)<24))((x-SIL[0])*math.cos(math.radians(208))+(y-SIL[1])*math.sin(math.radians(208)),-(x-SIL[0])*math.sin(math.radians(208))+(y-SIL[1])*math.cos(math.radians(208))),scale=.8)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.5,200,(158,36),5.2,(1,.80,.56),.8,tint=(.90,.98,1.14),horizon=((.68,.79,.94),.13)); haze((.62,.74,.90),450,12000)
    c,s=math.cos(math.radians(208)),math.sin(math.radians(208)); W=lambda a,b,h:V(SIL[0]+a*c-b*s,SIL[1]+a*s+b*c,z+h)
    camera([(0,W(16,-4,2.5),W(0,.5,4.4)),(.24,W(14.5,-1,3.4),W(0,.3,4.6)),(.40,W(24,4,15),W(-30,0,8)),(.62,V(-600,345,1010),V(-60,40,870)),(1,V(-215,150,912),V(60,10,856))],nf,27,mono=True,clear=1.5)
def mk(sc,nf):            # festival market: the drone sinks past the candy and balloon sellers to the toy shop, rests on the pleading children, then draws back and up
    import mela;A,B=141.7,-27.;mela.HEROSHOP[0]=(A,B);P=lambda x,y,z=0:tw(A+x,B+y,z)
    mela.CLEAR[:]=[(A-.2,B+1.1,2.3),(A+3.7,B+1.9,2.3),(A-3.4,B+1.4,1.6)]+[(A+1.+1.15*k,B+3.9+.75*k,1.75) for k in range(7)]
    T=tirumala(150,0,N=1150,sharp=4.6,near=620,crowd=900,det=480,vox=.022); golden(46,30,4.9);mela.heroshop()
    mela.lamp(P(0,-.5,2.4),60,(1,.84,.62),.5)
    camera([(0,tw(226,16,40),tw(160,-16,2)),(.20,P(17,16,10),P(5,2,1.5)),(.34,P(8.0,8.4,2.7),P(3.7,1.8,1.55)),(.44,P(4.0,6.4,2.05),P(2.0,1.0,1.5)),(.54,P(1.25,4.9,1.80),P(-.25,0,1.52)),(.71,P(.50,3.75,1.66),P(-.42,.2,1.36)),(.81,P(4.0,7.6,4.6),P(.3,0,1.6)),(1,tw(222,14,52),tw(110,-8,0))],nf,33,mono=True,clear=-50)
def s12a(sc,nf):          # low glide over Swami Pushkarini toward the central mandapam
    T=tirumala(75,110,N=1150,sharp=4.6,near=620,crowd=500,det=480,vox=.022); golden(60,26,4.8)
    camera([(0,V(88,172,854.4),V(70,118,855.4)),(.5,V(82,156,853.7),V(69,112,855.8)),(1,V(80,143,853.9),V(62,92,857.0))],nf,26,mono=True,clear=-50)
def s12(sc,nf):
    T=tirumala(120,60,N=1150,sharp=4.6,near=620,crowd=800,det=480,vox=.022); golden(60,26,4.8)
    camera([(0,V(150,300,905),V(62,110,852)),(.25,V(118,178,872),V(74,92,853)),(.48,tw(150,34,13.5),tw(128,4,2.)),(.66,tw(168,8,3.6),tw(125,-2,3.)),(1,tw(196,2,62),tw(128,0,0))],nf,27)
WALKIN=[(154-1.0*k,max(0,4.6-.13*k),1.25) for k in range(64)]     # the camera's path to the doorway, shared by s13b and si1
def s13b(sc,nf):          # ground-level walk up to the main gopuram
    import mela;mela.CLEAR[:]=WALKIN
    T=tirumala(110,0,N=1150,sharp=4.6,near=620,crowd=900,det=480,vox=.022); golden(46,27,4.7)
    camera([(0,tw(152,4.5,2.3),tw(60,0,9.5)),(.55,tw(131,1.2,2.5),tw(60,0,9.5)),(1,tw(119,0,2.7),tw(60,0,9.5))],nf,26,mono=True)
def s13c(sc,nf):          # arc around the golden Ananda Nilayam Vimana
    T=tirumala(20,0,N=1150,sharp=4.6,near=620,crowd=500,det=480,vox=.022); golden(46,27,4.7)
    camera([(0,tw(33,-21,24),tw(0,0,8.2)),(.5,tw(25,1,18),tw(0,0,8.4)),(1,tw(15,17,15.5),tw(0,0,8.8))],nf,34,mono=True)
def s13(sc,nf):
    T=tirumala(90,10,N=1200,sharp=4.6,near=620,crowd=900,det=480,vox=.022); golden(46,27,4.7)
    camera([(0,tw(330,0,88),tw(40,0,12)),(.28,tw(228,0,50),tw(45,0,11)),(.55,tw(166,0,31),tw(52,0,11.)),(.77,tw(146,0,29.0),tw(56,0,11.6)),(.88,tw(143.5,0,28.5),tw(56,0,11.7)),(1,tw(152,0,31.0),tw(56,0,12.0))],nf,33)
# ---------------------------------------------------------------- pilgrim life indoors (see interior.py)
def indoor(sun=(118,30),strength=1.0,e=4.2):
    world('kloofendal_48d_partly_cloudy_puresky.hdr',strength,0,sun,e,(1,.86,.66),1.2,horizon=((.95,.90,.80),.2)); bpy.context.scene.cycles.max_bounces=6; bpy.context.scene.cycles.diffuse_bounces=3
def walk_row(n,x0,x1,ys,seed,who=None,vox=.022,idle=.15):
    r=np.random.default_rng(seed);w=r.integers(0,NC,n) if who is None else r.choice(who,n);u0=r.uniform(x0,x1,n);v0=r.choice(ys,n)+r.uniform(-.25,.25,n);d=r.choice([-1,1],n);sp=r.uniform(.7,1.05,n);idl=r.random(n)<idle;o=r.uniform(0,5,n)
    for _ in range(60):      # keep people apart
        D=np.hypot(u0[:,None]-u0,(v0[:,None]-v0)*1.6)+np.eye(n)*9;q=D.min(1).argmin()
        if D.min()>.8:break
        u0[q]=r.uniform(x0,x1)
    def base(f): t=(f-1)/FPS;u=u0+d*sp*t*~idl;P=np.c_[u,v0,np.zeros(n)];return P,np.where(d<0,math.pi,0.),d*u+o,idl
    return Crowd(library(vox),w,base,name=f'walk{seed}')
def sm(sc,nf):          # Kalyanakatta: pilgrims offer their hair
    from interior import hall,Seated,area,garland,figs
    L=46;g=hall(L,6.6,4.6); r=np.random.default_rng(21)
    for y in(1,-1):
        g.box((L/2,y*5.55,.25),(L,1.25,.5),'granite',(.95,.92,.88)); g.box((L/2,y*5.55,.515),(L+.02,1.32,.05),'pave',(.62,.60,.58)); g.box((L/2,y*3.55,.012),(L,.34,.03),'metal',(.35,.36,.38))
    n=int((L-4)/1.45);xs=3+np.arange(n)*1.45
    for y in(1,-1):
        for x in xs:          # steel bucket, mug, hair offered on the floor
            b=(x+.50,y*4.22,0);g.lathe(b,[(.01,.01),(.10,.01),(.14,.25),(.15,.255),(.135,.25),(.125,.20),(.01,.20)],'metal',(.72,.73,.75),n=18);g.lathe((b[0]+.24,b[1]+.06,0),[(.01,.005),(.05,.005),(.055,.11),(.05,.11),(.045,.02),(.01,.02)],'goldpaint',(.8,.6,.35),n=12)
            for q in range(90 if x<13 else 16):      # cut locks: thin curved strands
                h0=np.array([x+r.normal(0,.17),y*(3.97+r.normal(0,.085)),.006+abs(r.normal(0,.008))]);an=r.uniform(0,6.28);cv=r.uniform(-9,9);ln=r.uniform(.03,.075);wd=r.uniform(.0025,.006)*(1 if x<13 else 2.2);pt=[]
                for w_ in range(5): an+=cv*ln/4;h0=h0+[math.cos(an)*ln/4,math.sin(an)*ln/4,.002*math.sin(w_*1.5)];nn=np.array([-math.sin(an),math.cos(an),.3])*wd;pt+=[h0-nn,h0+nn]
                g.add(np.array(pt),[[w_*2,w_*2+1,w_*2+3,w_*2+2] for w_ in range(4)],'plain',(.022,.017,.014))
    for k in range(6): garland(g,(3+k*8,-6.2,4.1),(3+k*8,6.2,4.1),.5,70)
    g.build('hall'); quad('kk',(13,0,3.72),5.6,.95,sign('కళ్యాణకట్ట','KALYANAKATTA',(150,22,20),(255,214,120),1400,240),math.pi,.45)
    W1=c('f0ede2');B=[dict(kind='pants',a=W1,b=c('3b4250'),skin=0),dict(kind='pants',a=c('e6e2d2'),b=c('5a4a38'),skin=1,haircol=GREY),dict(kind='pants',a=c('dfe6ea'),b=c('2c3038'),skin=3)]
    Q=[dict(kind='dhoti',a=WHITE,b=c('efe9da'),skin=0,ton='half'),dict(kind='dhoti',a=WHITE,b=c('e39a1f'),skin=3,ton='half'),dict(kind='pants',a=c('3f6fa8'),b=c('8a7a5c'),skin=1,ton='short'),dict(kind='pants',a=c('c4482a'),b=c('2c3038'),skin=2,ton='half',h=.74),dict(kind='dhoti',a=WHITE,b=c('f3efe2'),skin=1,ton='bald'),dict(kind='salwar',a=c('1c8a80'),b=c('e6c34a'),skin=2,ton='half',h=.9)]
    P=np.array([(x,y*4.98,0) for y in(1,-1) for x in xs]);R=np.array([-y*math.pi/2 for y in(1,-1) for x in xs]);m=len(P);ib=r.integers(0,3,m);iq=r.integers(0,6,m);iq[:4]=[0,2,1,3];h=np.array([q.get('h',1.) for q in Q])[iq]
    Seated('barb','barber',B,ib,P,R,.018,60,1); P2=P.copy();P2[:,1]-=np.sign(P[:,1])*.83;P2[:,2]=(1-h)*.55; Seated('tons','tonsure',Q,iq,P2,R+math.pi,.018,110,2)
    walk_row(26,14,44,(-1.5,-.5,.5,1.5),31,who=[2,8,12,15,2,15,1,4,13,0,3],idle=.2)
    indoor((140,32),1.1); [area((8+k*13,0,4.3),(11,5),620) for k in range(4)]; area((3.5,.4,3.3),(4,2),150,(1,.93,.82),(-.75,0,0))
    camera([(0,V(1.6,2.1,1.35),V(3.35,4.5,.86)),(.38,V(3.6,2.0,1.30),V(5.1,4.5,.88)),(.70,V(5.6,1.0,1.75),V(12.5,2.8,1.05)),(1,V(7.4,0,2.45),V(22,0,1.3))],nf,27,mono=True)
def sl(sc,nf):          # Srivari laddu prasadam: macro to the counters
    from interior import hall,Seated,area,garland,laddu_lib,tray
    L=34;g=hall(L,7,4.6,wall=(.84,.76,.60)); r=np.random.default_rng(33)
    yc=1.9; g.box((L/2,yc,.50),(L-2,.9,1.0),'steps',(.90,.84,.74)); g.box((L/2,yc,1.02),(L-1.9,1.05,.05),'metal',(.72,.73,.75)); g.box((L/2,yc-.53,.93),(L-2,.03,.14),'goldpaint',(1,1,1)); g.box((L/2,4.9,1.0),(L-2,1.2,.06),'metal',(.72,.73,.75)); [g.box((2+k*2.,4.9,.5),(.08,1.0,1.),'metal',(.6,.6,.6)) for k in range(16)]
    Pf,If,Sf=[],[],[];Pc,Ic,Sc=[],[],[]
    def heap(x,y,z,rx,ry,R,lays,P,I,Sz):
        for l in range(lays):
            a=rx-l*R*1.0;b=ry-l*R*1.0
            if a<R*.5:break
            nx=max(1,int(round(2*a/(2.02*R))));ny=max(1,int(round(2*b/(2.02*R))))
            for i in range(nx):
                for j in range(ny): P.append((x+(i-(nx-1)/2)*2.02*R+r.normal(0,.0015),y+(j-(ny-1)/2)*2.02*R+r.normal(0,.0015),z+R+l*1.45*R));I.append(r.integers(3));Sz.append(R*r.uniform(.95,1.03))
    R0=.047
    tray(g,(3.0,yc-.14,1.045),.36); heap(3.0,yc-.14,1.065,.19,.19,R0,4,Pf,If,Sf)
    for k in range(1,22):
        x=3.0+k*1.3; (Pp,Ip,Sp)=(Pf,If,Sf) if k<3 else (Pc,Ic,Sc); tray(g,(x,yc-.05,1.045),.34,.26,'metal'); heap(x,yc-.05,1.075,.30,.22,R0,3 if k%3 else 2,Pp,Ip,Sp)
    for k in range(18): tray(g,(2.5+k*1.7,4.9,1.03),.62,.42,'metal'); heap(2.5+k*1.7,4.9,1.06,.56,.37,R0,4,Pc,Ic,Sc)
    for k in range(5): garland(g,(2+k*7,-6.6,4.1),(2+k*7,6.6,4.1),.5,70)
    for k in range(40): garland(g,(1.2+k*.8,yc-.56,.90),(2.0+k*.8,yc-.56,.90),.12,12)
    for k in range(9): # people-side queue rails
        x=5+k*3.2;[g.box((x,yc-2.0,z),(2.6,.04,.04),'metal',(.7,.71,.73)) for z in(.5,.95)];[g.box((x+q,yc-2.0,.5),(.04,.04,1.),'metal',(.7,.71,.73)) for q in(-1.3,0,1.3)]
    g.build('hall'); quad('ld',(15.5,yc-.2,3.35),7.4,1.0,sign('శ్రీవారి లడ్డు ప్రసాదం','SRIVARI LADDU PRASADAM',(150,22,20),(255,214,120),1600,220),-math.pi/2,.45); quad('ld2',(12,-.6,3.6),3.6,.72,sign('లడ్డు కౌంటర్','LADDU COUNTER',(20,84,56),(255,255,255),1000,210),math.pi,.45)
    scatter('lf',laddu_lib('lad',3),np.array(Pf),np.array(If),r.uniform(0,6.28,(len(Pf),3)),np.array(Sf)*.97); scatter('lc',laddu_lib('ladc',3,fine=False),np.array(Pc),np.array(Ic),r.uniform(0,6.28,(len(Pc),3)),np.array(Sc)*.97)
    OR=c('e07a1e');G=[dict(kind='dhoti',a=c('f4f1e8'),b=c('f3efe2'),skin=0,namam=1,towel=OR),dict(kind='kurta',a=c('f0ece0'),b=c('ece7da'),skin=2,towel=OR,namam=1),dict(kind='saree',a=c('e07a1e'),b=c('8a1f2b'),hair='bun',flowers=1,skin=1,h=.94)]
    T_=[CAST[q] for q in(0,1,3,5,10,13,16,17)]; n=20;x=4.3+np.arange(n)*1.3; P=np.c_[x+.05,np.full(n,yc+.95),np.zeros(n)]; Seated('gv','give',G,r.integers(0,3,n),P,np.full(n,-math.pi/2),.02,84,3)
    k=r.random(n)<.85;k[:3]=True;P=np.c_[x,np.full(n,yc-.98),np.zeros(n)][k]; Seated('tk','take',T_,np.r_[[0,4,3],r.integers(0,8,len(P)-3)],P,np.full(len(P),math.pi/2),.02,90,4)
    walk_row(46,6,31,(-.9,-1.9,-3.,-4.2),41,idle=.35)
    indoor((150,30),1.1); [area((5+k*11,0,4.3),(9,6),360) for k in range(3)]
    camera([(0,V(2.62,yc-.66,1.30),V(3.0,yc-.14,1.155)),(.34,V(2.50,yc-.86,1.42),V(3.05,yc-.12,1.17)),(.62,V(2.0,yc-1.5,1.80),V(5.2,yc+.1,1.25)),(1,V(1.0,yc-2.5,2.75),V(12,yc-.9,1.2))],nf,30,mono=True)
def dleaf(g,x,y,z,rz,r,served=True):
    """banana leaf meal: rice, sambar, curry, chutney, sweet pongal"""
    ca,sa=math.cos(rz),math.sin(rz);tr=lambda u,v,w=0.:np.array([x+u*ca-v*sa,y+u*sa+v*ca,z+w]); n=40 if x<9 else 14;t=np.linspace(-1,1,n);hw=.145*np.sqrt(np.clip(1-np.clip(t,-.55,1)**6*.85-(np.clip(-t-.55,0,1)*1.9)**2*.55,.02,1));V=[]
    for q in range(n): V+=[tr(-hw[q],t[q]*.25,.006+.004*math.sin(q)),tr(0,t[q]*.25,.002),tr(hw[q],t[q]*.25,.006+.004*math.cos(q*1.3))]
    F=[[q*3+k,q*3+k+1,q*3+k+4,q*3+k+3] for q in range(n-1) for k in(0,1)];C=np.tile([(.09,.27,.035),(.30,.42,.10),(.075,.24,.03)],(n,1))*r.uniform(.85,1.15)*np.repeat(1+.13*np.cos(np.arange(n)*math.pi*(n>20)),3)[:,None];g.add(np.array(V),F,'paint',C,True)
    if not served:return
    near=x<7.2
    def blob(u,v,rr,h,col,m=10,mat='plain',bits=None):
        m=22 if near else m; pr=[(rr,0),(rr*.95,h*.35),(rr*.72,h*.75),(rr*.38,h*.96),(.0002,h)];V0=tr(u,v,.004);a=np.arange(m)/m*6.283;X=[]
        for q,(R_,Z) in enumerate(pr):
            w=1+(.10*np.sin(a*3+x*9+q)+.06*np.sin(a*5+y*7)); X.append(np.c_[V0[0]+R_*w*np.cos(a),V0[1]+R_*w*np.sin(a),V0[2]+Z*(1+.10*np.sin(a*2+q))*np.ones(m)])
        X=np.concatenate(X);i,j=np.meshgrid(np.arange(4),np.arange(m),indexing='ij');j2=(j+1)%m;g.add(X,np.stack([i*m+j,i*m+j2,(i+1)*m+j2,(i+1)*m+j],-1).reshape(-1,4),mat,np.array(col)*r.uniform(.92,1.08),True)
        if near and bits:
            nb,sz,cs=bits; th=r.uniform(0,6.283,nb);rd=np.sqrt(r.random(nb));zz=h*np.clip(1-rd**2.6,0,1)*.98+.004+sz*.3
            U=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],'f8');T_=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
            for q in range(nb):
                e=r.uniform(0,6.283);tl=r.uniform(-.5,.5);W_=U*[sz*(2.6 if sz<.0035 else 1.2),sz,sz];W_=np.c_[W_[:,0]*math.cos(e)-W_[:,1]*math.sin(e),W_[:,0]*math.sin(e)+W_[:,1]*math.cos(e),W_[:,2]+W_[:,0]*tl];g.add(W_+tr(u+rd[q]*rr*.97*math.cos(th[q]),v+rd[q]*rr*.97*math.sin(th[q]),zz[q]),T_,mat,cs[q%len(cs)],True)
    RC=[(.88,.86,.79),(.84,.82,.74),(.90,.88,.82)]
    blob(-.02,.0,.072,.040,(.84,.82,.75),14,'plain',(620,.0026,RC));blob(-.055,.012,.040,.036,(.52,.20,.04),12,'paint',(40,.0045,[(.62,.28,.06),(.45,.12,.03),(.25,.30,.08)]));blob(.07,.13,.034,.016,(.50,.26,.05),10,'plain',(60,.0055,[(.58,.33,.07),(.42,.18,.04),(.30,.34,.09)]));blob(.07,.045,.028,.010,(.70,.72,.58),10,'paint',(14,.002,[(.10,.07,.03),(.16,.30,.07)]));blob(.07,-.05,.031,.016,(.20,.30,.07),10,'plain',(70,.005,[(.24,.38,.08),(.15,.27,.05),(.75,.72,.60)]));blob(.055,-.15,.038,.022,(.62,.34,.06),12,'paint',(50,.0045,[(.70,.42,.09),(.55,.28,.05),(.80,.66,.42)]))
def sd(sc,nf):          # Annaprasadam: free meals on banana leaves
    from interior import hall,Seated,area,garland
    L=50;Wd=9.5;g=hall(L,Wd,5.0,wall=(.86,.82,.70),floor=(.78,.74,.68)); r=np.random.default_rng(51); ty=(-6.6,-3.3,0,3.3,6.6);D=Geo();P=[];R=[]
    for y in ty:
        g.box((L/2+.5,y,.745),(L-5,.92,.05),'steps',(.80,.78,.74));[g.box((3.6+k*2.5,y,.36),(.10,.5,.72),'metal',(.6,.6,.62)) for k in range(18)]
        for sd_ in(1,-1):
            g.box((L/2+.5,y+sd_*.86,.43),(L-5,.32,.05),'plain',(.38,.20,.09));[g.box((3.6+k*2.5,y+sd_*.86,.2),(.06,.24,.42),'metal',(.5,.5,.52)) for k in range(18)]
            for k in range(66):
                x=3.5+k*.68;f=r.random()<.965 or x<8
                dleaf(D if x<14 else g,x,y+sd_*.28,.772,-sd_*math.pi/2,r,f); g.lathe((x+.24,y+sd_*.16,.77),[(.01,.004),(.030,.004),(.036,.10),(.032,.10),(.028,.02),(.01,.02)],'metal',(.74,.75,.77),n=10)
                if f:P.append((x,y+sd_*.80,0));R.append(-sd_*math.pi/2)
    for k in range(6): garland(g,(4+k*8,-Wd+.4,4.4),(4+k*8,Wd-.4,4.4),.5,90)
    g.build('hall');D.build('leaves'); quad('an',(22,0,4.05),9.5,1.0,sign('శ్రీవారి అన్నప్రసాదం','SRIVARI ANNAPRASADAM',(150,22,20),(255,214,120),1800,210),math.pi,.45)
    who=[CAST[q] for q in(0,1,3,4,5,6,7,10,13,16,17,18)]; who=[{**w,'pack':None} for w in who]; P=np.array(P);Seated('eat','eat',who,r.integers(0,12,len(P)),P,np.array(R),.018,96,6)
    OR=c('e07a1e');S_=[dict(kind='dhoti',a=c('f4f1e8'),b=c('f3efe2'),skin=0,towel=OR,namam=1),dict(kind='kurta',a=c('f0ece0'),b=c('ece7da'),skin=2,towel=OR),dict(kind='saree',a=c('e07a1e'),b=c('8a1f2b'),hair='bun',flowers=1,skin=1,h=.96)]
    sx=[];sr=[];si=[]
    for j,y in enumerate((-4.95,-1.65,1.65,4.95)):
        for k in range(8): sd_=1 if (j+k)%2 else -1;sx.append((6.2+k*5.3+r.uniform(-1,1),y+sd_*.10,0));sr.append(sd_*math.pi/2);si.append((j+k)%3)
    Seated('srv','serve',S_,si,np.array(sx),np.array(sr),.02,66,7)
    indoor((140,34),1.1); [area((7+k*13,0,4.7),(11,13),620) for k in range(4)]
    camera([(0,V(4.50,.10,1.50),V(5.22,-.20,.79)),(.30,V(4.10,.03,1.70),V(5.5,-.14,.82)),(.60,V(2.6,.0,2.45),V(9.5,0,.9)),(1,V(-.6,0,3.55),V(17,0,.6))],nf,27,mono=True)
# ---------------------------------------------------------------- after dark
def sn1(sc,nf):         # lit-up Tirumala: over the town and the tank toward the glowing temple
    from festive import nightlights
    T=tirumala(110,70,N=1150,sharp=4.3,near=760,crowd=900,det=560,vox=.03,night=True); nightlights(T);import mela;mela.fireworks([tw(a,b,z) for a,b,z in((-40,-190,70),(60,-230,85),(140,-210,65),(-130,-150,80),(20,-260,100),(200,-240,90),(100,-180,55))],size=1.1)
    camera([(0,V(205,375,950),V(30,40,858)),(.50,V(98,214,880),V(52,46,857)),(1,V(112,92,866.5),tw(86,3,8.5))],nf,28,mono=True)
def sn2(sc,nf):         # the illuminated gopuram, rising until the golden Vimana shows behind it
    import mela;mela.CLEAR[:]=[(178-1.0*k,7.1-.2*k,1.3) for k in range(14)]
    from festive import nightlights
    T=tirumala(110,0,N=1150,sharp=4.6,near=620,crowd=1000,det=480,vox=.022,night=True); nightlights(T);import mela;mela.fireworks([tw(a,b,z) for a,b,z in((-150,-42,62),(-170,38,70),(-190,-8,88),(-140,-62,82),(-160,58,55),(-200,18,104),(-150,-20,76))])
    camera([(0,tw(176,7,2.6),tw(84,0,9.)),(.5,tw(154,2.5,9),tw(80,0,9.5)),(1,tw(139,0,24),tw(68,0,10.))],nf,29,mono=True)
# ---------------------------------------------------------------- into the temple and back (artistic depiction, see sanctum.py)
def sq(sc,nf):          # devotees waiting in the darshan line beside the temple; the camera settles on one of them
    import qline as ql;T=tirumala(-60,-60,N=1150,sharp=4.6,near=620,crowd=0,det=480,vox=.022,queue=True);golden(200,38,4.8);ql.stands()
    b=ql.lane(ql.HK);hw=ql.way(ql.HK);ql.people(near=True,clear=[lambda a,bb,k:(k==ql.HK)&(np.abs(a-ql.HA-hw*2.2)<2.9)]);ql.devotee(nf,-.20)
    q=lambda a,l,z:tw(ql.HA+hw*a,b+l,z+.12)
    camera([(0,q(34,-13,9.5),q(0,2,1.)),(.26,q(19,-7.5,5.2),q(-3,1,1.2)),(.50,q(6.0,-.9,2.5),q(0,0,1.45)),(.68,q(1.9,-.45,1.72),q(0,0,1.47)),(.85,q(1.02,-.34,1.60),q(0,0,1.50)),(1,q(.84,-.31,1.58),q(0,0,1.52))],nf,28,mono=True,clear=-50)
    d=bpy.context.scene.camera.data.dof;d.use_dof=True;d.aperture_fstop=1.3
    for t,v in((0,36),(.26,20),(.50,6.0),(.68,1.95),(.85,1.02),(1,.84)): d.focus_distance=v;d.keyframe_insert('focus_distance',frame=1+t*(nf-1))
def sqd(sc,nf):         # drone: up and back over thousands in the line, the horseshoe queue complex around them, the temple beyond
    import qline as ql;T=tirumala(-40,-60,N=1150,sharp=4.6,near=620,crowd=350,det=480,vox=.03,queue=True);golden(200,38,4.8);ql.stands();ql.people()
    camera([(0,tw(-80,-86,4.6),tw(-52,-62,3.)),(.25,tw(-74,-104,10),tw(-46,-62,3)),(.60,tw(-58,-140,40),tw(-42,-72,0)),(1,tw(-50,-176,88),tw(-36,-62,0))],nf,25,mono=True,clear=-50)
def gt(sc,nf):          # time-lapse: the setting sun passes from window to window of a painted gopuram in Tirupati town
    import surya;surya.timelapse(sc,nf)
def gn(sc,nf):          # out of its last window over the lights of Tirupati
    import surya;surya.nightflight(sc,nf)
def si1(sc,nf):         # from the plaza through the great doorway; picks up where s13b ends
    import mela;mela.CLEAR[:]=WALKIN;mela.T0[0]=dict(SHOTS)['s13b']
    temple.OPEN=True;T=tirumala(110,0,N=1150,sharp=4.6,near=620,crowd=900,det=480,vox=.022); golden(46,27,4.7)
    from festive import lamp        # the lit hall behind the gate is the first frame of si2, lined up so the join is seamless
    E=temple.EAST;temple.uvquad('hall_in',tw(E-4.9,0,1.68),4.3,3.36,ROOT+'/data/cache/hall_in.png',temple.ANG,.55)
    for y in(1.3,-1.3): lamp(tw(E+2.6,y,2.6),110,(1,.55,.22),.2); lamp(tw(E-2,y,2.4),110,(1,.55,.22),.2)
    camera([(0,tw(119,0,2.7),tw(60,0,9.5)),(.40,tw(106.5,0,3.10),tw(84,0,4.2)),(.72,tw(98,0,2.6),tw(84,0,2.2)),(1,tw(91.6,0,1.9),tw(82,0,1.8))],nf,26,mono=True)
def si2(sc,nf):         # silver door, pillared hall, golden door, sanctum; a pause before the Lord; then back
    import sanctum,lib; sanctum.build(nf); lib._GROUND[0]=None
    camera([(0,V(41.5,0,1.85),V(30,0,1.75)),(.26,V(19,0,1.95),V(6,0,1.85)),(.44,V(6.2,0,1.95),V(0,0,1.95)),(.56,V(3.75,0,2.02),V(0,0,2.02)),(.76,V(3.10,0,2.12),V(0,0,2.14)),(1,V(21,0,2.1),V(2,0,2.0))],nf,27,mono=True)
# ---------------------------------------------------------------- the Alipiri check post, before the ghat road (see checkpost.py)
def sc(sc_,nf):
    import checkpost as cp; cp.build(nf); q=cp.lp
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.45,120,(118,40),4.8,(1,.88,.70),.8,horizon=((.80,.87,.96),.10)); haze((.66,.78,.92),300,9000)
    camera([(0,q(-118,30,38),q(0,-20,9)),(.24,q(-62,10,15),q(0,-2,6)),(.42,q(-27,.6,3.3),q(-3,2.0,2.3)),(.57,q(-10.5,-.7,2.3),q(-2.2,4.2,1.35)),(.70,q(-3.6,-.5,2.5),q(5,1.6,2.0)),(.82,q(11,0,3.2),q(40,-6,6)),(1,q(33,2,13),q(100,-58,40))],nf,26,mono=True,clear=1.)
def sp(sc_,nf):         # a sea of pilgrims in kurta and lungi leaving the check post; the camera settles on one
    import checkpost as cp,pilgrims as pg; cp.build(nf,walk=True); q=cp.lp; r=np.random.default_rng(21)
    U,Vv=np.meshgrid(np.arange(-9,50,1.45),np.arange(-15,15.1,1.0));U=(U+(np.arange(U.shape[0])%2)[:,None]*.72).ravel();Vv=Vv.ravel();k=r.random(len(U))<.62;U=U[k]+r.uniform(-.28,.28,k.sum());Vv=Vv[k]+r.uniform(-.2,.2,k.sum())
    cam=(U>21.3)&(U<37)&(np.abs(Vv-.25)<1.15);k=~cam&~((np.abs(U-22)<1.0)&(np.abs(Vv)<.8))&~((U<10)&(np.abs((Vv/cp.PI-.5)%1-.0)<.16))&~((U<10)&(np.abs((Vv/cp.PI-.5)%1-1.)<.16));U=U[k];Vv=Vv[k];n=len(U);sp_=1.0*r.uniform(.96,1.04,n);o=r.uniform(0,5,n);wob=r.uniform(-.06,.06,n);print('pilgrims',n)
    W=r.random(n)<.13;who=r.integers(0,len(pg.MEN),n);lad=np.array([0,3,5,7,11,13,16,19])
    def base(f,m): t=(f-1)/FPS;return q(U[m]+sp_[m]*t,Vv[m],.05),cp.TH+wob[m],o[m]+sp_[m]*t
    pg.crowd('menx',pg.library(),who[~W],lambda f:base(f,~W))
    Crowd(library(.02),lad[who[W]%8],lambda f:(*base(f,W),np.zeros(W.sum(),bool)),'ladies')
    pg.hero(lambda f:(q(22+1.0*(f-1)/FPS,0,.05),1.0*(f-1)/FPS),cp.TH)
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.5,120,(222,36),4.6,(1,.88,.70),.8,horizon=((.80,.87,.96),.10)); haze((.66,.78,.92),300,9000)
    T_=nf/FPS;h=lambda t:22+T_*t
    camera([(0,q(66,7,15),q(4,0,4.5)),(.26,q(47,3.2,7.5),q(10,0,4)),(.50,q(h(.50)+5.2,.9,2.45),q(h(.50),0,1.5)),(.70,q(h(.70)+1.65,.34,1.72),q(h(.70),0,1.50)),(.86,q(h(.86)+.98,.22,1.64),q(h(.86),0,1.53)),(1,q(h(1)+.80,.17,1.64),q(h(1),0,1.56))],nf,28,mono=True,clear=.1)
    d=bpy.context.scene.camera.data.dof;d.use_dof=True;d.aperture_fstop=1.1
    for t,v in((0,40),(.26,24),(.50,5.3),(.70,1.72),(.86,1.02),(1,.84)): d.focus_distance=v;d.keyframe_insert('focus_distance',frame=1+t*(nf-1))
def sb(sc,nf):          # drone around a moving Tirumala bus on the ghat road, rising to show the bends
    u,db=ghat(sc,60.)
    at=lambda t,l,z,ah=0.:u.at(np.array([db+9*t*nf/FPS+ah]),l)[0][0]+V(0,0,z)
    camera([(0,at(0,.2,2.3,15),at(0,1.9,2.0,3)),(.24,at(.24,-3.2,3.2,12),at(.24,1.9,1.9,2)),(.46,at(.46,-13,8,3),at(.46,1.9,1.8,0)),(.68,at(.68,-20,24,-16),at(.68,2,3,8)),(1,at(1,-50,95,-62),at(1,6,0,50))],nf,28,mono=True,clear=1.7)
