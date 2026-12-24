# rotational motion blur for shot 12 from the exact camera angles (180-degree shutter)
import numpy as np, os, sys
from PIL import Image
from scipy.ndimage import map_coordinates
from multiprocessing import Pool
A='renders/frames/film/12_sharp'; B='renders/frames/film/12'; W,H=720,1280; F=23/36*1280
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def ease(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def R(f):
    t=(f-1)/24; p=np.radians(79.5*ease((t-4.3)/6.1)); y=np.radians(180*(1-ease((t-2.0)/5.2)))
    return np.array([[np.cos(y),-np.sin(y),0],[np.sin(y),np.cos(y),0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])
def C(f):
    t=(f-1)/24; a=ease((t-4.3)/6.1); return np.array([0,5-1.5*.5*ss(0,5,t)-112*a,158-9*t*.35*(1-a)-46*a])
def look(f,g):
    "where the things seen by frame g's pixels lie in frame f (canopy plane, far hill beyond)"
    d=R(g)@D; c=C(g); l=np.where(d[2]<-1e-3,(ZG-c[2])/np.minimum(d[2],-1e-3),700); l=np.minimum(l,700); q=R(f).T@((c-C(f))[:,None]+d*l)
    return q[0]/-q[2]*F+W/2-.5, -q[1]/-q[2]*F+H/2-.5
ZG=7
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); D=np.stack([(xx-W/2+.5)/F,-(yy-H/2+.5)/F,-np.ones_like(xx)]).reshape(3,-1)
def run(f):
    if max(np.abs(np.array(look(f,f+.25))-np.stack([xx.ravel(),yy.ravel()])).max(),0)<.4: import shutil; shutil.copy(f'{A}/12_{f:04d}.png',f'{B}/12_{f:04d}.png'); return 0.
    a=np.asarray(Image.open(f'{A}/12_{f:04d}.png').convert('RGB')).astype(np.float32); o=R(f); N=9; lin=(a/255)**2.2; out=np.zeros_like(lin); mx=0
    for s in np.linspace(-.25,.25,N):
        u,v=look(f,f+s); mx=max(mx,np.abs(u-xx.ravel()).max(),np.abs(v-yy.ravel()).max())
        for c in range(3): out[...,c]+=map_coordinates(lin[...,c],[v,u],order=1,mode='nearest').reshape(H,W)
    if mx<.4: out=lin*N
    Image.fromarray((np.clip(out/N,0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(f'{B}/12_{f:04d}.png'); return round(float(mx),1)
if __name__=='__main__':
    for f in (100,150,175,200):   # sanity: warping frame f+1 back onto f must match f far better than no warp
        a,b=[np.asarray(Image.open(f'{A}/12_{g:04d}.png').convert('L')).astype(np.float32) for g in (f,f+1)]
        u,v=look(f+1,f); w=map_coordinates(b,[v,u],order=1,mode='nearest').reshape(H,W); print(f,'no warp',np.abs(a-b).mean().round(2),'warped',np.abs(a-w).mean().round(2))
    if len(sys.argv)>1: sys.exit()
    with Pool(2) as p: r=p.map(run,range(1,253))
    print('max blur px',max(r),r[::25])
