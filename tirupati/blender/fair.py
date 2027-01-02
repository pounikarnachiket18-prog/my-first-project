"""People of the fair round the toy shop: keeper, buyers, pleading children, families, a cotton-candy seller and a balloon seller. All invented and staged."""
from lib import *
import mela
from mela import W,sign,uvquad
from actors import Actor,T4,c8
from people import SDF
import festive
s_,c_=math.sin,math.cos;PI=math.pi
def people(a,b,nf=300):
    Q=[];H=lambda h:mela.ANG[0]+h
    def A(x,y,h,*k,step=2,**kw): q=Actor(W(a+x,b+y,.14),H(h),*k,**kw);Q.append((q,step));return q
    r=np.random.default_rng(77);BR=mela.BR
    # a carved elephant for the keeper to hold out
    S=SDF();S.ell([0,0,.115],[.095,.052,.062],(.04,.40,.55),.02);S.ell([.095,0,.145],[.046,.040,.048],(.04,.40,.55),.02);S.cap([.130,0,.130],[.158,0,.062],.019,.013,(.04,.40,.55),.015)
    for y in(1,-1): S.ell([.078,y*.044,.145],[.030,.008,.036],(.04,.40,.55),.004);[S.cap([x,y*.028,.09],[x,y*.030,.012],.021,.020,(.04,.40,.55),.012) for x in(.055,-.058)]
    def cf(V,C,i): C=C.copy();C[(np.abs(V[:,0]+.004)<.042)&(V[:,2]>.112)]=(.80,.02,.03);C[(np.abs(np.abs(V[:,0]+.004)-.042)<.005)&(V[:,2]>.108)]=(.98,.72,.10);return C
    V,F,C=S.mesh(.0036,cf);ele=mesh('ele',V-[0,0,.14],F,[MAT('paint')],None,C,True,link=False)
    def note(col):
        g=Geo();g.box((.075,0,0),(.15,.066,.0015),'plain',col);g.box((.075,0,.001),(.11,.040,.0012),'plain',np.array(col)*1.35);return g.build('note')
    def pinwheel():
        g=Geo();g.box((0,0,.13),(.008,.008,.30),'paint',(.86,.56,.26))
        for j in range(4): t=j*PI/2;D=lambda u,v,w:(w+.01,u*c_(t)-v*s_(t),.28+u*s_(t)+v*c_(t));R=.10;g.add([D(0,0,.004),D(R,0,0),D(R*.95,R*.5,.012),D(R*.5,R*.52,.04),D(0,R*.16,.02)],[[0,1,2,3],[0,3,4,4]],'plain',BR[j*2%7])
        return g.build('pinh')
    # --- at the toy shop
    k=A(.02,-1.26,PI/2-.42,top='f3efe2',low='f1eee4',bd='b3202c',seed=1,pose=('grip','open'),hands=lambda t:([.47+.05*s_(t*1.7),-.05+.03*s_(t*1.1),1.36+.04*s_(t*2.1)],[.34+.04*s_(t*1.4),.26+.05*s_(t*.9),1.20+.05*s_(t*1.4),(-.2,-.3,.93)]),headf=lambda t:(.10+.42*s_(t*.8),.10+.07*s_(t*2.3),.04*s_(t*1.1)),root=lambda t:(0,0,0,.05*s_(t*.7),.05+.02*s_(t*1.3),0));k.held.append((obj('elh',ele),'R',T4(.085,0,-.02,0,0,-1.2)))
    f=A(.98,.42,-PI/2-.50,dress='lungi',top='3f8f6a',low='f0ead8',bd='2f6ea8',tone=1,seed=4,pose=('pinch','point'),hands=lambda t:([.44+.03*s_(t*1.3),-.06,1.22+.03*s_(t*1.9)],[.40,.16+.02*s_(t),1.28+.03*s_(t*2.2)]),headf=lambda t:(.25+.18*s_(t*.9),.06+.05*s_(t*1.6),0),root=lambda t:(0,0,0,.04*s_(t*.8),.05,0));f.held.append((note((.45,.16,.42)),'R',T4(.085,0,-.01,0,.2,0)));f.held.append((note((.16,.38,.20)),'R',T4(.083,.01,-.016,0,.25,.22)))
    dad=A(-.28,.72,2.35,dress='veshti',top='d9782a',low='f3efe2',bd='8a1f2b',tone=0,seed=2,pose=('open','open'),hands=lambda t:([.30,-.24+.05*s_(t*2.2),1.12+.06*s_(t*2.2),(.1,.2,.9)],[.44,.15+.025*s_(t*3),1.00+.012*s_(t*6)]),headf=lambda t:(.22+.12*s_(t*.9),.40+.05*s_(t*1.7),.10*s_(t*1.3)),root=lambda t:(0,0,0,.06*s_(t*.9),.07,0))
    kid=A(-.72,.99,-.05,'kid','kidkurta','f2b21b','f1eee4','b3202c',tone=2,seed=3,cry=True,pose=('point','grip'),hands=lambda t:([.09+.02*s_(t*6),-.27+.02*s_(t*5),.93+.05*s_(t*7)],[.26-.035*abs(s_(t*4.4)),.04,.66+.03*s_(t*4.4)]),headf=lambda t:(.72+.22*s_(t*2.9),-.20+.07*s_(t*5.1),.12*s_(t*3.3)),root=lambda t:(-.03*abs(s_(t*4.4)),0,.012*abs(s_(t*8.8)),.10*s_(t*2.2),-.10-.05*s_(t*4.4),.06*s_(t*4.4)))
    mum=A(-1.26,.62,1.05,'woman','saree','0d7f86','c2185b',tone=0,pose=('open','open'),hands=lambda t:([.27,.02+.02*s_(t*5),1.10+.02*s_(t*5),(.0,1.,0)],[.27,.20,.90,(0,-.4,.9)]),headf=lambda t:(.38+.10*s_(t*1.1),.16+.06*s_(t*1.5),.08),root=lambda t:(0,0,.008*s_(t*3.4),.10*s_(t*1.7),0,.03*s_(t*1.7)))
    bb=A(0,0,0,'baby','frock','e84a7a','f6f3ea','ffffff',tone=2,seed=5,cry=True,pose=('open','open'),hands=lambda t:([.17,-.10+.03*s_(t*5),.36+.05*s_(t*6)],[.15,.11,.33+.06*s_(t*5.3+1)]),headf=lambda t:(.25*s_(t*2.1),-.18+.08*s_(t*4.3),.12*s_(t*2.7)));bb.parent=(mum,T4(.155,.165,.905,0,-.12,.15))
    # more buyers pressing at the counter and waiting behind it
    A(.36,.40,-PI/2+.25,'woman','saree','5b2a86','f0c040','e6b23a',tone=1,pose=('open','point'),hands=lambda t:([.36,-.14,1.02],[.42,.05,1.20+.04*s_(t*1.9)]),headf=lambda t:(.35*s_(t*.7),.12,0))
    w1=A(.52,1.22,-PI/2-.25,'kid','kidkurta','e2483a','f1eee4','2f6b3a',tone=1,seed=14,pose=('grip','point'),hands=lambda t:([.20,-.12,.92+.05*s_(t*4)],[.22,.08,.86+.05*s_(t*5)]),headf=lambda t:(.5*s_(t*1.3),-.15,0),root=lambda t:(0,0,.02*abs(s_(t*6)),.12*s_(t*2),0,0));w1.held.append((pinwheel(),'R',T4(.06,0,0)))
    A(1.62,.62,-PI/2-.7,dress='veshti',top='4a7fb5',low='f3efe2',bd='8a1f2b',tone=2,seed=15,pose=('open','point'),hands=lambda t:([.30,-.20,1.0],[.42,.10,1.24+.04*s_(t*1.6)]),headf=lambda t:(.3*s_(t*.9),.12,0))
    A(1.36,1.42,-PI/2-.3,'kid','salwar','16a39a','f2e6cf','c2185b',tone=0,seed=16,cry=True,pose=('point','grip'),hands=lambda t:([.24,-.04,.92+.04*s_(t*6)],[.20,.12,.66]),headf=lambda t:(1.5+.25*s_(t*2),-.15,.1*s_(t*3)),root=lambda t:(0,0,.02*abs(s_(t*7)),.12*s_(t*2.2),0,0))
    g2=A(-1.95,1.05,.85,dress='lungi',top='a8467f',low='f0ead8',bd='2f6b3a',tone=1,seed=17,pose=('open','open'),hands=lambda t:([.27,-.12,1.02],[.24,.17,.98]),headf=lambda t:(.3*s_(t*.8),.2,0))
    b2=A(0,0,0,'baby','frock','f2b21b','f6f3ea','ffffff',tone=0,seed=18,hands=lambda t:([.15,-.10,.36+.05*s_(t*4)],[.15,.11,.34+.05*s_(t*4.4)]),headf=lambda t:(.4*s_(t*1.4),-.1,.08*s_(t*2)));b2.parent=(g2,T4(.17,.02,1.00,0,-.10,.2))
    # --- cotton-candy seller and his cart
    PK=(.96,.36,.56);S=SDF();rr=np.random.default_rng(5)
    for _ in range(34): d=rr.normal(size=3);d/=np.linalg.norm(d);S.ell(d*[.075,.075,.095],rr.uniform(.040,.062,3),np.array(PK)*rr.uniform(.9,1.08),.018)
    V,F,C=S.mesh(.006);V=V*(1+.05*noise(V[:,0]*90+V[:,2]*60,V[:,1]*90-V[:,2]*50,1.)[:,None]);C=C*(.86+.28*noise(V[:,0]*160,V[:,1]*160+V[:,2]*170,1.)[:,None]);cm=mesh('candy',V,F,[MAT('cloth')],None,np.clip(C,0,1),True,link=False)
    cl=lib_coll('cndl');obj('cnd0',cm,cl);x0,y0=4.55,1.75;g=Geo();Z=.14
    g.box((x0,y0,.62),(1.25,.66,.42),'paint',(.06,.42,.62));g.box((x0,y0,.845),(1.34,.74,.035),'paint',(.95,.90,.78));g.box((x0,y0+.335,.62),(1.25,.01,.06),'paint',(.98,.72,.10))
    for sx in(1,-1):
        for sy in(1,-1):
            th=np.linspace(0,2*PI,25)[:-1];wx,wy=x0+sx*.42,y0+sy*.38;V=np.r_[[[wx+.22*c_(t),wy-.02,.23+.22*s_(t)] for t in th],[[wx+.22*c_(t),wy+.02,.23+.22*s_(t)] for t in th],[[wx+.185*c_(t),wy-.02,.23+.185*s_(t)] for t in th],[[wx+.185*c_(t),wy+.02,.23+.185*s_(t)] for t in th]];i=np.arange(24);j=(i+1)%24;g.add(V,np.r_[np.stack([i,j,j+24,i+24],1),np.stack([i,j,j+48,i+48],1),np.stack([i+24,j+24,j+72,i+72],1)],'plain',(.03,.03,.03))
            for q in range(4): t=q*PI/4;g.add([[wx+.19*c_(t)*e-.008*s_(t)*w,wy,.23+.19*s_(t)*e+.008*c_(t)*w] for e,w in((1,1),(1,-1),(-1,-1),(-1,1))],[[0,1,2,3]],'metal',(.7,.7,.7))
        g.box((x0+sx*.60,y0-.30,1.55),(.035,.035,1.45),'paint',(.98,.72,.10));g.box((x0+sx*.60,y0+.30,1.55),(.035,.035,1.45),'paint',(.98,.72,.10))
    for q in range(8): xx=x0-.78+q*.195;cc=[(.95,.40,.60),(.96,.94,.90)][q%2];g.add([(xx,y0+.55,2.20),(xx+.195,y0+.55,2.20),(xx+.195,y0,2.48),(xx,y0,2.48),(xx+.195,y0-.55,2.20),(xx,y0-.55,2.20),(xx+.0975,y0+.56,2.03),(xx+.195,y0+.555,2.08),(xx,y0+.555,2.08)],[[0,1,2,3],[3,2,4,5],[0,8,6,7],[0,6,7,1]],'cloth',cc)
    bx,by=x0+.22,y0+.02;g.lathe((bx,by,.86),[(.10,0),(.34,.03),(.37,.10),(.375,.22),(.365,.22),(.355,.10),(.30,.045),(.08,.05),(.07,.13),(.001,.14)],'silver',(.85,.86,.88),n=40)
    for q in range(3): t=np.linspace(0,2*PI,40);[g.box((bx+(.20+.05*q)*c_(u),by+(.20+.05*q)*s_(u),.935+.035*q),(.055,.030,.030),'cloth',np.array(PK)*1.03,rz=u+PI/2) for u in t[:-1]]
    g.box((x0-.42,y0+.05,1.35),(.03,.03,1.0),'paint',(.86,.56,.26));put_=mela.put;P=[]
    for lv in range(4):
        for q in range(7): t=q/7*2*PI+lv*.45;P.append((x0-.42+.20*c_(t),y0+.05+.20*s_(t),1.14+lv*.235))
    put_(scatter('candies',cl,np.array(P)+[0,0,Z],[0]*len(P),np.arange(len(P))*1.3,np.full(len(P),.86)));put_(g.build('ccart')).location=W(a,b,Z)
    bpy.data.objects['candies'].location=W(a,b,0)
    uvquad('ccsign',W(a+x0,b+y0+.345,Z+.62),1.10,.33,sign('పీచు మిఠాయి','COTTON CANDY',bg=(214,36,110),fg=(255,246,226),w=1000,h=300),H(PI/2),emit=.15)
    def stick():
        g=Geo();g.box((.0,0,.10),(.010,.010,.30),'plain',(.92,.86,.70));o=g.build('stk');return o
    def candy(act,q,z=.30,sc=1.15): act.held.append((stick(),q,T4(.085,0,-.02,0,PI/2 if 0 else 0,0)));act.held.append((obj('cc',cm),q,T4(.085,0,z,0,0,0,sc)))
    cs=A(x0+.10,y0-.72,PI/2,top='e8e2d0',low='f0ead8',bd='8a1f6b',dress='lungi',tone=3,seed=7,pose=('grip','grip'),hands=lambda t:([.48+.07*s_(t*5.5),-.10+.07*c_(t*5.5),1.17],[.40,.34+.03*s_(t*1.1),1.27+.03*s_(t*1.6)]),headf=lambda t:(.10+.30*s_(t*.7),.22+.06*s_(t*1.8),0));candy(cs,'L',.27,1.0)
    st=stick();cs.held.append((st,'R',T4(.085,0,-.12)));cs.held.append((obj('cc',cm),'R',T4(.085,0,-.10,0,0,0,.75)))
    k2=A(x0-1.02,y0+.55,-.35,'kid','kidkurta','2f8fd0','f1eee4','e6a01c',tone=0,seed=8,pose=('grip','open'),hands=lambda t:([.22,-.06,.68+.02*s_(t*3)],[.20,.12+.02*s_(t*3),.90+.04*s_(t*4)]),headf=lambda t:(.35+.15*s_(t*1.2),-.20+.05*s_(t*2),.05*s_(t*2.6)),root=lambda t:(0,0,.018*abs(s_(t*6)),.08*s_(t*2),0,0));candy(k2,'R',.24,.85)
    A(x0-1.50,y0+.35,.10,'woman','saree','c2410c','14532d','e6b23a',tone=1,pose=('open','open'),hands=lambda t:([.34,-.14,1.02+.02*s_(t*1.7)],[.20,.18,.80]),headf=lambda t:(.35+.12*s_(t),.20,0))
    k3=A(x0+1.0,y0+.70,PI-.5+.9,'kid','salwar','e0559a','f2e6cf','7a1f8f',tone=1,seed=9,cry=True,pose=('point','open'),hands=lambda t:([.24+.02*s_(t*6),-.06,.90+.04*s_(t*6)],[.14,.13,.56+.05*s_(t*5)]),headf=lambda t:(-.5+.2*s_(t*2.3),-.2+.05*s_(t*5),.1*s_(t*3)),root=lambda t:(0,0,.012*abs(s_(t*8)),.1*s_(t*2.4),-.06,0))
    A(x0+1.45,y0+.40,PI-.25,dress='veshti',top='6b4fa3',low='f3efe2',bd='2f6b3a',tone=0,seed=10,pose=('pinch','open'),hands=lambda t:([.38,-.10,1.10+.03*s_(t*1.5)],[.33,.20,.96]),headf=lambda t:(-.15+.15*s_(t*.8),.28,0)).held.append((note((.45,.16,.42)),'R',T4(.085,0,-.01,0,.2,0)))
    # --- balloon seller: a pole crowded with balloons
    bs=A(2.35,2.15,.95,dress='lungi',top='c4322c',low='e9dfc6',bd='245a8c',tone=1,seed=11,pose=('grip','grip'),hands=lambda t:([.30,-.14,1.16+.01*s_(t)],[.38,.24+.03*s_(t*1.3),1.22+.04*s_(t*1.3)]),headf=lambda t:(.15+.35*s_(t*.8),.14,.03))
    g=Geo();g.box((0,0,1.5),(.030,.030,2.9),'paint',(.86,.56,.26));BC=[(.90,.03,.05),(.98,.66,.02),(.04,.48,.16),(.05,.24,.80),(.95,.10,.42),(.98,.35,.02),(.50,.08,.60),(.03,.58,.62)]
    for q in range(52):
        u=r.uniform(-1,1);t=r.uniform(0,2*PI);R=.30+.36*r.random();p=np.array([R*c_(t)*math.sqrt(1-u*u),R*s_(t)*math.sqrt(1-u*u),2.95+u*.62]);c=BC[q%8];g.lathe(p,[(.004,-.175),(.014,-.165),(.050,-.13),(.105,-.05),(.125,.03),(.108,.095),(.060,.135),(.001,.150)],'paint',c,n=24);e=p-[0,0,.17];g.add([e,e+[.004,0,0],[.016,0,1.9],[.012,0,1.9]],[[0,1,2,3]],'plain',(.9,.9,.85))
    bo=g.build('bcluster');M=np.array([.30*c_(.95)+.14*s_(.95),.30*s_(.95)-.14*c_(.95)]);bo.location=W(a+2.35+M[0]+.06*c_(.95),b+2.15+M[1]+.06*s_(.95),.14)
    for f_ in range(1,nf,10): t=f_/30;bo.rotation_euler=(.030*s_(t*1.3),.035*s_(t*1.05+1),.10*s_(t*.5));bo.keyframe_insert('rotation_euler',frame=f_)
    def balloon(act,q,c):
        g=Geo();g.lathe((0,0,.62),[(.004,-.175),(.014,-.165),(.050,-.13),(.105,-.05),(.125,.03),(.108,.095),(.060,.135),(.001,.150)],'paint',c,n=26);g.box((0,0,.20),(.004,.004,.50),'plain',(.95,.95,.9));act.held.append((g.build('bln'),q,None))
    balloon(bs,'L',BC[4])
    k4=A(3.05,2.95,-2.35,'kid','kidkurta','d8443a','f1eee4','2f6b3a',tone=0,seed=12,cry=True,pose=('open','open'),hands=lambda t:([.20,-.08,.96+.04*s_(t*6)],[.20,.08,.93+.05*s_(t*6+1)]),headf=lambda t:(.5*s_(t*1.6),-.28+.06*s_(t*5),.1*s_(t*3)),root=lambda t:(0,0,.02*abs(s_(t*7)),.1*s_(t*2),-.05,0))
    # --- more parents and children all round
    SAR=['8a1f5c','1f5fa8','2f7d32','b3202c','5b2a86','c9640a','00695c'];BL=['e3a11c','c2185b','f0c040','14532d','e07a1f','1a237e','d81b60'];KU=['f3efe2','4a7fb5','d9a53a','7f9f3f','a8467f','e6d9a8','57a08f'];KC=['e84a7a','2f8fd0','7ac142','f2b21b','8e5bd0','ef6c2f','16a39a']
    FAM=[(-2.75,.95,.75),(-3.55,2.0,.55),(-4.5,1.0,.5),(-2.9,3.15,.20),(-5.3,2.4,.3),(6.9,1.5,2.5),(7.6,3.0,2.7),(5.9,3.35,3.0),(-4.3,3.9,.1),(-6.4,1.2,.4),(5.7,4.2,2.9),(7.9,5.3,2.8),(-2.2,2.7,.35),(-3.4,5.2,.0),(10.0,5.6,2.9)]
    for n,(x,y,h) in enumerate(FAM):
        ph=n*1.7;cry=n%3!=1;far=dict(fine=1.3,step=4)
        m=A(x,y,h,'woman','saree',SAR[n%7],BL[n%7],['e6b23a','f0d070'][n%2],tone=n%4,pose=('open','open'),hands=lambda t,ph=ph:([.27,.02+.02*s_(t*4+ph),1.10,(0,1.,0)],[.27,.20,.90,(0,-.4,.9)]),headf=lambda t,ph=ph:(.30+.25*s_(t*.8+ph),.14,.05*s_(t+ph)),root=lambda t,ph=ph:(0,0,0,.10*s_(t*1.5+ph),0,.03*s_(t*1.5+ph)),**far)
        q=A(0,0,0,'baby','frock',KC[n%7],'f6f3ea','ffffff',tone=(n+2)%4,seed=n,cry=cry,hands=lambda t,ph=ph:([.16,-.10,.35+.05*s_(t*5+ph)],[.15,.11,.33+.06*s_(t*5.3+ph)]),headf=lambda t,ph=ph:(.35*s_(t*1.5+ph),-.12+.06*s_(t*4+ph),.1*s_(t*2+ph)),**far);q.parent=(m,T4(.155,.165,.905,0,-.12,.15))
        d=A(x+.62*c_(h+1.9),y+.62*s_(h+1.9),h-.25,dress=['lungi','veshti'][n%2],top=KU[n%7],low=['f0ead8','f3efe2'][n%2],bd=['b0222a','2f6b3a','245a8c'][n%3],tone=(n+1)%4,seed=n+20,hands=lambda t,ph=ph:([.30,-.20,1.00+.05*s_(t*1.3+ph)],[.18,.24,.86]),headf=lambda t,ph=ph:(.35*s_(t*.7+ph),.15+.08*s_(t*1.2+ph),0),**far)
        z=A(x+.58*c_(h+.45),y+.58*s_(h+.45),h+[2.6,-.3][n%2],'kid',['kidkurta','kidkurta','salwar'][n%3],KC[(n+3)%7],['f1eee4','f2e6cf'][n%2],['b3202c','e6a01c'][n%2],tone=n%4,seed=n+40,cry=n%2==0,pose=('grip' if n%2 else 'point','open'),hands=lambda t,ph=ph:([.20,-.10,.84+.05*s_(t*5+ph)],[.18,.11,.74+.04*s_(t*4+ph)]),headf=lambda t,ph=ph:(.4*s_(t*1.3+ph),-.15,.08*s_(t*3+ph)),root=lambda t,ph=ph:(0,0,.014*abs(s_(t*6+ph)),.1*s_(t*2+ph),0,0),**far)
        if n%4==1: z.held.append((pinwheel(),'R',T4(.06,0,.0)))
        elif n%4==3: balloon(z,'R',BC[n%8])
    up=lambda act,t:None
    for q,step in Q:
        vert=[h for h in q.held if h[2] is None];q.held=[h for h in q.held if h[2] is not None];q.bake(nf,step)
        for o,hd_,_ in vert:                     # balloons float straight up from the hand
            ho=q.A[0 if hd_=='R' else 1][2];o.rotation_mode='XYZ'
            for f_ in range(1,nf,6):
                t=(f_-1)/30;M=q.mat(t);o.location=Vector_(q.solve(t,M)[2 if hd_=='R' else 5][1][:3,3]);o.rotation_euler=(.10*s_(t*1.6),.10*s_(t*1.2+1),0);o.keyframe_insert('location',frame=f_);o.keyframe_insert('rotation_euler',frame=f_)
    print('actors',len(Q))
def Vector_(v):
    from mathutils import Vector
    return Vector([float(x) for x in v])
