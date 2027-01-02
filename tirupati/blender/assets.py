"""Vehicles, ghat road, stairway, street, town, Pushkarini, Silathoranam, Akasa Ganga, Papavinasanam."""
from lib import *
from terrain import *
import json
from PIL import Image,ImageDraw,ImageFont
# ---------- signs ----------
def sign(txt,sub=None,bg=(20,70,140),fg=(255,255,255),w=1024,h=256,name=None):
    import hashlib
    os.makedirs(ROOT+'/assets/signs',exist_ok=True); f=ROOT+'/assets/signs/'+hashlib.md5(repr((txt,sub,bg,fg,w,h)).encode()).hexdigest()[:10]+'.png'
    if not os.path.exists(f):
        im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im);d.rectangle([8,8,w-9,h-9],outline=fg,width=5)
        def fit(t,fn,mx,sz):
            while True:
                fo=ImageFont.truetype(ROOT+'/assets/fonts/'+fn,sz)
                if d.textlength(t,font=fo)<mx or sz<20:return fo
                sz-=4
        d.text((w/2,h*(.38 if sub else .5)),txt,font=fit(txt,'NotoSansTelugu-Bold.ttf',w*.9,int(h*(.46 if sub else .58))),fill=fg,anchor='mm')
        if sub:d.text((w/2,h*.79),sub,font=fit(sub,'Mukta-Bold.ttf',w*.88,int(h*.26)),fill=fg,anchor='mm')
        im.save(f)
    return f
def quad(name,c,w,h,path,rz=0,emit=.15,both=False):
    V=np.array([[0,-w/2,-h/2],[0,w/2,-h/2],[0,w/2,h/2],[0,-w/2,h/2]]); o=mesh(name,V,np.array([[0,1,2,3]]),[signmat(path,emit)],uv=[[0,0],[1,0],[1,1],[0,1]]); o.location=c;o.rotation_euler=(0,0,rz)
    return o
# ---------- vehicles (face +x, ground z=0) ----------
def wheel(g,x,y,r=.5,w=.28): 
    for k in(0,):
        a=np.arange(14)/14*2*math.pi; A=np.c_[x+r*np.cos(a),np.full(14,y-w/2),r+r*np.sin(a)];B=A+[0,w,0];i=np.arange(14);j=(i+1)%14; g.add(np.r_[A,B],np.stack([i,j,j+14,i+14],1),'plain',(.015,.015,.016)); g.add(np.r_[A,B],np.r_[np.stack([np.zeros(12,int),i[1:13],i[2:14]],1),np.stack([np.full(12,14),i[2:14]+14,i[1:13]+14],1)],'plain',(.02,.02,.02))
        for s in(-1,1): A2=np.c_[x+r*.5*np.cos(a),np.full(14,y+s*(w/2+.01)),r+r*.5*np.sin(a)]; g.add(A2,np.stack([np.zeros(12,int),i[1:13],i[2:14]],1)[:,::s],'metal',(.5,.5,.5))
def bus(c1,c2,stripe):
    g=Geo();L,Wd=10.8,2.5
    P=np.array([[-L/2,.55],[-L/2,2.9],[-L/2+.25,3.2],[L/2-.55,3.2],[L/2-.2,2.95],[L/2-.02,1.55],[L/2,.55]]); n=len(P)
    for z0,z1,cc in((None,None,c1),):
        V=np.r_[np.c_[P[:,0],np.full(n,-Wd/2),P[:,1]],np.c_[P[:,0],np.full(n,Wd/2),P[:,1]]];i=np.arange(n);j=(i+1)%n; g.add(V,np.stack([i,j,j+n,i+n],1)[:,::-1],'paint',cc); 
        for s in(0,1): T=np.array([[0,k,k+1] for k in range(1,n-1)])+s*n; g.add(V,T[:,::1 if s==0 else -1][:,::-1],'paint',cc)
    for s in(-1,1):
        y=s*(Wd/2+.012); g.box((0,y,1.02),(L-.1,.02,.55),'paint',c2); g.box((0,y,1.42),(L-.1,.02,.10),'paint',stripe); g.box((-.35,y,2.85),(L-1.,.02,.12),'paint',stripe)
        for k in range(8): g.box((-L/2+.85+k*1.12,y+s*.01,2.05),(.98,.03,.95),'glass'); g.box((-L/2+.85+k*1.12,y+s*.02,2.0),(.05,.03,.95),'metal',(.5,.5,.5)); g.box((-L/2+.85+k*1.12,y+s*.03,1.8),(.98,.02,.03),'metal',(.6,.6,.6))
        g.box((L/2-1.15,y+s*.01,1.9),(.95,.03,1.25),'glass'); g.box((L/2+.12,s*1.45,2.2),(.08,.2,.4),'plain',(.02,.02,.02))
        g.lathe((L/2+.0,s*.9,1.0),[(.01,-.17),(.17,0),(.01,.17)],'emit',(1,.95,.8),n=8,sx=.25); g.box((-L/2-.01,s*.95,1.1),(.04,.28,.3),'emit',(.55,.02,.01))
        for x in(-L/2+2.4,L/2-2.3): wheel(g,x,s*(Wd/2-.09)); an=np.arange(17)/16*math.pi; g.add(np.r_[[[x,y+s*.006,.5]],np.c_[x+.64*np.cos(an),np.full(17,y+s*.006),.5+.62*np.sin(an)],[[x-.64,y+s*.006,.3],[x+.64,y+s*.006,.3]]],[[0,q,q+1][::-s] for q in range(1,19)]+[[0,19,1][::-s]],'plain',(.02,.02,.02))
    g.add([[L/2+.02,-1.1,1.62],[L/2+.02,1.1,1.62],[L/2-.17,1.1,2.72],[L/2-.17,-1.1,2.72]],[[0,1,2,3]],'glass'); g.box((L/2-.20,0,2.95),(.12,1.7,.27),'plain',(.05,.05,.05)); g.box((L/2-.12,0,2.95),(.03,1.5,.18),'emit',(1,.45,.05))
    g.box((-L/2-.015,0,2.25),(.03,2.0,.9),'glass'); g.box((-L/2-.02,0,.95),(.04,2.2,.5),'paint',c2); g.box((L/2+.03,0,.62),(.15,2.4,.28),'plain',(.05,.05,.05)); g.box((0,0,.6),(L-.3,2.3,.3),'plain',(.03,.03,.03))
    g.box((-1,0,3.3),(5.5,1.9,.06),'metal',(.4,.4,.4)); g.box((1,0,3.35),(.9,.9,.16),'paint',c1)
    for k in range(9): g.lathe((L/2+.06-.02,-.9+k*.225,1.55-.12*math.sin(k/8*math.pi)),[(.005,-.07),(.07,0),(.005,.07)],'plain',(.85,.33,.02),n=5)   # marigold garland
    return g
def car(c1,kind='hatch'):
    g=Geo(); L,Wd,H={'hatch':(3.8,1.62,1.48),'suv':(4.45,1.75,1.82),'van':(3.7,1.48,1.85)}[kind]
    def loft(pr,w,mat,col,ins=0):
        P=np.array(pr);n=len(P);w=np.asarray(w);V=np.r_[np.c_[P[:,0],-w,P[:,1]],np.c_[P[:,0],w,P[:,1]]];i=np.arange(n);j=(i+1)%n; g.add(V,np.stack([i,j,j+n,i+n],1)[:,::-1],mat,col)
        T=np.array([[0,k,k+1] for k in range(1,n-1)]); g.add(V,T[:,::-1],mat,col); g.add(V,T+n,mat,col)
    a=L/2;h=H; bo=.24; be=.78 if kind=='hatch' else .95; fr=a*(.45 if kind!='van' else .9)
    loft([(-a,bo),(-a,be),(-a+.1,be+.06),(a*.95 if kind!='van' else a*.97,be+.0),(a,be-.15),(a,bo)],[Wd/2]*6,'paint',c1)
    loft([(-a+.08,be),(-a*.82,h-.08),(-a*.6,h),(fr*.35,h),(fr*.55,h-.07),(fr+.12,be)],[Wd/2-.04,Wd/2-.17,Wd/2-.19,Wd/2-.19,Wd/2-.17,Wd/2-.05],'glass',(1,1,1)); g.box(((-a*.6+fr*.35)/2,0,h+.005),(a*.6+fr*.35,Wd-.42,.05),'paint',c1)
    for s in(-1,1):
        for x in(-a*.62,a*.62): wheel(g,x,s*(Wd/2-.1),.31,.2)
        g.box((a+.0,s*Wd*.34,be-.16),(.05,.3,.14),'emit',(1,.95,.85)); g.box((-a,s*Wd*.38,be-.1),(.05,.2,.22),'emit',(.5,.02,.01)); g.box((-a*.05,s*(Wd/2-.11),(h+be)/2),(.07,.08,h-be),'paint',c1)
    g.box((a+.01,0,.5),(.06,.5,.12),'plain',(.7,.55,.05)); return g
def auto():
    g=Geo(); y=(.85,.55,.03); g.box((-.35,0,.72),(1.5,1.25,.75),'paint',(.02,.02,.02)); g.box((-.35,0,.95),(1.52,1.27,.3),'paint',y); g.box((.75,0,.75),(.5,.8,.8),'paint',y,taper=.6); g.box((-.2,0,1.72),(1.9,1.3,.12),'paint',y); g.box((-1.08,0,1.35),(.06,1.25,.8),'paint',y)
    for s in(-1,1): wheel(g,-.75,s*.55,.24,.12);g.box((.55,s*.55,1.35),(.05,.05,.8),'plain',(.03,.03,.03))
    wheel(g,.95,0,.24,.12); g.box((.68,0,1.35),(.03,1.0,.6),'glass'); return g
def c8(h): return tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))
def vehicles():
    cl=lib_coll('veh'); L=[bus(c8('e9e2cf'),c8('b3242a'),c8('b3242a')),bus(c8('efe9da'),c8('1f6b46'),c8('e0a92e')),bus(c8('d9dde0'),c8('1d4f9a'),c8('d4772a')),car(c8('e8e8e6')),car(c8('a8adb2')),car(c8('a31d1f')),car(c8('e6e4df'),'suv'),car(c8('23272d'),'suv'),car(c8('ece9e0'),'van'),auto()]
    for i,g in enumerate(L): g.build(f'v{i:02d}',coll=cl)
    return cl
VL=np.array([10.8,10.8,10.8,3.8,3.8,3.8,4.45,4.45,3.7,2.6])
class Traffic:
    """cars follow the way; heading from two-axle sampling, pitch from gradient"""
    def __init__(s,way,kind,d0,v,lane,dirn=1,coll=None,name='traffic'):
        s.w=way;s.k=np.array(kind);s.d=np.array(d0,'f8');s.v=np.array(v,'f8');s.lane=np.array(lane,'f8');s.dir=np.broadcast_to(dirn,s.k.shape); P,R=s.pose(1); s.o=scatter(name,coll or vehicles(),P,s.k,R,1.); bpy.app.handlers.frame_change_pre.append(s.upd)
    def pose(s,f):
        d=s.d+s.v*s.dir*(f-1)/30; h=VL[s.k]*.3; a,_=s.w.at(d+h*s.dir,0);b,_=s.w.at(d-h*s.dir,0); 
        a2=np.array([s.w.at(np.array([dd]),l)[0][0] for dd,l in zip(d+h*s.dir,s.lane)]);b2=np.array([s.w.at(np.array([dd]),l)[0][0] for dd,l in zip(d-h*s.dir,s.lane)])
        t=a2-b2; R=np.c_[np.zeros(len(d)),-np.arctan2(t[:,2],np.hypot(t[:,0],t[:,1])),np.arctan2(t[:,1],t[:,0])]; return (a2+b2)/2+[0,0,.06],R
    def upd(s,sc,*a):
        P,R=s.pose(sc.frame_current_final); me=s.o.data; me.vertices.foreach_set('co',P.astype('f4').ravel()); me.attributes['irot'].data.foreach_set('vector',R.astype('f4').ravel()); me.update(); s.o.update_tag()
def bus_boards(tr,i=0):
    """Telugu/English destination boards that ride with one bus of a Traffic."""
    from mathutils import Matrix
    f=sign('తిరుమల','TIRUMALA',(150,18,18),(255,214,120),900,230); g_=sign('తిరుపతి  •  తిరుమల',None,(150,18,18),(255,255,255),1400,150); L=VL[tr.k[i]]
    B=[(quad('bb0',(0,0,0),1.75,.45,f,0,.35),(L/2+.06,0,2.98),0.),(quad('bb1',(0,0,0),3.6,.36,g_,0,.3),(1.2,-1.33,2.86),-math.pi/2),(quad('bb2',(0,0,0),3.6,.36,g_,0,.3),(1.2,1.33,2.86),math.pi/2)]
    def up(sc,*a):
        P,R=tr.pose(sc.frame_current_final); M=Matrix.Translation(P[i])@Matrix.Rotation(R[i][2],4,'Z')@Matrix.Rotation(R[i][1],4,'Y')
        for o,l,z in B: o.matrix_world=M@Matrix.Translation(l)@Matrix.Rotation(z,4,'Z')
    up(bpy.context.scene); bpy.app.handlers.frame_change_pre.append(up)
# ---------- roads ----------
def strip(g,way,d0,d1,o0,o1,dz,mat,col,step=2.,dz2=None,dash=None):
    d=np.arange(d0,d1,step); A,_=way.at(d,o0);B,_=way.at(d,o1); A=A+[0,0,dz];B=B+[0,0,dz if dz2 is None else dz2]; n=len(d); i=np.arange(n-1)
    if dash: i=i[((i*step)%dash[0])<dash[1]]
    g.add(np.r_[A,B],np.stack([i,i+1,i+n+1,i+n],1)[:,::1 if o0>o1 else -1],mat,col)
def road_mesh(way,d0,d1,name='road',post=True,T=None,step=2.):
    g=Geo();w=way.w/2; strip(g,way,d0,d1,w,-w,.04,'asphalt',(1,1,1),step)
    for s in(1,-1): strip(g,way,d0,d1,s*(w-.28)+.07,s*(w-.28)-.07,.055,'plain',(.72,.52,.10),step)
    strip(g,way,d0,d1,.07,-.07,.055,'plain',(.75,.74,.70),1. if step>1 else step,dash=(7.,3.))
    for s in(1,-1):   # shoulder, white parapet, retaining wall
        strip(g,way,d0,d1,s*(w+.0),s*(w+.9),.05,'steps',(.8,.72,.62),step,dz2=-.05)
        if post:
            d=np.arange(d0,d1,2.4); P,H=way.at(d,s*(w+.75))
            for k,(p,h) in enumerate(zip(P,H)): g.box(p+[0,0,.38],(1.55,.36,.78),'plaster',(.80,.78,.72) if k%2 else (.05,.05,.05),rz=h)
        d=np.arange(d0,d1,step);A,_=way.at(d,s*(w+1.0));B,_=way.at(d,s*(w+2.0));n=len(d);i=np.arange(n-1); g.add(np.r_[A+[0,0,-.05],B-[0,0,6.]],np.stack([i,i+1,i+n+1,i+n],1)[:,::1 if s>0 else -1],'granite',(.8,.74,.66))
    o=g.build(name); return o
# ---------- stairway ----------
class Stairs:
    def __init__(s,way,d0,d1,tread=.62,wet=False,roof=(),rail=True,name='stairs',lamps=True):
        s.w=way; mat='wetsteps' if wet else 'steps'; g=Geo(); r=np.random.default_rng(2); W=way.w
        d=np.arange(d0,d1,tread); P,H=way.at(d+tread/2); zt=np.round(way.at(d+tread)[0][:,2]/.01)*.01
        for p,h,z in zip(P,H,zt): q=r.uniform(.86,1.1); g.box((p[0],p[1],z-.35),(tread*1.25,W,.7),mat,(q,q*.98,q*.95),rz=h)
        M=way.at(d+tread/2-tread*.63,0)[0]                      # turmeric and kumkum offered on every riser
        for p,h,z,zp in zip(P,H,zt,np.r_[zt[0]-.12,zt[:-1]]):
            e=z-zp
            if e<.05: continue
            fx,fy=p[0]-math.cos(h)*(tread*.625+.004),p[1]-math.sin(h)*(tread*.625+.004); g.box((fx,fy,z-.035),(.012,W,.05),'plain',(.62,.56,.47),rz=h)
            for o in r.uniform(-W*.42,W*.42,4):
                x,y=fx-math.sin(h)*o,fy+math.cos(h)*o; g.box((x,y,z-e*.52),(.016,r.uniform(.07,.16),min(.07,e*.5)),'plain',(.80,.47,.02),rz=h); g.box((x,y,z-e*.52),(.022,.03,min(.035,e*.3)),'plain',(.55,.02,.02),rz=h)
        for sd in(1,-1):
            strip(g,way,d0,d1,sd*(W/2+.02),sd*(W/2+.42),.42,mat,(.95,.9,.84),1.); strip(g,way,d0,d1,sd*(W/2+.02),sd*(W/2+.02+1e-3*sd),.42,mat,(.8,.76,.7),1.,dz2=-.3)
            dd=np.arange(d0,d1,1.);A,_=way.at(dd,sd*(W/2+.42));n=len(dd);i=np.arange(n-1);g.add(np.r_[A+[0,0,.42],A-[0,0,2.5]],np.stack([i,i+1,i+n+1,i+n],1)[:,::1 if sd>0 else -1],'granite',(.85,.8,.72))
            if rail:
                dd=np.arange(d0,d1,2.);A,HH=way.at(dd,sd*(W/2+.22))
                for p,h in zip(A,HH): g.box(p+[0,0,.9],(.055,.055,1.),'metal',(.10,.28,.22),rz=h)
                for hz,c in((1.38,(.80,.55,.06)),(1.05,(.10,.28,.22)),(.75,(.10,.28,.22))):
                    for a,b in(((-.03,0),(.03,0)),((0,-.03),(0,.03))):
                        A,_=way.at(dd,sd*(W/2+.22)+a[0]);B,_=way.at(dd,sd*(W/2+.22)+b[0]);n=len(dd);i=np.arange(n-1);g.add(np.r_[A+[0,0,hz+a[1]],B+[0,0,hz+b[1]]],np.r_[np.stack([i,i+1,i+n+1,i+n],1)],'metal',c)
        for a,b in roof: s.roof(g,a,b)
        g.build(name)
    def roof(s,g,a,b):
        """covered walkway: concrete posts, blue sheet roof with white fascia (ref ali03)"""
        W=s.w.w/2+.55; d=np.arange(a,b,3.2);
        for sd in(1,-1):
            P,H=s.w.at(d,sd*W)
            for p,h in zip(P,H): g.box(p+[0,0,1.45],(.26,.26,3.1),'plaster',(.72,.69,.62),rz=h); g.box(p+[0,0,.35],(.42,.42,.7),'carved',(.9,.8,.65),rz=h)
            strip(g,s.w,a-.8,b+.8,sd*(W+.45),sd*(W+.451),3.0,'plaster',(.75,.73,.68),1.,dz2=2.72)
            A,B=(sd*(W+.45),0) if sd>0 else (0,sd*(W+.45)); strip(g,s.w,a-.8,b+.8,A,B,3.0 if sd>0 else 3.85,'metalroof',(.06,.135,.24),1.,dz2=3.85 if sd>0 else 3.0); strip(g,s.w,a-.8,b+.8,B,A,2.95 if sd<0 else 3.8,'plaster',(.5,.5,.5),1.,dz2=3.8 if sd<0 else 2.95)
def water_kiosk(p,h,nm='k'):
    """drinking-water point + Telugu board"""
    g=Geo();g.box((0,0,.55),(1.1,2.2,1.1),'plaster',(.72,.78,.82));g.box((0,0,2.5),(1.7,2.8,.14),'metalroof',(.06,.135,.24))
    for a in(-.45,.45):
        for b in(-1.,1.):g.box((a,b,1.5),(.1,.1,2.),'metal',(.5,.5,.5))
    g.lathe((0,-.5,1.1),[(.4,0),(.42,.9),(.2,1.05),(.01,1.08)],'plain',(.02,.02,.02),n=14);g.lathe((0,.55,1.1),[(.35,0),(.36,.8),(.01,.85)],'metal',(.7,.7,.7),n=14)
    for k in range(4):g.box((.62,-.8+k*.5,.8),(.16,.05,.05),'metal',(.7,.6,.3))
    o=g.build(nm);o.location=p;o.rotation_euler=(0,0,h); q=quad(nm+'s',np.array(p)+[.87*math.cos(h),.87*math.sin(h),2.22],2.3,.5,sign('తాగునీరు','DRINKING WATER',(16,84,150)),h);return o
def board(p,h,t,sub,bg=(20,60,120),w=2.6,hh=1.2,z=2.3):
    g=Geo();[g.box((-.05,a,z/2),(.09,.09,z+hh/2),'metal',(.4,.4,.42)) for a in(-w*.4,w*.4)];g.box((-.06,0,z),(.06,w+.12,hh+.12),'plain',(.05,.05,.05));o=g.build('bd');o.location=p;o.rotation_euler=(0,0,h)
    quad('bds',np.array(p)+[0,0,z],w,hh,sign(t,sub,bg,(255,236,170),1024,int(1024*hh/w)),h)
# ---------- town ----------
PAL=[c8(x) for x in('efe6d2','f2ead9','e9d6a8','f4f1ea','e4c48b','dfe5e6','f0dfc4','d9b27c','f3e9c9','cfdcd2')]
def town_buildings(T,test,hfn=None,seed=0,detail=lambda c:True,name='town',flat=None):
    """extruded real footprints with floors, windows, parapets, tanks"""
    g=Geo();r=np.random.default_rng(seed);n=0;cents=[]
    for b,c in geo.buildings():
        m=c.mean(0)
        if not test(m): continue
        P=c[:-1] if np.allclose(c[0],c[-1]) else c
        A=.5*abs(np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]))
        if A<12: continue
        fl=hfn(m,A,r) if hfn else int(r.integers(1,3) if A<90 else r.integers(2,5) if A<900 else r.integers(2,4)); H=fl*3.15+.3; z=np.min(T(P[:,0],P[:,1])) if flat is None else flat; zt=np.max(T(P[:,0],P[:,1])) if flat is None else flat; H+=zt-z
        col=np.array(PAL[r.integers(len(PAL))])*r.uniform(.8,1.02); n+=1; cents.append((*m,z+H,A))
        g.extr(P,z-1,z+H,'plaster',col,'steps',(.72,.68,.62))
        if not detail(m): continue
        if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])<0:P=P[::-1]
        acc=[np.array(x) for x in((.33,.07,.05),(.42,.24,.08),(.7,.68,.62),(.09,.2,.3))][r.integers(4)]
        for p,q in zip(P,np.roll(P,-1,0)):
            e=q-p;L=np.hypot(*e)
            if L<2:continue
            a=math.atan2(e[1],e[0]);nr=np.array([e[1],-e[0]])/L;t=e/L;c0=(p+q)/2
            g.box((*(c0+nr*.06),z+H+.35),(L+.2,.22,.8),'plaster',col*1.05,rz=a)
            for f in range(fl):
                zz=zt+.3+f*3.15; g.box((*(c0+nr*.16),zz+2.95),(L+.3,.5,.14),'plaster',acc if f==fl-1 else np.array((.75,.72,.66)),rz=a)
                k=int(L/2.7)
                for i in range(k):
                    u=(i+.5)*L/k; x=p+t*u+nr*.03
                    if f==0 and A<400: g.box((*x,zz+1.15),(2.1,.08,2.3),'metalroof',[(.10,.22,.40),(.38,.08,.06),(.10,.28,.18),(.4,.4,.42)][r.integers(4)],rz=a)
                    else: g.box((*x,zz+1.45),(1.25,.08,1.3),'glass',rz=a); g.box((*(x+nr*.15),zz+2.2),(1.6,.45,.07),'plaster',(.72,.7,.64),rz=a)
        for _ in range(int(r.integers(1,3))+(A>500)):
            x=m+r.uniform(-1,1,2)*math.sqrt(A)*.22; g.lathe((*x,z+H+.1),[(.01,0),(.62,0),(.62,1.1),(.45,1.3),(.01,1.35)],'plain',(.015,.015,.017),n=10)
        if A>120: x=m+r.uniform(-1,1,2)*math.sqrt(A)*.15; g.box((*x,z+H+1.3),(3,2.6,2.6),'plaster',col,rz=r.uniform(0,3))
    o=g.build(name);print(name,n);return o,np.array(cents)
def town_roads(T,test,name='troads',ped=(.95,.9,.85)):
    g=Geo();W=dict(primary=8,secondary=7.5,tertiary=6.5,residential=5,service=4.5,unclassified=5,pedestrian=9,footway=3,steps=3,path=2,living_street=5)
    for s,c in geo.lines(lambda s:s['class'] in W):
        c=densify(c,4.);w=W[s['class']]/2
        ok=np.array([bool(test(q)) for q in c])
        if ok.sum()<3: continue
        if len(c)<3: continue
        t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;N=np.stack([-t[:,1],t[:,0]],1);A=c+N*w;B=c-N*w;k=.10 if W[s['class']]>=5 and s['class']!='pedestrian' else .14
        V=np.r_[np.c_[A,T(A[:,0],A[:,1])+k],np.c_[B,T(B[:,0],B[:,1])+k]];n=len(c);i=np.arange(n-1);i=i[ok[:-1]&ok[1:]];pd=s['class'] in('pedestrian','footway','steps','path'); g.add(V,np.stack([i,i+1,i+n+1,i+n],1)[:,::-1],'pave' if pd else 'asphalt',ped if pd else (1,1,1))
        if not pd:
            for sd in(1,-1): E=c+N*w*sd;F_=c+N*(w+1.4)*sd;V=np.r_[np.c_[E,T(E[:,0],E[:,1])+k+.1],np.c_[F_,T(F_[:,0],F_[:,1])+k+.1]];g.add(V,np.stack([i,i+1,i+n+1,i+n],1)[:,::sd],'pave',(.8,.77,.72))
    return g.build(name)
def pushkarini(z):
    """Swami Pushkarini from its surveyed polygon: stepped yellow ghats, central Neerali mandapam (ref gop12)"""
    Q=np.array([[42,66],[83,63],[100,180],[60,182]],'f8'); c=Q.mean(0); g=Geo(); n=9
    for k in range(n):
        o=(n-k)*.55; R=c+(Q-c)*(1+o/20.); I=c+(Q-c)*(1+(o-.62)/20.); zz=z+.15-k*.30
        V=np.r_[np.c_[R,np.full(4,zz)],np.c_[I,np.full(4,zz)],np.c_[I,np.full(4,zz-.31)]]; i=np.arange(4);j=(i+1)%4; cc=(.80,.58,.24) if k%2 else (.86,.68,.36); g.add(V,np.stack([i,j,j+4,i+4],1),'steps',np.array(cc)*1.35); g.add(V,np.stack([i+4,j+4,j+8,i+8],1),'plaster',(.66,.40,.14))
    zw=z-2.0; g.add(np.c_[c+(Q-c)*1.03,np.full(4,zw)],[[0,1,2,3]],'water')
    for p,q in zip(c+(Q-c)*1.32,np.roll(c+(Q-c)*1.32,-1,0)):
        L=np.hypot(*(q-p));a=math.atan2(*(q-p)[::-1])
        for k in range(int(L/2.5)): x=p+(q-p)*(k+.5)/int(L/2.5); g.box((*x,z+.75),(.12,.12,1.3),'metal',(.25,.3,.33),rz=a)
        g.box((*((p+q)/2),z+1.3),(L,.06,.06),'metal',(.25,.3,.33),rz=a);g.box((*((p+q)/2),z+.8),(L,.05,.05),'metal',(.25,.3,.33),rz=a)
    from temple import kuta,kalasam,eave,sala
    M=Geo(); 
    for k in range(14):
        for s in range(4):
            a=s*math.pi/2;y=-3.3+k*.508;x=3.55;M.box((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),.35),(.1,.508,1.3),'plain',(.8,.78,.72) if k%2 else (.02,.02,.02),rz=a)
    M.box((0,0,.4),(7,7,1.3),'carved'); Y=(1.,.80,.42)
    for a in(-1,-.33,.33,1):
        for b in(-1,-.33,.33,1):
            if max(abs(a),abs(b))==1: M.box((a*2.8,b*2.8,2.5),(.42,.42,3.),'goldpaint',Y)
    M.rectsweep((0,0,3.9),2.9,2.9,eave(.8,.7),'goldpaint',Y); M.box((0,0,5.1),(4.8,4.8,.9),'goldpaint',Y)
    for a in(1,-1):
        for b in(1,-1): kuta(M,(a*2.3,b*2.3,4.7),1.2,1.7,'goldpaint',Y)
    for s in range(4): sala(M,(2.35*math.cos(s*math.pi/2),2.35*math.sin(s*math.pi/2),4.7),2.0,.9,1.6,'goldpaint',Y,s*math.pi/2)
    M.rectsweep((0,0,5.5),1.7,1.7,[(0,0),(0,.7),(.4,.8),(.4,1.),(0,1.15)],'goldpaint',Y); kuta(M,(0,0,6.6),2.9,2.9,'goldpaint',Y); kalasam(M,(0,0,8.9),1.3); g.merge(M,(*c,zw),.1); g.build('pushkarini'); return c,zw,Q
# ---------- rock: Silathoranam + boulders ----------
def rockmesh(f,lo,hi,vox,name,colf=None,link=True,coll=None):
    from skimage.measure import marching_cubes
    ax=[np.arange(lo[i],hi[i]+vox,vox,dtype='f4') for i in range(3)];X,Y,Z=np.meshgrid(*ax,indexing='ij'); d=f(X,Y,Z)
    d=np.pad(d,1,constant_values=1.); V,F,_,_=marching_cubes(d,0.,spacing=(vox,)*3);V=V+np.array(lo)-vox
    n=noise(V[:,2]*6+V[:,0]*.1,V[:,0]*.05+V[:,1]*.05,1.,5); m=noise(V[:,0]+V[:,2]*.5,V[:,1]+V[:,2]*.3,2.2,8); C=np.stack([1.15+.22*n+.2*m,1.0+.2*n+.1*m,.92+.2*n],1)
    if colf:C=colf(V,C)
    return mesh(name,V,F[:,::-1],[MAT('rock')],None,C,False,link=link,coll=coll)
def strata(X,Y,Z,s=0):
    """layered-quartzite offset: horizontal beds with vertical joints"""
    bz=Z*1.15+noise(X,Y,9,s)*.9; b=np.floor(bz); f=bz-b; bed=noise(b*3.7+X*.16,b*1.9+Y*.16,1.,s+1)*.55; gro=-.38*np.exp(-((np.minimum(f,1-f))/.09)**2)
    jx=np.abs(noise(X+b*7,Y-b*3,2.6,s+2)); return bed+gro-.35*np.exp(-(jx/.05)**2)+.22*noise(X+Z,Y-Z*.7,.9,s+3)+.12*noise(X-Z*1.3,Y+Z,.35,s+4)
def silathoranam(loc,rz):
    """natural arch, about 8 m wide and 3 m high, thin quartzite bridge between two bedded masses (refs sil00-04)"""
    def f(X,Y,Z):
        def sb(cx,cy,cz,hx,hy,hz,r): q=np.stack([np.abs(X-cx)-hx+r,np.abs(Y-cy)-hy+r,np.abs(Z-cz)-hz+r]); return np.linalg.norm(np.maximum(q,0),axis=0)+np.minimum(q.max(0),0)-r
        L=sb(-7.6,0,2.2,3.0,2.6,3.9,1.0); L=np.minimum(L,sb(-4.9,0,4.4,1.3,1.6,1.35,.5)); R=sb(8.4,.3,2.6,4.2,3.,4.6,1.0); R=np.minimum(R,sb(4.3,0,4.5,1.6,1.7,1.5,.5)); R=np.minimum(R,sb(14,1,1.6,3.5,3,3.,1.)); A=sb(0,0,4.55+0*X,4.6,1.0,.52,.35)+.0; A=sb(0,0,0,4.6,1.0,.55,.3) if 0 else np.maximum(np.abs(Z-(4.55-.012*X*X+.10*np.sin(X*1.9)))-.52,np.maximum(np.abs(X)-4.8,np.abs(Y)-1.05))
        B=sb(.8,-.3,.35,2.2,1.5,.85,.5); far=sb(-13,.5,2.6,3.6,3.2,4.6,1.2)
        return np.minimum.reduce([L,R,A,B,far])-strata(X,Y,Z,4)*np.where(np.abs(X)<3.6,.55,1.)
    def cf(V,C): t=ss(4.5,8,V[:,2]+noise(V[:,0],V[:,1],3,1))[:,None]; return C*(1-t)+t*np.array([.80,.80,.82])*C.mean(1)[:,None]
    o=rockmesh(f,(-18,-5,-2),(19,6,9),.17,'silathoranam',cf); o.location=loc;o.rotation_euler=(0,0,rz);return o
def boulders(seed=0):
    cl=lib_coll('boulders');r=np.random.default_rng(seed)
    for k in range(6):
        h=r.uniform(.6,1.,3)*[1,.85,.6];s=k*31
        def f(X,Y,Z): return np.linalg.norm(np.stack([X/h[0],Y/h[1],Z/h[2]]),ord=4,axis=0)*.8-.8+.25*noise(X+Z*.6,Y-Z*.5,.7,s)*1.-.08*noise(X-Z,Y+Z,.2,s+3)
        rockmesh(f,(-1.5,-1.4,-1.1),(1.5,1.4,1.1),.11,f'b{k}',lambda V,C,k=k:C*np.array([[.60,.56,.56],[.72,.60,.54],[.5,.5,.52]][k%3]),coll=cl)
    return cl
# ---------- falling water ----------
def water_mats():
    if 'fall' in _M: return
    m=NT('fall'); a=m.attr('Col').outputs[0]; sp=m.n('ShaderNodeSeparateColor');m.l(a,sp.inputs[0]); co=m.n('ShaderNodeCombineXYZ');m.l(m.math('MULTIPLY',sp.outputs[0],26.),co.inputs[0]); fl=m.math('ADD',m.math('MULTIPLY',sp.outputs[1],3.2),0.);fl.node.name='flow';m.l(fl,co.inputs[1]); m.l(sp.outputs[2],co.inputs[2])
    n1=m.noise(1.,4,co.outputs[0]); e=m.math('SUBTRACT',1.,m.math('POWER',m.math('ABSOLUTE',m.math('MULTIPLY',m.math('SUBTRACT',sp.outputs[0],.5),2.)),2.5)); al=m.math('MULTIPLY',m.rng(n1,.38,.62),e,clamp=True)
    m.base((.86,.90,.93,1));m.set(Roughness=.35,Specular_IOR_Level=.5,Emission_Strength=.12);m.b.inputs['Emission Color'].default_value=(.85,.92,1,1); m.l(m.math('MULTIPLY',al,.85),m.b.inputs['Alpha']);_M['fall']=m.mat
    m=NT('drop');m.base((.88,.92,.95,1));m.set(Roughness=.2,Specular_IOR_Level=.6,Emission_Strength=.15);m.b.inputs['Emission Color'].default_value=(.85,.92,1,1);_M['drop']=m.mat
    m=NT('spray'); a=m.attr('Col').outputs[0];sp=m.n('ShaderNodeSeparateColor');m.l(a,sp.inputs[0]); v=m.n('ShaderNodeVectorMath',operation='ADD');v.name='sflow';m.l(m.coord(),v.inputs[0]); al=m.math('MULTIPLY',sp.outputs[0],m.rng(m.noise(.55,3,v.outputs[0]),.3,.75),clamp=True); em=m.n('ShaderNodeEmission');em.inputs[0].default_value=(.80,.86,.92,1);em.inputs[1].default_value=.75;tr=m.n('ShaderNodeBsdfTransparent');mx=m.n('ShaderNodeMixShader');m.l(m.math('MULTIPLY',al,.5),mx.inputs[0]);m.l(tr.outputs[0],mx.inputs[1]);m.l(em.outputs[0],mx.inputs[2]);m.l(mx.outputs[0],m.out.inputs[0]);_M['spray']=m.mat
class Falls:
    """each stream: start point, initial velocity, drop height, width. Ribbon sheets with flowing streaks + ballistic droplets"""
    def __init__(s,streams,ndrop=5000,size=.035,seed=0,spray=1.,sheets=3):
        water_mats(); g=Geo();r=np.random.default_rng(seed);s.st=streams;G=9.8
        for k,(p,v,H,w) in enumerate(streams):
            p=np.array(p,'f8');v=np.array(v,'f8');tf=(-v[2]*-1+math.sqrt(v[2]**2+2*G*H))/G if v[2]>0 else (v[2]+math.sqrt(v[2]**2+2*G*H))/G; t=np.linspace(0,tf,36); C=p+np.outer(t,v);C[:,2]-=.5*G*t*t; side=np.cross(v*[1,1,0]+1e-6,[0,0,1]);side/=np.linalg.norm(side); fw=np.cross([0,0,1],side)
            for q in range(sheets):
                ww=w*(1+.9*(t/tf))*(1-.15*q); off=fw*((q-1)*.10)+side*r.uniform(-.1,.1)*w; nx=9;u=np.linspace(0,1,nx); V=(C+off)[:,None]+side*((u-.5)[None,:,None]*ww[:,None,None])+fw*(.14*w*np.sin(u*9+q*2)[None,:,None]); 
                cc=np.stack(np.broadcast_arrays(u[None,:],(np.cumsum(np.r_[0,np.diff(t)*np.hypot(1.5,G*t[1:])])*.16)[:,None],np.array(q*3.1+k*7.)),-1); i,j=np.meshgrid(np.arange(35),np.arange(nx-1),indexing='ij');a=i*nx+j;g.add(V.reshape(-1,3),np.stack([a,a+1,a+nx+1,a+nx],-1).reshape(-1,4),'fall',cc.reshape(-1,3),True)
            if spray:
                for q in range(9):
                    a=r.uniform(0,6.28);R=w*r.uniform(1.,2.6)*spray; cc=C[-1]+[math.cos(a)*w*.8,math.sin(a)*w*.8,R*r.uniform(.1,.6)]; yaw=math.atan2(side[1],side[0])+r.uniform(-.5,.5); ax=np.array([math.cos(yaw),math.sin(yaw),0]); th=np.arange(20)/20*6.283; V=[cc]+[cc+(ax*math.cos(x)*1.3+np.array([0,0,1.])*math.sin(x)*.9)*R for x in th]; co=np.zeros((21,3));co[0]=.9; g.add(V,[[0,i+1,(i+1)%20+1] for i in range(20)],'spray',co,True)
        for o in(g.build('falls'),): o.visible_shadow=False
        s.sid=r.choice(len(streams),ndrop,p=np.array([x[3]*x[2] for x in streams])/sum(x[3]*x[2] for x in streams)); s.ph=r.uniform(0,1,ndrop); s.jv=r.normal(0,.28,(ndrop,3));s.j0=r.normal(0,.3,(ndrop,3))
        cl=lib_coll('drops'+str(seed));q=Geo();q.lathe((0,0,0),[(.01,-2.2),(.6,-.8),(.8,0),(.01,1.)],'drop',(1,1,1),n=5);q.build('dr'+str(seed),coll=cl); q=Geo();q.lathe((0,0,0),[(.01,-1.),(1,0),(.01,1.)],'drop',(1,1,1),n=5);q.build('ds'+str(seed),coll=cl)
        P,I=s.pos(0);s.sz=r.uniform(.4,1.3,ndrop)*size; s.o=scatter('droplets'+str(seed),cl,P,I,np.zeros(ndrop),s.sz);s.o.visible_shadow=False; bpy.app.handlers.frame_change_pre.append(s.upd)
    def pos(s,T):
        G=9.8;p=np.array([x[0] for x in s.st],'f8')[s.sid];v=np.array([x[1] for x in s.st],'f8')[s.sid];H=np.array([x[2] for x in s.st])[s.sid];w=np.array([x[3] for x in s.st])[s.sid][:,None]
        tf=(v[:,2]+np.sqrt(v[:,2]**2+2*G*H))/G; life=tf+.45; t=((T/life+s.ph)%1)*life; u=np.minimum(t,tf)[:,None]; P=p+s.j0*w*[1,1,.3]+(v+s.jv*[1,1,.3]*np.sqrt(w)*1.2)*u;P[:,2]-=.5*G*u[:,0]**2
        b=np.maximum(t-tf,0)[:,None]; sp=s.jv*[6,6,0]*np.sqrt(w)*.9; P=P+sp*b; P[:,2]+=np.abs(s.jv[:,2])*9*b[:,0]-.5*G*b[:,0]**2; return P,(b[:,0]>0).astype(int)
    def upd(s,sc,*a):
        T=(sc.frame_current)/30;P,I=s.pos(T);move(s.o,P,I)
        n=_M['fall'].node_tree.nodes['flow']; n.inputs[1].default_value=-T*7.; _M['spray'].node_tree.nodes['sflow'].inputs[1].default_value=(T*.3,0,-T*.9)
from lib import _M
