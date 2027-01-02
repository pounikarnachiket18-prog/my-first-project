"""The temple town around the shrine: every real building footprint is kept, but dressed as pillared mandapams, tiled choultries and small shrines.
(Artistic choice: the real blocks are mostly plain lodges. Positions and sizes come from the map, the architecture is our design.)"""
from lib import *
from assets import *
from temple import tw,wt,eave,kuta,sala,kalasam,vault
import geo,temple,cv2
STONE=(.80,.68,.52);CRM=(.90,.80,.62);OCH=(.82,.56,.28);RED=(.56,.075,.035);WHT=(.88,.85,.78);SAND=(.72,.60,.46)
def stripes(g,p,q,z0,z1,w=.55,t=.10):
    """the red and white striped band of south Indian temple walls"""
    p,q=np.asarray(p,'f8'),np.asarray(q,'f8');e=q-p;L=np.hypot(*e);n=max(2,int(L/w));a=math.atan2(e[1],e[0]);u=e/L;c=p+np.outer((np.arange(n)+.5)/n*L,u)
    for col,o in((RED,0),(WHT,1)):
        for x in c[o::2]: g.box((*x,(z0+z1)/2),(L/n,t,z1-z0),'plaster',col,rz=a)
def minivimana(g,c,w,h,gold=False):
    """three-tier pyramidal shrine tower with a dome"""
    x,y,z=c;col=CRM if not gold else (1,.95,.85);m='plaster' if not gold else 'gold'
    for k in range(3):
        ww=w*(1-.24*k);hh=h*.20;g.box((x,y,z+hh*.5),(ww*.80,ww*.80,hh),m,np.array(col)*.9);g.rectsweep((x,y,z+hh*.72),ww*.42,ww*.42,eave(hh*.42,ww*.07),m,col)
        for a in(1,-1):
            for b in(1,-1): g.lathe((x+a*ww*.40,y+b*ww*.40,z+hh*1.12),[(ww*.07,0),(ww*.10,hh*.16),(ww*.07,hh*.36),(.01,hh*.55)],m,[RED,(.10,.36,.40)][k%2] if not gold else col,n=7)
            g.box((x+a*ww*.43,y,z+hh*.45),(ww*.08,ww*.26,hh*.7),'paint' if not gold else m,OCH);g.box((x,y+a*ww*.43,z+hh*.45),(ww*.26,ww*.08,hh*.7),'paint' if not gold else m,OCH)
        z+=hh
    g.lathe((x,y,z),[(w*.22,0),(w*.24,h*.04),(w*.31,h*.09),(w*.31,h*.16),(w*.24,h*.24),(w*.10,h*.30),(w*.05,h*.32)],m,col,n=16);kalasam(g,(x,y,z+h*.30),h*.16)
def hiproof(g,R,z,h):
    """hipped terracotta roof on an oriented rectangle"""
    (cx,cy),(a,b),an=R;an=math.radians(an)
    if b>a:a,b=b,a;an+=math.pi/2
    u=np.array([math.cos(an),math.sin(an)]);v=np.array([-u[1],u[0]]);c=np.array([cx,cy]);A,B=a/2+1.1,b/2+1.1;r=max(.3,A-B)
    P=[c-u*A-v*B,c+u*A-v*B,c+u*A+v*B,c-u*A+v*B,c-u*r,c+u*r];V=[[*p,z] for p in P[:4]]+[[*p,z+h] for p in P[4:]]
    g.add(np.array(V),[[0,1,5,4],[2,3,4,5]],'roof',(1.05,.80,.62));g.add(np.array(V),[[1,2,5],[3,0,4]],'roof',(1.05,.80,.62));g.box((*c,z+h+.05),(2*r+.4,.34,.30),'paint',RED,rz=an)
    for s in np.linspace(-1,1,3 if r>4 else 2): kalasam(g,(*(c+u*r*s),z+h+.1),1.25)
def town(T,test,near,far=430,night=False):
    g=Geo();r=np.random.default_rng(17);n=0;ED=[]
    for bb,c in geo.buildings():
        m=c.mean(0)
        if not test(m): continue
        P=np.asarray(c[:-1] if np.allclose(c[0],c[-1]) else c,'f8');cr=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);A=.5*abs(cr)
        if A<12: continue
        if cr<0:P=P[::-1]
        zz=T(P[:,0],P[:,1]);z0,z1=float(zz.min()),float(zz.max());d=near(m);fl=1 if A<160 else (2 if r.random()<.75 or d<170 else 3);fh=3.9;H=fl*fh;z=z1+.9;n+=1
        col=np.array([CRM,STONE,(.93,.74,.48),WHT,SAND][r.integers(5)]);g.extr(P,z0-1,z,'granite',(1.0,.84,.66));g.extr(P,z,z+H,'plaster',col*.80,'steps',(.98,.62,.42))
        R=cv2.minAreaRect(P.astype('f4'));rect=A/max(1e-3,R[1][0]*R[1][1])>.86
        if d<far:
            for p,q in zip(P,np.roll(P,-1,0)):
                e=q-p;L=np.hypot(*e)
                if L<1.5: continue
                a=math.atan2(e[1],e[0]);nr=np.array([e[1],-e[0]])/L;u=e/L;stripes(g,p+nr*.10,q+nr*.10,z-.95,z-.02);ED.append((p,q,z+H,d,nr))
                k=max(1,int(L/2.9))
                for f in range(fl):               # open pillared gallery on every floor: dark recess, carved pillars, brackets, deep eave
                    zf=z+f*fh;c0=(p+q)/2;g.box((*(c0+nr*.06),zf+1.75),(L-.3,.10,2.9),'dark',rz=a);g.box((*(c0+nr*.45),zf+.08),(L+.6,1.1,.18),'plaster',STONE,rz=a)
                    if night: [g.box((*(p+u*(L*(i+.5)/k)+nr*.13),zf+1.55),(min(1.9,L/k*.66),.05,2.1),'glass',rz=a) for i in range(k)]     # lamplight in the galleries
                    for i in range(k+1):
                        x=p+u*(L*i/k)+nr*.62;g.box((*x,zf+.45),(.50,.50,.70),'carved',(1.0,.84,.66),rz=a);g.box((*x,zf+1.75),(.32,.32,2.0),'carved',(1.0,.86,.70),rz=a);g.box((*x,zf+2.85),(.72,.46,.26),'carved',(1.0,.84,.66),rz=a)
                    g.box((*(c0+nr*.55),zf+3.12),(L+1.0,.60,.30),'plaster',CRM,rz=a);g.box((*(c0+nr*.95),zf+3.42),(L+2.2,1.5,.16),'paint',RED if f==fl-1 else OCH,rz=a);g.box((*(c0+nr*.80),zf+3.58),(L+1.9,1.2,.18),'plaster',WHT,rz=a)
                if not(rect and A<700):            # parapet of little shrines
                    k=max(1,int(L/5.2))
                    for i in range(k): x=p+u*(L*(i+.5)/k)+nr*.2;sala(g,(*x,z+H),2.1,1.0,1.35,'plaster',[CRM,(.16,.40,.42),(.86,.45,.30)][i%3],a-math.pi/2)
                    kuta(g,(*(p+nr*.1),z+H),1.25,1.7,'plaster',WHT)
        if rect and A<700: hiproof(g,R,z+H+.05,min(R[1])*.34)
        elif A>=250 and d<far*1.4:
            x=np.array(R[0]) if rect else None
            if x is None or cv2.pointPolygonTest(P.astype('f4'),(float(x[0]),float(x[1])),False)<0: x=P[0]*.0+(P[0]+P[1]+P[2])/3
            if cv2.pointPolygonTest(P.astype('f4'),(float(x[0]),float(x[1])),False)>=0: minivimana(g,(*x,z+H),min(6.5,min(R[1])*.34),7.5)
    g.build('tirtham');print('mandapams',n);return ED
def grounds(Z,Zq,avoid):
    """striped compound walls, lamp pillars, flower gardens and palms on the streets round the temple"""
    g=Geo();r=np.random.default_rng(23)
    S=lambda a0,b0,a1,b1,h=1.5:(stripes(g,tw(a0,b0)[:2],tw(a1,b1)[:2],Z+.1,Z+h,.7,.35),g.box(((tw(a0,b0)+tw(a1,b1))/2)+[0,0,h+.14],(math.hypot(a1-a0,b1-b0),.6,.22),'plaster',CRM,rz=temple.ANG+math.atan2(b1-b0,a1-a0)))
    # striped skirting and shrine parapet on the outer wall of the temple itself
    W0,E0,N0,S0=-38.6,84.,39.6,-41.6
    for (a0,b0,a1,b1) in((W0,S0,E0,S0),(W0,N0,E0,N0),(W0,S0,W0,N0)):
        L=math.hypot(a1-a0,b1-b0);ux=(a1-a0)/L;uy=(b1-b0)/L;na,nb=(0,-1) if b0==b1==S0 else (0,1) if b0==b1 else (-1,0);o=.55
        stripes(g,tw(a0+na*o,b0+nb*o)[:2],tw(a1+na*o,b1+nb*o)[:2],Z+.1,Z+2.3,.8,.25)
        for s in np.arange(2,L-1,5.2): x=tw(a0+ux*s+na*.55,b0+uy*s+nb*.55,0);g.box(x+[0,0,4.4],(.55,.55,4.2),'carved',(1.05,.88,.68),rz=temple.ANG);g.box(x+[0,0,6.6],(.95,.95,.30),'carved',(1.05,.88,.68),rz=temple.ANG)
    for (a,b) in [(x,35.2) for x in range(-30,70,11)]+[(x,-35.2) for x in range(-30,70,11)]+[(-34.5,y) for y in range(-24,25,12)]: minivimana(g,tw(a,b,5.0),2.9,3.6)
    for (a,b) in((-16,19),(6,19),(32,19),(-16,-19),(6,-19),(32,-19)): minivimana(g,tw(a,b,5.2),3.4,4.4)
    for (a,b) in((72,30),(72,-30)): minivimana(g,tw(a,b,5.2),4.6,6.2)
    def deepa(a,b,h=9.5):                          # stone lamp pillar with rings of lamps
        x=tw(a,b,.1);pr=[(1.5,0),(1.5,.5),(1.1,.6),(1.1,1.2),(.55,1.4)]
        for k in range(6): zc=1.6+k*(h-2.2)/6;w=.52-.05*k;pr+=[(w,zc),(w+.48-.05*k,zc+.34),(w+.48-.05*k,zc+.44),(w-.04,zc+.55)]
        g.lathe(x,pr+[(.12,h-.5),(.01,h-.3)],'carved',(1.1,.95,.76),n=14);kalasam(g,x+[0,0,h-.6],1.1)
    for a,b in((112,-44),(112,44),(140,-44),(140,46),(-52,54),(-52,-54),(20,55),(60,-54),(-15,-54)):
        if not avoid(*[np.array([q]) for q in tw(a,b)[:2]])[0] or True: deepa(a,b)
    # flower beds with low clipped borders
    cl=lib_coll('fl_');FC=[(.95,.36,.03),(.98,.66,.05),(.80,.04,.10),(.90,.20,.45),(.92,.90,.80)]
    for i,c in enumerate(FC):
        q=Geo();
        for _ in range(7): v=r.normal(0,.20,3);q.lathe((v[0],v[1],.24+abs(v[2])*.4),[(.01,-.05),(.10,0),(.07,.06),(.01,.08)],'plain',c,n=6)
        q.lathe((0,0,0),[(.30,0),(.36,.16),(.20,.28),(.01,.30)],'plain',(.07,.22,.05),n=7);q.build(f'fl{i}',coll=cl)
    P=[];I=[]
    for _ in range(230):
        t=r.uniform(0,2*math.pi);R=r.uniform(90,330);x,y=60+R*math.cos(t),10+R*math.sin(t)
        if avoid(np.array([x]),np.array([y]))[0]: continue
        for k in range(5):
            rad=1.0+k*.62;m=int(2*math.pi*rad/.5);an=np.arange(m)/m*2*math.pi;px=x+rad*np.cos(an);py=y+rad*np.sin(an);ok=~avoid(px,py);P.append(np.c_[px,py,Zq(px,py)][ok]);I.append(np.full(ok.sum(),(k+_)%5))
    if P: P=np.concatenate(P);I=np.concatenate(I);scatter('gardens',cl,P,I,r.uniform(0,6,len(P)),r.uniform(.8,1.3,len(P)));print('flower clumps',len(P))
    g.build('grounds')
