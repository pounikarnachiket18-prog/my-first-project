"""Procedural Himalayan gorge: ridged noise + hydraulic erosion. 4 m cells, metres."""
import numpy as np, sys
from numba import njit
from scipy.ndimage import gaussian_filter, zoom
CELL=4.0; NX,NY=640,1000
rng=np.random.default_rng(11)
X=(np.arange(NX)-NX/2)*CELL; Y=np.arange(NY)*CELL
XX,YY=np.meshgrid(X,Y)
def river_x(y): return 110*np.sin(y/520.)+45*np.sin(y/215.+1)
def bed(y): return 0.05*y
@njit(cache=True)
def _perlin(ny,nx,k,g):
    o=np.empty((ny,nx));m=g.shape[0]
    for j in range(ny):
        y=j*k;j0=int(y);t=y-j0;tt=t*t*t*(t*(t*6-15)+10)
        for i in range(nx):
            x=i*k;i0=int(x);u=x-i0;uu=u*u*u*(u*(u*6-15)+10)
            def_=0.
            a=g[j0%m,i0%m];b=g[j0%m,(i0+1)%m];c=g[(j0+1)%m,i0%m];d=g[(j0+1)%m,(i0+1)%m]
            n0=np.cos(a)*u+np.sin(a)*t;n1=np.cos(b)*(u-1)+np.sin(b)*t
            n2=np.cos(c)*u+np.sin(c)*(t-1);n3=np.cos(d)*(u-1)+np.sin(d)*(t-1)
            o[j,i]=(n0*(1-uu)+n1*uu)*(1-tt)+(n2*(1-uu)+n3*uu)*tt
    return o*1.5
def vnoise(scale,ny=None,nx=None,cell=CELL):
    return _perlin(ny or NY,nx or NX,cell/scale,rng.uniform(0,2*np.pi,(256,256)))
def ridged(base,octs,gain=.5):
    out=np.zeros((NY,NX));a=1.;w=1.
    for i in range(octs):
        n=1-np.abs(vnoise(base/2**i))*1.6; n=np.clip(n,-.6,1)
        out+=a*n*w; w=np.clip(n*1.3,.15,1); a*=gain
    return out
@njit(cache=True)
def erode(z,drops,seed,cell):
    np.random.seed(seed); ny,nx=z.shape
    for _ in range(drops):
        x=np.random.random()*(nx-3)+1;y=np.random.random()*(ny-3)+1
        dx=0.;dy=0.;v=1.;w=1.;s=0.
        for _ in range(70):
            i=int(x);j=int(y);u=x-i;t=y-j
            a=z[j,i];b=z[j,i+1];c=z[j+1,i];d=z[j+1,i+1]
            gx=(b-a)*(1-t)+(d-c)*t; gy=(c-a)*(1-u)+(d-b)*u
            h=a*(1-u)*(1-t)+b*u*(1-t)+c*(1-u)*t+d*u*t
            dx=dx*.1-gx*.9;dy=dy*.1-gy*.9;l=(dx*dx+dy*dy)**.5
            if l<1e-6:break
            dx/=l;dy/=l;x+=dx;y+=dy
            if x<1 or y<1 or x>=nx-2 or y>=ny-2:break
            i2=int(x);j2=int(y);u2=x-i2;t2=y-j2
            h2=z[j2,i2]*(1-u2)*(1-t2)+z[j2,i2+1]*u2*(1-t2)+z[j2+1,i2]*(1-u2)*t2+z[j2+1,i2+1]*u2*t2
            dh=h2-h; cap=max(-dh/cell,.01)*v*w*5
            if s>cap or dh>0:
                q=min(dh,s) if dh>0 else (s-cap)*.3
                s-=q
            else:
                q=-min((cap-s)*.3,-dh); s-=q
            z[j,i]+=q*(1-u)*(1-t);z[j,i+1]+=q*u*(1-t);z[j+1,i]+=q*(1-u)*t;z[j+1,i+1]+=q*u*t
            v=min((max(v*v-dh*.4,.01))**.5,8.);w*=.985
def build():
    d=np.abs(XX-river_x(YY))
    narrow=np.exp(-((YY-1650)/260)**2)
    half=46-16*narrow+7*np.sin(YY/170.)
    e=np.clip(d-half,0,None)
    prof=(95+70*narrow)*(1-np.exp(-e/(95-25*narrow)))+.36*e+.00030*e**2
    r=ridged(900,7); r=(r-r.min())/(r.max()-r.min())
    amp=np.clip(e/450,0,1)**1.2
    z=bed(YY)+prof+amp*(r-.35)*760
    # the mountain that fails: right bank, above the narrows
    pk=np.hypot((XX-1010)/620,(YY-1900)/760); z+=1250*np.clip(1-pk,0,None)**1.1*(.75+.5*r)
    pk=np.hypot((XX+1050)/600,(YY-3100)/900); z+=900*np.clip(1-pk,0,None)*(.7+.6*r)
    z+=np.clip(e/60,0,1)*vnoise(40)*4
    sd=XX-river_x(YY); cw=60+.10*np.clip(sd,0,None)      # couloir feeding the slide path
    z-=np.clip((sd-70)/120,0,1)*np.clip((1000-sd)/250,0,1)*105*np.exp(-((YY-1850-18*np.sin(sd/110.))/cw)**2)
    z=z.astype(np.float64); erode(z,220000,3,CELL); z=.6*z+.4*gaussian_filter(z,.8)
    # village terrace, right bank near the gorge mouth
    sd=XX-river_x(YY); ty=np.clip((130-np.abs(YY-470))/45,0,1); tx=np.clip((sd-half)/8,0,1)*np.clip((165-sd)/50,0,1); tm=ty*tx
    z=z*(1-tm)+tm*(bed(YY)+15+.05*np.clip(sd-60,0,None)+vnoise(50)*.8)
    keep=np.clip(e/14,0,1); fl=bed(YY)+vnoise(24)*.7+ (d/half)**2*2.2
    z=np.minimum(z,1e9)*keep+fl*(1-keep)
    return z.astype(np.float32)
if __name__=="__main__":
    z=build(); np.save(sys.argv[1]+"/terrain.npy",z); print(z.min(),z.max(), z[475,[520,560,600,630]])
