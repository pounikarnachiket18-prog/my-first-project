"""360 degree view of the real Khumbu with clouds -> sim/pano.exr-like npy (linear), used as sky/refraction for macro shots"""
from rig import *
s=setup(100,10);s.render.resolution_x=s.render.resolution_y=900;R=Real();far=real_mat(R,None,None,3);R.patch("n",-17000,-3000,-13000,3000,1,far);R.patch("m",-1e6,1e6,-1e6,1e6,5,far,(-16900,-3100,-12900,2900),12.);R.C=None
SUN=(30,250);sky(SUN[0],SUN[1],.09,5.4,(1,.88,.72));sd=sundir(*SUN);cam=camera((0,0,0),(0,1,0),18,400000);cam.data.clip_start=3;C0=np.array([-11300.,-6800.,R.at(-11300,-6800)+2600.]);H,W=1536,3072;out=np.zeros((H,W,3),np.float32);best=np.full((H,W),-1.,np.float32)
lo=((np.arange(W)+.5)/W-.5)*2*np.pi;la=(.5-(np.arange(H)+.5)/H)*np.pi;lo,la=np.meshgrid(lo,la);v=np.stack([np.cos(la)*-np.sin(lo)*-1,np.cos(la)*np.cos(lo),np.sin(la)],-1)   # x=sin(lon), y=cos(lon): lon 0 = north
for d,u in(((0,1,0),(0,0,1)),((1,0,0),(0,0,1)),((0,-1,0),(0,0,1)),((-1,0,0),(0,0,1)),((0,0,1),(0,-1,0)),((0,0,-1),(0,1,0))):
    d,u=np.array(d,float),np.array(u,float);rt=np.cross(d,u);M=Matrix(np.stack([rt,u,-d],1).tolist());cam.location=C0;cam.rotation_euler=M.to_euler();bpy.context.view_layer.update();rgb,z=raw(S_:=SIM+"/_p.exr") if 0 else raw(SIM+"/_p.exr");Rm=np.array(cam.rotation_euler.to_matrix());fl=cam.data.lens/36*900
    rgb=shade_haze(rgb,z,C0,Rm,fl,4500,scale=42000,hs=2600,sun=sd);o=clouds(z,C0,Rm,fl,[layer(8000,9600,.46,.0022,5200,1000,.65)],sd,(1.4,1.2,.95),(.15,.21,.33),tmax=60000,ns=90);rgb=rgb*o[...,3:]+o[...,:3]
    q=v@Rm;f=-q[...,2];i=q[...,0]/np.maximum(f,1e-3)*fl+450-.5;j=450-q[...,1]/np.maximum(f,1e-3)*fl-.5;k=(f>best)&(f>.3)&(i>=-1)&(i<=900)&(j>=-1)&(j<=900)
    for c in range(3):out[...,c][k]=map_coordinates(rgb[...,c],[j[k],i[k]],order=1,mode='nearest')
    best[k]=f[k]
np.save(SIM+"/pano.npy",out);Image.fromarray((agx(out)*255).astype(np.uint8)).resize((1536,768)).save(SIM+"/../pano.png");print("FRAME pano")
