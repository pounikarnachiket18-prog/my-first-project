"""Festival (Brahmotsavam-style) layer: market lanes, flags, pennants, lit arches, chariot, crowds, petals and fireworks.
Everything is laid out in a local frame (a,b,z) and placed with (LOC,ANG), so the temple plaza and the Tirupati street share it. Staging and design are ours."""
from lib import *
import temple
from festive import Beads,nmat,lamp,FL,LED,SILK
from temple import kalasam
from assets import sign
from people import library,Crowd,NC
FPS=30
HEROSHOP=[None]          # (a,b): this stall is the toy shop seen close up
CLEAR=[]                 # (a,b,r): nobody stands here, a camera passes
T0=[0]                   # frames already played in the shot before (same crowd carries on)
LOC=[None];ANG=[0.]
def frame(loc,ang): LOC[0]=np.array(loc,'f8');ANG[0]=ang
def W(a,b,z=0):
    a,b=np.broadcast_arrays(np.asarray(a,'f8'),np.asarray(b,'f8'));c,s=math.cos(ANG[0]),math.sin(ANG[0]);return np.stack([LOC[0][0]+a*c-b*s,LOC[0][1]+a*s+b*c,LOC[0][2]+np.broadcast_to(z,a.shape)],-1)
def put(o): o.location=LOC[0];o.rotation_euler=(0,0,ANG[0]);return o
BR=[(.92,.10,.03),(.98,.66,.03),(.05,.42,.15),(.86,.04,.32),(.04,.30,.68),(.95,.36,.02),(.42,.06,.50)]
CV=[((.90,.08,.04),(.96,.90,.78)),((.98,.60,.03),(.80,.03,.10)),((.03,.40,.38),(.97,.78,.20)),((.04,.26,.62),(.95,.90,.80)),((.82,.04,.34),(.98,.72,.10)),((.06,.42,.12),(.97,.92,.78))]
def heap(g,x,y,z,R,h,c,r,n=26,s=.06,m='plain'):
    for _ in range(n):
        u=math.sqrt(r.random());t=r.uniform(0,6.28);g.lathe((x+R*u*math.cos(t),y+R*.8*u*math.sin(t),z+h*(1-u*u)),[(.004,-s),(s*.9,0),(.004,s)],m,np.array(c)*r.uniform(.85,1.1),n=6)
    g.lathe((x,y,z-.02),[(R*1.12,0),(R*1.18,.06),(R*.7,.05),(.01,h*.8)],'plain',np.array(c)*.7,n=14)
def stall(k,r,bare=False):
    """one festival shop, 3.5 m wide, its front on y=0 looking toward +y"""
    g=Geo();A,B_=CV[k%6];w=1.72;WD=(.46,.27,.13)
    for x in(-w,w): g.box((x,-.05,1.35),(.07,.07,2.7),'paint',A);g.box((x,-2.5,1.4),(.07,.07,2.8),'paint',A)
    n=10
    for i in range(n):
        x0,x1=-w-.25+(2*w+.5)*i/n,-w-.25+(2*w+.5)*(i+1)/n;c=A if i%2 else B_;V=[(x0,.75,2.62),(x1,.75,2.62),(x1,-1.2,3.45),(x0,-1.2,3.45),(x1,-2.9,2.75),(x0,-2.9,2.75),((x0+x1)/2,.77,2.22),(x1,.76,2.34),(x0,.76,2.34)]
        g.add(V,[[0,1,2,3],[3,2,4,5]],'cloth',c);g.add(V,[[0,8,6,7],[0,6,7,1]],'cloth',B_ if i%2 else A)
    g.box((0,-2.55,1.35),(2*w,.04,2.5),'cloth',np.array(B_)*.75);g.box((0,-.50,.42),(2*w,.9,.84),'cloth',A);g.box((0,-.02,.80),(2*w+.06,.05,.12),'goldpaint',(1,1,1));g.box((0,-.50,.86),(2*w+.05,1.,.05),'paint',WD);g.box((0,-2.25,1.15),(2*w-.1,.5,.06),'paint',WD);g.box((0,-2.30,1.85),(2*w-.1,.4,.06),'paint',WD)
    X=np.linspace(-1.35,1.35,5);t=k%9
    if bare: t=0;return g
    if t==0:                                     # flowers and garlands
        for i,x in enumerate(X): heap(g,x,-.48,.90,.27,.22,FL[i%5],r,40,.05)
        for i in range(15):
            x=-1.55+i*.22
            for j in range(13): g.lathe((x,.12,2.35-j*.085),[(.004,-.045),(.05,0),(.004,.045)],'plain',FL[[0,3,2,1,4][i%5]] if j%5 else FL[5],n=5)
    elif t==1:                                   # coconuts, bananas, betel
        for i,x in enumerate(X[:3]): heap(g,x,-.48,.90,.28,.24,(.36,.20,.09),r,22,.10)
        for x in X[3:]: heap(g,x,-.48,.90,.27,.20,(.95,.74,.06),r,34,.07)
        for i in range(8): heap(g,-1.4+i*.4,-.1,2.05,.10,.22,(.92,.74,.08),r,14,.06)
    elif t==2:                                   # bangles on rods
        for i in range(44):
            x=-1.5+(i%22)*.143;zz=1.10+(i//22)*.34
            g.lathe((x,-.55-(i//22)*.22,zz),[(.115,-.035),(.135,0),(.115,.035),(.10,0)],['plain','goldpaint'][i%4==3],BR[i%7],n=12,rx=0) if 0 else g.box((x,-.55-(i//22)*.22,zz),(.11,.24,.24),'goldpaint' if i%4==3 else 'plain',(1,1,1) if i%4==3 else BR[(i*3)%7])
        for i in range(30): heap(g,-1.5+(i%15)*.21,-2.25,1.2+.68*(i//15),.07,.14,BR[i%7],r,5,.05)
    elif t==3:                                   # brass lamps and pots
        for i in range(12):
            x=-1.5+(i%6)*.6;y=-.32-(i//6)*.4;s=.8+.5*(i%3)/2;g.lathe((x,y,.88),[(.13*s,0),(.14*s,.03),(.03*s,.07),(.03*s,.34*s),(.07*s,.37*s),(.03*s,.41*s),(.15*s,.46*s),(.15*s,.49*s),(.01,.60*s)],'gold',n=12)
        for i in range(12): g.lathe((-1.5+(i%6)*.6,-2.25,1.18+.70*(i//6)),[(.08,0),(.17,.08),(.18,.20),(.10,.30),(.13,.36),(.01,.37)],'gold',n=12)
    elif t==4:                                   # toys, whirligigs and balloons
        for i in range(16): heap(g,-1.5+(i%8)*.42,-.35-(i//8)*.35,.92,.09,.16,BR[i%7],r,6,.07)
        for i in range(34):
            x,y,z=r.normal(0,.55),r.normal(-.1,.35),3.9+r.normal(0,.42);g.lathe((1.1+x*.7,y,z),[(.01,-.24),(.10,-.16),(.19,.02),(.14,.17),(.01,.23)],'plain',BR[i%7],n=10)
    elif t==5:                                   # sweets
        for i in range(10): heap(g,-1.4+(i%5)*.7,-.30-(i//5)*.42,.90,.20,.20,[(.95,.56,.08),(.88,.34,.04),(.96,.86,.62),(.60,.24,.07),(.95,.72,.14)][i%5],r,26,.05)
    elif t==6:                                   # silk saris and shawls
        for i in range(36): g.box((-1.5+(i%9)*.375,-.5,.93+.09*(i//9)),(.33,.62,.08),'cloth',BR[(i*5+i//9)%7])
        for i in range(9): g.box((-1.5+i*.375,-2.1,1.75),(.33,.04,1.5),'cloth',BR[(i*3)%7]);g.box((-1.5+i*.375,-2.07,1.10),(.33,.04,.14),'goldpaint',(1,1,1))
    elif t==7:                                   # kumkum and colour powder cones
        for i in range(12): x=-1.45+(i%6)*.58;y=-.30-(i//6)*.42;g.lathe((x,y,.88),[(.21,0),(.22,.06),(.20,.07),(.01,.40)],'plain',BR[(i*2+i//6)%7],n=16)
    else:                                        # fruit
        for i in range(8): heap(g,-1.35+(i%4)*.9,-.30-(i//4)*.42,.90,.26,.22,[(.90,.08,.05),(.95,.48,.03),(.45,.62,.08),(.95,.78,.15)][(i+i//4)%4],r,26,.075)
    if t not in(0,4):
        for i in range(12):
            for j in range(4): g.lathe((-1.65+i*.3,.80,2.52-j*.085),[(.004,-.045),(.05,0),(.004,.045)],'plain',FL[[0,1,3][i%3]],n=5)
    for x in(-.8,.8): g.lathe((x,-.6,2.45),[(.01,-.11),(.10,0),(.01,.11)],'emit',(1,.86,.6),n=8)
    return g
NAMES=[('పూలు','FLOWERS'),('కొబ్బరికాయలు','COCONUTS'),('గాజులు','BANGLES'),('ఇత్తడి దీపాలు','BRASS LAMPS'),('బొమ్మల దుకాణం','TOY SHOP'),('మిఠాయిలు','SWEETS'),('పట్టు చీరలు','SILK SAREES'),('కుంకుమ','KUMKUM'),('పండ్లు','FRUITS')]
def market(rows,night=False,vox=.035,signs=True,lit=True,name='mk'):
    """rows: (a0,a1,b,facing) with facing +1 (toward +b) or -1"""
    r=np.random.default_rng(12);cl=lib_coll(name+'_st');[stall(k,r).build(f'{name}s{k:02d}',coll=cl) for k in range(18)];stall(19,r,True).build(f'{name}s18',coll=cl)
    P=[];I=[];R=[];pp=[];hh=[];B=Beads();n=0;last=-1
    for a0,a1,b,f in rows:
        for a in np.arange(a0+1.9,a1-1.8,3.95):
            k=int(r.integers(18));k=(k+1)%18 if k%9==last%9 else k;hs=HEROSHOP[0];H_=hs is not None and abs(a-hs[0])<1.9 and abs(b-hs[1])<.5;k=4 if H_ else k;last=k;P.append((a,b,.14));I.append(18 if H_ else k);R.append(0 if f>0 else math.pi);n+=1
            if H_: HEROSHOP[0]=(a,b)
            else: pp.append((a+r.uniform(-.7,.7),b-f*1.45));hh.append(f*math.pi/2)
            for q in range(0 if H_ else int(r.integers(2,5))): pp.append((a+r.uniform(-1.6,1.6),b+f*r.uniform(.45,1.25)));hh.append(-f*math.pi/2+r.normal(0,.4))
            if signs: nm=NAMES[k%9];uvquad(f'{name}sg{n}',W(a,b+f*.80,2.98),2.7,.56,sign(*nm,bg=[(150,18,24),(20,92,60),(18,58,130),(170,70,8)][k%4],fg=(255,236,150),w=1024,h=212),ANG[0]+f*math.pi/2,emit=.9 if night else .15)
            if night: t=np.linspace(-1.95,1.95,14);B.add(np.c_[a+t,np.full(14,b+f*.82),np.full(14,2.70)],6+(np.arange(14)+k)%6,.15)
            if night and lit and n%2==0: lamp(W(a,b+f*.9,2.45),900,(1,.74,.42),.25)
    put(scatter(name,cl,np.array(P),I,np.array(R),1.));pp=np.array(pp);hh=np.array(hh)+ANG[0];ok=free(pp[:,0],pp[:,1]);pp=pp[ok];hh=hh[ok];m=len(pp);wh=r.integers(0,NC,m);X=W(pp[:,0],pp[:,1],.14)
    Crowd(library(vox,0,name+'p'),wh,lambda f:(X,hh,np.zeros(m),np.ones(m,bool)),name+'ppl')
    if night: put(B.build(name+'l',True))
    print('stalls',n,'shoppers',m)
def flags(P,sc,rot,cols,name='flg',world_=False):
    """silk flags that wave: eight phases of a wave per colour, stepped through in time"""
    cl=lib_coll(name+'_l');K=8;C=[(.95,.30,.01),(.98,.62,.02),(.82,.03,.05),(.04,.40,.15),(.84,.05,.34),(.05,.30,.66)]
    for c in range(6):
        for k in range(K):
            g=Geo();nx,nz=12,3;x=np.linspace(0,1,nx);V=[]
            for j in range(nz):
                h=.55*(1-x*.85)*(1-j);y=.20*x**.8*np.sin(5.2*x-2*math.pi*k/K+.3*j);V.append(np.c_[x*1.9,y,h-.10*x+.05*np.sin(6*x-2*math.pi*k/K)*x])
            V=np.concatenate(V);F_=[[j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1] for j in range(nz-1) for i in range(nx-1)];g.add(V,F_,'cloth',C[c]);g.build(f'{name}{c}{k}',coll=cl)
    P=np.asarray(P,'f8');n=len(P);r=np.random.default_rng(3);ph=r.integers(0,K,n);cols=np.asarray(cols);ix=lambda f:cols*K+(f//2+ph)%K
    o=scatter(name,cl,P,ix(1),np.broadcast_to(rot,(n,))+r.normal(0,.18,n),sc);bpy.app.handlers.frame_change_pre.append(lambda s,*a:move(o,idx=ix(s.frame_current)))
    if not world_: put(o)
    print('flags',n);return o
def bunting(g,p,q,sag,k0=0,step=.55,B=None,night=False):
    p,q=np.array(p,'f8'),np.array(q,'f8');n=max(4,int(np.linalg.norm(q-p)/step));u=(q-p)[:2]/np.linalg.norm((q-p)[:2])
    for k in range(n):
        t=(k+.5)/n;x=p+(q-p)*t-[0,0,sag*4*t*(1-t)];d=np.array([*u*.21,0]);g.add([x-d,x+d,x-[0,0,.52]],[[0,1,2],[2,1,0]],'cloth',BR[(k+k0)%7])
    if night: t=np.linspace(0,1,n+1);X=p+(q-p)*t[:,None];X[:,2]-=sag*4*t*(1-t)-.05;B.add(X,6+(np.arange(n+1)+k0)%6,.17)
def arch(g,B,a,hw,h,night,txt=None):
    """festival gateway across the way: striped pillars, flower arch, lights"""
    for s in(1,-1):
        for k in range(int(h*.72/.6)): g.lathe((a,s*hw,k*.6),[(.55,0),(.55,.6)],'cloth',BR[[0,1][k%2]],n=14)
        g.lathe((a,s*hw,0),[(.95,0),(.95,.5),(.6,.7)],'plaster',(.92,.84,.66),n=14);kalasam(g,(a,s*hw,h*.72),2.0)
    th=np.linspace(0,math.pi,90);P=np.c_[np.full(90,a),hw*np.cos(th),h*.66+np.sin(th)**.8*h*.34]
    for off,i,c in((0,0,.50),(.42,1,.50),(-.42,2,.50),(.80,3,.36),(-.80,4,.36)): B.add(P+[0,0,off],i,c)
    for k in range(4,86,3): B.drop(P[k]-[0,0,.9],1.1+.7*abs(math.cos(th[k])),[0,3,1,2][k%4],.20)
    if night:
        for off in(1.15,-1.1):
            for d in(.3,-.3): B.add(P[::1]+[d,0,off],6+np.arange(90)//3%6,.26)
        for s in(1,-1):
            t=np.linspace(0,1,140);B.add(np.c_[a+.62*np.cos(t*40),s*hw+.62*np.sin(t*40),.7+t*h*.64],6+np.arange(140)//8%6,.20)
    if txt: g.box((a,0,h*.80),(.16,hw*1.25,1.9),'paint',(.55,.02,.03));uvquad(f'archsg{a}',W(a+.10,0,h*.80),hw*1.2,1.75,sign(*txt,bg=(140,10,16),fg=(255,226,120),w=1536,h=320),ANG[0],emit=1.1 if night else .2)
def panel(g,B,a,b,kind):
    """light-bulb picture on a dark frame, as set up in temple towns for festivals: wheel, lotus, or the Namam"""
    R=2.7;z=4.6;g.box((a-.12,b,z),(.10,6.1,6.3),'plain',(.012,.015,.05))
    for s in(1,-1): g.box((a-.2,b+s*2.9,z/2+1.),(.16,.16,z+4.4),'metal',(.5,.45,.35))
    def add(y,zz,i,s=.15): B.add(np.c_[np.full(len(y),a),b+y,z+zz],i,s)
    t=np.linspace(-1,1,42)
    for s in(1,-1): add(t*2.95,np.full(42,s*3.05),6+np.arange(42)%6);add(np.full(42,s*2.95),t*3.05,6+np.arange(42)%6)
    T_=lambda n:np.arange(n)/n*2*math.pi
    if kind==0:
        for rr,i in((2.0,6),(1.75,11),(.55,7)): q=T_(int(rr*44));add(rr*np.cos(q),rr*np.sin(q),i)
        for k in range(16): q=k/16*2*math.pi;u=np.linspace(.6,1.7,8);add(u*math.cos(q),u*math.sin(q),[9,10][k%2]);u=np.linspace(2.1,2.65,5);add(u*np.cos(q+.25*(u-2.1)),u*np.sin(q+.25*(u-2.1)),7)
    elif kind==1:
        for lay,(L,n,i) in enumerate(((2.5,9,10),(1.8,7,7),(1.1,5,6))):
            for k in range(n):
                q=math.pi*(k+.5)/n;u=np.linspace(0,1,22)
                for s in(1,-1): w=s*.38*np.sin(u*math.pi)*L*.45;add(L*u*math.cos(q)-w*math.sin(q),-1.3+L*u*math.sin(q)+w*math.cos(q),i)
        add(t*2.4,-1.6+.25*t**2,8);add(t*2.,-2.0+.25*t**2,8)
    else:
        u=np.linspace(0,1,30)
        for o in(0,.18,.36):
            for s in(1,-1): add(np.full(30,s*(.95+o)),-.9+3.2*u,11)
            q=np.linspace(math.pi,2*math.pi,24);add((.95+o)*np.cos(q),-.9+(.95+o)*np.sin(q),11)
        for o in(-.12,.06): add(np.full(30,o),-1.1+3.4*u,7)
def chariot(g,B,a,b,night):
    """a flower-decked wooden car (ratham) with silk canopy; its curtains are closed"""
    P=lambda x,y,z:(a+x,b+y,z);WD=(.44,.22,.09)
    for sx in(1,-1):
        for sy in(1,-1):
            for o in(0,): 
                th=np.linspace(0,2*math.pi,25)[:-1];V=np.r_[[P(sx*1.5+1.05*math.cos(t),sy*2.,1.05+1.05*math.sin(t)) for t in th],[P(sx*1.5+1.05*math.cos(t),sy*2.35,1.05+1.05*math.sin(t)) for t in th]];i=np.arange(24);j=(i+1)%24;g.add(V,np.stack([i,j,j+24,i+24],1),'paint',WD);g.add(V,[[0,k+1,k+2,k+2] for k in range(0,22)]+[[24,24+k+2,24+k+1,24+k+1] for k in range(0,22)],'paint',(.62,.10,.04))
                for k in range(8): q=k/8*2*math.pi;u=np.linspace(.2,.9,6);B.add(np.c_[a+sx*1.5+u*np.cos(q),np.full(6,b+sy*2.40),1.05+u*np.sin(q)],[1,3][k%2],.16)
    g.box(P(0,0,1.9),(5.2,3.8,.5),'carved',(.9,.5,.24));g.box(P(0,0,2.5),(4.6,3.4,.8),'carved',(1.,.60,.28));g.box(P(0,0,3.0),(5.,3.8,.2),'goldpaint',(1,1,1))
    for sx in(1,-1):
        for sy in(1,-1): g.lathe(P(sx*1.9,sy*1.4,3.1),[(.16,0),(.14,2.8),(.24,3.0)],'goldpaint',(1,1,1),n=10)
    g.box(P(0,0,4.5),(3.0,2.2,2.8),'cloth',(.70,.02,.05));z=6.0
    for k in range(6):
        w0,w1=2.5-.34*k,2.28-.34*k;c=BR[[0,1][k%2]];V=[P(x*w,y*w*.78,z+h) for w,h in((w0,0),(w1,1.02)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];g.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],'cloth',c)
        for (x0,y0),(x1,y1) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            n_=max(2,5-k//2)
            for q in range(n_): u,v=q/n_,(q+1)/n_;B.swag(P((x0+(x1-x0)*u)*w0,(y0+(y1-y0)*u)*w0*.78,z),P((x0+(x1-x0)*v)*w0,(y0+(y1-y0)*v)*w0*.78,z),.32,[0,3,1][q%3],.19,alt=[2,4][k%2])
            if night: t=np.linspace(0,1,22);B.add(np.c_[a+(x0+(x1-x0)*t)*w0*1.02,b+(y0+(y1-y0)*t)*w0*.80,np.full(22,z+.14)],6+(np.arange(22)+k)%6,.17)
        z+=1.0
    g.lathe(P(0,0,z),[(.55,0),(.62,.25),(.3,.5),(.01,.55)],'gold',n=16);kalasam(g,P(0,0,z+.4),1.5)
def fireworks(C,seed=4,size=1.):
    """C: burst centres (world). Each bursts, droops and fades; short trails follow every spark"""
    r=np.random.default_rng(seed);cl=lib_coll('fw_l');COL=[(1,.28,.03),(1,.04,.10),(.06,.95,.15),(.08,.25,1),(1,.62,.12),(.70,.08,1)]
    for k,c in enumerate(COL):
        g=Geo();g.lathe((0,0,0),[(.01,-.5),(.5,0),(.01,.5)],'plain',(1,1,1),n=5);o=g.build(f'fw{k}',coll=cl);o.data.materials[0]=nmat(f'fwm{k}',c,5.)
    M,TR=130,9;C=np.asarray(C,'f8');n=len(C);d=r.normal(size=(n,M,3));d/=np.linalg.norm(d,axis=2)[...,None];v=d*r.uniform(.86,1.,(n,M,1));R=r.uniform(20,30,n)*size;t0=np.arange(n)*13-26+r.integers(0,8,n);per=n*13;ix=np.repeat(r.integers(0,6,n),M*TR).copy();alt=np.tile(np.repeat(r.random(M)<.3,TR),n);ix[alt]=(ix[alt]+4)%6
    def at(f):
        P=np.zeros((n,M,TR,3));S=np.zeros((n,M,TR))
        for k in range(TR):
            t=((f-t0)%per-k*1.5)/FPS;on=(t>0)&(t<1.9);e=1-np.exp(-2.6*np.maximum(t,0));P[:,:,k]=C[:,None]+v*(R*e)[:,None,None]-np.array([0,0,1])*(4.2*np.maximum(t,0)**2*size)[:,None,None];S[:,:,k]=(on*np.clip((1.9-t)/.9,0,1))[:,None]*(.62-.055*k)*size
        return P.reshape(-1,3),S.ravel()
    P,S=at(1);o=scatter('fireworks',cl,P,ix,np.zeros(len(P)),S)
    def upd(s,*a): P,S=at(s.frame_current);o.data.attributes['iscl'].data.foreach_set('value',S.astype('f4'));move(o,P)
    bpy.app.handlers.frame_change_pre.append(upd)
def petals(box,n,z=(1,26),seed=6):
    """flower petals drifting down over the plaza"""
    r=np.random.default_rng(seed);cl=lib_coll('pt_l')
    for k in range(5): g=Geo();g.add([(-.055,0,0),(0,-.035,.012),(.055,0,0),(0,.035,.012)],[[0,1,2,3]],'plain',FL[k]);g.build(f'pt{k}',coll=cl)
    a0,a1,b0,b1=box;p=np.c_[r.uniform(a0,a1,n),r.uniform(b0,b1,n),r.uniform(*z,n)];v=r.uniform(.7,1.3,n);ph=r.uniform(0,6.28,n);H=z[1]-z[0]
    at=lambda f:np.c_[p[:,0]+.5*np.sin(1.7*f/FPS+ph),p[:,1]+.5*np.cos(1.3*f/FPS+ph),z[0]+(p[:,2]-z[0]-v*f/FPS)%H]
    o=put(scatter('petals',cl,at(1),r.integers(0,5,n),r.uniform(0,6.28,(n,3)),r.uniform(.8,1.5,n)));bpy.app.handlers.frame_change_pre.append(lambda s,*a:move(o,at(s.frame_current)))
def town_dress(ED,night):
    """garlands, light strings and flags on the buildings round the temple. ED: (p,q,z,dist,outward)"""
    B=Beads();F_=[];r=np.random.default_rng(9);nl=0
    for p,q,z,d,nr in ED:
        L=np.hypot(*(q-p));u=(q-p)/L
        if d<(330 if night else 230):
            st=(.55 if d<190 else .9) if night else .42;n=max(3,int(L/st));t=(np.arange(n)+.5)/n;X=p+np.outer(t*L,u)+nr*1.75;s=.20 if d<190 else .30
            if night: c=r.integers(0,6);B.add(np.c_[X,np.full(n,z-.28)],6+(c+(np.arange(n)//4)%2*(1+c%3))%6,s);B.add(np.c_[X,z-.50-.55*np.abs(np.sin(t*L*.9))],6+(c+3)%6,s*.9)
            else: B.add(np.c_[X,z-.42-.42*np.abs(np.sin(t*L*1.1))],[0,1,2,4][r.integers(4)],.34)
        if d<330 and r.random()<.55: F_+=[(*(p+nr*.3),z+3.4)]
        if night and d<210 and L>7 and nl<70: nl+=1;lamp((*((p+q)/2+nr*4.5),z-7),3600,[(1,.16,.55),(.20,.42,1),(1,.52,.12),(.20,1,.45),(.68,.22,1)][nl%5],.4)
    if F_:
        F_=np.array(F_);g=Geo()
        for x in F_: g.box(x-[0,0,1.5],(.07,.07,3.9),'goldpaint',(1,1,1))
        g.build('roofpoles');flags(F_,1.25,ANG[0]+2.6,r.integers(0,6,len(F_)),'rflg',True)
    o=B.build('townlights',night);o.location=(0,0,0);o.rotation_euler=(0,0,0)
def free(a,b):
    o=np.ones(len(a),bool)
    for x,y,R in CLEAR: o&=np.hypot(a-x,b-y)>R
    return o
def crowd(boxes,vox=.035,seed=14,name='melac',walk=.35):
    """boxes: (a0,a1,b0,b1,n,heading or None). Mostly standing and looking toward the temple, some walking both ways"""
    r=np.random.default_rng(seed);A=[];Bb=[];H=[];V_=[];L0=[];L1=[]
    for a0,a1,b0,b1,n,h in boxes:
        a=r.uniform(a0,a1,n);b=r.uniform(b0,b1,n);al=(a1-a0)>(b1-b0);w=r.random(n)<walk;s=np.where(r.random(n)<.55,-1,1);hd=np.where(w,np.where(s<0,math.pi,0) if al else s*math.pi/2,(h if h is not None else math.pi)+r.normal(0,.5,n));A.append(a);Bb.append(b);H.append(hd);V_.append(np.where(w,r.uniform(.7,1.15,n),0));L0.append(np.c_[np.full(n,a0 if al else b0),np.full(n,a1 if al else b1)]);L1.append(np.full(n,al))
    a,b,h,v,lm,al=map(np.concatenate,(A,Bb,H,V_,L0,L1));ok=free(a,b);v=np.where([any(abs(y-Y)<R and x0-9<X<x1+9 for X,Y,R in CLEAR) for y,x0,x1 in zip(b,a,a)],0,v) if CLEAR else v;a,b,h,v,lm,al=[q[ok] for q in(a,b,h,v,lm,al)];n=len(a);wh=r.integers(0,NC,n);o=r.uniform(0,5,n)
    def base(f):
        t=(f-1+T0[0])/FPS;wr=lambda x:lm[:,0]+(x-lm[:,0])%(lm[:,1]-lm[:,0]);aa=np.where(al&(v>0),wr(a+np.cos(h)*v*t),a);bb=np.where(~al&(v>0),wr(b+np.sin(h)*v*t),b);return W(aa,bb,.14),h+ANG[0],v*t+o,v==0
    Crowd(library(vox,0,name+'l'),wh,base,name);print('festival crowd',n)
def tank(night,vox):
    """Swami Pushkarini on a festival evening: people all round the railing, flags, pennants and coloured light on the paving"""
    Q=np.array([[42,66],[83,63],[100,180],[60,182]],'f8');cq=Q.mean(0);r=np.random.default_rng(41);Z=temple.Z0;n=1100
    k=r.integers(0,4,n);t=r.random(n);sc=1.37+.30*r.random(n)**1.6;E=(Q[k]*(1-t)[:,None]+Q[(k+1)%4]*t[:,None]-cq)*sc[:,None]*np.where(k%2==1,1,1)[:,None]+cq;h=np.arctan2(*(cq-E).T[::-1])+r.normal(0,.6,n);P=np.c_[E,np.full(n,Z+.14)];z=np.zeros(n)
    Crowd(library(vox,0,'tankl'),r.integers(0,NC,n),lambda f:(P,h,z,np.ones(n,bool)),'tankcrowd')
    g=Geo();B=Beads();PF=[];V=cq+(Q-cq)*1.345
    for j in range(4):
        p,q=V[j],V[(j+1)%4];m=int(np.hypot(*(q-p))/8.5);X=[p+(q-p)*i/m for i in range(m+1)]
        for i in range(m):
            x=np.r_[X[i],Z];y=np.r_[X[i+1],Z];g.box(x+[0,0,3.4],(.08,.08,6.8),'goldpaint',(1,1,1));PF.append(x+[0,0,6.2]);bunting(g,x+[0,0,5.2],y+[0,0,5.2],.8,i+j,B=B,night=night)
            if night and i%2==0: lamp((x+y)/2+[*((X[i]-cq)*.06),4.2],5200,[(1,.10,.48),(.12,.30,1),(1,.52,.12),(.15,1,.35)][(i//2+j)%4],.4)
    g.build('tankdec');flags(PF,1.35,2.2,np.arange(len(PF))%6,'tflg',True)
    if B.P: o=B.build('tankl2',True);o.location=(0,0,0);o.rotation_euler=(0,0,0)
def tirumala_fest(night,ED,queue,vox,cam=None):
    """everything for the plaza in front of the temple and the streets round it"""
    frame(temple.tw(0,0,0),temple.ANG);g=Geo();B=Beads();r=np.random.default_rng(2)
    market([(124,160,-27,1),(165,201,-27,1),(206,258,-27,1),(124,160,-32.3,-1),(165,201,-32.3,-1),(206,258,-32.3,-1),(120,160,-38.4,1),(165,201,-38.4,1),(206,258,-38.4,1),(120,160,45,-1),(165,201,45,-1),(206,258,45,-1)]+([] if queue else [(-10,66,-58.5,1)]),night,max(vox,.03))
    arch(g,B,243,14,13,night,('శ్రీవారి బ్రహ్మోత్సవాలు','SRIVARI BRAHMOTSAVAM'));chariot(g,B,176,-15.5,night)
    for s in(1,-1):
        for k,y in enumerate((17.5,25.,32.5)): panel(g,B,101.5,s*y,[0,1,2][k])
        for k in range(20): a=122+k*7;bunting(g,(a,s*21,7.7),(a+3,42.4 if s>0 else -27.3,3.9),1.0,k,B=B,night=night)
    for k in range(14):
        a=205+k*4.; 
        if a<258: bunting(g,(a,-32.9,4.7),(a+1.5,-37.8,4.7),.4,k*2,.45,B,night)
    PF=[]
    for s in(1,-1):
        for k in range(12):
            a=126+k*12
            if abs(a-243)<4: continue
            x=(a,s*11.6);g.lathe((*x,0),[(.42,.1),(.42,.5),(.18,.62),(.05,.7),(.05,8.8)],'goldpaint',(1,1,1),n=8);PF.append((*x,8.1))
            for j in range(4): B.add(np.c_[x[0]+.46*np.cos(np.arange(12)*.5236),x[1]+.46*np.sin(np.arange(12)*.5236),np.full(12,.55+j*.13)],[0,1,2,3][j],.19)
            if night: t=np.linspace(0,1,60);B.add(np.c_[x[0]+.13*np.cos(t*50),x[1]+.13*np.sin(t*50),.8+t*7.8],6+(k+np.arange(60)//10)%6,.14)
        for k in range(16): a=-32+k*7.4;PF.append((a,s*40.3 if s>0 else -40.3,10.1));g.box((a,s*40.3,8.6),(.06,.06,3.9),'goldpaint',(1,1,1))
    PF=np.array(PF);flags(PF,np.where(PF[:,2]<9,1.7,1.2),2.2,np.arange(len(PF))%6)
    put(g.build('mela'));put(B.build('melafl',True));town_dress(ED,night)
    tank(night,max(vox,.03))
    bx=[(112,172,12.5,20,420,None),(180,236,12.5,20,340,None),(112,171,-25.5,-12.6,1500,None),(181,236,-25.5,-12.6,950,None),(112,238,22.5,42.5,1100,None),(118,256,-37.3,-35.9,430,None),(118,256,-34.9,-33.3,430,None),(109.5,126,-10.6,10.6,330,None),(122,178,-10.6,10.6,1150,None),(174,238,-10.6,10.6,900,None),(246,262,-24,40,420,None),(-58,98,43.5,61,640,None),(-61,-43,-60,60,230,None)]
    if not queue: bx.append((-58,98,-57,-43.5,520,None))
    crowd(bx,max(vox,.03))
    if night:
        for a in(128,164,200,236):
            for s in(1,-1): lamp(W(a,s*30,6.2),16000,[(1,.10,.48),(.12,.30,1),(1,.50,.10),(.15,1,.35)][(a//36+(s>0))%4],.5)
        for s in(1,-1): lamp(W(176+s*5,-9,1.),5000,(1,.70,.35),.3,80,W(176,-15.5,7))
def street_fest(loc,night):
    """the same festival on the temple street in Tirupati town"""
    frame(loc,0.);g=Geo();B=Beads();PF=[]
    market([(28,148,8.4,-1),(28,148,-8.4,1)]+([(-34,-104,8.4,-1)[:0] or (-150,-34,8.4,-1),(-150,-34,-8.4,1)]),night,.035,name='ms')
    for x in list(range(26,150,10))+list(range(-30,-190,-10)):
        for s in(1,-1): g.box((x,s*11.7,4.2),(.08,.08,8.4),'goldpaint',(1,1,1));PF.append((x,s*11.7,7.8))
    for s in(1,-1):
        for k,x in enumerate(list(range(26,140,10))+list(range(-180,-40,10))): bunting(g,(x,s*11.7,6.4),(x+10,s*11.7,6.4),.7,k,B=B,night=night)
    if night:
        for k,x in enumerate(range(-40,-180,-12)): bunting(g,(x,-11.5,7.2),(x,11.5,7.2),1.2,k,B=B,night=True)
    flags(PF,1.5,1.9,np.arange(len(PF))%6,'sflg');put(g.build('smela'))
    if B.P: put(B.build('smelafl',True))
from temple import uvquad
def cloth_motifs(V,C,base,gold,step=.085,r=.016,zmin=.20):
    """small woven gold flowers, staggered, on every part of a garment that has its base colour"""
    C=C.copy();base=np.array(base);m=np.all(np.abs(C-base)<1e-4,1)&(V[:,2]>zmin);u=np.arctan2(V[:,1],V[:,0])*.17;v=V[:,2];row=np.floor(v/step);uu=(u/step+.5*(row%2))%1-.5;vv=(v/step)%1-.5
    d=np.hypot(uu,vv)*step;an=np.arctan2(vv,uu);C[m&(d<r*(.72+.28*np.cos(5*an)))]=gold;C[m&(d<r*.28)]=base*.5;return C
def heroshop():
    """the toy shop seen close up: painted wooden dolls, elephants and cars on wheels, tops, drums, rings, spinning pinwheels; its keeper, and a mother and child buying"""
    import qline as ql
    from people import human,SK,SDF
    from pilgrims import c8
    a,b=HEROSHOP[0];g=Geo();r=np.random.default_rng(31);ball=lambda p,s,c,n=14,m='plain':g.lathe(p,[(.001,-s),(s*.5,-s*.87),(s*.87,-s*.5),(s,0),(s*.87,s*.5),(s*.5,s*.87),(.001,s)],m,c,n=n)
    T=[(.80,.02,.03),(.98,.60,.02),(.04,.40,.12),(.04,.20,.66),(.90,.05,.34),(.96,.28,.02),(.46,.05,.50),(.02,.46,.50)];WOOD=(.86,.56,.26);IV=(.95,.90,.78);BK=(.02,.014,.012)
    def doll(x,y,z,s,c,c2,lady):                # Tirupati-style turned wooden doll: painted bands, hair, eyes, forehead mark
        pr=[(.050,0),(.056,.012),(.054,.05),(.046,.10),(.036,.135),(.041,.165),(.046,.195),(.040,.222),(.020,.236)];pr=[(q*s,w*s) for q,w in pr];g.lathe((x,y,z),pr,'paint',c,n=26)
        for zz,rr,cc in((.018,.0570,(.98,.72,.10)),(.060,.0545,c2),(.075,.0520,(.98,.72,.10)),(.138,.0375,(.98,.72,.10)),(.196,.0470,c2)): g.lathe((x,y,z+zz*s),[(rr*s,-.005*s),((rr+.0022)*s,0),(rr*s,.005*s)],'paint',cc,n=26)
        h=z+.262*s;ball((x,y,h),.037*s,WOOD,24);g.lathe((x,y-.004*s,h+.004*s),[(.0375*s,0),(.0385*s,.012*s),(.030*s,.028*s),(.001,.037*s)],'plain',BK,n=24)
        if lady: ball((x,y-.030*s,h+.022*s),.018*s,BK);ball((x,y-.046*s,h+.030*s),.008*s,FL[0])
        else: g.lathe((x,y,h+.014*s),[(.040*s,0),(.045*s,.012*s),(.040*s,.030*s),(.016*s,.050*s),(.001,.056*s)],'paint',c2,n=24);ball((x,y+.040*s,h+.028*s),.007*s,(.98,.72,.10))
        for q in(1,-1): ball((x+q*.0135*s,y+.0335*s,h+.003*s),.0052*s,IV,10);ball((x+q*.0135*s,y+.0375*s,h+.003*s),.0028*s,BK,8);g.box((x+q*.0135*s,y+.0350*s,h+.0115*s),(.011*s,.003*s,.0022*s),'plain',BK)
        g.box((x,y+.0355*s,h-.0150*s),(.013*s,.003*s,.0035*s),'plain',(.62,.03,.03));ball((x,y+.0365*s,h+.0155*s),.0026*s,(.80,.02,.03),8)
    def wheelset(x,y,z,l,w,R,c):
        g.box((x,y,z+R*1.15),(l,w,.018),'paint',c)
        for q in(1,-1):
            for e in(1,-1): th=np.linspace(0,2*math.pi,19)[:-1];cx=x+q*l*.36;cy=y+e*(w/2+.008);V=np.r_[[[cx,cy+.010,z+R]],np.c_[cx+R*np.cos(th),np.full(18,cy+.010),z+R+R*np.sin(th)],np.c_[cx+R*np.cos(th),np.full(18,cy-.010),z+R+R*np.sin(th)]];g.add(V,[[0,1+k,1+(k+1)%18,1+(k+1)%18] for k in range(18)]+[[1+k,1+(k+1)%18,19+(k+1)%18,19+k] for k in range(18)],'paint',T[1]);ball((cx,cy+.012,z+R),.009,T[0],8)
    def top(x,y,z,s,c): g.lathe((x,y,z),[(.001,0),(.008*s,.012*s),(.045*s,.055*s),(.060*s,.078*s),(.050*s,.098*s),(.018*s,.108*s),(.012*s,.112*s),(.012*s,.150*s),(.016*s,.156*s),(.001,.160*s)],'paint',c,n=26);[g.lathe((x,y,z+q*s),[(rr*s,-.004*s),((rr+.003)*s,0),(rr*s,.004*s)],'paint',cc,n=26) for q,rr,cc in((.066,.0525,IV),(.086,.0570,(.98,.72,.10)))]
    def drum(x,y,z,s,c):
        g.lathe((x,y,z),[(.085*s,0),(.090*s,.01*s),(.070*s,.075*s),(.090*s,.14*s),(.085*s,.15*s)],'paint',c,n=28);g.lathe((x,y,z+.150*s),[(.086*s,0),(.001,.002)],'plain',IV,n=28)
        for k in range(10): t=k*.628;g.box((x+.082*s*math.cos(t),y+.082*s*math.sin(t),z+.075*s),(.005,.005,.145*s),'plain',IV)
        for q in(0,.15): g.lathe((x,y,z+q*s),[(.088*s,-.006*s),(.094*s,0),(.088*s,.006*s)],'goldpaint',(1,1,1),n=28)
    def rings(x,y,z,s):
        g.lathe((x,y,z),[(.075*s,0),(.075*s,.014*s),(.010*s,.016*s),(.010*s,.25*s)],'paint',WOOD,n=22);ball((x,y,z+.255*s),.022*s,T[0])
        for k in range(6): R=(.072-.008*k)*s;g.lathe((x,y,z+(.034+.034*k)*s),[(R*.6,-.016*s),(R*.95,-.010*s),(R,0),(R*.95,.010*s),(R*.6,.016*s)],'paint',T[k],n=26)
    def car(x,y,z,s,c):
        wheelset(x,y,z,.26*s,.11*s,.030*s,c);g.box((x,y,z+.070*s),(.27*s,.115*s,.060*s),'paint',c);g.box((x-.01*s,y,z+.120*s),(.145*s,.100*s,.055*s),'paint',IV)
        for q in(-.045,.025): g.box((x+q*s,y+.0505*s,z+.120*s),(.055*s,.003,.036*s),'plain',(.10,.30,.45))
        g.box((x,y+.058*s,z+.070*s),(.25*s,.003,.010*s),'goldpaint',(1,1,1));ball((x+.136*s,y+.035*s,z+.072*s),.010*s,(.98,.85,.4),8)
    # wooden elephant and horse, carved once and repeated in several colours
    def beast(kind):
        S=SDF();m=(1,1,1)
        if kind=='e':
            S.ell([0,0,.115],[.095,.052,.062],m,.02);S.ell([.095,0,.145],[.046,.040,.048],m,.02);S.cap([.130,0,.130],[.158,0,.062],.019,.013,m,.015);S.cap([.158,0,.062],[.180,0,.052],.013,.010,m,.008);S.cap([-.092,0,.135],[-.108,0,.080],.006,.004,m,.004)
            for y in(1,-1): S.ell([.078,y*.044,.145],[.030,.008,.036],m,.004);[S.cap([x,y*.028,.09],[x,y*.030,.012],.021,.020,m,.012) for x in(.055,-.058)];S.cap([.128,y*.018,.118],[.162,y*.022,.108],.006,.003,(.98,.93,.80),.002)
        else:
            S.ell([0,0,.135],[.088,.038,.044],m,.02);S.cap([.066,0,.150],[.112,0,.225],.030,.022,m,.02);S.cap([.112,0,.230],[.160,0,.200],.022,.014,m,.012);S.cap([-.085,0,.150],[-.112,0,.075],.013,.006,BK,.006);S.cap([.060,0,.185],[.100,0,.250],.012,.010,BK,.006)
            for y in(1,-1): S.cap([.108,y*.012,.244],[.110,y*.013,.262],.007,.003,m,.004);[S.cap([x,y*.022,.11],[x,y*.024,.012],.014,.011,m,.010) for x in(.058,-.060)]
        V,F,C=S.mesh(.0034);return V,F,C
    BE={k:beast(k) for k in'eh'};nb=[0]
    def animal(kind,x,y,z,s,c):
        V,F,C=BE[kind];w=np.all(np.abs(C-1)<.02,1);C=C.copy();cl=np.array(c);C[w]=cl
        bk=V[:,0]+.004;sad=w&(np.abs(bk)<.042)&(V[:,2]>.112);C[sad]=T[0] if c is not T[0] else T[2];C[w&(np.abs(np.abs(bk)-.042)<.005)&(V[:,2]>.108)]=(.98,.72,.10);C[sad&(((bk/.021+.5)%1-.5)**2+((V[:,2]/.021)%1-.5)**2<.05)]=(.98,.72,.10)
        ey=(.118,.036,.158) if kind=='e' else (.134,.017,.222)
        nb[0]+=1;o=obj(f'toy{nb[0]}',mesh(f'toym{nb[0]}',V,F,[MAT('paint')],None,C,True,link=False));o.location=W(a+x,b+y,.14+z+.040*s);o.scale=(s,)*3;o.rotation_euler=(0,0,ANG[0]);wheelset(x,y,z,.24*s,.10*s,.022*s,T[1] if c is not T[1] else T[3])
        for q in(1,-1): ball((x+ey[0]*s,y+q*ey[1]*s,z+(.040+ey[2])*s),.0065*s,BK,8)
    for row,(y,z) in enumerate(((-.22,.89),(-.56,1.03),(-.90,1.17))):        # three stepped tiers covered with red cloth and a gold edge
        if row: g.box((0,y,z-.08),(3.36,.36,.16),'cloth',(.50,.02,.05));g.box((0,y+.183,z-.018),(3.36,.010,.030),'goldpaint',(1,1,1))
    for i in range(8):
        x=-1.47+i*.42;c=T[(i*3)%8]
        [lambda:animal('e',x,-.22,.89,1.25,c),lambda:car(x,-.22,.89,1.2,c),lambda:animal('h',x,-.22,.89,1.15,c),lambda:[top(x-.11,-.18,.89,1.,T[i%8]),top(x+.05,-.26,.89,1.15,T[(i+2)%8]),top(x+.15,-.14,.89,.85,T[(i+5)%8])]][i%4]()
        [lambda:[doll(x-.09,-.56,1.03,1.0,T[0],T[2],True),doll(x+.06,-.57,1.03,1.08,T[2],T[1],False)],lambda:drum(x,-.56,1.03,1.05,T[(i*2)%8]),lambda:rings(x,-.56,1.03,1.),lambda:[doll(x-.09,-.56,1.03,1.0,T[4],T[1],True),doll(x+.06,-.57,1.03,1.08,T[3],T[0],False)]][(i+1)%4]()
        if i not in(3,4): [lambda:rings(x,-.90,1.17,1.05),lambda:[doll(x-.10,-.90,1.17,1.15,T[6],T[1],True),doll(x+.07,-.91,1.17,1.25,T[5],T[3],False)],lambda:animal('e',x,-.90,1.17,1.2,T[(i+2)%8])][i%3]()
    for q,(zz,y) in enumerate(((1.18,-2.18),(1.88,-2.25))):                   # shelves behind: more dolls, balls, boxes with lids
        for i in range(12):
            x=-1.52+i*.277;k=(i+q)%4
            if k==0: doll(x-.05,y,zz,1.1,T[(i+1)%8],T[(i+4)%8],True);doll(x+.08,y,zz,1.2,T[(i+2)%8],T[(i+6)%8],False)
            elif k==1: ball((x,y,zz+.085),.085,T[(i+q)%8],24);g.lathe((x,y,zz+.085),[(.0850,-.010),(.0866,0),(.0850,.010)],'plain',IV,n=24)
            elif k==2: g.box((x,y,zz+.075),(.20,.16,.15),'paint',T[(i+3)%8]);g.box((x,y,zz+.158),(.215,.175,.022),'paint',T[(i+5)%8]);g.box((x,y+.082,zz+.075),(.030,.004,.15),'goldpaint',(1,1,1))
            else: drum(x,y,zz,1.1,T[(i+6)%8])
    for s in(1,-1):                                                           # garlands on the front posts, and a fringe of marigolds
        for j in range(34): ball((s*1.70,.03,2.5-j*.062),.040,FL[[0,1][(j//4)%2]])
    for i in range(36):
        x=-1.72+i*.0983
        for j in range(2): ball((x,.78,2.27-j*.046),.022,FL[[1,0][j%2]],10)
    def rattle(x,y,z,c): g.lathe((x,y,z),[(.010,0),(.010,.12),(.020,.125),(.045,.15),(.048,.175),(.030,.20),(.001,.205)],'paint',c,n=18)
    for i in range(7): x=-1.35+i*.45;g.box((x,.10,2.28),(.004,.004,.34),'plain',IV);rattle(x,.10,1.95,T[(i*2+1)%8])
    for k,(x,y) in enumerate(((1.95,.25),(2.15,.05),(1.85,.0))):              # balloons tied to the corner post
        for j in range(7):
            p=np.array([x+r.normal(0,.20),y+r.normal(0,.20),2.55+j*.13+r.uniform(-.05,.05)]);c=T[(j+k*3)%8];g.lathe(p,[(.004,-.175),(.014,-.165),(.050,-.13),(.105,-.05),(.125,.03),(.108,.095),(.060,.135),(.001,.150)],'paint',c,n=24);V=np.array([p-[0,0,.17],p-[0,0,.17]+[.004,0,0],[1.76,.05,1.25],[1.764,.05,1.25]]);g.add(V,[[0,1,3,2]],'plain',IV)
    for i in range(3): g.box((-1.05+i*1.05,-.032,.62),(.0,.0,.0),'plain',IV) if 0 else None
    put(g.build('heroshop')).location=W(a,b,.14)
    uvquad('toyprice',W(a-.62,b+.012,.62),.62,.27,sign('చెక్క బొమ్మలు','WOODEN TOYS',bg=(252,240,205),fg=(150,12,20),w=620,h=270),ANG[0]+math.pi/2,emit=.12)
    uvquad('toyprice2',W(a+.62,b+.012,.62),.62,.27,sign('గాలి మరలు','PINWHEELS',bg=(252,240,205),fg=(20,80,40),w=620,h=270),ANG[0]+math.pi/2,emit=.12)
    def pin(p,R,k,spd,name):                     # paper windmill; turns in the breeze
        q=Geo()
        for j in range(4):
            t=j*math.pi/2;c,s=math.cos(t),math.sin(t);D=lambda u,v,w:(u*c-v*s,w,u*s+v*c);cc=T[(k+j*3)%8]
            q.add([D(0,0,.004),D(R,0,.0),D(R*.95,R*.50,.012),D(R*.50,R*.52,.045),D(.0,R*.16,.030)],[[0,1,2,3],[0,3,4,4]],'plain',cc);q.add([D(R*.50,R*.52,.045),D(R*.95,R*.50,.012),D(R*.62,R*.20,.030)],[[0,1,2,2]],'plain',IV)
        g2=[(.001,-.014),(.012,0),(.001,.014)];q.lathe((0,.045,0),g2,'plain',T[1],n=10);o=q.build(name);o.location=p
        for f in(1,240): o.rotation_euler=(0,k+spd*f/FPS,ANG[0]);o.keyframe_insert('rotation_euler',frame=f)
        for fc in curves_(o): 
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    st=Geo()
    for i in range(9):
        x=-1.55+i*.3875;st.box((x,.30,2.03),(.008,.008,.32),'paint',WOOD);pin(W(a+x,b+.34,.14+1.94+(.0 if i%2 else .08)),.125,i,[3.1,-2.4,2.7,3.6][i%4],f'pin{i}')
    st.box((0,.30,2.20),(3.5,.02,.02),'paint',WOOD);put(st.build('pinrail')).location=W(a,b,.14)
    import fair;fair.people(a,b)
def curves_(o):
    ad=o.animation_data;A=ad.action
    try: return list(A.fcurves)
    except AttributeError: return [c for l in A.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
