"""CAMERA DIRECTION. Every entry replaces a shot's camera: low, close, something always between the lens and the subject, one motivated move per setup.
Each function gets the shot's own objects (N) and returns cam(t)->(position, look-at, lens mm, roll deg[, shake])."""
from fx import *
V=Vector; L=lambda a,b,k:a+(b-a)*k; lv=lambda a,b,k:V(a).lerp(V(b),k)
E=lambda k:(lambda k:k*k*(3-2*k))(min(1,max(0,k)))
CUTS=dict(dock=(4.0,8.4-41/24,11.9-41/24),breakup=(1.6,))
hand=lambda t,a=.05:V((a*math.sin(t*5.3),a*.6*math.sin(t*4.1+1),a*math.sin(t*7.7+2)))      # an operator breathing
bump=lambda t,T,a,d=2.6:shake(t,a*math.exp(-(t-T)*d)) if t>T else V((0,0,0))
D={}
def shot(f): D[f.__name__]=f; return f
def recam(sh,up,G):
    """run the shot as built, then put the camera where the director wants it (dock keeps its contact close-up and pull-back)"""
    if sh not in D or os.environ.get("OLDCAM"): return up
    N=dict(zip(up.__code__.co_freevars,[x.cell_contents for x in (up.__closure__ or ())])); f=D[sh](N,G); c=bpy.context.scene.camera; c.rotation_mode="QUATERNION"
    def go(t):
        up(t); r=f(t)
        if r: c.location=r[0]; c.data.lens=r[2]; aim(c,r[1],r[3])
    return go
# ---------------------------------------------------------------- SPACE
@shot
def dock(N,G):
    xf,cy,cz=G["ida"]()
    def f(t):
        if t<4: k=t/4; d=L(66,43,k); return V((xf-d-L(11.5,10.4,k),cy-L(3.9,3.4,k),cz+L(2.3,1.9,k))),V((xf-d+22,cy-L(.6,.9,k),cz+L(1.0,1.6,k))),25,L(-9,2,E(k))          # bolted to the hull, riding in
        if t<8.4-41/24: k=(t-4)/(4.4-41/24); d=L(25,12,k); return V((xf-.9,cy-L(1.9,1.5,k),cz+L(2.2,1.7,k))),V((xf-d-3,cy,cz-L(1.0,.2,k))),L(58,50,k),L(9,3,k)       # the station's view: it comes straight at us
    return f
@shot
def hero(N,G):
    def f(t): k=t/3.6; e=E(k)*.6+k*.4; return lv((-27,-50,5.5),(-31,-6,-1.0),e)+V((-7,0,9))*math.sin(math.pi*min(1,max(0,e))),lv((6,-8,1),(-2,16,-3.5),e),L(21,24,k),L(-14,5,E(k))      # skim the wings, find the modules
    return f
@shot
def asteroid(N,G):
    AW,D_=G["AW"],G["ADIR"]; r=D_.cross(V((0,0,1))).normalized(); R=bpy.data.objects["rockA"]
    def f(t): k=t/2.6; p=R.location; return p-D_*L(17,12.5,k)+r*L(9.5,7.5,E(k))+V((0,0,L(6.5,9.5,E(k))))+shake(t,.05*k),p+D_*60+r*L(-3,0,k)+V((0,0,L(-9,-6,k))),L(24,28,k),L(-13,3,E(k))
    return f
@shot
def strike(N,G):
    AT=G["AT"]
    def f(t): k=t/3.8; b=max(0,t-N["T2"]); return lv((-31,11.5,-6.5),(-37,8.5,-8.5),E(k))+bump(t,.85,.25,2)+bump(t,N["T2"],.75,1.7),lv((-10,34,4.5),(-1,29,.5),E((t-.45)/.9)),L(24,22,E(k)),L(14,-5,E(k))
    return f
@shot
def breakup(N,G):
    def f(t):
        if t<1.6: k=t/1.6; return lv((-31,-24,-13.5),(-35,-28,-12),k)+shake(t,.16),lv((2,3,-1.5),(3,1,2.5),E(k)),21,L(-10,4,E(k))      # inside the debris
        k=(t-1.6)/2.2; return lv((-66,-46,17),(-62,-58,2),E(k))+shake(t,.05),lv((2,2,-3),(4,2,-15),k),L(25,23,k),L(9,-4,E(k))            # the whole ship, in pieces, sinking
    return f
@shot
def reentry(N,G):
    def f(t): k=t/2.8; return lv((-6.5,29,-5.5),(-11,13.5,-3.0),E(k))+shake(t,.20),lv((1,-8,1.5),(3,-10,3),k)+shake(t+3,.28),L(27,23,k),L(-13,8,k)       # it is coming at the lens
    return f
@shot
def fanout(N,G):
    import film as F; tg=F.geo(19.6,73.6)
    def f(t): k=t/2.2; return lv((-900,-1500,900),(-100,-500,260),E(k)),tg+V((0,0,L(500,-300,k))),L(33,38,k),L(17,-5,E(k))
    return f
@shot
def nemo(N,G):
    c0=bpy.context.scene.camera; tg=N["tg"]
    def f(t): k=t/4.2; return lv((-1100,-900,-260),(300,700,-330),k),tg+V((0,0,L(-420,-520,k))),38,L(-9,2,E(k))
    return f
# ---------------------------------------------------------------- INDIA
@shot
def marine(N,G):
    LM,p0,h=N["LM"],N["p0"],N["h"]; n=V((-h.y,h.x,0)); gz=float(LM.CITY.z(p0.x,p0.y)); fly=N["fly"]
    def f(t): k=t/2.6; p=p0+h*L(0,7,k)+n*N.get("sd",0); p.z=gz+L(1.0,1.5,k); q=fly.pos(t); e=q-p; fw=e.dot(h); e=e+h*(max(fw,40)-fw); b=p+e.normalized()*60-V((0,0,13)); a=b; w=1.; return p+hand(t,.04),a.lerp(b,w),21,L(-4,5,E(k))
    return f
@shot
def sealink(N,G):
    def f(t): k=t/3.2; p=lv((-286,706,3.2),(-280,716,2.2),k)+V((0,0,.35*math.sin(t*2.1))); return p+bump(t,1.12,.55,1.8),(V((-150,900,46)).lerp(N["fly"].pos(min(t,.95)),.62)).lerp(V((-200,850,26)),E((t-.75)/.7)),24,L(-6,4,E(k))+1.5*math.sin(t*2.1)
    return f
@shot
def pune(N,G):
    LM,p0,h,n=N["LM"],N["p0"],N["h"],N["n"]; z=lambda p:float(LM.CITY.z(p.x,p.y))
    def f(t): k=t/2.6; p=p0+h*L(18,26,k)+n*1.5; p.z=z(p)+L(1.0,1.6,k); g=N["fly"].p1; q=N["fly"].pos(min(t,1.2)); w=E(t/1.1); return p+hand(t,.05)+bump(t,1.3,.42),(p+(q-p).normalized()*60-V((0,0,7))).lerp(p+(g-p).normalized()*60+V((0,0,11)),w),23,L(6,-5,E(k))
    return f
@shot
def crash(N,G):
    F,d,ST=N["F"],N["d"],N["ST"]
    def f(t): k=t/3.2; return F(ST+L(13.5,11.0,E(k)),L(1.9,1.55,k),0)+V((0,0,L(.75,1.05,k)))+hand(t,.05)+bump(t,.65,.16,3)+bump(t,1.58,.10,4),F(ST-8,L(.35,.7,k),0)+V((0,0,2.3)),31,L(8,-4,E(k))
    return f
@shot
def zeromile(N,G):
    def f(t): k=t/1.8; return lv((15.5,-9.5,1.0),(13.8,-8.2,.8),k)+hand(t,.05),lv((1,-.5,9.0),(0,1.0,12.5),E(k)),21,L(-7,4,E(k))
    return f
@shot
def delhi(N,G):
    x,y=1366.,-62.
    def f(t): k=t/3.2; return V((x+L(62,56,k),y-L(15,11,k),1.5))+hand(t,.05)+bump(t,1.95,.30,2.2),V((x-6,y+L(-1,-6,E(k)),L(40,27,E(t/1.5)))),22,L(-6,4,E(k))
    return f
@shot
def flee(N,G):
    x,y=1366.,-62.
    def f(t): k=t/2.6; return V((x+82.5+6.*k,y-4.0-.8*k,1.05))+hand(t,.09)+bump(t,1.03,.18,3),V((x+20,y-1.5,L(14.5,12.,k))),26,L(-7,5,E(k))+1.2*math.sin(t*5)
    return f
@shot
def match(N,G):
    """one unbroken move: out of the night sky, down over the roof, along the pitch behind the ball, up under the batter as the sky catches fire"""
    P=[(0,(-30,-330,520)),(.75,(-22,-150,190)),(1.35,(-7,-34,22)),(1.85,(-1.9,1.9,1.5)),(2.3,(-1.45,3.4,.55)),(3.3,(-1.25,3.9,.5))]; T=[(0,(0,20,0)),(.75,(0,12,0)),(1.35,(-.5,10,1)),(1.85,(-.7,9,1.5)),(2.3,(-1.45,9,2.5)),(3.3,(-1.65,9.3,3.3))]
    tt=np.linspace(-.1,3.4,351)
    def cr(K): return np.stack([__import__("scipy.interpolate",fromlist=["x"]).PchipInterpolator([a for a,_ in K],[b[i] for _,b in K],extrapolate=True)(tt) for i in range(3)],1)
    A,B=cr(P),cr(T); at=lambda M,t:V([float(np.interp(t,tt,M[:,i])) for i in range(3)])
    return lambda t:(at(A,t)+hand(t,.02),at(B,t),L(27,22,E(t/1.9)),L(-20,-7,E(t/1.9)))
@shot
def stadium(N,G):
    """from the stands, over people's heads: tight on the fireball, down with it, wide as it hits"""
    I,fly=N["I"],N["fly"]
    def f(t):
        q=fly.pos(min(t,1.75)); w=E((t-1.0)/.8); p=V((-24,-96.6,10.75))+V((0,0,.05*math.sin(t*6))); return p+hand(t,.05)+bump(t,2.07,.55,1.6),q.lerp(I+V((-6,0,17)),w)+V((0,0,-L(26,0,w)))*(1 if t<1.75 else 0 if w>=1 else 1),L(46,34,E(t/1.7)),L(9,-3,E(t/2))
    return f
