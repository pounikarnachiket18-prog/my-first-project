"""usage: shot.py PH OUT 'A:60,B:20' W H SAMPLES   (or A:0-119 for ranges)"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *; import truck,world; import numpy as np
from mathutils import noise as N
ph,out,spec,W,Hh,SPP=sys.argv[1:7]; FPS=24; V=7.6; LANE=1.65
X=np.arange(world.XA,world.XB,.05); Sx=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(world.yc(X))))])
xs=lambda s:float(np.interp(s,Sx,X)); sx=lambda x:float(np.interp(x,X,Sx))
n1=lambda t,s:N.noise(Vector((t,s*7.3,1.7)))
SHOT={ # duration s, rear-axle start x
 'A':(5.0,41),'B':(3.5,70),'C':(3.75,128),'D':(5.25,176),
 'E':(4.5,84),'F':(4.0,214),'G':(4.0,98)}
def pose(k,t):
    s=sx(SHOT[k][1])+V*t; a,b=xs(s),xs(s+truck.AX); pa,pb=world.P(a,LANE,.02),world.P(b,LANE,.02); return s,pa,pb
def cam(k,t):
    u=t/SHOT[k][0]; e=u*u*(3-2*u); s,pa,pb=pose(k,t); f=(pb-pa).normalized(); l=Vector((-f.y,f.x,0)).normalized(); up=Vector((0,0,1))
    if k=='A': p=world.P(84.5,-4.9,1.75+1.5*e); q=pa.lerp(pb,.6)+up*(2.3-.35*e); return p,world.P(58,-3,2.4).lerp(q,.35+.5*e),44
    if k=='B': p=pb-l*(3.7-.35*e)+f*(3.3-2.3*e)+up*(.72+.05*n1(t*1.5,1)); return p,pb-f*(.7+.5*e)+up*1.45,25
    if k=='C': p=pa-f*(7.6+1.6*e)-l*(2.7-.8*e)+up*(2.15+.6*e+.03*n1(t*1.3,2)); return p,pa+f*1.5+up*1.75-l*.1,34
    if k=='D': p=world.P(170,-4.9,2.9+3.4*e); return p,(pa.lerp(pb,.5)+up*3.2).lerp(world.P(240,-30,4),.30+.3*e),27
    if k=='E': p=world.P(152,-36,17+4*e); return p,world.P(96,-16,0).lerp(pa.lerp(pb,.5)+up*1.5,.45+.3*e),36
    if k=='G': p=pb+f*(6.6-1.5*e)-l*(1.5-1.0*e)+up*(1.55+.35*e+.03*n1(t*1.3,4)); return p,pb-f*.6+up*(1.85+.15*e),40
    if k=='F': p=pa+f*2.93-l*.10+up*(2.17+.008*n1(t*3,5)); return p,pa+f*12-l*(.1+.5*e)+up*.75,31
KEEP=[world.P(84.5,-4.9,0),world.P(170,-4.9,0)]
SUNAZ=dict(A=202,B=222,C=288,D=333,E=205,F=338,G=205)
Hr=int(Hh)/int(W); K0=spec.split(':')[0]; cs=[]
for i in range(0,int(SHOT[K0][0]*FPS),8):
    p,q,lens=cam(K0,i/FPS); cs.append((np.array(p),np.array((q-p).to_track_quat('-Z','Y').to_matrix()),lens/36,np.array(pose(K0,i/FPS)[1])))
CP=np.array([c[0] for c in cs]); CM=np.array([c[1] for c in cs]); CF=cs[0][2]; CT=np.array([c[3] for c in cs])
def vis(loc,R):
    '''is a plant at loc (radius R) ever in view, or close enough to the truck to shade or reflect?'''
    l=np.array(loc[:]); v=np.einsum('ij,ijk->ik',l-CP,CM); z=-v[:,2]
    return bool(((z>-R)&(np.abs(v[:,0])<z*.5/CF*1.1+R*1.6+.5)&(np.abs(v[:,1])<z*.5/CF*Hr*1.06+R*1.6+.5)).any() or (((l-CT)**2).sum(1)<16**2).any())
world.VIS=vis
t0=time.time(); T=truck.build(); WM=world.build(ph,KEEP); sc=bpy.context.scene; print('built',time.time()-t0,len(bpy.data.objects))
# ---- light: low golden sun over the valley, behind the truck
az,el=math.radians(212),math.radians(13); hd=bpy.data.images.load(ph+'/hdri/belfast_sunset_puresky.hdr'); w,h=hd.size; px=np.array(hd.pixels[:]).reshape(h,w,4)[...,:3].sum(2); iy,ix=np.unravel_index(px.argmax(),px.shape); phi=(0.5-ix/w)*math.tau
wd=bpy.data.worlds.new('w'); sc.world=wd; nt=wd.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=hd; m=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'],m.inputs[0]); nt.links.new(m.outputs[0],e.inputs[0]); mu=nt.nodes.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[2].default_value=(1.12,.97,.80,1); nt.links.new(e.outputs[0],mu.inputs[1]); bg=nt.nodes['Background']; nt.links.new(mu.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
sl=bpy.data.lights.new('sun','SUN'); sl.energy=5; sl.color=(1,.60,.30); sl.angle=.03; so=bpy.data.objects.new('sun',sl); sc.collection.objects.link(so); 
for s in(-1,1):
    L=bpy.data.lights.new('hl','SPOT'); L.energy=520; L.color=(1,.66,.32); L.spot_size=1.1; L.spot_blend=.8; L.shadow_soft_size=.1; o=bpy.data.objects.new('hl',L); sc.collection.objects.link(o); o.parent=T['body']; o.location=(5.40,s*.735,1.13); o.rotation_euler=(0,math.radians(-84),0)
co=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(co); sc.camera=co; co.data.sensor_width=36; co.data.sensor_fit='HORIZONTAL'; co.data.clip_end=8000; co.data.dof.use_dof=True
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=int(SPP); c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=10; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
r.resolution_x,r.resolution_y=int(W),int(Hh); r.fps=FPS; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.45; r.threads_mode='AUTO'
vl=sc.view_layers[0]; vl.use_pass_position=True; vl.use_pass_z=True; vl.pass_alpha_threshold=.25; r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'
def key(o,f,loc=None,rot=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=f)
def animate(k):
    az=math.radians(SUNAZ[k]); so.rotation_euler=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler(); m.inputs['Rotation'].default_value[2]=phi-az
    objs=[co,T['root'],T['body'],T['steer'],*T['wheels'],*T['tassels'],*T['garlands']]
    for o in objs: o.animation_data_clear()
    base=animate.__dict__.setdefault('b',{o.name:o.rotation_euler.copy() for o in objs}); nf=int(round(SHOT[k][0]*FPS)); mp=WM['fall'].node_tree; mn=mp.nodes[WM['fall']['map']]; mp.animation_data_clear()
    for i in range(-1,nf+1):
        t=i/FPS; f=i+1; s,pa,pb=pose(k,t); d=pb-pa; yaw=math.atan2(d.y,d.x); key(T['root'],f,pa,(0,-math.atan2(d.z,math.hypot(d.x,d.y)),yaw))
        b=lambda q,sp=1.:n1(s*.33*sp,q)+.45*n1(s*.9*sp,q+3)
        key(T['body'],f,(0,0,.022*b(1)),(math.radians(1.0)*b(2),math.radians(.55)*b(3),0))
        a2=xs(s+truck.AX+.6)-xs(s+truck.AX); c1,c2=xs(s+3),xs(s+truck.AX+3); st=math.atan(world.dyc(c2))-math.atan(world.dyc(c1))
        for j,wh in enumerate(T['wheels']): key(wh,f,None,(0,s/truck.WR,st*1.3 if j<2 else 0))
        key(T['steer'],f,None,(0,base[T['steer'].name][1],st*9))
        for j,g in enumerate(T['tassels']+T['garlands']):
            z=j>=len(T['tassels']); amp=.05 if z else .20; key(g,f,None,(amp*(math.sin(t*6.1+j*.8)*.6+n1(t*2.3,j+9)),amp*(.5*math.sin(t*7.3+j*1.7)+n1(t*2,j+30))+(0 if z else .16),0))
        for w in T['wipers']: key(w,f,None,(*w['base'],truck.wipe(t)))
        p,q,lens=cam(k,t); rot=(q-p).to_track_quat('-Z','Y').to_euler('XYZ',co.rotation_euler) if i>-1 else (q-p).to_track_quat('-Z','Y').to_euler(); key(co,f,p,rot); co.data.lens=lens
        mn.inputs['Location'].default_value[1]=-t*3.0; mn.inputs['Location'].keyframe_insert('default_value',frame=f)
    co.data.dof.use_dof=k in 'BG'; co.data.dof.focus_distance=4.3 if k=='B' else 5.6; co.data.dof.aperture_fstop=1.8 if k=='B' else 2.8
os.makedirs(out,exist_ok=True)
CAMS={}
for k in SHOT:
    for i in range(int(round(SHOT[k][0]*FPS))):
        p,q,lens=cam(k,i/FPS); Rm=np.array((q-p).to_track_quat('-Z','Y').to_matrix()); CAMS[f'{k}_{i:04d}']=np.concatenate([np.array(p),Rm.ravel(),[lens/36,math.radians(SUNAZ[k])]])
CAMS['falls']=np.array([[*world.P(x,4.5,.2),w,h] for x,w,h in world.FALLS])
np.savez(out+f'/cams.{os.getpid()}.npz',**CAMS); os.replace(out+f'/cams.{os.getpid()}.npz',out+'/cams.npz')
assert ',' not in spec,'culling is per shot: one shot per run'
for part in spec.split(','):
    k,fr=part.split(':'); a,b,st=(lambda q:(int(q[0]),int(q[-1]),1))(fr.split('-')); animate(k)
    for f in range(a,b+1):
        fp=f'{out}/{k}_{f:04d}.exr'
        if os.path.exists(fp): continue
        open(fp,'w').close(); t1=time.time(); sc.frame_set(f+1); truck.drops(T,f/FPS,k in 'BFG'); r.filepath=out+f'/tmp_{k}_{f:04d}.exr'; 
        bpy.ops.render.render(write_still=True)
        if k=='F':   # clean positions of the scenery behind the windscreen, for the mist
            gl=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in('glass','drop')]; main=r.filepath
            for o in gl: o.hide_render=True
            c.samples=1; c.use_denoising=False; r.use_motion_blur=False; r.filepath=out+f'/tmp_pos_{f:04d}.exr'; bpy.ops.render.render(write_still=True); os.replace(r.filepath,out+f'/pos_{f:04d}.exr')
            for o in gl: o.hide_render=False
            c.samples=int(SPP); c.use_denoising=True; r.use_motion_blur=True; r.filepath=main
        os.replace(r.filepath,fp); print('FRAME',k,f,round(time.time()-t1,1),flush=True)
