"""The story beats taken from the reference reel's structure, told with this film's own scenes:
hook (it burns over your street), scale (as big as a cricket ground), rewind to 1979, Skylab, the littering fine, the Florida roof.
Executed inside film.py, so it shares its helpers."""
def ticket_png(p):
    from PIL import Image,ImageDraw,ImageFont
    F=lambda s,b=1:ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../edit/public/InterDisplay-"+("Bold" if b else "Medium")+".otf"),s)
    i=Image.new("RGB",(1200,760),(236,231,216)); d=ImageDraw.Draw(i); d.rectangle((0,0,1200,150),fill=(150,24,22)); d.text((600,75),"LITTERING FINE",font=F(98),fill=(245,240,228),anchor="mm")
    d.text((600,360),"$400",font=F(300),fill=(24,22,20),anchor="mm"); d.line((70,540,1130,540),fill=(90,84,74),width=4); d.text((70,585),"Issued to: NASA",font=F(56,0),fill=(40,37,33)); d.text((70,660),"Shire of Esperance, 1979",font=F(56,0),fill=(40,37,33)); i.save(p)

def shot_hook():
    """the question: the same Mumbai street that ends the film, with the whole station coming down in flames above it"""
    _,mv,_=shot_night(); c=mv[0]; bpy.data.objects.remove(bpy.data.objects["isspt"]); C=sys.modules["landmarks"].CITY; p0=c.location.copy(); h=C.lowdir; n_=V((-h.y,h.x,0)); before=set(bpy.data.materials)
    load_iss(); bpy.context.view_layer.update(); e=link(bpy.data.objects.new("ISSE",None)); e.rotation_mode="QUATERNION"; bpy.data.objects["ISS_ROOT"].parent=e
    D_=(h*-.55+n_*.75+V((0,0,-.36))).normalized()
    for m in set(bpy.data.materials)-before:       # the leading faces glow, paint burns
        if not m.node_tree: continue
        n=NT(m); b=next((x for x in n.n if x.type=="BSDF_PRINCIPLED"),None)
        if not b: continue
        dn=n.add("ShaderNodeVectorMath",operation="DOT_PRODUCT",inp={0:n.add("ShaderNodeNewGeometry").outputs["Normal"],1:tuple(D_)}).outputs["Value"]; nz=noise(n,n.add("ShaderNodeNewGeometry").outputs["Position"],.12,6,.65); g=n.m("MULTIPLY",ss(n,-.15,.9,dn),ss(n,.38,.66,nz)); n.l(n.mix(g,(1,.13,.015),(1,.45,.14)),b.inputs["Emission Color"]); n.l(n.m("ADD",.035,n.m("MULTIPLY",g,3.)),b.inputs["Emission Strength"])
    P0=p0+h*262-n_*14+V((0,0,172)); P1=p0+h*190+n_*10+V((0,0,112)); T=[trail(f"hk{i}",L_,r0,r1,dens=.035,fire=f_,Lf=lf) for i,(L_,r0,r1,f_,lf) in enumerate(((330,6,20,2.6,150),(230,3.2,11,2.4,110),(230,3.2,11,2.4,110)))]; off=(V((4,0,-4)),V((0,40,0)),V((0,-40,0)))
    em=Swarm("hkm",shard("hot"),260,.8,3); q0=em.r.normal(size=(260,3))*np.array([26,26,9]); lag=em.r.uniform(0,5,260); mt_=Swarm("hks",shard("metal"),90,2.6,5); q1=mt_.r.normal(size=(90,3))*np.array([30,30,12]); G=ptlight("hkg",(1,.42,.14),14.,9e5)
    def up(t):
        C.drive(t); k=t/3.; pos=P0.lerp(P1,k); e.location=pos; e.rotation_quaternion=Quaternion(V((.2,.3,1)).normalized(),math.radians(L(58,66,k)))@Quaternion(V((1,.25,0)).normalized(),math.radians(L(34,46,k)))
        for T_,o in zip(T,off): T_.put(pos+e.rotation_quaternion@o,D_,60*t)
        s=(t*1.1+lag)%5; em.set(np.array(pos)+q0-np.array(D_)*(s*34)[:,None],t*2,s<4.4); mt_.set(np.array(pos)+q1-np.array(D_)*12+np.array([0,0,-1.])*(t*mt_.sz*2)[:,None],t); G.location=pos-D_*30-V((0,0,20)); G.data.energy=9e5*(1+.2*math.sin(t*37)+.12*math.sin(t*61))
        c.location=p0+h*5*k+V((0,0,-3.0))+shake(t,.10); aim(c,c.location+h*200+V((0,0,L(62,68,k))),L(-4,2,k)); c.data.lens=24
    return up,[c,e],0.

def facing():
    """turn each solar wing 90 degrees about its own mast, as its joint really does, so the wings read broadside from above"""
    import re; W={}
    for o in iss_objects():
        k=re.findall(r"\d[AB]",o.name)
        if k and ("Array" in o.name or "IROSA" in o.name): W.setdefault(k[-1],[]).append((o,o.matrix_world.copy()))
    for k,os_ in W.items():
        m=max(os_,key=lambda q:max(q[0].dimensions)); P=[m[1]@V(q) for q in m[0].bound_box]; y,z=[(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in(1,2)]; Q=Matrix.Translation((0,y,z))@Matrix.Rotation(math.pi/2,4,"X")@Matrix.Translation((0,-y,-z)); print("WING",k,len(os_),round(y,1),round(z,1))
        for o,w in os_: o.parent=None; o.matrix_world=w
        bpy.context.view_layer.update()
        for o,w in os_: o.parent=bpy.data.objects["ISS_ROOT"]; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=bpy.data.objects["ISS_ROOT"].matrix_world.inverted()@Q@w
    bpy.context.view_layer.update()
def shot_scale():
    """how big it is: the real station lowered over the night match, at true scale"""
    LM,c=city("stadium"); night_ground(LM); load_iss(); bpy.context.view_layer.update(); facing(); e=link(bpy.data.objects.new("ISSE",None)); e.rotation_mode="QUATERNION"; bpy.data.objects["ISS_ROOT"].parent=e
    for k in range(6): a=2*math.pi*k/6; o=ptlight("over",(.93,.97,1),6.,1.0e5); o.location=(75*math.cos(a),75*math.sin(a),165)
    def up(t):
        k=E(t/3.2); LM.CITY.drive(t); LM.MATCH.update(t+1.0); e.location=(0,0,L(112,26,E(t/2.0))); e.rotation_quaternion=Quaternion((0,0,1),math.radians(L(3,0,k)))
        a=math.radians(L(-96,-84,k)); R_=L(70,48,k); c.location=(R_*math.cos(a),R_*math.sin(a),L(330,262,k)); c.data.lens=30; aim(c,(0,2,10),L(5,-3,k))
    return up,[c,e],0.

def shot_rewind():
    """the globe spins backwards, 2026 to 1979, and stops on Western Australia"""
    sun=V((-.42,.10,.90)); e=earth(lat=-27.,lon=124.,heading=0,alt_km=400,sun=sun,clouds=.55,cloud_rot=.3); sun_light(sun,8.5); stars(.8); bpy.context.view_layer.update(); M0=e.matrix_world.copy(); C=M0.translation.copy(); e.rotation_mode="QUATERNION"; q0=M0.to_quaternion(); c=cam((0,0,RE*4),(0,100,0),34)
    def up(t):
        k=min(1,max(0,t/2.2)); w=1-(1-k)**2.6; e.location=C; e.rotation_quaternion=q0@Quaternion((0,0,1),math.radians(-560*(1-w))); d=RE*L(4.6,3.3,E(t/2.5)); c.location=C+V((0,-.10*d,d)); aim(c,C,L(-10,0,E(t/2.4)),up=V((0,1,0)))
    return up,[c,e],0.

def skylab():
    """NASA's Skylab model without the Apollo craft (nobody was aboard in 1979), split into the parts that let go"""
    with bpy.data.libraries.load("/home/user/data/iss/skylab.blend") as (a,b): b.objects=[n for n in a.objects if n.startswith("polySurf")]
    o=b.objects[0]; link(o); mw=o.matrix_world.copy(); me=o.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bm.transform(mw); bm.faces.ensure_lookup_table(); G={}; seen=set()
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); isl=[]
        while st:
            g=st.pop(); isl.append(g)
            for ed in g.edges:
                for x in ed.link_faces:
                    if x.index not in seen: seen.add(x.index); st.append(x)
        P=np.array([v.co for g in isl for v in g.verts]); m=(P.min(0)+P.max(0))/2
        k="arm"+str(int(m[0]>-6.4)*2+int(m[1]>-1.5)) if m[2]>40.2 and np.hypot(m[0]+6.4,m[1]+1.5)>3.4 else "atm" if m[2]>37.8 else "csm" if m[0]<-9. else "sas" if m[1]>2.75 else "mda" if m[0]<.2 else "ows"
        G.setdefault(k,[]).extend(x.index for x in isl)
    R={}; ctr=V((3.,-1.5,34.))
    for m in me.materials:
        b_=m.node_tree.nodes.get("Principled BSDF"); b_.inputs["Roughness"].default_value=.55
        if max(tuple(b_.inputs["Base Color"].default_value)[:3])<.02: b_.inputs["Base Color"].default_value=(.022,.022,.028,1)
    for k,ix in G.items():
        if k=="csm": continue
        s=set(ix); b2=bm.copy(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2,geom=[f for f in b2.faces if f.index not in s],context="FACES"); P=np.array([v.co for v in b2.verts]); cc=V(((P.min(0)+P.max(0))/2).tolist()); bmesh.ops.translate(b2,vec=-cc,verts=b2.verts); mm=bpy.data.meshes.new("sky_"+k); b2.to_mesh(mm); b2.free(); [mm.materials.append(x) for x in me.materials]; q=link(bpy.data.objects.new("sky_"+k,mm)); q.rotation_mode="QUATERNION"; scorch(q,.55,5.); R[k]=(q,cc-ctr); print("SKYLAB",k,len(ix))
    bpy.data.objects.remove(o); bm.free(); return R
def shot_skylab():
    """11 July 1979: Skylab burning up over Western Australia; the wing goes first, then the telescope mount, then the hull parts"""
    sun=V((.70,-.42,.17)); earth(lat=-31.,lon=122.,heading=60,alt_km=92,sun=sun,clouds=.95,cloud_rot=.36); sun_light(sun,2.8,col=(1,.80,.58)); stars(.3); earthshine(.14); D_=V((-1,.10,-.20)).normalized(); S_=skylab(); [windward(q,D_) for q,_ in S_.values()]
    cy=bpy.context.scene.cycles; cy.volume_biased=True; cy.volume_step_rate=float(os.environ.get("PB","2")); cy.volume_bounces=0; root=Quaternion(V((.2,1,.1)).normalized(),math.radians(-14))@Quaternion((1,0,0),math.radians(-28))
    PL=dict(ows=Plasma("k1",11,5.0,150,1.),atm=Plasma("k2",6,4.4,95,.8),sas=Plasma("k3",6,3.6,90,.8)); sm=trail("ks",220,4,13,dens=.012,col=(.5,.46,.45),fire=0)
    B_=dict(ows=(9,(0,0,0),(0,0,1),0),mda=(2.1,(-3.2,-2.0,-3.0),(.3,1,.2),50),atm=(1.55,(4.5,2.5,6.5),(1,.3,.2),46),sas=(.75,(13,6.5,-1.5),(.4,.2,1),95),arm0=(1.0,(14,-7,7),(1,.4,.3),130),arm1=(1.35,(15,6,6),(.2,1,.6),-120),arm2=(1.55,(12,-6,5),(.7,.2,1),140),arm3=(1.2,(16,5,8),(.5,1,.1),-150))
    hs=Swarm("kemb",shard("hot"),380,.26,7); q0=hs.r.normal(size=(380,3))*np.array([6,4.5,4.5]); sp=hs.r.uniform(35,100,380); ph=hs.r.uniform(0,1.6,380); mt_=Swarm("kmet",shard("metal"),130,.9,9); j=mt_.r.integers(0,4,130); jt=np.array([.75,1.2,1.55,2.1])[j]; jp=np.array([(4.,4.5,-1),(-6,0,7),(-6,0,4),(-3,0,0)])[j]+mt_.r.normal(size=(130,3)); jv=mt_.r.normal(size=(130,3))*5+np.array([14,0,3.]); FL=[flash(p,(1,.7,.4),.8) for p in((4,5,-1),(-7,0,7),(-3,0,0))]; LG=ptlight("kg",(1,.45,.15),5.,2.4e4); c=cam((0,0,0),(1,0,0),30)
    def up(t):
        rr=root@Quaternion((1,0,0),math.radians(9*t))
        for k,(q,off) in S_.items():
            t0,v,ax,w=B_[k]; d=max(0,t-t0); d=d*d/(d+.3); q.location=rr@off+V(v)*d*1.1; q.rotation_quaternion=Quaternion(V(ax).normalized(),math.radians(w)*d)@rr
            if k in PL: PL[k].put(q.location,D_,t*300); PL[k].k.outputs[0].default_value=dict(ows=1.,atm=.6*E((t-1.4)/.8),sas=.7*E((t-.7)/.6))[k]*(1+.1*math.sin(t*47))
        sm.o.hide_render=bool(os.environ.get("NS")); sm.put((0,0,0),D_,t*300); T=(t+ph)%1.6; hs.set(q0+np.array([-4,0,0])-np.array(D_)*(sp*T)[:,None],t*2,T<1.5); T=np.maximum(t-jt,0); mt_.set(jp+jv*T[:,None],t,t>jt); LG.location=(-9,-4,-5); LG.data.energy=2.4e4*(1+.2*math.sin(t*53))
        for l,a in zip(FL,(.75,1.55,2.1)): l.energy=60000*math.exp(-(t-a)*8) if t>a else 0
        k=t/4.; c.location=lv((-34,-40,17),(-27,-47,12),E(k))+shake(t,.18); aim(c,lv((1,0,0),(5,1,2),E(k))+shake(t+3,.2),L(-10,5,k)); c.data.lens=L(30,27,k)
    return up,[c]+[q for q,_ in S_.values()],0.

def shot_outback():
    """the proof: a Skylab tank in the red sand, and the only punishment, a $400 littering fine"""
    import city as CT; CT.sky(17,212,(.78,.62,.50),9000,strength=.13,sun_e=5.2,sun_col=(1,.80,.58),dust=2.4); world_soft(); r=np.random.default_rng(4)
    hgt=lambda x,y:.55*np.sin(x*.045+1.3)*np.cos(y*.038)+.22*np.sin(x*.16+y*.09)+.10*np.sin(x*.37-y*.31)+np.maximum(0,(np.hypot(x,y)-60)*.03)*np.sin(x*.011+y*.017+.6)-.38*np.exp(-((x/3.2)**2+(y/2.1)**2))+.30*np.exp(-(((np.hypot(x/1.35,y)-2.5)/.6)**2))
    g=np.sinh(np.linspace(-6.2,6.2,421))*1.35; X,Y=np.meshgrid(g,g); Z=hgt(X,Y); n_=len(g); i=np.arange(n_*n_).reshape(n_,n_); me=bpy.data.meshes.new("sand"); me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); link(bpy.data.objects.new("sand",me))
    m=mat("sand",(.42,.13,.045),.95); n=NT(m); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeNewGeometry").outputs["Position"]; b.inputs["Specular IOR Level"].default_value=.15; n.l(n.mix(ss(n,.35,.68,noise(n,p,.35,8,.65)),(.44,.125,.040),(.30,.080,.030)),b.inputs["Base Color"]); w=n.add("ShaderNodeTexWave",inp={"Vector":p,"Scale":1.5,"Distortion":5.,"Detail":3,"Detail Scale":1.2}).outputs[1]; n.l(n.add("ShaderNodeBump",inp={"Strength":.55,"Distance":.05,"Height":n.m("ADD",n.m("MULTIPLY",w,.55),noise(n,p,9.,8,.7))}).outputs[0],b.inputs["Normal"]); me.materials.append(m)
    # the tank: charred, dented, half sunk in the sand
    st=mat("tank",(.30,.27,.24),.5,.75); n=NT(st); b=n.n["Principled BSDF"]; p=n.add("ShaderNodeTexCoord").outputs["Object"]; a=noise(n,p,1.1,9,.7); n.l(n.mix(ss(n,.42,.60,a),(.36,.30,.25),(.030,.024,.020)),b.inputs["Base Color"]); n.l(n.m("ADD",.32,n.m("MULTIPLY",a,.6)),b.inputs["Roughness"]); n.l(n.m("MULTIPLY",.8,n.m("SUBTRACT",1,ss(n,.55,.72,noise(n,p,.7,7,.7)))),b.inputs["Metallic"]); n.l(n.add("ShaderNodeBump",inp={"Strength":.5,"Distance":.03,"Height":noise(n,p,4.,8,.7)}).outputs[0],b.inputs["Normal"])
    T=link(bpy.data.objects.new("TANK",None)); T.location=(0,0,.50); T.rotation_euler=(math.radians(8),math.radians(90-9),math.radians(16)); pr=[(.02,-1.55),(.35,-1.50),(.66,-1.33),(.86,-1.06),(.92,-.80),(.92,-.30),(.955,-.28),(.955,-.20),(.92,-.18),(.92,.42),(.955,.44),(.955,.52),(.92,.54),(.92,.85),(.84,1.10),(.62,1.36),(.30,1.50),(.02,1.54)]; o=lathe("tank",pr,96,st,T)
    for v in o.data.vertices:
        q=v.co; a_=math.atan2(q.y,q.x); f_=1-(.10*math.exp(-(((a_-1.9)/.5)**2+((q.z+.75)/.4)**2))+.16*math.exp(-(((a_+2.4)/.6)**2+((q.z-.8)/.45)**2))+.012*math.sin(a_*9+q.z*7)); q.x*=f_; q.y*=f_
    lathe("neck",[(.13,1.45),(.13,1.72),(.20,1.72),(.20,1.80),(.10,1.80),(.10,1.6)],40,st,T); tp="/home/user/data/ticket.png"; ticket_png(tp); tm=mat("ticket",(1,1,1),.8); n=NT(tm); n.l(n.img(tp,n.add("ShaderNodeUVMap").outputs[0]).outputs[0],n.n["Principled BSDF"].inputs["Base Color"])
    # the ticket is stuck on the side that faces the camera, following the curve of the tank
    bpy.context.view_layer.update(); cd=V((.10,-1,.42)).normalized(); ax=(T.matrix_world.to_3x3()@V((0,0,1))).normalized(); nn=(cd-ax*cd.dot(ax)).normalized(); xa=ax if ax.x>0 else -ax; ya=nn.cross(xa); O_=T.matrix_world@V((0,0,.12)); v=[];f=[];uv=[]; W_,H_,K=.98,.62,14
    for a_ in range(9):
        for b_ in range(K+1): s=(a_/8-.5)*W_; ang=(b_/K-.5)*H_/.965; v.append(tuple(O_+xa*s+(nn*math.cos(ang)+ya*math.sin(ang))*(.968+.012*math.sin(a_*1.3+b_*.6)))); uv.append((a_/8,b_/K))
    for a_ in range(8):
        for b_ in range(K): q=a_*(K+1)+b_; f.append((q,q+K+1,q+K+2,q+1))
    me=bpy.data.meshes.new("ticket"); me.from_pydata(v,[],f); ul=me.uv_layers.new(name="UV"); [setattr(ul.data[l.index],"uv",uv[l.vertex_index]) for l in me.loops]; me.materials.append(tm); link(bpy.data.objects.new("ticket",me))
    # spinifex, stones and torn scraps
    bl=[];fc=[]
    for _ in range(420):
        R_=3.4+r.exponential(16); a_=r.uniform(0,6.283); x,y=R_*math.cos(a_),R_*math.sin(a_)
        if y<-2.2 and abs(x-.6)<2.2: continue
        sz=r.uniform(.22,.62)
        for _ in range(90 if R_<14 else 34):
            u=r.uniform(0,6.283); e_=r.uniform(.25,1.35); l=sz*r.uniform(.6,1.1); bx,by=x+r.normal(0,sz*.16),y+r.normal(0,sz*.16); z=float(hgt(bx,by)); d_=np.array([math.cos(u)*math.cos(e_),math.sin(u)*math.cos(e_),math.sin(e_)]); s_=np.array([-math.sin(u),math.cos(u),0])*(.006+.0006*R_); k=len(bl); P=np.array([bx,by,z-.02]); M_=P+d_*l*.55; bl+=[tuple(P-s_),tuple(P+s_),tuple(M_+s_*.7),tuple(M_-s_*.7),tuple(P+d_*l+np.array([0,0,-.12*l]))]; fc+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    me=bpy.data.meshes.new("spin"); me.from_pydata(bl,[],fc); me.materials.append(mat("spin",(.42,.33,.13),.9)); link(bpy.data.objects.new("spin",me))
    for kd,N,sz,sd,rm in(("rock",260,.09,3,1.6),("metal",34,.42,8,3.2)):
        w=Swarm("ob"+kd,shard(kd),N,sz,sd); a_=w.r.uniform(0,6.283,N); R_=rm+w.r.exponential(6,N); P=np.stack([R_*np.cos(a_),R_*np.sin(a_),0*a_],1); ok=~((P[:,1]<-1.5)&(np.abs(P[:,0]-.5)<1.6)); P[:,2]=hgt(P[:,0],P[:,1])+.02; w.set(P,0,ok)
    bpy.data.materials["sh_r"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.20,.065,.030,1)
    tk=O_+nn*.96; c=cam((0,-9,1.4),(0,0,.6),30)
    def up(t):
        k=E((t-.35)/3.0); A_=V((2.9,-7.6,1.05)); B_=tk+nn*2.05+V((.10,0,.06)); c.location=A_.lerp(B_,k)+V((0,0,.25*math.sin(math.pi*k)))+shake(t*.25,.012); aim(c,V((0,0,1.15)).lerp(tk,E(k*1.15)),L(-3,0,k)); c.data.lens=L(26,36,k)
    return up,[c],0.

def shot_roof():
    """8 March 2024, Naples, Florida: a piece of the real station comes through a family's roof"""
    sc=bpy.context.scene; r=np.random.default_rng(6); w=sc.world; n=NT(w); bg=n.n.get("Background") or n.add("ShaderNodeBackground")
    if not n.n.get("World Output"): n.l(bg.outputs[0],n.add("ShaderNodeOutputWorld").inputs[0])
    bg.inputs[0].default_value=(.42,.62,.95,1); bg.inputs[1].default_value=6.; HX,HY,TH=.35,1.15,.80; sun_light(V((.10,.16,1)).normalized(),55.,.8,(1,.94,.84))
    wall=mat("wall",(.52,.60,.58),.9); ceil=mat("ceil",(.80,.78,.73),.95); wood=mat("floorw",(.30,.17,.09),.35); n=NT(wood); p=n.add("ShaderNodeNewGeometry").outputs["Position"]; br=n.add("ShaderNodeTexBrick",inp={"Vector":p,"Scale":1.,"Color1":(.32,.185,.10,1),"Color2":(.22,.12,.062,1),"Mortar":(.05,.03,.02,1),"Mortar Size":.004,"Brick Width":1.3,"Row Height":.14}); n.l(br.outputs[0],n.n["Principled BSDF"].inputs["Base Color"]); trim=mat("trim",(.82,.81,.78),.5); sofa=mat("sofa",(.10,.20,.23),.95); cush=mat("cush",(.75,.42,.18),.95); dark=mat("dk",(.05,.04,.035),.6); lamp=mat("lampsh",(.9,.8,.6),.8,0,(1,.72,.40),1.6); rug=mat("rug",(.55,.47,.38),1.); ply=mat("ply",(.38,.24,.13),.9)
    B_=lambda nm,s,l,m,bev=0:box(nm,s,l,m,None,bev); B_("floor",(7,8,.1),(0,1,-.05),wood); B_("wb",(7,.1,3),(0,4.4,1.4),wall); B_("wl",(.1,8,3),(-2.6,1,1.4),wall); B_("wf",(7,.1,3),(0,-2.9,1.4),wall)
    B_("wr1",(.1,2.2,3),(2.6,3.4,1.4),wall); B_("wr2",(.1,3.6,3),(2.6,-1.2,1.4),wall); B_("wr3",(.1,1.7,.85),(2.6,1.45,.42),wall); B_("wr4",(.1,1.7,.45),(2.6,1.45,2.6),wall); [B_("fr",(.08,.06,1.55),(2.56,y,1.6),trim) for y in(.62,1.45,2.28)]; [B_("fr",(.08,1.7,.06),(2.56,1.45,z),trim) for z in(.86,2.36)]
    [B_("sk",s,l,trim) for s,l in(((5.2,.03,.14),(0,4.34,.07)),((.03,7.4,.14),(-2.54,1,.07)))]; B_("rug",(2.7,1.9,.02),(-.2,2.2,.012),rug,.008)
    [B_("so",s,l,m,.06) for s,l,m in(((2.3,.9,.42),(-.55,3.75,.30),sofa),((2.3,.26,.55),(-.55,4.15,.72),sofa),((.24,.9,.62),(-1.72,3.75,.42),sofa),((.24,.9,.62),(.62,3.75,.42),sofa),((.46,.16,.44),(-1.2,3.85,.72),cush),((.46,.16,.44),(.15,3.85,.72),cush))]
    B_("ta",(.5,.5,.5),(1.25,3.85,.25),dark,.02); lathe("ls",[(.05,.5),(.05,.85),(.10,.85),(.24,.85),(.16,1.2),(.14,1.2)],32,lamp,None).location=(1.25,3.85,0); ptlight("lp",(1,.68,.38),.12,45.).location=(1.25,3.8,1.05)
    for x,z,w_,h_,col in((-1.15,1.75,.62,.80,(.75,.42,.25)),(-.25,1.78,.80,.60,(.20,.42,.50))): B_("pf",(w_+.08,.05,h_+.08),(x,4.32,z),dark); B_("pi",(w_,.02,h_),(x,4.285,z),mat("pic",col,.6))
    # ceiling and roof deck, each with a torn hole around the point of entry
    def holed(nm,z,th,R_,seed,m):
        g=np.random.default_rng(seed); N=44; a=np.linspace(0,2*math.pi,N,endpoint=False); rr=R_*(1+g.uniform(-.28,.28,N)); inn=[(HX+q*math.cos(x),HY+q*math.sin(x)) for q,x in zip(rr,a)]; out=[]
        for x in a: cx,sx=math.cos(x),math.sin(x); s=min(((2.7-HX)/cx if cx>1e-6 else (-2.7-HX)/cx if cx<-1e-6 else 1e9),((4.5-HY)/sx if sx>1e-6 else (-3.0-HY)/sx if sx<-1e-6 else 1e9)); out.append((HX+s*cx,HY+s*sx))
        for co in((2.7,4.5),(-2.7,4.5),(-2.7,-3.),(2.7,-3.)): j=min(range(N),key=lambda q:(out[q][0]-co[0])**2+(out[q][1]-co[1])**2); out[j]=co
        v=[(x,y,z) for x,y in inn+out]+[(x,y,z+th) for x,y in inn+out]; f=[]
        for i in range(N): j=(i+1)%N; f+=[(i,j,N+j,N+i),(2*N+i,3*N+i,3*N+j,2*N+j),(i,2*N+i,2*N+j,j)]
        me=bpy.data.meshes.new(nm); me.from_pydata(v,[],f); me.materials.append(m); return link(bpy.data.objects.new(nm,me))
    A1=[holed("ceil",2.8,.03,.30,3,ceil),holed("deck",3.05,.05,.36,5,ply)]; A0=[box("ceil0",(5.4,7.5,.03),(0,.75,2.815),ceil,None),box("deck0",(5.4,7.5,.05),(0,.75,3.075),dark,None)]
    for i in range(9): a=i*.7+.2; A1.append(box("splint",(.035,.02,r.uniform(.12,.30)),(HX+.28*math.cos(a),HY+.28*math.sin(a),2.74),ply,None,0,(r.uniform(-.6,.6),r.uniform(-.6,.6),a)))
    met=mat("inc",(.42,.38,.34),.38,1.); P_=link(bpy.data.objects.new("PIECE",None)); P_.rotation_mode="QUATERNION"; lathe("st",[(.001,-.055),(.022,-.055),(.022,.045),(.018,.055),(.001,.055)],40,met,P_); P_.scale=(1.6,1.6,1.6)   # really 10 cm long and 4 cm wide; shown 1.6x so it reads on a phone
    cr=lathe("scar",[(.001,.004),(.05,.005),(.10,.014),(.15,.006)],30,dark,None); cr.location=(HX,HY,0)
    hz,n,out=volmat("haze"); v=n.add("ShaderNodeVolumeScatter",inp={"Color":(.95,.93,.88,1),"Anisotropy":.45}); dv=val(n,.05); n.l(n.m("MULTIPLY",dv.outputs[0],n.m("ADD",.5,noise(n,n.add("ShaderNodeTexCoord").outputs["Object"],1.6,4,.6))),v.inputs["Density"]); n.l(v.outputs[0],out.inputs["Volume"]); dombox("hzbox",(-2.5,-2.8,.01),(2.5,4.3,2.79),hz); sc.cycles.volume_bounces=1; sc.cycles.max_bounces=8
    chips=[Swarm("pl"+k,shard("rock"),N,s,q) for k,N,s,q in(("a",150,.034,11),("b",460,.013,12))]; K_=[]
    for q in chips: g=q.r; a=g.uniform(0,6.283,q.N); K_.append((q,np.stack([HX+.22*np.cos(a),HY+.22*np.sin(a),np.full(q.N,2.75)],1),np.stack([np.cos(a)*g.uniform(.1,1.5,q.N),np.sin(a)*g.uniform(.1,1.5,q.N),g.uniform(-3.8,.3,q.N)],1),g.exponential(.16,q.N)))
    mo=Swarm("motes",shard("rock"),260,.0045,14); q0=mo.r.uniform((HX-.5,HY-.5,.05),(HX+.6,HY+.6,2.7),(260,3)); c=cam((0,0,0),(0,1,0),22); ptlight("fill",(1,.95,.88),1.2,120.).location=(-1.2,-1.8,2.2)
    for m in bpy.data.materials:
        if m.name.startswith("sh_r"): m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.74,.71,.65,1)
    def up(t):
        a=t-TH; hit=a>=0; [setattr(o,"hide_render",not hit) for o in A1]; [setattr(o,"hide_render",hit) for o in A0]; cr.hide_render=a<.03; dv.outputs[0].default_value=.015+.13*E(a/.25)*math.exp(-max(0,a)*.8)+.03*E(a/.5) if hit else .008
        if a<.035: P_.location=(HX,HY,2.8-a*80); P_.rotation_quaternion=Quaternion((1,0,0),.3)
        else: b=min(a-.035,1.3); hop=abs(math.sin(b*5.2))*.36*math.exp(-b*3.2); P_.location=(HX-.36*(1-math.exp(-b*2.2)),HY-.78*(1-math.exp(-b*2.2)),.036+hop); P_.rotation_quaternion=Quaternion((0,0,1),.7+b*2.0*math.exp(-b))@Quaternion((1,0,0),math.pi/2+9*math.exp(-b*3)*math.sin(b*6))
        for q,o_,v_,t_ in K_:
            T=np.maximum(a-t_,0); tf=(v_[:,2]+np.sqrt(v_[:,2]**2+19.6*2.73))/9.8; T2=np.minimum(T,tf); P=o_.copy(); P[:,:2]+=v_[:,:2]*(T2+.12*np.minimum(T-T2,.4))[:,None]; P[:,2]=np.maximum(o_[:,2]+v_[:,2]*T2-4.9*T2*T2,.02); q.set(P,min(t,TH+1.0),a>t_)
        q=q0.copy(); q[:,2]=(q[:,2]-.10*t)%2.7; q[:,0]+=.05*np.sin(t+q0[:,2]*5); mo.set(q,t,np.full(260,hit))
        w=E((t-1.5)/1.4); c.location=lv((-.55,-1.75,.50),(-.24,-.52,.26),w)+(shake(t,.05*math.exp(-a*4)) if hit else V((0,0,0))); aim(c,lv((.18,1.5,1.50),(HX-.30,HY-.62,.09),w),L(-4,2,t/3.5)); c.data.lens=L(19,30,w)
    return up,[c,P_],0.
