"""Australia as a raised satellite relief: Skylab's fire trail comes in from the Indian Ocean (south-west) and ends at Balladonia, 31.8 S 124.4 E.
   python ausmap.py <outdir> <scale%> [frames]      borders: Natural Earth (public domain); land colour: NASA Blue Marble"""
import bpy,sys,os,math,json,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from mathutils import Vector
OUT,SC=sys.argv[1],int(sys.argv[2]); os.makedirs(OUT+"/tex",exist_ok=True); HERE=os.path.dirname(os.path.abspath(__file__)); D="/home/user/data/"; N=60
K=.9/8; X=lambda lo,la:((lo-134)*K,(la+27)/8); LO0,LO1,LA0,LA1=110.,157.,-46.,-8.; TW,TH=2400,round(2400*(LA1-LA0)/((LO1-LO0)*.9))
e=Image.open(D+"earth_color_4096x2048.jpg").convert("RGB"); q=4096/360; im=e.crop((round((LO0+180)*q),round((90-LA1)*q),round((LO1+180)*q),round((90-LA0)*q))).resize((TW,TH),Image.BICUBIC).filter(ImageFilter.UnsharpMask(9,130,0))
tp=Image.open(D+"earth-topology.png").convert("L"); q=2048/360; h=np.asarray(tp.crop((round((LO0+180)*q),round((90-LA1)*q),round((LO1+180)*q),round((90-LA0)*q))).resize((TW,TH),Image.BICUBIC).filter(ImageFilter.GaussianBlur(4)),np.float32); gy,gx=np.gradient(h); g=np.random.default_rng(3); fn=sum(np.asarray(Image.fromarray(g.integers(0,255,(TH//z,TW//z),dtype=np.uint8)).resize((TW,TH),Image.BICUBIC),np.float32)/255-.5 for z in(4,12,40))
a=np.asarray(im,np.float32)*np.array([1.10,1.0,.92])*(1+np.clip((gx+gy)*.16,-.3,.3)+.10*fn)[...,None]; im=Image.fromarray(np.clip(a*1.06,0,255).astype(np.uint8))
f=ImageFont.truetype(HERE+"/../edit/public/Mukta-SemiBold.ttf",250,layout_engine=ImageFont.Layout.RAQM); px=lambda lo,la:((lo-LO0)/(LO1-LO0)*TW,(LA1-la)/(LA1-LA0)*TH); sh=Image.new("RGBA",(TW,TH),(0,0,0,0)); ImageDraw.Draw(sh).text(px(134.2,-24.6),"ऑस्ट्रेलिया",font=f,fill=(0,0,0,170),anchor="mm"); im=im.convert("RGBA"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); ImageDraw.Draw(im).text(px(134.2,-24.6),"ऑस्ट्रेलिया",font=f,fill="white",anchor="mm"); im.convert("RGB").save(OUT+"/tex/land.png")
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine="CYCLES"; s.render.film_transparent=True; s.view_settings.view_transform="Standard"; link=s.collection.objects.link
def mat(n,c,r=.5,em=0.,ec=None):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Emission Color"].default_value=(*(ec or c),1); b.inputs["Emission Strength"].default_value=em; b.inputs["Specular IOR Level"].default_value=.25; return M,b
L,b=mat("land",(1,1,1),.75); n=L.node_tree.nodes; k=L.node_tree.links.new; tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); x0,y0=X(LO0,LA0); x1,y1=X(LO1,LA1); mp.vector_type="TEXTURE"; mp.inputs["Location"].default_value=(x0,y0,0); mp.inputs["Scale"].default_value=(x1-x0,y1-y0,1); ti=n.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(OUT+"/tex/land.png"); ge=n.new("ShaderNodeNewGeometry"); sp=n.new("ShaderNodeSeparateXYZ"); mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; k(tc.outputs["Object"],mp.inputs[0]); k(mp.outputs[0],ti.inputs[0]); k(ge.outputs["Normal"],sp.inputs[0]); k(sp.outputs[2],mx.inputs[0]); mx.inputs[6].default_value=(.20,.075,.03,1); k(ti.outputs[0],mx.inputs[7]); k(mx.outputs[2],b.inputs["Base Color"])
def curve(nm,P,m,bev=0,ext=0,fill=False,cyc=False):
    c=bpy.data.curves.new(nm,"CURVE"); c.dimensions="2D" if fill else "3D"; c.fill_mode="BOTH" if fill else "FULL"; c.bevel_depth=bev; c.extrude=ext; c.bevel_resolution=2
    for p in P: q=c.splines.new("POLY"); q.points.add(len(p)-1); q.points.foreach_set("co",[v for t in p for v in(*(t if len(t)==3 else(*t,0)),1)]); q.use_cyclic_u=cyc
    c.materials.append(m); o=bpy.data.objects.new(nm,c); link(o); return o
au=next(f for f in json.load(open(D+"geo/c.json"))["features"] if f["properties"]["ADMIN"]=="Australia")["geometry"]["coordinates"]; P=[[X(*p) for p in r[0][:-1]] for r in au if len(r[0])>20 and all(LO0<p[0]<LO1 and LA0<p[1]<LA1 for p in r[0])]
curve("aus",P,L,.012,.13,True,True); W=mat("line",(1,1,1),.6,.35)[0]; W2=mat("coast",(1,.93,.80),.6,.25)[0]; curve("coast",[[(x,y,.142) for x,y in p] for p in P],W2,.009,cyc=True)
st=[f["geometry"] for f in json.load(open(D+"geo/s.json"))["features"] if f["properties"].get("ADM0_NAME")=="Australia"]; curve("states",[[(*X(*p[:2]),.143) for p in l] for q in st for l in(q["coordinates"] if q["type"]=="MultiLineString" else [q["coordinates"]])],W,.006)
# the fall
E_=X(124.4,-31.8); S_=X(103,-46.5); u=np.linspace(0,1,80); PT=np.stack([S_[0]+(E_[0]-S_[0])*u,S_[1]+(E_[1]-S_[1])*u,.17+1.75*(1-u**2.2)],-1); fire=mat("fire",(.05,.01,0),.5,1.15,(1,.20,.02))[0]; tr=curve("trail",[PT.tolist()],fire,.020); tr.data.bevel_factor_mapping_end="SPLINE"
def ball(nm,r,m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=32,ring_count=16); o=bpy.context.object; o.name=nm; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
hot=mat("hot",(1,.7,.35),.5,3.,(1,.50,.16))[0]; head=ball("head",.055,hot); red=mat("red",(.75,.015,.015),.3,.35)[0]
gl=bpy.data.lights.new("gl","POINT"); gl.color=(1,.42,.12); gl.shadow_soft_size=.08; go=bpy.data.objects.new("gl",gl); link(go)
r_=np.random.default_rng(5); SC_=[ball(f"d{i}",.018+.016*r_.random(),hot) for i in range(16)]; dd=(np.array(E_)-np.array(S_)); dd/=np.linalg.norm(dd); al=r_.uniform(-.25,1.0,16); ac=r_.normal(0,.055,16); DP=[(E_[0]+dd[0]*a-dd[1]*c,E_[1]+dd[1]*a+dd[0]*c,.15) for a,c in zip(al,ac)]
RG=[]
for i in range(2): bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.035,major_segments=72,minor_segments=8,location=(*E_,.16)); o=bpy.context.object; o.data.materials.append(fire); RG.append(o)
pin=ball("pin",.11,red); bpy.ops.mesh.primitive_cone_add(radius1=.100,radius2=.004,depth=.36,vertices=40); pc=bpy.context.object; bpy.ops.object.shade_smooth(); pc.data.materials.append(red); pc.rotation_euler=(math.pi,0,0); dot=ball("dot",.045,mat("w",(1,1,1),.4,.4)[0])
def light(loc,en,sz,c):
    l=bpy.data.lights.new("a","AREA"); l.energy=en; l.size=sz; l.color=c; o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler(); link(o)
light((-6,4,6),900,1.6,(1,.95,.88)); light((6,-5,5),170,5,(.75,.85,1)); w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.82,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.42
C=bpy.data.cameras.new("c"); C.sensor_fit="HORIZONTAL"; C.angle=math.radians(26); co=bpy.data.objects.new("c",C); link(co); s.camera=co; s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1080,960,SC; s.cycles.use_denoising=True; s.cycles.samples=40; s.cycles.max_bounces=4; s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"; s.render.threads_mode="FIXED"; s.render.threads=int(os.environ.get("TH",3)); TI=.95
for f in(map(int,sys.argv[3].split(",")) if len(sys.argv)>3 else range(N)):
    q=f"{OUT}/{f:04d}.png"
    if os.path.exists(q): continue
    t=f/24; v=min(1,max(0,(t-.18)/(TI-.18))); v=v**1.35; ya=math.radians(-13+9*t); pi=math.radians(50+3*t); d=12.6-.35*t; c=Vector((-.35,-.20,.1)); co.location=c+Vector((d*math.sin(ya)*math.cos(pi),-d*math.cos(ya)*math.cos(pi),d*math.sin(pi))); co.rotation_euler=(c-co.location).to_track_quat("-Z","Y").to_euler()
    tr.data.bevel_factor_end=max(.001,v); tr.data.bevel_factor_start=max(0,v-.75) if t<TI else min(.97,.25+(t-TI)*.55); i=min(79,int(v*79)); head.location=PT[i]; head.hide_render=v<=0 or t>TI+.08; tr.hide_render=v<=0 or t>TI+1.2; go.location=PT[i]+np.array([0,0,.18]); gl.energy=(26 if t<TI else 26+190*math.exp(-(t-TI)*7)-14)*(v>0)
    for j,o in enumerate(RG): z=(t-TI-.16*j)/.75; o.hide_render=not 0<z<1; o.scale=(max(.01,.95*(1-(1-min(1,max(0,z)))**3)),)*2+(max(.02,.5*(1-z)),)
    for a,o,p in zip(al,SC_,DP): z=min(1,max(0,(t-TI-.05-.28*max(0,a))/.16)); o.hide_render=bool(z<=0); o.location=p; o.scale=(z,)*3
    z=min(1,max(0,(t-TI-.30)/.26)); z=1-(1-z)**3; b_=.05*math.sin(max(0,t-TI-.56)*22)*math.exp(-max(0,t-TI-.56)*8); h=.13+2.2*(1-z)+abs(b_); pin.location=(*E_,h+.44); pc.location=(*E_,h+.18); dot.location=(E_[0],E_[1]-.075,h+.50)
    for o in(pin,pc,dot): o.hide_render=t<TI+.30
    s.cycles.seed=f; s.render.filepath=q; bpy.ops.render.render(write_still=True); print("AUS",f,flush=True)
