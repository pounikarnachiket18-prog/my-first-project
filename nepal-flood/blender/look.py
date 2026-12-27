import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from common import *
which,out=sys.argv[1],sys.argv[2];reset(pct=40,spp=20)
z=np.load(SIM+"/terrain.npy");dam=np.load(SIM+"/dam.npy")
if which=="wide":
    valley(z);w=np.load(SIM+"/river0.npy");water(z,w,np.stack([w*0,np.where(w>.1,5,0)]),0.)
    camera((river_x(150)-60,150,260),(260,2100,430),24)
if which=="dam":
    W=np.load(SIM+"/last.npz");zs=np.load(SIM+"/zscar.npy");valley(zs,W['dam']);water(zs+W['dam'],W['h'],W['v'],.25)
    camera((river_x(1050)+10,1000,330),(river_x(2050),2050,130),30)
sky();render(out)
