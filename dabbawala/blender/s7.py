from kit import *
from s5 import hexpts,CC
FONT=R+'/assets/fonts/Poppins-ExtraBold.ttf'
def txt(s,size,m,loc,rot,parent=None,ex=.02):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(FONT,check_existing=True);c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=ex;c.materials.append(m);return link('t',c,loc,rot,parent=parent)
def tower(loc,w,d,fl,col,sty,sign,dc):
    b=B();wl=mat('tw%d'%sty,col,.45,noise=3);gl=mat('glass',(.03,.10,.14),.08,.2,coat=1);tr=mat('trim',(.92,.88,.80),.5);fh=.62;H=fl*fh
    b.box((0,0,.2),(w+1,d+1,.4),tr,.06)
    if sty==0:
        for i in range(fl):b.box((0,0,.4+i*fh+.09),(w,d,.18),wl,.02);b.box((0,0,.4+i*fh+.4),(w-.2,d-.2,.46),gl)
        for x in(-w/2,-w/6,w/6,w/2):b.box((x,-d/2,.4+H/2),(.14,.16,H),wl)
    elif sty==1:
        b.box((0,0,.4+H/2),(w,d,H),wl,.05)
        for i in range(fl):
            for k in range(5):b.box((-w/2+w*(k+.5)/5,-d/2,.75+i*fh),(w/9,.08,.36),gl)
        b.box((0,0,.5+H),(w+.2,d+.2,.2),tr,.04)
    elif sty==2:
        b.lathe([(w/2,.4),(w/2,.4+H)],gl,40)
        for i in range(fl+1):b.lathe([(w/2+.07,.4+i*fh),(w/2+.07,.55+i*fh)],wl,40)
    else:
        b.box((0,0,.4+H/2),(w,d,H),gl,.05);b.box((0,.0,.4+H*.35),(w+.12,d+.12,.14),wl)
        for i in range(9):b.box((-w/2+w*i/8,-d/2,.4+H/2),(.07,.14,H),wl)
        b.box((0,0,.6+H),(w*.6,d*.6,.5),wl,.05)
    b.obj(loc=loc);m=mat('sg%d'%sty,dc,.4,coat=.5);B().box((0,0,0),(w*.95,.12,1.0),m,.03).obj(loc=(loc[0],loc[1]-d/2-.55,1.02));txt(sign,.85,mat('signw',(.95,.93,.88),.4,emit=.35),(loc[0],loc[1]-d/2-.63,1.0),(math.pi/2,0,0))
def build():
    F=Film(7);world(SKY,.8,rot=2.0);sun((.8,.25,-.4),3.4,(1,.88,.7),.02);r=random.Random(6)
    B().box((0,0,-.15),(120,120,.3),paving('plat',(.60,.54,.46))).obj()
    T=[((-2.75,8.6,0),3.0,2.4,9,(.62,.30,.16),1,'LIC',CC[0]),((2.9,8.6,0),3.0,3.0,11,(.88,.80,.66),2,'TA',CC[3]),((-3.35,.2,0),2.9,2.2,6,(.80,.55,.25),3,'NP',CC[1]),((3.35,.2,0),2.9,2.2,8,(.92,.88,.80),0,'EX',CC[2])]
    for a in T:tower(*a)
    # greenery + street furniture
    g=B();lf=mat('leaf',(.07,.24,.05),.7);tk=mat('trunk',(.14,.08,.05),.8)
    for x,y in((-7.6,3),(7.8,3.6),(-7.8,-4.5),(7.9,-4.8),(0,13),(-6.4,10),(6.6,11),(0,4.2)):
        g.lathe([(.14,0),(.1,1.6)],tk,8,(x,y,0))
        for k in range(16):
            a=r.uniform(0,TAU);q=r.uniform(0,.85);s=r.uniform(.4,.7);g.lathe([(.03,-s*.7),(s*.8,-s*.4),(s,.1),(s*.6,s*.6),(.03,s*.8)],lf,8,(x+q*math.cos(a),y+q*math.sin(a),1.9+r.uniform(0,1.1)))
    g.obj()
    n=28;P=hexpts(n,.86);sc=.74;cnt=[0]*4
    for j,p in enumerate(P):
        g=(3 if j==0 else r.randrange(4)) if j<1 else j%4;k=cnt[g];cnt[g]+=1;he=j==0;d=dabba((0,0,0),he,r);d.color=(*T[g][7],1);rz=d.rotation_euler.z;L=T[g][0]
        a=(p[0],p[1]-5.9,.02);e=(L[0]-1.25+(k%4)*.83,L[1]-T[g][2]/2-1.35-(k//4)*.8,.02);t0=.5+j*.135+ (0 if not he else 3.9)
        def fn(t,a=a,e=e,rz=rz,t0=t0,he=he):
            k=max(0,min(1,(t-t0)/.95));k2=k*k*(3-2*k);w=max(0,1-abs(t-t0-1.0)/.12)
            return hop(a,e,k2,.55),(0,0,rz+(TAU*k2)),(sc*(1+.07*w),sc*(1+.07*w),sc*(1-.12*w))
        F.move(d,fn)
    def cam(t):
        c=track([(0,(-2.2,-18.5,14.5,0,0,.8)),(4.4,(1.0,-17.6,13.2,0,.2,1.0)),(7,(4.3,-10.6,7.0,3.3,-1.0,1.1))],t);return c[:3],c[3:]
    F.cam(cam,37);return F
