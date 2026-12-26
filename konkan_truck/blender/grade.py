"""Mist + film look. usage: grade.py IN_DIR OUT_DIR [W H]"""
import sys,os,glob,math; import numpy as np, OpenEXR
from scipy.ndimage import gaussian_filter as G, zoom
from PIL import Image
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
def one(a):
    p,out,W,H=a; rgb,pos,d=load(p); k,fr=os.path.basename(p)[:-4].split('_'); fr=int(fr); h,w=rgb.shape[:2]
    cam=np.load(os.path.join(os.path.dirname(p),'cams.npz'))[f'{k}_{fr:04d}']; c=cam[:3]; Rm=cam[3:12].reshape(3,3); fx=cam[12]; az=cam[13]; SUN=np.array([math.cos(az)*math.cos(EL),math.sin(az)*math.cos(EL),math.sin(EL)])
    yy,xx=np.mgrid[0:h,0:w]; ray=np.stack([(xx+.5-w/2)/w/fx,-(yy+.5-h/2)/w/fx,-np.ones((h,w))],-1); ray/=np.linalg.norm(ray,axis=-1,keepdims=True); ray=(ray@Rm.T).astype(np.float32)
    sky=(np.abs(pos).sum(-1)<1e-6)|(np.abs(pos).max(-1)>1e5); D=np.linalg.norm(pos-c,axis=-1); D[sky]=9000; pos[sky]=c+ray[sky]*9000
    mu=np.clip((ray*SUN).sum(-1),0,1); dz=ray[...,2]; hz=c[2]
    # exponential height fog integrated along the view ray, denser over the river valley
    def fog(den,scale,base):
        a=dz/scale; x=np.clip(a*D,-30,30); return den*np.exp(-np.clip((hz-base)/scale,-4,8))*D*np.where(np.abs(x)<1e-3,1,(1-np.exp(-x))/np.where(np.abs(x)<1e-3,1,x))
    drift=np.array([fr/24*1.6,0,0]); nz=.6*vn(pos+drift,.011,1)+.4*vn(pos+drift*1.6,.035,2); near=np.clip((D-25)/160,0,1); bank=1+near*(2.6*(nz-.5))
    tau=fog(.00085,60,0)+fog(.0040,16,-55)*np.clip(bank,.1,3); tau=np.minimum(tau,np.where(sky,1.1*np.exp(-np.clip(dz,0,1)*8),4)); T=np.exp(-tau)[...,None]
    warm=np.array([1.0,.60,.30]); cool=np.array([.50,.52,.55]); fc=cool*.50+warm*(.42*mu**3+1.5*mu**16)[...,None]
    if sky.any():
        lum=rgb.mean(-1,keepdims=True); sk=(np.maximum(lum,0)/.62)**1.7*.62*(np.array([.62,.66,.74])*(1-mu[...,None]**2)+np.array([1.15,.74,.42])*mu[...,None]**2)*(1-.25*np.clip(dz,0,1)[...,None])
        up=np.clip(dz*1.5,0,1)[...,None]**.7; sk=sk*(np.array([1.22,.86,.56])*(1-up)+np.array([.80,.98,1.10])*up)
        cl=(.5*vn(pos*np.array([1,1,2.6]),.0011,5)+.3*vn(pos*np.array([1,1,2.6]),.0026,6)+.2*vn(pos*np.array([1,1,2.6]),.006,7))[...,None]; sk=sk*(1+.75*(cl-.5))
        rgb=np.where(sky[...,None],sk,rgb)
    im=rgb*T+fc*(1-T)
    s=w/720; bl=np.clip(im-.85,0,6); im=im+.10*G(bl,(5*s,5*s,0))*np.array([1.1,.8,.6])+.10*G(bl,(28*s,28*s,0))*np.array([1.2,.7,.42])
    # filmic curve, warm faded print
    x=im*1.02; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2) if 0 else np.clip(x,0,1)
    x=np.where(x<.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-6),1/2.4)-.055); L=x@np.array([.2126,.7152,.0722]); L=L[...,None]
    x=L+(x-L)*.95; x=x+(1-L)*np.array([.012,.014,.010])+L*np.array([.045,.012,-.055]); x=.018+x*.97
    r2=((xx/w-.5)**2*1.2+(yy/h-.5)**2)[...,None]; x*=1-.42*r2
    if (w,h)!=(W,H): x=np.asarray(Image.fromarray((x.clip(0,1)*255).astype('uint8')).resize((W,H),Image.LANCZOS),np.float32)/255
    g=np.random.default_rng(fr*7+ord(k)).normal(size=(H//2+1,W//2+1)); g=G(zoom(g,2,order=1)[:H,:W],.6); x=x+(g*.013)[...,None]*(1-.5*x)
    Image.fromarray((x.clip(0,1)*255).astype('uint8')).save(f'{out}/{k}_{fr:04d}.png')
if __name__=='__main__':
    i,o=sys.argv[1:3]; os.makedirs(o,exist_ok=True); W,H=(int(v) for v in sys.argv[3:5]) if len(sys.argv)>4 else (1080,1920)
    J=[(p,o,W,H) for p in sorted(glob.glob(i+'/[A-D]_*.exr')) if os.path.getsize(p) and not os.path.exists(f"{o}/{os.path.basename(p)[:-4]}.png")]
    with ProcessPoolExecutor(4) as e: list(e.map(one,J))
