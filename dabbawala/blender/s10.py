from city import *
def build():
    F=Film(10);world(STUDIO,.16,rot=.6,cam=(.006,.012,.018));P,RS=build_city(True,True)
    area((-60,-90,70),(0,0,-20),60,90000,(1,.8,.62));area((90,30,60),(0,0,-10),50,60000,(.45,.65,1))
    r=random.Random(5);gd=mat('gold',(1,.42,.08),.4,emit=2.2);rd=mat('hot',(1,.03,.015),.4,emit=2.5)
    hubs=[(END[0],END[1]),(TOW[0],TOW[1]),ll(72.838,18.94)[:2],ll(72.826,18.997)[:2],ll(72.865,19.065)[:2],ll(72.845,19.02)[:2]];n=0
    while n<150:
        x,y=r.uniform(-7,12),r.uniform(-14,21)
        if not inside(x,y,P):continue
        h=r.choice(hubs);d=math.hypot(x-h[0],y-h[1])
        if d<2.5:continue
        H=.5+d*r.uniform(.05,.17);mx=r.uniform(-.12,.12)*d
        pts=[(x+(h[0]-x)*k+mx*math.sin(math.pi*k),y+(h[1]-y)*k,.5+4*H*k*(1-k)*.7) for k in [i/20 for i in range(21)]]
        c=curve(pts,.035,gd,1);t0=r.uniform(0,4.2);F.prop(c.data,'bevel_factor_end',lambda t,t0=t0:max(.0001,seg(t,t0,t0+1.8)));n+=1
    curve([(a[0],a[1],.45) for a in RS],.11,rd,3)
    B().box((0,0,-1.0275*K-.5),(3000,3000,1),mat('fl',(.004,.03,.036),.28,coat=.4)).obj()
    def cam(t):
        c=track([(0,(-1,-27,9,-1.5,-9,0)),(3.2,(0,-38,24,.6,-3,0)),(5.2,(1.6,-78,62,1.8,0,-8)),(8.2,(2,-139,88,2,0,-27)),(10,(2,-146,91,2,0,-27))],t);return c[:3],c[3:]
    F.cam(cam,42);return F
