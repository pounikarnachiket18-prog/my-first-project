"""India close-up Earth texture: real Sentinel-2 land, tinted sea, soft-blended into the global map."""
import numpy as np, cv2
D="/home/user/data/"
a=np.load(D+"india_s2.npy")[:3].transpose(1,2,0).astype(np.float32)
sea_nodata=(a.sum(2)==0)
g=cv2.cvtColor(cv2.imread(D+"earth_color_4096x2048.jpg"),cv2.COLOR_BGR2RGB)
H,W=a.shape[:2]
x0,x1,y0,y1=(60+180)/360*4096,(98+180)/360*4096,(90-38)/180*2048,(90-2)/180*2048
crop=cv2.resize(g[int(y0):int(y1),int(x0):int(x1)],(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
ndwi=(np.load(D+"india_s2.npy")[1].astype(np.float32)-np.load(D+"india_s2.npy")[3])
land=np.clip(a/3300,0,1)**(1/1.25)
m=land.mean(2,keepdims=True); land=np.clip(m+(land-m)*1.35,0,1)
# valid S2 land mask: drop nodata + sea-coloured pixels touching big nodata areas
big=cv2.morphologyEx(sea_nodata.astype(np.uint8),cv2.MORPH_OPEN,np.ones((25,25)))
big=cv2.dilate(big,np.ones((61,61)))
coastwater=(ndwi>150)&(big>0)
use=((~sea_nodata)&(~coastwater)).astype(np.float32)
hole=(sea_nodata&(big==0)); hole[(38-27)*128:]=False
use8=cv2.GaussianBlur(use,(3,3),0)[...,None]
sea=np.array([.012,.055,.13],np.float32)
lum=crop.mean(2,keepdims=True)
isblue=(crop[...,2:3]>crop[...,0:1]*1.15).astype(np.float32); isblue=cv2.GaussianBlur(isblue,(9,9),0)[...,None]
base=np.where(isblue>.5,sea+ (lum-.1).clip(0,.3)*.35,crop)
# shelf glow along the coast
dist=cv2.distanceTransform((use<.5).astype(np.uint8),cv2.DIST_L2,5)
shelf=np.exp(-dist/14)[...,None]*np.array([.02,.10,.11],np.float32)
base=np.where(isblue>.5,base+shelf,base)
base[big>0]=(sea+shelf)[big>0]
out=base*(1-use8)+land*use8
out[hole]=[.75,.78,.82]
cv2.imwrite(D+"india_tex.png",(np.clip(out,0,1)[...,::-1]*255).astype(np.uint8))
wm=(1-use8[...,0])*(1-hole); cv2.imwrite(D+"india_water.png",(wm*255).astype(np.uint8))
cv2.imwrite(D+"india_tex_prev.jpg",(np.clip(out,0,1)[::5,::5,::-1]*255).astype(np.uint8))
