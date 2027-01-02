"""Artistic depiction of the way to the sanctum and of Sri Venkateswara Swami. No photography is allowed inside, so this follows
traditional painted iconography and the published order of the halls (silver door, Bangaru Vakili with Jaya-Vijaya, inner halls,
Kulasekhara step, garbhagriha). It is not a record of the real interior. Deity at the origin facing +x."""
from lib import *
from people import SDF,figure
from festive import Beads,nmat
from temple import eave
GO=(.86,.50,.12);BK=(.022,.019,.018)
def deity(z0=.62):
    S=SDF();P=lambda x,y,z:[x,y,z];silk=(.86,.50,.03);red=(.55,.012,.03)
    for s in(1,-1): S.cap(P(.02,s*.10,.05),P(.17,s*.12,.035),.055,.045,GO,.02); S.cap(P(0,s*.10,.06),P(0,s*.12,.60),.10,.13,silk,.05); S.cap(P(0,s*.12,.60),P(-.01,s*.11,1.02),.14,.17,silk,.05)
    S.ell(P(0,0,1.06),[.19,.265,.17],silk,.06); S.cap(P(.10,0,.12),P(.12,0,.98),.055,.075,red,.03)
    S.ell(P(0,0,1.22),[.185,.235,.17],GO,.07);S.ell(P(.01,0,1.46),[.185,.275,.19],GO,.07); S.cap(P(0,-.21,1.57),P(0,.21,1.57),.120,.120,GO,.06); S.cap(P(0,0,1.60),P(.01,0,1.80),.075,.065,BK,.04)
    S.ell(P(.02,0,1.915),[.118,.104,.145],BK,.03); S.ell(P(.07,0,1.845),[.062,.070,.062],BK,.03); S.ell(P(.137,0,1.895),[.022,.019,.034],BK,.012); S.ell(P(.126,0,1.838),[.016,.034,.010],(.16,.045,.035),.006)
    for s in(1,-1):
        S.cap(P(0,s*.26,1.58),P(-.02,s*.43,1.30),.082,.062,GO,.04)                                   # front arms
        if s<0: S.cap(P(-.02,s*.43,1.30),P(.25,s*.40,1.10),.056,.044,GO,.03); h=np.array([.29,s*.395,1.045]);d=np.array([.10,0,-1.])      # right hand: varada, palm out, fingers down
        else: S.cap(P(-.02,s*.43,1.30),P(.20,s*.30,1.12),.056,.044,GO,.03); h=np.array([.235,s*.255,1.075]);d=np.array([.10,-.25,-1.])      # left hand resting at the thigh
        d/=np.linalg.norm(d);S.ell(h,[.026,.050,.055],GO,.02)
        for q in range(4): o=h+d*.045+np.array([0,(q-1.5)*.0235,0]);S.cap(o,o+d*(.085 if q in(1,2) else .070),.0125,.010,GO,.005)
        o=h+np.array([.012,-s*.045,.005]);S.cap(o,o+d*.05+np.array([.01,-s*.018,0]),.013,.010,GO,.005)
        S.cap(P(-.05,s*.25,1.58),P(-.08,s*.47,1.42),.080,.064,GO,.04);S.cap(P(-.08,s*.47,1.42),P(.03,s*.455,1.72),.060,.045,GO,.03); S.ell(P(.04,s*.455,1.77),[.032,.042,.047],GO,.02)     # upper arms
        for q in(-1,1): S.cap(P(.055,s*.455+q*.018,1.79),P(.045,s*.455+q*.012,1.865),.0135,.010,GO,.005)
    def cf(V,C,i):
        C=C.copy();x,y,z=V.T;sk=(np.abs(C-np.array(silk)).sum(1)<1e-4);C[sk&((z*9)%1<.16)]=(.70,.10,.03);C[sk&(z<.20)]=red;C[(np.abs(C-np.array(red)).sum(1)<1e-4)&((z*16)%1<.28)]=(.92,.62,.10)
        for s in(1,-1): C[(x>.10)&(np.hypot(y-s*.040,(z-1.925)*1.9)<.020)]=(.75,.72,.66)
        return C
    V,F,C=S.mesh(.0062,cf);mesh('deity',V*[1.,1.10,1.]+[0,0,z0],F,[MAT('deity')],None,C,True)
    g=Geo();B=Beads();Z=z0;gold='gold';J=lambda p,i,s:B.add(np.asarray(p,'f8')+[0,0,Z],i,s)
    # tall kirita crown with jewelled bands
    g.lathe((.005,0,Z+1.985),[(.01,-.02),(.128,0),(.140,.03),(.132,.07),(.150,.10),(.146,.16),(.138,.25),(.122,.36),(.098,.47),(.070,.55),(.046,.60),(.052,.625),(.030,.655),(.018,.69),(.030,.72),(.012,.755),(.002,.79)],gold,n=48)
    for z,r_,i,s in((.045,.143,3,.015),(.075,.146,2,.018),(.105,.156,3,.015),(.165,.149,3,.013),(.255,.141,3,.013),(.36,.125,3,.013),(.47,.101,3,.012),(.55,.073,3,.012)): n=int(2*math.pi*r_/(s*1.02));t=np.arange(n)/n*6.283;J(np.c_[.005+r_*np.cos(t),r_*np.sin(t),np.full(n,1.985+z)],i,s)
    for w,(z,rr,s) in enumerate(((.210,.149,.034),(.305,.136,.030),(.415,.116,.026),(.51,.090,.020))):
        for q,a in enumerate((-1.3,-.87,-.43,0,.43,.87,1.3)): c=np.array([rr*math.cos(a)+.005,rr*math.sin(a),1.985+z]);J([c],2 if q%2 else 5,s);g.lathe((c[0]-.004*math.cos(a),c[1]-.004*math.sin(a),c[2]+Z),[(.002,-s*1.05),(s*.9,-s*.3),(s*.9,s*.3),(.002,s*1.5)],gold,n=10)
    g.lathe((.150,0,Z+2.13),[(.002,-.07),(.038,-.03),(.046,.02),(.026,.07),(.002,.12)],gold,n=14,sx=.35);J([[.170,0,2.14]],2,.040)
    # Tirunamam: broad white pads over the brow and eyes, dark red centre line
    t=np.linspace(-1,1,9)
    for s in(1,-1):
        V=[];
        for z in np.linspace(1.865,2.055,9):
            w0,w1=.020+.012*max(0,(z-1.90))*5,.066+.016*max(0,z-1.9)*5
            for y in(w0,(w0+w1)/2,w1): V.append((.150-.9*y*y*2.2-.25*max(0,z-1.99)*0+.004,s*y,z+Z))
        g.add(np.array(V),[[k*3+j,k*3+j+1,k*3+j+4,k*3+j+3][::s] for k in range(8) for j in(0,1)],'plain',(.92,.90,.84))
    g.box((.158,0,Z+1.868),(.008,.06,.022),'plain',(.92,.90,.84)); g.box((.160,0,Z+1.965),(.008,.016,.17),'plain',(.50,.01,.015)); g.lathe((.131,0,Z+1.800),[(.001,-.014),(.014,0),(.001,.014)],'plain',(.9,.88,.82),n=10)
    for s in(1,-1):      # makara ear ornaments, shoulder epaulettes, armlets and bracelets
        g.lathe((.045,s*.135,Z+1.855),[(.005,-.055),(.045,-.03),(.050,0),(.040,.035),(.01,.055)],gold,n=16,sy=.5);J([[.075,s*.145,1.855]],2,.030);J([[.05,s*.135,1.785]],3,.026)
        g.lathe((.0,s*.335,Z+1.60),[(.01,-.05),(.105,-.02),(.115,.01),(.07,.06),(.02,.09)],gold,n=20)
        for (c,d,r_) in(((-.005,s*.35,1.44),(-.02,s*.17,-.28),.085),((.16,s*(.41 if s<0 else .345),1.165),(.27,0,-.2),.056),((-.068,s*.37,1.49),(-.03,s*.22,-.16),.078),((.01,s*.457,1.65),(.11,-s*.015,.30),.056)):
            c,d=np.array(c),np.array(d);d=d/np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);n=26;a=np.arange(n)/n*6.283
            for k,i in((-.018,1),(0,2),(.018,1)): J(c+d*k+r_*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v),3 if k==0 else 1,.020)
    # chakra (right upper hand) and shankha (left upper hand)
    cx=np.array([.045,-.455,1.995+Z]);a=np.linspace(0,6.283,65)[:-1]
    for r0,r1 in((.100,.124),(.018,.040)):
        V=np.r_[[np.array([x,r_*math.cos(q),r_*math.sin(q)])+cx for x,r_ in((-.011,r0),(-.011,r1),(.011,r1),(.011,r0)) for q in a]];n=64;k=np.arange(n);j=(k+1)%n;F=np.concatenate([np.stack([k+n*p,j+n*p,j+n*((p+1)%4),k+n*((p+1)%4)],1) for p in range(4)]);g.add(V,F,gold,(1,1,1),True)
    for q in range(16): w=q/16*6.283;c,s_=math.cos(w),math.sin(w);g.add([cx+[0,.03*c-.006*s_,.03*s_+.006*c],cx+[0,.03*c+.006*s_,.03*s_-.006*c],cx+[0,.105*c+.006*s_,.105*s_-.006*c],cx+[0,.105*c-.006*s_,.105*s_+.006*c]],[[0,1,2,3],[3,2,1,0]],gold)
    for q in range(8): w=q/8*6.283;e=cx+[0,.12*math.cos(w),.12*math.sin(w)];tp=cx+[0,.175*math.cos(w),.175*math.sin(w)];n_=np.array([0,-math.sin(w),math.cos(w)])*.018;g.add([e-n_+[.01,0,0],e+n_+[.01,0,0],tp,e-n_-[.01,0,0],e+n_-[.01,0,0]],[[0,1,2],[4,3,2]],gold)
    J(np.c_[np.full(24,.05),-.455+.112*np.cos(np.arange(24)/24*6.283),1.995+.112*np.sin(np.arange(24)/24*6.283)],2,.016)
    g.lathe((.045,.455,Z+1.90),[(.004,-.03),(.020,.0),(.050,.055),(.066,.10),(.058,.135),(.040,.160),(.028,.175),(.016,.195),(.003,.21)],'plain',(.90,.87,.80),n=24); g.lathe((.045,.455,Z+1.90),[(.045,.035),(.056,.05),(.05,.065)],gold,n=24); g.lathe((.045,.455,Z+2.065),[(.032,-.01),(.034,.01),(.012,.045),(.002,.065)],gold,n=20)
    for s in(1,-1):
        for q in range(5): J([[.045,.455+s*(.065+.014*q),2.00+.03*math.sin(q*.9)]],[0,1,2][q%3],.024)
    # necklaces, kavacham, Lakshmi on the chest, belt
    def loop(w,z0_,z1_,x0,x1,i,s,alt=None):
        m=int((2*abs(z0_-z1_)+w*2)/(s*.9));t=np.linspace(-1,1,m);y=w*np.sign(t)*np.abs(t)**.75;z=z1_+(z0_-z1_)*np.abs(t)**2.1;xf=x0+(x1-x0)*(1-np.abs(t)**1.6);I=np.full(m,i)
        if alt is not None: I[(np.arange(m)//3)%2==1]=alt
        J(np.c_[xf,y,z],I,s)
    loop(.10,1.70,1.64,.08,.135,3,.022);loop(.13,1.69,1.585,.09,.19,2,.026,1);loop(.17,1.67,1.51,.10,.215,1,.030,3);loop(.20,1.66,1.43,.10,.222,5,.028,1)
    for s in(1,-1): g.lathe((.205,s*.085,Z+1.50),[(.002,-.035),(.030,-.01),(.034,.01),(.015,.045),(.002,.06)],gold,n=12,sx=.5);J([[.225,s*.085,1.505]],2,.020)
    for z,i,s in((1.155,1,.030),(1.125,2,.034),(1.095,1,.030)): a=np.linspace(-1.5,1.5,44);J(np.c_[.205*np.cos(a),.275*np.sin(a),np.full(44,z)],i,s)
    g.box((.215,0,Z+1.125),(.03,.10,.10),gold);J([[.235,0,1.125]],2,.046)
    for k in range(7): a=-1.05+k*.35;J(np.c_[np.full(7,.205*math.cos(a)+.01),np.full(7,.275*math.sin(a)),1.07-np.arange(7)*.022],[1,3][k%2],.022)
    def rope(w,z0_,z1_,x0,x1,i,s,rad,alt,blk=5):
        m=int((2*abs(z0_-z1_)+w*2)/(s*.95));t=np.linspace(-1,1,m);y=w*np.sign(t)*np.abs(t)**.75;z=z1_+(z0_-z1_)*np.abs(t)**2.1;xf=x0+(x1-x0)*(1-np.abs(t)**1.6);ce=np.c_[xf,y,z];tn=np.gradient(ce,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];u=np.cross(tn,[1.,0,0]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9
        for q in range(6): a_=q/6*6.283+np.arange(m)*.55;J(ce+rad*(np.cos(a_)[:,None]*u+np.sin(a_)[:,None]*np.array([1.,0,0])),np.where((np.arange(m)//blk)%2,i,alt),s)
    # flower garlands: shoulders to knees, roses, marigold, tulasi, jasmine
    rope(.215,1.68,1.22,.12,.245,5,.026,.022,3,9);rope(.265,1.67,.98,.10,.262,2,.030,.030,3,6);rope(.315,1.66,.72,.08,.265,0,.033,.036,1,5);rope(.365,1.65,.42,.06,.262,5,.034,.038,4,4)
    for s in(1,-1):
        for w,i,z1_ in((.335,3,.42),(.375,4,.55)): t=np.linspace(0,1,30);[J(np.c_[.07+.06*t+.018*np.cos(t*40+h_),s*(w-.02*t)+.018*np.sin(t*40+h_),1.62-(1.62-z1_)*t],np.where(np.arange(30)//4%2,i,5),.036) for h_ in(0,2.1,4.2)]
    # pedestal
    g.lathe((0,0,0),[(.95,0),(.95,.12),(.85,.16),(.72,.20),(.72,.30),(.82,.34),(.82,.40),(.66,.44)],gold,n=8)
    for z,r_,up in((.44,.60,1),(.56,.56,-1)):
        for q in range(22): a=q/22*6.283;g.lathe((r_*math.cos(a),r_*math.sin(a),z),[(.01,-.05),(.07,0),(.075,.04),(.03,.10),(.005,.12)],gold,n=8)
    g.lathe((0,0,.5),[(.50,0),(.56,.06),(.52,.12),(.01,.125)],gold,n=40)
    # prabhavali arch behind
    for R_,i,s in((.83,3,.026),(.87,2,.036),(.915,1,.040),(.96,0,.044),(1.01,3,.040),(1.055,2,.044),(1.105,1,.046),(1.155,0,.048)): a=np.linspace(-.25,math.pi+.25,int(R_*3.6/(s*.9)));J(np.c_[np.full(len(a),-.32),R_*np.cos(a),1.72+1.22*R_*np.sin(a)],i,s)
    a=np.linspace(-.25,math.pi+.25,80);V=np.r_[[(-.36,r_*math.cos(q),Z+1.72+1.22*r_*math.sin(q)) for r_ in(.80,1.20) for q in a]];k=np.arange(79);g.add(V,np.stack([k,k+1,k+81,k+80],1),gold,(1,1,1));
    g.add([(-.46,y_,z_) for y_,z_ in((-1.3,.2),(1.3,.2),(1.3,3.9),(-1.3,3.9))],[[0,1,2,3]],'cloth',(.34,.008,.03))
    for q in a[2:-2:4]: g.lathe((-.34,1.22*math.cos(q),Z+1.72+1.22*1.22*math.sin(q)),[(.01,-.06),(.05,0),(.03,.07),(.003,.13)],gold,n=8)
    for s in(1,-1):
        g.box((-.34,s*.98,Z+.35),(.14,.34,2.0),gold);
        for q in range(9): g.rectsweep((-.34,s*.98,Z-.5+q*.22),.07,.17,[(0,0),(.03,.03),(.03,.07),(0,.10)],gold)
    o=g.build('deity_orn');o.scale=(1,1.10,1);o=B.build('jewels');o.scale=(1,1.10,1);o.location=(0,0,0);o.rotation_euler=(0,0,0)
def lampstand(g,fl,p,h=1.5,n=5,tiers=3):
    x,y,z=p;g.lathe(p,[(.22,0),(.20,.05),(.07,.10),(.035,.16),(.05,.3),(.03,.36)]+[(.028,h*.7),(.05,h*.72),(.03,h)],'gold',n=18)
    for t in range(tiers):
        r_=.21-.045*t;zz=h*.62+t*h*.17;g.lathe((x,y,z+zz),[(.02,-.03),(r_*.7,-.01),(r_,.03),(r_*.97,.035),(r_*.5,.015),(.02,.02)],'gold',n=20)
        for k in range(n): a=k/n*6.283+t;fl.append((x+r_*.93*math.cos(a),y+r_*.93*math.sin(a),z+zz+.035,1.))
    g.lathe((x,y,z+h),[(.03,0),(.05,.04),(.02,.10),(.03,.14),(.004,.2)],'gold',n=12)
def hanging(g,fl,p,L):
    x,y,z=p;g.box((x,y,z-L/2),(.010,.010,L),'gold')
    for q in range(int(L/.16)): g.lathe((x,y,z-q*.16),[(.004,-.02),(.016,0),(.004,.02)],'gold',n=6)
    g.lathe((x,y,z-L),[(.01,-.10),(.05,-.07),(.13,-.02),(.15,.02),(.145,.025),(.07,0),(.01,.0)],'gold',n=18)
    for k in range(3): a=k*2.09+.5;fl.append((x+.12*math.cos(a),y+.12*math.sin(a),z-L+.025,.9))
def lit(p,e,col=(1,.56,.22),r=.12,flick=0,nf=300):
    L=bpy.data.lights.new('o','POINT');L.energy=e;L.color=col;L.shadow_soft_size=r;o=bpy.data.objects.new('o',L);bpy.context.scene.collection.objects.link(o);o.location=p
    if flick:
        for f in range(1,nf+10,4): L.energy=e*(1+flick*(.6*math.sin(f*.23+p[0]*3+p[1])+.4*math.sin(f*.51+p[1]*5)));L.keyframe_insert('energy',frame=f)
    return o
def doorway(g,x,w,h,mat,col,Wd,H,leaves=True,th=.55):
    for s in(1,-1):
        g.box((x,s*(Wd+w)/2,H/2),(th,Wd-w,H),'carved',(.42,.33,.25)); g.box((x+th/2+.04,s*(w+.22),h/2),(.12,.44,h),mat,col)
        for q in range(9): g.rectsweep((x+th/2+.07,s*(w+.22),.1+q*h/9),.05,.17,[(0,0),(.03,.03),(.03,h/9-.10),(0,h/9-.06)],mat,col)
        if leaves:       # open leaves folded against the passage, each with embossed panels
            g.box((x-th/2-w*.48,s*(w-.03),h/2-.05),(w*.94,.07,h-.1),mat,col)
            for a in range(2):
                for b in range(5): g.box((x-th/2-w*(.25+a*.47),s*(w-.075),.35+b*(h-.4)/5),(w*.36,.03,(h-.4)/5*.78),mat,np.array(col)*.9);g.lathe((x-th/2-w*(.25+a*.47),s*(w-.09),.35+b*(h-.4)/5),[(.01,-.12),(.085,-.05),(.10,0),(.085,.05),(.01,.12)],mat,col,n=12,sy=.3)
    g.box((x,0,(H+h)/2),(th,2*w+.02,H-h),'carved',(.42,.33,.25)); g.box((x+th/2+.05,0,h+.20),(.14,2*w+1.0,.42),mat,col); g.rectsweep((x+th/2+.05,0,h+.40),.07,w+.55,eave(.22,.20),mat,col)
    for k in range(7): y=(k-3)*(2*w+.5)/7;g.lathe((x+th/2+.13,y,h+.20),[(.01,-.15),(.10,-.07),(.13,0),(.10,.07),(.01,.17)],mat,col,n=14,sx=.35)
def pillar(g,x,y,H,col=(.55,.44,.33),b=.36):
    g.box((x,y,.30),(b*1.5,b*1.5,.60),'carved',col);g.box((x,y,1.0),(b,b,.8),'carved',col);g.lathe((x,y,1.4),[(b*.5,0),(b*.56,.04),(b*.46,.08),(b*.44,.55),(b*.54,.60),(b*.44,.66),(b*.43,1.05),(b*.52,1.1)],'carved',col,n=16);g.box((x,y,2.72),(b,b,.45),'carved',col)
    for s in((1,0),(-1,0),(0,1),(0,-1)): g.lathe((x+s[0]*b*.5,y+s[1]*b*.5,1.0),[(.01,-.22),(.11,-.14),(.13,0),(.11,.14),(.01,.24)],'carved',np.array(col)*1.15,n=12,sx=.3 if s[0] else 1,sy=.3 if s[1] else 1);g.box((x+s[0]*b*.75,y+s[1]*b*.75,H-.42),(.34 if s[0] else .30,.34 if s[1] else .30,.24),'carved',col)
    g.rectsweep((x,y,2.94),b*.5,b*.5,[(0,0),(.05,.05),(.14,.16),(.14,.24),(.02,.30),(0,H-3.0)],'carved',col)
def build(nf):
    world('kloofendal_48d_partly_cloudy_puresky.hdr',.004);sc=bpy.context.scene;sc.cycles.use_light_tree=True;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=3
    g=Geo();B=Beads();fl=[];H=4.7;deity(); ST=(.40,.32,.25)
    g.box((21,0,-.05),(52,15,.1),'polish',(.34,.27,.21)); g.box((21,0,H+.15),(52,15,.3),'carved',(.36,.28,.21))
    # sanctum chamber
    g.box((-1.75,0,H/2),(.3,5,H),'carved',(.20,.14,.10));[g.box((.3,s*2.15,H/2),(4.2,.3,H),'carved',(.24,.17,.12)) for s in(1,-1)]
    for s in(1,-1):
        lampstand(g,fl,(.95,s*1.02,0),1.35);lampstand(g,fl,(-.9,s*1.62,0),1.9); hanging(g,fl,(.75,s*.98,H),1.35);hanging(g,fl,(.1,s*1.65,H),1.5)
        for k in range(8): B.drop((-1.55,s*(1.28+k*.11),4.1),3.0-.9*abs(math.sin(k)),[0,1,2,3][k%4],.085)
    for k in range(17): B.drop((-1.54,-1.1+k*.1375,4.55),.50+.35*abs(k-8)/8,[0,2,1,3][k%4],.085)
    doorway(g,2.4,1.02,3.15,'gold',(1,1,1),2.4,H); g.box((2.4,0,.09),(.7,2.04,.18),'gold')                         # Kulasekhara step
    for k in range(5): B.swag((2.85,-1.1+k*.44,3.12),(2.85,-1.1+(k+1)*.44,3.12),.20,[0,1][k%2],.075,alt=3);B.drop((2.86,-1.1+k*.44,3.12),.36,2,.075)
    for s in(1,-1): B.swag((2.86,s*1.10,3.2),(2.86,s*1.14,.25),0,0,.10,alt=1)
    # inner halls
    for s in(1,-1):
        g.box((7.5,s*2.75,H/2),(10,.4,H),'carved',(.34,.26,.19))
        for k in range(4): pillar(g,4.3+k*2.35,s*2.15,H,(.50,.39,.28),.34)
        for k in range(4): hanging(g,fl,(4.3+k*2.35,s*1.18,H),1.35+.12*(k%2)); 
        for k in range(3): lampstand(g,fl,(5.5+k*2.35,s*2.1,0),1.45)
        for k in range(3): B.swag((4.3+k*2.35,s*1.92,3.3),(4.3+(k+1)*2.35,s*1.92,3.3),.40,[0,2][k%2],.085,alt=1)
    for k in range(4): x=4.3+k*2.35;g.box((x,0,H-.18),(.34,5,.36),'carved',(.42,.32,.23)); B.swag((x+.2,-2,H-.40),(x+.2,0,H-.40),.30,1,.085,alt=0);B.swag((x+.2,0,H-.40),(x+.2,2,H-.40),.30,1,.085,alt=0)
    doorway(g,12.6,1.30,3.35,'gold',(1,1,1),7.0,H)            # Bangaru Vakili
    V,F=figure('stand',1);V=np.asarray(V,'f8');V=V*(2.35/(V[:,2].max()-V[:,2].min()));V[:,2]-=V[:,2].min()
    for s in(1,-1): W_=V.copy();W_[:,1]*=s;mesh(f'dw{s}',W_+[13.35,s*2.45,.42],F if s>0 else [f[::-1] for f in F],[MAT('gold')],None,np.ones((len(V),3)),True);g.box((13.35,s*2.45,.2),(.95,.95,.42),'gold');lampstand(g,fl,(14.1,s*1.72,0),1.5); B.swag((13.1,s*1.45,3.3),(13.1,s*1.45,.3),0,2,.11,alt=3)
    for k in range(6): B.swag((13.05,-1.4+k*.467,3.35),(13.05,-1.4+(k+1)*.467,3.35),.22,[0,1][k%2],.09,alt=3);B.drop((13.06,-1.4+k*.467,3.35),.42,[2,4][k%2],.09)
    # pillared mandapam
    for k in range(6):
        x=15.6+k*3.1;g.box((x,0,H-.18),(.42,14,.36),'carved',(.44,.34,.25))
        for s in(1,-1):
            pillar(g,x,s*2.55,H,(.58,.45,.33),.44);pillar(g,x,s*5.3,H,(.50,.39,.29),.44);hanging(g,fl,(x+1.5,s*1.55,H),1.3)
            lampstand(g,fl,(x,s*1.95,0),1.25,5,2)
            if k<5: B.swag((x,s*2.28,3.35),(x+3.1,s*2.28,3.35),.50,[0,1,2][k%3],.11,alt=3);B.drop((x,s*2.27,3.35),1.3,[2,0][k%2],.11,alt=1)
    for s in(1,-1): g.box((23,s*7.1,H/2),(21,.4,H),'carved',(.36,.28,.21))
    doorway(g,33.6,1.5,3.5,'silver',(.80,.81,.84),7.0,H)        # Vendi Vakili, silver
    for s in(1,-1): g.box((39,s*2.3,H/2),(10.5,.5,H),'carved',(.46,.37,.28));[lampstand(g,fl,(35.6+k*2.6,s*1.75,0),1.25,5,2) for k in range(3)]
    g.build('sanct');o=B.build('sflow');o.location=(0,0,0);o.rotation_euler=(0,0,0)
    # flames
    cl=lib_coll('flm')
    for k in range(3): q=Geo();q.lathe((0,0,0),[(.002,0),(.011,.012),(.013,.026),(.008,.046),(.001,.072+.008*k)],'plain',(1,1,1),n=8);o=q.build(f'fl{k}',coll=cl);o.data.materials[0]=nmat(f'flame{k}',(1,.50+.05*k,.12),11.)
    fl=np.array(fl);r=np.random.default_rng(2);n=len(fl);ph=r.uniform(0,6.28,n);o=scatter('flames',cl,fl[:,:3],r.integers(0,3,n),np.zeros(n),1.15*fl[:,3])
    def up(s,*a): f=s.frame_current;a_=o.data.attributes['iscl'].data;a_.foreach_set('value',(1.15*fl[:,3]*(1+.10*np.sin(f*.34+ph)+.07*np.sin(f*.71+2*ph))).astype('f4'));o.data.update_tag()
    bpy.app.handlers.frame_change_pre.append(up)
    for s in(1,-1):
        lit((1.25,s*1.0,1.75),34,flick=.08,nf=nf);lit((.4,s*1.5,2.9),22,flick=.08,nf=nf);lit((-.75,s*1.3,1.3),20,nf=nf)
        for k in range(4): lit((4.3+k*2.35,s*1.1,3.05),26,flick=.07,nf=nf)
        for k in range(6): lit((17.1+k*3.1,s*1.5,3.1),95,flick=.06,nf=nf);lit((15.6+k*3.1,s*4.,2.6),75)
        for k in range(3): lit((35.6+k*2.6,s*1.5,1.7),40)
        lit((14.5,s*1.3,1.9),60,flick=.06,nf=nf)
    lit((1.75,0,3.75),120,(1,.76,.50),.2);lit((3.6,.9,3.9),55,(1,.76,.50),.2);lit((3.6,-.9,3.9),55,(1,.76,.50),.2);lit((1.9,0,.9),22,(1,.66,.34),.3)
    haze((.16,.075,.03),9,70)
