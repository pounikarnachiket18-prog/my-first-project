"""Rock-ice avalanche -> debris dam -> lake -> breach. Local-inertial shallow flow on terrain.npy."""
import numpy as np, sys, math
from numba import njit, prange
from terrain import *
G=9.81
@njit(parallel=True,cache=True,fastmath=True)
def step(z,h,qx,qy,dt,n,mu,vmax):
    ny,nx=h.shape;dx=4.0
    for j in prange(ny):
        for i in range(nx-1):
            hf=max(z[j,i]+h[j,i],z[j,i+1]+h[j,i+1])-max(z[j,i],z[j,i+1])
            if hf<.01: qx[j,i]=0.;continue
            s=(z[j,i+1]+h[j,i+1]-z[j,i]-h[j,i])/dx
            q=qx[j,i]
            if j>0 and j<ny-1:q=.9*q+.05*(qx[j-1,i]+qx[j+1,i])
            q=q-9.81*hf*dt*s
            if mu[j,i]>0:
                f=9.81*hf*dt*mu[j,i]
                q=0. if abs(q)<=f else q-math.copysign(f,q)
            q/=1+9.81*dt*n*n*abs(q)/hf**(7/3)
            m=min(vmax,(9.81*hf)**.5*3.5 if mu[j,i]==0 else vmax)*hf
            qx[j,i]=max(-m,min(m,q))
    for j in prange(ny-1):
        for i in range(nx):
            hf=max(z[j,i]+h[j,i],z[j+1,i]+h[j+1,i])-max(z[j,i],z[j+1,i])
            if hf<.01: qy[j,i]=0.;continue
            s=(z[j+1,i]+h[j+1,i]-z[j,i]-h[j,i])/dx
            q=qy[j,i]
            if i>0 and i<nx-1:q=.9*q+.05*(qy[j,i-1]+qy[j,i+1])
            q=q-9.81*hf*dt*s
            if mu[j,i]>0:
                f=9.81*hf*dt*mu[j,i]
                q=0. if abs(q)<=f else q-math.copysign(f,q)
            q/=1+9.81*dt*n*n*abs(q)/hf**(7/3)
            m=min(vmax,(9.81*hf)**.5*3.5 if mu[j,i]==0 else vmax)*hf
            qy[j,i]=max(-m,min(m,q))
    k=np.ones_like(h)
    for j in prange(ny):
        for i in range(nx):
            o=max(qx[j,i],0.)+max(qy[j,i],0.)
            if i>0:o+=max(-qx[j,i-1],0.)
            if j>0:o+=max(-qy[j-1,i],0.)
            o*=dt/dx
            if o>h[j,i]:k[j,i]=h[j,i]/o if o>0 else 1.
    for j in prange(ny):
        for i in range(nx):
            if i<nx-1:qx[j,i]*=k[j,i] if qx[j,i]>0 else k[j,i+1]
            if j<ny-1:qy[j,i]*=k[j,i] if qy[j,i]>0 else k[j+1,i]
    for j in prange(ny):
        for i in range(nx):
            d=-qx[j,i]-qy[j,i]
            if i>0:d+=qx[j,i-1]
            if j>0:d+=qy[j-1,i]
            h[j,i]=max(h[j,i]+d*dt/dx,0.)
def speed(h,qx,qy):
    u=qx.copy();u[:,1:]=(u[:,1:]+qx[:,:-1])/2;v=qy.copy();v[1:]=(v[1:]+qy[:-1])/2
    a=np.maximum(h,.3);return u/a,v/a
def main(out):
    z=np.load(out+"/terrain.npy"); f32=np.float32
    zeros=lambda:np.zeros_like(z)
    M0=zeros(); MS=np.where(z<bed(YY)+60,.75,.33).astype(f32)
    # --- A: steady river
    w,qx,qy=zeros(),zeros(),zeros()
    rx=np.abs(XX-river_x(YY)); src=(YY>3960)&(rx<24); A=src.sum()*16
    w[(rx<18)]=1.2
    def river(n,Q,z,rec=None,ev=0,er=None):
        for i in range(n):
            w[src]+=Q*.12/A; step(z,w,qx,qy,.12,.045,M0,30.); w[0:3]*=.6
            if er is not None: er(.12)
            if rec is not None and i%ev==0:
                rec(i)
                if w[330:345].max()>1.: break
    river(4000,260,z); w0=w.copy(); np.save(out+"/river0.npy",w0)
    print("river depth",np.percentile(w0[w0>.1],[50,95]))
    # --- B: collapse
    s=zeros(); src_c=np.hypot((XX-740)/200,(YY-1850)/105)
    thick=210*np.clip(1-src_c**2,0,None)*np.clip((z-np.percentile(z,60))/200,0,1)
    thick=gaussian_filter(thick,2).astype(f32); np.save(out+"/scar.npy",thick)
    print("release Mm3",thick.sum()*16/1e6,"at z",z[460,510])
    zs=z-thick; s+=thick; sx,sy=zeros(),zeros(); S=[];V=[]
    for i in range(1600):          # 80 s
        step(zs,s,sx,sy,.05,.03,MS,75.)
        if i%10==0:
            u,v=speed(s,sx,sy);S.append(s.astype(np.float16));V.append(np.hypot(u,v).astype(np.float16))
    np.savez(out+"/slide.npz",h=np.array(S),v=np.array(V))
    dam=s.copy();np.save(out+"/dam.npy",dam);np.save(out+"/zscar.npy",zs)
    c=[int(np.argmin(abs(X-river_x(y)))) for y in Y]
    prof=np.array([dam[j,c[j]] for j in range(NY)]); print("dam h on river",prof.max(),"y",Y[prof.argmax()],"len",(prof>5).sum()*4)
    # --- C: lake fills, D: breach (mobile dam)
    H=[];VV=[];D=[]
    def rec(i):
        u,v=speed(w,qx,qy);H.append(w.astype(np.float16));VV.append(np.stack([u,v]).astype(np.float16));D.append(dam.astype(np.float16))
    ground=zs+dam; w[dam>2]=0
    river(int(sys.argv[2]) if len(sys.argv)>2 else 5200,6000,ground,rec,40); nfill=len(H); print("fill frames",nfill,"max depth",w.max(),"lake Mm3",w[YY>1650].sum()*16/1e6)
    def er(dt):
        nonlocal dam,ground
        u,v=speed(w,qx,qy); sp=np.hypot(u,v)
        e=np.minimum(np.clip(sp-1.5,0,14)*.055*np.clip(w,0,3)*dt,dam); dam-=e
        dam=np.where(dam>.5,.98*dam+.02*gaussian_filter(dam,1),dam).astype(f32)
        ground=(zs+dam).astype(f32)
    for i in range(3000):
        w[src]+=1500*.12/A; step(ground,w,qx,qy,.12,.04,M0,32.); w[0:3]*=.6
        if i%2==0: er(.24)
        if i%5==0: rec(i)
    np.savez(out+"/water.npz",h=np.array(H),v=np.array(VV),dam=np.array(D),nfill=nfill)
    cr=[max((ground[j].min() for j in range(330,620))) for _ in (0,)][0]
    print("lake level by fill frame",[round(float((H[k][640]+zs[640]+D[k][640])[c[640]]),1) for k in range(0,nfill,10)],"crest",cr)
    np.savez(out+"/last.npz",h=H[nfill-1],v=VV[nfill-1],dam=D[nfill-1])
    H=np.array(H).astype(f32)
    q=[(H[k,150]*np.hypot(*VV[k][:,150])).sum()*4 for k in range(nfill,len(H),30)]
    print("breach Q at y=600 per 18s",np.round(q))
    print("depth y=600",[round(float(H[k,150].max()),1) for k in range(nfill,len(H),30)])
if __name__=="__main__":main(sys.argv[1])
