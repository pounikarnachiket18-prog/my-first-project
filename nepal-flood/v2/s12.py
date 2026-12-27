"""Shot 12: chasing the flood downstream from the air: mud, boulders, whole trees."""
from gorge import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);NF=135;zs,zat=gorge(near=(430,1000),ymin=250);F=Flood(zs,nsp=22000,ntb=150,ny=420) if 0 else Flood(zs,.8,420,210,22000,0,150);F.bed(zat);sd=storm_sky();cam=camera((0,0,0),(0,-1,0),20)
Yf=np.interp(np.arange(NF),[0,135],[935,560]);off=track([0,45,90,135],[(-10,170,120),(22,120,88),(-18,84,60),(12,44,46)],12,NF);tg=track([0,45,90,135],[(0,-10,0),(0,-14,2),(0,-20,4),(0,-55,2)],12,NF)
def frame(f):
    fy=F.pose(F.q_at(Yf[f]),f);y=fy+off[f,1];p=np.array([river_x(y)*.6+river_x(fy)*.4+off[f,0],y,bed(fy)+30+off[f,2]]);y2=fy+tg[f,1];k=.06+.3*ss((f-70)/50);look(cam,p+[sh(f,0,k),0,sh(f,1,k)],np.array([river_x(y2),y2,bed(fy)+8+tg[f,2]]),.12*math.sin(f/24))
def post(rgb,z,c,Rm,fl,f):return storm_post(rgb,z,c,Rm,fl,f,sd,F.fy,.45,zw=float(bed(F.fy))+20,mist=1),dict(expo=.45,sat=1.12,con=1.10)
loop(frame,post,NF,cam)
