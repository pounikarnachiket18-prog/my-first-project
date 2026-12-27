"""Volumetric clouds / valley mist ray-marched on the CPU and composited by depth. Metres, linear light."""
import numpy as np,os,math
from numba import njit,prange
TX=os.environ.get("SIM","/tmp")+"/cloudtex.npz"
def _worley(n,c,r):
    p=r.random((c,c,c,3));g=(np.arange(n)+.5)/n*c;z,y,x=np.meshgrid(g,g,g,indexing='ij');b=np.full((n,)*3,9.,np.float32);iz,iy,ix=z.astype(int),y.astype(int),x.astype(int)
    for a in(-1,0,1):
        for d in(-1,0,1):
            for e in(-1,0,1):
                q=p[(iz+a)%c,(iy+d)%c,(ix+e)%c];b=np.minimum(b,((iz+a+q[...,0]-z)**2+(iy+d+q[...,1]-y)**2+(ix+e+q[...,2]-x)**2).astype(np.float32))
    return 1-np.clip(np.sqrt(b),0,1)
def _value(n,c,r):
    from scipy.ndimage import zoom
    g=r.random((c,c,c));g=np.pad(g,3,mode='wrap');z=zoom(g,n/c,order=3,mode='grid-wrap',grid_mode=True);o=int(3*n/c);return z[o:o+n,o:o+n,o:o+n].astype(np.float32)
def textures():
    if not os.path.exists(TX):
        r=np.random.default_rng(4);n=128;P=sum(_value(n,4*2**i,r)*.5**i for i in range(4));P=(P-P.min())/np.ptp(P);W=.6*_worley(n,5,r)+.27*_worley(n,11,r)+.13*_worley(n,22,r);W=(W-W.min())/np.ptp(W)
        B=np.clip((P-(1-W)*.55)/(1-(1-W)*.55+1e-3),0,1);B=(B-np.percentile(B,2))/np.ptp(np.percentile(B,[2,99.5]));m=64;D=.62*_worley(m,5,r)+.26*_worley(m,10,r)+.12*_worley(m,20,r);D=(D-D.min())/np.ptp(D);np.savez(TX,B=np.clip(B,0,1).astype(np.float32),D=D.astype(np.float32))
    q=np.load(TX);return q['B'],q['D']
@njit(fastmath=True,cache=True)
def tri(T,x,y,z):
    n=T.shape[0];x*=n;y*=n;z*=n;fx=math.floor(x);fy=math.floor(y);fz=math.floor(z);u=x-fx;v=y-fy;w=z-fz;i=int(fx)%n;j=int(fy)%n;k=int(fz)%n;i1=(i+1)%n;j1=(j+1)%n;k1=(k+1)%n
    a=T[k,j,i]*(1-u)+T[k,j,i1]*u;b=T[k,j1,i]*(1-u)+T[k,j1,i1]*u;c=T[k1,j,i]*(1-u)+T[k1,j,i1]*u;d=T[k1,j1,i]*(1-u)+T[k1,j1,i1]*u;return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w
# L = base, top, coverage, sigma(1/m), scale(m), detail scale(m), erosion, tower(0 flat..1 tall anvils), windx, windy, evolve, xc, yc, radius(0=everywhere), yfront (cover only south of it, 0=off), softness
@njit(fastmath=True,cache=True)
def dens(B,D,L,x,y,z,fine):
    h=(z-L[0])/(L[1]-L[0])
    if h<=0 or h>=1:return 0.
    s=L[4];c=L[2]
    if L[13]>0:
        r=math.sqrt((x-L[11])**2+(y-L[12])**2)/L[13]
        if r>1.3:return 0.
        c-=max(0.,r-.4)*.9
    if L[14]!=0:
        q=(y-L[14])/L[15]
        if q>1:return 0.
        c-=max(0.,q)*1.2
    x+=L[8];y+=L[9];m=tri(B,x/(s*7.3)+.31,y/(s*7.3)+.17,.37+L[10]*.03);tp=(1-L[7])+L[7]*min(1.,max(.12,(m-.25)*2.2));h/=tp
    if h>=1:return 0.
    pr=min(1.,h*9.)*min(1.,(1-h)*(2.6 if L[7]>0 else 4.));b=tri(B,x/s,y/s,z/s+L[10]*.05)*.75+m*.45;d=(b*pr-(1-c))/max(c,.05)
    if d<=0:return 0.
    if fine and d<.75:
        e=tri(D,x/L[5],y/L[5],z/L[5]-L[10]*.12);d-=(1-e)*L[6]*(1-d)
        if d<=0:return 0.
    return min(1.,d*1.6)*L[3]
@njit(parallel=True,fastmath=True,cache=True)
def march(B,D,Ls,cam,R,fx,fy,dep,sun,sc,amb,ambl,tmax,ns,flash,out):
    H,W=dep.shape;nl=Ls.shape[0]
    for j in prange(H):
        for i in range(W):
            dx=(i+.5-W/2)/fx;dy=(H/2-j-.5)/fy;vx=R[0,0]*dx+R[0,1]*dy-R[0,2];vy=R[1,0]*dx+R[1,1]*dy-R[1,2];vz=R[2,0]*dx+R[2,1]*dy-R[2,2];n=math.sqrt(vx*vx+vy*vy+vz*vz);vx/=n;vy/=n;vz/=n;dm=min(tmax,dep[j,i]*n)
            mu=vx*sun[0]+vy*sun[1]+vz*sun[2];hg=.62*(1-.55**2)/(1+.55**2-1.1*mu)**1.5+.38*(1-.2**2)/(1+.2**2+.4*mu)**1.5;T=1.;cr=cg=cb=0.;t=0.
            zlo=1e9;zhi=-1e9
            for l in range(nl):zlo=min(zlo,Ls[l,0]);zhi=max(zhi,Ls[l,1])
            t0=0.;t1=dm
            if abs(vz)>1e-6:
                a=(zlo-cam[2])/vz;b=(zhi-cam[2])/vz;t0=max(0.,min(a,b));t1=min(dm,max(a,b))
            elif cam[2]<zlo or cam[2]>zhi:t1=-1.
            if t1>t0:
                jt=((52.9829189*((.06711056*i+.00583715*j)%1.))%1.);k=0
                # step ladder fixed in distance from the camera (never depends on what is behind: no speckle)
                g=4.6/ns;a0=g*tmax/90.;k=int(math.log(1+g*t0/a0)/math.log(1+g))
                while k<ns*2 and T>.012:
                    p0=a0*((1+g)**k-1)/g;p1=a0*((1+g)**(k+1)-1)/g;t=p0+jt*(p1-p0);k+=1
                    if p0>=t1:break
                    if t<t0 or t>t1:continue
                    st=p1-p0;x=cam[0]+vx*t;y=cam[1]+vy*t;z=cam[2]+vz*t;d=0.
                    for l in range(nl):d+=dens(B,D,Ls[l],x,y,z,True)
                    if d<=0:continue
                    od=0.;ls=(zhi-zlo)*.035
                    for q in range(6):
                        ls*=1.55;xx=x+sun[0]*ls;yy=y+sun[1]*ls;zz=z+sun[2]*ls
                        for l in range(nl):od+=dens(B,D,Ls[l],xx,yy,zz,q<2)*ls*.42
                    # cheap multiple scattering: three octaves
                    li=(math.exp(-od)*hg+.5*math.exp(-od*.35)*.9+.25*math.exp(-od*.1)*.8);h=min(1.,max(0.,(z-zlo)/(zhi-zlo)));am=.35+.65*h;a=1-math.exp(-d*st);f=0.
                    for q in range(flash.shape[0]):
                        r2=(x-flash[q,0])**2+(y-flash[q,1])**2+(z-flash[q,2])**2;f+=flash[q,3]/(1+r2/flash[q,4]**2)**1.5
                    cr+=T*a*(sc[0]*li+amb[0]*am+ambl[0]*(1-h)+f*.72);cg+=T*a*(sc[1]*li+amb[1]*am+ambl[1]*(1-h)+f*.82);cb+=T*a*(sc[2]*li+amb[2]*am+ambl[2]*(1-h)+f*1.05);T*=1-a
                    if T<=.012:T=0.
            out[j,i,0]=cr;out[j,i,1]=cg;out[j,i,2]=cb;out[j,i,3]=T
def layer(base,top,cover,sigma,scale,detail=None,erode=.55,tower=0.,wind=(0,0),evolve=0.,centre=(0,0),radius=0.,front=0.,soft=1.):
    return [base,top,cover,sigma,scale,detail or scale/6,erode,tower,wind[0],wind[1],evolve,centre[0],centre[1],radius,front,soft]
def clouds(dep,cam,R,f,layers,sun,sunc=(3.,2.75,2.4),amb=(.42,.55,.78),low=(.0,.0,.0),tmax=60000.,ns=96,flash=()):
    """returns premultiplied rgb + transmittance"""
    B,D=clouds.t if hasattr(clouds,'t') else clouds.__dict__.setdefault('t',textures());o=np.zeros((*dep.shape,4),np.float32);s=np.array(sun,float);s/=np.linalg.norm(s)
    march(B,D,np.array(layers,np.float64),np.array(cam,float),np.array(R,float),float(f),float(f),dep.astype(np.float64),s,np.array(sunc,float),np.array(amb,float),np.array(low,float),float(tmax),int(ns),np.array(flash,float).reshape(-1,5),o)
    # remove the sampling grain: average neighbours that lie at a similar depth, or where the cloud hides whatever is behind
    ld=np.log(np.minimum(dep,1e6)).astype(np.float32);T=o[...,3];num=np.zeros_like(o);den=np.zeros_like(T);H,W=dep.shape;P=np.pad(o,((3,3),(3,3),(0,0)),mode='edge');Q=np.pad(ld,3,mode='edge')
    for a in range(-3,4):
        for b in range(-3,4):
            q=P[3+a:3+a+H,3+b:3+b+W];w=math.exp(-(a*a+b*b)/4.5)*np.maximum(np.exp(-((Q[3+a:3+a+H,3+b:3+b+W]-ld)/.12)**2),np.clip(1.2-3*np.maximum(T,q[...,3]),0,1));num+=q*w[...,None];den+=w
    return num/den[...,None]
