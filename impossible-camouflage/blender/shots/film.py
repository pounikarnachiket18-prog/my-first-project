"""All shots of The Impossible Camouflage, each an independent scene.
usage: film.py <shot> <outdir> <f0> <f1|-1> <step> [w h spp threads]   |   film.py list"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS=[('a1',2.8),('a2',3.0),('a3',2.2),('b1',4.0),('b2',3.0),('b3',3.0),('c1',3.6),('c2',2.4),('c3',3.4),('d1',2.6),('d2',4.4),('e1',3.4),('e2',2.2),('e3',2.4),('f1',3.2),('f2',5.0),('f3',2.4),('g1',4.0),('g2',2.6),('h1',3.0),('h2',3.0),('h3',2.4),('h4',4.0),('i1',2.6),('i2',2.6),('i3',3.2),('j1',3.2),('j2',2.8),('j3',4.0),('j4',4.2),('a4',2.7),('c4',3.0),('e0',2.0),('k1',6.0)]
if sys.argv[1]=='list': [print(n,round(d*30)) for n,d in SHOTS]; sys.exit()
from lib.core import *; from lib import refisland as RF, ship as S, props as P, nature as N; from lib.stage import *; from lib.setpieces import *; from lib.people import cast
D=S.deckz; V3=lambda *a: Vector(a)
def cams(lens=30,loc=(0,0,10),tgt=(0,1,10),dof=None): return camera(loc,tgt,lens,dof,4.)
def island(): RF.v_island(); RF.far_islets(); RF.sea()
def lerp(a,b,k): return Vector(a).lerp(Vector(b),k)
def deckship(pos=(2,-105),yaw=84,isl=True,**k):
    if isl: island()
    else: RF.sea(); RF.far_islets()
    s=Ship(pos,yaw,**k); c=cams(); c.parent=s.root; return s,c
def say(p,t,a,b,rest,look=(0,0),seed=1,mouth='talk'): face(p,mouth if a<t<b and (t*6.5)%1.6<.95 else rest,look,blinks(t,seed))
def flyer(z=36,s=1.5): g=N.plane((0,0,z),(0,0,0),s); return g
def unhatch(s):   # clear the grating that sits between camera and cast
    for o in s.root.children:
        if o.type=='MESH' and o.data.vertices and not o.name.startswith(('sail','jib')):
            c=sum((Vector(q) for q in o.bound_box),Vector())/8+o.location
            if (2.4<c.x<5.4 or -3.7<c.x<-1.7) and abs(c.y)<.95 and D(c.x)-.1<c.z<D(c.x)+.6 and max(o.dimensions)<3: o.hide_render=True
def flight(sc):   # the patrol is always three planes
    return [flyer(30,sc) for _ in range(3)]
def orbit(gs,t,c,r,z,a0,w,gap=.62,bank=34):   # three planes circling in line, banked into the turn
    for i,g in enumerate(gs):
        a=a0+w*t-gap*i; g.location=(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z+2.2*i+.5*math.sin(t*1.3+i*2)); g.rotation_euler=(0,R(bank+3*math.sin(t*1.7+i)),a+math.pi); spin(g,t+i*.3)
def spin(g,t):
    for o in g.children_recursive:
        if o.name.startswith('prop'): o.rotation_euler=(0,t*41,0)
def a1():
    day(); s,c=deckship(); cr=[crew(s,n,x,y,-90,e) for n,x,y,e in (('captain',6.6,-.05,'stern'),('sailor_mack',7.7,-.95,'smirk'),('sailor_ben',7.8,.9,'calm'),('sailor_joe',8.9,-1.75,'happy'),('sailor_eli',8.9,1.75,'calm'))]; p=Pops(s.root); rs=random.Random(3); unhatch(s)
    for i in range(46):
        x=rs.uniform(7.6,11.5); y=rs.uniform(-3.4,3.4); 
        if x<9.3 and abs(y)<1.0: x+=2
        p.add(rs.choice([6,7,8,6,14]),(x,y,D(x)+.15+rs.random()*(x-7)*.45),rs.uniform(.55,.95),1.35+rs.random()*.5)
    for y in (-2.5,2.3,-1.1,1.0): p.add(rs.choice([0,2,3]),(10.8+rs.random(),y,D(11)),rs.uniform(.42,.55),1.5+rs.random()*.35)
    def f(t):
        s.at((2,-105+2.4*t),t); p.at(t)
        for i,q in enumerate(cr): idle(q,t,i*2.1); face(q,q.k and (['stern','smirk','calm','happy','calm'][i] if t<1.4 else ['smirk','happy','shock','cheer','happy'][i]),(0,0),blinks(t,i))
        q=ease(t,0,2.8); aim(c,lerp((3.2,.0,D(4)+1.15),(2.5,.0,D(4)+1.45),q),V3(7.2,0,D(7)+1.10)); c.data.lens=24
    return f
def a2():
    day(); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True); s.wake.hide_render=True; c=cams(36); G=flight(1.12)
    def f(t):
        s.at(RF.BERTH,t,.25); q=ease(t,-.5,3.4); aim(c,lerp((4,-34,60),(2,-42,84),q),V3(-11,-5,0)); k=(t-.05)/2.9; d=V3(.853,.522,0); n=V3(-.522,.853,0)
        for i,(g,(b,l)) in enumerate(zip(G,((0,2),(8,10.4),(8,-6.4)))): g.location=lerp((-34,-35.5,24),(36,7.3,24),k)-d*b+n*l+V3(0,0,.5*math.sin(t*2.2+i*2)); g.rotation_euler=(0,R(5*math.sin(t*2+i)),R(121.5)); spin(g,t+i*.3)
    return f
def a3():
    day(22); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True,wilt=.001); s.wake.hide_render=True; c=cams(37)
    def f(t): s.at(RF.BERTH,t,.25); RF.set_wilt(.001,ease(t,.2,1.5)); q=ease(t,0,2.4); aim(c,lerp((24,-46,27),(17,-37,21),q),V3(-11,-3,4.2))
    return f
def b1():
    day(); RF.far_islets(); RF.islet([(70,30,95,60,20,15)],[(82,45,15,16)],12,2.,dens=.9); RF.sea(); s=Ship((0,-60),84); c=cams(34); cr=[crew(s,*a) for a in (('captain',-13.8,-.9,-60),('sailor_mack',-3.5,-2.6,-20),('sailor_joe',5,-2.9,20),('sailor_sam',12.5,-2,0),('sailor_gus',-6.2,2.3,60))]
    def f(t): y=-60+5.5*t; s.at((.4*t,y),t); q=ease(t,-.6,4.2); aim(c,lerp((64,-150,74),(54,-112,16),q)+V3(0,5.5*t,0),V3(1,y+3,lerp((0,0,4),(0,0,9),q).z))
    return f
def b2():
    day(); s,c=deckship(isl=True); unhatch(s); eli=crew(s,'sailor_eli',6,1.2,180,'happy'); joe=crew(s,'sailor_joe',8.6,1.25,-60); gus=crew(s,'sailor_gus',6.5,-1.35,-70,'calm'); sam=crew(s,'sailor_sam',9.9,-2.3,-90,'happy'); logo_crate(s.root,(8.9,-.95,D(8.9)),.85,-98)
    def f(t):
        s.at((2,-125+2.4*t),t); pl=.5+.5*math.sin(t*3.6); idle(joe,t,7,hl=(-.10,-.34+.14*pl,.92+.06*pl),hr=(.10,-.42+.18*pl,1.08-.05*pl),bob=0) if False else joe.pose(hl=(-.10,-.34+.14*pl,.92+.06*pl),hr=(.10,-.42+.18*pl,1.08-.05*pl),bob=-.03*pl,lean=(-6*pl,0,0)); face(joe,'stern',(0,0),blinks(t,1))
        walk(eli,t,(7.6,-2.3),180,1.0,.46); face(eli,'happy',(0,0),blinks(t,4)); sw=math.sin(t*4.2); gus.pose(hl=(-.12+.10*sw,-.36,.62),hr=(.14+.10*sw,-.38,.70),bob=-.05,lean=(12,0,5*sw)); face(gus,'smirk',(0,-.5),blinks(t,2)); idle(sam,t,3,hr=(.36,-.1,1.35+.08*math.sin(t*6))); face(sam,'cheer' if t>1 else 'happy',(0,0),blinks(t,5))
        bpy.context.view_layer.update(); a=joe.root.matrix_world@joe.hands['r']; rope(a,s.root.matrix_world@V3(10.3,.45,D(10.3)+3.4)); q=ease(t,-.3,3.3); aim(c,lerp((2.2,-.7,D(3)+1.9),(2.9,.35,D(3)+1.45),q),V3(7.2,.0,D(7)+.92)); c.data.lens=25
    return f
def b3():
    day(); s,c=deckship(isl=False,pos=(0,-150)); x=-5.9; unhatch(s); cp=crew(s,'captain',x,-.1,84,'stern'); nv=crew(s,'navigator',x-1.6,1.15,96,'calm'); bn=crew(s,'sailor_ben',x-1.7,-1.35,76,'calm'); P.spyglass(cp,'r',(.35,-.6,.8))
    def f(t): s.at((0,-150+3*t),t); k=ease(t,1.1,1.8); idle(cp,t,1,hl=(-.36,-.02,.66),hr=mixv((.30,-.26,.92),(.24,-.30,1.02),k),head=(0,0,-22+22*k)); face(cp,'stern' if t<2 else 'smirk',(0,0),blinks(t,2)); idle(nv,t,4,hr=(.3,-.25,.85)); face(nv,'calm',(0,0),blinks(t,5)); idle(bn,t,6); q=ease(t,0,3); aim(c,lerp((x+4.6,-1.0,D(x)+.95),(x+3.0,-.35,D(x)+1.25),q),V3(x,-.06,D(x)+1.18)); c.data.lens=33
    return f
def warroom(lead='jp_commander'):
    sky('#28344f','#8a6a6a',.6,.10); set_haze(1e6); P.command_room(); area((-1.6,-3.2,3.0),(0,.6,1.1),2.2,130,'#7fa6d8'); area((0,-2.8,1.6),(0,.9,1.35),1.6,48,'#ffd9b0'); return [cast('jp_commander','stern'),cast('jp_officer','talk'),cast('jp_scout','calm')]
def c1():
    a,b,d=warroom(); c=cams(31)
    def f(t):
        k=ease(t,.5,1.2)-ease(t,2.7,3.3); idle(a,t,1,hr=mixv((.20,-.50,.97),(-.12,-.56,.95),k),hl=(-.40,-.05,.66),head=(5,0,4-14*k)); a.place((-.12,.95,0),0); say(a,t,.7,2.9,'stern',(-.3*k,-.6),1); idle(b,t,3,hl=(-.30,-.30,.98),hr=(.32,-.05,.62),head=(0,0,-8)); b.place((1.02,.98,0),-22); face(b,'calm',(-.8,-.3),blinks(t,4)); idle(d,t,6,hr=(.28,-.32,.95),head=(0,0,8)); d.place((-1.10,1.0,0),20); face(d,'stern',(.8,-.4),blinks(t,6)); q=ease(t,-.3,4); aim(c,lerp((.55,-3.75,2.2),(-.05,-2.75,1.75),q),V3(0,.6,1.32))
    return f
def c2():
    a,b,d=warroom(); c=cams(34); tk=[o for o in bpy.data.objects if o.name.startswith('tok') and o.type=='EMPTY']; red=[(o,o.location.copy()) for o in tk[:3]]
    for p,x in ((a,-.12),(b,1.02),(d,-1.1)): p.pose(hr=(.2,-.4,.95)); p.place((x,.98,0),0)
    def f(t):
        for i,(o,l) in enumerate(red): q=ease(t,.2+.15*i,1.9+.15*i); o.location=l.lerp(V3(.0+.07*(i%2),.03-.17*i,l.z),q); o.rotation_euler=(0,0,R(200)*q*0+3.4)
        e=ease(t,0,2.6); aim(c,lerp((.35,-1.75,2.35),(.02,-1.05,1.75),e),V3(.02,-.12,.87))
    return f
def c3():
    m=PacMap(); c=cams(34)
    def f(t): p=m.at(.10+.10*ease(t,0,1.),t); q=ease(t,.7,3.2); aim(c,lerp((-4.3,-3.9,4.4),(4.5,-.75,4.3),q),lerp((-4.4,-.9,0),(4.65,1.15,0),q)); m.end.scale=[1+.5*max(0,math.sin((t-2.2)*6))*(t>2.2)]*3
    return f
def d1():
    day(); s,c=deckship(); e=crew(s,'sailor_eli',16.4,1.35,84,'calm'); sp=P.spyglass(e,'r',(-.05,-1,.02))
    def f(t):
        s.at((2,-120+2.4*t),t); k=ease(t,1.15,1.45); idle(e,t,2,hr=mixv((.12,-.42,1.42),(.40,-.25,.95),k),hl=mixv((-.14,-.40,1.38),(-.52,-.10,1.70),k)); sp.location=e.hands['r']+V3(0,-.012,.03); face(e,'shock' if 1.2<t<1.8 else ('cheer' if t>=1.8 else 'calm'),(0,.2),t<1.15 and False); q=ease(t,0,2.8); aim(c,lerp((19.15,1.62,D(16.6)+1.36),(18.75,1.5,D(16.6)+1.42),q),V3(16.4,1.35,D(16.4)+1.25)); c.data.lens=27
    return f
def d2():
    day(); island(); s=Ship((2,-120),84); c=cams(37); cr=[crew(s,*a) for a in (('captain',-10.2,-1.2,60),('sailor_mack',-5.5,2.6,150),('sailor_joe',1.5,-3,40),('sailor_eli',6,2.7,120),('sailor_sam',12,-1.5,60))]
    def f(t): q=t/4.4; e=ease(q,-.05,1.05); y=-118+13*t; s.at((1+.7*t,y),t,.8); aim(c,lerp((-34,-190,26),(14,-150,92),e),lerp((12,-84,8),(1,-14,2),e))
    return f
def two(): day(); s,c=deckship(); logo_crate(s.root,(8.7,-1.75,D(8.7)),.85,-100); return s,c
def e1():
    global HERO
    s,c=two(); cp=HERO=crew(s,'captain',7.2,-.1,-90,'stern'); sn=crew(s,'senior',8.5,1.0,-80,'calm'); P.spyglass(cp,'l',(-.2,-.5,.8))
    def f(t): s.at((2,-60),t,.5); k=ease(t,.7,1.05)-ease(t,2.7,3.2); idle(cp,t,1,hl=(-.30,-.24,.86),hr=mixv((.36,-.06,.64),(.80,-.10,1.36),k),head=(0,0,8*k)); say(cp,t,1.0,2.6,'stern',(.2,.1),2); idle(sn,t,5); face(sn,'calm' if t<2 else 'shock',(-.5,0),blinks(t,3)); q=ease(t,0,3.6); aim(c,lerp((3.9,.45,D(4)+1.0),(4.7,.15,D(4)+1.22),q),V3(7.2,-.05,D(7)+1.2)); c.data.lens=30
    return f
def e2():
    day(); s,c=deckship(); unhatch(s); b=crew(s,'sailor_ben',5.0,0,90,'shock'); m=crew(s,'sailor_mack',3.7,1.0,84,'calm'); j=crew(s,'sailor_joe',3.6,-1.05,96,'calm')
    def f(t): s.at((2,-60),t,.5); k=ease(t,.4,.7); idle(b,t,2,hr=mixv((.33,-.05,.6),(.40,-.28,1.0),k),hl=mixv((-.33,-.05,.6),(-.40,-.28,1.0),k),head=(0,8*k,0)); say(b,t,.6,1.6,'worry',(0,.1),2); idle(m,t,4); face(m,'shock' if t>1.1 else 'calm',(.4,0),blinks(t,5)); idle(j,t,7); face(j,'worry' if t>.8 else 'calm',(-.4,0),blinks(t,1)); q=ease(t,0,2.4); aim(c,lerp((8.0,.2,D(5)+1.2),(7.4,.05,D(5)+1.28),q),V3(5,0,D(5)+1.22)); c.data.lens=30
    return f
def e3():
    s,c=two(); cp=crew(s,'captain',7.2,0,-90,'stern')
    def f(t): s.at((2,-60),t,.5); idle(cp,t,1,head=(4*ease(t,.5,.8),0,0)); say(cp,t,.6,1.3,'stern' if t<1.5 else 'smirk',(0,.1),0); q=ease(t,0,2.2); aim(c,lerp((4.4,.1,D(5)+1.2),(5.35,.0,D(5)+1.38),q),V3(7.2,0,D(7)+1.33)); c.data.lens=30
    return f
def f1():
    sky('#3f86cc','#bfe0ea',.55,1.05,seed=3); sun(52,-28,6.4,'#fff0c4',.8); set_haze(60,'#b9d8a8'); jungle(); W=[(cast(n),x,y,b) for n,x,y,b in (('sailor_mack',-1.9,.15,8),('sailor_ben',-.55,-.55,0),('sailor_gus',.75,.2,2),('sailor_sam',2.1,-.45,8))]; B=[]
    for p,x,y,b in W: o=P.branch_in_hands(p,'r',.62 if b else .7); B.append(o)
    kit=sorted(RF.kit().objects,key=lambda q:q.name)
    for i,(p,x,y,b) in enumerate(W):
        o=inst(kit[2],(.36,-.42,.80),(R(-62),0,(0,1.3,2.6,.7)[i]),(.29,.27,.3,.28)[i],p.root)
    c=cams(30)
    def f(t):
        for i,((p,x,y,b),o) in enumerate(zip(W,B)): walk(p,t,(x-2.2,y),90,1.15,.48,carry=((-.16,-.30,.98),(.20,-.28,1.02)),phase=i*.27,ground=lambda q:0); face(p,['happy','cheer','stern','happy'][i],(0,0),blinks(t,i)); o.location=(.05,-.34,.60)
        aim(c,V3(2.7+1.15*t,-3.3,1.0),V3(-.75+1.15*t,.05,1.22)); c.data.lens=28
    return f
def f2():
    day(22); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True,on=False); g=RF.growable(s.leaves); s.wake.hide_render=True; c=cams(36); cr=[crew(s,n,x,y,a,'happy') for n,x,y,a in (('sailor_mack',-15,-1.5,20),('sailor_ben',-4,-2.4,0),('sailor_joe',4.5,-2.5,30),('sailor_eli',11.5,-1.8,-20))]
    def f(t):
        s.at(RF.BERTH,t,.25); fr=-27+56*(ease(t,.5,4.5)*.4+.6*min(1,max(0,(t-.5)/4))); g.default_value=fr
        for i,p in enumerate(cr): idle(p,t*2.2,i,hr=(.36,-.2,1.1+.3*math.sin(t*9+i)),hl=(-.34,-.25,.9)); p.root.scale=[max(.001,p.scale*(1-ease(fr,p.root.location.x+1,p.root.location.x+3)))]*3
        q=ease(t,0,5); aim(c,lerp((16,-54,17),(30,-44,40),q),V3(-12.5,-5,3.6))
    return f
def f3():
    day(); s,c=deckship(isl=True); x=2.4; y=-(S.half(x)*.9-1.35); p=Pops(s.root); rs=random.Random(8)
    for i in range(58): a=rs.uniform(-1.15,1.0); b=rs.uniform(-1.3,1.35); p.add(rs.choice([6,7,8,14]),(x+a,y+b,D(x)+rs.uniform(.1,1.0)*(1-abs(a)/2.4)),rs.uniform(.32,.50),.35+.9*rs.random()+.2*abs(a))
    m=crew(s,'sailor_mack',x+1.55,y+.75,-75,'happy'); br=P.branch_in_hands(m,'r',.55)
    def f(t): s.at((2,-60),t,.3); p.at(t); k=ease(t,.5,.9)-ease(t,1.2,1.6); idle(m,t,2,hr=mixv((.30,-.28,.9),(.20,-.48,.70),k),hl=(-.28,-.30,.85),lean=(10*k,0,0)) if False else m.pose(hr=mixv((.30,-.28,.9),(.20,-.48,.70),k),hl=(-.28,-.30,.85),lean=(12*k,0,0)); br.location=m.hands['r']+V3(0,-.03,-.12); face(m,'happy' if t<1.6 else 'cheer',(-.4,-.3),blinks(t,3)); q=ease(t,0,2.6); aim(c,lerp((x-2.2,y+3.3,D(x)+1.75),(x-1.6,y+3.7,D(x)+1.5),q),V3(x+.5,y+.35,D(x)+.80)); c.data.lens=26
    return f
def g1():
    day(); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True); s.wake.hide_render=True; c=cams(36); G=flight(1.25)
    def f(t): orbit(G,t,(-4,-22),30,30,-2.6,.55); s.at(RF.BERTH,t,.25); q=ease(t,-.4,4.2); aim(c,lerp((-6,-24,38),(8,-104,108),q),lerp((-12,-9,3),(-1,8,0),q))
    return f
def g2():
    day(22); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True); s.wake.hide_render=True; c=cams(34); G=flight(1.25)
    def f(t): orbit(G,t,(-36,22),21,33,-1.85,.55,.68); s.at(RF.BERTH,t,.3); q=ease(t,-.4,3); aim(c,lerp((36,-52,5.5),(24,-58,7.5),q),V3(-11,-6,6.2))
    return f
def h1():
    a,b,d=warroom(); c=cams(32); m=image_mat('photo',os.path.join(ROOT,'renders','style','camotop.png'),.6); wh=mat('photopaper','#efe8d8',.08,.8)
    for i,(x,y,r) in enumerate(((-.55,-.42,.2),(-.12,-.52,-.12),(.34,-.44,.1))): g=empty('ph',(x,y,.875+.004*i)); g.rotation_euler=(0,0,r); box((.36,.46,.006),(0,0,0),wh,parent=g); mesh('pp',[(-.155,-.2,.006),(.155,-.2,.006),(.155,.2,.006),(-.155,.2,.006)],[(0,1,2,3)],m,uv=[(0,.2),(1,.2),(1,.92),(0,.92)],parent=g)
    def f(t): k=ease(t,.9,1.3); idle(a,t,1,hr=mixv((.16,-.50,.97),(.20,-.16,1.50),k),hl=(-.40,-.05,.66),head=(6-4*k,6*k,0)); a.place((-.12,.95,0),0); face(a,'stern' if t<1 else 'worry',(0,-.8 if t<1.2 else .1),blinks(t,2)); idle(b,t,3,hl=(-.33,-.05,.62),hr=(.42,-.22,.95)); b.place((1.02,.98,0),-22); face(b,'worry',(-.7,-.1),blinks(t,4)); idle(d,t,6,hr=(.40,-.25,1.0),hl=(-.40,-.25,1.0)); d.place((-1.10,1.0,0),20); say(d,t,1.4,2.4,'worry',(.7,0),6); q=ease(t,0,3.2); aim(c,lerp((0,-2.3,2.5),(0,-2.75,1.75),q),lerp((0,-.1,.9),(0,.55,1.28),q))
    return f
def h2():
    day(22); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True); s.wake.hide_render=True; c=cams(30); G=flight(1.3)
    def f(t):
        s.at(RF.BERTH,t,.25); k=t/3; d=V3(.783,.622,0)
        for i,(g,(b,u)) in enumerate(zip(G,((0,0),(9.5,8.5),(18,-.5)))): g.location=lerp((-20,-29,25.5),(29,10,25.5),k)-d*b+V3(0,0,u+.4*math.sin(t*2+i*2)); g.rotation_euler=(R(2),R(-64+6*math.sin(t*1.6+i)),math.atan2(d.y,d.x)+math.pi/2); spin(g,t+i*.3); q=ease(t,0,3); aim(c,lerp((22,-54,9),(20,-56,10),q),lerp((-14,-4,17),(-7,-8,17),q))
    return f
def h3():
    night(); s,c=deckship(isl=True,on=True); cp=crew(s,'captain',-6.6,-.55,84,'calm'); z=D(-6)+1.75; ln=S.lantern(S.mats(),(-6.2,.62,z-.55),s.root,.62,True); tube([(-6.2,.62,z),(-6.2,.62,z+2.2)],.02,S.mats()['rope'] if 'rope' in S.mats() else None,6,s.root); l=bpy.data.lights.new('ln','POINT'); l.color=(1,.66,.30); l.shadow_soft_size=.15; lo=link(bpy.data.objects.new('ln',l),s.root); lo.location=(-5.95,.5,z-.35); lm=next(n for n in bpy.data.materials['lamp'].node_tree.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'); mo=area((-2.6,-3.2,D(-6)+4.6),(-6.4,-.2,D(-6)+1),1.6,0,'#7fa8f0'); mo.parent=s.root
    def paper(d):   # self-lit faces follow the lantern, so they do not glow in the dark
        for m in bpy.data.materials:
            nt=m.node_tree
            if nt and any(q.bl_idname=='ShaderNodeMixShader' for q in nt.nodes):
                for q in nt.nodes:
                    if q.bl_idname=='ShaderNodeEmission' and q.name!='Col' and any(k in m.name for k in ('paper','eyew','brow_','blush','scar')): q.inputs[1].default_value=d
    def f(t): s.at((2,-60),t,.4); on=1-ease(t,1.15,1.4); mo.data.energy=30+130*(1-on); fl=on*(1+.08*math.sin(t*23)+.05*math.sin(t*37)); l.energy=95*fl; lm.inputs['Emission Strength'].default_value=2.4*fl; k=ease(t,.6,1.1)-ease(t,1.5,1.9); idle(cp,t,1,hl=(-.33,-.08,.62),hr=mixv((.34,-.10,.66),(.50,-.42,1.12),k),head=(0,0,-10*k)); face(cp,'calm' if t<1.5 else 'smirk',(.6*k,.1),blinks(t,2)); paper(.22+.78*on); q=ease(t,0,2.6); aim(c,lerp((-3.0,-.3,D(-6)+1.3),(-3.35,-.2,D(-6)+1.32),q),V3(-6.5,-.05,D(-6)+1.2)); c.data.lens=29
    return f
def h4():
    night(); island(); s=Ship((0,-70),-80,disguise=True); c=cams(36)
    def f(t): y=-70-5.5*t; s.at((1.2*t,y),t,.8); q=ease(t,-.3,4.3); aim(c,lerp((44,-128,20),(34,-146,30),q),V3(1,y+4-6*q,4))
    return f
def i1():
    sky('#5f9fd0','#ffe2ac',.55,1.05,'#fff0d0',seed=2); sun(27,30,6.4,'#ffd890',.8); set_haze(700,'#f2d8a4'); island(); s=Ship((RF.BERTH[0],RF.BERTH[1]),RF.BERTH[2],disguise=True,wilt=.001); s.wake.hide_render=True; c=cams(38)
    def f(t): s.at(RF.BERTH,t,.25); RF.set_wilt(.001,.95*ease(t,.4,2.3)); q=ease(t,-.2,2.8); aim(c,lerp((18,-40,8),(8,-37,12),q),V3(-10,-5,6.0))
    return f
def i2():
    day(); s,c=deckship(isl=True); unhatch(s); b=crew(s,'sailor_ben',5.0,0,90,'worry'); o=crew(s,'sailor_gus',3.6,1.05,80,'worry'); br=P.branch_in_hands(b,'r',.6,1); p=Pops(s.root,1); rs=random.Random(4)
    for i in range(22): p.add(rs.choice([6,7,8,14]),(rs.uniform(1.6,3.2),rs.uniform(-2.8,2.8),D(3)+rs.uniform(0,.7)),rs.uniform(.5,.9),-1)
    lf=[inst(sorted(RF.kit(1).objects,key=lambda q:q.name)[6],(0,0,0),(0,0,0),.05,s.root) for _ in range(0)]
    def f(t): s.at((2,-60),t,.4); p.at(t); w=math.sin(t*9); b.pose(hr=(.38,-.24,1.22+.05*w),hl=(-.50,-.16,1.45+.08*w),bob=-.01,lean=(0,3*w,0),head=(0,5*w,0)); br.location=b.hands['r']+V3(0,-.03,-.12); face(b,'shock' if (t*6.5)%1.6<.9 and .3<t<2 else 'worry',(0,0),blinks(t,3)); idle(o,t,5,hl=(-.22,-.22,1.42),hr=(.22,-.22,1.42)); face(o,'shock',(0,0)); q=ease(t,0,2.6); aim(c,lerp((8.2,.35,D(5)+1.15),(7.5,.1,D(5)+1.25),q),V3(5,.05,D(5)+1.18)); c.data.lens=29
    return f
def i3():
    dusk(); s,c=deckship(isl=True); unhatch(s); m=crew(s,'sailor_mack',4,-1,180,'happy'); j=crew(s,'sailor_joe',8.6,1.2,-60,'happy'); br=P.branch_in_hands(m,'r',.62); a=Pops(s.root,1); g=Pops(s.root,0); rs=random.Random(6)
    for i in range(34):
        x=rs.uniform(7.6,10.6); y=rs.uniform(-3,2.9); z=D(x)+rs.uniform(.05,.35)*(x-6.6); k=rs.choice([6,7,8,14]); q=rs.uniform(.5,.85); tt=1.0+.35*(y+3)/2+.2*rs.random(); a.add(k,(x,y,z),q,-1,(0,0,i),tt); g.add(k,(x,y,z),q,tt+.12,(0,0,i))
    for y in (-2.4,-.9,1.6): a.add(0,(10.2,y,D(10)),.46,-1,(0,0,y),1.2+(y+3)*.17); g.add(3,(10.2,y,D(10)),.46,1.35+(y+3)*.17,(0,0,y))
    def f(t): s.at((2,-60),t,.4); a.at(t); g.at(t); walk(m,t,(6.4,-2.5),180,.95,.46,carry=((-.16,-.30,.98),(.20,-.28,1.02))); m.head.rotation_euler.z+=R(12+36*ease(t,.8,1.6)); br.location=(.02,-.34,.72); face(m,'happy',(0,0),blinks(t,1)); idle(j,t,3,hr=(.3,-.3,1.0+.2*math.sin(t*6))); j.place((7.2,1.5,D(7.2)),-110); face(j,'happy',(0,0),blinks(t,4)); q=ease(t,0,3.4); aim(c,lerp((2.6,.6,D(3)+1.6),(3.1,-.1,D(3)+1.4),q),V3(8,-.05,D(8)+.95)); c.data.lens=25
    return f
def j1():
    m=PacMap(); c=cams(34)
    def f(t): p=m.at(.16+.84*ease(t,.1,2.9),t); q=ease(t,0,3); aim(c,lerp((-3.2,-3.4,5.6),(4.4,-1.0,4.3),q),lerp((-3.4,-.5,0),(4.6,1.1,0),q))
    return f
def j2():
    day(48); RF.sea(); s=Ship((0,-60),84); c=cams(32); cr=[crew(s,*a) for a in (('captain',14.6,-.3,40,'happy'),('sailor_ben',12.6,-1.7,20,'cheer'),('sailor_mack',9.5,-2.4,10,'cheer'),('sailor_joe',5.5,-2.7,10,'cheer'))]
    def f(t):
        y=-60+7*t; s.at((.5*t,y),t,1.3)
        for i,p in enumerate(cr[1:]): idle(p,t,i,hr=(.36,-.05,1.45+.1*math.sin(t*8+i)),hl=(-.36,-.05,1.42+.1*math.sin(t*8+i+1)))
        q=ease(t,-.2,3); aim(c,lerp((26,-24,3.5),(18,-14,6),q)+V3(.5*t,7*t,0),V3(1,y+4,9.5))
    return f
def j3():
    dusk(); set_haze(1500,'#f3bd92'); america(); RF.sea(); s=Ship((0,20),88); c=cams(33); cr=[crew(s,*a) for a in (('captain',14.6,-.3,90),('sailor_ben',12.4,-1.7,90),('sailor_mack',6.5,-2.4,60))]
    def f(t): y=30+7*t; s.at((2,y),t,.8); q=ease(t,-.3,4.3); aim(c,lerp((-26,-46,9),(-12,-66,26),q),lerp((16,110,24),(2,150,32),q))
    return f
def j4():
    dusk(); set_haze(1500,'#f3bd92'); america(); RF.sea(); s=Ship((0,60),88); unhatch(s); c=cams(); c.parent=s.root; cp=crew(s,'captain',7.2,.40,-90,'happy'); pt,pl=potted_palm(s.root,(6.75,-.62,D(7)),.40); logo_crate(s.root,(8.5,-1.25,D(8.5)),.95,-96); l=area((3,1.5,8),(7,0,6),2,140,'#ffd9b0'); l.parent=s.root
    def f(t): s.at((0,60+2*t),t,.5); k=ease(t,.7,1.2); idle(cp,t,1,hr=mixv((.36,-.06,.64),(.52,-.14,1.02),k),hl=(-.34,-.06,.62),head=(0,7*k,14*k)); face(cp,'happy' if t<2.2 else 'cheer',(.7*k,-.1),blinks(t,2)); pl.rotation_euler=(R(3*math.sin(t*1.7)),R(2*math.sin(t*1.3)),.6); q=ease(t,.3,3.6); aim(c,lerp((4.35,.0,D(5)+1.25),(2.4,-.15,D(4)+1.65),q),V3(7.2,-.1,D(7)+1.18)); c.data.lens=28
    return f
def a4():   # "just one problem": the captain finds a dead branch in his island
    day(); s,c=deckship(isl=True); unhatch(s); cp=crew(s,'captain',5.0,0,90,'calm'); br=P.branch_in_hands(cp,'r',.62,1); p=Pops(s.root); w=Pops(s.root,1); rs=random.Random(12)
    for i in range(40): (w if i%5==0 else p).add(rs.choice([6,7,8,14]),(rs.uniform(1.2,3.3),rs.uniform(-3,3),D(3)+rs.uniform(0,.9)),rs.uniform(.55,.95),-1)
    def f(t): s.at((2,-60),t,.4); p.at(t); w.at(t); k=ease(t,.2,.8); idle(cp,t,1,hr=mixv((.34,-.10,.70),(.44,-.38,1.12),k),hl=(-.34,-.06,.62),head=(3*k,0,16*k)); br.location=cp.hands['r']+V3(0,-.03,-.12); br.rotation_euler=(R(18+4*math.sin(t*5)),R(8),.4+.5*math.sin(t*1.6)); face(cp,'calm' if t<.9 else 'worry',(.7*k,-.1),blinks(t,2)); q=ease(t,-.2,2.8); aim(c,lerp((8.1,.3,D(5)+1.2),(7.3,.12,D(5)+1.3),q),V3(5,.10,D(5)+1.20)); c.data.lens=29
    return f
def c4():   # three planes hunting over the open Pacific
    day(-30); RF.far_islets(); RF.islet([(60,150,40,26,9,20)],[(66,152,10,9)],7,2.,dens=.9); RF.sea(); G=flight(1.3); c=cams(32); d=V3(.5,-.866,0); n=V3(.866,.5,0)
    def f(t):
        o=V3(0,60,42)+d*(17*t)
        for i,(g,(b,l,u)) in enumerate(zip(G,((0,0,0),(8,-9.5,1.2),(9,9.5,-.8)))): g.location=o-d*b+n*l+V3(0,0,u+.45*math.sin(t*2.1+i*2)); g.rotation_euler=(R(1),R(6*math.sin(t*1.7+i)),math.atan2(d.y,d.x)+math.pi/2); spin(g,t+i*.3)
        q=ease(t,-.3,3.3); aim(c,o+lerp((26,-30,15),(-2,-36,19),q),o+V3(0,2,-3))
    return f
def e0():   # runs straight into e1: the captain looks at the jungle, then at his ship
    g=e1(); cp=HERO
    def f(t): g(t-2.0); k=ease(t,.75,1.25); cp.head.rotation_euler.z+=R(-34*(1-k)+20*k*(1-ease(t,1.6,2.0))); face(cp,'stern',(-.7*(1-k)+.6*k*(1-ease(t,1.6,2.)),.1),blinks(t,2))
    return f
def k1():   # sign-off: the potted palm on the Just Know It crate, home at sunset
    dusk(); set_haze(1500,'#f3bd92'); america(); RF.sea(); s=Ship((0,60),88); unhatch(s); c=cams(); c.parent=s.root; logo_crate(s.root,(7.1,.0,D(7.1)),1.05,-90); pt,pl=potted_palm(s.root,(7.15,.0,D(7.1)+1.05),.36); cp=crew(s,'captain',7.6,1.12,-84,'happy'); bn=crew(s,'sailor_ben',7.9,-1.15,-98,'happy'); l=area((2.6,1.5,8),(7,0,6),2,150,'#ffd9b0'); l.parent=s.root
    def f(t): s.at((0,68.4+2*t),t,.5); k=ease(t,3.0,3.5); idle(cp,t,1,hr=(.34,-.06,.62),hl=mixv((-.34,-.06,.62),(-.50,-.14,1.30+.07*math.sin(t*8)),k)); face(cp,'happy',(0,0),blinks(t,2)); idle(bn,t,4,hr=mixv((.34,-.05,.62),(.42,-.1,1.38+.08*math.sin(t*9)),k),hl=(-.33,-.05,.62)); face(bn,'happy' if t<3 else 'cheer',(0,0),blinks(t,5)); pl.rotation_euler=(R(3*math.sin(t*1.7)),R(2*math.sin(t*1.3)),.6); q=ease(t,-.5,5); aim(c,lerp((2.5,.25,D(4)+1.5),(3.35,.0,D(4)+1.35),q),V3(7.1,.0,D(7)+.98)); c.data.lens=27
    return f
what,out=sys.argv[1:3]; A0,A1,st=[int(x) for x in sys.argv[3:6]]; w,h,spp,th=[int(x) for x in (sys.argv[6:10] or (576,1024,5,2))]
n=round(dict(SHOTS)[what]*30); A1=n if A1<0 else min(A1,n)
if all(os.path.exists(f'{out}/{i:04d}.png') for i in range(A0,A1,st)): sys.exit()
reset(); shot=globals()[what](); run(shot,out,range(A0,A1,st),w,h,spp,th)
