import numpy as np,sys
from terrain import *
o=sys.argv[1];W=np.load(o+"/water.npz",mmap_mode=None);H=W['h'];nf=int(W['nfill']);best=None
for k in range(nf,len(H),4):
    h=H[k].astype(np.float32);j=np.nonzero((h[:460]>7).sum(1)>8)[0]
    if len(j) and Y[j[0]]<1010:
        np.savez(o+"/pick.npz",h=h,v=W['v'][k],dam=W['dam'][k],front=Y[j[0]]);print("flood frame",k,"front y",Y[j[0]],"max",h.max());break
