# exec'd by film.py. The craft that brings the station down (after NASA/SpaceX's published US Deorbit Vehicle: a Dragon with a long engine section, 46 thrusters, extra fold-out arrays) and Point Nemo at sea level
def deorbit_ship():
    R=crew_ship(); sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    for o in list(R.children):
        if o.name.split(".")[0] in("trunk","cells","fin","trunkseam","jki_panel","heatshield"): bpy.data.objects.remove(o)
    M=bpy.data.materials; metal,dark,grey=M["ship_metal"],M["ship_dark"],M["ship_grey"]; RB=2.32; Z0,Z1=-4.16,-11.2
    # --- service section: one displaced skin (flare, tank bay, panel gaps, hatches, fasteners) carrying the hull solar cells
    NA,NZ=1500,900; z=np.linspace(Z0,Z1,NZ); an=np.linspace(0,2*np.pi,NA,endpoint=False); AA,ZZ=np.meshgrid(an,z); r=np.interp(-ZZ,[4.16,4.30,4.95,5.15,10.55,10.75,11.2],[1.90,1.97,2.27,RB,RB,2.40,2.46]); dk=np.zeros_like(r); so=np.zeros_like(r); fo=np.zeros_like(r)
    rr=lambda x,y,w,h,c:np.hypot(np.maximum(np.abs(x)-w+c,0),np.maximum(np.abs(y)-h+c,0))-c; wrap=lambda a:(AA-math.radians(a)+np.pi)%(2*np.pi)-np.pi
    for a in(0,60,120,180,240,300): r=r+.045*(1-sst(np.abs(wrap(a+30)*r),.10,.16))*(ZZ<-5.2)*(ZZ>-10.5)      # external longerons
    seam=np.zeros_like(r)
    for z0 in(-5.17,-6.55,-7.9,-9.25,-10.55): seam=np.maximum(seam,1-sst(np.abs(ZZ-z0),.006,.015)); r=r+.020*(1-sst(np.abs(np.abs(ZZ-z0)-.07),.02,.035))
    for a in range(0,360,20): seam=np.maximum(seam,(1-sst(np.abs(wrap(a+.1)*r),.004,.011))*(ZZ<-5.17)*(ZZ>-10.55))
    for a in range(10,370,40):
        for z0 in(-5.86,-7.22,-8.57,-9.9):
            f=rr(wrap(a)*r,ZZ-z0,.27,.40,.07); seam=np.maximum(seam,1-sst(np.abs(f),.004,.012)); q=(np.abs(f+.045)<.013)*(np.sin(wrap(a)*r*62)**2*np.sin(ZZ*62)**2>.0); r=r+.004*(1-sst(np.abs(f+.045),.006,.014))*(np.maximum(np.sin(wrap(a)*r*50)**2,np.sin(ZZ*50)**2)>.75)
    sol=((wrap(90)>-1.35)&(wrap(90)<1.35)&(ZZ<-5.28)&(ZZ>-10.44)&(seam<.1)); so[sol]=1; r=r+.012*so
    for a in(45,135,225,315):                                  # attitude thruster blisters
        x=wrap(a)*r; b=(1-sst(np.hypot(x/.42,(ZZ+10.02)/.40),.55,1.)); r=r+.20*b; so*=(b<.02)
        for dx,dz in((-.17,.0),(.17,.0),(0,.17),(0,-.17)): q=np.hypot(x-dx,ZZ+10.02-dz)/.075; r=r-.07*(1-sst(q,.6,1.)); dk=np.maximum(dk,1-sst(q,.85,1.))
    fo[(ZZ>-5.12)&(ZZ<-4.22)]=1; r=r-.010*seam; dk=np.maximum(dk,seam*.6)
    P=np.stack([r*np.cos(AA),r*np.sin(AA),ZZ],-1).reshape(-1,3); i=np.arange(NZ*NA).reshape(NZ,NA); j=np.roll(i,-1,1); F=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new("service"); me.from_pydata(P.tolist(),[],F.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(F))
    for nm,q in(("dark",dk),("solar",so),("foil",fo)): me.attributes.new(nm,"FLOAT","POINT").data.foreach_set("value",q.astype(np.float32).ravel())
    m=hull_mat("service_paint",(.80,.80,.78),.44); n=NT(m); b=n.n["Principled BSDF"]; src=b.inputs["Base Color"].links[0].from_socket; rs=b.inputs["Roughness"].links[0].from_socket; bmp=b.inputs["Normal"].links[0].from_node; at=lambda k:n.add("ShaderNodeAttribute",attribute_name=k).outputs["Fac"]; D_,S_,F_=at("dark"),at("solar"),at("foil")
    tc=n.add("ShaderNodeTexCoord").outputs["Object"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:tc}).outputs; u=n.m("MULTIPLY",n.m("ARCTAN2",sp[1],sp[0]),RB*5.2); w=n.m("MULTIPLY",sp[2],3.4); gd=n.m("MAXIMUM",n.m("LESS_THAN",n.m("FRACT",u),.045),n.m("LESS_THAN",n.m("FRACT",w),.030)); wn=n.add("ShaderNodeTexWhiteNoise",noise_dimensions="2D",inp={"Vector":n.add("ShaderNodeCombineXYZ",inp={0:n.m("FLOOR",u),1:n.m("FLOOR",w)}).outputs[0]}).outputs[0]; cell=n.mix(gd,n.mix(wn,(.006,.009,.028),(.014,.020,.055)),(.34,.35,.37))
    vf=n.add("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE",inp={"Vector":tc,"Scale":5.5}).outputs[0]; nf=noise(n,tc,9.,5,.6,0,1.2); n.l(n.mix(F_,n.mix(S_,n.mix(D_,src,(.02,.02,.022)),cell),(.70,.52,.24)),b.inputs["Base Color"]); n.l(n.mix(F_,n.mix(S_,rs,(.16,)*3),(.26,)*3),b.inputs["Roughness"]); n.l(F_,b.inputs["Metallic"])
    b2=n.add("ShaderNodeBump",inp={"Strength":.9,"Distance":.05,"Height":n.m("MULTIPLY",F_,n.m("ADD",n.m("MULTIPLY",vf,1.4),nf)),"Normal":bmp.outputs[0]}); n.l(b2.outputs[0],b.inputs["Normal"]); me.materials.append(m); link(bpy.data.objects.new("service",me),R)
    # --- aft end: foil-covered bulkhead, thrust ring, 30 main thrusters in three rings
    foil=mat("mli",(.62,.60,.58),.28,1.); n=NT(foil); b=n.n["Principled BSDF"]; tc=n.add("ShaderNodeTexCoord").outputs["Object"]; vf=n.add("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE",inp={"Vector":tc,"Scale":4.2}).outputs[0]; n.l(n.add("ShaderNodeBump",inp={"Strength":1.,"Distance":.05,"Height":n.m("ADD",vf,noise(n,tc,8,5,.6,0,1.5))}).outputs[0],b.inputs["Normal"])
    lathe("skirt",[(2.46,Z1),(2.44,Z1-.03),(2.36,Z1-.02),(2.32,Z1+.25)],160,metal,R); lathe("bulkhead",[(2.33,Z1+.25),(1.6,Z1+.20),(.8,Z1+.16),(.01,Z1+.15)],96,foil,R); [lathe("thrustring",[(q-.05,Z1+.20),(q-.05,Z1+.10),(q+.05,Z1+.10),(q+.05,Z1+.20)],96,grey,R) for q in(.72,1.32,1.94)]
    noz=mat("niobium",(.17,.15,.15),.34,1.); n=NT(noz); b=n.n["Principled BSDF"]; zc=n.add("ShaderNodeSeparateXYZ",inp={0:n.add("ShaderNodeTexCoord").outputs["Object"]}).outputs[2]; n.l(n.mix(ss(n,-.12,-.42,zc),(.30,.24,.20),(.10,.105,.14)),b.inputs["Base Color"]); hot=val(n); b.inputs["Emission Color"].default_value=(1,.33,.08,1); n.l(n.m("MULTIPLY",hot.outputs[0],ss(n,-.36,-.05,zc)),b.inputs["Emission Strength"])
    bell=[(.055,.02),(.075,-.02),(.045,-.07),(.085,-.15),(.128,-.26),(.160,-.40),(.166,-.43),(.158,-.43),(.150,-.39),(.115,-.24),(.075,-.14),(.036,-.07),(.01,-.05)]; b0=lathe("bell",bell,48,noz,R); pts=[(q*math.cos(2*math.pi*k/N+o),q*math.sin(2*math.pi*k/N+o)) for q,N,o in((.72,6,.2),(1.32,10,.1),(1.94,14,0)) for k in range(N)]
    # vacuum plumes: a white-hot core at each throat, a wide faint blue bell round them all
    def pm(nm,c0,c1,g,pw):
        m=bpy.data.materials.new(nm); m.use_nodes=True; n=NT(m); n.n.clear(); out=n.add("ShaderNodeOutputMaterial"); u=n.add("ShaderNodeAttribute",attribute_name="u").outputs["Fac"]; th=val(n); fc=n.add("ShaderNodeLayerWeight").outputs["Facing"]; e=n.add("ShaderNodeEmission"); n.l(n.mix(n.m("POWER",u,.5),c0,c1),e.inputs[0]); n.l(n.m("MULTIPLY",n.m("MULTIPLY",th.outputs[0],g),n.m("MULTIPLY",n.m("POWER",n.m("SUBTRACT",1,u),pw),n.m("POWER",n.m("SUBTRACT",1,fc),1.4))),e.inputs[1]); a=n.add("ShaderNodeAddShader"); n.l(e.outputs[0],a.inputs[0]); n.l(n.add("ShaderNodeBsdfTransparent").outputs[0],a.inputs[1]); n.l(a.outputs[0],out.inputs[0]); return m,th
    def cone(nm,L_,r0,r1,m,p):
        S=40; K=28; v=[];U=[];f=[]
        for a_ in range(K+1):
            u=a_/K; q=r0+(r1-r0)*u**.62
            for k in range(S): v.append((q*math.cos(2*math.pi*k/S),q*math.sin(2*math.pi*k/S),-L_*u)); U.append(u)
        f=[(a_*S+k,a_*S+(k+1)%S,(a_+1)*S+(k+1)%S,(a_+1)*S+k) for a_ in range(K) for k in range(S)]; me=bpy.data.meshes.new(nm); me.from_pydata(v,[],f); me.attributes.new("u","FLOAT","POINT").data.foreach_set("value",np.array(U,np.float32)); me.polygons.foreach_set("use_smooth",[True]*len(f)); me.materials.append(m); o=link(bpy.data.objects.new(nm,me),R); o.location=p; o.visible_shadow=False; return o
    mc,t1=pm("pl_core",(1.,.93,.82),(1.,.55,.30),26.,1.8); mw,t2=pm("pl_wide",(.62,.76,1.),(.28,.42,1.),1.15,2.2); c0=None
    for k,(x,y) in enumerate(pts):
        o=b0 if k==0 else link(bpy.data.objects.new("bell",b0.data),R); o.location=(x,y,Z1+.13)
        if k%6!=5: q=cone("core",1.9,.10,.42,mc,(x,y,Z1-.22)) if c0 is None else link(bpy.data.objects.new("core",c0.data),R); q.location=(x,y,Z1-.22); q.visible_shadow=False; c0=c0 or q; w=cone("wide",13.,.18,3.6,mw,(x,y,Z1-.25)) if k in(0,7,11,16,21,27) else None
    fl=[]
    for k in range(3): l=bpy.data.lights.new("burn","POINT"); l.color=(1,.80,.60); l.shadow_soft_size=.8; l.energy=0; o=link(bpy.data.objects.new("burn",l),R); o.location=(1.1*math.cos(k*2.1),1.1*math.sin(k*2.1),Z1-1.3); fl.append(l)
    # --- fold-out solar wings
    pan=mat("wing_cells",(.01,.014,.04),.14,.25); n=NT(pan); b=n.n["Principled BSDF"]; sp=n.add("ShaderNodeSeparateXYZ",inp={0:n.add("ShaderNodeTexCoord").outputs["Object"]}).outputs; u=n.m("MULTIPLY",sp[0],6.); w=n.m("MULTIPLY",sp[2],4.); g=n.m("MAXIMUM",n.m("LESS_THAN",n.m("FRACT",u),.045),n.m("LESS_THAN",n.m("FRACT",w),.03)); wn=n.add("ShaderNodeTexWhiteNoise",noise_dimensions="2D",inp={"Vector":n.add("ShaderNodeCombineXYZ",inp={0:n.m("FLOOR",u),1:n.m("FLOOR",w)}).outputs[0]}).outputs[0]; n.l(n.mix(g,n.mix(wn,(.007,.010,.032),(.018,.026,.070)),(.36,.37,.39)),b.inputs["Base Color"])
    back=hull_mat("wing_back",(.55,.54,.50),.5)
    for s in(-1,1):
        box("yoke",(1.0,.09,.09),(s*2.75,0,-7.9),metal,R,bev=.02); box("yoke",(.09,.09,2.6),(s*3.22,0,-7.9),metal,R,bev=.02)
        for k in range(3):
            x=s*(4.35+k*2.18); box("wing",(2.10,.045,4.0),(x,.0,-7.9),back,R,bev=.01); q=box("wingcell",(2.02,.012,3.92),(x,-.031,-7.9),pan,R); [box("rib",(.05,.10,4.05),(x+d*1.05,0,-7.9),metal,R,bev=.012) for d in(-1,1)]; [box("hinge",(.16,.14,.18),(x-s*1.09,0,-7.9+dz),dark,R,bev=.02) for dz in(-1.4,1.4)]
    # --- handrails, antennas, umbilical, markings
    for a in(200,340):
        A=math.radians(a); ca,sa=math.cos(A),math.sin(A); q=2.40
        for z0 in(-6.0,-8.4): box("rail",(.03,.03,1.5),((q+.06)*ca,(q+.06)*sa,z0),metal,R,bev=.01,rot=(0,0,A)); [box("post",(.12,.03,.03),(q*ca,q*sa,z0+d),metal,R,rot=(0,0,A)) for d in(-.7,0,.7)]
    for a,z0 in((215,-5.6),(325,-5.6)): A=math.radians(a); o=lathe("dish",[(.02,0),(.16,.03),(.27,.10),(.30,.16),(.27,.115),(.02,.03)],40,M["ship_white"],R); o.location=(2.55*math.cos(A),2.55*math.sin(A),z0); o.rotation_euler=(0,math.pi/2,A)
    # one big livery panel: the whole Just KnowIt logo down the side
    lm=mat("jki_big",(.53,.002,.006),.38); n=NT(lm); b=n.n["Principled BSDF"]; L_,H,NX=4.74,2.24,80; LW=4.20; sx,sy=L_/LW,H/(LW*342/791); t=n.img(HERE+"/assets/justknowit-white.png",n.add("ShaderNodeMapping",vector_type="POINT",inp={"Vector":n.add("ShaderNodeUVMap").outputs[0],"Location":(-(sx-1)/2,-(sy-1)/2,0),"Scale":(sx,sy,1)}).outputs[0],ext="CLIP"); n.l(n.mix(t.outputs[1],(.53,.002,.006),(.9,.9,.9)),b.inputs["Base Color"]); v=[];uv=[]
    for i in range(NX+1):
        for k in range(2): y=(i/NX-.5)*H; a=math.radians(262)-y/RB; v.append(((RB+.078)*math.cos(a),(RB+.078)*math.sin(a),-7.85+(k-.5)*L_)); uv.append((k,i/NX))
    f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(NX)]; me=bpy.data.meshes.new("jki2"); me.from_pydata(v,[],f); u=me.uv_layers.new(name="UV")
    for l in me.loops: u.data[l.index].uv=uv[l.vertex_index]
    for p in me.polygons: p.use_smooth=True
    me.materials.append(lm); link(bpy.data.objects.new("jki_panel2",me),R)
    def burn(x): t1.outputs[0].default_value=x; t2.outputs[0].default_value=x; hot.outputs[0].default_value=2.2*x; [setattr(l,"energy",900.*x) for l in fl]
    burn(0.); return R,burn
def nose_x(d): xf,cy,cz=ida(); return Matrix.Translation((xf-.02-d,cy,cz))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(math.radians(0),4,'Z')
def shot_usdv():
    """the craft itself: past the engines, along the hull, the station waiting ahead"""
    space(V((-.62,-.50,.52)),-30.,-128.,20,clouds=.85,rot=0.); xf,cy,cz=ida(); R,burn=deorbit_ship(); R.rotation_mode="QUATERNION"; c=cam((0,0,0),(1,0,0),30)
    def up(t):
        k=t/3.; d=L(46,41,k); R.matrix_world=nose_x(d); x=xf-d; e=E(k*.96+.02); p=V((x+L(-20.5,-15.5,e),L(-7.2,-10.5,e)+cy,cz+L(1.2,5.6,e))); c.location=p+shake(t,.012); aim(c,(x+L(-9.4,-3.5,e),cy+L(.2,1.5,e),cz+L(-.6,-1.2,e)),L(-14,-5,e)); c.data.lens=L(24,27,e)
    return up,[c,R],0.
def shot_deorbit():
    """docked at the forward port: thirty thrusters light and the whole station starts down"""
    space(V((-.55,-.62,.45)),-44.,-128.,20,clouds=.9,rot=0.); xf,cy,cz=ida(); R,burn=deorbit_ship(); R.matrix_world=nose_x(0.); c=cam((0,0,0),(1,0,0),28); A0=V((xf-11.,cy,cz))
    def up(t):
        q=t-.6; on=E((q-.45)/.22); burn(on*(1+.10*math.sin(t*71)+.06*math.sin(t*113))); k=max(-.02,q/3.1); e=E(k); a=math.radians(L(-140,-118,k)); r=L(15,62,e**1.15); c.location=A0+V((L(1,14,e)+r*math.cos(a),r*math.sin(a),L(3.5,25,e)))+shake(t,.05*on*math.exp(-max(0,q-.45)*1.2)); aim(c,A0+V((L(.5,17,e),L(0,2,e),L(-.3,-1.5,e))),L(9,-3,e)); c.data.lens=L(26,30,e)
    return up,[c],0.
def shot_sea():
    """Point Nemo: nothing but swell to every horizon, and the pieces coming down"""
    TH=1.35; I=V((-14,250,0)); f,=frag_only([("mods",F_MOD)],soot=.45,glow=2.4); sc=bpy.context.scene; su=V((-.86,.50,.13)).normalized()
    w=sc.world; n=NT(w); n.n.clear(); out=n.add("ShaderNodeOutputWorld"); bg=n.add("ShaderNodeBackground"); n.l(bg.outputs[0],out.inputs[0]); d=n.add("ShaderNodeTexCoord").outputs["Generated"]; X=n.add("ShaderNodeSeparateXYZ",inp={0:d}).outputs; el=n.m("MAXIMUM",X[2],.0); dt=n.add("ShaderNodeVectorMath",operation="DOT_PRODUCT",inp={0:d,1:tuple(su)}).outputs[1]; g=n.m("POWER",n.m("MAXIMUM",dt,0.),5.); g2=n.m("POWER",n.m("MAXIMUM",dt,0.),60.)
    base=n.mix(ss(n,0.,.42,el),n.mix(g,(.085,.115,.155),(.62,.31,.13)),(.018,.036,.075)); den=n.m("ADD",el,.09); cp=n.add("ShaderNodeCombineXYZ",inp={0:n.m("DIVIDE",X[0],den),1:n.m("DIVIDE",X[1],den),2:0.}).outputs[0]; no=noise(n,cp,.75,9,.60,0,.55); lo=noise(n,cp,.22,3,.5); cl=n.m("MULTIPLY",ss(n,.47,.66,n.m("ADD",n.m("MULTIPLY",no,.7),n.m("MULTIPLY",lo,.32))),ss(n,.0,.07,el)); cc=n.mix(ss(n,.52,.78,no),n.mix(g,(.10,.115,.145),(.85,.40,.17)),n.mix(g,(.026,.032,.045),(.11,.065,.055))); sky_=n.mix(n.m("MULTIPLY",cl,.92),base,cc); sm=n.add("ShaderNodeVectorMath",operation="ADD",inp={0:sky_,1:n.add("ShaderNodeCombineXYZ",inp={0:n.m("MULTIPLY",g2,2.6),1:n.m("MULTIPLY",g2,1.35),2:n.m("MULTIPLY",g2,.50)}).outputs[0]}).outputs[0]; n.l(sm,bg.inputs[0]); bg.inputs[1].default_value=1.
    world_soft(); sun_light(su,6.0,col=(1,.70,.45)); sc.view_settings.exposure=float(os.environ.get("EXP",.25))
    # wind sea near the lens, the same swell carried to the horizon by a coarser tile
    m=mat("sea",(.006,.020,.030),.06); n=NT(m); b=n.n["Principled BSDF"]; b.inputs["IOR"].default_value=1.333; po=n.add("ShaderNodeNewGeometry").outputs["Position"]; fm=n.add("ShaderNodeAttribute",attribute_name="foam").outputs["Fac"]; fz=n.m("MULTIPLY",ss(n,.10,.55,fm),ss(n,.36,.62,noise(n,po,1.3,8,.7,0,.6)),clamp=True); n.l(n.mix(fz,(.006,.020,.030),(.72,.76,.78)),b.inputs["Base Color"]); n.l(n.m("ADD",.06,n.m("MULTIPLY",fz,.6)),b.inputs["Roughness"]); n.l(n.add("ShaderNodeBump",inp={"Strength":.35,"Distance":.05,"Height":n.m("ADD",noise(n,po,3.2,6,.62,0,.3),n.m("MULTIPLY",noise(n,po,.7,4,.6),1.6))}).outputs[0],b.inputs["Normal"]); OC=[]
    for nm,size,rep,res,z0,wave,cut in(("sea_near",180,(3,4),24,0,2.3,None),("sea_far",900,(12,14),11,-1.2,2.0,520)):
        me=bpy.data.meshes.new(nm); me.from_pydata([(0,0,0)],[],[]); o=link(bpy.data.objects.new(nm,me)); q=o.modifiers.new("oc","OCEAN"); q.geometry_mode="GENERATE"; q.spatial_size=size; q.resolution=res; q.viewport_resolution=res; q.repeat_x,q.repeat_y=rep; q.wave_scale=wave; q.choppiness=1.15; q.wind_velocity=17; q.wave_alignment=.45; q.wave_direction=1.1; q.wave_scale_min=.05; q.depth=4000; q.random_seed=7
        if cut is None: q.use_foam=True; q.foam_layer_name="foam"; q.foam_coverage=.10
        o.location=(-size*rep[0]/2,-60 if cut is None else 640,z0); me.materials.append(m); OC.append(q)
    far=bpy.data.meshes.new("deep"); far.from_pydata([(-60000,2000,-3.),(60000,2000,-3.),(60000,90000,-3.),(-60000,90000,-3.)],[],[(0,1,2,3)]); far.materials.append(m); link(bpy.data.objects.new("deep",far))
    fly=Fly(f,I+V((70,170,250)),I+V((0,0,-3)),TH,trail("t",430,5,17,fire=4.,Lf=85),spin=2.0); P=Plume("spray",I,H=165,R=40,S=125,col=(.97,.97,.98),dens=.16,fire=0.,tau=.62,skirt=15,sharp=1.35); ej=Ejecta(I,260,50,.55,"foil",3,1.35); mm=ej.w.par.children[0].data.materials; mm.clear(); mm.append(mat("drop",(.85,.9,.93),.2)); H=[]; r=np.random.default_rng(6)
    for i in range(6): x=(-900,-560,380,760,1150,-1300)[i]; s0=V((x+500,5200,2500+r.uniform(-300,500))); e0=V((x-120,4200,240+r.uniform(0,300))); mt,h,ff=streakmat(f"s{i}",30.,tail=.35); streak(f"s_{i}",[s0.lerp(e0,s)+V((0,0,-60*s*s)) for s in np.linspace(0,1,40)],7,11,mt); H.append((h,i*.22)); mk,h2,f2=streakmat(f"k{i}",0,(.34,.26,.22)); streak(f"k_{i}",[s0.lerp(e0,s)+V((0,0,-60*s*s)) for s in np.linspace(0,1,40)],9,20,mk); f2.outputs[0].default_value=.8; H.append((h2,i*.22+.03))
    c=cam((0,0,0),(0,1,0),24)
    def up(t):
        a=t-TH; fly.update(t); f.hide_render=a>.02; P.update(a); ej.update(a); [setattr(q,"time",4.+t*1.15) for q in OC]; k=t/3.6
        for h,d in H: h.outputs[0].default_value=.10+.98*max(0,(t+.9-d)/3.4)
        c.location=V((L(-3,3,k),L(-14,16,k),L(5.2,7.6,k)+.5*math.sin(t*1.5)))+(shake(t,.35*math.exp(-(a-.9)*2.)) if a>.9 else V((0,0,0))); aim(c,c.location+V((L(-.10,-.05,k),1,L(.10,.22,E(k*1.3)))),L(-3,2,k)+1.2*math.sin(t*1.1))
    return up,[c,f],0.
def shot_push():
    """one continuous push: thirty thrusters drive the whole station down at Point Nemo until the air begins to burn"""
    sun=V((-.62,-.52,.40)); r=space(sun,-48.9,-123.4,20,alt=150,clouds=1.0,rot=float(os.environ.get("CR",.30)),e=4.2); xf,cy,cz=ida(); R,burn=deorbit_ship(); N0=nose_x(0.); r0=r.matrix_world.copy(); r.rotation_mode=R.rotation_mode="QUATERNION"; PI=V((8,0,-5)); HT=[]
    D0=V((1,0,-.10)).normalized()                             # in the station's own frame: the way it is being pushed
    for m in {s.material for o in bpy.data.objects if o.type=="MESH" and o.name not in("globe","india","clouds","atmo") for s in o.material_slots if s.material}:
        n=NT(m); b=next((x for x in n.n if x.type=="BSDF_PRINCIPLED"),None)
        if not b or m.name.startswith(("globe","india","cloud","atmo","niobium")): continue
        h=val(n); dn=n.add("ShaderNodeVectorMath",operation="DOT_PRODUCT",inp={0:n.add("ShaderNodeNewGeometry").outputs["Normal"],1:(.80,0,-.60)}).outputs["Value"]; nz=noise(n,n.add("ShaderNodeNewGeometry").outputs["Position"],.35,5,.6); g=n.m("MULTIPLY",n.m("POWER",n.m("MULTIPLY",ss(n,.10,1.,dn),n.m("MULTIPLY",n.m("SUBTRACT",nz,.22),2.1),clamp=True),1.4),h.outputs[0])
        if not b.inputs["Emission Strength"].links: n.l(n.mix(g,(1,.13,.015),(1,.42,.13)),b.inputs["Emission Color"]); n.l(n.m("MULTIPLY",g,2.4),b.inputs["Emission Strength"]); HT.append(h)
    cyc=bpy.context.scene.cycles; BI=os.environ.get("PB","1"); cyc.volume_biased=BI!="0"; cyc.volume_step_rate=float(BI) or 1; cyc.volume_bounces=0
    pl=[(Plasma("w1",20,9.,230,1.),V((26,0,-5)),1.),(Plasma("w2",12,6.,190,1.),V((2,34,0)),.8),(Plasma("w3",12,6.,190,1.),V((2,-34,0)),.8)]; hs=Swarm("emb",shard("hot"),500,.11,7); q0=hs.r.normal(size=(500,3))*np.array([14,26,8]); sp=hs.r.uniform(60,170,500); ph=hs.r.uniform(0,1.6,500); c=cam((0,0,0),(1,0,0),28)
    def up(t):
        k=max(-.03,t/3.3); e=E(k); an=math.radians(L(20,40,e)); T_=Matrix.Rotation(an,4,'Y'); D=V((math.cos(an),0,-math.sin(an))); s=L(0,150,max(0,k)**1.7); M=Matrix.Translation(D*s)@Matrix.Translation(PI)@T_@Matrix.Translation(-PI); r.matrix_world=M@r0; R.matrix_world=M@N0
        burn(1.+.10*math.sin(t*71)+.06*math.sin(t*113)); w=E((k-.38)/.55); [setattr(h.outputs[0],"default_value",w) for h in HT]
        for p,o,g in pl: p.o.hide_render=w<=.01; p.put(M@o,D,t*430); p.k.outputs[0].default_value=.62*g*w*(1+.10*math.sin(t*47+g*9))
        tt=(t+ph)%1.6; P=np.array(M@V((10,0,-5)))+q0-np.array(D)*(sp*tt)[:,None]; hs.set(P,t*2,(tt<1.5)&(w>.15))
        c.location=V((L(-58,-58,e),L(-62,-46,e),L(30,74,e)))+shake(t,L(.10,.9,w)); aim(c,M@V((L(-6,6,e),L(-8,0,e),-9))+V((0,0,L(-4,40,e))),L(-18,-9,e)); c.data.lens=L(24,31,e)
    return up,[c,r,R],0.
