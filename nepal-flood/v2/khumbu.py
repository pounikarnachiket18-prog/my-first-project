from fetch import *
from scipy.ndimage import gaussian_filter
x0,y1,res=464000,3114000,10.;w,h=5000,5000  # 50x50 km around Everest, Imja and Ama Dablam
a="S2A_45RVL_20231113_0_L2A";b="S2A_45RVM_20231113_0_L2A"
from concurrent.futures import ThreadPoolExecutor
bands=list(ThreadPoolExecutor(3).map(lambda k:warp([url(a,k),url(b,k)],"EPSG:32645",x0,y1,res,w,h)[0][0],("B04","B03","B02")))
C=np.stack(bands,-1);print("refl",np.percentile(C,[1,50,90,99,99.9]))
D,g=warp([dem_url(la,lo) for la in(27,28) for lo in(86,87)],"EPSG:32645",x0,y1,res,w,h,nod=None);D=D[0];print("dem",D.min(),D.max(),g.mean())
np.savez(S+"sim/khumbu.npz",C=np.clip(C,0,20000).astype(np.uint16),Z=D.astype(np.float32),x0=x0,y1=y1,res=res)
from PIL import Image
v=np.clip((C-1000)/9000,0,1)**.6 if np.percentile(C,1)>900 else np.clip(C/10000,0,1)**.6
Image.fromarray((v[::5,::5]*255).astype(np.uint8)).save(S+"kh.png")
