"""Sculpted (SDF -> marching cubes) Indian pilgrim library with baked walk cycles; also temple figures."""
import numpy as np, math, os, hashlib
from skimage.measure import marching_cubes
from lib import *
PH=12
class SDF:
    def __init__(s): s.p=[]
    def cap(s,a,b,r0,r1,col,k=.03,fl=None): s.p.append(('c',np.array(a,'f8'),np.array(b,'f8'),r0,r1,np.array(col,'f8'),k,fl)); return s
    def ell(s,c,r,col,k=.03): s.p.append(('e',np.array(c,'f8'),np.array(r,'f8'),0,0,np.array(col,'f8'),k,None)); return s
    def skirt(s,a,b,r0,r1,col,k=.03,ex=0.,pleat=.05): s.p.append(('s',np.array(a,'f8'),np.array(b,'f8'),r0,r1,np.array(col,'f8'),k,None,ex,pleat)); return s
    def mesh(s,vox,colfn=None):
        lo=np.full(3,1e9);hi=-lo
        for t,a,b,r0,r1,*_ in s.p:
            if t in'cs': r=max(r0,r1)*(1.5 if t=='s' else 1)+.05; lo=np.minimum(lo,np.minimum(a,b)-r);hi=np.maximum(hi,np.maximum(a,b)+r)
            else: lo=np.minimum(lo,a-b-.05);hi=np.maximum(hi,a+b+.05)
        ax=[np.arange(lo[i],hi[i]+vox,vox) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
        d=np.full(G.shape[:3],9.)
        for p in s.p: e=s.dist(p,G); k=p[6]; h=np.clip(.5+.5*(d-e)/k,0,1); d=d+(e-d)*h-k*h*(1-h)
        V,F,_,_=marching_cubes(d,0.,spacing=(vox,)*3); V=V+lo; F=F[:,::-1] 
        D=np.stack([s.dist(p,V)+ (0 if p[7] is None else p[7]) for p in s.p]); i=D.argmin(0); C=np.array([p[5] for p in s.p])[i]
        if colfn: C=colfn(V,C,i)
        return V.astype('f4'),F.astype('i4'),C.astype('f4')
    @staticmethod
    def dist(p,P):
        t,a,b,r0,r1=p[:5]
        if t=='s':
            z=P[...,2];h=np.clip((a[2]-z)/(a[2]-b[2]),0,1);e=1+p[8]*h;x=(P[...,0]-a[0]-(b[0]-a[0])*h)/e;y=P[...,1]-a[1]-(b[1]-a[1])*h;q=np.arctan2(y,x);r=(r0+(r1-r0)*h**.7)*(1+p[9]*h*np.sin(13*q+2*np.sin(3*q)))
            return np.maximum((np.hypot(x,y)-r)*.85,np.maximum(b[2]-z,z-a[2]))
        if t=='c': ba=b-a; h=np.clip(((P-a)@ba)/(ba@ba+1e-12),0,1); return np.linalg.norm(P-a-h[...,None]*ba,axis=-1)-(r0+(r1-r0)*h)
        q=(P-a)/b; n=np.linalg.norm(q,axis=-1); return (n-1)*b.min()*np.where(n<1,1,1)*np.clip(n,.6,1)
SK=[(.27,.145,.08),(.20,.105,.058),(.34,.19,.11),(.15,.078,.043)]
HAIR=(.012,.01,.009); WHITE=(.72,.70,.64); GREY=(.42,.41,.39)
def human(spec,phase,vox,climb=0.,idle=False):
    """faces +x. returns V,F,C. height ~1.65*h"""
    k=spec['kind'];sk=SK[spec.get('skin',0)];a=np.array(spec['a']);b=np.array(spec['b']);S=SDF();ph=phase*2*math.pi
    amp=0 if idle else .42; legL,legR=math.sin(ph),-math.sin(ph); bob=0 if idle else .018*math.cos(2*ph)
    hip=.86+bob; lean=.05+climb*.22+spec.get('stoop',0); sit=0
    def rot(l,t): return np.array([math.sin(t)*l,0,-math.cos(t)*l])
    def leg(sgn,s,cphase,cols,r):
        hp=np.array([0,sgn*.085,hip]); th=s*amp+(climb*.35 if s>0 else 0); sw=max(0,math.cos(cphase)) if not idle else 0  # swing leg bends
        kn=hp+rot(.42,th+sw*(.35+climb*.5)); an=kn+rot(.41,th-sw*(.55+climb*.3)-.05*(not idle)); 
        S.cap(hp,kn,r*1.05,r*.8,cols[0]); S.cap(kn,an,r*.78,r*.55,cols[1]); S.cap(an+[-.03,0,-.035],an+[.13,0,-.05],.037,.03,cols[2],.02); return kn,an
    L=(1,legL,ph);R=(-1,legR,ph+math.pi); shoe=spec.get('shoe',(.06,.04,.03))
    sh=np.array([lean*.52,0,hip+.53]); nk=sh+[lean*.06,0,.07]; hd=nk+[.02+lean*.1,0,.145]; sway=.03*math.sin(ph)*(not idle)
    if k in('pants','kurta'):
        for q in(L,R): leg(*q,(b,b,shoe),.075)
        S.ell([0,0,hip+.02],[.115,.16,.12],b,.05)
        S.cap([lean*.1,0,hip+.1],sh-[0,0,.1],.145,.15,a,.06); S.cap(sh+[0,.11,-.03],sh+[0,-.11,-.03],.085,.085,a,.06)
        if k=='kurta': S.skirt([0,0,hip+.10],[0,0,hip-.40],.148,.185,a,.03,.25*abs(legL),.03)
    elif k in('dhoti','dhotibare'):
        kL=leg(*L,(b,sk,sk),.085);kR=leg(*R,(b,sk,sk),.085)
        S.skirt([0,0,hip+.10],[sway*.4,0,.17],.145,.170,b,.03,.75*abs(legL),.045)
        t=a if k=='dhoti' else np.array(sk)
        S.cap([lean*.1,0,hip+.1],sh-[0,0,.1],.14,.15,t,.06); S.cap(sh+[0,.11,-.03],sh+[0,-.11,-.03],.08,.08,t,.06)
        if k=='dhotibare' : # angavastram over the shoulder
            c=b*1.0; S.cap(sh+[.11,.10,.03],[.15+lean*.2,.04,hip+.12],.045,.05,c,.02); S.cap(sh+[-.09,.11,.03],[-.15,.10,hip+.05],.05,.055,c,.02); S.cap(sh+[.1,.11,.05],sh+[-.08,.11,.05],.045,.045,c,.02)
    elif k in('saree','salwar'):
        if k=='saree':
            kn1,an1=leg(*L,(a,sk,sk),.07);kn2,an2=leg(*R,(a,sk,sk),.07)
            S.skirt([0,0,hip+.10],[sway*.6+lean*.1,0,.075],.150,.205,a,.03,.95*abs(legL))
            S.cap([lean*.1,0,hip+.10],sh-[0,0,.12],.13,.13,b,.06)
            S.cap([.10,-.12,hip+.05],sh+[.08,.11,.02],.06,.05,a,.04); S.cap([.03,-.14,hip+.02],[.12,.08,hip+.25],.07,.07,a,.05)
            S.cap(sh+[-.08,.10,.0],[-.17+sway,.06,hip-.28],.06,.10,a,.03); S.cap(sh+[.05,.11,.03],sh+[-.08,.1,.02],.055,.055,a,.03)
        else:
            for q in(L,R): leg(*q,(b,b,shoe),.075)
            S.skirt([0,0,hip+.10],[sway*.5,0,hip-.42],.142,.195,a,.03,.25*abs(legL),.04); S.cap([lean*.1,0,hip+.1],sh-[0,0,.12],.13,.13,a,.06)
            S.cap(sh+[.1,.07,.0],sh+[.1,-.07,.0],.04,.04,b,.03); [S.cap(sh+[-.03,y*.09,.02],[-.15+sway,y*.08,hip-.05],.045,.06,b,.02) for y in(1,-1)]
        S.cap(sh+[0,.10,-.04],sh+[0,-.10,-.04],.07,.07,b if k=='saree' else a,.05); S.ell(sh+[.075,.06,-.14],[.07,.065,.065],b if k=='saree' else a,.05);S.ell(sh+[.075,-.06,-.14],[.07,.065,.065],b if k=='saree' else a,.05)
    # arms
    slv=a if k in('pants','kurta','dhoti','salwar') else (b if k=='saree' else np.array(sk)); full=k=='kurta'
    fold=spec.get('namaste')
    for sgn,s in((1,legR),(-1,legL)):
        so=sh+np.array([0,sgn*.175,-.03]); ar=s*.45*(amp>0)
        if fold: el=so+[.10,sgn*.03,-.24]; ha=sh+[.27,sgn*.015,-.08]
        elif spec.get('stick') and sgn<0: el=so+[.12,-.03,-.24];ha=el+[.20,0,.0]
        elif spec.get('headload'): el=so+[.05,sgn*.13,.16];ha=hd+[0,sgn*.11,.16]
        elif spec.get('bag') and sgn>0: el=so+rot(.27,.0)+[0,.03,0]; ha=el+rot(.25,.1)
        else: el=so+rot(.27,ar)+[0,sgn*.035,0]; ha=el+rot(.24,ar+.35)
        S.cap(so,el,.052,.042,slv,.03); S.cap(el,ha,.040,.030,slv if full else sk,.02); S.ell(ha+(ha-el)/np.linalg.norm(ha-el)*.045,[.045,.032,.045],sk,.02)
        if k in('saree','salwar') and not full: S.cap(ha-(ha-el)*.12,ha-(ha-el)*.02,.037,.037,(.75,.45,.08) if sgn>0 else (.5,.04,.06),.005)
        if spec.get('stick') and sgn<0: S.cap(ha+[.02,0,.12],[ha[0]+.08,ha[1],.0],.014,.014,(.16,.09,.04),.005)
        if spec.get('bag') and sgn>0: S.ell(ha+[0,0,-.22],[.15,.07,.17],spec['bag'],.01)
    # head
    S.cap(nk-[0,0,.05],hd-[0,0,.06],.055,.052,sk,.03); S.ell(hd,[.098,.080,.118],sk,.03); S.ell(hd+[.055,0,-.055],[.05,.052,.05],sk,.03); S.ell(hd+[.102,0,-.012],[.018,.014,.026],sk,.012)
    for y in(1,-1): S.ell(hd+[-.005,y*.082,-.01],[.02,.012,.03],sk,.01)
    hr=spec.get('hair','short'); hc=spec.get('haircol',HAIR)
    if hr=='short': S.ell(hd+[-.022,0,.038],[.097,.088,.098],hc,.008)
    elif hr=='bald': S.ell(hd+[-.012,0,.03],[.094,.083,.099],np.array(sk)*1.08 if not spec.get('sandal') else np.array((.62,.42,.14)),.02)
    elif hr in('bun','plait'):
        S.ell(hd+[-.025,0,.03],[.100,.090,.102],hc,.008); S.ell(hd+[-.125,0,-.03],[.052,.06,.055],hc,.01)
        if spec.get('flowers'): S.ell(hd+[-.14,0,.0],[.036,.056,.024],(.8,.78,.68) if spec['flowers']==1 else (.85,.35,.03),.005)
        if hr=='plait': S.cap(hd+[-.14,0,-.05],[hd[0]-.20,0,hip+.2],.032,.02,hc,.01)
    if spec.get('pack'): S.ell(sh+[-.20,0,-.22],[.10,.15,.20],spec['pack'],.02); [S.cap(sh+[-.12,y*.1,.04],sh+[.1,y*.1,-.05],.022,.022,spec['pack'],.01) for y in(1,-1)]
    if spec.get('headload'): S.ell(hd+[0,0,.25],[.19,.17,.14],spec['headload'],.01)
    if spec.get('towel') is not None: S.cap(sh+[.1,.09,.0],[.14,.08,hip+.2],.035,.035,spec['towel'],.01);S.cap(sh+[-.08,.09,.02],[-.15,.08,hip+.2],.035,.035,spec['towel'],.01);S.cap(sh+[.1,.09,.02],sh+[-.08,.09,.03],.035,.035,spec['towel'],.01)
    bd=np.array(spec.get('border',(.7,.45,.08))); eyex=hd
    def colfn(V,C,i):
        C=C.copy(); z=V[:,2]
        if k=='saree':
            m=np.all(np.abs(C-a)<1e-6,1); C[m&(z<.17)]=bd; yy=np.sin(z[m]*42+V[m,0]*20); q=C[m]; q[yy>.93]=q[yy>.93]*.5+bd*.5; C[m]=q
            p=m&(V[:,0]<-.10)&(z<hip-.23)&(z>hip-.36); C[p]=bd
        if k in('dhoti','dhotibare'):
            m=np.all(np.abs(C-b)<1e-6,1)&(np.abs(np.abs(V[:,1])-.13)<.018)&(z<hip); C[m]=bd
        f=V-hd; fr=f[:,0]>.06
        for y in(.032,-.032): C[fr&(np.hypot(f[:,1]-y,(f[:,2]-.018)*1.5)<.0135)]=(.01,.008,.007)
        if spec.get('namam'): C[fr&(np.abs(f[:,1])<.026)&(f[:,2]>.045)&(f[:,2]<.10)&(np.abs(f[:,1])>.010)]=(.85,.83,.78); C[fr&(np.abs(f[:,1])<.007)&(f[:,2]>.045)&(f[:,2]<.10)]=(.55,.02,.02)
        elif k in('saree','salwar'): C[fr&(np.hypot(f[:,1],f[:,2]-.055)<.010)]=(.5,.01,.02)
        C[fr&(np.abs(f[:,1])<.024)&(np.abs(f[:,2]+.058)<.006)]=np.array(sk)*.45
        return C
    V,F,C=S.mesh(vox,colfn); h=spec.get('h',1.); V=V*h; V[:,2]-=V[:,2].min()
    return V,F,C
def c(h): return tuple(((int(h[i:i+2],16)/255)**2.2)*.92 for i in(0,2,4))
CAST=[
 dict(kind='saree',a=c('b3202c'),b=c('1f5a3a'),border=c('e0a92e'),hair='bun',flowers=1,skin=0,h=.95),
 dict(kind='pants',a=c('e9e6dc'),b=c('3b4250'),skin=1,namam=1),
 dict(kind='dhotibare',a=WHITE,b=c('efe9da'),border=c('b0222a'),hair='bald',sandal=1,namam=1,skin=1,shoe=SK[1]),
 dict(kind='saree',a=c('e08a1e'),b=c('a3232c'),border=c('a3232c'),hair='bun',flowers=2,skin=2,h=.94),
 dict(kind='pants',a=c('3f6fa8'),b=c('8a7a5c'),skin=0,pack=c('27303c'),h=1.02),
 dict(kind='salwar',a=c('1c8a80'),b=c('e6c34a'),hair='plait',skin=2,h=.94),
 dict(kind='dhoti',a=c('f1eee4'),b=c('f3efe2'),border=c('2f6b3a'),hair='short',haircol=GREY,skin=1,stick=1,stoop=.10,namam=1,h=.97),
 dict(kind='saree',a=c('7a2b7f'),b=c('d79a2b'),border=c('e2b13c'),hair='bun',flowers=1,skin=1,h=.93,bag=c('7d4a24')),
 dict(kind='pants',a=c('c4482a'),b=c('2c3038'),hair='bald',skin=0,h=.64),
 dict(kind='salwar',a=c('e0559a'),b=c('f2e6cf'),hair='plait',skin=2,h=.62),
 dict(kind='kurta',a=c('d9a53a'),b=c('efe8d8'),hair='short',skin=2,namam=1,h=1.),
 dict(kind='saree',a=c('e9dfc6'),b=c('8a1f2b'),border=c('a3232c'),hair='bun',haircol=GREY,skin=1,stoop=.08,h=.9),
 dict(kind='dhotibare',a=WHITE,b=c('e39a1f'),border=c('a3232c'),hair='bald',namam=1,skin=3,towel=c('e39a1f'),shoe=SK[3]),
 dict(kind='saree',a=c('21608f'),b=c('c9a13c'),border=c('e2b13c'),hair='plait',flowers=1,skin=0,h=.95,namaste=1),
 dict(kind='pants',a=c('5d7d3a'),b=c('463a33'),skin=3,headload=c('8a3b2a'),h=.98),
 dict(kind='dhoti',a=c('dcd6c6'),b=c('f3efe2'),border=c('b0222a'),hair='bald',sandal=1,skin=0,namam=1,namaste=1),
 dict(kind='saree',a=c('2f8f4e'),b=c('b3202c'),border=c('e2b13c'),hair='bun',flowers=2,skin=3,h=.93),
 dict(kind='kurta',a=c('ece7da'),b=c('ece7da'),hair='short',haircol=GREY,skin=2,towel=c('c4482a'),h=1.),
 dict(kind='pants',a=c('8d2f3f'),b=c('27303f'),skin=1,bag=c('caa23a'),h=1.),
 dict(kind='saree',a=c('d8442f'),b=c('e2b13c'),border=c('f0d070'),hair='plait',flowers=1,skin=2,h=.94,headload=c('d0b070')),
]
NC=len(CAST)
def library(vox=.03,climb=0.,name='ppl',who=None,idle=True):
    """collection ordered: char*(PH+1)+phase ; last of each char is the standing pose"""
    os.makedirs(ROOT+'/data/cache',exist_ok=True); who=list(range(NC)) if who is None else who
    src=hashlib.md5(open(__file__,'rb').read()).hexdigest()[:8]; f=f'{ROOT}/data/cache/ppl_{src}_{vox}_{climb}.npz'
    if not os.path.exists(f):
        import multiprocessing as mp; A=[(CAST[i],(p%PH)/PH,vox,climb if p<PH else 0,p==PH) for i in range(NC) for p in range(PH+1)]
        with mp.get_context('fork').Pool(4) as P: R=P.starmap(human,A)
        D={}
        for j,(V,F,C) in enumerate(R): D[f'V{j}'],D[f'F{j}'],D[f'C{j}']=V,F,C
        np.savez(f,**D)
    D=np.load(f); cl=lib_coll(name)
    for n,i in enumerate(who):
        for p in range(PH+1): j=i*(PH+1)+p; mesh(f'{name}_{n:02d}_{p:02d}',D[f'V{j}'],D[f'F{j}'],[MAT('cloth')],None,D[f'C{j}'],True,coll=cl)
    return cl
class Crowd:
    """walkers: fn(frame)->pos,heading. Stores stride-locked phase so feet do not skate"""
    STRIDE=1.32
    def __init__(s,coll,who,base,name='crowd'):
        s.who=np.asarray(who);s.base=base; P,H,D,idle=base(1); s.h=np.array([CAST[w].get('h',1.) for w in s.who]); s.o=scatter(name,coll,P,s.idx(D,idle),H,1.); bpy.app.handlers.frame_change_pre.append(s.upd)
    def idx(s,D,idle): ph=(np.floor((D/(s.STRIDE*s.h))%1*PH)).astype(int)%PH; return s.who*(PH+1)+np.where(idle,PH,ph)
    def upd(s,sc,*a): P,H,D,idle=s.base(sc.frame_current); move(s.o,P,s.idx(D,idle),H)
# ---- temple sculpture figures (white/gold) ----
def figure(kind,seed=0):
    r=np.random.default_rng(seed);S=SDF();w=(1,1,1);f=1 if seed%2 else -1
    if kind=='stand':
        S.cap([0,.09,.9],[.02,.14,.08],.085,.055,w).cap([0,-.09,.9],[.05,-.16,.08],.085,.055,w).ell([0,0,.95],[.12,.17,.13],w).cap([0,0,1.],[0,.02*f,1.42],.12,.14,w).cap([0,.16,1.45],[0,-.16,1.45],.07,.07,w)
        S.cap([0,.2,1.45],[.08,.38,1.25 if f>0 else 1.62],.05,.04,w).cap([.08,.38,1.25 if f>0 else 1.62],[.18,.34,1.55 if f>0 else 1.85],.04,.04,w).cap([0,-.2,1.45],[.02,-.36,1.2],.05,.04,w).cap([.02,-.36,1.2],[.14,-.22,1.0],.04,.045,w)
        z=1.70
    elif kind=='sit':
        S.cap([.12,.34,.12],[.16,-.05,.12],.09,.08,w).cap([.12,-.34,.12],[.16,.05,.16],.09,.08,w).ell([0,0,.16],[.16,.22,.14],w).cap([0,0,.25],[0,0,.68],.13,.14,w).cap([0,.17,.7],[0,-.17,.7],.07,.07,w).cap([0,.2,.7],[.05,.34,.45],.05,.04,w).cap([.05,.34,.45],[.2,.22,.35],.04,.04,w).cap([0,-.2,.7],[.05,-.36,.5],.05,.04,w).cap([.05,-.36,.5],[.15,-.33,.78],.04,.04,w); z=.95
    elif kind=='garuda':
        S.cap([.1,.2,.1],[.25,.15,.4],.09,.09,w).cap([.1,-.2,.1],[-.1,-.2,.15],.09,.08,w).ell([0,0,.45],[.15,.2,.15],w).cap([0,0,.5],[0,0,.95],.14,.15,w).cap([0,.17,.97],[.25,.05,.9],.06,.045,w).cap([0,-.17,.97],[.25,-.05,.9],.06,.045,w)
        for y in(1,-1): S.cap([-.08,y*.2,.95],[-.12,y*.5,1.35],.07,.05,w).cap([-.08,y*.3,.85],[-.12,y*.55,1.05],.07,.05,w).cap([-.08,y*.3,.7],[-.12,y*.5,.75],.07,.05,w)
        z=1.22
    else: # lion
        S.ell([-.1,0,.45],[.36,.17,.2],w).cap([-.35,.1,.4],[-.3,.14,.02],.1,.07,w).cap([-.35,-.1,.4],[-.3,-.14,.02],.1,.07,w).cap([.15,.1,.45],[.25,.12,.02],.08,.07,w).cap([.15,-.1,.45],[.25,-.12,.02],.08,.07,w).ell([.26,0,.72],[.2,.21,.23],w).ell([.42,0,.68],[.1,.1,.1],w).cap([-.45,0,.5],[-.5,0,.95],.04,.05,w)
        return S.mesh(.045)[:2]
    S.ell([.01,0,z],[.1,.095,.12],w).cap([0,0,z+.06],[-.01,0,z+.34],.105,.035,w).ell([-.05,0,z+.02],[.04,.17,.17],w,.01)
    return S.mesh(.045)[:2]
