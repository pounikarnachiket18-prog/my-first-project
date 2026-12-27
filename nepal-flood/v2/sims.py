"""New shallow-flow simulations: glof (rock/ice falls into a moraine-dammed lake, wave overtops, dam is cut) and slope (soaked slope fails). sims.py glof|slope"""
import sys,os,numpy as np,time;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","sim"))
from flow import step,speed
from terrain import _perlin
from scipy.ndimage import gaussian_filter,map_coordinates
S=os.environ["SIM"]+"/";f32=np.float32;r=np.random.default_rng(7);pn=lambda ny,nx,sc:_perlin(ny,nx,4./sc,r.uniform(0,6.283,(256,256)));t0=time.time()
def glof():
    ny,nx=640,200;y=np.arange(ny)*4.;x=(np.arange(nx)-nx/2)*4.;xx,yy=np.meshgrid(x,y);sm=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
    n=pn(ny,nx,220)*22+pn(ny,nx,90)*10+pn(ny,nx,35)*4.
    wall=np.clip(np.abs(xx)-95-20*np.sin(yy/170.),0,None)**1.18*.62
    rock=60+.085*np.clip(yy,0,900)+wall+n*np.clip(np.abs(xx)/160,.15,1);rock-=46*np.exp(-((yy-1230)/300)**2)*np.clip(1-np.abs(xx)/150,0,1);rock+=np.clip(yy-1640,0,None)*.80*(1+.25*pn(ny,nx,260))
    tent=np.clip(1-np.abs(yy-900-.0022*xx**2)/np.where(yy>900,105,175),0,1)**.8;top=126+88*tent+pn(ny,nx,60)*4+pn(ny,nx,24)*2-9*np.exp(-(xx/26)**2)*(tent>.5)      # level crest, one low notch
    mor=np.where((tent>0),np.clip(top-rock,0,None),0)
    ice=np.where(yy>1440,np.clip((yy-1440)/60,0,1)**.5*75*np.clip(1-(np.abs(xx)/150)**2,0,1),0)*np.clip((2150-yy)/250,0,1)
    ground=(rock+ice).astype(f32);er_=mor.astype(f32);lvl=(ground+er_)[205:235].min(0).min()+0;lvl=np.max((ground+er_)[205:245,100])-5.
    z=(ground+er_).astype(f32);w=np.where((yy>870)&(yy<1520),np.clip(lvl-z,0,None),0).astype(f32)
    from scipy.ndimage import label
    lb,_=label(w>0);w=np.where(lb==lb[307,100],w,0).astype(f32);print("lake lvl",lvl,"depth",w.max(),"Mm3",w.sum()*16/1e6,"crest",z[225,60:140].max())
    s=(70*np.clip(1-((xx-20)/105)**2-((yy-2150)/150)**2,0,None)).astype(f32);s=gaussian_filter(s,2);bed=(ground-0).astype(f32);qx,qy,sx,sy=[np.zeros_like(z) for _ in range(4)];MS=np.full_like(z,.16);M0=np.zeros_like(z);H=[];A=[];E=[];V=[]
    for i in range(3600):
        dt=.05;zs=bed+er_
        if i>120:step(zs,s,sx,sy,dt,.02,MS,75.)
        if i>120:                                  # part of the slide sinks and becomes lake bed; water rides on it
            k=(w>3)&(s>0);s=np.where(k,s*(1-.012),s).astype(f32)
        g=(zs+s).astype(f32);step(g,w,qx,qy,dt,.03,M0,45.);w[:3]*=.8
        u,v=speed(w,qx,qy);sp=np.hypot(u,v);e=np.minimum(np.clip(sp-2.2,0,14)*.20*np.clip(w,0,3)*dt*(i>300),er_);er_=(er_-e);er_=np.where(er_>.5,.985*er_+.015*gaussian_filter(er_,1),er_).astype(f32)
        if i%9==0:H.append(w.astype(np.float16));A.append(s.astype(np.float16));E.append(er_.astype(np.float16));V.append(sp.astype(np.float16))
    H=np.array(H);print("overtop q",[round(float(H[k][190].max()),1) for k in range(0,400,40)],"cut",[round(float(E[k][225,60:140].min()),1) for k in range(0,400,40)],"wave",[round(float((H[k]+A[k]+E[k]+ground)[300,100]),1) for k in range(0,400,40)]);np.savez(S+"glof.npz",h=H,a=np.array(A),e=np.array(E),v=np.array(V),g=ground,ice=ice.astype(f32),y=y,x=x,lvl=lvl,mor=mor.astype(f32))
def slope():
    ny,nx=300,220;y=np.arange(ny)*4.;x=(np.arange(nx)-nx/2)*4.;xx,yy=np.meshgrid(x,y);n=pn(ny,nx,260)*30+pn(ny,nx,110)*11+pn(ny,nx,45)*4
    z=np.where(yy<230,yy*.05,11.5+(yy-230)*.66)+n*np.clip(yy/300,.1,1)+.00035*xx**2*np.clip(yy/400,0,1);z=gaussian_filter(z,1.5).astype(f32)
    u=((xx-15-12*np.sin(yy/60))/120)**2+((yy-640)/235)**2;s=(24*np.clip(1-u,0,None)**.42).astype(f32);s=gaussian_filter(s,.8);bed=(z-s).astype(f32);sx,sy=np.zeros_like(z),np.zeros_like(z);MS=np.full_like(z,.30);H=[];Vx=[];Vy=[]
    for i in range(1300):
        MS[:]=.30+.32*np.clip(1-i/150,0,1);step(bed,s,sx,sy,.04,.03,MS,42.)
        if i%5==0:a,b=speed(s,sx,sy);H.append(s.astype(np.float16));Vx.append(a.astype(np.float16));Vy.append(b.astype(np.float16))
    H=np.array(H);print("front",[float(y[np.nonzero((H[k]>1.).sum(1)>3)[0][0]]) for k in range(0,260,26)],"vmax",[round(float(np.hypot(Vx[k],Vy[k]).max()),1) for k in range(0,260,26)]);np.savez(S+"slope.npz",h=H,vx=np.array(Vx),vy=np.array(Vy),b=bed,z=z,x=x,y=y)
{"glof":glof,"slope":slope}[sys.argv[1]]();print("t",time.time()-t0)
