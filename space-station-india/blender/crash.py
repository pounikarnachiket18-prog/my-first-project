"""Highway pile-up: a small longitudinal traffic simulation (reaction delay, braking, inelastic shunts) with yaw, pitch and crumple from each hit. Cars only, drivers are never shown hurt."""
from fx import *
LEN=dict(car=3.75,car2=4.35,car3=4.30,auto=2.7,bike=2.0,bus=10.8,truck=8.0); MASS=dict(car=1.,car2=1.2,car3=1.5,auto=.55,bike=.25,bus=9.,truck=10.)
def crumple(o,front,k):
    """fold the hit end of a copy of the mesh"""
    P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",P); P=P.reshape(-1,3); s=1 if front else -1; F=(P[:,0]*s).max(); z=1.25; u=np.clip((P[:,0]*s-(F-z))/z,0,1); n=np.sin(P[:,1]*5.1+P[:,2]*3.7)*np.cos(P[:,2]*6.3+P[:,1]*2.2)
    P[:,0]-=s*u*(k*(.75+.35*n)); P[:,2]+=np.where(P[:,2]>.62,1,-.25)*np.sin(np.clip(u,0,1)*math.pi)*.24*k*(1+.6*n); P[:,1]+=u*.12*k*n; o.data.vertices.foreach_set("co",P.ravel()); o.data.update()
class Pile:
    """cars=[(type,lane,s0,v,reaction,yaw kick)] in road coordinates; lead obstacle at s=stop for the lanes in `hit`"""
    def __init__(s,cars,frame,stop,T0,T=6.,dt=1/240):
        s.F=frame; s.O=[]; s.dt=dt; n=int(T/dt); X=np.zeros((n,len(cars))); Yw=np.zeros_like(X); Pt=np.zeros_like(X); La=np.zeros_like(X); s.ev=[]; x=np.array([c[2] for c in cars],float); v=np.array([c[3] for c in cars],float); w=np.zeros(len(cars)); yaw=np.zeros(len(cars)); pt=np.zeros(len(cars)); pv=np.zeros(len(cars)); la=np.zeros(len(cars)); lv_=np.zeros(len(cars)); hitn=set(); L=[LEN[c[0]] for c in cars]; M=[MASS[c[0]] for c in cars]; dmg={}
        for i in range(n):
            t=i*dt
            for j,c in enumerate(cars):
                br=t>T0+c[4]; a=-7.4 if br else 0
                if yaw[j]!=0 and br: a=-8.6
                v[j]=max(0,v[j]+a*dt); x[j]+=v[j]*dt; w[j]*=math.exp(-dt*(2.6 if v[j]>.3 else 9)); yaw[j]+=w[j]*dt; lv_[j]*=math.exp(-dt*(2.2 if v[j]>.3 else 9)); la[j]+=lv_[j]*dt; tgt=(.030 if br and v[j]>.4 else 0); pv[j]+=((tgt-pt[j])*95-pv[j]*7)*dt; pt[j]+=pv[j]*dt
            for j,c in enumerate(cars):
                if x[j]+L[j]/2>stop and c[1] in(0,) and v[j]>1 and (j,"w") not in hitn: hitn.add((j,"w")); s.ev.append((t,j,None,v[j])); dmg.setdefault(j,[]).append((t,1,min(1,v[j]/11))); v[j]*=.12; w[j]=c[5]*1.4; pv[j]+=1.0
                for q,e in enumerate(cars):
                    if q==j or e[1]!=c[1]: continue
                    g=(x[q]-L[q]/2)-(x[j]+L[j]/2)
                    if 0<x[q]-x[j] and g<0:
                        dv=v[j]-v[q]
                        if dv>.2:
                            u=(M[j]*v[j]+M[q]*v[q])/(M[j]+M[q]); v[j]=u-.10*dv*M[q]/(M[j]+M[q]); v[q]=u+.12*dv*M[j]/(M[j]+M[q])
                            if (j,q) not in hitn and dv>1.2:
                                hitn.add((j,q)); s.ev.append((t,j,q,dv)); k=min(1,dv/11); dmg.setdefault(j,[]).append((t,1,k*min(1,M[q]/M[j]*1.2))); dmg.setdefault(q,[]).append((t,0,k*min(1,M[j]/M[q]*1.2))); w[j]+=c[5]*dv*.16; w[q]+=e[5]*dv*.22*min(1.6,M[j]/M[q]); lv_[j]+=c[5]*dv*.10; lv_[q]+=e[5]*dv*.16; pv[j]+=.13*dv; pv[q]-=.11*dv
                        x[j]+=g*.5; x[q]-=g*.5
            X[i],Yw[i],Pt[i],La[i]=x,yaw,pt,la
        s.X,s.Y,s.P,s.La=X,Yw,Pt,La; s.cars=cars
        for j,c in enumerate(cars):
            src=bpy.data.objects[c[0]]; vs=[]; ds=sorted(dmg.get(j,[]))[:3]
            for k in range(len(ds)+1):
                o=link(bpy.data.objects.new(f"act{j}_{k}",src.data.copy())); o.rotation_mode="QUATERNION"; [crumple(o,f,a*.62) for t,f,a in ds[:k] if a>.12]; vs.append((ds[k-1][0] if k else -9,o))
            s.O.append(vs)
        print("CRASH",[(round(t,2),j,q,round(d,1)) for t,j,q,d in s.ev]); s.gl=[]
        for i,(t,j,q,dv) in enumerate(s.ev[:7]): s.gl.append((t,j,Swarm(f"gl{i}",shard("cell" if i%2 else "metal"),150,.055,20+i)))
        s.sm=[]
        for i,(t,j,q,dv) in enumerate(s.ev[:3]): s.sm.append((t,j,Plume(f"cs{i}",(0,0,0),H=5.5,R=1.5,S=5.5,col=(.80,.79,.77),dens=.55,fire=0,tau=.55,skirt=.9,wind=(.3,.1))))
    def at(s,A,j,t): i=max(0,min(len(A)-1,t/s.dt)); a=int(i); b=min(len(A)-1,a+1); return A[a,j]+(A[b,j]-A[a,j])*(i-a)
    def update(s,t):
        for j,c in enumerate(s.cars):
            o_,d,n=s.F; x=s.at(s.X,j,t); p=o_(x,c[1],s.at(s.La,j,t)); r=Quaternion((0,0,1),math.atan2(d.y,d.x)+s.at(s.Y,j,t))@Quaternion((0,1,0),s.at(s.P,j,t)); act=max(k for k,(tt,_) in enumerate(s.O[j]) if t>=tt)
            for k,(tt,o) in enumerate(s.O[j]): o.hide_render=k!=act; o.location=p; o.rotation_quaternion=r
        for t0,j,w in s.gl:
            a=max(0,t-t0); r=np.random.default_rng(j+3); N=w.N; o_,d,n=s.F; hx=s.at(s.X,j,t0)+LEN[s.cars[j][0]]/2; c=np.array(o_(hx,s.cars[j][1],0))+(0,0,.8); vv=s.at(s.X,j,t0+.05)-s.at(s.X,j,t0); vel=np.outer(r.normal(vv*20*.7+2,3,N),np.array(d))+np.outer(r.normal(0,2.6,N),np.array(n)); vel[:,2]+=r.uniform(.5,5,N); P=c+vel*a; tl=(vel[:,2]+np.sqrt(vel[:,2]**2+2*9.81*.75))/9.81; P=c+vel*np.minimum(a,tl)[:,None]; P[:,2]=np.maximum(c[2]-.76,c[2]+vel[:,2]*a-4.905*a*a); w.set(P,min(a,1.2),np.full(N,t>t0))
        for t0,j,pl in s.sm: pl.o.location=s.F[0](s.at(s.X,j,t)+LEN[s.cars[j][0]]/2-.4,s.cars[j][1],0)+V3((0,0,.4)); pl.update(t-t0)
    def moving(s): return [o for vs in s.O for _,o in vs]
V3=Vector
