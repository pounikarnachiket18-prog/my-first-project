"""Flow accumulation (priority flood + D8) on the Copernicus heights: rivers.py <npz> <decimate> -> sim/<name>_riv.npz"""
import sys,numpy as np,heapq,os,time
from numba import njit
S=os.environ["SIM"]+"/";n,k=sys.argv[1],int(sys.argv[2]);Z=np.load(S+n+".npz")['Z'];H,W=Z.shape[0]//k*k,Z.shape[1]//k*k;Z=Z[:H,:W].reshape(H//k,k,W//k,k);Z=(.5*Z.min((1,3))+.5*Z.mean((1,3))).astype(np.float64)
@njit(cache=True)
def flow(z):
    ny,nx=z.shape;N=ny*nx;dn=np.full(N,-1,np.int64);done=np.zeros(N,np.uint8);order=np.empty(N,np.int64);h=[(0.,0)];h.pop();f=z.copy().ravel()
    for j in range(ny):
        for i in range(nx):
            if i in(0,nx-1) or j in(0,ny-1):q=j*nx+i;heapq.heappush(h,(f[q],q));done[q]=1
    c=0
    while len(h):
        e,q=heapq.heappop(h);order[c]=q;c+=1;j,i=q//nx,q%nx
        for a in(-1,0,1):
            for b in(-1,0,1):
                y,x=j+a,i+b
                if (a or b) and 0<=y<ny and 0<=x<nx:
                    p=y*nx+x
                    if not done[p]:done[p]=1;dn[p]=q;f[p]=max(f[p],e+1e-4);heapq.heappush(h,(f[p],p))
    A=np.ones(N);L=np.zeros(N)
    for t in range(N-1,-1,-1):
        q=order[t]
        if dn[q]>=0:A[dn[q]]+=A[q]
    for t in range(N):          # distance to the outlet, for the travelling light
        q=order[t]
        if dn[q]>=0:L[q]=L[dn[q]]+1
    O=np.zeros(N,np.int64)
    for t in range(N):
        q=order[t];O[q]=O[dn[q]] if dn[q]>=0 else q
    return A,dn,L,O
t=time.time();A,dn,L,O=flow(Z);print(n,Z.shape,"max acc",A.max(),time.time()-t);np.savez(S+n+"_riv.npz",A=A.reshape(Z.shape).astype(np.float32),O=O.reshape(Z.shape),L=L.reshape(Z.shape).astype(np.float32),k=k)
