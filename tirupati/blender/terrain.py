"""Real-DEM terrain with focus-warped resolution, path/road carving, cliffs, and forest scatter."""
import numpy as np, math, json, bpy
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from lib import *
from PIL import Image
_s2=None
def s2col(x,y):
    """Sentinel-2 true colour (linear-ish 0..1) at local metres"""
    global _s2
    from scipy.ndimage import map_coordinates
    from rasterio.warp import transform
    if _s2 is None:
        a=np.asarray(Image.open(geo.D+'s2.png')).astype('f4')/255; _s2=(a,json.load(open(geo.D+'s2.json')))
    a,j=_s2; lo,la=geo.inv(x,y); sh=np.shape(lo)
    # fit projective->affine UTM once
    if 'A' not in j:
        g=np.random.default_rng(0).uniform([79.28,13.6],[79.46,13.76],(60,2)); X,Y=transform('EPSG:4326',j['crs'],g[:,0],g[:,1]); B=np.c_[g,g[:,0]*g[:,1],np.ones(60)]
        j['A']=np.linalg.lstsq(B,np.c_[X,Y],rcond=None)[0]
    lo=np.ravel(lo);la=np.ravel(la); E=np.c_[lo,la,lo*la,np.ones(len(lo))]@j['A']; x0,y0,x1,y1=j['bounds']; h,w=a.shape[:2]
    px=(E[:,0]-x0)/(x1-x0)*w-.5;py=(y1-E[:,1])/(y1-y0)*h-.5
    return np.stack([map_coordinates(a[...,k],[py,px],order=1,mode='nearest') for k in range(3)],-1).reshape(*sh,3)
def densify(c,step=2.):
    c=np.asarray(c,'f8');d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; k=np.r_[True,np.diff(d)>1e-6]; c=c[k];d=d[k]
    s=np.linspace(0,d[-1],max(2,int(d[-1]/step)+1)); return np.stack([np.interp(s,d,c[:,i]) for i in range(c.shape[1])],1)
class Way:
    """a road/footpath: centreline (n,3), smoothed to a believable profile"""
    def __init__(s,c,width,step=2.,smooth=6,zsmooth=30,cut=.0,blend=7.,z=None):
        c=densify(c,step); p=np.stack([gaussian_filter1d(c[:,i],smooth/step,mode='nearest') for i in (0,1)],1)
        zz=base_h(p[:,0],p[:,1]) if z is None else z; zz=gaussian_filter1d(zz,zsmooth/step,mode='nearest')
        s.P=densify(np.c_[p,zz],step); s.w=width; s.step=step; s.blend=blend; s.cut=cut
        t=np.gradient(s.P,axis=0); t/=np.linalg.norm(t[:,:2],axis=1)[:,None]+1e-9; s.T=t; s.N=np.stack([-t[:,1],t[:,0]],1)   # N = left
        s.tree=cKDTree(s.P[:,:2]); s.L=(len(s.P)-1)*step
    def at(s,d,off=0.):
        """position at arclength d (m), lateral offset (left +), returns (xyz, heading)"""
        i=np.clip(np.asarray(d,'f8')/s.step,0,len(s.P)-1.001); a=i.astype(int); f=(i-a)[...,None]
        p=s.P[a]*(1-f)+s.P[a+1]*f; n=s.N[a]*(1-f)+s.N[a+1]*f; p=p.copy(); p[...,0]+=n[...,0]*off; p[...,1]+=n[...,1]*off
        t=s.T[a]*(1-f)+s.T[a+1]*f
        return p,np.arctan2(t[...,1],t[...,0])
    def near(s,xy): d=np.linalg.norm(s.P[:,:2]-np.asarray(xy),axis=1); return int(d.argmin())*s.step
def chain(pred,start):
    """join OSM segments matching pred into one line beginning nearest to start"""
    L=[c for _,c in geo.lines(pred)]; cur=np.array(start,'f8'); out=[]
    while L:
        k=min(range(len(L)),key=lambda i:min(np.hypot(*(L[i][0]-cur)),np.hypot(*(L[i][-1]-cur)))); c=L.pop(k)
        if np.hypot(*(c[-1]-cur))<np.hypot(*(c[0]-cur)):c=c[::-1]
        if out and np.hypot(*(c[0]-cur))>400: break
        out.append(c);cur=c[-1]
    return np.concatenate(out)
def base_h(x,y):
    """DEM + natural detail (strata benches on steep faces, gullies)"""
    h=geo.height(x,y); e=25.; sx=(geo.height(x+e,y)-geo.height(x-e,y))/(2*e); sy=(geo.height(x,y+e)-geo.height(x,y-e))/(2*e); sl=np.hypot(sx,sy)
    k=ss(.25,.8,sl)
    w=fbm(x,y,140,5,3)*9*(.35+k)+fbm(x,y,60,4,11,ridge=True)*10*k
    h=h+w
    st=17.; q=(h+fbm(x,y,220,3,5)*10)/st; f=q-np.floor(q); bench=(np.floor(q)+ss(.28,.72,f))*st-fbm(x,y,220,3,5)*10
    return h+(bench-h)*.75*ss(.45,.95,sl)+fbm(x,y,9,3,23)*.5*(.4+k*2)
class Terrain:
    def __init__(s,cx,cy,R=6000,N=900,sharp=4.5,ways=(),flats=(),extra=None,green=1.,hole=None):
        """sharp: resolution concentration at the focus. flats: [(polygon fn(x,y)->dist<0 inside, z, blend)]"""
        s.ways=ways;s.flats=flats;s.extra=extra; import lib; lib._GROUND[0]=s.h
        u=np.linspace(-1,1,N); g=np.sinh(sharp*u)/math.sinh(sharp)*R; X,Y=np.meshgrid(cx+g,cy+g); s.X,s.Y=X,Y
        Z=s.h(X,Y); s.Z=Z; i=np.arange(N*(N-1)).reshape(N-1,N)[:,:-1].ravel(); F=np.stack([i,i+1,i+N+1,i+N],1)
        gx=np.gradient(Z,g,axis=1);gy=np.gradient(Z,g,axis=0);sl=np.hypot(gx,gy)
        c=s2col(X,Y); br=np.clip((c[...,0]-c[...,1])*9+.15,0,1)     # bare/brown rock signal from satellite
        rock=np.clip(ss(.75,1.25,sl+fbm(X,Y,25,3,9)*.25)+br*.5*ss(.25,.6,sl),0,1); s.rock=rock; s.sl=sl
        town=ss(.36,.6,c.mean(-1))*np.clip(.7+fbm(X,Y,14,3,77),0,1); s.town=town
        d=np.full(X.size,1e9)
        for w in ways: q=w.tree.query(np.c_[X.ravel(),Y.ravel()],distance_upper_bound=60)[0]; d=np.minimum(d,q-w.w/2)
        bare=(1-ss(.5,5,d.reshape(X.shape)))
        s.ob=mesh('terrain',np.stack([X,Y,Z],-1),F,[terrain_mat(green)],smooth=True,attrs=dict(rock=rock.ravel(),bare=bare.ravel(),town=town.ravel()))
    def h(s,x,y):
        x=np.asarray(x,'f8');y=np.asarray(y,'f8'); z=base_h(x,y)
        for fn,zf,bl in s.flats: z=z+(zf-z)*(1-ss(0,bl,fn(x,y)))
        for w in s.ways:
            d,i=w.tree.query(np.c_[x.ravel(),y.ravel()],distance_upper_bound=w.w/2+w.blend+2); d=d.reshape(x.shape);i=np.minimum(i,len(w.P)-1).reshape(x.shape)
            zp=w.P[i,2]-.12-w.cut; k=1-ss(w.w/2+.6,w.w/2+w.blend,np.where(np.isfinite(d),d,1e9)); z=z+(zp-z)*k
        if s.extra is not None: z=s.extra(x,y,z)
        return z
    def dist_ways(s,x,y):
        d=np.full(np.size(x),1e9)
        for w in s.ways: q=w.tree.query(np.c_[np.ravel(x),np.ravel(y)],distance_upper_bound=80)[0]; d=np.minimum(d,q-w.w/2)
        return d
def terrain_mat(green=1.):
    m=NT('terrain'); rock=m.attr('rock').outputs[2]; bare=m.attr('bare').outputs[2]; town=m.attr('town').outputs[2]; co=m.coord()
    n1=m.noise(.006,4); n2=m.noise(.09,4); n3=m.noise(.7,3)
    g=m.mix(m.rng(n1,.3,.7),(.018,.052,.009,1),(.046,.098,.016,1)); g=m.mix(m.rng(n2,.4,.68),g,(.066,.108,.022,1)); g=m.mix(m.rng(n2,.3,.42,1.,0.),g,(.012,.038,.007,1))
    g=m.mix(.3,g,m.mix(1.,m.tex('leafy_grass',4),(.45,.95,.32,1),'MULTIPLY'))
    g=m.mix(1.,g,m.mix(m.rng(n3,.34,.64),(.42,.44,.40,1),(1.35,1.25,1.1,1)),'MULTIPLY'); g=m.mix(m.math('MULTIPLY',m.rng(m.noise(.035,4),.52,.7),.35),g,(.085,.092,.036,1))
    far=m.mix(m.rng(n1,.35,.65),m.tex('cliff_side',60),m.tex('rock_face_03',45)); near=m.mix(.5,far,m.tex('cliff_side',11))
    r=m.mix(1.,near,(.92,.78,.70,1),'MULTIPLY'); r=m.mix(m.rng(n2,.38,.66,0.,.7),r,(.050,.082,.026,1))
    c=m.mix(m.math('MULTIPLY',m.math('MULTIPLY',rock,.5),m.rng(n3,.22,.62),clamp=True),g,r)
    c=m.mix(m.math('MULTIPLY',bare,.33),c,m.mix(1.,m.tex('red_mud_stones',5),(.98,.98,.98,1),'MULTIPLY'))
    c=m.mix(town,c,(.20,.155,.105,1)); m.base(c); m.set(Roughness=.9,Specular_IOR_Level=.1)
    h=m.math('ADD',m.math('MULTIPLY',m.noise(.16,3),1.6),m.math('MULTIPLY',m.tex('cliff_side',14,'r'),rock)); m.bump(h,.9,1.6)
    return m.mat
# ---------- vegetation ----------
def leafball(rng,centres,radii,n,leaf,col,col2,flat=.8):
    w=radii**2/np.sum(radii**2); k=rng.choice(len(centres),n,p=w); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.where(d[:,2]<-.35,-d[:,2],d[:,2])
    p=centres[k]+d*(radii[k]*rng.uniform(.72,1.05,n))[:,None]*[1,1,flat]
    nrm=d+rng.normal(size=(n,3))*.45; nrm/=np.linalg.norm(nrm,axis=1)[:,None]; a=np.cross(nrm,rng.normal(size=(n,3)));a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(nrm,a); s=leaf*rng.uniform(.6,1.3,n)[:,None]
    V=np.stack([p-a*s,p-b*s*.55+nrm*s*.12,p+a*s,p+b*s*.55+nrm*s*.12],1).reshape(-1,3)
    lo,hi=p[:,2].min(),p[:,2].max(); t=np.clip((p[:,2]-lo)/(hi-lo)*.65+(d[:,2]*.5+.5)*.45,0,1)[:,None]*rng.uniform(.75,1.15,(n,1)); c=np.asarray(col)*(1-t)+np.asarray(col2)*t
    return V,np.arange(n*4).reshape(-1,4),np.repeat(c,4,0)
def tree(rng,kind,lod):
    g=Geo(); H=dict(broad=9,tall=13,shrub=2.2,scrub=5,flame=8)[kind]; n={0:7000,1:460,2:110}[lod]; lf={0:.185,1:.60,2:1.15}[lod]
    if kind=='palm': pass
    th=H*(.5 if kind!='shrub' else .15); r=H*(.028 if kind!='tall' else .02)
    if lod<2 or kind=='tall':
        lean=rng.normal(0,.06,2)*H; g.lathe((0,0,0),[(r*1.5,-.6),(r,.5),(r*.7,th*1.15)],'plain',(.13,.10,.075),n=6 if lod==0 else 4)
    m=dict(broad=9,tall=6,shrub=5,scrub=6,flame=8)[kind]; R=H*dict(broad=.25,tall=.15,shrub=.3,scrub=.24,flame=.25)[kind]
    sp=H*dict(broad=.3,tall=.13,shrub=.32,scrub=.25,flame=.36)[kind]
    C=np.c_[rng.normal(0,sp*.6,(m,2)),rng.uniform(th*1.05,H-R*.6,m)]; C[0]=[0,0,H-R]
    rad=R*rng.uniform(.75,1.2,m)
    pal=dict(broad=((.022,.050,.010),(.105,.165,.035)),tall=((.03,.055,.014),(.13,.17,.05)),shrub=((.03,.06,.012),(.13,.18,.04)),scrub=((.045,.06,.016),(.17,.18,.055)),flame=((.03,.06,.012),(.30,.075,.02)))[kind]
    if kind in('shrub','scrub'): lf*=.7 if kind=='shrub' else .85
    V,F,Cc=leafball(rng,C,rad,n,lf*H/9 if kind!='shrub' else lf*.5,*pal); g.add(V,F,'foliage',(1,1,1)); g.C[-1]=Cc.astype('f4')
    # dark core gives opaque crowns cheaply
    for c,q in zip(C,rad):
        g.lathe((c[0],c[1],c[2]),[(0.01,-q*.5),(q*.5,-q*.25),(q*.54,q*.12),(0.01,q*.48)],'plain',np.array(pal[0])*.8,n=6)
    return g
def palm(rng):
    g=Geo();H=rng.uniform(8,12);g.lathe((0,0,0),[(.24,-.5),(.16,1),(.13,H)],'plain',(.20,.16,.12),n=7)
    for k in range(18):
        a=k*2.4+rng.uniform(-.2,.2);el=rng.uniform(-.3,1.1);L=rng.uniform(2.6,3.6);t=np.linspace(0,1,8);rr=L*t*math.cos(el*.6);zz=H+L*(math.sin(el)*t-1.05*t*t)
        ax=np.c_[rr*math.cos(a),rr*math.sin(a),zz]; sd=np.array([-math.sin(a),math.cos(a),0]); w=(.55*np.sin(np.pi*np.clip(t*.92+.06,0,1)))[:,None]
        for sgn in(-1,1):
            V=np.concatenate([ax,ax+sd*w*sgn-[0,0,.28]*np.ones((8,1))*w*1.4]);i=np.arange(7);g.add(V,np.stack([i,i+1,i+9,i+8],1),'foliage',np.array([.06,.11,.02])*rng.uniform(.8,1.3))
    return g
def forest_lib(lod,seed=1,name=None):
    """collection with alphabetically ordered variants"""
    c=lib_coll(name or f'trees{lod}'); rng=np.random.default_rng(seed)
    kinds=['broad']*4+['tall']*2+['scrub']*3+['shrub']*2+['flame']
    for i,k in enumerate(kinds): o=tree(rng,k,lod).build(f't{lod}_{i:02d}_{k}',coll=c)
    return c,kinds
DENS=1.9
PROB=np.array([.17,.17,.15,.13,.05,.05,.07,.07,.06,.04,.035,.005])
def forest(T,cx,cy,rmax,dens,lod=1,seed=0,avoid=None,rmin=0.,keep=None,lib=None,clear=2.,shape=None,scale=1.):
    """scatter trees in a disc. dens per 100 m2"""
    if lod==2 or rmin>=250 or rmax>=1700: return forest_clumps(T,cx,cy,rmax,dens,lod,seed,avoid,rmin,clear,shape,scale)
    rng=np.random.default_rng(seed); n=int(math.pi*(rmax**2-rmin**2)*dens*DENS/100); r=np.sqrt(rng.uniform(rmin**2,rmax**2,n));a=rng.uniform(0,2*math.pi,n); x=cx+r*np.cos(a);y=cy+r*np.sin(a)
    k=noise(x,y,70,seed+5)*.5+noise(x,y,17,seed+6)*.35>rng.uniform(-1.6,.15,n)
    if shape is not None:k&=shape(x,y)
    x,y=x[k],y[k]; e=4.; z=T.h(x,y); sl=np.hypot(T.h(x+e,y)-z,T.h(x,y+e)-z)/e
    k=sl<rng.uniform(.7,1.5,len(x)); d=T.dist_ways(x,y); k&=d>clear+rng.uniform(0,2.5,len(x))
    c=s2col(x,y); k&=(c.mean(-1)<rng.uniform(.34,.52,len(x)))
    if avoid is not None:k&=~avoid(x,y)
    x,y,z,d=x[k],y[k],z[k],d[k]; n=len(x); idx=rng.choice(len(PROB),n,p=PROB/PROB.sum()); nr=d<6; idx[nr]=rng.choice([6,7,8,9,10],nr.sum())
    o=scatter(f'forest{lod}_{seed}',lib or forest_lib(lod)[0],np.c_[x,y,z-.15],idx,rng.uniform(0,6.28,n),rng.uniform(.65,1.25,n)*scale); print('forest',lod,n,flush=True); return o

CL=12
def clump_lib(lod,rad,name,seed=5):
    """each variant is 12 merged trees in a disc of radius rad"""
    c=lib_coll(name); rng=np.random.default_rng(seed); kinds=['broad']*4+['tall']*2+['scrub']*3+['shrub']*2+['flame']
    T=[tree(rng,k,lod) for k in kinds]
    for v in range(10):
        g=Geo()
        for q in range(CL): a=q*2.399963+rng.uniform(-.4,.4);r=rad*math.sqrt((q+.5)/CL)*rng.uniform(.85,1.1); g.merge(T[rng.choice(len(T),p=PROB/PROB.sum())],(r*math.cos(a),r*math.sin(a),0),rng.uniform(0,6.28),rng.uniform(.65,1.25))
        g.build(f'{name}_{v:02d}',coll=c)
    return c
def forest_clumps(T,cx,cy,rmax,dens,lod,seed,avoid,rmin,clear,shape,scale):
    from scipy.spatial.transform import Rotation as Ro
    rng=np.random.default_rng(seed); D=dens*DENS*.62/100/CL; n=int(math.pi*(rmax**2-rmin**2)*D*1.25); r=np.sqrt(rng.uniform(rmin**2,rmax**2,n));a=rng.uniform(0,2*math.pi,n); x=cx+r*np.cos(a);y=cy+r*np.sin(a); RW=math.sqrt(1/D/math.pi)*1.08
    k=noise(x,y,70,seed+5)*.5>rng.uniform(-1.9,-.05,n)
    if shape is not None:k&=shape(x,y)
    k&=T.dist_ways(x,y)>clear+RW+1; k&=s2col(x,y).mean(-1)<rng.uniform(.34,.52,n)
    if avoid is not None:
        for dx,dy in((0,0),(.9,0),(-.9,0),(0,.9),(0,-.9)): k&=~avoid(x+dx*RW,y+dy*RW)
    x,y=x[k],y[k]; e=RW*.8; z=T.h(x,y); gx=(T.h(x+e,y)-T.h(x-e,y))/2/e; gy=(T.h(x,y+e)-T.h(x,y-e))/2/e; sl=np.hypot(gx,gy); k=sl<rng.uniform(.75,1.6,len(x)); x,y,z,gx,gy=[q[k] for q in(x,y,z,gx,gy)]; n=len(x)
    N=np.stack([-gx,-gy,np.ones(n)],1);N/=np.linalg.norm(N,axis=1)[:,None]; ax=np.stack([-N[:,1],N[:,0],np.zeros(n)],1);s_=np.linalg.norm(ax,axis=1)+1e-9; tilt=Ro.from_rotvec(ax/s_[:,None]*np.arcsin(np.clip(s_,0,1))[:,None]); R=(tilt*Ro.from_euler('z',rng.uniform(0,6.28,n)[:,None])).as_euler('xyz')
    nm=f'clump{lod}_{int(RW/scale*10)}'; c=bpy.data.collections.get(nm) or clump_lib(lod,RW/scale,nm)
    o=scatter(f'forestc{lod}_{seed}',c,np.c_[x,y,z-.35],rng.integers(0,10,n),R,rng.uniform(.9,1.12,n)*scale); print('forest clumps',lod,n,'=',n*CL,flush=True); return o
