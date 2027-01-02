"""Brahmotsavam dress for the temple: flower garlands, silks, toranams, flags, muggu; and the night illumination.
The building stays as in temple.py (white gopuram, gold Vimana); everything here is removable decoration or light."""
from lib import *
import temple
from assets import densify
from temple import tw,EAST,WEST,NO,SO
FL=[(.95,.27,.01),(.98,.62,.02),(.80,.02,.06),(.95,.90,.80),(.90,.10,.38),(.06,.33,.05)]      # orange, yellow, rose, jasmine, pink, leaf
LED=[(1,.48,.05),(1,.03,.02),(.03,.95,.10),(.04,.20,1),(1,.05,.50),(1,.88,.70)]                  # bulb colours
SILK=[(.62,.015,.03),(.90,.42,.01),(.02,.30,.34),(.55,.02,.28),(.03,.34,.10)]
def nmat(name,col,strength):
    m=NT(name);m.base((*col,1));m.b.inputs['Emission Color'].default_value=(*col,1);m.b.inputs['Emission Strength'].default_value=strength;return m.mat
class Beads:
    def __init__(s): s.P=[];s.I=[];s.S=[]
    def add(s,P,i,sc): P=np.asarray(P,'f8').reshape(-1,3);s.P.append(P);s.I.append(np.broadcast_to(i,len(P)));s.S.append(np.broadcast_to(sc,len(P)))
    def swag(s,p,q,sag,i,sc,step=.8,alt=None):
        p,q=np.array(p,'f8'),np.array(q,'f8');L=np.linalg.norm(q-p)+1.6*sag;n=max(3,int(L/(sc*step)));t=np.linspace(0,1,n);P=p+(q-p)*t[:,None];P[:,2]-=sag*4*t*(1-t); I=np.full(n,i)
        if alt is not None: I[(np.arange(n)//4)%2==1]=alt
        s.add(P,I,sc)
    def band(s,p,q,rows,sc,pat=((0,1),(2,3),(1,0),(4,3)),dz=None,blk=7):
        p,q=np.array(p,'f8'),np.array(q,'f8');n=max(3,int(np.linalg.norm(q-p)/(sc*.82)));t=(np.arange(n)+.5)/n
        for w in range(rows): k=np.arange(n);a,b=pat[w%len(pat)];s.add(p+(q-p)*t[:,None]+[0,0,w*sc*.80],np.where(((k+w)//blk)%2,a,b),sc*1.06)
    def drop(s,p,L,i,sc,alt=None): s.swag(p,np.array(p)-[0,0,L],0,i,sc,.8,alt)
    def build(s,name,night=False):
        cl=lib_coll(name+'_l')
        for k,c in enumerate(FL): g=Geo();g.lathe((0,0,0),[(.01,-.45),(.36,-.36),(.5,0),(.36,.36),(.01,.45)],'plain',c,n=7);g.build(f'{name}{k}',coll=cl)
        if night:
            for k,c in enumerate(LED):
                g=Geo();g.lathe((0,0,0),[(.01,-.5),(.5,0),(.01,.5)],'plain',(1,1,1),n=5);o=g.build(f'{name}{6+k}',coll=cl);o.data.materials[0]=nmat(f'led{k}',c,(1.9,1.7,1.4,3.0,1.8,1.3)[k])
        P=np.concatenate(s.P);o=scatter(name,cl,P+0,np.concatenate(s.I),np.random.default_rng(1).uniform(0,6,len(P)),np.concatenate(s.S));o.location=tw(0,0);o.rotation_euler=(0,0,temple.ANG);print(name,len(P));return o
def tiers(hw,hd,n,base,th0,th1,top,org):
    z=base
    for t in range(n):
        u=t/n;H=th0+(th1-th0)*t/max(1,n-1);yield t,z,H,hw+(top[0]-hw)*u,hd+(top[1]-hd)*u; z+=H
def dress(night=False):
    g=Geo();B=Beads();r=np.random.default_rng(8)
    def gop(hw,hd,n,base,th0,th1,top,org,bs,vh):
        ox,oy=org;cr=[]
        for t,z,H,W0,D0 in tiers(hw,hd,n,base,th0,th1,top,org):
            iw,idp=W0-.42,D0-.38;ze=z+H*.585;ox_=idp+.50;wy=iw+.50;c=SILK[t%5]
            # silk drape behind the white sculptures of every storey, gold border under the eave
            g.box((ox,oy,z+H*.33),(idp*2+.08,iw*2+.08,H*.46),'cloth',c); g.box((ox,oy,z+H*.545),(idp*2+.30,iw*2+.30,H*.035),'goldpaint',(1,1,1))
            m=max(4,int(round(wy*2/1.15))); rw=4 if hw>5 else 3;P_=[((0,1),(2,3),(1,0),(4,3)),((2,0),(1,1),(4,3),(0,2)),((4,1),(3,3),(0,1),(2,2))][t%3]
            for s in(1,-1): B.band((ox+s*(ox_+.02),oy-wy,ze+.06),(ox+s*(ox_+.02),oy+wy,ze+.06),rw,bs*.95,P_);B.band((ox-ox_,oy+s*(wy+.02),ze+.06),(ox+ox_,oy+s*(wy+.02),ze+.06),rw,bs*.95,P_)
            for s in(1,-1):            # floral arch over each central niche
                th=np.linspace(0,math.pi,26);B.add(np.c_[np.full(26,ox+s*(D0+.62)),oy+.62*np.cos(th)*(1+hw*.02),z+H*.36+np.sin(th)*H*.20],[0,1][t%2],bs*1.2)
            for s in(1,-1):
                for k in range(m):
                    a,b=-wy+2*wy*k/m,-wy+2*wy*(k+1)/m;B.swag((ox+s*ox_,oy+a,ze),(ox+s*ox_,oy+b,ze),H*.13,[0,1][k%2],bs,alt=3)
                for k in range(m+1): B.drop((ox+s*(ox_+.03),oy-wy+2*wy*k/m,ze),H*.22,2 if k%2 else 4,bs)
                m2=max(2,int(round(ox_*2/1.15)))
                for k in range(m2): a,b=-ox_+2*ox_*k/m2,-ox_+2*ox_*(k+1)/m2;B.swag((ox+a,oy+s*wy,ze),(ox+b,oy+s*wy,ze),H*.13,[1,0][k%2],bs,alt=2)
                if night:
                    k=int(wy*2/.30);y=np.linspace(-wy,wy,k);B.add(np.c_[np.full(k,ox+s*(ox_+.06)),oy+y,np.full(k,ze+.10)],6+(np.arange(k)//2+t)%6,.17)
                    k=int(ox_*2/.30);y=np.linspace(-ox_,ox_,k);B.add(np.c_[ox+y,np.full(k,oy+s*(wy+.06)),np.full(k,ze+.10)],6+(np.arange(k)//2+t)%6,.17)
            cr.append((ox_+.02,wy+.02,ze))
        cr.append((top[1]+.25,top[0]+.25,z+H+1.2))
        for s in(1,-1):
            for q in(1,-1):
                for (a,b,c),(a2,b2,c2) in zip(cr,cr[1:]): B.swag((ox+s*a,oy+q*b,c),(ox+s*a2,oy+q*b2,c2),0,0,bs*1.35,alt=2)
            if night:
                for q in(1,-1):
                    for (a,b,c),(a2,b2,c2) in zip(cr,cr[1:]): k=int((c2-c)/.2);tt=np.linspace(0,1,k)[:,None];B.add(np.array([ox+s*(a+.1),oy+q*(b+.1),c])*(1-tt)+np.array([ox+s*(a2+.1),oy+q*(b2+.1),c2])*tt,6+3,.18)
        # barrel crown: garland ring and rows
        zt=cr[-1][2]+.25
        zv=cr[-1][2]+.02
        for k in range(10):            # flower ribs over the barrel crown
            y=-top[0]*.93+k*top[0]*1.86/9;th=np.linspace(.12,math.pi-.12,int(26*vh/2));B.add(np.c_[ox+(top[1]*1.02)*np.sign(np.cos(th))*np.abs(np.cos(th))**.75,np.full(len(th),oy+y),zv+vh*1.07*np.sin(th)**.9],[0,2,1,4,3][k%5],bs*1.5)
        for s in(1,-1): B.band((ox+s*(top[1]+.28),oy-top[0],zv+.05),(ox+s*(top[1]+.28),oy+top[0],zv+.05),3,bs,((2,0),(1,1),(4,3)))
        for s in(1,-1):
            for k in range(6): a=-top[0]+top[0]*2*k/6;b=a+top[0]/3;B.swag((ox+s*(top[1]+.22),oy+a,zt),(ox+s*(top[1]+.22),oy+b,zt),.28,[1,4][k%2],bs)
            if night: k=int(top[0]*2/.22);B.add(np.c_[np.full(k,ox+s*(top[1]+.3)),oy+np.linspace(-top[0],top[0],k),np.full(k,zt+.1)],6+np.arange(k)%6,.17)
    gop(6.9,4.6,5,4.2,2.65,1.65,(3.35,1.75),(EAST,0),.15,2.1); gop(4.4,3.0,3,4.2,2.1,1.5,(2.3,1.15),(50,0),.13,1.5)
    # gate toranam: thick flower curtain either side and across the doorway
    for s in(1,-1):
        for k in range(9): B.drop((EAST+5.1,s*(2.3+k*.55),4.15),2.0-.9*math.sin(k/8*math.pi),[0,1,2,3,4][k%5],.16)
    for k in range(13): B.drop((EAST+5.1,-1.95+k*.325,3.75),.55+.5*abs(k-6)/6,[0,3][k%2],.14)
    # four-pillar mandapam: flower spirals, roof edge, dome
    mx=EAST+13.
    for a in(1,-1):
        for b in(1,-1):
            t=np.linspace(0,1,260);th=t*2*math.pi*7;B.add(np.c_[mx+a*1.5+.40*np.cos(th),b*1.9+.40*np.sin(th),1.1+t*7.1],np.where(np.arange(260)//10%2,0,3),.17); g.box((mx+a*1.5,b*1.9,4.7),(.60,.60,7.0),'cloth',SILK[0])
    for s in(1,-1):
        for k in range(7): a=-3.4+k*6.8/7;B.swag((mx+s*3.0,a,9.45),(mx+s*3.0,a+6.8/7,9.45),.42,[0,1][k%2],.17,alt=2);
        for k in range(8): B.drop((mx+s*3.02,-3.4+k*6.8/7,9.45),.85,[2,4][k%2],.17)
        for k in range(6): a=-3.0+k;B.swag((mx+a,s*3.5,9.45),(mx+a+1,s*3.5,9.45),.42,[1,0][k%2],.17,alt=2)
    for q,(h,rr) in enumerate(((11.15,2.35),(12.15,1.75))):
        for s in(1,-1):
            B.band((mx+rr*.85,s*rr,h),(mx-rr*.85,s*rr,h),3,.19,blk=5);B.band((mx+s*(rr*.85+.02),-rr,h),(mx+s*(rr*.85+.02),rr,h),3,.19,blk=5)
    th=np.linspace(0,6.283,60)[:-1]
    for z_,R_d,i_ in((12.55,1.42,0),(12.95,1.46,2),(13.35,1.28,1),(13.75,.95,4)): B.add(np.c_[mx+R_d*np.cos(th),R_d*np.sin(th),np.full(59,z_)],i_,.19)
    for s in(1,-1):       # frame of flowers round the Tirunamam panel
        B.swag((mx+1.95,s*2.05,3.95),(mx+1.95,s*2.05,7.85),0,0,.20,alt=1);B.swag((mx+1.95,-2.05,5.9+s*1.97),(mx+1.95,2.05,5.9+s*1.97),0,0,.20,alt=1)
    # festoons and scalloped silk valance on the outer walls, flags on the parapet
    def wall(p,q,h,o,fl=True,seg=2.4):
        p,q=np.array(p,'f8'),np.array(q,'f8');L=np.hypot(*(q-p));t=(q-p)/L;n=np.array([t[1],-t[0]]);m=int(L/seg);a=math.atan2(t[1],t[0])
        for k in range(m):
            u,v=p+t*L*k/m+n*o,p+t*L*(k+1)/m+n*o;c=(u+v)/2;B.swag((*u,h),(*v,h),.42,[0,1][k%2],.17,alt=3);B.drop((*u,h),.95,[2,4][k%2],.17)
            for j in range(3):
                x=u+(v-u)*(j+.5)/3-n*.06;w=L/m/3;e=[*t*w/2,0];V=[np.array([*x,h+.1])+np.array(e)*s_ +[0,0,d] for s_,d in((-1,0),(1,0),(1,-.5),(.5,-.74),(0,-.84),(-.5,-.74),(-1,-.5))];g.add(V,[[0,1,2,3],[0,3,4,5],[0,5,6,6]],'cloth',SILK[(k*3+j)%5])
            if fl and k%3==1:
                x=p+t*L*k/m;g.box((*x,h+2.5),(.05,.05,3.),'goldpaint',(1,1,1));c=[(.90,.22,.01),(.95,.60,.02),(.75,.02,.05)][k//3%3];y=np.array([*x,h+3.95]);g.add([y,y+[*(t*1.5),-.35],y-[0,0,.75]],[[0,1,2],[2,1,0]],'cloth',c)
            if night: kk=10;x=u+(v-u)*np.linspace(0,1,kk)[:,None];B.add(np.c_[x+n*.05,np.full(kk,h+.16)],6+np.arange(kk)%6,.14);B.add(np.c_[x-n*.1,np.full(kk,h+1.35)],6,.13)
    for s in(1,-1):   # shamiana cloth over the lean-to gallery along the front wall
        Lw=32.6;m=22
        for k in range(m):
            y0,y1=s*(7.2+Lw*k/m),s*(7.2+Lw*(k+1)/m);V=[(EAST+1.9,y0,3.80),(EAST+1.9,y1,3.80),(EAST+5.28,y1,2.79),(EAST+5.28,y0,2.79),(EAST+5.30,y1,2.25),(EAST+5.30,(y0+y1)/2,2.0),(EAST+5.30,y0,2.25)];c=[(.88,.20,.01),(.93,.58,.03),(.66,.015,.06),(.93,.86,.70)][k%4];g.add(V,[[0,1,2,3],[3,2,1,0],[3,2,4,6],[6,4,2,3],[6,4,5,5]],'cloth',c)
        B.band((EAST+.86,s*7.2,6.98),(EAST+.86,s*40,6.98),4,.18,blk=9);B.band((50.86,s*4.9,5.78),(50.86,s*24,5.78),3,.18,blk=9)
    for s in(1,-1): B.band((WEST,s*40.86,6.98),(EAST,s*40.86,6.98),3,.20,blk=9)
    for s in(1,-1): wall((EAST,s*7.2) if s>0 else (EAST,SO),(EAST,NO) if s>0 else (EAST,-7.2),6.5,1.06)
    wall((EAST,NO),(WEST,NO),6.5,1.06);wall((WEST,SO),(EAST,SO),6.5,1.06);wall((WEST,NO),(WEST,SO),6.5,1.06); wall((50,4.9),(50,24),5.3,1.06,False);wall((50,-24),(50,-4.9),5.3,1.06,False);wall((50,24),(-26,24),5.3,1.06,False);wall((-26,-24),(50,-24),5.3,1.06,False)
    for s in(1,-1):       # inner side garlands seen from above, round the sanctum
        for k in range(20): B.swag((-20+k*3,s*14.6,5.5),(-17+k*3,s*14.6,5.5),.5,[0,1][k%2],.17,alt=4)
    R_=5.5
    for k in range(4):
        a=k*math.pi/2;f=lambda u,z:(R_*math.cos(a)-u*math.sin(a),R_*math.sin(a)+u*math.cos(a),z)
        for j in range(8): B.swag(f(-R_+j*R_/4,7.5),f(-R_+(j+1)*R_/4,7.5),.5,[0,1][j%2],.15,alt=3);B.drop(f(-R_+j*R_/4,7.5),1.0,[2,4][j%2],.15)
        g.box(f(-.22,6.75),(.05,9.6,.9) if k%2==0 else (9.6,.05,.9),'cloth',SILK[(0,3)[k%2]])
        if night: y=np.linspace(-R_,R_,44);B.add(np.array([f(u,8.35) for u in y]),6,.12)
    for s in(1,-1):       # sentry posts
        for z in(6.75,5.1): 
            for q in(1,-1): B.swag((mx+1.+q*1.05,s*11.2-1.05,z),(mx+1.+q*1.05,s*11.2+1.05,z),.25,2,.16,alt=3);B.swag((mx-.05,s*11.2+q*1.05,z),(mx+2.05,s*11.2+q*1.05,z),.25,2,.16,alt=3)
    # tall silk parasols (white, red, green with gold fringe) and banana/mango toranam poles by the gate
    for s in(1,-1):
        for k,c in enumerate(((.88,.84,.74),(.72,.02,.04),(.03,.36,.12))):
            p=np.array([EAST+15.2,s*(13.2+k*2.5),0]);g.lathe(p,[(.05,0),(.05,5.2)],'goldpaint',(1,1,1),n=6);g.lathe(p,[(1.25,4.35),(1.25,4.75),(.95,5.15),(.4,5.45),(.02,5.55)],'cloth',c,n=20);g.lathe(p,[(1.27,4.25),(1.29,4.42)],'goldpaint',(1,1,1),n=20);g.lathe(p,[(.02,5.5),(.10,5.65),(.06,5.8),(.01,6.0)],'gold',n=8)
    o=g.build('dress');o.location=tw(0,0);o.rotation_euler=(0,0,temple.ANG);B.build('flowers',night)
def muggu(g,a,b,R,seed):
    """rangoli drawn on the plaza: layered petals in powder colours"""
    C=[(.85,.10,.28),(.95,.62,.03),(.04,.42,.40),(.92,.90,.85),(.45,.05,.45),(.93,.32,.02)];n=16;z=.15
    def ring(r0,r1,c,wav,zz):
        m=n*12;t=np.arange(m)/m*2*math.pi;ro=r1*(1-wav+wav*np.abs(np.cos(t*n/2))**.7);V=np.r_[np.array([tw(a+r0*math.cos(x),b+r0*math.sin(x),zz) for x in t]),np.array([tw(a+q*math.cos(x),b+q*math.sin(x),zz) for x,q in zip(t,ro)])];i=np.arange(m);j=(i+1)%m;g.add(V,np.stack([i,i+m,j+m,j],1),'plain',c)
    for k,f in enumerate((1.,.93,.78,.72,.56,.50,.34,.28,.14)): ring(.001,R*f,np.array(C[3] if k%2 else C[(k//2+seed)%6])*.92,.16 if k<8 else 0,z+k*.004)
def plaza(night=False):
    g=Geo();B=Beads();r=np.random.default_rng(5)
    for k,a in enumerate((134,156,178,200)): muggu(g,a,0,4.2,k)
    muggu(g,116,0,3.6,2);[muggu(g,97.3,s*9.,2.3,1+(s>0)) for s in(1,-1)]
    for s in(-1,1):
        for q,a in enumerate(range(122,262,18)):      # flower rings round the lamp masts, bunting between them
            for c,(R,i) in enumerate(((1.35,0),(1.1,1),(.85,4 if q%2 else 2))): m=int(2*math.pi*R/.2);t=np.arange(m)/m*6.283;B.add(np.c_[a+R*np.cos(t),s*21+R*np.sin(t),np.full(m,.28+c*.14)],i,.32)
            g.lathe(tw(a,s*21,0),[(1.5,.05),(1.5,.3),(1.3,.34),(.5,.34)],'plaster',(.86,.82,.74),n=20)
            if a<244:
                for k in range(22): t=(k+.5)/22;z=7.6-1.1*4*t*(1-t);p=np.array([a+18*t,s*21,z]);c=[(.9,.2,.01),(.95,.65,.02),(.02,.36,.14),(.75,.02,.2),(.03,.28,.55)][k%5];V=[tw(*(p+[-.34,0,0])),tw(*(p+[.34,0,0])),tw(*(p+[0,0,-.75]))];g.add(V,[[0,1,2],[2,1,0]],'cloth',c)
                if night: t=np.linspace(0,1,50);B.add(np.c_[a+18*t,np.full(50,s*21.),7.72-1.1*4*t*(1-t)],6+np.arange(50)%6,.15)
    g.build('plazadec');B.build('plazafl',night)
def lamp(p,energy,col,rad=.4,spot=None,to=None):
    L=bpy.data.lights.new('l','SPOT' if spot else 'POINT');L.energy=energy;L.color=col;L.shadow_soft_size=rad;o=bpy.data.objects.new('l',L);bpy.context.scene.collection.objects.link(o);o.location=p
    if spot:
        from mathutils import Vector
        L.spot_size=math.radians(spot);L.spot_blend=.8;o.rotation_euler=Vector(np.asarray(to)-np.asarray(p)).to_track_quat('-Z','Y').to_euler()
    return o
def nightlights(T,windows=.5):
    """floods on the temple, lamp posts, lit windows, deep blue sky"""
    sc=bpy.context.scene;sc.cycles.use_light_tree=True
    world('kloofendal_48d_partly_cloudy_puresky.hdr',.16,0,(215,38),.22,(.50,.62,1),1.,tint=(.20,.40,1.15),horizon=((.20,.11,.20),.30)); haze((.060,.055,.125),250,4200)
    warm=(1,.66,.30);am=(1,.52,.16);f=lambda x,y,z:tw(x,y,z)
    for s in(1,-1):
        lamp(f(EAST+15,s*11.2,10.2),40000,(1,.50,.16),.5,70,f(EAST+1,-s*1,12)); lamp(f(EAST+24,s*17,11),120000,(1,.06,.42) if s>0 else (.08,.25,1),.5,40,f(EAST,s*2,13)); lamp(f(EAST+9,s*6.3,1.),42000,(1,.05,.38) if s>0 else (.06,.22,1),.4,80,f(EAST+2,s*3,8)); lamp(f(EAST-1,s*14,7.5),50000,(1,.10,.45) if s>0 else (.10,.28,1),.4,90,f(EAST,s*2,13))
        lamp(f(62,s*9,6),11000,warm,.4,100,f(50,0,9)); 
        for x in(8,-9): lamp(f(x,s*8.5,7.2),13000,(1,.66,.24),.3,80,f(0,0,12))
        for k,c in enumerate(((1,.25,.55),(.30,.50,1),(.3,1,.45),(1,.5,.15))): lamp(f(EAST+6,s*(13+k*7.5),.9),15000,c,.3,100,f(EAST,s*(13+k*7.5),6))
        for k in range(12): lamp(f(EAST-6-k*10.4,s*47,1.),13000,[(1,.45,.08),(1,.08,.48),(.10,.32,1),(.12,1,.35)][k%4],.3,125,f(EAST-6-k*10.4,s*40,6))
        for a in range(122,262,18): lamp(f(a,s*20.2,8.6),6500,(1,.76,.48),.35)
        for k in range(4): lamp(f(5+k*13,s*12,7.5),1500,warm,.3)
    lamp(f(EAST+16.5,0,1.5),4200,(1,.85,.65),.3,70,f(EAST+13,0,7)) if 0 else None; lamp(f(70,0,8.5),3000,warm,.3)
    c=np.array([71,122.]);r=np.random.default_rng(3)
    for p in((30,80),(50,190),(100,70),(112,178),(38,130),(106,124)): lamp((*p,temple.Z0+6),7000,am,.3)
    for s in(1,-1): lamp((71+s*6,122,temple.Z0+1.),3500,(1,.7,.25),.2,90,(71,122,temple.Z0+5))
    # Pushkarini: strings of lamps on the rim and steps, small oil lamps floating on the water
    Q=np.array([[42,66],[83,63],[100,180],[60,182]],'f8');cq=Q.mean(0);B=Beads()
    for sc_,z,i,d in((1.30,1.42,0,.9),(1.16,.20,0,.7),(1.04,-1.65,5,1.1)):
        V=cq+(Q-cq)*sc_
        for p,q in zip(V,np.roll(V,-1,0)): n=int(np.hypot(*(q-p))/d);t=(np.arange(n)+.5)/n;X=p+(q-p)*t[:,None];B.add(np.c_[X,np.full(n,temple.Z0+z)],6+(i if i else (np.arange(n)//3)%2*5),.20)
    u=r.beta(.8,.8,(420,2));X=(Q[0]*(1-u[:,:1])+Q[1]*u[:,:1])*(1-u[:,1:])+(Q[3]*(1-u[:,:1])+Q[2]*u[:,:1])*u[:,1:];X=X[np.hypot(*(X-[71,122]).T)>7];B.add(np.c_[X,np.full(len(X),temple.Z0-1.86)],6,.24);B.add(np.c_[X,np.full(len(X),temple.Z0-1.95)],0,.42)
    o=B.build('tanklamps',True);o.location=(0,0,0);o.rotation_euler=(0,0,0)
    # street lamps through the town
    P=[]
    for s,cc in geo.lines(lambda s:s['class'] in('primary','secondary','tertiary','residential','service','unclassified','living_street')):
        q=densify(cc,30.)[::1]; P+=[x for x in q if np.hypot(*x)<900]
    K=[]
    for p in P:
        a,b=wt_(p)
        if -48<a<264 and -48<b<66: continue
        if all(np.hypot(*(p-k))>26 for k in K): K.append(p)
    K=np.array(K);z=T.h(K[:,0],K[:,1]);cl=lib_coll('sl_');g=Geo();g.box((0,0,3.6),(.14,.14,7.2),'metal',(.3,.3,.3));g.build('sl0',coll=cl);g=Geo();g.lathe((0,0,7.3),[(.01,-.3),(.42,0),(.01,.3)],'plain',(1,1,1),n=8);o=g.build('sl1',coll=cl);o.data.materials[0]=nmat('slamp',(1,.70,.38),16.)
    for i in(0,1): scatter(f'streetl{i}',cl,np.c_[K,z],np.full(len(K),i),np.zeros(len(K)),1.)
    d=np.hypot(K[:,0]-60,K[:,1]-30);n=0
    for i in np.argsort(d)[:130]: lamp((*K[i],float(z[i])+6.6),6500,(1,.62,.30),.3)
    print('street lamps',len(K))
    # windows: each pane is its own mesh island, so each gets its own switch and colour
    m=MAT('glass');t=m.node_tree;N=t.nodes.new;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');ge=N('ShaderNodeNewGeometry');cr=N('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';e=cr.color_ramp.elements;e[0].position=0;e[0].color=(0,0,0,1);e[1].position=1-windows;e[1].color=(1,.55,.20,1)
    for p,c in((1-windows*.55,(1,.72,.38,1)),(1-windows*.2,(.70,.85,1,1)),(1-windows*.07,(1,.42,.12,1))): x=e.new(p);x.color=c
    t.links.new(ge.outputs['Random Per Island'],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.85
    MAT('emit').node_tree.nodes; next(n for n in MAT('emit').node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=9.
    for m in bpy.data.materials:
        if 'namam' in m.name.lower() and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value=.9
def wt_(p): a=temple.wt(p[0],p[1]);return float(a[0]),float(a[1])
