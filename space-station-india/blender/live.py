"""Live match: articulated players, one delivery cycle, ~70k instanced spectators. Generic kits, no real players or board logos."""
from landmarks import *
from human import Human
SKIN=[(.30,.16,.09),(.22,.115,.06),(.38,.22,.13)]
Y="young_asian_male/young_lightskinned_male_diffuse3.png"; TONE=[("brown",(.60,.43,.32)),("deep",(.40,.27,.19)),("wheat",(.74,.56,.43))]
class Player:
    """MakeHuman body in plain kit + own cap/helmet, pads, gloves and bat, posed through joint empties."""
    N=0
    def __init__(s,kit,trs,skin,cap=None,helmet=False,bat=False,pads=False,shoe=("shoe",(.72,.72,.70))):
        k=Player.N; Player.N+=1; race="caucasian"; s.h=h=Human(race,1.74+.035*((k*7)%5),kit,trs,shoe,(Y,*TONE[k%3]),.35+.1*(k%3),f"pl{k}_"); s.root=link(bpy.data.objects.new(f"pl{k}",None)); s.E={}
        for n in("hip","spine","head","ual","uar","fal","far","thl","thr","shl","shr"):
            e=link(bpy.data.objects.new(n,None)); e.parent=s.root if n=="hip" else s.E[dict(spine="hip",head="spine",ual="spine",fal="ual",uar="spine",far="uar",thl="hip",shl="thl",thr="hip",shr="thr")[n]]; e.location=(0,0,h.hipz) if n=="hip" else h.off[n]; s.E[n]=e
        s.hip,s.sp=s.E["hip"],s.E["spine"]; s.L={n:s.E[n] for n in s.E if n not in("hip","spine","head")}
        def att(f,p): b=B(); f(b); o=b.done("gear",smooth=True); o.parent=p; return o
        cz=h.top-.105-h.J["head"][2]; cx=.035+h.J["hip"][0]-h.J["head"][0]; cm=mat("cap_"+(cap or kit)[0],(cap or kit)[1],.7 if not helmet else .3)
        hm=mat("hair",(.012,.010,.009),.7)
        def hat(b):
            b.ball((cx-.022,0,cz-.012),.104,hm,(.92,.86,.98))
            b.ball((cx+.004,0,cz+.026),.122,cm,(1.06,.86,.84))
            for i in range(9): a=(i-4)/4*.95; b.box((cx+.125+.055*math.cos(a),.088*math.sin(a),cz+.036-.02*abs(math.sin(a))),(.075,.030,.012),cm)
        def lid(b):
            b.ball((cx-.005,0,cz+.012),.138,cm,(1.05,.92,1.0)); b.box((cx+.15,0,cz+.03),(.09,.17,.014),cm); st=mat("grille",(.35,.36,.38),.3,.9)
            for i in range(4):
                p=[(cx+.02+.15*math.cos(a),.125*math.sin(a),cz-.03-.034*i) for a in np.linspace(-1.35,1.35,9)]
                for q,r in zip(p,p[1:]): b.bar(q,r,.0035,st,5)
        att(lid if helmet else hat,s.E["head"]); wh=mat("pads",(.78,.78,.75),.6); s.wr=h.len("fal","wrl")
        if pads:
            L=h.len("shl","anl")
            for n in("shl","shr"): att(lambda b:([b.bar((.055+.012*(i%2==0),(i-2)*.032,.02),(.050,(i-2)*.026,-L*.98),.024,wh,8,.020) for i in range(5)],b.ball((.055,0,.05),.088,wh,(.55,1,.9)),[b.bar((.02,-.075,-z),(.02,.075,-z),.012,wh,6) for z in(.08,.2,.32)]),s.E[n])
        if bat or pads:
            for n in("fal","far"): att(lambda b:(b.ball((.0,0,-s.wr-.055),.058,wh,(.85,.75,1.35)),b.bar((0,0,-s.wr+.05),(0,0,-s.wr-.01),.047,wh,10)),s.E[n])
        if bat: z=-s.wr-.06; att(lambda b:(b.bar((0,0,z+.10),(0,0,z-.22),.017,mat("grip",(.03,.05,.20),.7),10),b.box((.004,0,z-.50),(.030,.108,.56),mat("willow",(.62,.45,.26),.45)),b.box((-.018,0,z-.55),(.03,.045,.42),mat("willow",(.62,.45,.26),.45))),s.E["far"])
    def sync(s):
        """Skin the body, then plant the lowest foot on the turf (plus any deliberate air time)."""
        M={n:e.matrix_world.copy() for n,e in s.E.items()}; A=min((M[n]@Vector((x,0,-s.h.len("shl","anl")-.075))).z for n in("shl","shr") for x in(-.06,.18)); dz=.255+s.air-A; s.root.location.z+=dz
        for m in M.values(): m.translation.z+=dz
        s.h.skin(M); s.hand=M["far"]@Vector((.02,0,-s.wr-.10))
    def pose(s,x,y,yaw,z=0,lean=0,**a):
        s.air=max(0,z); s.root.location=(x,y,z+.25); s.root.rotation_euler[2]=yaw; s.sp.rotation_euler[1]=lean
        for k,o in s.L.items(): v=a.get(k,0); o.rotation_euler=(v if isinstance(v,tuple) else (0,-v,0))
    def run(s,x,y,yaw,ph,amp=1.):
        q=math.sin(ph); s.pose(x,y,yaw,.05*abs(math.cos(ph))*amp,.16*amp,thl=.85*q*amp,thr=-.85*q*amp,shl=-(.35+.75*max(0,-q))*amp,shr=-(.35+.75*max(0,q))*amp,ual=-.8*q*amp,uar=.8*q*amp,fal=1.3*amp+.12,far=1.3*amp+.12)
    def ready(s,x,y,yaw,ph=0): s.pose(x,y,yaw,-.10+.015*math.sin(ph),.55,thl=.55,thr=.55,shl=-.75,shr=-.75,ual=(-.30,-.75,0),uar=(.30,-.75,0),fal=.5,far=.5)
lerp=lambda a,b,t:a+(b-a)*min(1,max(0,t))
class Match:
    CYC=7.0
    def __init__(s,c):
        s.c=c; blue=("blue",(.012,.085,.50)); bt=("bluet",(.010,.055,.34)); yel=("yel",(.70,.47,.02)); yt=("yelt",(.03,.15,.06)); wh=("ump",(.72,.72,.70)); dk=("umpt",(.015,.015,.02)); sk=[mat("skin%d"%i,k,.5) for i,k in enumerate(SKIN)]; rng=np.random.default_rng(3)
        s.bowl=Player(blue,bt,sk[0]); s.keep=Player(blue,bt,sk[1],helmet=True,pads=True); s.bat=Player(yel,yt,sk[2],helmet=True,bat=True,pads=True,cap=yt); s.non=Player(yel,yt,sk[0],helmet=True,bat=True,pads=True,cap=yt); s.u1=Player(wh,dk,sk[1],cap=wh); s.u2=Player(wh,dk,sk[2],cap=wh)
        s.fp=[(-4,13.5),(24,14),(-26,6),(28,-10),(-22,-22),(9,-34),(-48,38),(52,34),(-62,-12)]; s.f=[Player(blue,bt,sk[i%3]) for i in range(len(s.fp))]
        q=B(); wd=mat("stump",(.75,.55,.25),.5)
        for y in(-10.06,10.06):
            for x in(-.115,0,.115): q.bar((x,y,.25),(x,y,.97),.019,wd,8)
            q.box((0,y,.985),(.24,.02,.02),wd)
        q.done("stumps"); q=B(); q.ball((0,0,0),.055,mat("ball",(.75,.75,.72),.4)); s.ball=q.done("ball",smooth=True)
        # spectators in every seat row (aisles kept clear)
        kit=mat("fan",(1,1,1),.8); n=NT(kit); b=n.n["Principled BSDF"]; r=n.add("ShaderNodeObjectInfo").outputs["Random"]
        def pick(ramp,sr):
            cr=n.add("ShaderNodeValToRGB",inp={0:sr}); e=cr.color_ramp; e.interpolation="CONSTANT"; e.elements[0].color=(*ramp[0][1],1); e.elements[1].position=ramp[1][0]; e.elements[1].color=(*ramp[1][1],1)
            for p,k in ramp[2:]: x=e.elements.new(p); x.color=(*k,1)
            return cr.outputs[0]
        n.l(pick([(0,(.012,.075,.42)),(.52,(.02,.14,.55)),(.64,(.70,.68,.64)),(.76,(.70,.22,.02)),(.83,(.40,.03,.03)),(.88,(.03,.03,.035)),(.93,(.55,.42,.05)),(.97,(.05,.25,.10))],r),b.inputs["Base Color"])
        sm=mat("fskin",(1,1,1),.6); n=NT(sm); b=n.n["Principled BSDF"]; n.l(pick([(0,SKIN[0]),(.35,SKIN[1]),(.75,SKIN[2])],n.m("FRACT",n.m("MULTIPLY",n.add("ShaderNodeObjectInfo").outputs["Random"],13.7))),b.inputs["Base Color"]); hr=mat("hair",(.012,.010,.009),.7); lg=mat("fleg",(.05,.055,.09),.8)
        def fan(up):
            q=B(); q.bar((0,0,.38),(0,0,.88),.17,kit,8,.20); q.ball((0,0,.92),.19,kit,(.7,1.05,.5),1); q.ball((.01,0,1.13),.105,sm,(1,.9,1.2),2); q.ball((-.02,0,1.17),.112,hr,(1,.95,1.05),1); q.bar((.02,.09,.40),(.42,.10,.42),.075,lg,6); q.bar((.02,-.09,.40),(.42,-.10,.42),.075,lg,6)
            for y in(-.23,.23): (q.bar((0,y,.84),(.10,y*1.5,1.12),.05,kit,6),q.bar((.10,y*1.5,1.12),(.10,y*1.3,1.42),.04,sm,6)) if up else (q.bar((0,y,.84),(.12,y*1.1,.60),.05,kit,6),q.bar((.12,y*1.1,.60),(.34,y*.6,.58),.04,sm,6))
            return q.done("fan_up" if up else "fan",smooth=True)
        NG=10; s.G=[[] for _ in range(NG)]; P=[]
        for a0,b0,z0,rows,dr,dz in((94,86,2.0,32,.82,.44),(94+32*.82-1.7,86+32*.82-1.7,2.0+31*.44+4.9,36,.80,.62)):
            for i in range(rows):
                a,b_=a0+(i+.42)*dr,b0+(i+.42)*dr; m=int(2*math.pi*math.sqrt((a*a+b_*b_)/2)/.62); t=np.arange(m)*2*math.pi/m; t=t[(rng.random(m)<.93)&(((np.where(t>math.pi,t-2*math.pi,t)*52/(2*math.pi))%1)>.07)]
                for u in t: P.append((a*math.cos(u),b_*math.sin(u),z0+i*dz-.02,math.atan2(-b_*math.sin(u),-a*math.cos(u))+rng.normal(0,.15),rng.uniform(.92,1.1)))
        g=rng.integers(0,NG,len(P)); print("CROWD",len(P)); s.pr=[]
        for k in range(NG): s.pr.append(c.scatter(f"crowd{k}",fan(k%3==0),[P[i] for i in np.where(g==k)[0]]))
        # tricolours in the stands
        s.fl=[]; fm=[mat("saf",(.85,.20,.02),.7),mat("wht",(.85,.85,.85),.7),mat("grn",(.015,.22,.03),.7)]; q=B()
        for i,m in enumerate(fm[::-1]): v=[q.bm.verts.new(p) for p in((0,0,1.5+i*.27),(0,.0,1.77+i*.27),(0,1.15,1.80+i*.27),(0,1.15,1.53+i*.27))]; q.bm.faces.new(v); q._m(v,m)
        q.bar((0,0,.9),(0,0,2.35),.02,wd,5); idx=rng.choice(len(P),420,replace=False); s.fpts=np.array([P[i] for i in idx]); s.fpar=c.scatter("flags",q.done("flag"),[tuple(p) for p in s.fpts]); s.update(0)
    def update(s,t,pan=None):
        """pan=(seconds since impact, impact point, run-to point): play stops and everybody runs"""
        T=(t+1.2)%s.CYC; H=math.pi/2; rel,hit=2.6,3.12
        # bowler: run-up, delivery stride, follow-through (bowls toward +y)
        if T<rel-.35: y=lerp(-31,-11.6,T/(rel-.35)); s.bowl.run(-.9,y,H,T*13.5)
        elif T<rel+.25: k=(T-rel+.35)/.6; s.bowl.pose(-.9,lerp(-11.6,-8.3,k),H,.18*math.sin(math.pi*min(1,k*1.6)) if k<.62 else 0,lerp(-.25,.75,k),thl=lerp(.9,.15,k),shl=-.1,thr=lerp(-.4,-.7,k),shr=-.7,uar=lerp(-2.6,-6.6,k)+2*math.pi,far=.05,ual=lerp(2.6,-.4,k),fal=.3)
        else: k=T-rel-.25; s.bowl.run(-.9-.25*min(k,2),lerp(-8.3,-4.0,k/1.4),H,k*9,max(.0,1-k*.55))
        ang=lerp(-1.1,2.2,(T-hit+.20)/.30) if T<hit+1.3 else lerp(2.2,-.35,(T-hit-1.3)/.8); 
        s.bat.pose(-.55,8.7,-H+.95,-.06,.32,thl=.40,thr=-.12,shl=-.45,shr=-.30,ual=(-.36,-ang*.8-.12,0),uar=(.27,-ang*.8,0),fal=.42,far=.35)
        rr=max(0,T-hit-.35); s.non.run(1.3,lerp(-8.6,-4,rr/1.2),H,rr*11,1 if 0<rr<1.2 else .12); s.keep.ready(.4,13.8,-H,T); s.u1.pose(.9,-11.9,H,uar=.15,ual=.15); s.u2.pose(-20,8.6,0,ual=.15,uar=.15)
        e=Vector((-66,-30,.35)); 
        for i,(p,(x,y)) in enumerate(zip(s.f,s.fp)):
            if i==8 and T>hit+.25: k=(T-hit-.25)/2.4; a=math.atan2(-30-y,-66-x); p.run(lerp(x,-66,k),lerp(y,-30,k),a,T*12,1 if k<1 else .15)
            elif T<hit: w=min(1,T/rel); p.run(x-.03*x*w,y-.03*y*w,math.atan2(9-y,-x),T*4+i,.25)
            else: p.ready(x*.97,y*.97,math.atan2((-30-y),(-66-x)),T+i)
        if T<rel: b=Vector((-.6,s.bowl.root.location.y+.3,1.5)); b.z=2.35 if T>rel-.1 else 1.3
        elif T<hit: k=(T-rel)/(hit-rel); b=Vector((-.72,-9.35,2.25)).lerp(Vector((-.45,8.2,.95)),k); b.z=2.3-1.95*k/.72 if k<.72 else .35+.7*(k-.72)/.28
        else: k=min(1,(T-hit)/2.5); b=Vector((-.45,8.2,.9)).lerp(e,k); b.z+=17*4*k*(1-k)*.7
        s.ball.location=b
        PL=[s.bowl,s.keep,s.bat,s.non,s.u1,s.u2,*s.f]
        if pan and pan[0]>0:
            I,go=Vector(pan[1]),Vector(pan[2])
            for i,q_ in enumerate(PL):
                w=.18+.05*((i*7)%6); a=pan[0]-w
                if a<=0: continue
                o=q_.root.location; away=(o-I); away.z=0; far=away.length; g=go+Vector((((i*37)%17-8)*1.5,0,0))-o; g.z=0; d=(away.normalized()*(1.4 if far<32 else .55)+g.normalized()).normalized(); v=5.2+.35*((i*5)%4); r=v*(a-.35*(1-math.exp(-a/.35))); q_.run(o.x+d.x*r,o.y+d.y*r,math.atan2(d.y,d.x),a*v*2.0+i,1.08)
        ex=min(1,max(0,(T-hit-.25)/.4))*(1-min(1,max(0,(T-hit-2.7)/1.0)))       # crowd erupts on the shot
        for k,p in enumerate(s.pr): p.location.z=(.04*abs(math.sin(t*3.1+k*1.7))+(0 if pan and pan[0]>0 else ex*.42*abs(math.sin(t*8.2+k*1.3))))
        for k,p in enumerate(s.pr): a=max(0,(pan[0] if pan else 0)-.4); p.rotation_euler[2]=(1 if k%2 else -1)*(.012+.004*(k%4))*(a-.5*(1-math.exp(-a/.5))) ; p.location.z+=(.10*abs(math.sin(t*(9+k%3)+k)) if a>0 else 0)      # spectators stream along the rows
        q=s.fpts.copy(); q[:,3]+=.55*np.sin(t*5+np.arange(len(q))); s.fpar.data.vertices.foreach_set("co",s.c.quads(q).astype(np.float32).ravel()); s.fpar.data.update()
        bpy.context.view_layer.update()
        for p in[s.bowl,s.keep,s.bat,s.non,s.u1,s.u2,*s.f]: p.sync()
        if T<rel: s.ball.location=s.bowl.hand
