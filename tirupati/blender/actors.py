"""Jointed people for close shots: rigid head, sleeves, forearms and hands on a dressed body, posed by hand targets and keyed smoothly.
Men, boys and babies are freshly tonsured, with sandalwood paste on the scalp, as pilgrims are after offering their hair. Everyone here is invented."""
from lib import *
from people import SDF
from pilgrims import c8
from mathutils import Matrix,Vector
FPS=30;GOLD=(.95,.68,.16)
TONE=[(.34,.185,.105),(.27,.145,.082),(.40,.235,.145),(.22,.118,.066)]
DIM=dict(man=dict(hip=.86,sh=1.38,sw=.182,tr=.140,lu=.285,lf=.255,ra=.050,hd=1.,nk=.062),woman=dict(hip=.81,sh=1.29,sw=.158,tr=.126,lu=.265,lf=.235,ra=.043,hd=.95,nk=.060),
 kid=dict(hip=.44,sh=.735,sw=.112,tr=.098,lu=.170,lf=.150,ra=.033,hd=.86,nk=.030),baby=dict(hip=.06,sh=.300,sw=.090,tr=.086,lu=.110,lf=.100,ra=.029,hd=.76,nk=.016))
def cache(name,fn,*a):
    import inspect;k=hashlib.md5((inspect.getsource(fn)+repr(a)).encode()).hexdigest()[:10];f=f'{ROOT}/data/cache/act_{name}_{k}.npz'
    if not os.path.exists(f): V,F,C=fn(*a);np.savez(f+'.tmp.npz',V=V,F=F,C=C);os.replace(f+'.tmp.npz',f)
    d=np.load(f);return d['V'],d['F'],d['C']
import hashlib
def body(kind,dress,top,low,bd,tone,vox):
    """torso, legs and clothes, facing +x, feet at z=0; no head or arms"""
    D=DIM[kind];hip,sh,sw,tr=D['hip'],D['sh'],D['sw'],D['tr'];sk=np.array(TONE[tone]);a,b,g=map(np.array,(top,low,bd));S=SDF();Y=(1,-1);k=hip/.86
    if kind=='baby':
        for y in Y:
            kn=np.array([.115,y*.075,.055]);S.cap([0,y*.045,.05],kn,.050,.042,b,.02);S.cap(kn,[.155,y*.060,-.055],.034,.027,sk,.012);S.ell([.175,y*.060,-.075],[.036,.020,.017],sk,.012)
    else:
        for y in Y:
            S.cap([0,y*.085*k,hip],[.01,y*.085*k,.07*k],.072*k,.042*k,sk,.03);S.cap([-.035*k,y*.088*k,.030*k],[.115*k,y*.098*k,.024*k],.034*k,.026*k,sk,.02)
            for q in range(5): S.ell([(.150-.012*abs(q-1))*k,y*(.072+.0135*q)*k,.016*k],[.020*k,.0085*k,.011*k],sk,.004)
        if dress=='salwar': [S.cap([0,y*.085*k,hip],[.01,y*.09*k,.10*k],.090*k,.060*k,b,.03) for y in Y];S.skirt([0,0,hip+.10*k],[0,0,hip-.30*k],.150*k,.205*k,a,.03,0,.05)
        elif dress=='saree': S.skirt([0,0,hip+.12],[.01,0,.045],.145,.205,a,.03,0,.055)
        else: S.skirt([0,0,hip+.10*k],[.01,0,(.06 if kind=='man' else .12)],.145*k,.190*k,b,.03,0,.055);S.skirt([0,0,hip+.12*k],[0,0,hip-(.38 if kind=='man' else .16)*k],.152*k,.196*k,a,.02,0,.030)
    S.cap([0,0,hip+.10*k if kind!='baby' else .10],[.015*k,0,sh-.13*k if kind!='baby' else .22],tr,tr*1.04,a if dress!='saree' else b,.05);S.cap([.010,sw*.62,sh-.030*k],[.010,-sw*.62,sh-.030*k],.078*max(k,.58),.078*max(k,.58),a if dress!='saree' else b,.05)
    if dress in('saree',): [S.ell([.085,y*.055,sh-.145],[.060,.062,.060],b,.05) for y in Y]
    S.cap([.010,0,sh-.02],[.018,0,sh+.06*k+.01],.050*D['hd'],.048*D['hd'],sk,.018)
    def cf(V,C,i):
        C=C.copy();x,y,z=V.T;cl=~np.all(np.abs(C-sk)<1e-4,1);m=lambda c:np.all(np.abs(C-c)<1e-4,1);th=np.arctan2(y,x)
        if dress=='saree':
            u=(z-(hip+.08))/(sh-hip-.08);ed=-.155+.205*np.clip(u,0,1.1);pal=cl&(z>hip+.06)&(y>ed)&(np.abs(y)<sw+.02);sr=cl&((z<hip+.13)|pal);C[sr]=a;C[pal&(y<ed+.026)]=g;C[pal&(y>ed+.032)&(y<ed+.037)]=g;C[cl&(z<.120)]=g;C[cl&(z<.135)&(z>.128)]=g
            sr&=(z>.15);step=.082;uu=th*.19/step;v=z/step;row=np.floor(v);p=(uu+.5*(row%2))%1-.5;q=v%1-.5;d=np.hypot(p,q)*step;n=np.arctan2(q,p);f=sr&~(pal&(y<ed+.04));C[f&(d<.015*(.7+.3*np.cos(5*n)))]=g;C[f&(d<.004)]=b
        else:
            mb=m(b)&(z>.02)
            if dress=='lungi': p=(th*.19/.055)%1;q=(z/.055)%1;C[mb&((p<.16)|(q<.16))]=g;C[mb&(p<.16)&(q<.16)]=g*.6;C[mb&(z<.14*k)&(z>.11*k)]=g
            elif dress in('veshti','kidkurta'): C[mb&(z<(.115 if kind=='man' else .145))]=g;C[mb&(z<(.135 if kind=='man' else .155))&(z>(.125 if kind=='man' else .150))]=g;C[mb&(np.abs(th-.35)<.05)]=g
            ma=m(a);f=ma&(x>0);C[f&(np.abs(np.abs(y)-.020*k)<.0022)&(z>sh-.33*k)]=a*.55
            for q in range(4): C[f&(np.hypot(y,z-(sh-(.075+.072*q)*max(k,.55)))<.0078*max(k,.6))]=(.93,.78,.40)
            C[ma&(np.hypot(x-.014,y)<.074*max(k,.62))&(z>sh+.018*k)]=a*.62
            hem=ma&(z<hip-(.355 if kind=='man' else .145)*k)&(z>hip-.45*k) if kind!='baby' and dress!='salwar' else ma&False;C[hem]=a*.70
            if dress=='salwar': C[ma&(z<hip-.27*k)]=g;C[ma&(z>sh-.05)&(np.abs(y)<.06)&(x>.0)]=g
        return C
    return S.mesh(vox,cf)
def limb(l,r0,r1,col,cuff,skin_from,tone,vox):
    """one arm part along +x; cloth up to skin_from, with a border at the edge"""
    S=SDF();S.cap([0,0,0],[l,0,0],r0,r1,(1,1,1),.01);sk=np.array(TONE[tone])
    def cf(V,C,i): C=np.where((V[:,:1]<skin_from),np.array(col),sk);C[(V[:,0]<skin_from)&(V[:,0]>skin_from-.022)]=cuff;return C
    return S.mesh(vox,cf)
def hand(pose,s,tone,lady,vox):
    """right hand along +x from the wrist, palm toward -z, thumb on +y side"""
    sk=np.array(TONE[tone]);S=SDF();S.cap([-.012,0,0],[.030,0,0],.0235,.026,sk,.012);S.ell([.055,0,0],[.045,.038,.017],sk,.014)
    curl=dict(open=(.12,.10,.10,.14),grip=(1.25,1.3,1.3,1.25),point=(.03,1.75,1.8,1.8),pinch=(.95,1.0,1.35,1.5))[pose]
    for q in range(4):
        y=.0285-.0185*q;o=np.array([.088-.004*abs(q-1),y,0]);L=(.036,.041,.038,.030)[q];c=curl[q];d1=np.array([math.cos(c*.7),.10*(1.5-q)*(pose=='open'),-math.sin(c*.7)]);d2=np.array([math.cos(c*1.5),.10*(1.5-q)*(pose=='open'),-math.sin(c*1.5)]);p=o+d1*L;e=p+d2*L*.95
        S.cap(o-[.02,0,0],p,.0110,.0098,sk,.006);S.cap(p,e,.0098,.0078,sk,.003);S.ell(e+d2*.002+np.array([0,0,.005]),[.0065,.0050,.0045],(.55,.34,.26) if not lady else (.62,.03,.06),.001)
    t=np.array([.018,.030,-.004]);p=t+np.array([.034,.022,-.012-(pose!='open')*.008]);S.cap(t,p,.0135,.0115,sk,.008);S.cap(p,p+np.array([.030,.002 if pose!='open' else .012,-.010*(pose!='open')]),.0112,.0085,sk,.004)
    if lady:
        for q,c in enumerate(((.85,.55,.12),(.70,.03,.08),(.85,.55,.12))): S.ell([-.030-.011*q,0,0],[.0060,.0315,.0305],c,.0015)
    V,F,C=S.mesh(vox/s);return V*s,F,C
def head(age,tone,cry,mouth,seed,vox):
    """tonsured man ('man') or child ('kid'); cry: weeping face, mouth 0..1 open. Neck base at the origin, looking +x"""
    sk=np.array(TONE[tone]);S=SDF();h=np.array([.022,0,.145]);Y=(1,-1);ch=age=='kid';r=np.random.default_rng(seed);lip=sk*(.95,.52,.50);BK=(.015,.011,.010);w=1+(.04*r.normal() if not ch else .03)
    S.cap([-.005,0,-.05],h-[.012,0,.05],.050 if ch else .058,.046 if ch else .054,sk,.02);S.ell(h+[-.016,0,.026],[.102,.083*w,.100],sk,.02)
    drop=-.016*mouth if cry else 0
    if ch: S.ell(h+[.030,0,-.040+drop*.5],[.060,.060*w,.066],sk,.035);S.ell(h+[.062,0,-.080+drop],[.020,.022,.017],sk,.024)
    else: S.ell(h+[.030,0,-.040],[.062,.060*w,.074],sk,.035);S.ell(h+[.062,0,-.088],[.026,.029,.020],sk,.022)
    for y in Y:
        S.ell(h+[.058,y*.042*w,(-.032 if ch else -.026)+.008*cry],[.030 if ch else .026,.027 if ch else .022,.025 if ch else .022],sk,.022);S.ell(h+[-.008,y*.084*w,-.008],[.016,.010,.030],sk,.008);S.ell(h+[-.014,y*.090*w,-.006],[.008,.006,.019],sk*.8,.004);S.ell(h+[-.004,y*.086*w,-.040],[.009,.008,.011],sk,.006)
        bi,bo=(.041,.029) if cry else (.0325,.0325)
        S.cap(h+[.088,y*.014,bi-.003],h+[.070,y*.050,bo],.0080,.007,sk,.014);S.cap(h+[.0955,y*.016,bi],h+[.0885,y*.036,(bi+bo)/2+.003],.0048 if not ch else .0028,.0040 if not ch else .0022,BK,.003);S.cap(h+[.0885,y*.036,(bi+bo)/2+.003],h+[.076,y*.054,bo-.001],.0040 if not ch else .0022,.0022 if not ch else .0014,BK,.003)
        if cry:       # eyes squeezed shut, wet lashes, tears
            S.ell(h+[.0735,y*.032,.002],[.0165,.0180,.0135],sk,.006)
            for q in range(5): u=(q-2)/2;S.ell(h+[.0905-.006*u*u-.005*(u>0)*u,y*(.032+.014*u),.0005+.0030*u*u-.002],[.0030,.0045,.0016],BK,.001)
            for q,(dx,dy,dz,s) in enumerate(((.0875,.034,-.014,.75),(.0905,.039,-.030,.95),(.0850,.042,-.050,.80))): S.ell(h+[dx,y*dy*w,dz],[.0040*s,.0030*s,.0070*s],(.72,.80,.88),.0008)
        else: S.cap(h+[.0885,y*.018,.0112],h+[.078,y*.046,.0095],.0062,.0050,sk*.90,.004);S.cap(h+[.0845,y*.019,-.0110],h+[.075,y*.045,-.0095],.0052,.0044,sk*.94,.005)
        S.ell(h+[.099 if not ch else .096,y*(.0135 if not ch else .0105),-.028],[.010 if not ch else .0075,.0085 if not ch else .0068,.0085 if not ch else .0068],sk,.006)
    if ch: S.cap(h+[.084,0,.016],h+[.099,0,-.018],.0060,.0085,sk,.012);S.ell(h+[.1005,0,-.0235],[.0100,.0108,.0090],sk,.008)
    else: S.cap(h+[.084,0,.026],h+[.108,0,-.020],.0085,.0115,sk,.012);S.ell(h+[.109,0,-.0245],[.0115,.0115,.0105],sk,.008)
    if cry:           # wide open mouth, corners pulled down, tongue and two small teeth
        zc=-.060+drop*.8;H_=.009+.017*mouth;W_=.024+.004*mouth;S.ell(h+[.078,0,zc],[.0165,W_*.90,H_*.92],(.10,.012,.014),.002)
        for q in range(18): t=q/18*2*math.pi;t2=(q+1)/18*2*math.pi;P=lambda t:h+[.0925-.011*abs(math.cos(t))**2,W_*math.cos(t),zc+H_*math.sin(t)-.004*abs(math.cos(t))];S.cap(P(t),P(t2),.0046,.0046,lip,.002)
        S.ell(h+[.0870,0,zc-H_*.55],[.0090,W_*.55,.0050],(.62,.16,.17),.001);[S.ell(h+[.0900,y*.0048,zc+H_*.66],[.0030,.0042,.0042],(.90,.88,.82),.0006) for y in Y]
    else:
        for y in Y:
            S.cap(h+[.0935,y*.005,-.0540],h+[.0800,y*.0265,-.0515],.0055,.0030,lip,.004);S.cap(h+[.0905,y*.006,-.0635],h+[.0795,y*.0250,-.0535],.0062,.0030,lip,.004)
            if not ch and seed%3!=2: S.cap(h+[.1000,y*.003,-.0430],h+[.0830,y*.034,-.0510],.0072,.0032,BK,.004)
    def cf(V,C,i):
        C=C.copy();f=V-h;n=noise(V[:,0]*100,V[:,1]*100+V[:,2]*130,1.1);s_=np.all(np.abs(C-sk)<1e-3,1);C[s_]*=1+(.14*(n[s_]-.5))[:,None];br=s_&(f[:,0]>0);q=np.hypot(np.abs(f[:,1])-.042,(f[:,2]+.028)*1.1);C[:,0]*=1+(.34 if cry else .15)*np.exp(-(q/(.022 if cry else .018))**2)*br
        if cry: C[:,0]*=1+.25*np.exp(-(np.hypot(f[:,1],f[:,2]+.024)/.014)**2)*br
        # shaven scalp: a shade greyer where hair was, then sandalwood paste smoothed over the crown by hand
        line=.050+.55*np.maximum(0,-f[:,0]-.0)*(-1)+.012*np.cos(f[:,1]*38);sc=s_&(f[:,2]>np.where(f[:,0]>.02,.066,line-.03*(f[:,0]<0)))&(np.hypot(f[:,0]+.008,f[:,1]/.9)<.14);C[sc]=C[sc]*.84+np.array((.17,.16,.15))*.16
        st=.5+.5*np.sin(f[:,1]*420+6*np.sin(f[:,0]*45)+3*n);pa=s_&(f[:,2]>.060+.020*(n-.5)+.10*np.maximum(0,-f[:,0]-.05));k=(.34+.42*st*n)[:,None];C=np.where(pa[:,None],C*(1-k)+np.array((.80,.60,.27))*k,C)
        if not ch:
            jaw=br&(f[:,2]<-.05)&(np.abs(f[:,1])<.075);C[jaw]=C[jaw]*.84+np.array((.10,.09,.085))*.16
            ay=np.abs(f[:,1]);q=(f[:,0]>.05)&(f[:,2]>.040)&(f[:,2]<.088);C[q&(ay<.0190)&(ay>.0118)]=(.92,.90,.84);C[q&(ay<.0190)&(f[:,2]<.0465)]=(.92,.90,.84);C[q&(ay<.0040)&(f[:,2]>.0465)]=(.66,.02,.02)
        else: C[br&(np.hypot(f[:,1],(f[:,2]-.050))<.0058)]=(.66,.02,.02)
        return C
    V,F,C=S.mesh(vox,cf);Vs,Fs,Cs=[V],[F],[C];o=len(V)
    if not cry:
        for y in Y:
            e=h+np.array([.0712,y*.0312,.0008]);G=SDF();R=.0170 if not ch else .0180;G.ell(e,[R]*3,(.82,.80,.76),.001);ga=np.array([1,-y*.02,-.02]);ga/=np.linalg.norm(ga)
            def ec(V,C,i):
                C=C.copy();d=V-e;d/=np.linalg.norm(d,axis=1)[:,None];a=np.degrees(np.arccos(np.clip(d@ga,-1,1)));C[a<33]=(.070,.030,.013);C[(a<33)&(a>29)]=(.02,.010,.008);C[a<14]=(.004,.004,.004);hl=np.array([.93,.25,.27]);hl/=np.linalg.norm(hl);C[np.degrees(np.arccos(np.clip(d@hl,-1,1)))<5]=(1,1,1);return C
            v,f,c_=G.mesh(.0016,ec);Vs.append(v);Fs.append(f+o);Cs.append(c_);o+=len(v)
    return np.concatenate(Vs),np.concatenate(Fs),np.concatenate(Cs)
def lady():
    import qline;return qline.wface()
_ME={}
def part(name,mat,fn,*a):
    k=(name,mat,repr(a))
    if k not in _ME: V,F,C=cache(name,fn,*a);_ME[k]=mesh(f'{name}{len(_ME)}',V,F,[MAT(mat)],None,C,True,link=False)
    return _ME[k]
_n=[0]
class Actor:
    """spec: kind, dress, top, low, bd, tone, seed, cry. hands(t)->(R,L) targets in the body frame; head(t)->(yaw,pitch,roll); root(t)->(dx,dy,dz,yaw,pitch,roll)"""
    def __init__(s,loc,rz,kind='man',dress='veshti',top='f3efe2',low='f1eee4',bd=GOLD,tone=0,seed=0,cry=False,pose=('open','open'),hands=None,headf=None,root=None,fine=1.,scale=1.):
        _n[0]+=1;n=f'ac{_n[0]}';D=DIM[kind];s.D=D;s.loc=np.array(loc,'f8');s.rz=rz;s.k=scale;s.hands=hands;s.headf=headf;s.root=root;s.cry=cry;s.held=[];s.parent=None;top,low=c8(top),c8(low);bd=c8(bd) if isinstance(bd,str) else tuple(bd)
        v=lambda x:round(x*fine,4);O=lambda m,q:obj(f'{n}_{q}',m);full=dress!='saree' and kind in('man',);sl=low if dress=='saree' else top;ra=D['ra']
        s.B=O(part('bod','cloth',body,kind,dress,top,low,bd,tone,v(.0085 if kind in('man','woman') else .0060)),'b')
        up=part('upa','cloth',limb,D['lu'],ra*1.12,ra*.95,sl,bd if dress in('saree','salwar') else tuple(np.array(sl)*.7),9. if kind=='man' else D['lu']*.92,tone,v(.0070));fo=part('foa','cloth',limb,D['lf'],ra*(.95 if full else .84),ra*(.78 if full else .56),sl,tuple(np.array(sl)*.7),D['lf']*.93 if full else -1,tone,v(.0070))
        s.A=[(O(up,'u'+q),O(fo,'f'+q),O(part('han','skin',hand,pose[j],{'man':1.,'woman':.90,'kid':.62,'baby':.50}[kind],tone,kind=='woman',v(.0042 if kind in('man','woman') else .0030)),'h'+q),1 if j==0 else -1) for j,q in enumerate('RL')]
        if kind=='woman': s.H=[O(part('lady','skin',lady),'hd')]
        else: s.H=[O(part('hea','skin',head,'man' if kind=='man' else 'kid',tone,cry,m,seed,v(.0032)),f'hd{m}') for m in((.35,.70,1.) if cry else (0.,))]
    def solve(s,t,M):
        D=s.D;R_,L_=s.hands(t) if s.hands else ([.06,-D['sw']-.04,D['sh']-.48*D['lu']/.285],[.06,D['sw']+.04,D['sh']-.48*D['lu']/.285]);out=[]
        for (u,f,h,sg),T_ in zip(s.A,(R_,L_)):
            so=np.array([.010,-sg*D['sw'],D['sh']-.035*D['lu']/.285]);d=np.array(T_[:3],'f8')-so;l=np.linalg.norm(d);mx=(D['lu']+D['lf'])*.985;l2=min(l,mx);d=d/max(l,1e-6);ha=so+d*l2;a=D['lu'];b=D['lf'];c=(a*a+l2*l2-b*b)/(2*a*max(l2,.05));c=min(1,max(-1,c));pole=np.array([-.35,-sg*.55,-1.]);pole-=d*(pole@d);pole/=np.linalg.norm(pole);el=so+d*a*c+pole*a*math.sqrt(1-c*c)
            pn=np.array(T_[3]) if len(T_)>3 else np.array([0,0,-1.])        # which way the palm faces
            def fr(o,x,dn): x=x/np.linalg.norm(x);z=-(dn-x*(dn@x));n=np.linalg.norm(z);z=z/n if n>1e-3 else np.array([0,0,1.]);y=np.cross(z,x);m=np.eye(4);m[:3,0]=x;m[:3,1]=y;m[:3,2]=z;m[:3,3]=o;return m
            hx=ha-el;hx=hx/np.linalg.norm(hx)
            if len(T_)>4: hx=hx*.35+np.array(T_[4])
            mh=fr(ha,hx,pn)@np.diag([1,sg,1,1.]);out.append((u,M@fr(so,el-so,pole)));out.append((f,M@fr(el,ha-el,pole)));out.append((h,M@mh))
        return out
    def mat(s,t):
        r=s.root(t) if s.root else (0,)*6;from_=np.array((Matrix.Translation(Vector(s.loc))@Matrix.Rotation(s.rz,4,'Z')@Matrix.Translation(Vector(r[:3]))@Matrix.Rotation(r[3],4,'Z')@Matrix.Rotation(r[4],4,'Y')@Matrix.Rotation(r[5],4,'X')@Matrix.Scale(s.k,4)))
        return s.parent[0].mat(t)@s.parent[1] if s.parent else from_
    def bake(s,nf,step=2):
        D=s.D
        for f in range(1,nf+step,step):
            t=(f-1)/FPS;M=s.mat(t);L=[(s.B,M)]+s.solve(t,M);y,p,r=s.headf(t) if s.headf else (.10*math.sin(t*.9+s.loc[0]),.03*math.sin(t*1.3),.03*math.sin(t*.7))
            hm=M@np.array(Matrix.Translation(Vector((.012,0,D['sh']+D['nk'])))@Matrix.Rotation(y,4,'Z')@Matrix.Rotation(p,4,'Y')@Matrix.Rotation(r,4,'X')@Matrix.Scale(D['hd'],4))
            if s.cry: o=.5+.5*math.sin(t*5.2+s.loc[1]*3)*math.cos(t*1.9);j=min(2,int(o*3));L+=[(h,hm if i==j else hm@np.diag([1e-3,1e-3,1e-3,1])) for i,h in enumerate(s.H)]
            else: L.append((s.H[0],hm))
            for o,q,m in s.held: L.append((o,L[3 if q=='R' else 6][1]@m))
            for o,m in L:
                l,q,c=Matrix(m.tolist()).decompose();o.rotation_mode='QUATERNION'
                if 'q0' in o and Vector(o['q0']).dot(Vector(q))<0: q=-q
                o['q0']=list(q);o.location=l;o.rotation_quaternion=q;o.scale=c if np.linalg.det(m[:3,:3])>0 else c
                for w in('location','rotation_quaternion'): o.keyframe_insert(w,frame=f)
                if o in s.H and s.cry: o.keyframe_insert('scale',frame=f)
        if s.cry:
            from mela import curves_
            for h in s.H:
                for fc in curves_(h):
                    if fc.data_path=='scale':
                        for k in fc.keyframe_points: k.interpolation='CONSTANT'
        return s
def T4(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1): return np.array(Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(s,4))
if __name__=='__main__':       # quick look: python3 actors.py out.png
    import sys;sc=reset();world('kloofendal_48d_partly_cloudy_puresky.hdr',1.3,200,(40,35),5,(1,.85,.66),.9);s=math.sin
    A=[Actor((0,1.05,0),0,seed=1,bd='b3202c',pose=('pinch','grip'),hands=lambda t:([.38,-.12,1.12],[.30,.16,1.05])),Actor((0,.35,0),0,'kid','kidkurta','f2b21b','f1eee4','b3202c',cry=True,pose=('point','grip'),tone=2,hands=lambda t:([.22,-.10,.98],[.16,.10,.55])),
       Actor((0,-.35,0),0,'woman','saree','0d7f86','c2185b',pose=('open','open'),hands=lambda t:([.25,-.10,1.00],[.22,.10,.98])),Actor((.05,-1.05,.55),0,'baby','frock','e84a7a','f6f3ea','ffffff',cry=True,tone=2,hands=lambda t:([.16,-.08,.36],[.16,.08,.34])),Actor((-.2,-1.55,0),.2,seed=2,dress='lungi',top='4a7fb5',low='f0ead8',bd='b0222a',tone=1)]
    for a in A: a.bake(3)
    g=Geo();g.box((0,0,-.05),(8,8,.1),'pave',(.9,.85,.8));g.build('fl');q=bpy.data.cameras.new('c');c=obj('c',q);sc.camera=c;c.location=(5.2,-.25,1.35);c.rotation_euler=(math.radians(87),0,math.radians(90));q.lens=60
    sc.render.resolution_x=1100;sc.render.resolution_y=720;sc.cycles.samples=24;sc.render.use_motion_blur=False;sc.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
