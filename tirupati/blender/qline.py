"""The darshan queue in the garden inside the horseshoe of Vaikuntam Queue Complex 1 (real footprint and position south of the temple).
The lane plan, railings, sheds and every person are our staging. Temple frame: a = toward the main gopuram, b = north."""
from lib import *
from people import *
from people import c as c8
import pilgrims as pg,temple
from temple import tw
FPS=30
A0,A1,B0,P,K=-99.,-7.,-129.,1.35,48           # lane ends, first lane, lane pitch, number of lanes
lane=lambda k:B0+k*P
way=lambda k:1 if k%2 else -1                   # people walk the lanes back and forth
SHED=[(3,6),(22,25)]                 # lanes under a roof
HK=43;HA=-74.                                 # lane and place of the devotee in the close-up (an open lane near the temple side)
def yard(a,b,m=0): return (A0-9-m<a<A1+12+m) and (B0-5-m<b<lane(K)+6+m)
def stands():
    import assets; g=Geo();Z=.14;st=(.62,.64,.66)
    q=lambda a0,a1,b0,b1,z,mat,col:g.add(np.array([tw(a0,b0,z),tw(a1,b0,z),tw(a1,b1,z),tw(a0,b1,z)]),[[0,1,2,3]],mat,col)
    q(A0-9,A1+12,B0-5,lane(K)+6,.118,'pave',(.84,.80,.74))
    def bar(a0,a1,b,z,w=.045): g.box(tw((a0+a1)/2,b,z),(a1-a0,w,w),'metal',st,rz=temple.ANG)
    for k in range(K+1):                       # steel railings: posts, hand rail, two lower rails; open at alternate ends where the line turns
        b=lane(k)-P/2;a0=A0+(1.5 if k%2 and 0<k<K else -.9);a1=A1-(1.5 if not k%2 and 0<k<K else -.9)
        for z,w in((1.18,.06),(.80,.035),(.42,.035)): bar(a0,a1,b,Z+z,w)
        for a in np.arange(a0,a1+.01,2.3): g.box(tw(a,b,Z+.6),(.06,.06,1.2),'metal',st,rz=temple.ANG)
    for e,s in((A0-.9,-1),(A1+.9,1)):
        for z in(1.18,.80,.42): c=(lane(0)+lane(K-1))/2;g.box(tw(e,c,Z+z),(.05,P*K,.05),'metal',st,rz=temple.ANG)
    for j,(k0,k1) in enumerate(SHED):            # long curved sheds on painted posts
        b0,b1=lane(k0)-P/2-.5,lane(k1)+P/2+.5;n=12;h=lambda u:3.5+1.05*math.sin(math.pi*u);col=[(.035,.14,.30),(.30,.055,.03)][j]
        for i in range(n):
            u,v=i/n,(i+1)/n;V=[tw(x,b0+(b1-b0)*w,h(w)+Z+o) for o in(0,.06) for x,w in((A0+3,u),(A1-3,u),(A1-3,v),(A0+3,v))];g.add(np.array(V),[[0,3,2,1],[4,5,6,7]],'roof',(1.05,.78,.60))
        for a in np.arange(A0+4,A1-3,6.):
            for b in(b0+.5,b1-.5): g.box(tw(a,b,1.9),(.14,.14,3.6),'paint',(.86,.80,.62),rz=temple.ANG);g.box(tw(a,b,.5),(.18,.18,.8),'paint',(.62,.16,.08),rz=temple.ANG)
            for i in range(6): u,v=i/6,(i+1)/6;p,q_=tw(a,b0+(b1-b0)*u,h(u)+.06),tw(a,b0+(b1-b0)*v,h(v)+.06);g.add(np.array([p,q_,q_+[0,0,-.12],p+[0,0,-.12]]),[[0,1,2,3],[3,2,1,0]],'paint',(.86,.80,.62))
        for b in(b0,b1): g.box(tw((A0+A1)/2,b,3.5+Z),(A1-A0-6,.08,.34),'paint',(.93,.74,.20),rz=temple.ANG)
        f=assets.sign('సర్వ దర్శనం','SARVA DARSHAN  ·  QUEUE LINE',(150,20,24),(255,226,140),1600,300)
        for a in(-84,-53,-22): assets.quad(f'qs{j}{a}',tw(a,b0-.10,3.95),5.2,.98,f,temple.ANG-math.pi/2,.25);assets.quad(f'qn{j}{a}',tw(a,b1+.10,3.95),5.2,.98,f,temple.ANG+math.pi/2,.25)
    for a in np.arange(A0,A1+1,11.5):             # lamp posts with little flags
        for k in(0,14,29,K): p=tw(a+4,lane(k)-P/2,0);g.box(p+[0,0,2.9],(.09,.09,5.6),'metal',(.5,.5,.46));g.box(p+[0,0,5.7],(.9,.24,.1),'emit',(1,.95,.82));g.add([p+[0,0,5.2],p+[0,0,4.5],p+[.95,.2,4.8]],[[0,1,2],[2,1,0]],'cloth',(.88,.34,.03))
    g.build('qstands')
def people(seed=5,near=False,clear=()):
    """the line: standing, easing forward lane by lane; feet stay locked to the distance covered"""
    r=np.random.default_rng(seed);a=[];k_=[]
    for k in range(K):
        x=np.arange(A0-.3,A1+.3,.60)+r.uniform(-.13,.13,len(np.arange(A0-.3,A1+.3,.60)));a.append(x);k_.append(np.full(len(x),k))
    a=np.concatenate(a);k_=np.concatenate(k_);n=len(a);b=lane(k_)+np.where(r.random(n)<.5,1,-1)*r.uniform(.04,.25,n);dr=np.where(k_%2,1,-1)
    keep=r.random(n)<.97
    for f in clear: keep&=~f(a,b,k_)
    a,b,k_,dr=a[keep],b[keep],k_[keep],dr[keep];n=len(a);go=(np.random.default_rng(3).random(K)<(.45 if near else .8))[k_]&(np.abs(k_-HK)>1 if near else True);men=r.random(n)<.52;ph=r.uniform(0,6.3,n);o=r.uniform(0,1.3,n);wh=r.normal(0,.13,n)
    L=A1-A0+.6
    def base(f,m):
        t=(f-1)/FPS;d=np.where(go[m],.34*t+.10*(np.sin(1.1*t+ph[m]*.15+k_[m])-np.sin(ph[m]*.15+k_[m])),0);x=A0-.3+((a[m]+dr[m]*d-A0+.3)%L);sw=np.sin(t*(.9+.25*np.sin(ph[m]))+ph[m])
        R=temple.ANG+np.where(dr[m]>0,0,math.pi)+wh[m]+.09*np.sin(t*.55+ph[m]*2);return tw(x,b[m]+.012*sw,.12),R,o[m]*go[m]+d
    wm=r.integers(0,len(pg.MEN),n);wp=r.choice([0,3,5,7,11,13,16,0,3,5,7,13,16,1,4,6,10,15,17,8,9],n)
    pg.crowd('qmen',pg.library(.018 if near else .026,'qm'),wm[men],lambda f:base(f,men))
    Crowd(library(.018 if near else .026,0,'qp'),wp[~men],lambda f:(*base(f,~men),~go[~men]),'qppl');print('in the queue',n)
    return n
# ---------------------------------------------------------------- the devotee in the close-up (invented)
SKN=np.array((.34,.185,.105))
def wface():
    """a woman's face: neck base at the origin, looking +x"""
    sk=SKN;S=SDF();h=np.array([.022,0,.145]);Y=(1,-1);hc=(.016,.011,.009);lip=(.36,.070,.060)
    S.cap([-.008,0,-.06],h-[.014,0,.05],.050,.046,sk,.02);S.ell(h+[-.014,0,.022],[.098,.077,.098],sk,.02);S.ell(h+[.032,0,-.036],[.058,.055,.068],sk,.035);S.ell(h+[.062,0,-.086],[.020,.021,.017],sk,.024)
    for y in Y:
        S.ell(h+[.060,y*.038,-.026],[.024,.021,.021],sk,.022);S.cap(h+[.086,y*.014,.030],h+[.068,y*.048,.032],.0070,.0060,sk,.014);S.ell(h+[-.008,y*.079,-.008],[.014,.009,.026],sk,.008)
        S.cap(h+[.0885,y*.0165,.0115],h+[.0765,y*.047,.0120],.0052,.0040,(.05,.025,.018),.003);S.cap(h+[.0845,y*.019,-.0110],h+[.074,y*.045,-.0080],.0050,.0040,sk*.93,.005);S.ell(h+[.0965,y*.0115,-.028],[.0085,.0070,.0070],sk,.006)
        S.cap(h+[.0935,y*.015,.0300],h+[.0850,y*.036,.0355],.0030,.0026,hc,.003);S.cap(h+[.0850,y*.036,.0355],h+[.0735,y*.053,.0300],.0026,.0016,hc,.003)
        S.cap(h+[.0915,y*.005,-.0520],h+[.0790,y*.0255,-.0505],.0058,.0028,lip,.004);S.cap(h+[.0890,y*.006,-.0610],h+[.0790,y*.0240,-.0520],.0066,.0030,lip,.004)
        S.ell(h+[-.004,y*.086,-.040],[.006,.004,.006],(.85,.55,.12),.001);S.ell(h+[-.004,y*.087,-.056],[.011,.009,.010],(.85,.55,.12),.002);S.ell(h+[-.004,y*.087,-.070],[.004,.004,.005],(.62,.05,.05),.001)
    S.cap(h+[.083,0,.026],h+[.1035,0,-.018],.0068,.0090,sk,.012);S.ell(h+[.1045,0,-.0230],[.0098,.0098,.0090],sk,.008);S.ell(h+[.0985,.0190,-.0255],[.0024,.0024,.0024],(.95,.70,.25),.0005)
    S.ell(h+[-.026,0,.026],[.1005,.0865,.0975],hc,.006);[S.ell(h+[-.010,y*.020,.078],[.083,.062,.050],hc,.008) for y in Y]
    for y in Y: S.cap(h+[.050,y*.046,.068],h+[.006,y*.079,.010],.0115,.0080,hc,.012)
    S.ell(h+[-.125,0,-.03],[.052,.060,.055],hc,.01)
    r=np.random.default_rng(2)                 # strings of jasmine and kanakambaram around the bun
    for j,(R0,x0) in enumerate(((.066,-.095),(.072,-.120),(.066,-.146))):
        for i in range(30): t=2*math.pi*i/30;S.ell(h+[x0+r.uniform(-.004,.004),R0*math.cos(t),-.030+R0*.95*math.sin(t)],[.0095]*3,(.88,.87,.78) if j!=1 else (.92,.34,.05),.001)
    for y in Y:
        for i in range(11): S.ell(h+[-.125+r.uniform(-.006,.006),y*(.066+.006*math.sin(i)),-.045-i*.0145],[.0095,.0095,.0085],(.88,.87,.78) if i%3 else (.92,.34,.05),.001)
    def cf(V,C,i):
        C=C.copy();f=V-h;hair=np.all(np.abs(C-np.array(hc))<1e-6,1);r_=np.sin((f[:,1]*.9+f[:,2]*.2)*900+3*np.sin(f[:,0]*50))*.5+.5;C[hair]*=(.7+1.3*r_[hair]**3)[:,None]
        s_=np.all(np.abs(C-sk)<1e-3,1);C[s_]*=1+(.10*(noise(V[:,0]*100,V[:,1]*100+V[:,2]*130,1.1)[s_]-.5))[:,None];ch=np.hypot(np.abs(f[:,1])-.040,(f[:,2]+.026)*1.1);C[:,0]*=1+.20*np.exp(-(ch/.018)**2)*(f[:,0]>0)*s_
        C[hair&(np.abs(f[:,1])<.0020)&(f[:,0]>-.02)]=sk*.9;C[hair&(np.abs(f[:,1])<.0036)&(f[:,0]>.045)]=(.55,.02,.02)           # parting with a touch of sindoor
        C[s_&(f[:,0]>.05)&(np.hypot(f[:,1],f[:,2]-.0475)<.0068)]=(.60,.012,.02);return C
    V,F,C=S.mesh(.0028,cf);Vs,Fs,Cs=[V],[F],[C];o=len(V)
    for y in Y:
        e=h+np.array([.0705,y*.031,.0008]);G=SDF();G.ell(e,[.0170,.0170,.0170],(.82,.80,.76),.001);ga=np.array([1,-y*.02,-.01]);ga/=np.linalg.norm(ga)
        def ec(V,C,i):
            C=C.copy();d=V-e;d/=np.linalg.norm(d,axis=1)[:,None];a=np.degrees(np.arccos(np.clip(d@ga,-1,1)));C[a<33]=(.060,.026,.012);C[(a<33)&(a>29)]=(.02,.010,.008);C[a<14]=(.004,.004,.004);hl=np.array([.93,.25,.27]);hl/=np.linalg.norm(hl);C[np.degrees(np.arccos(np.clip(d@hl,-1,1)))<5]=(1,1,1);return C
        v,f,c_=G.mesh(.0014,ec);Vs.append(v);Fs.append(f+o);Cs.append(c_);o+=len(v)
    return np.concatenate(Vs),np.concatenate(Fs),np.concatenate(Cs)
def devotee(nf,turn=.5):
    """standing in the line with palms joined; she looks up toward the temple"""
    V,F,C=human(dict(kind='saree',a=c8('0f8f5a'),b=c8('b3123c'),border=c8('e6b23a'),hair='short',skin=2,namaste=1,h=1.),0,.0065,idle=True)
    z0=.86+.53;sh=np.array([.026,0,z0]);nk=sh+[.003,0,.07];dz=0.
    sk=np.all(np.abs(C-np.array(SK[2]))<.02,1);C[sk]=SKN
    bad=(V[:,2]>nk[2]+.085)|((V[:,2]>nk[2]+.030)&(np.abs(V[:,1])<.054))|((V[:,0]>sh[0]+.290)&(V[:,2]>z0-.2));F=F[~bad[F].any(1)]
    p=tw(HA,lane(HK),.12);rz=temple.ANG+(0 if way(HK)>0 else math.pi);B=obj('dv_body',mesh('dv_b',V,F,[MAT('cloth')],None,C,True,link=False),loc=p,rot=(0,0,rz))
    v,f,c_=wface();H=obj('dv_head',mesh('dv_h',v,f,[MAT('skin')],None,c_,True,link=False));v,f,c_=pg.hands();c_=c_*(SKN/np.array((.30,.165,.092)));N=obj('dv_hand',mesh('dv_n',v,f,[MAT('skin')],None,c_,True,link=False))
    R=lambda l:np.array([p[0]+l[0]*math.cos(rz)-l[1]*math.sin(rz),p[1]+l[0]*math.sin(rz)+l[1]*math.cos(rz),p[2]+l[2]])
    H.location=R(nk+[.002,0,.0]);N.location=R(sh+[.262,0,-.100]);N.rotation_euler=(0,0,rz);N.scale=(1.12,1.12,1.12)
    for q in range(0,nf+1,6):                  # slow natural head movement
        t=q/nf;e=ss(.30,.85,t);H.rotation_euler=(.03*math.sin(t*4),-.03*float(e)+.015*math.sin(t*7),rz+turn*float(e)+.03*math.sin(t*5));H.keyframe_insert('rotation_euler',frame=1+q)
    return p
