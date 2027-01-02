"""The Alipiri check post (toll gate) at the foot of the hills. Position, size and angle are the real mapped footprint (75 x 52 m), the 13 lanes,
luggage scanning and vehicle inspection follow press reports, and the Garuda in anjali is a real landmark close by. The look of the canopy,
booths and machines, and the exact spot of the Garuda, are our own design. Local frame: u along travel to the hills, v to the left."""
from assets import *
from people import *
import temple
C0=np.array([5921.5,-3995.]);TH=math.radians(166.);ZP=229.2;PI=5.4
def lp(u,v,z=0.):
    u,v,z=np.broadcast_arrays(np.asarray(u,'f8'),np.asarray(v,'f8'),np.asarray(z,'f8'));c,s=math.cos(TH),math.sin(TH);return np.stack([C0[0]+u*c-v*s,C0[1]+u*s+v*c,ZP+z],-1)
def loc(x,y): dx,dy=x-C0[0],y-C0[1];c,s=math.cos(TH),math.sin(TH);return dx*c+dy*s,-dx*s+dy*c
def half(u): return np.interp(u,[20,88],[41,7])        # the plaza narrows to the ghat road
def inside(x,y): u,v=loc(x,y);return np.maximum(np.abs(u+25)-115,np.abs(v)-half(u))
KH=(.36,.27,.14)
def guards(name='gd'):
    cl=lib_coll(name)
    for k,(a,b,sk) in enumerate(((KH,(.30,.22,.11),1),((.05,.08,.17),(.03,.04,.08),2),((.62,.63,.60),(.04,.05,.10),0))):
        for i,ph in enumerate((0.,.3)):
            V,F,C=human(dict(kind='pants',a=a,b=b,skin=sk,hair='short'),ph,.018,0.,i==0);C=np.array(C,'f8');V=np.array(V,'f8');top=V[:,2].max();h=V[:,2]>top-.10;C[h]=(.16,.03,.03) if k==0 else (.03,.04,.09)
            hv=V[:,2]>1.0;w=V[:,2]<1.0;belt=(V[:,2]>.93)&(V[:,2]<.99)&(np.abs(V[:,1])<.22);C[belt]=(.10,.03,.01);mesh(f'{name}{k}{i}',V,F,[MAT('cloth')],None,C,True,coll=cl)
    return cl
def garuda():
    """Garutmantha kneeling on one knee, palms joined, wings spread behind, tall crown. About 1.75 units high, faces +x."""
    S=SDF();P=lambda *a:list(a);SKN=(.78,.42,.16);GR=(.10,.32,.14);RD=(.60,.06,.04);GD=(.85,.55,.10)
    S.cap(P(0,.17,.34),P(.42,.20,.44),.13,.10,RD,.05);S.cap(P(.42,.20,.44),P(.40,.20,.08),.085,.06,SKN,.03);S.ell(P(.47,.20,.05),[.13,.06,.05],SKN,.03)      # raised knee
    S.cap(P(0,-.17,.30),P(.34,-.20,.11),.13,.10,RD,.05);S.cap(P(.34,-.20,.10),P(-.18,-.20,.08),.08,.06,SKN,.03);S.ell(P(0,0,.34),[.19,.25,.16],RD,.06)
    S.cap(P(0,0,.44),P(.02,0,.82),.16,.21,SKN,.06);S.ell(P(0,0,.50),[.20,.215,.05],GD,.02);S.cap(P(0,-.21,.90),P(0,.21,.90),.10,.10,SKN,.05);S.cap(P(.02,0,.95),P(.03,0,1.06),.075,.07,SKN,.03)
    S.ell(P(.04,0,1.17),[.125,.115,.14],SKN,.03);S.cap(P(.15,0,1.17),P(.245,0,1.11),.038,.012,GD,.02);[S.ell(P(.145,s*.05,1.20),[.02,.026,.02],(.95,.93,.86),.004) for s in(1,-1)];[S.ell(P(.02,s*.125,1.15),[.025,.02,.06],GD,.01) for s in(1,-1)]
    S.cap(P(.02,0,1.27),P(.01,0,1.50),.13,.07,GD,.02);S.ell(P(.01,0,1.58),[.045,.045,.07],GD,.02);S.ell(P(.03,0,1.27),[.15,.14,.035],GD,.01);S.ell(P(.17,0,.82),[.05,.12,.05],GD,.02)
    for s in(1,-1):
        S.cap(P(0,s*.25,.89),P(.13,s*.31,.66),.075,.06,SKN,.03);S.cap(P(.13,s*.31,.66),P(.33,s*.05,.80),.055,.042,SKN,.02);S.cap(P(.33,s*.025,.79),P(.37,s*.018,.97),.036,.020,SKN,.01);S.ell(P(.05,s*.28,.80),[.085,.085,.03],GD,.01)
        for q in range(9):      # layered flight feathers, fanned
            a=math.radians(74-q*15);L=.80-.035*q;o=np.array([-.14-.004*q,s*(.20+.012*q),.92-.018*q]);e=o+np.array([-.10,s*L*math.cos(a),L*math.sin(a)*.85]);S.cap(o,e,.060,.074,[GR,RD,GD][q%3],.02)
        for q in range(6): a=math.radians(64-q*20);o=np.array([-.11,s*.2,.92]);S.cap(o,o+np.array([-.05,s*.42*math.cos(a),.42*math.sin(a)*.85]),.075,.080,GD if q%2 else GR,.02)
    V,F,C=S.mesh(.016);return np.asarray(V,'f8'),F,np.asarray(C)
def build(nf,walk=False):
    u0=way_u();T=Terrain(C0[0],C0[1],R=9000,N=950,sharp=5.2,flats=[(inside,ZP-.06,45)],ways=[u0])
    av=lambda x,y:(inside(x,y)<6)|(np.hypot(loc(x,y)[0]+30,loc(x,y)[1]+56)<30)|(u0.tree.query(np.c_[np.ravel(x),np.ravel(y)])[0].reshape(np.shape(x))<8)
    forest(T,C0[0],C0[1],420,1.1,1,3,avoid=av);forest(T,C0[0],C0[1],5600,.95,2,4,rmin=420,avoid=av,scale=1.35)
    town_buildings(T.h,lambda m:np.hypot(*(m-C0))<900 and inside(*m)>6 and np.hypot(*(m-C0))>45,hfn=lambda m,A,r:int(r.integers(1,4)),detail=lambda m:np.hypot(*(m-C0))<300,name='apt');town_roads(T.h,lambda q:np.hypot(*(q-C0))<1200 and inside(*q)>2)
    g=Geo();r=np.random.default_rng(4);B=lambda u,v,z,d,m,col:g.box(lp(u,v,z),d,m,col,rz=TH)
    g.add(lp([-140,20,90,90,20,-140],[40,40,6,-6,-40,-40],.04),[[0,5,4,1][::-1],[1,4,3,2][::-1]],'asphalt',(1,1,1));road_mesh(u0,u0.near(lp(92,0)[:2])-8,u0.L-10,'up')
    for sd in(1,-1): B(-60,sd*39.5,.1,(160,3,.35),'steps',(.85,.8,.74));[g.box(lp(-138+k*3.,sd*37.6,.38),(2.0,.36,.76),'plaster',(.80,.78,.72) if k%2 else (.62,.05,.03),rz=TH) for k in range(53)]
    isl=[(k+.5)*PI for k in range(-7,7) if k!=0 or True]
    for v in isl:                              # kerbed islands, bollards, lane paint
        B(-2,v,.14,(30,1.45,.28),'steps',(.86,.84,.80));[B(-16.8+q*.001,v+(q-1)*.45,.32,(.5,.42,.5),'plaster',(.75,.52,.05) if q%2 else (.03,.03,.03)) for q in range(3)]
        for q in range(13): B(-16+q*2.3,v+.73,.14,(1.15,.03,.27),'plain',(.72,.5,.04) if q%2 else (.03,.03,.03));B(-16+q*2.3,v-.73,.14,(1.15,.03,.27),'plain',(.72,.5,.04) if q%2 else (.03,.03,.03))
        [B(-24-q*6,v,.05,(3,.14,.02),'plain',(.74,.73,.69)) for q in range(18)];[B(20+q*6,v*half(20+q*6)/41,.06,(3,.14,.02),'plain',(.74,.73,.69)) for q in range(9) if abs(v)<9 or q<5]
        # column clad in stone with a carved base and lotus capital
        for uu in(-9.5,8.): B(uu,v,.85,(1.0,1.0,1.2),'carved',(.66,.54,.40));B(uu,v,3.6,(.62,.62,4.6),'plaster',(.84,.76,.60));[g.rectsweep(tuple(lp(uu,v,z)),.33,.33,[(0,0),(.10,.06),(.10,.16),(0,.22)],'goldpaint',(1,1,1)) for z in(1.5,4.9)];g.rectsweep(tuple(lp(uu,v,5.5)),.31,.31,[(0,0),(.08,.08),(.34,.32),(.40,.50),(.40,.62)],'plaster',(.72,.14,.06))
    # canopy: slab, painted cornice, three temple-style towers, brass kalasams
    B(-.5,0,6.65,(26,78,.9),'plaster',(.88,.82,.70));B(-.5,0,6.14,(25,77,.12),'plaster',(.80,.78,.72));[B(q,0,7.1,(.5,79,.35),'plaster',(.62,.09,.05)) for q in(-13.4,12.4)]
    for q in range(27): v=-37.7+q*2.9;[B(s_,v,6.65,(.14,.9,.62),'goldpaint',(1,1,1)) for s_ in(-13.56,12.56)]
    for v in range(-36,37,4): B(-4,v,6.05,(1.3,.35,.07),'emit',(1,.90,.74));B(4,v,6.05,(1.3,.35,.07),'emit',(1,.90,.74))
    g.build('plaza')
    for k,(v,s_) in enumerate(((0,1.),(-27,.62),(27,.62))):
        G=Geo();G2,zt=temple.gopuram(5.4,3.0,3,0,base_h=1.5,top=(2.9,1.3),vh=1.5,th0=1.9,th1=1.4,nk=5,col=(.90,.80,.58) if k==0 else (.66,.72,.80),basecol=(.72,.20,.10),door=False);o=G2.build(f'cpg{k}');o.location=lp(-9.4,v,7.05);o.rotation_euler=(0,0,TH);o.scale=(s_,)*3
    g=Geo();B=lambda u,v,z,d,m,col:g.box(lp(u,v,z),d,m,col,rz=TH)
    for q in range(25): v=-37+q*3.08;(temple.kalasam(g,tuple(lp(-13,v,7.25)),1.15) if min(abs(v),abs(v-27),abs(v+27))>4.4 else 0)
    quad('cps',lp(-13.72,0,6.66),19.5,1.5,sign('అలిపిరి తనిఖీ కేంద్రం','ALIPIRI CHECK POST  •  TIRUMALA',(140,20,16),(255,220,130),2048,200),TH+math.pi,.4)
    quad('cpb',lp(12.72,0,6.66),19.5,1.5,sign('తిరుమలకు స్వాగతం','WELCOME TO TIRUMALA',(140,20,16),(255,220,130),2048,200),TH,.4)
    for k in range(-6,7):                     # lane number and green arrow lamps
        ok=k not in(1,);quad(f'ln{k}',lp(-13.75,k*PI if abs(k)>1 else k*PI,5.55),1.5,.72,sign(f'{k+7:02d}',None,(8,70,30) if ok else (120,14,10),(210,255,215) if ok else (255,220,200),256,128),TH+math.pi,1.3)
    # marigold swags along the front
    from festive import Beads
    D=Beads()
    for q in range(22): v=-38.5+q*3.5;D.swag(tuple(lp(-13.8,v,6.15)),tuple(lp(-13.8,v+3.5,6.15)),.55,[0,1][q%2],.12,alt=3);D.drop(tuple(lp(-13.8,v,6.15)),.95,[2,4,0][q%3],.12)
    for q in range(22): v=-38.5+q*3.5;D.swag(tuple(lp(12.8,v,6.15)),tuple(lp(12.8,v+3.5,6.15)),.55,[1,0][q%2],.12,alt=3);D.drop(tuple(lp(12.8,v,6.15)),.95,[4,2,0][q%3],.12)
    o=D.build('cpfl');o.location=(0,0,0);o.rotation_euler=(0,0,0)
    # booths on the islands
    booths=[v for v in isl if abs(v-8.1)>1 and abs(v-2.7)>1]
    for v in booths:
        B(-1,v,.78,(2.5,1.25,1.1),'paint',(.80,.80,.76));B(-1,v,1.02,(2.53,1.28,.16),'paint',(.62,.04,.03));B(-1,v,2.75,(2.8,1.5,.16),'paint',(.62,.04,.03))
        for a in(-1.2,1.2):
            for b in(-.58,.58): B(-1+a,v+b,2.0,(.08,.08,1.4),'metal',(.6,.6,.6))
        B(.22,v,2.0,(.03,1.1,1.3),'glass',(1,1,1));B(-1,v,2.62,(1.2,.5,.05),'emit',(1,.92,.78));B(-1.6,v+.2,1.5,(.06,.5,.34),'plain',(.02,.02,.03));B(-1.65,v+.2,1.5,(.01,.44,.28),'emit',(.25,.55,.9))
        B(2.3,v,.85,(.34,.34,1.1),'paint',(.75,.50,.03));g.lathe(lp(-12.4,v,.28),[(.06,0),(.06,2.9),(.05,2.95)],'metal',(.5,.5,.5),n=8);g.box(lp(-12.4,v,3.1),(.30,.16,.18),'paint',(.85,.85,.85),rz=TH)
    # screening bay beside the camera's lane: X-ray machine, rollers, trays, metal-detector frames, tables
    B(-2,5.4,.16,(30,4.3,.30),'pave',(.95,.90,.84));ux,vx=-1.6,4.35
    B(ux,vx,1.15,(2.6,1.35,1.7),'paint',(.74,.77,.80));B(ux,vx,1.95,(2.62,1.37,.16),'paint',(.05,.16,.38));[B(ux+s_*1.305,vx,1.17,(.03,.86,.70),'dark',(1,1,1)) for s_ in(1,-1)];[B(ux+s_*1.33,vx-.40+q*.1,1.20,(.012,.085,.62),'plain',(.03,.03,.035)) for s_ in(1,-1) for q in range(9)]
    for s_ in(1,-1): B(ux+s_*2.75,vx,.74,(2.9,.92,.10),'plain',(.03,.03,.035));B(ux+s_*2.75,vx+.49,.77,(2.9,.05,.16),'metal',(.7,.7,.7));B(ux+s_*2.75,vx-.49,.77,(2.9,.05,.16),'metal',(.7,.7,.7));[B(ux+s_*(1.7+q*2.1),vx+p,.5,(.07,.07,.46),'metal',(.5,.5,.5)) for q in(0,1) for p in(-.42,.42)]
    B(ux+.5,vx+1.0,1.35,(.7,.5,.05),'plain',(.08,.08,.09));B(ux+.5,vx+1.0,.85,(.08,.08,.95),'metal',(.5,.5,.5));B(ux+.72,vx+1.0,1.66,(.05,.62,.42),'plain',(.02,.02,.02));B(ux+.69,vx+1.0,1.66,(.01,.56,.36),'emit',(.95,.45,.12))
    quad('xr',lp(ux-1.0,vx-.69,1.45),1.9,.34,sign('సామాను తనిఖీ','LUGGAGE SCREENING',(16,60,130),(255,255,255),900,160),TH-math.pi/2,.25)
    for w in(6.5,):
        for uu in(-4.3,-.6): [B(uu,w+s_*.47,1.38,(.55,.13,2.15),'paint',(.80,.81,.82)) for s_ in(1,-1)];B(uu,w,2.42,(.55,1.06,.20),'paint',(.80,.81,.82));B(uu-.285,w,2.42,(.01,.5,.09),'emit',(.1,.9,.25))
    for q in range(11): uu=-16+q*1.4;[g.lathe(lp(uu,w,.31),[(.14,0),(.14,.03),(.025,.05),(.025,.95),(.04,1.0)],'goldpaint',(1,1,1),n=10) for w in(5.5,7.35) if uu<-5.4]
    for w in(5.5,7.35): B(-10.9,w,1.18,(10.4,.03,.06),'cloth',(.55,.03,.05))
    # marigold planters at the kerb, cones, mirrors
    for uu in(-28,-24,-20): [g.lathe(lp(uu,w,.05),[(.19,0),(.19,.03),(.13,.04),(.02,.62)],'plain',(.85,.16,.02),n=10) for w in(-2.5,2.5)]
    g.build('station')
    # Garuda in anjali on a pedestal by the approach
    GU,GVV=-14,-50
    gz=float(T.h(*lp(GU,GVV)[:2]))-ZP;gg=Geo();gg.rectsweep(tuple(lp(GU,GVV,gz-2)),3.6,3.6,[(.6,0),(.6,2.3),(0,2.6),(-.3,3.0),(-.3,5.0),(.2,5.4),(.2,5.8)],'carved',(.72,.55,.38));gg.box(lp(GU,GVV,gz+3.7),(6.9,6.9,.3),'carved',(.72,.55,.38),rz=TH);gg.build('gped')
    gv,gf,gc=garuda();o=mesh('garuda',gv*5.2,gf,[MAT('plaster')],None,gc,True);o.location=lp(GU,GVV,gz+3.8);o.rotation_euler=(0,0,TH+math.pi)
    # ---- vehicles: creeping queues, one car cleared ahead of the camera, traffic climbing away
    k=[];u_=[];v_=[];sp=[];r=np.random.default_rng(12)
    for l in range(-6,7):
        if l in(0,1): continue
        x=-4.2 if l==-1 else r.uniform(-5,-1.5);still=l==-1;q=0
        while x>-125:
            kd=6 if (l==-1 and q==0) else int(r.choice([0,1,2,3,4,5,6,7,8],p=[.10,.08,.07,.18,.14,.11,.15,.10,.07]));
            if l==-1 and q: kd=int(r.choice([3,5,6,8]))
            x-=VL[kd]/2;k.append(kd);u_.append(x);v_.append(l*PI+r.uniform(-.1,.1));sp.append(0. if still else .8);x-=VL[kd]/2+r.uniform(1.,2.4);q+=1
    n0=len(k)
    for q in range(8): k.append([0,3,7,5,1,6,4,8][q]);u_.append(18+q*9.);v_.append([-3,2,-2,1,3,-1,2,0][q]*PI*max(.0,1-q*.11));sp.append(7.)
    k.append(5);u_.append(-15.);v_.append(0.);sp.append(0.);hero=len(k)-1
    k,u_,v_,sp=map(np.array,(k,u_,v_,sp));
    if walk: u_[n0:]-=4000.;sp[:]=0.;u_[:n0]-=6.
    st_=lambda f:ss(.30,.95,(f-1)/nf)
    def pose(f):
        t=(f-1)/FPS_;u=u_+sp*t;v=v_.copy();u[hero]=-4000. if walk else -15+78*st_(f);up=np.arange(len(k))>=n0;f_=np.clip((90-u)/70,0,1);v=np.where(up,v*f_,v);P=lp(u,v,.05);return P,np.c_[np.zeros((len(k),2)),np.full(len(k),TH)]
    P,R=pose(1);o=scatter('cars',vehicles(),P,k,R,1.)
    bpy.app.handlers.frame_change_pre.append(lambda s,*a,cars=o:move(cars,pose(s.frame_current)[0]))
    # boom arms (pivot on the island, lifting for the car ahead)
    booms=[]
    for l in range(-6,7):
        if l==1: continue
        gb=Geo();[gb.box((0,.15+.36+q*.72*.5*2,0),(.07,.72,.11),'plain',(.82,.80,.76) if q%2 else (.62,.03,.03)) for q in range(5)];b=gb.build(f'boom{l}');b.rotation_mode='XYZ';b.location=lp(2.3,l*PI-2.7+.25,1.3);booms.append((l,b))
    def lift(s,*a):
        for l,b in booms: a_=.0 if l==-1 else (ss(.24,.38,(s.frame_current-1)/nf) if l==0 else 1.);b.rotation_euler=(a_*math.radians(84),0,TH)
    lift(bpy.context.scene);bpy.app.handlers.frame_change_pre.append(lift)
    # bags riding the belt through the scanner
    cl=lib_coll('bags');BG=[((.62,.40,.30),(.08,.16,.45)),((.50,.34,.42),(.50,.05,.05)),((.45,.36,.30),(.10,.30,.12)),((.70,.42,.26),(.12,.12,.13)),((.40,.40,.36),(.70,.38,.05))]
    for i,(d,c_) in enumerate(BG): q=Geo();q.rectsweep((0,0,0),d[0]/2-.05,d[1]/2-.05,[(0,0),(.05,.04),(.05,d[2]-.04),(0,d[2])],'cloth',c_);q.box((0,0,d[2]-.01),(d[0]-.1,d[1]-.1,.02),'cloth',c_);q.box((0,0,d[2]+.05),(.22,.03,.03),'plain',(.03,.03,.03));[q.box((s_*.1,0,d[2]+.02),(.03,.03,.07),'plain',(.03,.03,.03)) for s_ in(1,-1)];[q.box((s_*d[0]*.28,0,d[2]/2),(.04,d[1]+.012,d[2]+.012),'plain',(.03,.03,.03)) for s_ in(1,-1)];q.build(f'bag{i}',coll=cl)
    nb=8;bu=np.arange(nb)*1.05;rz=np.c_[np.zeros((nb,2)),TH+np.linspace(-.2,.2,nb)];bp=lambda f:lp(ux-4.1+(bu+.45*(f-1)/FPS_)%8.4,vx,.80);ob=scatter('bagi',cl,bp(1),np.arange(nb)%5,rz,1.);bpy.app.handlers.frame_change_pre.append(lambda s,*a:move(ob,bp(s.frame_current)))
    # staff
    S=[(ux+.1,vx+1.0,0.,2),(.6,6.6,math.pi,0),(-5.6,5.3,-.3,1),(-5.4,-2.75,-math.pi/2,0),(-2.4,-2.95,-2.2,1),(-7.6,2.9,2.6,0),(4.2,2.6,math.pi,0),(-20,-2.7,2.9,0)]+[(-1.1,v,math.pi+r.uniform(-.4,.4),2) for v in booths]+[(-14+r.uniform(-3,8),v+.1,r.uniform(0,6),int(r.integers(0,2))) for v in booths if abs(v)>9]
    S=np.array(S,'f8');scatter('staff',guards(),lp(S[:,0],S[:,1],.29+.0*S[:,0]),(S[:,3]*2).astype(int),np.c_[np.zeros((len(S),2)),TH+S[:,2]],1.)
    gg=Geo();a,b=lp(-5.35,-3.05,1.15),lp(-5.2,-4.15,.10)          # under-vehicle mirror held by the officer at the white SUV
    for q in np.linspace(0,1,26): gg.box(a+(b-a)*q,(.03,.05,.05),'metal',(.7,.7,.7),rz=TH)
    gg.lathe(b,[(.02,-.02),(.24,0),(.24,.025),(.01,.03)],'glass',(1,1,1),n=20);gg.build('mirror')
    # pilgrims walking through the frames while the vehicles are checked
    n=15;who=np.array([0,1,3,6,5,10,8,13,18,7,14,16,11,4,19])
    du=np.r_[np.linspace(-17.5,-2,9),np.linspace(1,11,6)];dv=np.r_[np.full(9,6.45),r.uniform(4.6,7.,6)];dv[3]=6.45
    def base(f): t=(f-1)/FPS_;d=.72*t;return lp(du+d,dv,.31),np.c_[np.zeros((n,2)),np.full(n,TH)],du+d+np.arange(n)*.37,np.zeros(n,bool)
    c=base(1);H1=lambda f:base(f)
    Crowd(library(.02),who,lambda f:(H1(f)[0],np.full(n,TH),H1(f)[2],H1(f)[3]),'scr')
    for q in(-32,-16,-5,5,16,32):                 # fill under the roof, where the white ceiling would bounce daylight
        L=bpy.data.lights.new('cp','AREA');L.shape='RECTANGLE';L.size=20;L.size_y=10;L.energy=900;L.color=(1,.95,.86);o=bpy.data.objects.new('cp',L);bpy.context.scene.collection.objects.link(o);o.location=lp(0,q,5.95);o.rotation_euler=(0,0,TH);o.visible_camera=False;o.visible_glossy=False
    return T
FPS_=30
def way_u():
    from shots import geo as g_
    L=[c for s,c in geo.lines(lambda s:'Second Ghat' in(s['name'] or '')) if abs(c[0][0]-6102)<5 and abs(c[-1][0]-5067)<5]
    w=Way(L[0],8.2,2.,smooth=8,zsmooth=40,blend=9);w.cut=.2;return w
