"""Shared shot rig: linear Cycles render + depth -> haze, volumetric clouds, rain, lens, AgX film look."""
from real import *
from clouds import clouds,layer
import time,OpenEXR,PyOpenColorIO as OCIO
from PIL import Image
import glob
ss=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.));lerp=lambda a,b,t:a+(b-a)*t
sh=lambda f,k,a:a*(.6*math.sin(f*.7+k)+.4*math.sin(f*1.3+2*k)+.25*math.sin(f*2.1+3*k))
def track(KF,KP,sg,n):
    t=np.arange(-60,n+61);KP=np.array(KP,float);return np.stack([gaussian_filter(np.interp(t,KF,KP[:,i]),sg,mode='nearest') for i in range(KP.shape[1])],1)[60:60+n]
def look(cam,L_,A_,roll=0.):aim(cam,L_,A_);cam.rotation_euler=(cam.rotation_euler.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def setco(o,co):o.data.vertices.foreach_set("co",co.astype(np.float32).ravel());o.data.update()
def setsc(o,sc):o.data.attributes['sc'].data.foreach_set("value",sc.astype(np.float32))
def setup(pct=50,spp=10):
    s=reset(pct=pct,spp=spp);vl=s.view_layers[0];vl.use_pass_z=True;s.render.film_transparent=False;common.HAZE[:]=[.40,.58,.90,.7]
    ims=s.render.image_settings
    if 'media_type' in ims.bl_rna.properties:ims.media_type='MULTI_LAYER_IMAGE'
    ims.file_format='OPEN_EXR_MULTILAYER';ims.color_depth='16';ims.exr_codec='ZIPS';return s
_cp=None
def agx(rgb,look_='AgX - Medium High Contrast'):
    global _cp
    if _cp is None:
        c=OCIO.Config.CreateFromFile(glob.glob(os.path.join(sys.prefix,'lib/python*/site-packages/bpy/*/datafiles/colormanagement/config.ocio'))[0]);t=OCIO.DisplayViewTransform(src="Linear Rec.709",display="sRGB",view="AgX");g=OCIO.GroupTransform([OCIO.LookTransform(src="Linear Rec.709",dst="Linear Rec.709",looks=look_)]) if 0 else None
        lt=OCIO.LegacyViewingPipeline();lt.setDisplayViewTransform(t);lt.setLooksOverrideEnabled(True);lt.setLooksOverride(look_);_cp=lt.getProcessor(c).getDefaultCPUProcessor()
    a=np.ascontiguousarray(np.clip(rgb,0,60).astype(np.float32));_cp.applyRGB(a);return np.clip(a,0,1)
def raw(tmp):
    s=bpy.context.scene;s.render.filepath=tmp;bpy.ops.render.render(write_still=True);p=tmp if os.path.exists(tmp) else tmp+".exr";ch={k:v for q in OpenEXR.File(p,separate_channels=True).parts for k,v in q.channels.items()};pk=lambda suf:[np.asarray(v.pixels,np.float32) for k,v in ch.items() if k.endswith(suf)][0];rgb=np.stack([pk("Combined."+c) for c in "RGB"],-1);z=pk("Depth.Z") if any(k.endswith("Depth.Z") for k in ch) else pk(".Z");os.remove(p);return rgb,z
def camera_of(cam,W):
    m=np.array(cam.matrix_world.to_3x3()) if 0 else np.array(cam.rotation_euler.to_matrix());return np.array(cam.location),m,cam.data.lens/36.
def shade_haze(rgb,z,cam,R,f,L,col=(.36,.52,.80),scale=60000.,hs=None,sun=None,glow=(1.,.8,.55),g=.25):
    """distance haze that thins with altitude, brighter towards the sun"""
    H,W=z.shape;i,j=np.meshgrid((np.arange(W)+.5-W/2)/f,(H/2-np.arange(H)-.5)/f);v=np.stack([i,j,-np.ones_like(i)],-1)@R.T;n=np.linalg.norm(v,axis=-1);d=np.minimum(z,3e5)*n;dz=v[...,2]*np.minimum(z,3e5)
    k=1.
    if hs:u=dz/hs;k=np.where(np.abs(u)>1e-3,(1-np.exp(-np.clip(u,-30,60)))/np.where(np.abs(u)>1e-3,u,1),1)*math.exp(-(cam[2]-L)/hs)
    a=(1-np.exp(-d/scale*k))*(z<2.9e5);c=np.array(col,np.float32)[None,None]
    if sun is not None:s=np.array(sun)/np.linalg.norm(sun);mu=np.clip((v@s)/n,0,1);c=c+np.array(glow)[None,None]*(mu**6*g)[...,None]
    return rgb*(1-a[...,None])+c*a[...,None]
def rainfx(img,f,amt,ang=.12,col=.55,seed=0,length=.06):
    """three depths of falling streaks, motion-blurred"""
    H,W,_=img.shape;o=np.zeros((H,W),np.float32);from PIL import ImageDraw
    for l,(n,ln,sp,br) in enumerate(((420,.5,.045,.10),(170,1.,.085,.17),(40,2.3,.16,.28))):
        r=np.random.default_rng(seed*10+l);x=r.random(int(n*amt));y=(r.random(len(x))+f*sp*r.uniform(.85,1.15,len(x)))%1.3-.15;im=Image.new('L',(W*2,H*2));dr=ImageDraw.Draw(im)
        for a,b in zip(x*1.3-.15,y):L=ln*length*H*2;X=(a+ang*(b-.5)*.5)*W*2;Y=b*H*2;dr.line((X,Y,X-ang*L,Y-L),fill=255,width=1+(l>1)*1+(l>0))
        o+=gaussian_filter(np.asarray(im.resize((W,H),Image.BILINEAR),np.float32)/255,.5+l*.5)*br
    return img+o[...,None]*np.array([.85,.95,1.05])*col
def finish(rgb,path,f=0,expo=0.,sat=1.1,warm=0.,bloom=.10,grain=.012,vig=.22,size=(720,1280),con=1.):
    b=np.clip(rgb,0,30);H,W,_=b.shape;br=np.clip(b-1.1,0,8)
    if bloom:b=b+bloom*sum(gaussian_filter(br,(s_*H/960,s_*H/960,0)) for s_ in(6,22,60))
    yy,xx=np.mgrid[0:H,0:W];r2=((xx/W-.5)**2*.8+(yy/H-.5)**2);b=b*(1-vig*np.clip(r2*2.4,0,1)**1.3)[...,None]*2**expo*np.array([1+warm,1.,1-warm]);a=agx(b)
    g=a.mean(-1,keepdims=True);a=np.clip(g+(a-g)*sat,0,1);a=np.clip((a-.5)*con+.5,0,1);im=Image.fromarray((a*255+.5).astype(np.uint8)).resize(size,Image.LANCZOS)
    from PIL import ImageFilter
    im=im.filter(ImageFilter.UnsharpMask(1.6,60,2));a=np.asarray(im,np.float32)/255;n=np.random.default_rng(f).normal(0,grain,a.shape[:2]);a=a+gaussian_filter(n,.6)[...,None]*1.6*(1-a.mean(-1,keepdims=True)*.6);Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(path)
def sundir(el,rot):e,a=math.radians(el),math.radians(rot);return np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)])
def args():return sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
def loop(frame,post,NF,cam):
    """frame(f) moves the scene; post(rgb,z,cam,R,focal,f)->(rgb, finish kwargs)"""
    out,f0,f1,st,pct,spp=args();os.makedirs(out,exist_ok=True)
    for f in range(f0,min(f1,NF),st):
        p=f"{out}/f{f:04d}.png"
        if os.path.exists(p):continue
        t=time.time();frame(f);bpy.context.view_layer.update();a=time.time();rgb,z=raw(f"{out}/_{os.getpid()}.exr");b=time.time();H,W=z.shape;fl=cam.data.lens/36*H;r,k=post(rgb,z,np.array(cam.location),np.array(cam.rotation_euler.to_matrix()),fl,f);finish(r,p+".tmp.png",f,**k);os.replace(p+".tmp.png",p)
        print("FRAME",f,"prep %.1f render %.1f post %.1f"%(a-t,b-a,time.time()-b),flush=True)
_mi=common.Mat.__init__
def _init(k,*a,**kw):
    _mi(k,*a,**kw)
    for v in vars(k).values():
        if isinstance(v,bpy.types.Material):v.cycles.emission_sampling='NONE'      # glow is seen, not sampled as a light: far faster
common.Mat.__init__=_init
