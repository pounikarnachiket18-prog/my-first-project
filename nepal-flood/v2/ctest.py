import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from clouds import *;from PIL import Image
t=time.time();textures();print("tex",time.time()-t)
W,H=304,540;f=W/2/ .62;R=lambda p:np.array([[1,0,0],[0,-math.sin(p),-math.cos(p)],[0,math.cos(p),-math.sin(p)]],float)
ims=[]
for cam,p,L,sun in(((0,0,7500),-.12,[layer(3000,6500,.52,.012,5200,900,.6,.0)],(-.5,.6,.6)),((0,-22000,2600),.10,[layer(1500,12000,.55,.010,7000,1300,.6,.85)],(-.6,-.5,.55)),((0,0,5200),.0,[layer(3000,6500,.52,.012,5200,900,.6,.0)],(-.3,.7,.5))):
    t=time.time();o=clouds(np.full((H,W),1e9),cam,R(p),f,L,sun,ns=110);print("t",time.time()-t)
    y=np.linspace(0,1,H)[:,None,None];bg=np.array([.10,.25,.62])*(1-y)+np.array([.5,.68,.92])*y;c=bg*o[...,3:]+o[...,:3];c=1-np.exp(-c*1.1);ims.append((np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8))
Image.fromarray(np.concatenate(ims,1)).save(os.environ["SIM"]+"/../ct.png")
