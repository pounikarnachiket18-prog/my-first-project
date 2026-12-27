"""even out haze over the plains, build river light textures"""
import numpy as np,os
from scipy.ndimage import gaussian_filter,distance_transform_edt,zoom
S=os.environ["SIM"]+"/";d=np.load(S+"nepal.npz");Z=d['Z'];C=np.clip(d['C'].astype(np.float32)/10000,0,1.1)
sm=lambda a,s:zoom(gaussian_filter(a[::8,::8],s/8),8,order=1)[:a.shape[0],:a.shape[1]]
low=np.clip((420-gaussian_filter(Z,6))/250,0,1);w=np.clip(low,.0,1);n=sm(w,45)+1e-3
for c,t in enumerate((.088,.092,.050)):
    m=sm(C[...,c]*w,45)/n;C[...,c]=C[...,c]*(1-w)+w*np.clip(t+(C[...,c]-m)*1.05,.012,1)
hill=1-w;g=C.mean(-1,keepdims=True);C=np.where(((g<.16)&(Z[...,None]<3600)&(Z[...,None]>250)),C*np.array([.92,1.16,.80]),C)
np.savez(S+"nepal_prep.npz",Z=Z.astype(np.float32),C=C.astype(np.float16))
def tex(n,th,out,sh):
    q=np.load(S+n+"_riv.npz");A,L,O=q['A'],q['L'],q['O'];W=A.shape[1];oy,ox=O//W,O%W;A=np.where((n=='nepal')&((oy<oy.max()*.55)|(oy==0)),1,A);m=A>th;r=np.log10(np.maximum(A,1)/th);dist,ix=distance_transform_edt(~m,return_indices=True);wd=(.55+.75*np.clip(r[ix[0],ix[1]],0,3))*sh;I=np.exp(-(dist/wd)**2)*(dist<6)*np.clip(.35+.3*r[ix[0],ix[1]],0,1.3);np.savez(S+out,I=I.astype(np.float32),L=L[ix[0],ix[1]].astype(np.float32),A=r[ix[0],ix[1]].astype(np.float32));print(n,I.shape,L.max())
tex("nepal",900,"nepal_rt.npz",1.);tex("khumbu",1100,"khumbu_rt.npz",.62)
from PIL import Image
Image.fromarray((np.clip(C[::4,::4]/.5,0,1)**.6*255).astype(np.uint8)).save(S+"../np.png")
