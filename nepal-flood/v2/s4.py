"""Shot 4: inside the storm one raindrop falls, the whole Himalaya upside down inside it; we tip over and see the land below through it."""
from macro import *
from terrain import _perlin
out,f0,f1,st,pct,spp=args();s=setup(pct,max(spp,16));s.cycles.transmission_bounces=8;s.cycles.max_bounces=10;s.cycles.glossy_bounces=4;NF=90;pano_world(16,.62,0.,.42,.5)
G=glass();D=ball("drop",G,1.,160);V0=np.array([v.co[:] for v in D.data.vertices]);sl=bpy.data.lights.new("s",'SUN');sl.energy=2.5;sl.angle=.02;sl.color=(1,.86,.66);so=bpy.data.objects.new("s",sl);bpy.context.collection.objects.link(so);so.rotation_euler=(math.radians(55),0,math.radians(-70))
r=np.random.default_rng(5);n=60;U=r.random((n,6));SM=[ball("d%d"%i,G,1.,24) for i in range(n)]
# the real land far below: the satellite picture the next shot opens on
R=Real();q=R.C[::3,::3];g=q.mean(-1,keepdims=True);q=np.clip(g+(q-g)*1.25,0,1);im=bpy.data.images.new("sat",q.shape[1],q.shape[0],float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.concatenate([q[::-1],np.ones_like(g)],-1).astype(np.float32).ravel());im.pack();u=230./50000;cx_,cy_=-14300.,-8600.
bpy.ops.mesh.primitive_plane_add(size=1);pl=bpy.context.object;pl.scale=(R.w*R.res*u,R.h*R.res*u,1);pl.location=((R.x0+R.w*R.res/2-cx_)*u,(R.y1-R.h*R.res/2-cy_)*u,-62);m=Mat("Land");tx=m.N('ShaderNodeTexImage',{0:m.N('ShaderNodeTexCoord').outputs['UV']},image=im,interpolation='Cubic').outputs[0];pl.data.materials.append(m.done(m.N('ShaderNodeEmission',{0:tx,1:1.15}).outputs[0],None));R=None
cam=camera((0,-8,0),(0,0,0),50,1000);cam.data.clip_start=.01;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.35;cam.data.dof.focus_object=D
def frame(f):
    t=f/30;d=V0;m2=np.sqrt(1/math.pi)*0+1;w1,w2=.05*math.sin(t*21)*math.exp(-t*.3)+.012,.03*math.sin(t*33+1);z=d[:,2:];P2=1.5*z*z-.5;P3=2.5*z**3-1.5*z;R_=1+(-.09+w1)*P2+(.035+w2)*P3-.03*np.clip(-z-.55,0,1);setco(D,d*R_);D.location=(0,0,0)
    for o,u in zip(SM,U):
        zz=((u[2]*1.0-t*(.30+.5*u[3]))%1)*30-15;rr=.05+.16*u[4]**2;o.location=((u[0]-.5)*16,(u[1]-.5)*14+(3 if abs(u[0]-.5)<.12 else 0),zz);o.scale=(rr,rr,rr*2.6)
    e=ss((f-34)/40);th=lerp(math.radians(4),math.radians(86),e);zoom_=ss((f-60)/30);ds=lerp(8.4-1.6*ss(f/40),1.9,zoom_**1.4);y=-ds*math.cos(th);zc=ds*math.sin(th);a=.20*math.sin(f/50);look(cam,(-y*math.sin(a),y*math.cos(a),zc),(0,0,0),.05*math.sin(f/20));cam.data.lens=lerp(46,40,e);cam.data.dof.aperture_fstop=lerp(.35,1.6,ss((f-55)/25))
def post(rgb,z,c,Rm,fl,f):return rainfx(rgb,f,.5*(1-ss((f-40)/20)),.03,.45),dict(expo=.45,sat=1.12,con=1.08,bloom=.2)
loop(frame,post,NF,cam)
