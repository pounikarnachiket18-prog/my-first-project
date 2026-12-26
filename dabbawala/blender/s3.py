from city import *
def build():
    F=Film(13);world(STUDIO,.75,rot=.6,cam=(.80,.66,.50));sun((.75,.35,0),2.6);P,RS=build_city()
    red=mat('route',(1,.035,.02),.3,emit=1.6);st=steel();V=RAIL[0];E=(END[0],END[1],.42)
    rt=curve([(a[0],a[1],.42) for a in RS],.12,red,3);u=lambda t:seg(t,3.1,5.4)
    F.prop(rt.data,'bevel_factor_end',lambda t:max(.0001,u(t)))
    RP=[(a[0],a[1],.5) for a in RS]
    # last mile: station -> tower
    W=[E,(E[0]+.15,E[1]-.6,.42),(TOW[0]+1.0,TOW[1]+.75,.42),(TOW[0]+.85,TOW[1]-.05,.42)];W=[tuple(Vector(W[0]).lerp(Vector(W[1]),i/6)) for i in range(6)]+[tuple(Vector(W[1]).lerp(Vector(W[2]),i/6)) for i in range(6)]+[W[2],W[3]]
    wk=curve(W,.09,red,3);w=lambda t:seg(t,5.9,7.5);F.prop(wk.data,'bevel_factor_end',lambda t:max(.0001,w(t)))
    # beacons
    def pulse(p,t0,R0=1.0):
        o=B().torus((0,0,0),1,.05,red,'z',40,8).obj(loc=p)
        F.move(o,lambda t:((p[0],p[1],p[2]),None,max(.001,R0*seg(t,t0,t0+.5)*(1+.12*math.sin((t-t0)*6)))))
    pulse((V[0],V[1],.5),.35);pulse((E[0],E[1],.5),5.2,.62)
    # the dabba itself rides the route
    d=dabba((0,0,0),True,rz=0)
    def dp(t):
        sc=1.25
        if t<3.1:p=(V[0],V[1],.42+7*(1-seg(t,.0,.75)));sc=1.35
        elif t<5.9:p=along(RP,u(t));sc=lerp(1.35,.62,seg(t,3.1,5.2))
        elif t<9.6:p=along(W,w(t));p=(p[0],p[1],.5);sc=lerp(.62,.42,seg(t,5.9,7.4))
        else:
            k=seg(t,9.7,10.7);a=along(W,1);p=(a[0]-.1*k,a[1],.5+k*(.35+11.5*.2-.5));sc=.42
        return p,(0,0,0),sc
    F.move(d,dp)
    # Express Towers grows
    b=B();wh=mat('tw',(.93,.90,.84),.4);gl=mat('tg',(.05,.10,.14),.12,.3,coat=1);fh=.2
    for i in range(17):
        b.box((0,0,.35+i*fh),(1.0,.72,.05),wh);b.box((0,0,.35+i*fh+.1),(.92,.64,.15),gl)
    for x in(-.5,.5):
        for y in(-.36,.36):b.box((x,y,.22+17*fh/2+.05),(.07,.07,17*fh),wh)
    b.box((0,0,.4+17*fh),(1.04,.76,.08),wh);b.box((.1,0,.55+17*fh),(.4,.3,.25),wh)
    tw=b.obj(loc=(TOW[0],TOW[1],0));F.move(tw,lambda t:((TOW[0],TOW[1],.0),None,(1,1,max(.02,seg(t,7.5,8.7)*(1+.05*math.sin(min(1,max(0,(t-8.1)/.7))*3.14))))))
    L=mat('floor12',(1,.45,.08),.4,emit=6);f=B().box((0,0,.35+11*fh+.1),(.98,.70,.16),L).obj()
    F.move(f,lambda t:((TOW[0],TOW[1],0),None,(1,1,1) if t>9.7 else .001))
    def cam(t):
        c=track([(0,(V[0]-.2,V[1]-9,9.5,V[0],V[1]+.6,.8)),(2.9,(V[0]+2,V[1]-7.2,7.2,V[0],V[1]+.4,.8)),(4.2,(1.5,-8,11,-1.,-1.0,.4)),(5.5,(E[0]+1.6,E[1]-4.6,8.2,E[0],E[1]+.1,.4)),(7.4,(TOW[0]+3.2,TOW[1]-4.6,6.4,TOW[0]+.3,TOW[1]+.5,.7)),(9.4,(TOW[0]+3.4,TOW[1]-6.2,3.6,TOW[0]+.35,TOW[1],1.9)),(10.9,(TOW[0]+3.0,TOW[1]-5.9,3.7,TOW[0]+.35,TOW[1],2.2)),(13,(1.5,-31,33,1.0,-4.4,0))],t)
        return c[:3],c[3:]
    F.cam(cam,42);return F
