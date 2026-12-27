"""pull the flood passing the village out of the big simulation -> sim/race13.npz (y 0..1000 m only)"""
import numpy as np,os,zipfile
S=os.environ["SIM"]+"/";z=zipfile.ZipFile(S+"water.npz")
def part(n,a,b):
    with z.open(n+".npy") as f:
        v=np.lib.format.read_magic(f);sh,fo,dt=(np.lib.format.read_array_header_1_0(f) if v==(1,0) else np.lib.format.read_array_header_2_0(f));k=int(np.prod(sh[1:]))*dt.itemsize;f.seek(f.tell()+k*a) if f.seekable() else f.read(k*a);return sh,np.frombuffer(f.read(k*(b-a)),dt).reshape(b-a,*sh[1:])
sh,h=part("h",500,640);print(sh);Y=np.arange(sh[1])*4.
for i in range(0,140,10):
    q=np.nonzero((h[i]>4).sum(1)>4)[0];print(500+i,"front",Y[q[0]] if len(q) else None,"depth@470",h[i][117].max().round(1),"@398",h[i][99].max().round(1))
_,v=part("v",500,640);_,d=part("dam",500,640);np.savez(S+"race13.npz",h=h[:,:320].astype(np.float32),v=v[:,:,:320].astype(np.float32),d=d[::20,:320].astype(np.float32))
