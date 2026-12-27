from real import *
import time
n=sys.argv[1];s=reset(pct=int(os.environ.get("PCT","42")),spp=8);common.HAZE[:]=[.40,.60,.95,.62];R=Real();t=time.time()
V={"a":((-9500,-9000,900),(2500,3500,2300),24,'fpv'),"b":((-3800,-700,900),(1200,60,150),26,'imja'),"c":((-12000,-1500,900),(-3000,5800,1200),28,'k')}[n]
p,q,l,_=V;cx,cy=(p[0]*.6+q[0]*.4,p[1]*.6+q[1]*.4);lods(R,real_mat(R),cx,cy);z=float(R.at(p[0],p[1]));zq=float(R.at(q[0],q[1]))
sky(34,200,.11,4.6,(1,.93,.82));cam=camera((p[0],p[1],z+p[2]),(q[0],q[1],zq+q[2]),l,200000);cam.data.clip_start=2;print("built",time.time()-t,"z",z);t=time.time();render(f"{SIM}/../v2t_{n}.png");print("render",time.time()-t)
