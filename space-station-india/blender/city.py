"""Real Indian cities from open data: Overture/OSM footprints + roads + water, Sentinel-2 ground colour & vegetation, SRTM-class terrain.
Heights: surveyed height, else floors x 3.2 m, else a per-city estimate (documented in docs)."""
import sys,os,gzip; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from space import *
import cv2, pyarrow.parquet as pq, shapely.wkb as WKB, shapely
from shapely.geometry import box as sbox, Point, Polygon
SAT=dict(mumbai=(72.70,18.85,72.95,19.15),ahmedabad=(72.45,22.95,72.70,23.18),pune=(73.65,18.42,73.95,18.68),nagpur=(78.95,21.03,79.22,21.27),delhi=(77.10,28.50,77.35,28.72))
WALL=dict( # regional facade palettes (linear)
 mumbai=[(.50,.46,.38),(.58,.54,.46),(.42,.40,.37),(.55,.45,.33),(.62,.60,.55),(.40,.44,.46),(.55,.40,.32)],
 ahmedabad=[(.56,.44,.31),(.62,.52,.40),(.48,.33,.23),(.66,.60,.50),(.52,.40,.30),(.60,.56,.50)],
 pune=[(.62,.58,.50),(.60,.46,.34),(.66,.64,.60),(.50,.32,.24),(.56,.52,.46),(.64,.55,.42)],
 nagpur=[(.60,.50,.34),(.62,.58,.48),(.42,.52,.50),(.62,.42,.36),(.66,.62,.54),(.50,.55,.40),(.60,.55,.30)],
 delhi=[(.62,.57,.48),(.50,.30,.21),(.66,.62,.54),(.56,.48,.38),(.45,.27,.20)])
RW=dict(motorway=13,trunk=12,primary=13,secondary=10.5,tertiary=8,residential=5.5,unclassified=5.5,living_street=4.5,service=3.6,pedestrian=4)

def est_h(city,a,rng):
    r=rng.random()
    if city=="mumbai": f=rng.integers(1,4) if a<90 else rng.integers(3,8) if r<.955 else rng.integers(12,30)
    elif city=="ahmedabad": f=rng.integers(1,4) if a<160 else rng.integers(3,6) if r<.75 else rng.integers(8,14)
    elif city=="pune": f=rng.integers(1,4) if a<200 else rng.integers(4,8) if r<.5 else rng.integers(10,20)
    elif city=="nagpur": f=rng.integers(1,4) if a<250 else rng.integers(2,6) if r<.88 else rng.integers(7,12)
    else: f=rng.integers(1,3) if a<500 else rng.integers(2,5)
    return f*3.2+.9

class City:
    def __init__(s,city,lat,lon,half,tex=6144,focus=(0,0),seed=1,skip=None,near=900,relief=False,hfun=None,deck=None,notree=None):
        s.c=city; s.lat,s.lon,s.H=lat,lon,half; s.kx=111320*math.cos(math.radians(lat)); s.ky=110650.; s.rng=np.random.default_rng(seed); s.TX=tex; s.focus=focus; s.near=near; s.skip=skip or (lambda n,g:False)
        s.ext=sbox(-half,-half,half,half); s.relief=relief; s.hfun=hfun; s.deck=deck; s.notree=notree; s.load_terrain(); s.load_vec(); s.ground(); s.buildings(); s.trees(); s.traffic()
    def xy(s,lon,lat): return ((np.asarray(lon)-s.lon)*s.kx,(np.asarray(lat)-s.lat)*s.ky)
    def geom(s,b): return shapely.transform(WKB.loads(b),lambda p:np.stack(s.xy(p[:,0],p[:,1]),1))
    def rd(s,ty): 
        dx,dy=s.H/s.kx,s.H/s.ky; t=pq.read_table(f"{D}{s.c}_{ty}.parquet").to_pylist()
        return [r for r in t if r["bbox"]["xmax"]>s.lon-dx and r["bbox"]["xmin"]<s.lon+dx and r["bbox"]["ymax"]>s.lat-dy and r["bbox"]["ymin"]<s.lat+dy]
    def load_terrain(s):
        s.dem=None
        if not s.relief: return
        d=np.frombuffer(gzip.open(f"{D}N{int(s.lat):02d}E{int(s.lon):03d}.hgt.gz").read(),">i2").reshape(3601,3601).astype(np.float32); d=cv2.GaussianBlur(d,(0,0),1.6)
        s.dem=d; s.z0=0; s.z0=float(s.z(0,0))
    def z(s,x,y):
        if s.dem is None: return np.zeros_like(np.asarray(x,float))
        u=((np.asarray(x,float)/s.kx+s.lon)%1)*3600; v=(1-((np.asarray(y,float)/s.ky+s.lat)%1))*3600
        from scipy.ndimage import map_coordinates as mc; return mc(s.dem,[np.atleast_1d(v).ravel(),np.atleast_1d(u).ravel()],order=1).reshape(np.shape(u))-s.z0
    def load_vec(s):
        s.B=[(s.geom(r["geometry"]),r) for r in s.rd("building")]; s.R=[(s.geom(r["geometry"]),r) for r in s.rd("segment")]
        s.W=[(s.geom(r["geometry"]),r) for r in s.rd("water")]; s.L=[(s.geom(r["geometry"]),r) for r in s.rd("land_use")]
    def px(s,p): p=np.asarray(p)[:,:2]; return np.round(np.stack([(p[:,0]+s.H)/(2*s.H)*s.TX,(s.H-p[:,1])/(2*s.H)*s.TX],1)*16).astype(np.int32)
    def fill(s,img,g,v):
        for q in getattr(g,"geoms",[g]):
            if q.geom_type=="Polygon": cv2.fillPoly(img,[s.px(q.exterior.coords)]+[s.px(i.coords) for i in q.interiors],v,cv2.LINE_AA,4)
    def ground(s):
        N=s.TX; x0,y0,x1,y1=SAT[s.c]; a=np.load(f"{D}{s.c}_sat.npy").astype(np.float32); h,w=a.shape[1:]
        dx,dy=s.H/s.kx,s.H/s.ky; u=(np.linspace(s.lon-dx,s.lon+dx,N)-x0)/(x1-x0)*w-.5; v=(y1-np.linspace(s.lat+dy,s.lat-dy,N))/(y1-y0)*h-.5
        U,V=np.meshgrid(u.astype(np.float32),v.astype(np.float32)); C=[cv2.remap(q,U,V,cv2.INTER_CUBIC) for q in a]
        rgb=np.clip(np.stack(C[:3],-1)/5200,0,1); nd=(C[3]-C[0])/(C[3]+C[0]+1); s.nd=nd
        m=rgb.mean(2,keepdims=True); rgb=np.clip(m+(rgb-m)*1.5,0,1)*np.array([1.02,1.,.92],np.float32)
        nz=cv2.resize(s.rng.random((N//3,N//3)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*.6+cv2.resize(s.rng.random((N//14,N//14)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*.4
        rgb*=(.72+.56*nz)[...,None]
        wat=np.zeros((N,N),np.uint8)
        for g,r in s.W:
            if r["subtype"]!="physical" or 1: s.fill(wat,g,255)
        # sea / wide rivers from infrared too
        irw=((C[3]<700)&(C[1]>C[3])|(a_nod:=(C[3]<5))).astype(np.uint8)*255; irw=cv2.morphologyEx(irw,cv2.MORPH_OPEN,np.ones((61,61),np.uint8)); wat=np.maximum(wat,irw); s.wat=wat
        grass=np.zeros((N,N),np.uint8)
        for g,r in s.L:
            if r["class"] in("park","garden","grass","pitch","golf_course","recreation_ground","cemetery"): s.fill(grass,g,255)
        gm=(grass/255.*.65)[...,None]*(wat==0)[...,None]; gn=np.array([.075,.115,.035],np.float32)*(.6+.8*nz)[...,None]; rgb=rgb*(1-gm)+gn*gm
        road=np.zeros((N,N),np.uint8); line=np.zeros((N,N),np.uint8); pave=np.zeros((N,N),np.uint8); k=N/(2*s.H); order=sorted(s.R,key=lambda q:RW.get(q[1]["class"],0)); s.roads=[]
        for g,r in order:
            c=r["class"]
            if c not in RW or r["subtype"]!="road": continue
            if any("tunnel" in str(f) for f in(r["road_flags"] or [])): continue
            for q in getattr(g,"geoms",[g]):
                if q.geom_type!="LineString" or q.length<2: continue
                P=[s.px(q.coords)]; wd=RW[c]
                if wd>7 and "Sea Link" not in str(r["names"]): cv2.polylines(pave,P,False,255,max(1,round((wd+5)*k)),cv2.LINE_AA,4)
                s.roads.append((q,c,wd,r)); br="Sea Link" in ((r["names"] or {}).get("primary") or "") or "Atal" in ((r["names"] or {}).get("primary") or "")
                if not br: cv2.polylines(road,P,False,255,max(1,round(wd*k)),cv2.LINE_AA,4)
        for q,c,wd,r in s.roads:
            if wd<8 or "Sea Link" in str(r["names"]): continue
            n=int(q.length//9)
            for i in range(n):
                a0,b0=q.interpolate(i*9),q.interpolate(i*9+3.5); cv2.polylines(line,[s.px([(a0.x,a0.y),(b0.x,b0.y)])],False,255,1,cv2.LINE_AA,4)
            for sd in(-1,1):
                try: e=q.offset_curve(sd*(wd/2-.5))
                except Exception: continue
                for ee in getattr(e,"geoms",[e]):
                    if len(ee.coords)>1: cv2.polylines(line,[s.px(ee.coords)],False,150,1,cv2.LINE_AA,4)
        s.road=road; f=lambda x:(x/255.)[...,None].astype(np.float32); asp=(.075+.05*nz)[...,None]*np.array([1,.98,.94],np.float32); pv=(.27+.12*nz)[...,None]*np.array([1,.94,.85],np.float32)
        isl=wat>127
        for lay,cc in((pave,pv),(road,asp),(line*.8,np.full_like(rgb,.55))): rgb=rgb*(1-f(lay))+cc*f(lay)
        sea=np.array(dict(mumbai=(.040,.050,.040),ahmedabad=(.045,.062,.048)).get(s.c,(.035,.05,.042)),np.float32); onw=cv2.GaussianBlur((isl&(road<60)).astype(np.float32),(0,0),1.6); onw=np.clip((onw-.5)*2.2+.5,0,1); s.wmask=(onw*255).astype(np.uint8); onw=onw[...,None]; rgb=rgb*(1-onw)+sea*(.9+.2*nz)[...,None]*onw
        s.med=tuple(float(q) for q in np.median(rgb.reshape(-1,3)[::997],0)); fn=f"{D}gnd_{s.c}_{int(s.lat*1000)}"; g8=np.clip(rgb,0,1); g8=np.where(g8<=.0031308,g8*12.92,1.055*g8**(1/2.4)-.055); cv2.imwrite(fn+".png",(g8[...,::-1]*255).astype(np.uint8),[16,1]); cv2.imwrite(fn+"_w.png",s.wmask,[16,1])
        del rgb,g8,C,U,V,a,m,nz,gm,gn,asp,pv,f; import gc; gc.collect()
        g=220 if s.relief else 2; xs=np.linspace(-s.H,s.H,g); X,Y=np.meshgrid(xs,xs); Z=s.z(X,Y); vv=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(g*g).reshape(g,g); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        me=bpy.data.meshes.new("ground"); me.from_pydata(vv.tolist(),[],F.tolist()); m=mat("ground",rough=.92); n=NT(m); b=n.n["Principled BSDF"]; pos=n.add("ShaderNodeNewGeometry").outputs["Position"]
        uv=n.add("ShaderNodeMapping",inp={"Vector":pos,"Location":(.5,.5,0),"Scale":(1/(2*s.H),1/(2*s.H),0)}).outputs[0]; t=n.img(fn+".png",uv).outputs[0]; wm=n.img(fn+"_w.png",uv,"Non-Color").outputs[0]
        g1=n.add("ShaderNodeTexNoise",inp={"Vector":pos,"Scale":.22,"Detail":14,"Roughness":.80}).outputs[0]; g1=n.m("ADD",.35,n.m("MULTIPLY",g1,1.25)); g1=n.m("ADD",n.m("MULTIPLY",g1,n.m("SUBTRACT",1,wm)),n.m("MULTIPLY",wm,1.)); gv=n.add("ShaderNodeCombineXYZ",inp={0:g1,1:g1,2:g1}).outputs[0]; t=n.mix(1.,t,gv,"MULTIPLY"); land=n.m("SUBTRACT",1,wm); N_=lambda sc,d,r=.65:n.add("ShaderNodeTexNoise",inp={"Vector":pos,"Scale":sc,"Detail":d,"Roughness":r}).outputs[0]
        sat=n.add("ShaderNodeSeparateColor",mode="HSV",inp={0:t}); green=n.m("MULTIPLY",n.m("SUBTRACT",sat.outputs[1],.18),3.2,clamp=True); pt_=n.m("MULTIPLY",n.m("SUBTRACT",N_(.09,9,.72),.47),5.,clamp=True); t=n.mix(n.m("MULTIPLY",n.m("MULTIPLY",pt_,land),.42),t,n.mix(green,(.21,.165,.105),(.060,.092,.026))); tf=n.m("ADD",.55,n.m("MULTIPLY",N_(1.7,8,.75),.9)); tf=n.mix(land,(1,1,1),n.add("ShaderNodeCombineXYZ",inp={0:tf,1:tf,2:tf}).outputs[0]); t=n.mix(1.,t,tf,"MULTIPLY"); t=n.mix(n.m("MULTIPLY",land,n.m("SUBTRACT",1,green)),t,n.mix(1.,t,(.86,.70,.53),"MULTIPLY")); n.l(t,b.inputs["Base Color"]); n.l(n.m("SUBTRACT",.93,n.m("MULTIPLY",wm,.84)),b.inputs["Roughness"])
        w1=n.add("ShaderNodeTexNoise",inp={"Vector":pos,"Scale":.045,"Detail":7,"Roughness":.62,"Distortion":.4}).outputs[0]; bp=n.add("ShaderNodeBump",inp={"Strength":n.m("MULTIPLY",wm,.55),"Distance":2.2,"Height":w1}); n.l(bp.outputs[0],b.inputs["Normal"]); me.materials.append(m); link(bpy.data.objects.new("ground",me))
        # far apron so the horizon never shows an edge
        am=mat("apron",s.med,.95); ap=bpy.data.meshes.new("apron"); q=160000; ap.from_pydata([(-q,-q,-14),(q,-q,-14),(q,q,-14),(-q,q,-14)],[],[(0,1,2,3)]); ap.materials.append(am); s.apron=link(bpy.data.objects.new("apron",ap))
    def facade(s):
        m=mat("facade",rough=.8); n=NT(m); b=n.n["Principled BSDF"]; uv=n.add("ShaderNodeUVMap",uv_map="UV").outputs[0]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:uv}); u,v=sp.outputs[0],sp.outputs[1]
        col=n.add("ShaderNodeAttribute",attribute_name="col").outputs["Color"]; sd=n.add("ShaderNodeAttribute",attribute_name="seed").outputs["Fac"]; pos=n.add("ShaderNodeNewGeometry").outputs["Position"]
        bay=n.m("ADD",2.6,n.m("MULTIPLY",sd,1.4)); cu=n.m("DIVIDE",u,bay); cv=n.m("DIVIDE",v,3.2); fu,fv=n.m("FRACT",cu),n.m("FRACT",cv)
        rng=lambda x,a,b_: n.m("MULTIPLY",n.m("GREATER_THAN",x,a),n.m("LESS_THAN",x,b_))
        wide=n.m("GREATER_THAN",sd,.72); lo=n.m("SUBTRACT",.26,n.m("MULTIPLY",wide,.18)); hi=n.m("ADD",.74,n.m("MULTIPLY",wide,.18))
        win=n.m("MULTIPLY",n.m("MULTIPLY",n.m("GREATER_THAN",fu,lo),n.m("LESS_THAN",fu,hi)),rng(fv,.30,.78)); roof=n.add("ShaderNodeAttribute",attribute_name="roof").outputs["Fac"]; win=n.m("MULTIPLY",win,n.m("SUBTRACT",1,roof))
        cell=n.add("ShaderNodeCombineXYZ",inp={0:n.m("FLOOR",cu),1:n.m("FLOOR",cv),2:n.m("MULTIPLY",sd,97)}).outputs[0]; rn=n.add("ShaderNodeTexWhiteNoise",inp={"Vector":cell}).outputs[0]
        balc=n.m("MULTIPLY",n.m("LESS_THAN",n.m("FRACT",n.m("MULTIPLY",cu,.5)),.42),n.m("MULTIPLY",rng(fv,.02,.27),n.m("GREATER_THAN",sd,.35)))
        slab=n.m("LESS_THAN",fv,.05); st=n.add("ShaderNodeTexNoise",inp={"Vector":n.add("ShaderNodeVectorMath",operation="MULTIPLY",inp={0:pos,1:(.55,.55,.05)}).outputs[0],"Scale":1.,"Detail":6}).outputs[0]; grime=n.m("MULTIPLY",n.m("SUBTRACT",st,.40),dict(mumbai=2.6,ahmedabad=1.5,delhi=1.5).get(s.c,1.6),clamp=True)
        c=n.mix(n.m("MULTIPLY",grime,.78),col,(.13,.115,.095)); c=n.mix(n.m("MULTIPLY",slab,.5),c,(.62,.60,.56)); c=n.mix(n.m("MULTIPLY",balc,.55),c,(.68,.66,.62))
        rf=n.mix(n.add("ShaderNodeTexNoise",inp={"Vector":pos,"Scale":.35,"Detail":7}).outputs[0],(.10,.09,.078),(.33,.30,.26)); c=n.mix(roof,c,rf)
        gl=n.mix(rn,(.012,.017,.022),(.09,.10,.10)); gl=n.mix(n.m("GREATER_THAN",rn,.84),gl,(.42,.38,.30)); c=n.mix(win,c,gl); n.l(c,b.inputs["Base Color"]); n.l(n.m("SUBTRACT",.86,n.m("MULTIPLY",win,.70)),b.inputs["Roughness"])
        lit=n.m("MULTIPLY",win,n.m("GREATER_THAN",n.m("FRACT",n.m("MULTIPLY",rn,7.3)),.60)); s.lit=n.add("ShaderNodeValue"); s.lit.outputs[0].default_value=0; b.inputs["Emission Color"].default_value=(1,.62,.28,1); n.l(n.m("MULTIPLY",lit,s.lit.outputs[0]),b.inputs["Emission Strength"])
        dep=n.m("ADD",n.m("MULTIPLY",win,-1),n.m("MULTIPLY",n.m("ADD",balc,slab),.8)); n.l(n.add("ShaderNodeBump",inp={"Strength":.7,"Distance":.35,"Height":dep}).outputs[0],b.inputs["Normal"])
        return m
    def buildings(s):
        V=[];F=[];UV=[];col=[];seed=[];roof=[];nv=0; pal=np.array(WALL[s.c]); rng=s.rng; tanks=[]; s.hts=[]
        def prism(P,z0,h,c,sd,par=.9):
            nonlocal nv
            n=len(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[P,P[:1]],axis=0).T))]
            V.extend([(x,y,z0-3) for x,y in P]); V.extend([(x,y,z0+h) for x,y in P]); V.extend([(x,y,z0+h-par) for x,y in P])
            for i in range(n):
                j=(i+1)%n; F.append((nv+i,nv+j,nv+n+j,nv+n+i)); UV.extend([(d[i],-3),(d[i+1],-3),(d[i+1],h),(d[i],h)]); col.append(c);seed.append(sd);roof.append(0)
            F.append(tuple(range(nv+2*n,nv+3*n))); UV.extend([(x,y) for x,y in P]); col.append(c);seed.append(sd);roof.append(1); nv+=3*n
        for g,r in s.B:
            nm=(r["names"] or {}).get("primary") or ""
            for q in getattr(g,"geoms",[g]):
                if q.geom_type!="Polygon" or q.area<14: continue
                c0=q.centroid
                if abs(c0.x)>s.H or abs(c0.y)>s.H or s.skip(nm,q): continue
                q=q.simplify(.4)
                if not q.is_valid or q.geom_type!="Polygon": continue
                P=np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1,:2]
                if len(P)<3: continue
                h=r["height"] or ((r["num_floors"] or 0)*3.2+.9 if r["num_floors"] else est_h(s.c,q.area,rng)); h=s.hfun(c0,h,r) if s.hfun else h; h=min(float(h),260); z0=float(s.z(c0.x,c0.y)); sd=rng.random(); c=pal[rng.integers(len(pal))]*rng.uniform(.50,.98); s.hts.append((c0.x,c0.y,h,q.area)); prism(P,z0,h,c,sd)
                if math.hypot(c0.x-s.focus[0],c0.y-s.focus[1])<s.near and q.area>45:
                    e=(P[1]-P[0]); L=np.hypot(*e); e=e/max(L,.1); nn=np.array([-e[1],e[0]]); p=np.array(q.representative_point().coords[0]); w=min(2.2,math.sqrt(q.area)*.2)
                    prism(np.array([p-e*w-nn*w,p+e*w-nn*w,p+e*w+nn*w,p-e*w+nn*w]),z0+h-.9,3.4,c*.95,.1,.2)   # stair head-room
                    for _ in range(rng.integers(1,4)):
                        t=p+e*rng.uniform(-1,1)*w*2.2+nn*rng.uniform(-1,1)*w*2.2
                        if q.contains(Point(*t)): tanks.append((t[0],t[1],z0+h-.9,rng.uniform(0,6),rng.uniform(.8,1.25)))
        me=bpy.data.meshes.new("buildings"); me.from_pydata(V,[],F); me.uv_layers.new(name="UV").data.foreach_set("uv",np.array(UV,np.float32).ravel()); C=np.c_[np.array(col),np.ones(len(col))].astype(np.float32)
        me.attributes.new("col","FLOAT_COLOR","FACE").data.foreach_set("color",C.ravel()); me.attributes.new("seed","FLOAT","FACE").data.foreach_set("value",np.array(seed,np.float32)); me.attributes.new("roof","FLOAT","FACE").data.foreach_set("value",np.array(roof,np.float32)); me.materials.append(s.facade()); link(bpy.data.objects.new("buildings",me)); print("BUILDINGS",len(s.hts),"faces",len(F))
        blk=mat("tank",(.012,.012,.013),.4); tk=lathe("tank",[(.01,0),(.62,0),(.64,.35),(.62,.7),(.64,1.05),(.5,1.25),(.2,1.36),(.2,1.45),(.01,1.45)],14,blk,None); s.scatter("tanks",tk,tanks)
    @staticmethod
    def quads(pts):
        p=np.array(pts,np.float64); k=p[:,4]/2; c,sn=np.cos(p[:,3]),np.sin(p[:,3]); X=np.stack([c,sn,0*c],1)*k[:,None]; Y=np.stack([-sn,c,0*c],1)*k[:,None]; o=p[:,:3]; return np.stack([o-X-Y,o+X-Y,o+X+Y,o-X+Y],1).reshape(-1,3)
    def scatter(s,name,ob,pts):
        """instances: (x,y,z,yaw,scale)"""
        if not pts: ob.hide_render=True; return
        v=s.quads(pts); f=np.arange(len(v)).reshape(-1,4)
        me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); par=link(bpy.data.objects.new(name,me)); par.instance_type="FACES"; par.use_instance_faces_scale=True; par.show_instancer_for_render=False; ob.parent=par; ob.location=(0,0,0); return par
    def tree_mesh(s,k,leaf,trunk,H=8):
        rng=np.random.default_rng(k); bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=6,radius1=.28,radius2=.14,depth=H*.5,matrix=Matrix.Translation((0,0,H*.25)))
        nt=len(bm.faces)
        for i in range(11):
            a=rng.uniform(0,6.28); r=rng.uniform(.4,H*.30); c=Vector((r*math.cos(a),r*math.sin(a),H*rng.uniform(.5,.9))); R=rng.uniform(.13,.22)*H; res=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=R,matrix=Matrix.Translation(c))
            for v in res["verts"]: v.co=c+(v.co-c)*.80+(v.co-c).normalized()*R*rng.uniform(-.25,.15)
            for _ in range(420):     # leaf sprays on the crown surface
                d=Vector(rng.normal(size=3)).normalized(); p=c+d*R*rng.uniform(.78,1.16); t=Vector(rng.normal(size=3)).normalized(); u=(d*.5+Vector(rng.normal(size=3))*.8).cross(t).normalized()*rng.uniform(.10,.2)*H/8; w=t*rng.uniform(.14,.30)*H/8
                bm.faces.new([bm.verts.new(p+q) for q in(-u-w,u-w*.4,u*.6+w,-u*.7+w*.6)])
        bm.faces.ensure_lookup_table()
        me=bpy.data.meshes.new("tree"); 
        for i,f in enumerate(bm.faces): f.material_index=0 if i<nt else 1
        bm.to_mesh(me); bm.free(); me.materials.append(trunk); me.materials.append(leaf); return link(bpy.data.objects.new("tree%d"%k,me))
    def trees(s,maxn=34000):
        lf=mat("leaf",(.05,.085,.022),.75); n=NT(lf); b=n.n["Principled BSDF"]; oi=n.add("ShaderNodeObjectInfo").outputs["Random"]; nz=n.add("ShaderNodeTexNoise",inp={"Vector":n.add("ShaderNodeTexCoord").outputs["Object"],"Scale":2.2,"Detail":4}).outputs[0]
        c=n.mix(oi,(.030,.060,.014),(.095,.115,.034)); n.l(n.mix(nz,(.014,.026,.008),c),b.inputs["Base Color"]); n.l(n.add("ShaderNodeBump",inp={"Strength":1.,"Distance":.4,"Height":nz}).outputs[0],b.inputs["Normal"]); tr=mat("bark",(.09,.065,.045),.9)
        N=s.TX; k=N/(2*s.H); bl=np.zeros((N,N),np.uint8)
        for g,r in s.B: s.fill(bl,g,255)
        cnt=int(min(maxn,(2*s.H)**2/55)*3); x=s.rng.uniform(-s.H,s.H,cnt); y=s.rng.uniform(-s.H,s.H,cnt); i=((s.H-y)*k).astype(int).clip(0,N-1); j=((x+s.H)*k).astype(int).clip(0,N-1); s.bl=bl
        ok=(s.rng.random(cnt)<np.clip((s.nd[i,j]-dict(mumbai=.22,nagpur=.24).get(s.c,.20))/.28,0,1))&(bl[i,j]<40)&(s.road[i,j]<40)&(s.wat[i,j]<40); 
        if s.notree: ok&=~s.notree(x,y)
        x,y=x[ok][:maxn],y[ok][:maxn]; z=s.z(x,y); T=[(x[q],y[q],z[q],s.rng.uniform(0,6.28),s.rng.uniform(.55,1.35)) for q in range(len(x))]; print("TREES",len(T))
        for q in range(3): s.scatter(f"trees{q}",s.tree_mesh(q+1,lf,tr),T[q::3])
    def traffic(s,gap=19.,rad=2100):
        """Moving traffic: directed lane graph from the real road network. Two-way roads keep LEFT; one-way carriageways follow the mapped direction."""
        rng=s.rng; SP=dict(motorway=19,trunk=16,primary=12,secondary=10,tertiary=8.5,residential=5.5,unclassified=6); MIX=dict(car=.21,car2=.14,car3=.13,auto=.17,bike=.17,bike2=.08,bus=.05,truck=.05); s.types=list(MIX); E=[]
        def oneway(r): return any(a["access_type"]=="denied" and (a["when"] or {}).get("heading")=="backward" and not (a["when"] or {}).get("mode") for a in(r["access_restrictions"] or []))
        for q,c,wd,r in s.roads:
            if c not in SP: continue
            m=q.interpolate(.5,normalized=True)
            if math.hypot(m.x-s.focus[0],m.y-s.focus[1])>rad: continue
            P=np.array(q.coords)[:,:2]; ow=oneway(r); E.append((P,c,wd,ow,r))
            if not ow: E.append((P[::-1],c,wd,ow,r))
        K=lambda p:(round(p[0],0),round(p[1],0)); st={}
        for k,e in enumerate(E): st.setdefault(K(e[0][0]),[]).append(k)
        hd=lambda P,a:math.atan2(*(P[a+1]-P[a])[::-1]); used=set(); s.lanes=[]
        for k in sorted(range(len(E)),key=lambda k:-SP[E[k][1]]):
            if k in used: continue
            ch=[k]; used.add(k)
            while len(ch)<60:
                P=E[ch[-1]][0]; h=hd(P,len(P)-2); o=[(abs((hd(E[n][0],0)-h+math.pi)%(2*math.pi)-math.pi)+(0 if E[n][1]==E[k][1] else .5),n) for n in st.get(K(P[-1]),[]) if n not in used and E[n][3]==E[k][3]]
                o=[x for x in o if x[0]<1.0]
                if not o: break
                n=min(o)[1]; ch.append(n); used.add(n)
            pts=[];
            for n in ch:
                P,c,wd,ow,r=E[n]; L=shapely.LineString(P); m=max(1,int(L.length//8)); Q=np.array([L.interpolate(i/m,normalized=True).coords[0][:2] for i in range(m+1)]); z=[s.deck(r,y)+.02 for y in Q[:,1]] if s.deck and "Sea Link" in str(r["names"]) else s.z(Q[:,0],Q[:,1])+.05; Q=np.c_[Q,z]; pts.append(Q if not pts else Q[1:])
            Q=np.concatenate(pts); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q[:,:2],axis=0).T))]; L=d[-1]
            if L<25: continue
            _,c,wd,ow,_=E[k]; nl=max(1,int(wd/3.4)) if ow else max(1,int(wd/2/3.1)); g=gap*{"residential":3.2,"unclassified":3,"tertiary":1.6}.get(c,1.)
            T=np.gradient(Q[:,:2],axis=0); T/=np.maximum(np.hypot(*T.T),1e-6)[:,None]; N=np.stack([-T[:,1],T[:,0]],1)
            for l in range(nl):
                off=(l-(nl-1)/2)*min(3.4,wd/nl) if ow else (l+.5)*min(3.2,wd/2/nl); n=int(rng.poisson(L/g))
                if n==0: continue
                sl=np.sort(rng.uniform(0,L,n)); keep=np.r_[True,np.diff(sl)>13]; sl=sl[keep]; ty=rng.choice(len(MIX),len(sl),p=list(MIX.values())); ty=np.where(np.isin(ty,(4,5)),0,ty) if any("Sea Link" in str(E[n_][4]["names"]) for n_ in ch) else ty; v=SP[c]*(1.12-.10*l if not ow else .92+.09*(nl-1-l))*rng.uniform(.88,1.08)
                s.lanes.append((d,np.c_[Q[:,:2]+N*off,Q[:,2]],L,sl,ty,v))
        mk=__import__('vehicles').make(s.c); P=s.veh_state(0); 
        for k,n in enumerate(s.types): s.scatter("veh_"+n,mk[n],P[k])
        print("VEHICLES",{n:len(P[k]) for k,n in enumerate(s.types)},"lanes",len(s.lanes))
    def crisp(s,ctr,rad=420):
        """Street-level road detail round a low camera: asphalt ribbons with paint, painted kerbs, lamp posts."""
        U=shapely.unary_union; D=shapely.Point(ctr).buffer(rad); rs=[(q.intersection(D),c,wd) for q,c,wd,r in s.roads if c in RW and c not in("pedestrian",) and q.intersects(D)]; V,F,UV,W=[],[],[],[]
        order=["service","living_street","residential","unclassified","tertiary","secondary","primary","trunk","motorway"]
        def lines(g): return [x for x in (g.geoms if hasattr(g,"geoms") else [g]) if x.geom_type=="LineString" and x.length>1]
        def rib(L,w0,w1,dz,wd,ends=0):
            m=max(1,int(L.length//5)); d=np.linspace(0,L.length,m+1); P=np.array([L.interpolate(x).coords[0][:2] for x in d]); T=np.gradient(P,axis=0); T/=np.maximum(np.hypot(*T.T),1e-6)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); P[0]-=T[0]*.6*(wd>1); P[-1]+=T[-1]*.6*(wd>1); b=len(V); z=s.z(P[:,0],P[:,1])+dz
            for i in range(m+1):
                for w in(w0,w1): V.append((*(P[i]+N[i]*w),z[i])); UV.append((w,d[i])); W.append(wd)
            for i in range(m): F.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2))
        def mesh(n,m):
            me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(m)
            for nm,ar in(("u",[x[0] for x in UV]),("v",[x[1] for x in UV]),("wd",W)): me.attributes.new(nm,"FLOAT","POINT").data.foreach_set("value",np.array(ar,np.float32))
            V.clear(); F.clear(); UV.clear(); W.clear(); return link(bpy.data.objects.new(n,me))
        for k,(q,c,wd) in enumerate(rs):      # tiny height steps: overlapping ends must never be coplanar (renders black)
            for L in lines(q): rib(L,wd/2,-wd/2,.03+.004*(order.index(c) if c in order else 0)+.0037*(k%11)/11,wd)
        m=mat("asphalt",(.05,.05,.052),.82); n=NT(m); b=n.n["Principled BSDF"]; A=lambda k:n.add("ShaderNodeAttribute",attribute_name=k).outputs["Fac"]; u,v,w=A("u"),A("v"),A("wd"); p=n.add("ShaderNodeTexCoord").outputs["Object"]; N=lambda sc,d=8:n.add("ShaderNodeTexNoise",inp={"Vector":p,"Scale":sc,"Detail":d}).outputs[0]; ab=n.m("ABSOLUTE",u)
        col=n.mix(N(.12),(.060,.058,.056),(.105,.10,.094)); col=n.mix(n.m("MULTIPLY",n.m("GREATER_THAN",N(.35,3),.60),.35),col,(.035,.035,.037)); col=n.mix(n.m("MULTIPLY",N(9.,2),.35),col,(.15,.145,.135)); col=n.mix(n.m("MULTIPLY",n.m("GREATER_THAN",ab,n.m("SUBTRACT",n.m("DIVIDE",w,2),.7)),.55),col,(.24,.185,.12))
        big=n.m("GREATER_THAN",w,7.9); lane=n.m("ABSOLUTE",n.m("SUBTRACT",n.m("FRACT",n.m("ADD",n.m("DIVIDE",u,3.4),n.m("FRACT",n.m("DIVIDE",w,6.8)))),0)); ed=n.m("LESS_THAN",n.m("ABSOLUTE",n.m("SUBTRACT",ab,n.m("SUBTRACT",n.m("DIVIDE",w,2),.45))),.075); dash=n.m("MULTIPLY",n.m("LESS_THAN",lane,.042),n.m("LESS_THAN",n.m("FRACT",n.m("DIVIDE",v,9.)),.36)); ins=n.m("LESS_THAN",ab,n.m("SUBTRACT",n.m("DIVIDE",w,2),1.2))
        paint=n.m("MULTIPLY",n.m("MULTIPLY",n.m("MAXIMUM",ed,n.m("MULTIPLY",dash,ins)),big),n.m("ADD",.45,n.m("MULTIPLY",N(2.5),.8)),clamp=True); n.l(n.mix(paint,col,(.62,.61,.57)),b.inputs["Base Color"]); n.l(n.add("ShaderNodeBump",inp={"Strength":.25,"Distance":.01,"Height":N(30.,3)}).outputs[0],b.inputs["Normal"]); mesh("asphalt",m)
        # kerbs: outline of the main-road surface, opened wherever a side road joins
        big_=U([q.buffer(wd/2,cap_style="flat") for q,c,wd in rs if c in("motorway","trunk","primary","secondary")]); oth=U([q.buffer(wd/2+1.5) for q,c,wd in rs if c not in("motorway","trunk","primary","secondary")]); K=big_.boundary.difference(oth).intersection(shapely.Point(ctr).buffer(rad-8)); lamps=[]
        for L in lines(shapely.line_merge(K)):
            if L.length<12: continue
            L=L.simplify(.15); rib(L,.0,.16,.20,1); rib(L,0,0,.20,1); k=len(V)-2*(max(1,int(L.length//5))+1)
            for i in range(k,len(V),2): V[i+1]=(V[i+1][0],V[i+1][1],V[i+1][2]-.2)
            rib(L,.16,.16,.20,1); k=len(V)-2*(max(1,int(L.length//5))+1)
            for i in range(k,len(V),2): V[i+1]=(V[i+1][0],V[i+1][1],V[i+1][2]-.2)
            for x in np.arange(12,L.length-4,34): a,b_=L.interpolate(x),L.interpolate(x+1); lamps.append((a.x,a.y,float(s.z(a.x,a.y)),math.atan2(b_.y-a.y,b_.x-a.x),1.))
        km=mat("kerb",(.5,.4,.05),.8); n=NT(km); b=n.n["Principled BSDF"]; st=n.m("GREATER_THAN",n.m("FRACT",n.m("DIVIDE",n.add("ShaderNodeAttribute",attribute_name="v").outputs["Fac"],2.)),.5); n.l(n.mix(st,(.56,.40,.04),(.03,.03,.03)),b.inputs["Base Color"]); V and mesh("kerbs",km)
        from landmarks import B; q=B(); st=mat("pole",(.42,.43,.44),.45,.6); q.bar((0,.5,0),(0,.5,8.6),.09,st,8,.055)
        for g in(-1,1): q.bar((0,.5,8.4),(0,.5+g*1.7,9.2),.035,st,6); q.box((0,.5+g*2.0,9.2),(.24,.75,.10),mat("lampb",(.12,.12,.13),.4))
        lamps and s.scatter("lamps",q.done("lamp"),lamps); print("CRISP roads",len(rs),"lamps",len(lamps))
    def signal(s,t,ctr,rad=650):
        """Main road has the green: crossing lanes hold at the line and the junction box is kept clear."""
        D=shapely.Point(ctr).buffer(rad); g=[]; 
        for q,c,wd,r in s.roads:
            if c in("motorway","trunk","primary") and q.intersects(D):
                a,b=q.coords[0],q.coords[-1]; d=Vector((b[0]-a[0],b[1]-a[1])); 
                if d.length>1 and abs(d.normalized().dot(Vector((t.x,t.y))))>.92: g.append(q.buffer(wd/2+3.5))
        G=shapely.unary_union(g).intersection(D); shapely.prepare(G); n=0
        for i,(d,Q,L,sl,ty,v) in enumerate(s.lanes):
            pt=shapely.points(Q[:,:2]); m=shapely.contains(G,pt)
            if not m.any(): continue
            T=np.gradient(Q[:,:2],axis=0); T/=np.maximum(np.hypot(*T.T),1e-6)[:,None]
            if (abs(T[m]@np.array((t.x,t.y)))<.8).any(): 
                x=np.stack([np.interp(sl,d,Q[:,k]) for k in(0,1)],1); k=~shapely.contains(G,shapely.points(x)); s.lanes[i]=(d,Q,L,sl[k],ty[k],0.); n+=1
        print("SIGNAL held lanes",n); s.drive(0)
    brake=None
    def veh_state(s,t):
        if s.brake is not None and t>s.brake: t=s.brake+1.15*(1-math.exp(-(t-s.brake)/1.15))      # everyone stands on the brakes
        out=[[] for _ in s.types]
        for d,Q,L,sl,ty,v in s.lanes:
            u=(sl+v*t)%L; f=lambda w:np.stack([np.interp(np.clip(w,0,L),d,Q[:,i]) for i in range(3)],1); a=f(u); b=f(u+3); c=f(u-1); y=np.arctan2(b[:,1]-c[:,1],b[:,0]-c[:,0]); sc=np.clip(np.minimum(u,L-u)/5,.01,1)
            for k in range(len(ty)): out[ty[k]].append((a[k,0],a[k,1],a[k,2],y[k],sc[k]))
        return out
    def drive(s,t):
        for n,p in zip(s.types,s.veh_state(t)):
            o=bpy.data.objects.get("veh_"+n)
            if o and p:
                p=p+[(0,0,-500,0,.01)]*(len(o.data.vertices)//4-len(p)); o.data.vertices.foreach_set("co",s.quads(p).astype(np.float32).ravel()); o.data.update()

HZ=None
def haze_materials():
    """same aerial haze as the compositor version, but inside every surface shader: exact behind smoke, fire and edges"""
    hz,hd,hm=HZ; k=0
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("hz"): continue
        n=NT(m); o=next((x for x in n.n if x.type=="OUTPUT_MATERIAL" and x.is_active_output),None)
        if not o or not o.inputs["Surface"].links: continue
        src=o.inputs["Surface"].links[0].from_socket; z=n.add("ShaderNodeCameraData").outputs["View Distance"]; e=n.m("SUBTRACT",n.m("DIVIDE",z,-hd),n.m("POWER",n.m("DIVIDE",n.m("MINIMUM",z,6e4),6500.),3.)); f=n.m("MULTIPLY",n.m("SUBTRACT",1.,n.m("EXPONENT",e)),hm); f=n.m("MULTIPLY",f,n.add("ShaderNodeLightPath").outputs["Is Camera Ray"]); em=n.add("ShaderNodeEmission",inp={"Color":(*hz,1)}); mx=n.add("ShaderNodeMixShader"); n.l(f,mx.inputs[0]); n.l(src,mx.inputs[1]); n.l(em.outputs[0],mx.inputs[2]); n.l(mx.outputs[0],o.inputs["Surface"]); m["hz"]=1; m.cycles.emission_sampling="NONE"; k+=1
    bpy.context.scene.compositing_node_group=None; print("HAZE",k)
def sky(sun_el,sun_az,haze,haze_d,strength=.11,sun_e=3.6,sun_col=(1,.93,.82),dust=2.,hmax=1.,hfall=9.):
    """Physical sky + matching sun + depth haze in the compositor. sun_az: compass-ish math angle (deg from +X, CCW)."""
    global HZ; HZ=(haze,haze_d,hmax)
    sc=bpy.context.scene; w=sc.world; n=NT(w); bg=n.n.get("Background") or n.add("ShaderNodeBackground"); o=n.n.get("World Output") or n.add("ShaderNodeOutputWorld"); n.l(bg.outputs[0],o.inputs[0]); st=n.add("ShaderNodeTexSky")
    for a,v in(("sky_type","MULTIPLE_SCATTERING"),("sun_disc",False),("sun_elevation",math.radians(sun_el)),("sun_rotation",math.radians(90-sun_az)),("aerosol_density",dust),("altitude",50)):
        try: setattr(st,a,v)
        except Exception as e: print("sky",a,e)
    el=n.add("ShaderNodeSeparateXYZ",inp={0:n.add("ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]; hz=n.m("EXPONENT",n.m("MULTIPLY",n.m("MAXIMUM",el,0),-hfall)); hz=n.m("MULTIPLY",hz,n.add("ShaderNodeLightPath").outputs[0])
    sc_=n.add("ShaderNodeVectorMath",operation="SCALE",inp={0:st.outputs[0]}); sc_.inputs["Scale"].default_value=strength; n.l(n.mix(hz,sc_.outputs[0],haze),bg.inputs[0]); bg.inputs[1].default_value=1
    sc.view_settings.look="AgX - High Contrast"
    a,e=math.radians(sun_az),math.radians(sun_el); S=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); sun_light(S,sun_e,.7,sun_col)
    vl=sc.view_layers[0]; vl.use_pass_z=True; t=bpy.data.node_groups.new("comp","CompositorNodeTree"); sc.compositing_node_group=t; t.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    N=lambda ty: t.nodes.new(ty); rl=N("CompositorNodeRLayers"); go=N("NodeGroupOutput"); L=t.links.new
    def M(op,x,y): 
        q=N("ShaderNodeMath"); q.operation=op
        for i,v in enumerate((x,y)):
            if hasattr(v,"links"): L(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    z=rl.outputs["Depth"]; fac=M("MULTIPLY",M("SUBTRACT",1.0,M("EXPONENT",M("SUBTRACT",M("DIVIDE",z,-haze_d),M("POWER",M("DIVIDE",M("MINIMUM",z,6e4),6500.),3.)),0)),hmax); fac=M("MULTIPLY",fac,M("LESS_THAN",z,2.4e5))
    # soft far edge (no aliased dots on the horizon), and no far haze painted over nearer smoke
    di=N("CompositorNodeDilateErode"); L(M("MULTIPLY",M("GREATER_THAN",z,9000.),M("LESS_THAN",z,2.4e5)),di.inputs[0]); di.inputs["Size"].default_value=2; bl=N("CompositorNodeBlur"); L(di.outputs[0],bl.inputs[0]); bl.inputs["Size"].default_value=(1.5,1.5); fac=M("MAXIMUM",fac,bl.outputs[0])
    vl.cycles.use_pass_volume_direct=True; sc.view_layers.update(); vo=next((o for o in rl.outputs if o.name in("Volume Direct","VolumeDir")),None); print("VOLPASS",vo and vo.name)
    if vo: b2=N("CompositorNodeBlur"); L(vo,b2.inputs[0]); b2.inputs["Size"].default_value=(5,5); bw=N("CompositorNodeRGBToBW"); L(b2.outputs[0],bw.inputs[0]); sm=M("MINIMUM",M("MULTIPLY",bw.outputs[0],60.),1.); fac=M("MULTIPLY",fac,M("SUBTRACT",1.0,sm))
    mx=N("ShaderNodeMix"); mx.data_type="RGBA"; L(fac,mx.inputs[0]); L(rl.outputs["Image"],mx.inputs[6]); mx.inputs[7].default_value=(*haze,1); L(mx.outputs[2],go.inputs[0]); return S
