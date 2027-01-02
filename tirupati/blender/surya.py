"""A tall painted gopuram in Tirupati town for the sun time-lapse and the night flight.
Artist's design in the style of the richly painted south Indian towers; not a model of any one temple. Local frame: x = toward the camera (east), y = width.
Every storey has a real opening through front wall, hollow chamber and back wall, so the sun is really seen through it."""
from lib import *
from people import SDF,figure,c as c8
from temple import eave,kalasam,vault,sala,kuta
from assets import *
from terrain import *
import geo,hashlib
FPS=30
O=np.array(geo.ll(79.41847,13.62980),'f8')               # street in the old town by the Govindaraja Swamy temple
TIERS=8;HW,HD,TW_,TD=13.2,7.6,6.4,2.9;BASE=6.4
CREAM,PEACH,BLUE,TEAL,PINK,GOLD_,GREEN,RED,LILAC=[c8(h) for h in('f4dfb4','eeb184','2f6fc4','28a7a0','ef7f9c','f2b42c','4fa95a','cf3f33','a98bd0')]
PAL_=[BLUE,PINK,GREEN,GOLD_,TEAL,RED,LILAC]
def levels():
    """(z, storey height, half width, half depth, half opening, opening z0, opening z1)"""
    L=[];z=BASE
    for t in range(TIERS):
        u=t/TIERS;H=5.9-2.0*t/(TIERS-1);w=HW+(TW_-HW)*u;d=HD+(TD-HD)*u;o=1.75-.85*t/(TIERS-1);z0=z+.55;L.append((z,H,w,d,o,z0,z0+min(H*.60,3.6)));z+=H
    return L,z
def holes(): return [(l[5]+l[6])/2 for l in levels()[0]]
# ---- sculpted gods, attendants and guardians, painted
def _deva(a):
    kind,seed,vox=a;r=np.random.default_rng(seed*7+kind);sk=[c8(h) for h in('f0c79a','e9b27c','7fb6e0','8ccf9a','f3d8b0')][r.integers(5)];cl,c2=[PAL_[i] for i in r.choice(7,2,replace=False)];S=SDF();J=GOLD_
    tilt=.06*(1 if seed%2 else -1);hip=np.array([0,tilt,.84]);ch=np.array([0,-tilt*.6,1.22]);hd=np.array([.02,tilt*.3,1.60])
    if kind==2:           # seated on a lotus
        S.ell([0,0,.16],[.34,.44,.16],PINK,.03);S.ell([0,0,.30],[.24,.30,.10],cl,.05);[S.cap([.10,y*.14,.33],[.16,y*.36,.28],.085,.075,cl,.04) for y in(1,-1)];[S.cap([.16,y*.36,.28],[.26,-y*.06,.28],.07,.05,cl,.03) for y in(1,-1)];hip=np.array([0,0,.42]);ch=np.array([0,0,.78]);hd=np.array([.02,0,1.15])
    else:
        bend=.20 if kind==1 else .05
        for y in(1,-1): k=np.array([.10+(bend if y>0 else 0),y*(.13+bend*.5),.45]);f=np.array([0,y*(.12+bend*.3),.06]);S.cap(hip+[0,y*.08,0],k,.105,.085,cl,.04);S.cap(k,f,.075,.05,cl if seed%3 else sk,.03);S.cap(f,f+[.14,0,-.02],.05,.04,sk,.02)
        S.cap(hip+[.10,0,.02],[.13,tilt,.30],.045,.065,c2,.02);S.cap([0,-.3,.03],[0,.3,.03],.06,.06,CREAM,.02)
    S.cap(hip,ch,.125,.155,sk,.05);S.cap(ch+[0,.13,.06],ch+[0,-.13,.06],.085,.085,sk,.05);S.cap(hip+[0,-.13,.04],hip+[0,.13,.04],.055,.055,J,.02);S.cap(ch+[.13,-.08,.07],ch+[.13,.08,.07],.032,.032,J,.02)
    n=[2,4,3,2,5][kind]
    for y in(1,-1):
        for q in range(n if kind==1 else (1 if kind in(0,3) else 2)):
            an=(-.5+q*.42) if kind==1 else (-.6+q*1.25);s0=ch+[0,y*.19,.05];el=s0+np.array([.05-.05*q,y*.24*math.cos(an),.24*math.sin(an)]);ha=el+np.array([.07,y*.13*math.cos(an+.7),.20*math.sin(an+.9)+.03]);S.cap(s0,el,.050,.042,sk,.03);S.cap(el,ha,.042,.032,sk,.02);S.ell(el,[.055,.055,.03],J,.01)
            if kind==1: S.cap(ha,ha+[0,y*.05,.16],.022,.03,[J,RED,BLUE][q%3],.01)
    S.cap(ch+[0,0,.12],hd-[0,0,.05],.05,.05,sk,.03);S.ell(hd,[.100,.088,.115],sk,.02);S.lathe if 0 else None
    for q in range(4): S.ell(hd+[-.01,0,.10+q*.065],[.095-.017*q]*2+[.05],J if q%2==0 else c2,.02)
    for y in(1,-1): S.ell(hd+[0,y*.10,-.04],[.03,.03,.05],J,.01)
    if kind in(1,4):       # flaming halo behind
        for q in range(15): t=-.35+q/14*(math.pi+.7);S.ell([-.16,.62*math.cos(t)+tilt*.3,ch[2]+.12+.62*math.sin(t)],[.05,.095,.095],c2 if q%2 else J,.02)
    def cf(V,C,i):
        C=C.copy();f=V-hd;fr=f[:,0]>.05;[C.__setitem__(fr&(np.hypot(f[:,1]-y,(f[:,2]-.02)*1.5)<.018),(.01,.01,.01)) for y in(.034,-.034)];C[fr&(np.abs(f[:,1])<.03)&(np.abs(f[:,2]+.055)<.008)]=(.5,.03,.03);m=np.all(np.abs(C-np.array(cl))<1e-6,1);C[m&((V[:,2]/.09)%1<.16)]=J;return C
    return S.mesh(vox,cf)
def devas():
    KI=[(k,s) for k in(0,1,2,3,4) for s in range(5)];src=hashlib.md5(open(__file__).read().split('def _deva')[1].split('def devas')[0].encode()).hexdigest()[:8];f=f'{ROOT}/data/cache/deva_{src}.npz'
    if not os.path.exists(f):
        import multiprocessing as mp
        with mp.get_context('fork').Pool(3) as P: R=P.map(_deva,[(k,s,.030) for k,s in KI])
        np.savez(f,**{f'{q}{j}':r[i] for j,r in enumerate(R) for i,q in enumerate('VFC')})
    D=np.load(f);cl=lib_coll('devas');[mesh(f'deva_{j:02d}',D[f'V{j}'],D[f'F{j}'],[MAT('paint')],None,D[f'C{j}'],True,coll=cl) for j in range(len(KI))];return cl
def tower():
    g=Geo();r=np.random.default_rng(11);P=[];I=[];R=[];S=[];LV,zt=levels();m='plaster'
    def fig(k,p,rz,s): P.append(p);I.append(k*5+int(r.integers(5)));R.append(rz+r.uniform(-.12,.12));S.append(s*r.uniform(.95,1.05))
    def ring(w,d,o,z0,z1,p,col,mat=m,lo=None,hi=None):
        """band round the storey, broken at the openings front and back"""
        cut=not(hi is None) and z1>lo and z0<hi
        for s in(1,-1):
            if cut: [g.box((s*(d+p/2),y*(w+p+o)/2,(z0+z1)/2),(p,w+p-o,z1-z0),mat,col) for y in(1,-1)]
            else: g.box((s*(d+p/2),0,(z0+z1)/2),(p,2*(w+p),z1-z0),mat,col)
            g.box((0,s*(w+p/2),(z0+z1)/2),(2*d,p,z1-z0),mat,col)
    # granite base with the great doorway
    for y in(1,-1):
        g.rectsweep((0,y*(HW+2.1)/2+y*.25,0),HD+.5,(HW-2.1)/2+.25,[(.5,0),(.5,.5),(.25,.65),(.35,.9),(.1,1.1),(0,1.3),(0,4.6),(.2,4.8),(.5,5.2),(.5,5.5),(.2,5.8),(0,BASE)],'carved',(.62,.52,.40))
        for k in range(7): [g.box((s*(HD+.62),y*(2.9+k*1.65),2.9),(.3,.36,3.4),'carved',(.66,.56,.44)) for s in(1,-1)]
    g.box((0,0,5.75),(2*HD+1,5.2,1.3),'carved',(.62,.52,.40));g.box((0,0,2.6),(.3,4.2,5.2),'goldpaint',(.55,.36,.18))
    for t,(z,H,w,d,o,a,b) in enumerate(LV):
        col=[CREAM,PEACH][t%2];wall=np.array(PAL_[t%7])*.55+np.array(CREAM)*.25;w_=w-.55;d_=d-.55;th=.55;zc=z+H*.72
        # hollow storey: four walls, front and back pierced by the opening
        for s in(1,-1):
            x=s*(d_-th/2);[g.box((x,y*(w_+o)/2,(z+zc)/2),(th,w_-o,zc-z),m,wall) for y in(1,-1)];g.box((x,0,(z+a)/2),(th,2*o,a-z),m,wall);g.box((x,0,(b+zc)/2),(th,2*o,zc-b),m,wall);g.box((0,s*(w_-th/2),(z+zc)/2),(2*d_,th,zc-z),m,wall)
            # painted frame, pillars and a small balcony round the opening
            f=s*(d_+.10)
            for y in(1,-1): g.box((f+s*.16,y*(o+.20),(a+b)/2),(.5,.34,b-a+.3),'paint',[BLUE,RED,TEAL][t%3]);g.box((f+s*.18,y*(o+.20),b-.25),(.62,.50,.25),'goldpaint',(1,1,1));g.box((f+s*.18,y*(o+.20),a+.2),(.62,.50,.3),'paint',GOLD_)
            g.box((f+s*.25,0,b+.16),(.8,2*o+1.5,.30),'paint',CREAM);g.rectsweep((s*(d_+.2),0,b+.30),.30,o+.85,eave(.55,.45),'paint',PAL_[(t+2)%7]);sala(g,(s*(d_+.15),0,b+.82),2*o+1.3,1.1,H*.30,m,PINK if t%2 else GOLD_,0 if s>0 else math.pi)
            g.box((f+s*.35,0,a-.14),(1.1,2*o+1.1,.24),m,CREAM)
        g.box((0,0,z+.12),(2*d_,2*w_,.24),m,CREAM)
        for k,(h0,h1,p,cc) in enumerate(((0,.05,.50,PAL_[(t+1)%7]),(.05,.085,.62,GOLD_),(.085,.12,.50,CREAM))): ring(w_,d_,o+.6,z+H*h0,z+H*h1,p,cc,'paint',a-.2,b)
        n=int(w_*2/1.25)                          # pilasters with niches between them
        for k in range(n+1):
            y=-w_+2*w_*k/n
            if abs(y)<o+.75: continue
            for s in(1,-1): x=s*(d_+.10);g.box((x,y,z+H*.35),(.24,.20,H*.46),'paint',[CREAM,PEACH,LILAC][k%3]);g.box((x+s*.03,y,z+H*.555),(.36,.36,H*.05),'goldpaint',(1,1,1));g.box((x+s*.02,y,z+H*.145),(.32,.30,H*.05),'paint',RED)
        for k in range(int(d_*2/1.3)+1):
            for s in(1,-1): g.box((-d_+1.3*k,s*(w_+.1),z+H*.35),(.20,.24,H*.46),'paint',CREAM)
        # eave with painted nasis
        hh=H*.17
        for y in(1,-1): g.rectsweep((0,y*(w_+o+.6)/2,z+H*.58),d_+.05,(w_-o-.6)/2,eave(hh,.62),'paint',PAL_[(t+3)%7] if t%2 else CREAM,cap=False)
        for k in range(int(w_*2/.9)):
            y=-w_+.45+.9*k
            if abs(y)<o+.9: continue
            for s in(1,-1): g.lathe((s*(d_+.58),y,z+H*.655),[(.01,-.04),(.22,0),(.24,.12),(.15,.27),(.01,.40)],'paint',PAL_[(k+t)%7],n=8,sx=.5);g.lathe((s*(d_+.68),y,z+H*.67),[(.01,0),(.11,.03),(.11,.10),(.01,.17)],'paint',GOLD_,n=6,sx=.4)
        # row of little shrines on the eave
        W1=w+(TW_-HW)/TIERS-.1;D1=d+(TD-HD)/TIERS-.1;zz=z+H*.74;cw=min(1.7,W1*.24);sh=H*.52
        for s in(1,-1):
            for y in(1,-1):
                kuta(g,(s*(D1-.1),y*(W1-cw*.35),zz),cw,sh*1.05,m,PAL_[(t+y)%7]);q0=o+1.5;q1=W1-cw*1.0;nn=max(1,int((q1-q0)/2.1))
                for k in range(nn): sala(g,(s*(D1+.05),y*(q0+(q1-q0)*(k+.5)/nn),zz),(q1-q0)/nn*.72,1.15,sh*(.92 if k%2 else 1.),m,[PEACH,TEAL,PINK,CREAM,GREEN][(k+t)%5],0 if s>0 else math.pi)
            sala(g,(0,s*(W1),zz),max(1.2,D1*1.0),1.1,sh,m,CREAM,math.pi/2*s)
        # crowds of painted figures
        for s in(1,-1):
            rz=0 if s>0 else math.pi;e=s*(d_+.55)
            for y in(1,-1):
                fig(1,(e+s*.35,y*(o+1.15),z+H*.12),rz,H*.33 if t else H*.40);y0=o+2.1;nn=int((w_-y0)/(.82-.03*t))
                for k in range(nn): yy=y0+(w_-y0)*(k+.5)/nn;big=(k%5==2);fig(4 if big else [0,3,2,0,3][int(r.integers(5))],(e-s*.08*(k%2),y*yy,z+H*.12),rz,H*(.31 if big else .255))
                nn=int((W1-o-1.)/.95)
                for k in range(nn): yy=o+1.1+(W1-o-1.2)*(k+.5)/nn;fig(int([0,2,3,4][r.integers(4)]),(s*(D1+.72),y*yy,zz-.05),rz,H*.215)
            for k in range(int(d_*2/1.3)): fig(0,(-d_+.65+1.3*k,s*(w_+.5),z+H*.12),math.pi/2*s,H*.25)
    # crowning barrel vault with lion faces, horns and a row of kalashas
    a_,b_=TW_-.5,TD-.5;g.box((0,0,zt+.1),(2*b_,2*a_,.3),m,CREAM);g.rectsweep((0,0,zt),b_-.1,a_-.1,[(.3,0),(.35,.25),(.05,.35),(-.15,.4),(-.15,1.5),(.1,1.6),(.55,1.8),(.6,2.0),(.25,2.25),(0,2.3)],'paint',PEACH)
    for k in range(13): [fig([0,2,3][k%3],(s*(b_+.05),-a_*.92+k*a_*1.84/12,zt+.4),0 if s>0 else math.pi,.72) for s in(1,-1)]
    z=zt+2.25;vh=3.7;vault(g,(0,0,z),a_*2,b_*2,vh,'paint',PINK,True,22)
    for k in range(21): vault(g,(0,-a_*.97+k*a_*1.94/20,z-.02),.16,b_*2.04,vh*1.03,'paint',[CREAM,GOLD_,TEAL][k%3],False,16)
    for s in(1,-1):
        for yy,rr in((0,1.75),(a_*.52,1.0),(-a_*.52,1.0)): cc=(s*b_*.95,yy,z+vh*.42);[g.lathe((cc[0]+s*rr*q,cc[1],cc[2]),[(.01,-rr*f),(rr*.72*f,-rr*.72*f),(rr*f,0),(rr*.72*f,rr*.72*f),(rr*.2*f,rr*1.1*f),(.01,rr*1.4*f)],'paint',cc_,n=18,sx=.28) for q,f,cc_ in((0,1,GOLD_),(.13,.78,BLUE),(.22,.55,RED),(.30,.30,GOLD_))]
        fig(4,(s*(b_+.55),0,z+.2),0 if s>0 else math.pi,1.25)
        for q in range(8): u=q/7;g.box((0,s*(a_+.15+.9*math.sin(u*2.4)),z+vh*(.25+1.0*u)),(b_*(1.1-.9*u),.50-.3*u,vh*.22),'paint',BLUE if q%2 else TEAL)
    for k in range(9): kalasam(g,(0,-a_*.84+k*a_*1.68/8,z+vh*.97),2.3)
    G=g.build('surya_tower');G.location=(*O,BZ());cl=devas();o_=scatter('surya_fig',cl,np.array(P)+[*O,BZ()],I,np.array(R),np.array(S));print('tower figures',len(P),'height',round(z+vh+2.3,1))
    return z+vh+2.3
_Z=[0.]
def BZ(): return _Z[0]
def site(night=False,N=1000,near=900):
    z0=float(base_h(np.array([O[0]]),np.array([O[1]]))[0]);_Z[0]=z0
    T=Terrain(*O,R=16000 if night else 9000,N=N,sharp=4.6,flats=[(lambda x,y:np.hypot(x-O[0],y-O[1])-230,z0,120)],green=1.15);h=lambda x,y:T.h(np.asarray(x,'f8'),np.asarray(y,'f8'))
    st=lambda m:(-420<m[0]-O[0]<210 and abs(m[1]-O[1])<15+max(0,m[0]-O[0])*.04) or (abs(m[0]-O[0])<14 and abs(m[1]-O[1])<22)
    import tirtham;dist=lambda m:np.hypot(m[0]-O[0],m[1]-O[1]);ED=tirtham.town(h,lambda m:dist(m)<near and not st(m),dist,300,night)
    0 and town_buildings(h,lambda m:np.hypot(m[0]-O[0],m[1]-O[1])<near and not st(m),hfn=lambda m,A,r:int(r.integers(1,4)) if np.hypot(m[0]-O[0],m[1]-O[1])<260 else int(r.integers(2,6)),detail=lambda m:np.hypot(m[0]-O[0],m[1]-O[1])<(430 if night else 260));town_roads(h,lambda c:np.hypot(c[0]-O[0],c[1]-O[1])<near)
    g=Geo();q=lambda x0,x1,y0,y1,z,mat,col:g.add(np.array([[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]])+[*O,z0],[[0,1,2,3]],mat,col);q(-420,210,-11,11,.30,'pave',(.84,.78,.70));q(-16,24,-24,24,.33,'pave',(.80,.70,.60))
    for x in range(30,200,17):
        for s in(1,-1): p=np.array([*O,z0])+[x,s*10.3,0];g.box(p+[0,0,3.4],(.12,.12,6.8),'metal',(.4,.38,.34));g.box(p+[0,-s*.5,6.8],(.3,1.2,.14),'emit',(1,.85,.6));g.add([p+[0,0,6.],p+[0,0,5.],p+[0,-s*1.5,5.5]],[[0,1,2],[2,1,0]],'cloth',PAL_[(x//17)%7])
    g.build('street');import mela;mela.street_fest((*O,z0+.2),night);mela.town_dress(ED,night);L1=forest_lib(1)[0];forest(T,*O,560,1.3,1,31,rmin=30,lib=L1,avoid=lambda x,y:(np.abs(y-O[1])<19)|mask_(x,y),scale=.8)
    return T
def mask_(x,y):
    import shots;global _mk
    if '_mk' not in globals(): _mk=shots.mask_avoid(O[0]-520,O[0]+520,O[1]-520,O[1]+520,2)
    return _mk(x,y)
def walkers_(n,sp,seed=2,x0=14.,name='street_ppl'):
    from people import library,Crowd,NC
    r=np.random.default_rng(seed);x=r.uniform(x0,x0+126,n);y=r.uniform(-6.2,6.2,n);d=np.where(r.random(n)<.6,-1,1);v=sp*r.uniform(.7,1.3,n)
    def base(f): t=(f-1)/FPS;q=x0+((x+d*v*t-x0)%126);return np.c_[O[0]+q,O[1]+y,np.full(n,BZ()+.33)],np.where(d>0,0,math.pi),v*t,np.zeros(n,bool)
    Crowd(library(.03,0,name+'l'),r.integers(0,NC,n),base,name)
CAM=np.array([158.,0,3.4])                       # the time-lapse camera, in the street in front of the tower
def hole_el(k): return math.degrees(math.atan2(holes()[k]-CAM[2],CAM[0]))
def timelapse(sc,nf):
    """the sun sinks behind the tower and shows in one window after another; clouds race; then the camera flies into the last window"""
    site();tower();walkers_(190,5.)
    LV,zt=levels();end=.70;n=TIERS;tk=np.r_[0,np.linspace(.10,end-.05,n)];ez=np.r_[hole_el(n-1)+2.3,[hole_el(k) for k in range(n-1,-1,-1)]]
    from scipy.interpolate import PchipInterpolator
    F=np.arange(1,nf+1);u=(F-1)/(nf-1);e0=PchipInterpolator(tk,ez)(np.clip(u,0,end-.05));st=np.zeros_like(u)     # linger a little in every window
    world('kloofendal_48d_partly_cloudy_puresky.hdr',1.25,0,None,tint=(1.0,.92,.86),horizon=((.95,.62,.38),.34));haze((.90,.62,.42),260,5200)
    w=sc.world.node_tree;mp=next(q for q in w.nodes if q.type=='MAPPING');tint=next(q for q in w.nodes if q.type=='MIX' and q.blend_type=='MULTIPLY').inputs[7];hz=[q for q in w.nodes if q.type=='MIX' and q.blend_type=='MIX'][-1].inputs[7];bg=next(q for q in w.nodes if q.type=='BACKGROUND').inputs[1]
    for f in range(1,nf+1,3):
        a=(f-1)/(nf-1);k=float(ss(.05,.78,a));mp.inputs['Rotation'].default_value=(0,0,math.radians(150+44*a));mp.inputs['Rotation'].keyframe_insert('default_value',frame=f)
        L=lambda p,q:[x+(y-x)*k for x,y in zip(p,q)]
        tint.default_value=(*L((.95,.98,1.06),(1.10,.60,.48)),1);tint.keyframe_insert('default_value',frame=f);hz.default_value=(*L((.72,.72,.72),(1.0,.36,.12)),1);hz.keyframe_insert('default_value',frame=f);bg.default_value=1.45-.55*k;bg.keyframe_insert('default_value',frame=f)
    g=Geo();g.lathe((0,0,0),[(.001,-1),(.38,-.92),(.71,-.71),(.92,-.38),(1,0),(.92,.38),(.71,.71),(.38,.92),(.001,1)],'plain',(1,1,1),n=28)
    D=2600.;s=g.build('sundisc');m=bpy.data.materials.new('sunm');m.use_nodes=True;t=m.node_tree;t.nodes.clear();em=t.nodes.new('ShaderNodeEmission');ou=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(em.outputs[0],ou.inputs[0]);em.inputs[1].default_value=60;m.cycles.emission_sampling='NONE';s.data.materials[0]=m;s.scale=(D*math.radians(.40),)*3;s.visible_shadow=False
    l=bpy.data.lights.new('sun','SUN');l.energy=4.;l.angle=math.radians(.9);so=obj('sun',l);fl=bpy.data.lights.new('fill','SUN');fl.energy=1.5;fl.color=(1,.84,.68);fl.angle=.6;fo=obj('fill',fl)
    from mathutils import Vector
    fo.rotation_euler=Vector((.85,.35,.55)).to_track_quat('Z','Y').to_euler();C=np.array([*O,BZ()])+CAM
    for f,e in zip(F,e0):
        d=np.array([-math.cos(math.radians(e)),0,math.sin(math.radians(e))]);s.location=C+d*D;s.keyframe_insert('location',frame=int(f));so.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler();so.keyframe_insert('rotation_euler',frame=int(f))
        k=float(np.clip((e-1)/14,0,1));em.inputs[0].default_value=(1,.42+.45*k,.12+.60*k,1);em.inputs[0].keyframe_insert('default_value',frame=int(f));l.color=(1,.5+.35*k,.25+.45*k);l.keyframe_insert('color',frame=int(f))
    hz0=holes()[0];W=lambda x,y,z:np.array([*O,BZ()])+[x,y,z];dirc=lambda x:W(x,0,CAM[2]+(CAM[0]-x)*(hz0-CAM[2])/CAM[0])
    camera([(0,W(*CAM),W(0,0,27),58),(.30,W(*CAM),W(0,0,26),64),(end-.06,W(*CAM),W(0,0,20),80),(.80,dirc(112),W(0,0,hz0+1.5),52),(.90,dirc(52),W(0,0,hz0),32),(1,dirc(HD+2.0),W(-20,0,hz0),25)],nf,58,mono=True,clear=-50)
def citynight(T):
    sc=bpy.context.scene;sc.cycles.use_light_tree=True
    from festive import nmat,lamp
    world('kloofendal_48d_partly_cloudy_puresky.hdr',.26,0,(215,38),.26,(.50,.62,1),1.,tint=(.20,.40,1.15),horizon=((.24,.13,.20),.26));haze((.055,.050,.11),500,9000)
    Z=BZ();W=lambda x,y,z:(O[0]+x,O[1]+y,Z+z);LV,zt=levels()
    for s in(1,-1):
        for y in(1,-1):
            lamp(W(s*22,y*9,1),190000,(1,.66,.34),.5,70,W(0,y*4,14));lamp(W(s*30,y*15,8),300000,(1,.45,.50) if y>0 else (.42,.52,1),.6,55,W(0,y*3,32));lamp(W(s*15,y*3,7),60000,(1,.75,.42),.4,80,W(s*5,y*2,22))
        lamp(W(0,s*30,2),150000,(.35,.55,1) if s>0 else (1,.35,.60),.5,80,W(0,0,20))
    cl=lib_coll('dots');g=Geo();g.lathe((0,0,0),[(.01,-.5),(.5,0),(.01,.5)],'plain',(1,1,1),n=6)
    cols=[((1,.66,.34),14.),((1,.85,.66),14.),((.75,.86,1),14.),((1,.20,.10),9.),((1,.30,.62),9.),((.35,.60,1),9.),((.35,1,.45),8.)]
    for i,(c,e) in enumerate(cols): q=g.build(f'dot{i}',coll=cl);q.data=q.data.copy() if q.data.users>1 else q.data;q.data.materials[0]=nmat(f'dotm{i}',c,e)
    P=[];I=[];S=[];add=lambda p,i,s:(P.append(p),I.append(i),S.append(s));r=np.random.default_rng(6)
    for t,(z,H,w,d,o,a,b) in enumerate(LV):        # strings of bulbs along every storey and round each window
        for s in(1,-1):
            for y in np.arange(-w,w+.01,.55): add(W(s*(d+.22),y,z+H*.70),[0,4,5,1][t%4],.20)
            for zz in np.arange(a,b,.45): [add(W(s*(d+.05),y*(o+.45),zz),1,.17) for y in(1,-1)]
        for x in np.arange(-d,d+.01,.6): [add(W(x,s*(w+.25),z+H*.70),[0,4,5,1][t%4],.20) for s in(1,-1)]
    K=[];road=('primary','secondary','tertiary','residential','unclassified','living_street','trunk','service')
    for s,cc in geo.lines(lambda s:s['class'] in road):
        if np.min(np.hypot(cc[:,0]-O[0],cc[:,1]-O[1]))>7500: continue
        big=s['class'] in('primary','secondary','trunk','tertiary');q=densify(cc,34. if big else 48.)
        for p in q:
            d=np.hypot(*(p-O))
            if d<1300 or (d<7500 and (big or r.random()<.35)): K.append((*p,d,big))
    K=np.array(K);zz=T.h(K[:,0],K[:,1]);k=K[:,2]>24;K=K[k];zz=zz[k]
    for p,z in zip(K,zz): add((p[0],p[1],z+7.2),0 if r.random()<.62 else (1 if r.random()<.6 else 2),.42+.00050*p[2])
    for p,z in zip(K[K[:,3]>0],zz[K[:,3]>0]):      # headlights and tail lights on the main roads
        if p[2]<3500 and r.random()<.8: [add((p[0]+r.uniform(-9,9),p[1]+r.uniform(-9,9),z+.9),[1,3][q],.28+.00030*p[2]) for q in(0,1)]
    for b,c in geo.buildings():                     # far windows as points of light
        m=c.mean(0);d=np.hypot(*(m-O))
        if 850<d<6000 and r.random()<.55: add((*m,float(T.h(m[:1],m[1:2])[0])+r.uniform(3,13)),[0,1,2,1][r.integers(4)],.30+.00034*d)
    scatter('citylights',cl,np.array(P),I,np.zeros(len(P)),np.array(S));print('city lights',len(P))
    P2,I2,S2=[],[],[];add_=lambda p,i,z:(P2.append(p),I2.append(i),S2.append(z))
    near=np.argsort(K[:,2])[:70]
    for i in near: lamp((K[i,0],K[i,1],float(zz[i])+6.8),9000,(1,.66,.34),.3)
    for x in range(30,200,34): [lamp(W(x,s*9.6,6.4),5200,(1,.80,.52),.3) for s in(1,-1)]
    for x in range(-40,-400,-34): [lamp(W(x,s*9.6,6.4),5200,(1,.80,.52),.3) for s in(1,-1)]
    for x in np.arange(-24,-400,-3.0):              # strings of festival bulbs swinging across the temple street
        k=int(round(-x/3));[add_(W(x,s*(10.2),5.6+.5*abs(math.sin(x*.28))),[0,4,5,1][k%4],.24) for s in(1,-1)]
        if k%5==0: [add_(W(x,y,7.4-1.3*(1-(y/10.2)**2)),[0,4,5,6][(k//5+int(abs(y)))%4],.20) for y in np.arange(-10,10.1,.8)]
    lamp(W(0,0,holes()[0]+1.2),420,(1,.66,.30),.3)
    scatter('bulbs',cl,np.array(P2),I2,np.zeros(len(P2)),np.array(S2))
    m=MAT('glass');t=m.node_tree;Nn=t.nodes.new;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');ge=Nn('ShaderNodeNewGeometry');cr=Nn('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';e=cr.color_ramp.elements;e[0].position=0;e[0].color=(0,0,0,1);e[1].position=.52;e[1].color=(1,.55,.20,1)
    for p,c in((.74,(1,.72,.38,1)),(.90,(.70,.85,1,1))): x=e.new(p);x.color=c
    t.links.new(ge.outputs['Random Per Island'],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.85
    next(n for n in MAT('emit').node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=9.
def nightflight(sc,nf):
    """out of the last window into the night, up over Tirupati, round to the lit tower with the hills and the ghat road behind"""
    T=site(True,1100,850);tower();citynight(T);walkers_(220,1.2);walkers_(420,1.1,4,-150.,'west_ppl')
    hz0=holes()[0];W=lambda x,y,z:np.array([*O,BZ()])+[x,y,z]
    import mela;mela.fireworks([W(x,y,z) for x,y,z in((-330,-60,95),(-300,70,120),(-60,330,105),(20,360,125),(-380,10,135),(90,330,95),(-150,340,130),(60,300,140))],size=1.25)
    camera([(0,W(5.5,0,hz0-.15),W(-20,0,hz0+.1)),(.12,W(-1.5,0,hz0),W(-30,0,hz0+.3)),(.26,W(-17,0,hz0+1.2),W(-70,2,hz0+1)),(.48,W(-64,-16,24),W(-150,60,10)),(.74,W(-96,-62,44),W(-52,90,20)),(1,W(-66,-92,50),W(2,8,27))],nf,25,mono=True,clear=-50)
