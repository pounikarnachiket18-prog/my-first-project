"""Shot 2: out of the cloud, down the green valley to the village; then the flood arrives."""
from gorge import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);s.cycles.transparent_max_bounces=16;NF=105;zs,zat=gorge();village();F=Flood(zs);F.bed(zat);sd=storm_sky();cam=camera((0,0,0),(0,1,0),21)
Yf=np.interp(np.arange(NF),[0,40,105],[800,700,425]);P=track([0,30,65,105],[(river_x(190)-30,150,560),(river_x(260)-22,250,250),(river_x(330)-14,318,78),(river_x(345)-16,322,58)],9,NF);A=track([0,30,65,105],[(river_x(480)+20,480,120),(river_x(520)+20,520,60),(river_x(560)+10,560,46),(river_x(520)+2,520,50)],9,NF)
def frame(f):F.pose(F.q_at(Yf[f]),f);k=.03+.35*ss((f-60)/40);look(cam,P[f]+[sh(f,0,k),0,sh(f,1,k)],A[f],.14*math.sin(f/42))
def post(rgb,z,c,Rm,fl,f):return storm_post(rgb,z,c,Rm,fl,f,sd,F.fy,.5,zw=float(bed(F.fy))+24),dict(expo=.45,sat=1.12,con=1.10)
loop(frame,post,NF,cam)
