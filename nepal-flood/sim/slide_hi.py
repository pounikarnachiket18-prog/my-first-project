"""Same slide as flow.py, recorded every 0.1 s on a crop, with boulder tracers."""
from flow import *
J0,J1,I0,I1=280,700,270,600          # crop (cells)
def main(o,T=46.):
    z=np.load(o+"/terrain.npy");th=np.load(o+"/scar.npy");zs=z-th;s=th.copy();sx=np.zeros_like(z);sy=np.zeros_like(z)
    MS=np.where(z<bed(YY)+60,.75,.33).astype(np.float32);r=np.random.default_rng(5);n=16000
    jj,ii=np.nonzero(th>3);p=th[jj,ii];c=r.choice(len(jj),n,p=p/p.sum());P=np.stack([X[ii[c]]+r.uniform(-2,2,n),Y[jj[c]]+r.uniform(-2,2,n)],1)
    fac=r.uniform(.72,1.08,n);roll=np.zeros(n);wob=np.zeros((n,2));H=[];V=[];TP=[];TR=[];dt=.05
    for i in range(int(T/dt)):
        step(zs,s,sx,sy,dt,.03,MS,75.);u,v=speed(s,sx,sy)
        a=np.clip(((P[:,1])/CELL).round().astype(int),0,NY-1);b=np.clip(((P[:,0]-X[0])/CELL).round().astype(int),0,NX-1);on=np.clip(s[a,b]/1.,0,1)
        d=np.stack([u[a,b],v[a,b]],1)*(fac*on)[:,None]*dt;P+=d+wob*(on*min(1,i*dt/3))[:,None]*dt;wob=.97*wob+r.normal(0,2.6,(n,2));roll+=np.hypot(*d.T)
        if i%2==0:
            H.append(s[J0:J1,I0:I1].astype(np.float16));V.append(np.hypot(u,v)[J0:J1,I0:I1].astype(np.float16));TP.append(P.astype(np.float32));TR.append(roll.astype(np.float32))
    np.savez(o+"/slide_hi.npz",h=np.array(H),v=np.array(V),p=np.array(TP),roll=np.array(TR));h=np.array(H).astype(np.float32)
    m=h.max(0)>.5;print("frames",len(H),"edge touch",m[0].any(),m[-1].any(),m[:,0].any(),m[:,-1].any(),"moving v",[round(float(np.percentile(V[k][h[k]>2],90))) for k in range(0,len(H),50)])
main(sys.argv[1])
