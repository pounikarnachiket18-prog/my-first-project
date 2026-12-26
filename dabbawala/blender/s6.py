from kit import *
def build():
    F=Film(7);world(SKY,.9,rot=1.9);sun((.95,.15,-.35),3.6,(1,.88,.7),.02);r=random.Random(21);V=11
    cr=mat('cream',(.88,.70,.34),.32,coat=.7);mr=mat('maroon',(.24,.02,.018),.28,coat=.9);inn=mat('inner',(.62,.72,.66),.5);gy=mat('roof',(.36,.36,.35),.55);dk=mat('under',(.03,.03,.035),.5);st=steel();fl=mat('tfloor',(.24,.17,.12),.55,noise=4)
    b=B();L=24
    b.box((0,0,1.25),(L,3.6,.22),dk);b.box((0,0,1.4),(L,3.5,.12),fl);b.box((0,0,5.35),(L,3.9,.16),gy,.05);b.box((0,0,5.24),(L,3.5,.08),inn)
    for i in range(9):b.box((-10+i*2.5,0,5.52),(1.4,1.5,.2),gy,.05)
    # back wall with window openings (y=+1.75)
    b.box((0,1.78,2.0),(L,.12,1.15),inn);b.box((0,1.78,4.85),(L,.12,.75),inn)
    for i in range(11):b.box((-11+i*2.2,1.78,3.5),(.55,.12,2.0),inn)
    for i in range(10):
        for k in range(4):b.tube((-10.7+i*2.2,1.78,2.8+k*.36),(-9.1+i*2.2,1.78,2.8+k*.36),.018,st,6)
    # front: cut edge showing livery
    b.box((0,-1.80,1.55),(L,.10,.55),mr);b.box((0,-1.86,1.78),(L,.03,.07),cr);b.box((0,-1.80,5.02),(L,.10,.42),cr);b.box((0,-1.86,4.88),(L,.03,.07),mr)
    for x in(-6.2,6.2):b.tube((x,-1.6,1.45),(x,-1.6,5.2),.05,st)
    for x in(-1.9,1.95):b.tube((x,.9,1.45),(x,.9,5.2),.04,st)
    b.tube((-L/2,-.55,4.9),(L/2,-.55,4.9),.03,st)
    for sx in(-8.4,3.2,-3.2,8.4):
        b.box((sx,0,.86),(3.4,2.6,.35),dk,.05)
    b.obj()
    lt=mat('tube',(1,.93,.8),emit=5)
    q=B()
    for x in(-6,-2,2,6):q.box((x,.4,5.16),(1.6,.12,.06),lt)
    q.obj()
    hd=[]
    for i in range(12):
        o=B().tube((0,0,0),(0,0,-.32),.022,mat('strap',(.05,.05,.05),.6)).torus((0,0,-.47),.15,.025,mat('ring',(.85,.8,.7),.35),'y',20,6).obj()
        x=-5.5+i;F.move(o,lambda t,x=x,i=i:((x,-.55,4.88),(.05*math.sin(t*7+i*.3),.17*math.sin(t*3.1+i*.25),0),None))
    # crates of dabbas
    wd=mat('crate',(.42,.22,.09),.6,noise=5);sc=.86;R0=empty()
    for row,(y,z) in enumerate([(-.75,1.46),(.55,1.46),(.55,2.62)]):
        for cx in(-4.35,-.0,4.35):
            c=B()
            c.box((cx,y,z+.03),(4.1,1.1,.06),wd)
            for yy in(-.55,.55):c.box((cx,y+yy,z+.2),(4.1,.06,.2),wd)
            for xx in(-2.05,2.05):c.box((cx+xx,y,z+.2),(.06,1.1,.2),wd)
            c.obj(parent=R0)
            for i in range(4):
                he=row==0 and cx==0 and i==1;x=cx-1.47+i*.98;d=dabba((x,y,z+.07),he,r,R0,sc,rz=0 if he else None);rz=d.rotation_euler.z
                ph=r.uniform(0,6);F.move(d,lambda t,p=(x,y,z+.07),rz=rz,ph=ph:((p[0],p[1],p[2]+.018*abs(math.sin(t*12+ph))),(.012*math.sin(t*9+ph),.018*math.sin(t*8+ph),rz),None))
    F.move(R0,lambda t:((0,0,.012*math.sin(t*14)),(0,0,0),None))
    wm=B().lathe([(.62,-.12),(.62,.1),(.55,.12),(.2,.14)],st,36,ax='y').lathe([(.68,.1),(.68,.14)],st,36,ax='y')
    for i in range(5):
        a=TAU*i/5;wm.lathe([(.07,-.16),(.07,-.1)],dk,10,(.38*math.cos(a),0,.38*math.sin(a)),ax='y')
    wm=wm.mesh()
    for sx in(-8.4,3.2,-3.2,8.4):
        for k in(-1,1):
            for y in(-1.25,1.25):
                w=link('w',wm,(0,0,0));F.move(w,lambda t,p=(sx+k*1.05,y,.72):(p,(0,V*t/.62,0),None))
    # world rushing past
    W=empty();g=B();g.box((40,0,-.35),(260,60,.3),mat('ground',(.30,.24,.15),.95,noise=2));g.box((40,0,-.14),(260,6.2,.14),mat('ball',(.24,.21,.19),.95,noise=14))
    for y in(-1.25,1.25):g.box((40,y,.02),(260,.12,.16),st)
    sl=mat('slp',(.42,.39,.35),.85)
    for i in range(150):g.box((-20+i*1.0,0,-.04),(.38,3.9,.12),sl)
    gr=mat('scrub',(.10,.22,.05),.8)
    for i in range(260):
        x=r.uniform(-30,130);y=r.choice([r.uniform(3.6,8),r.uniform(-6,-3.9)]);s=r.uniform(.15,.5);g.lathe([(.05,-.25),(s,-.05),(s*.9,s*.7),(.05,s*1.1)],gr,7,(x,y,0))
    pl=mat('pole',(.30,.32,.33),.5,.6)
    for i in range(12):
        x=-14+i*12;g.box((x,4.2,4),(.22,.22,8.6),pl);g.tube((x,4.2,7.6),(x,0,7.2),.06,pl);g.tube((x,4.2,6.6),(x,1,7.2),.04,pl)
    g.tube((-40,0,7.1),(150,0,7.1),.025,dk,5)
    pc=[(.80,.52,.28),(.36,.56,.52),(.80,.40,.30),(.82,.74,.58),(.45,.55,.68),(.85,.63,.20)];x=-34;dw=mat('win',(.05,.08,.10),.2,coat=.5)
    while x<140:
        w=r.uniform(4,7.5);h=r.uniform(5,15);y=r.uniform(12,17);c=r.randrange(6);g.box((x+w/2,y+3,h/2),(w,6,h),mat(f'pc{c}',pc[c],.8))
        for fz in range(int(h/1.7)):
            for k in range(int(w/1.4)):
                g.box((x+.9+k*1.4,y-.02,1+fz*1.7),(.7,.1,.9),dw)
            g.box((x+w/2,y-.15,.35+fz*1.7),(w,.4,.1),mat('sill',(.85,.8,.7),.7))
        g.box((x+w*.6,y+3,h+.6),(1.2,1.2,1.2),mat('tank',(.02,.02,.025),.5));x+=w+r.uniform(.2,2.2)
    x=-30
    while x<190:
        w=r.uniform(7,13);h=r.uniform(26,58);g.box((x,75,h/2),(w,9,h),mat('far',(.52,.60,.66),.8));x+=w+r.uniform(1,7)
    g.obj(parent=W);F.move(W,lambda t:((-V*t,0,0),(0,0,0),None))
    def cam(t):
        c=track([(0,(6.6,-13.5,4.5,.6,0,3.2)),(3.5,(1.4,-11.5,5.1,-.2,0,2.95)),(7,(-2.6,-8.6,5.0,-.45,-.2,2.65))],t);j=.014
        return (c[0]+j*math.sin(t*23),c[1],c[2]+j*math.sin(t*31)),c[3:]
    F.cam(cam,38);return F
