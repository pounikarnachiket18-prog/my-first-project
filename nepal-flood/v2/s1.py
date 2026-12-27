"""Shot 1: FPV through the real Khumbu, over a ridge, the Lhotse wall opens, plunge into cloud."""
from rig import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);R=Real();NF=150
m=real_mat(R,None,(-14000,12000,-14000,14000),1,1.0,1.);far=real_mat(R,None,None,4)
V=os.environ.get("V","")
R.patch("n",-13900,2000,-6500,6000,1,m);R.patch("m",-13900,11900,-13900,13900,3,m,(-13880,1980,-6480,5980),6.);R.patch("f",-1e6,1e6,-1e6,1e6,8,far,(-13800,11800,-13800,13800),20.);R.C=None
SUN=(22,262);sky(SUN[0],SUN[1],.075,6.0,(1,.82,.60));sd=sundir(*SUN);cam=camera((0,0,0),(0,1,0),20,400000);cam.data.clip_start=3
KF=[0,40,75,108,150];g=lambda x,y,h:(x,y,R.at(x,y)+h)
P=track(KF,[g(-10500,-6400,900),g(-8900,-3700,1600),g(-6600,-1200,1250),g(-5200,1200,1250),g(-3500,3600,300)],9,NF)
A=track(KF,[g(-6300,-3700,300),g(-4500,1500,400),g(-1500,6500,900),g(-1000,7000,700),g(-1200,6000,-200)],10,NF)
def frame(f):look(cam,P[f]+[sh(f,0,3),0,sh(f,1,3)],A[f],-.35*math.sin(f/150*2*math.pi*1.1))
def post(rgb,z,c,Rm,fl,f):
    g_=ss((f-112)/34);ex=[layer(c[2]-900,c[2]+700,.80*g_,.010*g_,1300,260,.55,0.,(f*9,f*22),f*.03,(c[0]+Rm[0,2]*-500,c[1]+Rm[1,2]*-500),1500.)] if g_>0 else []
    rgb=shade_haze(rgb,z,c,Rm,fl,4500,scale=42000,hs=2600,sun=sd);o=clouds(z,c,Rm,fl,[layer(3900,5150,.50,.010,3800,650,.6,0.,(f*14,f*6),f*.02),layer(8900,10300,.30,.0010,9000,1500,.7,0.,(f*20,0))]+ex,sd,(1.25,1.02,.76),(.13,.19,.31),tmax=60000,ns=104);return rgb*o[...,3:]+o[...,:3],dict(expo=.1,sat=1.12,con=1.10)
loop(frame,post,NF,cam)
