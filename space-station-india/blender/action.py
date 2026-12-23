"""ACTION UNIT. Cameras that ride inside the event: bolted to a falling piece, chasing a rider through the debris, on the dashboard in the pile-up,
on the turf at the moment of impact, on a sprinting player. Every frame is rendered (no in-betweens): these move too fast to interpolate."""
FV=lambda u:dict(zip(u.__code__.co_freevars,[x.cell_contents for x in (u.__closure__ or ())]))
def jolt(t,T,a,d=3.): return shake(t,a*math.exp(-(t-T)*d)) if t>T else V((0,0,0))
def shot_fall():
    """bolted to a burning module, all the way down to Marine Drive"""
    import landmarks as LM; LM.shot_marine(); world_soft(); c=bpy.context.scene.camera; C=LM.CITY; f,=frag_only([("mods",F_MOD)],soot=.45,glow=5.)
    A=V((-330,-1750,1150)); G=V((120,-420,8)); TH=2.38; v=(G-A).normalized(); sd=v.cross(V((0,0,1))).normalized(); u=sd.cross(v).normalized(); f.rotation_mode="QUATERNION"; em=[]; f.scale=(1,1,1)
    SP=Swarm("spk",shard("hot"),260,.16,3); r=np.random.default_rng(5); O=np.stack([r.normal(0,7,260),r.normal(0,7,260),r.uniform(-60,60,260)],1)
    def up(t):
        C.drive(t); k=t/TH; q=A.lerp(G,min(1.,.12*k+.88*max(0,k)**1.5)); f.location=q+v*13+u*-3.4+shake(t,.10); f.rotation_quaternion=Quaternion(v,1.1*t+.35*math.sin(t*3))@Quaternion(sd,.5*math.sin(t*1.7)-.4)
        s=(O[:,2]-t*95+60)%120-60; P=np.outer(s,np.array(v))+np.outer(O[:,0],np.array(sd))+np.outer(O[:,1],np.array(u))+np.array(q+v*20); SP.set(P,t,np.ones(260))
        c.location=q-v*5.5+u*1.9+shake(t,.16+.22*k); c.data.lens=L(17,14,k); aim(c,q+v*200+u*L(26,0,E(k)),L(-24,38,E(k))+3*math.sin(t*9))
    return up,[c,f],0.
def rider():
    """delivery rider: MakeHuman body seated on the traffic motorbike, full-face helmet, box on the back"""
    import vehicles as VH,people; from landmarks import B; o_=VH.person; VH.person=lambda *a,**k:None; b=VH.bike("ridebike",False); VH.person=o_; b.hide_render=False; b.location=(0,0,0); b.rotation_euler=(0,0,0)
    hm=mat("helm",(.45,.008,.006),.12); vz=mat("visor",(.006,.007,.01),.05); bx=mat("dbox",(.42,.006,.008),.45); ed=mat("dboxe",(.03,.03,.033),.6); n=NT(bx); bs=n.n["Principled BSDF"]
    w=.45; X=n.add("ShaderNodeSeparateXYZ",inp={0:n.add("ShaderNodeTexCoord").outputs["Object"]}).outputs; im=n.img(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","assets","justknowit-white.png"),n.add("ShaderNodeCombineXYZ",inp={0:n.m("SUBTRACT",.5,n.m("DIVIDE",X[1],w)),1:n.m("ADD",.5,n.m("DIVIDE",n.m("SUBTRACT",X[2],1.20),w*.432))}).outputs[0]); im.extension="CLIP"; bk=n.m("LESS_THAN",X[0],-.925); n.l(n.mix(n.m("MULTIPLY",im.outputs[1],bk),(.42,.006,.008),(.85,.85,.83)),bs.inputs["Base Color"])
    q=B(); q.box((-.70,0,1.20),(.46,.50,.48),bx); [q.box((-.70,sy*.25,1.20+sz*.24),(.47,.022,.022),ed) for sy in(-1,1) for sz in(-1,1)]; [q.box((-.70+sx*.23,sy*.25,1.20),(.022,.022,.49),ed) for sy in(-1,1) for sx in(-1,1)]; q.box((-.70,0,.945),(.40,.34,.04),ed); q.done("dbox").parent=b
    r=people.Civ(4); r.root.parent=b; r.root.location=(-.20,0,.91-r.h.hipz); r.root.rotation_euler=(0,0,0); [setattr(o,"hide_render",True) for o in bpy.data.objects if o.name.startswith("cv") and "hair" in o.name.lower()]
    for o,*_ in r.h.parts: o.parent=b
    q=B(); q.ball((0,0,0),.155,hm,(1.12,.92,1.08),4); q.ball((.035,0,.015),.150,vz,(1.0,.86,.62),3); he=q.done("helmet",smooth=True); he.parent=r.E["head"]; he.location=(.03,0,.115)
    def seat(t):
        k=.04*math.sin(t*13); r.hip.location=(0,0,r.h.hipz); r.hip.rotation_euler=(0,0,0); r.sp.rotation_euler=(0,.34+k,0); r.E["head"].rotation_euler=(0,-.22-k,.25*math.sin(t*2.1))
        for sd,ss_ in(("l",1),("r",-1)): r.E["th"+sd].rotation_euler=(ss_*.30,-1.22,0); r.E["sh"+sd].rotation_euler=(-ss_*.18,1.42,0); r.E["ua"+sd].rotation_euler=(ss_*.22,-1.02-k,0); r.E["fa"+sd].rotation_euler=(-ss_*.1,-.42,0)
        bpy.context.view_layer.update(); iv=b.matrix_world.inverted(); r.h.skin({n:iv@e.matrix_world for n,e in r.E.items()})      # skinned in the bike's frame, so motion blur follows the bike
    return b,seat
def shot_ride():
    """a motorbike rider threads the highway while the sky comes down; the camera hangs on behind"""
    LM,c=city("pune_low"); C=LM.CITY; ax,at,h=C.lowaxis,C.lowat,C.lowdir; z=lambda x,y:float(C.z(x,y))+.075; X0=at+10
    def F(s,lat,up_=0.):
        p=V((*ax.interpolate(X0+s).coords[0],0)); q=V((*ax.interpolate(X0+s+2).coords[0],0))-p; q.normalize(); m=V((-q.y,q.x,0)); p=p+m*lat; p.z=z(p.x,p.y)+up_; return p,q,m
    b,seat=rider(); b.rotation_mode="QUATERNION"; H=[(.62,40,6.0,"a"),(1.18,64,-7.0,"b"),(1.80,88,6.2,"c"),(2.35,114,-6.5,"d")]; FX=[]      # time, place, side: he swerves away from each
    for i,(T,s,l,n) in enumerate(H): g=F(s,l)[0]; FX.append((T,Plume("p"+n,g,H=9,R=2.8,S=12,tau=.4,skirt=1.3,fire=4.,col=(.72,.62,.48),dens=.30),Ejecta(g+V((0,0,.2)),170,14,.22,"rock",5+i),Rain("big"+n,tuple(g),.1,1,2.2,T,T+.001,"metal",v=(12,-6,-58),seed=2+i),ptlight("fl"+n,(1,.5,.2),1.5))); FX[-1][4].location=g+V((0,0,2))
    RN=Rain("rain",tuple(F(70,0)[0]),70,170,.36,-.6,4.4,"metal",v=(6,3,-44),z=z); R2=Rain("rain2",tuple(F(90,0)[0]),60,60,.30,-.6,4.4,"hot",v=(4,3,-44),seed=6,z=z)
    BX=ax.buffer(7); C.lanes=[l for l in C.lanes if not BX.intersects(shapely.LineString(l[1][:,:2]))]
    TR=[("car2",47,1.9,8),("auto",58,-1.7,7),("car",80,2.45,8),("truck",96,-1.9,6),("car3",122,1.9,7),("bus",146,-1.8,6),("car",14,-2.2,9)]; T_=[]
    for i,(n,s,l,v) in enumerate(TR): o=link(bpy.data.objects.new(f"tr{i}",bpy.data.objects[n].data)); o.rotation_mode="QUATERNION"; T_.append((o,s,l,v))
    tt=[-1,0,.45,.95,1.55,2.15,2.9]; ll=[0,0,-.5,.45,-.55,.5,0.]; lat=lambda t:float(__import__("scipy.interpolate",fromlist=["x"]).PchipInterpolator(tt,ll)(max(-1,min(2.9,t)))); sp=lambda t:27*t+2.5*t*t
    def up(t):
        C.drive(t); RN.update(t); R2.update(t)
        for T,P,e,B,l in FX: P.update(t-T); e.update(t-T); B.update(t); l.data.energy=9e4*math.exp(-(t-T)*7) if t>T else 0
        for o,s,l,v in T_: p,q,m=F(s+v*t-1.2*max(0,t-.6)**2*.8,l); o.location=p; o.rotation_quaternion=Quaternion((0,0,1),math.atan2(q.y,q.x))
        p,q,m=F(sp(t)+6,lat(t)); dv=(lat(t+.04)-lat(t-.04))/.08; b.location=p; b.rotation_quaternion=Quaternion((0,0,1),math.atan2(q.y,q.x)+dv*.045)@Quaternion((1,0,0),-max(-.6,min(.6,dv*.22)))
        k=t/2.8; w=E((t-.5)/1.1)-E((t-1.75)/.8); d=L(3.6,2.3,k); cp,_,_=F(sp(t)+6-d,lat(t-.12)+L(-.70,.55,E((t-.6)/1.3)),L(.62,.95,w)); J=sum((jolt(t,T+.05,.16,4) for T,*_ in FX),V((0,0,0)))
        seat(t); c.location=cp+hand(t)+J; c.data.lens=L(18,16,k); aim(c,p+q*9+V((0,0,L(1.7,2.6,w))),max(-16,min(16,-dv*7))+1.5*math.sin(t*11))
    return up,[c,b]+[o for o,*_ in T_],0.
hand=lambda t,a=.035:V((a*math.sin(t*17.3),a*.6*math.sin(t*23.1+1),a*math.sin(t*29.7+2)))
def shot_dash():
    """roof-mounted camera on the second car: the panel lands, everyone brakes, nobody can stop"""
    up0,mov,_=shot_crash(); N=FV(up0); pile,F,d,T0=N["pile"],N["F"],N["d"],N["T0"]; c=bpy.context.scene.camera; c.rotation_mode="QUATERNION"; J=1; Ts=[x[0] for x in pile.ev if J in x[1:3]]; print("DASH hits",Ts)
    def up(t):
        t=t+.28; up0(t); x=pile.at(pile.X,J,t); y=pile.at(pile.Y,J,t); pt=pile.at(pile.P,J,t); p=F(x,0,pile.at(pile.La,J,t)); a=math.atan2(d.y,d.x)+y; a2=math.atan2(d.y,d.x)+.30*y; f=V((math.cos(a2),math.sin(a2),0)); s=V((-f.y,f.x,0))
        jj=sum((jolt(t,T,.22,5) for T in Ts),V((0,0,0)))+jolt(t,T0,.10,4); c.location=p+f*1.0+s*.05+V((0,0,1.40-1.0*pt))+hand(t,.015)+jj; c.data.lens=17; aim(c,c.location+f*20+V((0,0,.6-14*pt+16*jj.z)),4*math.sin(t*3)+40*jj.x)
    return up,mov,0.
def shot_turf():
    """the same impact from the grass, thrown backwards by it"""
    up0,mov,_=shot_stadium(); N=FV(up0); I=N["I"]; fly=N["fly"]; c=bpy.context.scene.camera; c.rotation_mode="QUATERNION"
    def up(t):
        u=t+1.25; up0(u); a=u-1.75; w=max(0,a); b=1-math.exp(-w*2.2); d=V((-.30,-1,0)).normalized(); c.location=I+d*(33-5*min(1,t/.5)+13*b)+V((0,0,.55+1.2*b))+jolt(u,1.80,.8,2.6); q=fly.pos(min(u,1.75)); c.data.lens=L(17,15,b); aim(c,I.lerp(q,.5*(1-E(t/.5)))+V((0,0,L(9,12,b))),L(16,-15,E(t/1.2)))
    return up,mov,0.
def shot_run():
    """camera on a sprinting fielder: the boundary ahead, a look over the shoulder, the next piece lands"""
    up0,mov,_=shot_pitch(); c=bpy.context.scene.camera; c.rotation_mode="QUATERNION"
    def up(t):
        u=t+.35; up0(u); y=-6-8.2*t; st=t*2*math.pi*1.55; c.location=V((-1.2+.10*math.sin(st),y,1.62+.075*abs(math.sin(st))))+jolt(u,1.40,.22,3); w=E((t-.35)/.38); a=L(-math.pi/2-.15,math.pi/2+.16,w); c.data.lens=17; aim(c,c.location+V((math.cos(a),math.sin(a),0))*20+V((0,0,L(2.4,5.2,w)+.7*math.sin(st))),7*math.sin(st)+18*math.sin(math.pi*w))
    return up,mov,0.
