"""spiral wall calendar that flips to a date and circles it. Transparent sprites, one per film frame.
   python calendar3d.py <1979|2024> <outdir> <scale%> [frames]"""
import bpy,sys,os,math,calendar,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from mathutils import Vector
WHO,OUT,SC=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(OUT,exist_ok=True); HERE=os.path.dirname(os.path.abspath(__file__)); TX=OUT+"/tex"; os.makedirs(TX,exist_ok=True)
MON="जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(); DAY="रवि सोम मंगल बुध गुरु शुक्र शनि".split()
F=lambda z:ImageFont.truetype(HERE+"/../edit/public/Mukta-SemiBold.ttf",z,layout_engine=ImageFont.Layout.RAQM); B=lambda z:ImageFont.truetype(HERE+"/../edit/public/InterDisplay-Bold.otf",z)
PW,PH=4.,4.7; TW,TH=1200,1410
# film seconds from the calendar's entry: flips = (start, length); the last page revealed is the date
CFG={"1979":dict(end=3.95,pages=[(12,2026),(10,2021),(5,2016),(8,2011),(3,2006),(11,2001),(6,1996),(9,1991),(2,1987),(4,1983),(7,1979)],day=11,mark=2.10,old=1.),
     "2024":dict(end=2.75,pages=[(1,2024),(2,2024),(3,2024)],day=8,mark=.85,old=0.)}[WHO]
P=CFG["pages"]; NF=len(P)-1; FL=[(.22+1.18*(i/(NF-1))**.9,.42) for i in range(NF)] if WHO=="1979" else [(.02,.42),(.20,.46)]
def cellxy(m,y,d): w0=(calendar.weekday(y,m,1)+1)%7; k=w0+d-1; return 105+165*(k%7),650+127*(k//7)
def page(m,y,old):
    im=Image.new("RGB",(TW,TH),(250,247,240)); d=ImageDraw.Draw(im); d.rectangle((0,0,TW,470),fill=(186,24,28)); d.text((TW/2,205),str(y),font=B(330),fill="white",anchor="mm"); d.text((TW/2,408),MON[m-1],font=F(132),fill=(255,232,214),anchor="mm")
    for i,n in enumerate(DAY): d.text((105+165*i,540),n,font=F(56),fill=(186,24,28) if i==0 else (95,92,88),anchor="mm")
    d.line((40,583,TW-40,583),fill=(205,198,186),width=3)
    for k in range(1,calendar.monthrange(y,m)[1]+1): x,yy=cellxy(m,y,k); d.text((x,yy),str(k),font=B(78),fill=(186,24,28) if x<120 else (38,36,34),anchor="mm")
    g=np.random.default_rng(y+m); a=np.asarray(im,np.float32); n=np.asarray(Image.fromarray((g.random((TH//60,TW//60))*255).astype(np.uint8)).resize((TW,TH),Image.BICUBIC),np.float32)/255-.5; a=a*(1+.05*n[...,None])+g.normal(0,1.6,(TH,TW,1))
    if old:
        X,Y=np.meshgrid(np.linspace(-1,1,TW),np.linspace(-1,1,TH)); e=np.clip((np.maximum(abs(X),abs(Y))-.72+.25*n)/.28,0,1); a*=1-old*(1-np.array([1,.955,.83])*(1-.16*e[...,None]*np.array([.4,.8,1.3])))
    q=f"{TX}/{y}_{m}.png"; Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(q); return q
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine="CYCLES"; s.render.film_transparent=True; s.view_settings.view_transform="Standard"
link=s.collection.objects.link
def mat(n,c,r,m=0.,img=None):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=m; b.inputs["Specular IOR Level"].default_value=.3
    if img: t=M.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(img); N=M.node_tree.nodes; g=N.new("ShaderNodeNewGeometry"); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; M.node_tree.links.new(g.outputs["Backfacing"],x.inputs[0]); M.node_tree.links.new(t.outputs[0],x.inputs[6]); x.inputs[7].default_value=(.80,.76,.66,1); M.node_tree.links.new(x.outputs[2],b.inputs["Base Color"])
    return M
NS,NX=60,6; ss=np.linspace(0,PH,NS); xs=np.linspace(-PW/2,PW/2,NX); idx=np.arange(NS*NX).reshape(NS,NX); FC=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)
def sheet(nm,m):
    me=bpy.data.meshes.new(nm); me.from_pydata(np.zeros((NS*NX,3)).tolist(),[],FC.tolist()); uv=me.uv_layers.new(); vi=FC.ravel(); uv.data.foreach_set("uv",np.stack([(vi%NX)/(NX-1),1-(vi//NX)/(NS-1)],-1).astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth",[True]*len(FC)); me.materials.append(m); o=bpy.data.objects.new(nm,me); link(o); return o
def pose(o,u,k):
    """u 0..1 : the sheet lifts from its lower edge, sweeps over the rings and drops behind the board"""
    q=np.clip(u*1.55-.55*(1-ss/PH),0,1); q=q*q*(3-2*q); th=q*2*math.pi*.985; st=np.gradient(ss); y=-np.cumsum(np.sin(th)*st); z=-np.cumsum(np.cos(th)*st); z-=z[0]; y-=y[0]; e=u*u*(3-2*u); y=y-.02-.012*(len(P)-k)+e*.50+.05*np.sin(ss/PH*3.1)*(-1 if u<.01 else 0)*.4; z=z-.13+.26*math.sin(math.pi*min(1,u))
    V=np.stack([np.tile(xs,NS),np.repeat(y,NX),np.repeat(z,NX)],-1).astype(np.float32); o.data.vertices.foreach_set("co",V.ravel()); o.data.update()
SH=[sheet(f"p{i}",mat(f"p{i}",(1,1,1),.72,0,page(m,y,CFG["old"]*min(1,max(0,(2022-y)/38))))) for i,(m,y) in enumerate(P)]
def box(n,x,y,z,sx,sy,sz,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,scale=True); b=o.modifiers.new("b","BEVEL"); b.width=.03; b.segments=3; o.data.materials.append(m); return o
box("board",0,.13,-PH/2-.05,PW+.24,.10,PH+.42,mat("board",(.16,.10,.07),.55)); box("block",0,.055,-PH/2-.14,PW-.02,.05,PH-.03,mat("block",(.80,.77,.70),.8))
W=mat("wire",(.75,.75,.77),.22,1.)
for i in range(23):
    x=-PW/2+.18+i*(PW-.36)/22
    for dx in(-.022,.022): bpy.ops.mesh.primitive_torus_add(major_radius=.185,minor_radius=.013,major_segments=28,minor_segments=8,location=(x+dx,.06,-.06),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(W)
# marker ring round the day
cx,cy=cellxy(*P[-1],CFG["day"]); cx=(cx/TW-.5)*PW; cz=-cy/TH*PH-.13; T_=np.linspace(0,1.12,90); an=math.radians(115)-T_*2*math.pi; rad=1+.05*np.sin(T_*7)+.07*T_; RX=np.stack([cx+.325*rad*np.cos(an),cz+.265*rad*np.sin(an)],-1); tg=np.gradient(RX,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; nn=np.stack([-tg[:,1],tg[:,0]],-1); wd=.034*(1+.25*np.sin(T_*9))[:,None]
rm=mat("ink",(.80,.012,.02),.5); q_=rm.node_tree.nodes["Principled BSDF"]; q_.inputs["Emission Color"].default_value=(.80,.012,.02,1); q_.inputs["Emission Strength"].default_value=.45; rm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=0; ring=bpy.data.objects.new("ring",bpy.data.meshes.new("ring")); ring.data.materials.append(rm); link(ring)
def mark(p):
    n=int(p*89); me=ring.data; me.clear_geometry()
    if n<1: return
    a,b=RX[:n+1]+nn[:n+1]*wd[:n+1],RX[:n+1]-nn[:n+1]*wd[:n+1]; V=[(x,-.075-.0006*i,z) for i,(x,z) in enumerate(a)]+[(x,-.075-.0006*i,z) for i,(x,z) in enumerate(b)]; me.from_pydata(V,[],[(i,i+1,n+2+i,n+1+i) for i in range(n)]); me.update()
def light(loc,e,sz,c):
    L=bpy.data.lights.new("a","AREA"); L.energy=e; L.size=sz; L.color=c; o=bpy.data.objects.new("a",L); o.location=loc; o.rotation_euler=(Vector((0,0,-2.3))-Vector(loc)).to_track_quat("-Z","Y").to_euler(); link(o)
light((-6,-8,5),900,2.2,(1,.96,.90)); light((7,-7,-1),260,5,(.80,.88,1)); light((0,5,7),500,3,(1,1,1)); wd_=bpy.data.worlds.new("w"); s.world=wd_; wd_.use_nodes=True; wd_.node_tree.nodes["Background"].inputs[0].default_value=(.75,.8,.9,1); wd_.node_tree.nodes["Background"].inputs[1].default_value=.35
C=bpy.data.cameras.new("c"); C.sensor_fit="VERTICAL"; C.angle=math.radians(24); co=bpy.data.objects.new("c",C); link(co); s.camera=co
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=960,1620,SC; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"; s.render.threads_mode="FIXED"; s.render.threads=int(os.environ.get("TH",3))
D=.5*10.8/math.tan(math.radians(12)); n=round(CFG["end"]*24); todo=map(int,sys.argv[4].split(",")) if len(sys.argv)>4 else range(n)
for f in todo:
    q=f"{OUT}/{f:04d}.png"
    if os.path.exists(q): continue
    mv=any(a-.03<f/24<a+l+.03 for a,l in FL); K=6 if mv else 1; acc=0
    for j in range(K):
        t=(f+(j/K-.42 if mv else 0)*.75)/24; ya=.30*math.exp(-t*1.1)*math.cos(t*2.2)-.10; pi=.05+.03*math.sin(t*1.3); d=D*(1-.018*t)
        co.location=(d*math.sin(ya)*math.cos(pi),-d*math.cos(ya)*math.cos(pi),-.55+d*math.sin(pi)); co.rotation_euler=(Vector((0,0,-.55))-co.location).to_track_quat("-Z","Y").to_euler()
        for k,o in enumerate(SH):
            u=min(1,max(0,(t-FL[k][0])/FL[k][1])) if k<NF else 0; pose(o,u,k); o.hide_render=u>=1 or (k>0 and t<FL[k-1][0]-.02 and k-1<NF)
        p=min(1,max(0,(t-CFG["mark"])/.34)); mark(p*p*(3-2*p)); s.cycles.samples=8 if mv else 40; s.cycles.seed=f*3+j; s.render.filepath=TX+"/_t.png"; bpy.ops.render.render(write_still=True); a=np.asarray(Image.open(TX+"/_t.png"),np.float32)/255; acc=acc+np.dstack([a[...,:3]*a[...,3:],a[...,3]])/K
    al=acc[...,3:]; Image.fromarray((np.clip(np.dstack([acc[...,:3]/np.maximum(al,1e-4),al]),0,1)*255+.5).astype(np.uint8)).save(q); print("CAL",WHO,f,flush=True)
