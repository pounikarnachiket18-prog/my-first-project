"""Shot 3: monsoon towers roll from the plains into the real Himalaya; the camera ends up inside one."""
from rig import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);R=Real("nepal");NF=120;R.Z=R.Z*1.7
bx=(100000,400000,-190000,140000);R.patch("n",150000,340000,-60000,60000,1,(m:=real_mat(R,None,bx,1,1.15,1.,1.2,.06)));R.patch("m",*bx,3,m,(150500,339500,-59500,59500),30.);R.C=None
SUN=(17,238);sky(SUN[0],SUN[1],.085,5.5,(1,.74,.50));sd=sundir(*SUN);cam=camera((0,0,0),(0,1,0),22,900000);cam.data.clip_start=20
P=track([0,60,95,120],[(262000,-128000,11500),(258000,-112000,11800),(255000,-96000,11500),(254000,-82000,10500)],12,NF);A=track([0,60,120],[(250000,30000,12500),(248000,30000,13500),(244000,20000,14500)],14,NF)
def frame(f):look(cam,P[f],A[f],.05*math.sin(f/60))
def post(rgb,z,c,Rm,fl,f):
    dk=ss((f-55)/55);rgb=shade_haze(rgb,z,c,Rm,fl,1000,scale=170000,hs=9000,sun=sd,col=(.33,.45,.66))
    rgb=np.where((z>3e5)[...,None],rgb*(1-.8*dk)+np.array([.075,.10,.145])*.8*dk,rgb*(1-.45*dk))
    fr=-62000+f*380;fl_=[]
    for t0,X,Y,Zz in((66,238000,-52000,9000),(84,262000,-50000,8500),(101,250000,-48000,10500)):
        u=f-t0
        if 0<=u<14:fl_.append((X,Y,Zz,(9*math.exp(-u/2.)+5*(u in(4,5)))*1.2,4200))
    L=[layer(3600,21000,.56,.0019,17000,1300,.95,.95,(f*60,-f*330),f*.03,centre=(256000,-52000+f*230),radius=62000),layer(2600,5600,.46,.0014,11000,1100,.85,0.,(f*40,-f*300),f*.03,centre=(256000,-40000+f*230),radius=90000)]
    g_=ss((f-62)/46)
    g_=max(g_,1e-3);L.append(layer(3000,24000,.74*g_,.0011*g_,8000,1000,.80,0.,(f*20,-f*160),f*.05,centre=(c[0]-1500,c[1]+9000),radius=26000))
    o=clouds(z,c,Rm,fl,L,sd,tuple(np.array((1.45,1.12,.86))*(1-.80*dk)),tuple(np.array((.075,.115,.20))*(1-.35*dk)),(0,0,0),tmax=260000,ns=170,flash=fl_);r=rgb*o[...,3:]+o[...,:3]
    if dk>.5:r=rainfx(r,f,(dk-.5)*2,.10,.35)
    return r,dict(expo=.1,sat=1.12,con=1.12)
loop(frame,post,NF,cam)
