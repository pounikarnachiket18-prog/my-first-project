"""Sri Venkateswara Swamy Temple, Tirumala: exterior only. Temple frame: +x = east (front), origin = Ananda Nilayam.
Footprints from Overture/OSM; proportions from Commons photographs (see docs/REFERENCES.md); published sizes: outer prakaram 414x263 ft,
Maha Dwaram gopuram 50 ft, Vimana 37 ft 8 in on a 27 ft 4 in sanctum."""
from lib import *
from people import figure
ANG=math.radians(5.4); Z0=854.0
W=(.80,.785,.74); W2=(.70,.69,.66); GR=(1.05,.95,.82); CREAM=(.78,.70,.50)
def tw(x,y,z=0.):
    """temple frame -> world"""
    x=np.asarray(x,'f8');y=np.asarray(y,'f8');a,b=math.cos(ANG),math.sin(ANG); return np.stack(np.broadcast_arrays(x*a-y*b-11.,x*b+y*a,np.asarray(z,'f8')+Z0),-1)
def wt(X,Y):
    a,b=math.cos(ANG),math.sin(ANG); X=np.asarray(X)+11.; return X*a+Y*b,-X*b+Y*a
class Figs:
    KINDS=[('stand',0),('stand',1),('sit',0),('garuda',0),('lion',0)]
    def __init__(s): s.P=[];s.R=[];s.S=[];s.I=[]
    def add(s,k,p,rz,sc): s.P.append(p);s.R.append(rz);s.S.append(sc);s.I.append(k)
    def build(s,name,mat):
        cl=lib_coll(name+'_f')
        for i,(k,sd) in enumerate(s.KINDS): V,F=figure(k,sd); mesh(f'{name}{i}',V,F,[MAT(mat)],None,np.broadcast_to(W,(len(V),3)),True,coll=cl)
        o=scatter(name,cl,np.array(s.P),s.I,np.array(s.R),np.array(s.S)); return o
def kalasam(g,c,h,mat='gold'):
    p=[(.30,0),(.34,.03),(.16,.07),(.13,.10),(.33,.18),(.42,.28),(.36,.38),(.16,.45),(.12,.48),(.22,.54),(.25,.60),(.14,.67),(.09,.70),(.13,.75),(.08,.82),(.03,.93),(.005,1.)]
    g.lathe(c,[(r*h*.62,z*h) for r,z in p],mat,n=14)
def eave(h,o): return [(0,0),(o*.35,.02*h),(o*.55,.14*h),(o,.34*h),(o*1.02,.46*h),(o*.8,.66*h),(o*.42,.86*h),(o*.1,1.*h)]
def kuta(g,c,w,h,mat,col):
    """corner mini shrine: square body, eave, dome, finial"""
    x,y,z=c; g.box((x,y,z+h*.20),(w*.72,w*.72,h*.40),mat,col); g.rectsweep((x,y,z+h*.38),w*.36,w*.36,eave(h*.16,w*.14),mat,col)
    for a in(-1,1):
        for b in(-1,1): g.box((x+a*w*.33,y+b*w*.33,z+h*.19),(w*.13,w*.13,h*.38),mat,col)
    g.lathe((x,y,z+h*.53),[(w*.28,0),(w*.30,h*.05),(w*.44,h*.11),(w*.47,h*.19),(w*.38,h*.29),(w*.18,h*.37),(w*.08,h*.40),(w*.10,h*.43),(w*.02,h*.50)],mat,col,n=12)
def sala(g,c,wy,dx,h,mat,col,rz=0,nasi=True):
    """barrel-vault mini shrine, long axis = local y"""
    q=Geo(); q.box((0,0,h*.2),(dx*.75,wy*.9,h*.4),mat,col)
    n=max(2,int(wy/.42)); 
    for k in range(n+1): q.box((dx*.38,-wy*.43+k*wy*.86/n,h*.19),(dx*.12,wy*.07/max(1,n/3),h*.38),mat,col)
    q.rectsweep((0,0,h*.38),dx*.38,wy*.45,eave(h*.16,dx*.14),mat,col); vault(q,(0,0,h*.54),wy*.96,dx*.92,h*.36,mat,col,nasi)
    for k in range(3): q.lathe((0,(k-1)*wy*.28,h*.9),[(.05*h,0),(.07*h,.04*h),(.02*h,.08*h),(.05*h,.11*h),(.005,.19*h)],mat,col,n=6)
    g.merge(q,c,rz)
def vault(g,c,L,D,H,mat,col,nasi=True,n=12):
    """horseshoe barrel vault along y"""
    a=np.linspace(-.18*math.pi,1.18*math.pi,n); xs=np.cos(a)*D*.5; zs=(np.sin(a)+.54)/1.54*H; X=np.r_[xs];V=[]
    for y in(-L/2,L/2): V.append(np.c_[X+c[0],np.full(n,y+c[1]),zs+c[2]])
    V=np.concatenate(V);i=np.arange(n-1); g.add(V,np.stack([i,i+n,i+n+1,i+1],1),mat,col,True)
    for s in(0,1): g.add(np.r_[V[s*n:(s+1)*n],[[c[0],c[1]+(s-.5)*L,c[2]+H*.35]]],np.stack([i,i+1,np.full(n-1,n)],1)[:,::1 if s==0 else -1],mat,col)
    if nasi: # gable horseshoe rims
        for s in(-1,1):
            for r0,r1,o in((.50,.60,.0),(.60,.52,.10)):
                A=np.c_[np.cos(a)*D*r0+c[0],np.full(n,c[1]+s*(L/2+.02+o*D)),(np.sin(a)*r0/.5+.54)/1.54*H+c[2]]; B=np.c_[np.cos(a)*D*r1+c[0],np.full(n,c[1]+s*(L/2+.06*D+o*D)),(np.sin(a)*r1/.5+.54)/1.54*H+c[2]]
                g.add(np.r_[A,B],np.stack([i,i+1,i+n+1,i+n],1),mat,col,True)
def gopuram(hw,hd,tiers,zbase,mat='plaster',col=W,base_h=4.6,top=(3.3,1.7),vh=2.3,nk=7,figs=None,org=(0,0),dets=1.,th0=3.0,th1=1.9,door=True,basecol=(.55,.47,.38)):
    """front +x / back -x, wide along y. hw,hd = half width(y), half depth(x) of the first storey"""
    g=Geo();F=figs;ox,oy=org; r=np.random.default_rng(3); z=zbase
    # stone base storey with doorway
    dw=hw*.30
    for s in(1,-1):
        cy=s*(hw+dw)/2; w2=(hw-dw)/2
        g.rectsweep((ox,oy+cy,z),hd*1.02,w2,[(.28,0),(.28,.28),(.16,.36),(.2,.5),(.06,.62),(.02,.75),(0,.8),(0,base_h-.9),(.1,base_h-.8),(.3,base_h-.55),(.34,base_h-.4),(.2,base_h-.15),(.05,base_h)],'carved',basecol)
        for k in range(5):
            for sx in(1,-1): g.box((ox+sx*hd*1.05,oy+s*(dw+.25+(hw-dw-.5)*k/4),z+base_h*.49),(.2,.26,base_h*.62),'carved',basecol)
    g.box((ox,oy,z+base_h-.45),(hd*2.04,dw*2+.1,.9),'carved',basecol); None if not door else g.box((ox-hd*.2,oy,z+(base_h-.9)/2),(hd*1.2,dw*2,base_h-.9),'dark')
    if door:
        g.box((ox+hd*.5,oy,z+(base_h-.9)/2),(.12,dw*1.9,base_h-1.),'goldpaint',(1,.95,.85))
        for k in range(4):
            for j in range(6): g.box((ox+hd*.5+.08,oy-dw*.75+k*dw*.5,z+.4+j*.58),(.05,dw*.36,.42),'goldpaint',(.75,.7,.6))
    z+=base_h
    for t in range(tiers):
        u=t/tiers;v=(t+1)/tiers; H=th0+(th1-th0)*t/max(1,tiers-1); W0=hw+(top[0]-hw)*u; D0=hd+(top[1]-hd)*u; W1=hw+(top[0]-hw)*v; D1=hd+(top[1]-hd)*v
        g.rectsweep((ox,oy,z),D0-.12,W0-.12,[(.1,0),(.12,H*.05),(.0,H*.07),(.06,H*.10),(-.08,H*.12)],mat,col)
        iw,idp=W0-.42,D0-.38; g.box((ox,oy,z+H*.34),(idp*2,iw*2,H*.5),mat,np.array(col)*.86)
        # pilasters
        n=max(6,int(iw*2/.52)); 
        for k in range(n+1):
            y=-iw+2*iw*k/n
            if abs(y)<.55: continue
            for s in(1,-1): g.box((ox+s*(idp+.05),oy+y,z+H*.33),(.16,.15,H*.44),mat,col); g.box((ox+s*(idp+.08),oy+y,z+H*.53),(.26,.25,H*.06),mat,col)
        m=max(3,int(idp*2/.6))
        for k in range(m+1):
            for s in(1,-1): g.box((ox-idp+2*idp*k/m,oy+s*(iw+.05),z+H*.33),(.15,.16,H*.44),mat,col)
        # eave
        g.rectsweep((ox,oy,z+H*.56),idp,iw,eave(H*.17,.42),mat,col)
        zt=z+H*.72; hh=H*.60
        # small horseshoe windows along the eave
        ne=max(4,int(iw*2/.95))
        for k in range(ne):
            y=-iw+2*iw*(k+.5)/ne
            for s in(1,-1): g.lathe((ox+s*(idp+.40),oy+y,z+H*.66),[(.01,-.03),(.16,0),(.17,.10),(.10,.20),(.01,.28)],mat,col,n=7,sx=.5)
        # parapet of miniature shrines
        cw=min(1.35,W1*.30)
        for a in(1,-1):
            for b in(1,-1): kuta(g,(ox+a*(D1-.28+.12),oy+b*(W1-cw*.45+.15),zt),cw,hh*1.05,mat,col)
        for s in(1,-1):
            rz=0 if s>0 else math.pi; x=ox+s*(D1+.05)
            for b in(1,-1): sala(g,(x-s*.12,oy+b*W1*.47,zt),W1*.34,.95,hh,mat,col,rz)
            for b in(1,-1): sala(g,(ox,oy+b*(W1+.0),zt),max(.9,D1*.8),.9,hh,mat,col,math.pi/2*b)
            # central bay with opening
            bw=max(.55,hw*.10); bz=z+H*.06
            g.box((ox+s*(D0+.02),oy,z+H*.34),(.55,bw*2+.9,H*.62),mat,col); g.box((ox+s*(D0+.27),oy,bz+H*.27),(.12,bw*1.15,H*.50),'dark')
            for b in(1,-1): g.box((ox+s*(D0+.34),oy+b*(bw*.75),bz+H*.27),(.16,.14,H*.54),mat,col)
            g.rectsweep((ox+s*D0,oy,z+H*.63),.30,bw+.45,eave(H*.13,.28),mat,col); sala(g,(ox+s*(D0-.02),oy,z+H*.74),bw*2+.8,.9,H*.42,mat,col,rz)
            if F:
                fs=H*.30
                for b in(1,-1):
                    F.add(1 if b>0 else 0,(ox+s*(D0+.42),oy+b*(bw+.42),z+H*.06),rz,fs*.98)
                    for q,kk in((.27,0),(.40,2),(.63,1),(.74,3),(.88,0)):
                        kk=int(r.choice([0,1,2,3])) if r.random()<.5 else kk
                        F.add(kk,(ox+s*(D0+.02),oy+b*W0*q,z+H*.07),rz+r.uniform(-.2,.2),fs*(.82 if kk<2 else 1.05))
                    F.add(int(r.integers(0,3)),(ox+s*(D1+.52),oy+b*W1*.24,zt-.02),rz,fs*.78); F.add(int(r.integers(0,3)),(ox+s*(D1+.52),oy+b*W1*.70,zt-.02),rz,fs*.78)
                for b in(1,-1):
                    for q in(-.5,0,.5): F.add(int(r.integers(0,4)),(ox+q*D0*1.2,oy+b*(W0+.03),z+H*.07),math.pi/2*b,fs*.85)
        z+=H
    # sala sikhara
    a,b=top; g.rectsweep((ox,oy,z),b-.1,a-.1,[(.15,0),(.18,.15),(0,.22),(-.15,.24),(-.15,.95),(0,1.),(.34,1.12),(.38,1.25),(.15,1.42),(0,1.46)],mat,col)
    for k in range(9): 
        for s in(1,-1): g.box((ox+s*(b-.2),oy-a*.85+k*a*.2125,z+.6),(.14,.13,.7),mat,col)
    z+=1.42; vault(g,(ox,oy,z),a*2*.98,b*2*.95,vh,mat,col,True,20)
    nr=int(a*2/.62)
    for k in range(nr+1): vault(g,(ox,oy-a*.95+k*a*1.9/nr,z-.02),.13,b*2*.99,vh*1.035,mat,col,False,16)          # ribs
    for sx in(1,-1):                                                                                            # horseshoe medallions with faces
        for yy,rr in((0,vh*.40),(a*.36,vh*.25),(-a*.36,vh*.25),(a*.70,vh*.25),(-a*.70,vh*.25)):
            cc=(ox+sx*b*.93,oy+yy,z+vh*(.44 if rr>vh*.3 else .36)); g.lathe(cc,[(.01,-rr),(rr*.72,-rr*.72),(rr,0),(rr*.72,rr*.72),(rr*.18,rr*1.02),(.01,rr*1.35)],mat,col,n=16,sx=.30); g.lathe((cc[0]+sx*rr*.24,cc[1],cc[2]),[(.01,-rr*.62),(rr*.45,-rr*.45),(rr*.62,0),(rr*.45,rr*.45),(.01,rr*.62)],mat,tuple(q*.62 for q in col),n=14,sx=.12); g.lathe((cc[0]+sx*rr*.30,cc[1],cc[2]),[(.01,-rr*.34),(rr*.28,0),(.01,rr*.34)],mat,col,n=10,sx=.4)
    g.box((ox,oy,z+vh*.985),(b*.34,a*1.86,.16),mat,col)
    for s in(1,-1): # front nasi medallion and yali horns
        g.lathe((ox+s*b*.80,oy,z+.1),[(.01,0),(.75,.15),(.85,.7),(.55,1.3),(.15,1.65),(.01,1.9)],mat,col,n=12,sx=.35)
        for k in(-.62,-.34,.34,.62): g.lathe((ox+s*b*.84,oy+k*a*1.2,z+.05),[(.01,0),(.30,.08),(.34,.3),(.2,.55),(.01,.8)],mat,col,n=8,sx=.4)
        for q in range(5): t=q/4; g.box((ox,oy+s*(a*.98+.10+.45*math.sin(t*2.6)),z+vh*(.35+.95*t)),(b*(1.0-.75*t),.34-.18*t,vh*.30),mat,col)
        if F: F.add(4,(ox+b*.55,oy+s*(a*1.02),z-.05),0,1.0); F.add(4,(ox-b*.55,oy+s*(a*1.02),z-.05),math.pi,1.0)
    for k in range(nk): kalasam(g,(ox,oy-a*.72+k*a*1.44/(nk-1),z+vh*.97),1.45 if nk>5 else 1.1)
    return g,z+vh+1.4
def scaled_dome(g,c,R,H,mat,n=60,m=13):
    """overlapping-scale gilded dome"""
    prof=lambda t:(R*(np.cos(t*math.pi/2)**.62)*(1+.10*np.sin(t*math.pi)),H*np.sin(t*math.pi/2)**1.0)
    t=np.linspace(0,.96,24); r,z=prof(t); g.lathe(c,list(zip(r*.985,z)),mat,n=n)
    for i in range(m):
        t0=i/m*.88; r0,z0=prof(t0);r1,z1=prof(t0+.88/m*1.25); k=max(10,int(n*(r0/R)**.6)); a=(np.arange(k)+(i%2)*.5)/k*2*math.pi; da=math.pi/k*.96
        for q in a:
            V=[[math.cos(q-da)*r1,math.sin(q-da)*r1,z1],[math.cos(q-da*.9)*r0*1.012,math.sin(q-da*.9)*r0*1.012,z0+.35*(z1-z0)],[math.cos(q)*r0*1.035,math.sin(q)*r0*1.035,z0],[math.cos(q+da*.9)*r0*1.012,math.sin(q+da*.9)*r0*1.012,z0+.35*(z1-z0)],[math.cos(q+da)*r1,math.sin(q+da)*r1,z1]]
            g.add(np.array(V)+np.array(c),[[0,1,2],[0,2,4],[2,3,4]],mat,(1,1,1))
def vimana(figs,zb):
    """Ananda Nilayam: two square storeys, circular griva and dome (vesara), single kalasam. total 11.5 m above zb"""
    g=Geo();m='gold'; z=zb
    def storey(h,hw,z,nb):
        g.rectsweep((0,0,z),hw,hw,[(.30,0),(.34,.18),(.2,.26),(.24,.42),(.05,.5),(.1,.62),(-.05,.7)],m); iw=hw-.22
        g.box((0,0,z+h*.42),(iw*2,iw*2,h*.66),m)
        for s in range(4):
            a=s*math.pi/2;ca,sa=math.cos(a),math.sin(a); P=lambda x,y,zz:(x*ca-y*sa,x*sa+y*ca,zz)
            for k in range(nb+1): y=-iw+2*iw*k/nb; g.box(P(iw+.07,y,z+h*.42),(.2,.17,h*.5),m,rz=a); g.box(P(iw+.11,y,z+h*.64),(.32,.28,h*.07),m,rz=a)
            # projecting central niche
            g.box(P(iw+.22,0,z+h*.42),(.5,hw*.42,h*.62),m,rz=a); g.box(P(iw+.49,0,z+h*.38),(.05,hw*.24,h*.42),'dark',rz=a); figs.add(0,P(iw+.50,0,z+h*.20),a,h*.24)
            for q in(-.78,-.56,-.34,.34,.56,.78): figs.add([2,1,0,0,1,2][int((q+.78)/.25)%6],P(iw+.18,q*hw,z+.68),a,h*.23)
        g.rectsweep((0,0,z+h*.72),iw,iw,eave(h*.2,.55),m); zz=z+h*.90
        return zz
    z1=storey(3.1,4.15,z,10)
    for a in(1,-1):
        for b in(1,-1): kuta(g,(a*3.35,b*3.35,z1),1.25,1.75,m,(1,1,1))
    for s in range(4):
        a=s*math.pi/2; 
        for b in(-1,0,1): sala(g,(3.5*math.cos(a)-b*1.75*math.sin(a),3.5*math.sin(a)+b*1.75*math.cos(a),z1),1.35 if b else 1.6,.9,1.5 if b else 1.85,m,(1,1,1),a)
    z2=storey(2.5,2.95,z1+.1,7)
    g.rectsweep((0,0,z2-.05),2.7,2.7,[(.1,0),(.25,.12),(.25,.25),(-.2,.3)],m)
    # griva drum
    zg=z2+.2; g.lathe((0,0,zg),[(2.35,0),(2.4,.15),(2.1,.25),(2.05,1.15),(2.3,1.28),(2.62,1.42),(2.66,1.55),(2.4,1.7)],m,n=40)
    for s in range(8):
        a=s*math.pi/4
        if s%2==0: # cardinal nasis with seated figures
            q=Geo(); q.box((0,0,.55),(.8,1.25,1.1),m); q.rectsweep((0,0,1.05),.36,.6,eave(.3,.22),m); q.lathe((.1,0,1.25),[(.01,0),(.78,.1),(.86,.5),(.62,.95),(.25,1.2),(.1,1.3),(.01,1.55)],m,n=14,sx=.45); g.merge(q,(2.25*math.cos(a),2.25*math.sin(a),zg+.1),a)
            figs.add(2,(2.72*math.cos(a),2.72*math.sin(a),zg+.15),a,1.0)
        else: figs.add(3,(3.05*math.cos(a),3.05*math.sin(a),z2+.12),a,1.05); figs.add(4,(2.55*math.cos(a+.33),2.55*math.sin(a+.33),z2+.12),a+.33,.8); figs.add(4,(2.55*math.cos(a-.33),2.55*math.sin(a-.33),z2+.12),a-.33,.8)
    zd=zg+1.62; scaled_dome(g,(0,0,zd),2.72,2.55,m)
    zl=zd+2.42; g.lathe((0,0,zl),[(1.1,-.15),(1.25,.02),(.95,.14),(.6,.2),(.72,.3),(.45,.4)],m,n=24)
    for k in range(16): a=k*math.pi/8; g.lathe((1.05*math.cos(a),1.05*math.sin(a),zl-.06),[(.01,0),(.2,.05),(.16,.16),(.01,.24)],m,n=6)
    kalasam(g,(0,0,zl+.35),zb+11.5-zl-.35); return g
def wall_run(g,figs,p,q,hz,front=False):
    """prakaram wall from p to q (temple frame, outward normal = right of p->q)"""
    p=np.array(p,'f8');q=np.array(q,'f8');L=np.linalg.norm(q-p);t=(q-p)/L;a=math.atan2(t[1],t[0]);n=np.array([t[1],-t[0]]);c=(p+q)/2
    R=Geo(); R.box((0,0,hz/2),(L,1.3,hz),'granite',GR); R.box((0,-.1,.35),(L,1.7,.7),'granite',np.array(GR)*.8)
    R.rectsweep((0,0,hz),L/2,.65,[(.0,-.02),(.32,.02),(.36,.22),(.18,.34),(.14,1.25),(.26,1.34),(.26,1.5),(.02,1.58)],'plaster',W)
    if front:   # white parapet band with arched blue niches and the lean-to gallery seen in front elevation
        z=hz*.60; R.box((0,-1.25,z-.15),(L,1.4,.3),'plaster',W2); nn=int(L/3.1)
        for k in range(int(L/.62)): R.lathe((-L/2+(k+.5)*.62,-1.78,z),[(.16,0),(.2,.2),(.1,.3),(.22,.42),(.15,.58),(.02,.72)],'plaster',W,n=6)
        for k in range(nn):
            x=-L/2+(k+.5)*L/nn; R.box((x,-1.8,z+.62),(1.5,.3,1.25),'plaster',W); R.box((x,-1.97,z+.62),(.95,.04,1.05),'plain',(.05,.16,.27)); R.lathe((x,-1.8,z+1.15),[(.01,-.3),(.78,-.1),(.72,.25),(.42,.5),(.12,.68),(.01,.9)],'plaster',W,n=12,sy=.22); figs.add(k%3,tuple((c+t*x+n*2.02).tolist())+(Z00+z+.12,),math.atan2(n[1],n[0]),.48)
        R.add([[-L/2,-1.9,z-.25],[L/2,-1.9,z-.25],[L/2,-5.2,z-1.25],[-L/2,-5.2,z-1.25]],[[3,2,1,0]],'metalroof',(.16,.25,.31)); R.add([[-L/2,-1.9,z-.35],[L/2,-1.9,z-.35],[L/2,-5.2,z-1.35],[-L/2,-5.2,z-1.35]],[[0,1,2,3]],'metal',(.2,.2,.2)); R.box((0,-5.2,z-1.45),(L,.08,.42),'metalroof',(.20,.31,.38))
        for k in range(int(L/2.6)+1): R.box((-L/2+k*2.6,-5.0,(z-1.4)/2),(.14,.14,z-1.4),'metal',(.25,.27,.3))
        for k in range(int(L/.28)): R.box((-L/2+k*.28,-4.9,(z-1.5)/2),(.03,.03,z-1.5),'metal',(.35,.36,.36))
        R.box((0,-3.5,.1),(L,3.2,.2),'pave',(.8,.75,.7))
    g.merge(R,(c[0],c[1],Z00),a)
Z00=0.
def sentry(g,c):
    """gold-domed pavilion post flanking the entrance"""
    x,y,z=c; g.box((x,y,z+2.6),(1.5,1.5,5.2),'granite',(.55,.57,.62)); g.box((x,y,z+5.9),(1.9,1.9,1.5),'goldpaint',(1,1,1))
    for a in range(4): g.box((x+.96*math.cos(a*math.pi/2),y+.96*math.sin(a*math.pi/2),z+5.9),(.05,1.,1.) if a%2==0 else (1.,.05,1.),'plain',(.35,.33,.27))
    for a in(1,-1):
        for b in(1,-1): g.box((x+a*.85,y+b*.85,z+4.),(.26,.26,5.3),'goldpaint',(1,1,1))
    g.rectsweep((x,y,z+6.6),.95,.95,eave(.4,.5),'goldpaint',(1,1,1)); g.lathe((x,y,z+6.95),[(1.1,0),(1.25,.2),(1.15,.6),(.75,1.0),(.25,1.25),(.12,1.35)],'goldpaint',(1,1,1),n=20); kalasam(g,(x,y,z+8.2),1.)
def namam_tex():
    """the Tirunamam roundel that hangs on the front mandapam"""
    f=ROOT+'/assets/namam.png'
    if os.path.exists(f):return f
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(1024,1024),(236,232,222));d=ImageDraw.Draw(im);c=512
    for r,cl in((490,(120,20,18)),(474,(226,168,38)),(330,(120,20,18)),(314,(18,14,14))): d.ellipse([c-r,c-r,c+r,c+r],fill=cl)
    # U-shaped white Thenkalai-style urdhva pundra with red srichurnam
    d.polygon([(400,300),(452,300),(466,600),(558,600),(572,300),(624,300),(604,680),(540,700),(540,742),(484,742),(484,700),(420,680)],fill=(245,243,238)); d.polygon([(497,300),(527,300),(520,596),(504,596)],fill=(190,22,22))
    fo=ImageFont.truetype(ROOT+'/assets/fonts/NotoSansTelugu-Bold.ttf',92); txt=['ఓం','న','మో','వేం','క','టే','శా','య']*2
    for i,t in enumerate(txt):
        q=Image.new('RGBA',(300,200));ImageDraw.Draw(q).text((150,100),t,font=fo,fill=(110,16,14),anchor='mm'); a=360/len(txt)*i; q=q.rotate(-a,expand=True,resample=3); rr=402; im.paste(q,(int(c+rr*math.sin(math.radians(a))-q.width/2),int(c-rr*math.cos(math.radians(a))-q.height/2)),q)
    im.save(f);return f
def uvquad(name,c,w,h,path,rz=0,emit=.1):
    """vertical sign facing +x (rotated rz)"""
    V=np.array([[0,-w/2,-h/2],[0,w/2,-h/2],[0,w/2,h/2],[0,-w/2,h/2]]); o=mesh(name,V,[[0,1,2,3]],[signmat(path,emit)],uv=[[0,0],[1,0],[1,1],[0,1]]); o.location=c;o.rotation_euler=(0,0,rz);return o
OPEN=False      # great doors standing open (shot si1)
EAST=88.;WEST=-38.;NO=40.;SO=-40.   # outer prakaram 126 x 80 m
def build(people=True):
    global Z00; Z00=0.
    fw,fg=Figs(),Figs(); g=Geo()
    G,zt=gopuram(6.9,4.6,5,0,figs=fw,org=(EAST,0),top=(3.35,1.75),base_h=4.2,th0=2.65,th1=1.65,vh=2.1,door=not OPEN); g.merge(G); print('gopuram top',round(zt,1))
    hz=6.6
    wall_run(g,fw,(EAST,SO),(EAST,-6.8),hz,True); wall_run(g,fw,(EAST,6.8),(EAST,NO),hz,True)
    wall_run(g,fw,(EAST,NO),(WEST,NO),hz); wall_run(g,fw,(WEST,NO),(WEST,SO),hz); wall_run(g,fw,(WEST,SO),(EAST,SO),hz)
    for a in(1,-1): fw.add(3,(EAST+.3,a*7.9,hz+1.5),0,1.45)
    for x,y in((EAST,NO),(EAST,SO),(WEST,NO),(WEST,SO)): fw.add(3,(x,y,hz+1.5),math.atan2(y,x-20),1.5)
    # cloister roofs inside (pradakshina halls), flat-topped with cream parapet
    def slab(x0,x1,y0,y1,h,c=CREAM,top=(.95,.58,.38)):
        g.box(((x0+x1)/2,(y0+y1)/2,h/2),(x1-x0,y1-y0,h),'carved',(.8,.7,.55)); g.rectsweep(((x0+x1)/2,(y0+y1)/2,h),(x1-x0)/2,(y1-y0)/2,[(.3,-.3),(.35,0),(.1,.1),(.1,.55),(-.25,.55),(-.25,.06)],'plaster',c); g.box(((x0+x1)/2,(y0+y1)/2,h+.06),(x1-x0-.4,y1-y0-.4,.06),'steps',top)
    slab(EAST-16,EAST-5.5,-38,38,5.0); slab(WEST+1,EAST-16,32,38.5,4.8); slab(WEST+1,EAST-16,-38.5,-32,4.8); slab(WEST+1,WEST+8,-32,32,4.8)
    slab(54,EAST-16,-7.5,7.5,5.6)                                  # Mukha/Ranga mandapa range on the axis
    # second prakaram with Vendivakili gopuram
    def iw(p,q): wall_run(g,fw,p,q,5.4)
    X=50.;iw((X,-24),(X,-4.6));iw((X,4.6),(X,24));iw((X,24),(-26,24));iw((-26,24),(-26,-24));iw((-26,-24),(X,-24))
    G2,zt2=gopuram(4.4,3.0,3,0,figs=fw,org=(X,0),top=(2.3,1.15),th0=2.1,th1=1.5,vh=1.5,nk=7,base_h=4.2); g.merge(G2); print('vendivakili',round(zt2,1))
    slab(8,40,-9,9,6.6); slab(-20,40,15,23,5.0); slab(-20,40,-23,-15,5.0); slab(-25,-18,-15,15,5.)
    for x,y in((24,19),(-10,19),(24,-19),(-22,0)):                # small white subsidiary shrines (visible behind the wall in ref gop08)
        kuta(g,(x,y,5.2),3.4,5.2,'plaster',W); kalasam(g,(x,y,9.9),.9)
    # dhwajasthambam (gold flagstaff) and balipeetham between the gopurams
    g.lathe((60,0,5.7),[(.9,0),(.9,.6),(.6,.7),(.6,1.2),(.28,1.4),(.24,9.)],'gold',n=14)
    for k in range(3): g.box((59.1,0,13.6-k*.45),(2.2,.12,.14),'gold')
    # sanctum block + golden vimana
    g.box((0,0,4.1),(10.2,10.2,8.2),'carved',(.85,.74,.58)); g.rectsweep((0,0,7.7),5.1,5.1,eave(.7,.7),'gold'); zb=8.3; V=vimana(fg,zb); g.merge(V)
    # ---- front: Tirunamam mandapam (Golla mandapam type four-pillar), sentries, panel, railings
    mx=EAST+13.; 
    for a in(1,-1):
        for b in(1,-1): g.box((mx+a*1.5,b*1.9,4.6),(.55,.55,9.2),'carved',(.60,.50,.38)); g.box((mx+a*1.5,b*1.9,8.7),(.9,.9,.5),'carved',(.6,.5,.38)); g.box((mx+a*1.5,b*1.9,.5),(.95,.95,1.),'carved',(.6,.5,.38))
    g.box((mx,0,9.3),(4.3,5.2,.45),'carved',(.62,.52,.40)); g.rectsweep((mx,0,9.5),2.2,2.7,[(.75,0),(.8,.12),(.5,.45),(.1,.62)],'carved',(.58,.49,.38)); g.rectsweep((mx,0,10.1),1.9,2.2,[(0,0),(0,.5),(.2,.6),(.2,.75),(-.3,.85),(-.3,1.3),(.1,1.45),(-.2,1.7)],'plaster',W)
    kuta(g,(mx,0,11.7),2.6,2.9,'plaster',W); kalasam(g,(mx,0,13.9),1.1)
    for a in(1,-1):
        for b in(1,-1): fw.add(2,(mx+a*1.5,b*1.8,11.5),0 if a>0 else math.pi,.95)
    g.box((mx+1.75,0,5.9),(.14,3.9,3.9),'plaster',(.82,.8,.74))
    for a in(1,-1): sentry(g,(mx+1.,a*11.2,0))
    g.box((mx+3.2,0,1.1),(.25,20.,2.2),'plain',(.03,.17,.36)); g.box((mx+3.2,0,2.25),(.4,20.3,.14),'goldpaint',(1,1,1))
    for k in range(13): # lotus roundels + garland swags on the blue screen
        y=-9+k*1.5; g.lathe((mx+3.34,y,1.15),[(.01,-.42),(.3,-.3),(.42,0),(.3,.3),(.01,.42)],'goldpaint',(1,.9,.7),n=12,sx=.06); g.lathe((mx+3.36,y,1.15),[(.01,-.24),(.22,0),(.01,.24)],'plain',(.55,.05,.03),n=10,sx=.1)
    for k in range(200): # marigold garlands along the eave of the mandapam, gate and panel
        t=k/199; y=-10+20*t; sag=.35*abs(math.sin(t*math.pi*10)); g.lathe((mx+3.45,y,2.1-sag),[(.005,-.07),(.075,0),(.005,.07)],'plain',(.85,.33,.02) if k%7 else (.75,.7,.55),n=5)
    for s in(1,-1):
        for k in range(150): t=k/149; y=s*(2.2+t*4.8); sag=1.0*math.sin(t*math.pi*3)**2; g.lathe((EAST+5.25,y,4.75-sag),[(.005,-.10),(.10,0),(.005,.10)],'plain',(.85,.33,.02) if k%5 else (.05,.16,.03),n=5)
    def rail(y0,y1,x):
        g.box((x,(y0+y1)/2,1.05),(.05,abs(y1-y0),.05),'metal',(.5,.51,.52)); g.box((x,(y0+y1)/2,.2),(.05,abs(y1-y0),.05),'metal',(.5,.51,.52))
        for k in range(int(abs(y1-y0)/.22)): g.box((x,y0+k*.22,.62),(.022,.022,.85),'metal',(.5,.51,.52))
    rail(-36,-13,EAST+9.5);rail(13,36,EAST+9.5); rail(-9.5,9.5,mx+5.2)
    o=g.build('temple'); o.location=tw(0,0); o.rotation_euler=(0,0,ANG)
    for f,n,mt in((fw,'figw','plaster'),(fg,'figg','gold')): q=f.build(n,mt); q.location=tw(0,0); q.rotation_euler=(0,0,ANG)
    s=uvquad('namam',tw(mx+1.84,0,5.9),3.6,3.6,namam_tex(),ANG); return o
