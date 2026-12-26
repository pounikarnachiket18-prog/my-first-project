"""Mist + film look. usage: grade.py IN_DIR OUT_DIR [W H]"""
import sys,os,glob,math; import numpy as np, OpenEXR
from scipy.ndimage import gaussian_filter as G, zoom, binary_closing, distance_transform_edt as EDT
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor
EL=.12
def load(p):
    f=OpenEXR.File(p,separate_channels=True); d={}
    for q in f.parts:
        for k,c in q.channels.items(): d[k]=np.asarray(c.pixels,np.float32)
    g=lambda s,ch:np.stack([d[next(k for k in d if s in k and k.endswith('.'+c))] for c in ch],-1)
    return g('Combined','RGB'),g('Position','XYZ'),d
def vn(p,s,seed):
    """smooth value noise in world space"""
    r=np.random.default_rng(seed).random((64,64,32)).astype(np.float32); q=p*s; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+r[(i[...,0]+a)%64,(i[...,1]+b)%64,(i[...,2]+c)%32]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return o
AMT=dict(E=.8,A=1.,B=1.,G=1.,F=1.15,C=1.,D=.6)
def rain(x,k,fr,CZ,c,Rm,fx,D,pos,mu,W,H):
    r=np.random.default_rng(fr*131+ord(k)); h,w=D.shape; p1=CZ.get(f'{k}_{fr+1:04d}'); s=1
    if p1 is None: p1=CZ[f'{k}_{fr-1:04d}']; s=-1
    vel=np.array([-1.2,.9,-8.6])-(p1[:3]-c)*24*s; n=int(15000*AMT[k]); im=Image.new('L',(W,H)); dr=ImageDraw.Draw(im)
    z=1.2+34*r.random(n)**.62 if k!='F' else 3.2+34*r.random(n)**.7; P=np.stack([r.uniform(-.62,.62,n)*z/fx,r.uniform(-.62,.62,n)*z/fx*H/W,-z],-1); v=vel*(1+.12*r.normal(size=(n,1)))@Rm; Q=P+v/24*.55
    def pj(P): return np.stack([(P[:,0]/-P[:,2]*fx+.5)*W,(.5*H-P[:,1]/-P[:,2]*fx*W)],-1)
    ok=Q[:,2]<-.5; P,Q,z=P[ok],Q[ok],z[ok]; a,b=pj(P),pj(Q); m=(a+b)/2; ix=(m[:,0]*w/W).astype(int); iy=(m[:,1]*h/H).astype(int); ok=(ix>=0)&(ix<w)&(iy>=0)&(iy<h); a,b,z,ix,iy=a[ok],b[ok],z[ok],ix[ok],iy[ok]; ok=D[iy,ix]>z
    for (x0,y0),(x1,y1),q,g in zip(a[ok],b[ok],z[ok],r.random(ok.sum())): dr.line((x0,y0,x1,y1),fill=int(min(150,(34+95*g)*(1.25 if q<4 else 1)*math.exp(-q/42))),width=2 if q<9 else 1)
    st=G(np.asarray(im,np.float32)/255,.7)
    # splashes where drops hit the road
    from numpy import sin,cos; yc=16*sin(math.tau/130*pos[...,0]); d=(pos[...,1]-yc)/np.sqrt(1+(16*math.tau/130*cos(math.tau/130*pos[...,0]))**2); road=(np.abs(d)<3.6)&(np.abs(pos[...,2]-.045*pos[...,0])<.13)&(D<26); jy,jx=np.nonzero(road); im=Image.new('L',(W,H)); dr=ImageDraw.Draw(im)
    if len(jy):
        dd=D[jy,jx]; pr=dd**2; pr/=pr.sum(); 
        for q in r.choice(len(jy),int(min(len(jy)*.02,1100*AMT[k])),p=pr):
            X,Y=(jx[q]+r.random())*W/w,(jy[q]+r.random())*H/h; S=fx*W/dd[q]; u=r.random(); rr=S*(.012+.045*u); dr.ellipse((X-rr,Y-rr*.33,X+rr,Y+rr*.33),outline=int(120*(1-u)+15)); 
            if u<.45:
                for _ in range(3): a_=r.uniform(-.5,.5); l=S*r.uniform(.02,.055); dr.line((X,Y,X+a_*l,Y-l),fill=130)
    st=st+G(np.asarray(im,np.float32)/255,.6)*.8
    lit=np.asarray(Image.fromarray(mu.astype(np.float32)).resize((W,H)))**4; return x+(1-x)*np.clip(st[...,None]*(.60+.5*lit[...,None])*np.array([1.,.97,.93]),0,.8)
def one(a):
    p,out,W,H=a; rgb,pos,d=load(p); k,fr=os.path.basename(p)[:-4].split('_'); fr=int(fr); h,w=rgb.shape[:2]
    CZ=np.load(os.path.join(os.path.dirname(p),'cams.npz')); cam=CZ[f'{k}_{fr:04d}']; c=cam[:3]; Rm=cam[3:12].reshape(3,3); fx=cam[12]; az=cam[13]; SUN=np.array([math.cos(az)*math.cos(EL),math.sin(az)*math.cos(EL),math.sin(EL)])
    yy,xx=np.mgrid[0:h,0:w]; ray=np.stack([(xx+.5-w/2)/w/fx,-(yy+.5-h/2)/w/fx,-np.ones((h,w))],-1); ray/=np.linalg.norm(ray,axis=-1,keepdims=True); ray=(ray@Rm.T).astype(np.float32)
    cov=None
    if k=='F':   # clean positions without the glass; the moving wipers are lifted out of them and put back with their motion-blurred coverage
        raw=pos; pos=load(os.path.join(os.path.dirname(p),f'pos_{fr:04d}.exr'))[1]; dist=lambda q:np.where(np.abs(q).sum(-1)<1e-6,9e3,np.linalg.norm(q-c,axis=-1))
        far=np.pad(dist(pos)>1.9,24,'edge'); wip=(binary_closing(far,np.ones((3,3)),iterations=9)&~far)[24:-24,24:-24]; far=far[24:-24,24:-24]; wip[:int(h*.355)]=False
        if wip.any():
            ix=EDT(~far,return_distances=False,return_indices=True); fill=pos[tuple(ix)]; fill[np.abs(fill).sum(-1)<1e-6]=0; pos=np.where(wip[...,None],fill,pos)
            cov=np.clip((G((dist(raw)<1.9).astype(np.float32),1.6)-.18)/.70,0,1)*np.clip(1.6-EDT(~wip)/12,0,1)*(far|wip)
    sky=(np.abs(pos).sum(-1)<1e-6)|(np.abs(pos).max(-1)>1e5); D=np.linalg.norm(pos-c,axis=-1); D[sky]=9000; pos[sky]=c+ray[sky]*9000
    mu=np.clip((ray*SUN).sum(-1),0,1); dz=ray[...,2]; hz=c[2]
    # exponential height fog integrated along the view ray, denser over the river valley
    def fog(den,scale,base):
        a=dz/scale; x=np.clip(a*D,-30,30); return den*np.exp(-np.clip((hz-base)/scale,-4,8))*D*np.where(np.abs(x)<1e-3,1,(1-np.exp(-x))/np.where(np.abs(x)<1e-3,1,x))
    drift=np.array([fr/24*1.6,0,0]); nz=.6*vn(pos+drift,.011,1)+.4*vn(pos+drift*1.6,.035,2); near=np.clip((D-25)/160,0,1); bank=1+near*(2.6*(nz-.5))
    tau=fog(.00085,60,0)+fog(.0040,16,-55)*np.clip(bank,.1,3); tau=np.minimum(tau,np.where(sky,1.1*np.exp(-np.clip(dz,0,1)*8),4)); 
    for bx,by,bz,fw,fh in CZ['falls']:   # spray hanging at the foot of each waterfall
        for up,rad,den in((.5,.9,1.5),(1.8,1.3,.8)):
            q=np.array([bx,by-.5,bz+up])-c; tt=ray@q; mi=np.linalg.norm(ray*tt[...,None]-q,axis=-1); R_=rad*(.5+.42*fw)*(1+.10*math.sin(fr*.21+bx+up)); tau=tau+den*(.5+.2*fw)*np.exp(-(mi/R_)**2)*np.clip((D-tt)/R_*.5+.5,0,1)*(tt>0)
    T=G(np.exp(-tau),.75)[...,None]   # softened a touch so thin leaves do not alias
    if cov is not None: T=T+(1-T)*cov[...,None]
    warm=np.array([1.0,.60,.30]); cool=np.array([.50,.52,.55]); fc=cool*.50+warm*(.42*mu**3+1.5*mu**16)[...,None]
    if sky.any():
        lum=rgb.mean(-1,keepdims=True); sk=(np.maximum(lum,0)/.62)**1.7*.62*(np.array([.62,.66,.74])*(1-mu[...,None]**2)+np.array([1.15,.74,.42])*mu[...,None]**2)*(1-.25*np.clip(dz,0,1)[...,None])
        up=np.clip(dz*1.5,0,1)[...,None]**.7; sk=sk*(np.array([1.22,.86,.56])*(1-up)+np.array([.80,.98,1.10])*up)
        cl=(.5*vn(pos*np.array([1,1,2.6]),.0011,5)+.3*vn(pos*np.array([1,1,2.6]),.0026,6)+.2*vn(pos*np.array([1,1,2.6]),.006,7))[...,None]; sk=sk*(1+.75*(cl-.5))
        rgb=np.where(sky[...,None],sk if cov is None else sk+(rgb-sk)*cov[...,None],rgb)
    im=rgb*T+fc*(1-T)
    s=w/720; bl=np.clip(im-.85,0,6); im=im+.10*G(bl,(5*s,5*s,0))*np.array([1.1,.8,.6])+.10*G(bl,(28*s,28*s,0))*np.array([1.2,.7,.42])
    # filmic curve, warm faded print
    x=im*1.02; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2) if 0 else np.clip(x,0,1)
    x=np.where(x<.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055); L=x@np.array([.2126,.7152,.0722]); L=L[...,None]
    x=L+(x-L)*.95; x=x+(1-L)*np.array([.012,.014,.010])+L*np.array([.045,.012,-.055]); x=.018+x*.97
    r2=((xx/w-.5)**2*1.2+(yy/h-.5)**2)[...,None]; x*=1-.42*r2
    if (w,h)!=(W,H): x=np.asarray(Image.fromarray((x.clip(0,1)*255).astype('uint8')).resize((W,H),Image.LANCZOS),np.float32)/255
    x=rain(x,k,fr,CZ,c,Rm,fx,D,pos,mu,W,H)
    g=np.random.default_rng(fr*7+ord(k)).normal(size=(H//2+1,W//2+1)); g=G(zoom(g,2,order=1)[:H,:W],.6); x=x+(g*.013)[...,None]*(1-.5*x)
    Image.fromarray((x.clip(0,1)*255).astype('uint8')).save(f'{out}/{k}_{fr:04d}.png')
if __name__=='__main__':
    i,o=sys.argv[1:3]; os.makedirs(o,exist_ok=True); W,H=(int(v) for v in sys.argv[3:5]) if len(sys.argv)>4 else (1080,1920)
    J=[(p,o,W,H) for p in sorted(glob.glob(i+'/[A-G]_*.exr')) if os.path.getsize(p) and not os.path.exists(f"{o}/{os.path.basename(p)[:-4]}.png")]
    with ProcessPoolExecutor(4) as e: list(e.map(one,J))
