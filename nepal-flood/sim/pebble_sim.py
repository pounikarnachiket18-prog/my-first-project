"""Shot 1: three stones dropped into a tiny stream, water climbs, dam bursts. Froude-scaled 1:1600 onto flow.step."""
from flow import *
from terrain import _perlin
n,k,c,S=560,400,.0025,1600.;TS=S**.5
STONES=((-.112,.072,14),(.028,.078,28),(.165,.070,42));YD=.86;TB=92;NF=128          # x, radius, landing frame; dam y; burst frame
xs=(np.arange(k)-k/2)*c;ys=np.arange(n)*c;xx,yy=np.meshgrid(xs,ys)
def soil():
    r=np.random.default_rng(9);P=lambda s:_perlin(n,k,c/s,r.uniform(0,6.28,(256,256)));d=np.abs(xx-.03*np.sin(ys*4)[:,None])
    return .05*yy+.11*np.clip((d-.19)/.2,0,1)**1.4+P(.3)*.012*np.clip(d/.2,.2,1)+P(.05)*.004
def stone(i,f):
    """x,y,height above bed, roll angle"""
    x,R,l=STONES[i];g=9.81*.5
    if f<l:t=(l-f)/30;return x,YD,R*.55+g*t*t,.8*t*3,R
    if f<TB+2*i:return x,YD,R*.55+max(0,.010*math.sin(min((f-l)/4,1)*math.pi)),0.,R
    t=(f-TB-2*i)/30;s=(1.15+.22*i)*t*t*1.6+.15*t;return x*(1-.25*min(t,1))+(-.05,.03,.09)[i]*t,YD-s,R*.6+.022*abs(math.sin(9*t)),-s/R,R
def main(o):
    z0=soil();h=np.where((np.abs(xx-.03*np.sin(ys*4)[:,None])<.18),np.clip(.05*yy+.020-z0,0,None),0).astype(np.float32)*S;qx=np.zeros_like(h);qy=np.zeros_like(h);M=np.zeros_like(h)
    src=(yy>ys[-14])&(np.abs(xx-.03*np.sin(ys*4)[:,None])<.15);H=[];V=[];dt=.05;per=int(round(TS/30/dt))
    def ter(f):
        z=z0.copy()
        for i in range(3):
            x,y,hh,_,R=stone(i,f);d2=((xx-x)**2+(yy-y)**2)/(R*1.02)**2;top=.05*y+hh+R*.62*np.sqrt(np.clip(1-d2,0,None))
            if hh<R*.75:z=np.where(d2<1,np.maximum(z,top),z)
        if f>=30:                       # small gravel plugs the gaps, washes out at the burst
            a=min(1,(f-30)/16)*max(0,1-(f-TB)/3 if f>TB else 1);z=np.maximum(z,.05*yy+a*.066*np.exp(-((yy-YD)/.035)**2)*(np.abs(xx)<.24))
        return (z*S).astype(np.float32)
    for f in range(-60,NF):
        z=ter(max(f,0) if f>=0 else -99)
        for _ in range(per):
            h[src]+=.0052*S**2.5*dt/(src.sum()*16);step(z,h,qx,qy,dt,.05,M,40.);h[:3]*=.7
        if f>=0:u,v=speed(h,qx,qy);H.append((h/S).astype(np.float32));V.append((np.hypot(u,v)/TS).astype(np.float16))
    H=np.array(H);np.savez(o+"/pebble.npz",h=H,v=np.array(V));j=int((YD+.12)/c);print("depth behind by frame",[round(float(H[f,j].max())*100,1) for f in range(0,NF,12)],"front depth",[round(float(H[f,int(.45/c)].max())*100,1) for f in range(80,NF,6)],"vmax",max(float(v.max()) for v in V))
if __name__=="__main__":main(sys.argv[1])
