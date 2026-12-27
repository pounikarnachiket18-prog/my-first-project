"""Real Himalaya for Blender: Sentinel-2 colour on Copernicus heights. Local metres, origin at Imja lake."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","blender"))
from common import *
import common
from terrain import _perlin
from mathutils import Matrix
OX,OY=492700.,3086000.
class Real:
    def __init__(k,npz="khumbu",sun=(160,42)):
        d=np.load(f"{SIM}/{npz}.npz");k.n=npz;kh=npz=='khumbu';k.res=float(d['res']);k.x0=float(d['x0'])-OX*kh;k.y1=float(d['y1'])-OY*kh;p=SIM+f"/{npz}_prep.npz"
        if not os.path.exists(p):
            Z=d['Z'];C=d['C'].astype(np.float32);C=np.clip(C-(1000 if np.percentile(C[C[...,0]>0],1)>950 else 0),0,None)/10000.
            gy,gx=np.gradient(gaussian_filter(Z,1.2),k.res);az,el=np.radians(sun[0]),np.radians(sun[1]);L=np.array([math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)])
            n=np.stack([-gx,gy,np.ones_like(Z)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);ci=np.clip((n@L),0,1);cc=.55;f=(L[2]+cc)/(ci+cc);C=C*np.clip(f,.6,1.8)[...,None]
            sl=np.clip(np.hypot(gx,gy),0,1.6);r=np.random.default_rng(2);det=0
            for sc,a in((180,16.),(80,9.),(38,5.)):det=det+(np.abs(_perlin(*Z.shape,k.res/sc,r.uniform(0,6.283,(256,256))))-.25)*a
            lum=C.mean(-1);hp=lum-gaussian_filter(lum,4);Z=Z+det*np.clip(sl-.25,0,1.2)+np.clip(hp,-.15,.15)*14*np.clip(sl,.2,1)
            np.savez(p,Z=Z.astype(np.float32),C=np.clip(C,0,1.2).astype(np.float16))
        q=np.load(p);k.Z=q['Z'];k.C=q['C'].astype(np.float32);k.h,k.w=k.Z.shape
    def at(k,x,y,o=1):
        y,x=np.broadcast_arrays(np.asarray(y,float),np.asarray(x,float));v=map_coordinates(k.Z,[((k.y1-y)/k.res-.5).ravel(),((x-k.x0)/k.res-.5).ravel()],order=o,mode='nearest').reshape(x.shape);return v if v.ndim else float(v)
    def image(k,name,x0,x1,y0,y1,st=1):
        j0,j1,i0,i1=k.ix(x0,x1,y0,y1);c=k.C[j0:j1:st,i0:i1:st];im=bpy.data.images.new(name,c.shape[1],c.shape[0],float_buffer=True);im.colorspace_settings.name='Non-Color'
        im.pixels.foreach_set(np.concatenate([c[::-1],np.ones_like(c[...,:1])],-1).astype(np.float32).ravel());im.pack();return im
    def ix(k,x0,x1,y0,y1):f=lambda v,m:int(np.clip(v,0,m));return f((k.y1-y1)/k.res,k.h),f((k.y1-y0)/k.res,k.h),f((x0-k.x0)/k.res,k.w),f((x1-k.x0)/k.res,k.w)
    def patch(k,name,x0,x1,y0,y1,st,mat,hole=None,dz=0.):
        j0,j1,i0,i1=k.ix(x0,x1,y0,y1);Z=(k.Z if st==1 else gaussian_filter(k.Z[j0:j1,i0:i1],st*.4))[(slice(j0,j1,st),slice(i0,i1,st)) if st==1 else (slice(None,None,st),slice(None,None,st))];xs=k.x0+(np.arange(i0,i1,st)+.5)*k.res;ys=k.y1-(np.arange(j0,j1,st)+.5)*k.res
        m=None
        if hole:xx,yy=np.meshgrid(xs,ys);a,b,c,d=hole;m=~((xx>a)&(xx<b)&(yy>c)&(yy<d))
        o=grid_mesh(name,xs,ys[::-1],Z[::-1]-dz,None if m is None else m[::-1]);o.data.materials.append(mat);return o
def real_mat(R,haze=60000,box=None,st=1,gain=1.,bump=1.,grade=1.12,ns=1.,extra=None,zs=1.):
    """satellite colour + close-up detail"""
    box=box or(R.x0,R.x0+R.w*R.res,R.y1-R.h*R.res,R.y1);j0,j1,i0,i1=R.ix(*box);X0=R.x0+i0*R.res;Y0=R.y1-j1*R.res;im=R.image("sat",*box,st)
    m=Mat("Real");sp=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;uv=m.N('ShaderNodeCombineXYZ',{0:m.math('DIVIDE',m.math('SUBTRACT',sp[0],X0),(i1-i0)*R.res),1:m.math('DIVIDE',m.math('SUBTRACT',sp[1],Y0),(j1-j0)*R.res),2:0.}).outputs[0]
    t=m.N('ShaderNodeTexImage',{0:uv},image=im,interpolation='Cubic',extension='EXTEND').outputs[0];lum=m.N('ShaderNodeRGBToBW',{0:t}).outputs[0];snow=m.smooth(lum,.32,.62)
    n1=m.noise(.012*ns,9,.66);n2=m.noise(.09*ns,9,.7);n3=m.noise(.7*ns,7,.7);d=m.math('ADD',.25,m.math('MULTIPLY',m.math('ADD',m.math('ADD',n1,n2),m.math('MULTIPLY',n3,.5)),.62));d=m.N('ShaderNodeMix',{0:m.math('MULTIPLY',snow,.72),2:d,3:.92}).outputs[0]
    # steep faces: the satellite sees them edge-on, so blend in layered rock / fluted ice of the same brightness
    nz=m.N('ShaderNodeSeparateXYZ',{0:m.N('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];stp=m.smooth(nz,.62,.34);fl=m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',sp[0],1.),1:m.math('MULTIPLY',sp[1],1.),2:m.math('MULTIPLY',sp[2],.16)}).outputs[0]
    st_=m.noise(.035,9,.68,fl,.4);ly=m.noise(1.,8,.65,m.N('ShaderNodeCombineXYZ',{0:m.math('MULTIPLY',sp[0],.003),1:m.math('MULTIPLY',sp[1],.003),2:m.math('MULTIPLY',sp[2],.03)}).outputs[0],.5)
    rk=m.mix(m.smooth(ly,.35,.65),(.055,.048,.044),(.23,.195,.165));ice=m.smooth(m.math('ADD',m.math('MULTIPLY',st_,1.15),m.math('MULTIPLY',lum,.55)),.62,.80);sc=m.mix(ice,rk,(.74,.79,.86));t=m.mix(m.math('MULTIPLY',stp,.78),t,sc)
    v=m.N('ShaderNodeVectorMath',{0:t,1:m.N('ShaderNodeCombineXYZ',{0:d,1:d,2:d}).outputs[0]},operation='MULTIPLY').outputs[0];hs=m.N('ShaderNodeHueSaturation',{'Saturation':grade,'Value':gain,'Color':v}).outputs[0]
    bh=m.math('ADD',m.math('MULTIPLY',n1,26.),m.math('ADD',m.math('MULTIPLY',n2,7.),m.math('MULTIPLY',n3,1.6)));bh=m.math('ADD',bh,m.math('MULTIPLY',lum,10.))
    bump=bump/ns
    if extra:return extra(m,hs,sp,uv,bh,R,(X0,Y0,(i1-i0)*R.res,(j1-j0)*R.res))
    return m.done(m.bsdf(hs,m.math('SUBTRACT',.95,m.math('MULTIPLY',snow,.35)),bh,m.math('MULTIPLY',bump,m.math('SUBTRACT',.85,m.math('MULTIPLY',snow,.6))),1.,spec=.2),haze)
def fine(R,mat,x0,x1,y0,y1,k=3,amp=1.,name="fine"):
    """near patch refined k times with extra ridged rock detail"""
    j0,j1,i0,i1=R.ix(x0,x1,y0,y1);Z=zoom(R.Z[j0:j1,i0:i1],k,order=3,grid_mode=True,mode='nearest');d=R.res/k;gy,gx=np.gradient(Z,d);sl=np.clip(np.hypot(gx,gy)-.3,0,1.3);r=np.random.default_rng(9)
    lum=zoom(R.C[j0:j1,i0:i1].mean(-1),k,order=1,grid_mode=True,mode='nearest');sn=np.clip((lum-.35)/.3,0,1);add=0
    for sc,a in((60,7.),(27,4.),(13,2.2),(6.5,1.)):add=add+(np.abs(_perlin(*Z.shape,d/sc,r.uniform(0,6.283,(256,256))))-.25)*a
    Z=Z+add*sl*amp*(1-.55*sn);xs=R.x0+i0*R.res+(np.arange(Z.shape[1])+.5)*d;ys=R.y1-j0*R.res-(np.arange(Z.shape[0])+.5)*d;o=grid_mesh(name,xs,ys[::-1],Z[::-1]);o.data.materials.append(mat);return o
def lods(R,mat,cx,cy,near=6000,mid=14000):
    R.patch("n",cx-near,cx+near,cy-near,cy+near,1,mat);R.patch("m",cx-mid,cx+mid,cy-mid,cy+mid,3,mat,(cx-near+20,cx+near-20,cy-near+20,cy+near-20),6.)
    R.patch("f",-1e6,1e6,-1e6,1e6,8,mat,(cx-mid+80,cx+mid-80,cy-mid+80,cy+mid-80),20.)

def river_nodes(m,R,box=None):
    """texture with river brightness, distance to the sea and size for the whole data set"""
    q=np.load(f"{SIM}/{R.n}_rt.npz");I,L,A=q['I'],q['L'],q['A'];im=bpy.data.images.new("riv",I.shape[1],I.shape[0],float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.stack([I,L/1000.,A/3.,np.ones_like(I)],-1)[::-1].astype(np.float32).ravel());im.pack()
    k=R.w*R.res;h=R.h*R.res;sp=m.N('ShaderNodeSeparateXYZ',{0:m.pos()}).outputs;uv=m.N('ShaderNodeCombineXYZ',{0:m.math('DIVIDE',m.math('SUBTRACT',sp[0],R.x0),k),1:m.math('DIVIDE',m.math('SUBTRACT',sp[1],R.y1-h),h),2:0.}).outputs[0]
    t=m.N('ShaderNodeTexImage',{0:uv},image=im,interpolation='Linear',extension='EXTEND').outputs[0];return m.N('ShaderNodeSeparateColor',{0:t}).outputs
