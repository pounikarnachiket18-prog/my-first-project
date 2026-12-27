"""Shot 6: down onto the real Imja glacial lake and its glacier, then straight at the ice."""
from rig import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);R=Real();NF=105
m=real_mat(R,None,(-12000,13000,-9000,12000),1,1.,1.);far=real_mat(R,None,None,4);bx=(-2600,4400,-2400,2600);fine(R,m,*bx,2)
R.patch("n",-8000,10000,-7000,8000,1,m,(bx[0]+12,bx[1]-12,bx[2]+12,bx[3]-12),1.);R.patch("f",-1e6,1e6,-1e6,1e6,6,far,(-7900,9900,-6900,7900),15.);R.C=None
lz=R.at(200,-20);w=Mat("Lake");b1=w.noise(.05,8,.65);b2=w.noise(.6,6,.6);lk=w.done(w.bsdf(w.mix(w.smooth(b1,.3,.7),(.075,.135,.135),(.12,.185,.175)),.07,w.math('ADD',b1,w.math('MULTIPLY',b2,.25)),.10,.5,spec=.5),None)
grid_mesh("lake",np.linspace(-1500,1450,8),np.linspace(-700,800,8),np.full((8,8),lz+1.4)).data.materials.append(lk)
SUN=(27,248);sky(SUN[0],SUN[1],.08,5.8,(1,.84,.63));sd=sundir(*SUN);cam=camera((0,0,0),(0,1,0),21,400000);cam.data.clip_start=2
g=lambda x,y,h:(x,y,R.at(x,y)+h);KF=[0,45,80,105];P=track(KF,[g(-4300,700,1150),g(-1700,250,560),g(700,-120,170),g(2150,-260,45)],9,NF);A=track(KF,[g(300,0,0),g(1600,-100,60),g(2700,-300,60),g(3000,-380,0)],9,NF)
def frame(f):look(cam,P[f]+[sh(f,0,1.5),0,sh(f,1,1.5)],A[f],.16*math.sin(f/105*math.pi*1.6))
def post(rgb,z,c,Rm,fl,f):
    rgb=shade_haze(rgb,z,c,Rm,fl,5000,scale=38000,hs=2600,sun=sd);o=clouds(z,c,Rm,fl,[layer(6500,7500,.42,.0035,3600,700,.65,0.,(f*10,0),f*.02)],sd,(1.4,1.15,.86),(.15,.21,.33),tmax=60000,ns=90);r=rgb*o[...,3:]+o[...,:3];w=ss((f-97)/8);return r*(1-w)+np.array([.10,.42,.62])*1.1*w,dict(expo=.1,sat=1.14,con=1.08)
loop(frame,post,NF,cam)
