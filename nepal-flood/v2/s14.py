"""Shot 14: pull up from the Everest valleys to the whole of Nepal; ice, rain and slopes drain down the real rivers."""
from rig import *
out,f0,f1,st,pct,spp=args();s=setup(pct,spp);R=Real("nepal");NF=230;VZ=2.0;R.Z=R.Z*VZ;pr=[]
def extra(m,hs,sp,uv,bh,R,_):
    r=river_nodes(m,R);v=m.N('ShaderNodeValue');v2=m.N('ShaderNodeValue');v3=m.N('ShaderNodeValue');pr.extend([v,v2,v3]);on=m.smooth(m.math('SUBTRACT',r[1],v.outputs[0]),0.,.18);wv=m.math('POWER',m.math('FRACT',m.math('ADD',m.math('MULTIPLY',r[1],5.),v2.outputs[0])),4.)
    h=m.math('DIVIDE',sp[2],VZ);c=m.mix(m.smooth(h,180,900),(1.,.56,.24),(1.,.80,.55));c=m.mix(m.smooth(h,1300,3000),c,(.12,.70,1.));pl=m.smooth(h,500,160);big=m.smooth(r[2],.42,.62);kp=m.math('SUBTRACT',1.,m.math('MULTIPLY',pl,m.math('SUBTRACT',1.,big)));e=m.math('MULTIPLY',m.math('MULTIPLY',m.math('MULTIPLY',m.math('POWER',r[0],1.7),kp),on),m.math('MULTIPLY',v3.outputs[0],m.math('ADD',.9,m.math('MULTIPLY',wv,4.))))
    b=m.bsdf(hs,.95,bh,.7,1.,spec=.1);b.node.inputs['Emission Color'].default_value=(1,1,1,1);m.L(c,b.node.inputs['Emission Color']);m.L(e,b.node.inputs['Emission Strength']);return m.done(b,None)
m=real_mat(R,None,None,1,1.1,1.,1.2,.05,extra);R.patch("n",150000,330000,-80000,70000,1,m);R.patch("f",-1e7,1e7,-1e7,1e7,3,m,(150600,329400,-79400,69400),60.);R.C=None
SUN=(28,235);sky(SUN[0],SUN[1],.07,4.6,(1,.86,.68));sd=sundir(*SUN);cam=camera((0,0,0),(0,1,0),24,4e6);cam.data.clip_start=50
P=track([0,30,105,185,230],[(243000,-46000,20500),(244000,-62000,27000),(300000,-150000,105000),(352000,-205000,235000),(372000,-215000,262000)],16,NF);A=track([0,30,105,185,230],[(256000,24000,14500),(252000,20000,9000),(205000,0,0),(95000,-6000,0),(80000,-4000,0)],16,NF)
def frame(f):
    look(cam,P[f],A[f],-.12*math.sin(min(f/150,1)*math.pi));pr[0].outputs[0].default_value=4.0*(1-ss((f-28)/150))-.2;pr[1].outputs[0].default_value=f/30*.9;pr[2].outputs[0].default_value=1.0+.5*ss((f-90)/100)
def post(rgb,z,c,Rm,fl,f):
    al=c[2];H_,W_=z.shape;ii,jj=np.meshgrid((np.arange(W_)+.5-W_/2)/fl,(H_/2-np.arange(H_)-.5)/fl);vv=np.stack([ii,jj,-np.ones_like(ii)],-1)@Rm.T;n_=np.linalg.norm(vv,axis=-1);el=vv[...,2]/n_;d_=np.minimum(z,5e6)*n_;q_=ss((al-13000)/45000)
    dip=-math.sqrt(2*al/6.37e6)*.92-.035;u=np.clip((el-dip)/.10,0,1);space=np.array([.20,.42,.85])*np.exp(-u*5.)[...,None]*.9+np.array([.004,.009,.026]);fd=np.clip((d_-400000)/230000,0,1);fd=(fd*fd*(3-2*fd))[...,None]*q_
    rgb=np.where((z>3e6)[...,None],np.array([.006,.012,.03])+rgb*max(0,1-al/60000),rgb);rgb=shade_haze(rgb,z,c,Rm,fl,1000,scale=230000*(1+al/120000),hs=8500,sun=sd,col=(.26,.42,.75),g=.12)
    sk=(z>3e6)[...,None];rgb=np.where(sk,rgb*(1-q_)+space*q_,rgb*(1-fd)+space*fd);k=1-ss((al-25000)/60000)
    if k<=0:return rgb,dict(expo=.25,sat=1.14,con=1.08,bloom=.16)
    o=clouds(z,c,Rm,fl,[layer(6500,13500,.40*k+.02,.0010,26000,5200,.65,0.,(f*50,f*30),f*.02)],sd,(1.35,1.2,1.0),(.16,.22,.34),tmax=1.6e6,ns=120);from scipy.ndimage import maximum_filter;w_=1-gaussian_filter(maximum_filter((z>9e5).astype(np.float32),7),1.5)[...,None]*min(1,q_*8);return rgb*(1-(1-o[...,3:])*w_)+o[...,:3]*w_,dict(expo=.25,sat=1.14,con=1.06,bloom=.16)
loop(frame,post,NF,cam)
