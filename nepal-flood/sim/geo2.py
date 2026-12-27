"""Extra relief for shot 5: fine patch at the Great Bend (z10) and coarse surroundings (z6). geo2.py <geo dir> <bluemarble.jpg> <out.npz>"""
import sys,math,os,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
d,bm,out=sys.argv[1:4];B=np.asarray(Image.open(bm).convert("RGB"),np.float32)/255
def grid(z,t,LO,LA):
    n=2**z;fx=lambda lo:(lo+180)/360*n*256;fy=lambda la:(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n*256;x0,x1,y0,y1=int(fx(LO[0])//256),int(fx(LO[-1])//256),int(fy(LA[-1])//256),int(fy(LA[0])//256);M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):a=np.asarray(Image.open(f"{d}/{t}/{x}_{y}.png").convert("RGB"),np.float32);M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    lo,la=np.meshgrid(LO,LA);H=map_coordinates(M,[fy(la)-y0*256,fx(lo)-x0*256],order=1,mode='nearest');C=np.stack([map_coordinates(B[...,c],[(90-la)/180*B.shape[0],(lo+180)/360*B.shape[1]],order=1) for c in range(3)],-1);return H.astype(np.float32),C.astype(np.float32)
LOf=np.arange(90.4,96.4,.0031);LAf=np.arange(27.4,30.3,.0028);Hf,Cf=grid(10,"t10",LOf,LAf);LOc=np.arange(59,121,.06);LAc=np.arange(4,51,.055);Hc,Cc=grid(6,"t6",LOc,LAc)
np.savez(out,LOf=LOf,LAf=LAf,Hf=Hf,Cf=Cf,LOc=LOc,LAc=LAc,Hc=Hc,Cc=Cc);print(Hf.shape,Hf.max(),Hc.shape,Hc.min())
