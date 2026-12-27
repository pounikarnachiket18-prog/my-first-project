import numpy as np,sys
from PIL import Image
o=sys.argv[1];z=np.load(o+"/terrain.npy");d=np.load(o+"/dam.npy");W=np.load(o+"/water.npz");H=W['h'];nf=int(W['nfill']);S=np.load(o+"/slide.npz")['h']
def shade(z):
    gy,gx=np.gradient(z,4.);n=1/np.sqrt(gx*gx+gy*gy+1);return np.clip((-gx*-.5+gy*.4+.75)*n,0,1)
def im(z,s=None,w=None):
    a=np.repeat(shade(z)[...,None],3,2)*220
    if s is not None:m=np.clip(s/8,0,.7)[...,None];a=a*(1-m)+np.array([150,90,50])*m
    if w is not None:m=np.clip(w/4,0,.85)[...,None];a=a*(1-m)+np.array([40,110,190])*m
    return a[::-1].astype(np.uint8)
L=[im(z,w=np.load(o+"/river0.npy"))]+[im(z,S[k].astype(float)) for k in(20,50,159)]+[im(z+d,W['dam'][k].astype(float),H[k].astype(float)) for k in(nf-1,nf+100,nf+250,len(H)-1)]
Image.fromarray(np.vstack([np.hstack(L[:4]),np.hstack(L[4:])])).resize((1280,1000)).save(o+"/prev.png")
