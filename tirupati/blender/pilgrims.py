"""Pilgrims in kurta and lungi walking out of the check post, and the one the camera closes in on. All people are invented."""
from lib import *
from people import SDF,SK,HAIR,GREY,WHITE,c as c8
import hashlib
NPH=16
K=lambda top,lun,chk,**k:dict(top=c8(top),lun=c8(lun),chk=c8(chk),**k)
MEN=[K('e9912a','f1eee4','b0222a',skin=1,namam=1,hair='grey',towel='c4322c'),K('f3efe2','2f6ea8','f0ead8',skin=0),K('b8323a','f1eee4','d9a12b',skin=2,namam=1),K('2f8f66','e9dfc6','7a2b2b',skin=3,hair='bald',namam=1),
 K('efe9da','8a2f3c','e6c98a',skin=1,hair='grey',towel='e39a1f'),K('d9a53a','f3efe2','2f6b3a',skin=0,namam=1),K('4a7fb5','f0ead8','b0222a',skin=2),K('f6f3ea','3b7a4a','f0e2b0',skin=3,towel='c4482a'),
 K('a8467f','f1eee4','7a2b7f',skin=1),K('e6d9a8','b5502a','f2e3b8',skin=0,hair='bald',namam=1),K('57a08f','f3efe2','d79a2b',skin=2,hair='grey'),K('d8643a','345a8c','e8e2d0',skin=1,namam=1),
 K('f1eee4','e39a1f','a3232c',skin=3,namam=1,towel='f3efe2'),K('7f9f3f','f0ead8','3b4250',skin=0)]
HERO=dict(top=c8('ef8f22'),lun=c8('f3efe2'),chk=c8('b3202c'),skin=1,namam=1,hair='grey',towel='b3202c')
def man(sp,phase,vox,hero=False):
    """long-sleeved kurta over an ankle-length checked lungi; faces +x. hero: no head, palms joined. returns V,F,C,neck"""
    sk=SK[sp['skin']];a=np.array(sp['top']);b=np.array(sp['lun']);ck=np.array(sp['chk']);S=SDF();ph=phase*2*math.pi;amp=.40;lL,lR=math.sin(ph),-math.sin(ph);hip=.87+.016*math.cos(2*ph);lean=.045
    rot=lambda l,t:np.array([math.sin(t)*l,0,-math.cos(t)*l]);sw_=.03*math.sin(ph)
    for sg,s,cp in((1,lL,ph),(-1,lR,ph+math.pi)):
        h=np.array([0,sg*.085,hip]);sw=max(0,math.cos(cp));kn=h+rot(.42,s*amp+sw*.35);an=kn+rot(.41,s*amp-sw*.55-.05);S.cap(h,kn,.085,.066,b);S.cap(kn,an,.060,.042,b);S.cap(an+[-.04,0,-.035],an+[.13,0,-.05],.036,.028,sk,.02);S.cap(an+[-.06,0,-.068],an+[.15,0,-.078],.034,.034,(.10,.05,.03),.004)
    S.skirt([0,0,hip+.05],[sw_*.5,0,.11],.150,.182,b,.03,1.0*abs(lL),.045)
    sh=np.array([lean*.52,0,hip+.53]);nk=sh+[.005,0,.07]
    S.cap([.005,0,hip+.1],sh-[0,0,.1],.150 if not hero else .156,.155,a,.06);S.cap(sh+[0,.12,-.035],sh+[0,-.12,-.035],.082,.082,a,.06);S.skirt([0,0,hip+.12],[sw_*.4,0,hip-.33],.158,.200,a,.04,.30*abs(lL),.030)
    S.cap(sh+[.01,0,.0],nk+[.002,0,-.018],.068,.062,a,.02);S.cap(nk-[0,0,.03],nk+[.012,0,.06],.056,.052,sk,.004)
    for sg,s in((1,lR),(-1,lL)):
        so=sh+np.array([0,sg*.185,-.04])
        if hero: el=so+[.07,sg*.035,-.25];ha=sh+np.array([.245,sg*.050,-.135])
        else: ar=s*.40;el=so+rot(.27,ar)+[0,sg*.04,0];ha=el+rot(.24,ar+.35)
        S.cap(so,el,.056,.047,a,.04);S.cap(el,ha,.046,.038,a,.02);d=(ha-el)/np.linalg.norm(ha-el)
        if not hero: S.ell(ha+d*.055,[.040,.027,.045],sk,.015)
    if sp.get('towel'):
        t=c8(sp['towel'])            # soft cotton shawl: thin pleats side by side over one shoulder
        for q in range(4):
            y=.062+q*.027;e=.006*(q%2);S.cap(sh+[.085-.006*q,y,.028],sh+[.132+e-.010*q,y,-.10],.017,.018,t,.012);S.cap(sh+[.132+e-.010*q,y,-.10],[.172+e-.012*q,y*.96,hip+.06-.02*(q%2)],.018,.020,t,.012)
            S.cap(sh+[.085-.006*q,y,.028],sh+[-.075,y,.030],.017,.017,t,.012);S.cap(sh+[-.075,y,.030],sh+[-.145,y,-.10],.017,.018,t,.012);S.cap(sh+[-.145,y,-.10],[-.175,y*.96,hip+.02],.018,.020,t,.012)
    hd=nk+[.022,0,.145]
    if not hero:
        hc=GREY if sp.get('hair')=='grey' else HAIR
        S.ell(hd,[.098,.080,.118],sk,.03);S.ell(hd+[.055,0,-.055],[.05,.052,.05],sk,.03);S.ell(hd+[.102,0,-.012],[.018,.014,.026],sk,.012);[S.ell(hd+[-.005,y*.082,-.01],[.02,.012,.03],sk,.01) for y in(1,-1)];S.ell(hd+[.092,0,-.040],[.014,.034,.008],hc,.004)
        if sp.get('hair')!='bald': S.ell(hd+[-.022,0,.038],[.097,.088,.098],hc,.008)
    tw=np.array(c8(sp['towel'])) if sp.get('towel') else None
    def colfn(V,C,i):
        C=C.copy();x,y,z=V.T;ang=np.arctan2(y,x);m=np.all(np.abs(C-b)<1e-6,1)
        up_=m&(z>hip-.31);C[up_]=a;m=m&~up_
        g=((ang*.17/.055)%1<.16)|((z/.055)%1<.16);C[m&g]=b*.45+ck*.55;C[m&((ang*.17/.055)%1<.16)&((z/.055)%1<.16)]=ck;C[m&(z<.20)]=ck;C[m&(z>.165)&(z<.178)]=(.80,.52,.08)
        m=np.all(np.abs(C-a)<1e-6,1);C[m&(z<hip-.315)]=a*.72;C[m&(x>.1)&(np.abs(y)<.021)&(z>hip+.18)]=a*.80;st=m&(np.abs(y)<.006)&(x>.1)&(z>hip+.20)&((z/.05)%1<.18);C[st]=(.85,.80,.66)
        if tw is not None: m=np.all(np.abs(C-tw)<1e-6,1);C[m&(z<hip+.10)&((z/.022)%1<.45)]=(.88,.66,.16)
        if not hero:
            f=V-hd;fr=f[:,0]>.06
            for yy in(.032,-.032): C[fr&(np.hypot(f[:,1]-yy,(f[:,2]-.018)*1.7)<.0115)]=(.02,.014,.011)
            if sp.get('namam'): q=fr&(f[:,2]>.045)&(f[:,2]<.10);C[q&(np.abs(f[:,1])<.026)&(np.abs(f[:,1])>.010)]=(.85,.83,.78);C[q&(np.abs(f[:,1])<.007)]=(.55,.02,.02)
        return C
    V,F,C=S.mesh(vox,colfn);return V,F,C,nk
def face():
    """detailed head for the close-up, neck base at the origin, looking +x"""
    sk=np.array((.30,.165,.092));S=SDF();h=np.array([.022,0,.145]);W=(.74,.72,.68);Y=(1,-1);lip=(.25,.085,.065)
    S.cap([-.005,0,-.05],h-[.012,0,.05],.058,.054,sk,.02);S.ell(h+[-.014,0,.022],[.100,.080,.100],sk,.02);S.ell(h+[.030,0,-.040],[.062,.060,.074],sk,.035);S.ell(h+[.062,0,-.088],[.026,.028,.020],sk,.022)
    for y in Y:
        S.ell(h+[.058,y*.042,-.026],[.026,.022,.022],sk,.022);S.cap(h+[.088,y*.014,.030],h+[.070,y*.050,.032],.0085,.007,sk,.014);S.ell(h+[-.008,y*.082,-.008],[.016,.010,.030],sk,.008);S.ell(h+[-.004,y*.085,-.040],[.009,.008,.012],sk,.006)
        S.cap(h+[.0885,y*.018,.0105],h+[.078,y*.046,.0085],.0068,.0055,sk*.90,.004);S.cap(h+[.0845,y*.019,-.0095],h+[.075,y*.045,-.0085],.0060,.0050,sk*.92,.005);S.ell(h+[.099,y*.0135,-.028],[.010,.0085,.0085],sk,.006)
        S.cap(h+[.0965,y*.016,.0325],h+[.077,y*.054,.0325],.0050,.0030,(.23,.21,.20),.003);S.cap(h+[.103,y*.004,-.0415],h+[.084,y*.038,-.0530],.0095,.0045,W,.005);S.cap(h+[.090,y*.010,-.0620],h+[.077,y*.031,-.0535],.0050,.0032,lip,.004)
    S.cap(h+[.084,0,.026],h+[.108,0,-.020],.0085,.0115,sk,.012);S.ell(h+[.109,0,-.0245],[.0115,.0115,.0105],sk,.008);S.cap(h+[.091,-.012,-.0675],h+[.091,.012,-.0675],.0055,.0055,lip,.004)
    S.ell(h+[-.030,0,.030],[.098,.0865,.094],W,.006)
    for y in Y: S.cap(h+[.010,y*.079,.030],h+[.014,y*.079,-.005],.008,.005,W,.005)
    def cf(V,C,i):
        C=C.copy();f=V-h;n=noise(V[:,0]*100,V[:,1]*100+V[:,2]*130,1.1);hair=np.all(np.abs(C-np.array(W))<1e-6,1);C*=1+(.16*(n-.5))[:,None];r_=(np.sin((f[:,1]+f[:,0]*.25)*620+3*np.sin(f[:,0]*50))*.5+.5);C[hair]*=(.62+.38*r_[hair])[:,None]
        s_=~hair;br=s_&(f[:,0]>.0);jaw=br&(f[:,2]<-.05)&(np.abs(f[:,1])<.075);C[jaw]=C[jaw]*.80+np.array((.30,.28,.26))*.20;ch=np.hypot(np.abs(f[:,1])-.042,(f[:,2]+.028)*1.1);C[:,0]*=1+.18*np.exp(-(ch/.018)**2)*br
        for z0 in(.052,.063,.074): C[br&(np.abs(f[:,2]-z0-.003*np.cos(f[:,1]*50))<.0011)&(np.abs(f[:,1])<.043)]*=.80
        q=(f[:,0]>.05)&(f[:,2]>.040)&(f[:,2]<.098);ay=np.abs(f[:,1]);C[q&(ay<.0205)&(ay>.0125)]=(.90,.88,.82);C[q&(ay<.0205)&(f[:,2]<.046)]=(.90,.88,.82);C[q&(ay<.0042)&(f[:,2]>.046)]=(.62,.02,.02);return C
    V,F,C=S.mesh(.0030,cf);Vs,Fs,Cs=[V],[F],[C];o=len(V)
    for y in Y:
        e=h+np.array([.0715,y*.031,.0010]);G=SDF();G.ell(e,[.0165,.0165,.0165],(.80,.77,.72),.001);ga=np.array([1,.13-y*.02,.03]);ga/=np.linalg.norm(ga)
        def ec(V,C,i):
            C=C.copy();d=V-e;d/=np.linalg.norm(d,axis=1)[:,None];a=np.degrees(np.arccos(np.clip(d@ga,-1,1)));C[a<30]=(.085,.038,.016);C[(a<30)&(a>26)]=(.03,.015,.01);C[a<12.5]=(.004,.004,.004);hl=np.array([.93,.25,.27]);hl/=np.linalg.norm(hl);C[np.degrees(np.arccos(np.clip(d@hl,-1,1)))<4.5]=(1,1,1);return C
        v,f,c_=G.mesh(.0014,ec);Vs.append(v);Fs.append(f+o);Cs.append(c_);o+=len(v)
    return np.concatenate(Vs),np.concatenate(Fs),np.concatenate(Cs)
def hands():
    """palms joined in namaste, wrists at (0,+-.05,0), pointing up and forward"""
    sk=np.array((.30,.165,.092));S=SDF();ax=np.array([.42,0,.91])
    for y in(1,-1):
        w=np.array([0,y*.046,0]);p=np.array([.030,y*.0150,.060]);S.cap(w,p,.026,.022,sk,.02);sd=np.array([.91,0,-.42])
        for q in range(4): o=p+sd*(q-1.5)*.0165+ax*.012;L_=(.072,.082,.077,.060)[q];S.cap(o-ax*.045,o,.0125,.0100,sk,.010);S.cap(o,o+ax*L_+[0,-y*.0045,0],.0095,.0072,sk,.0025);S.ell(o+ax*(L_-.002)+[0,y*.0035,0],[.005,.0035,.0065],(.42,.27,.20),.001)
        o=p-sd*.030;S.cap(o-ax*.03,o+ax*.022,.0115,.0085,sk,.006)
    return S.mesh(.0030)
def _bake(f,jobs):
    import multiprocessing as mp
    if not os.path.exists(f):
        with mp.get_context('fork').Pool(3) as P: R=P.starmap(man,jobs)
        D={}
        for j,(V,F,C,n) in enumerate(R): D[f'V{j}'],D[f'F{j}'],D[f'C{j}'],D[f'N{j}']=V,F,C,n
        np.savez(f,**D)
    return np.load(f)
SRC=hashlib.md5(open(__file__).read().split('def face')[0].encode()).hexdigest()[:8]
def library(vox=.018,name='men'):
    D=_bake(f'{ROOT}/data/cache/men_{SRC}_{vox}.npz',[(s,p/NPH,vox) for s in MEN for p in range(NPH)]);cl=lib_coll(name)
    for j in range(len(MEN)*NPH): mesh(f'{name}_{j:04d}',D[f'V{j}'],D[f'F{j}'],[MAT('cloth')],None,D[f'C{j}'],True,coll=cl)
    return cl
def hero(pos,rz,stride=1.32,nh=32):
    """pos(frame)->world xyz; body from nh baked phases, rigid head and hands follow"""
    D=_bake(f'{ROOT}/data/cache/hero_{SRC}_{nh}.npz',[(HERO,p/nh,.0085,True) for p in range(nh)]);cl=lib_coll('hero')
    for j in range(nh): mesh(f'hero_{j:03d}',D[f'V{j}'],D[f'F{j}'],[MAT('cloth')],None,D[f'C{j}'],True,coll=cl)
    V,F,C=face();hd=mesh('hface',V,F,[MAT('skin')],None,C,True);V,F,C=hands();hn=mesh('hhands',V,F,[MAT('skin')],None,C,True);P0,d0=pos(1);b=scatter('herob',cl,np.array([P0]),[0],np.array([rz]),1.)
    c,s=math.cos(rz),math.sin(rz)
    def up(sc,*a):
        P,d=pos(sc.frame_current);q=(d/stride)%1;j=int(q*nh)%nh;move(b,np.array([P]),[j],np.array([rz]));zl=0.
        j1=(j+1)%nh;w=q*nh-int(q*nh);n=np.array(D[f'N{j}'])
        W=lambda l:np.array([P[0]+l[0]*c-l[1]*s,P[1]+l[0]*s+l[1]*c,P[2]+l[2]])
        hd.location=W(n+[.004,0,.003]);hd.rotation_euler=(0,.02+.012*math.sin(2*math.pi*q*2),rz+.03*math.sin(2*math.pi*q));hn.location=W(n-[.005,0,.07]+np.array([.262,0,-.120]));hn.rotation_euler=(0,0,rz)
    up(bpy.context.scene);bpy.app.handlers.frame_change_pre.append(up)
def crowd(name,cl,who,base):
    """base(f)->pos, heading, walked distance"""
    who=np.asarray(who);ix=lambda d:who*NPH+np.floor((d/1.32)%1*NPH).astype(int)%NPH;P,H,D=base(1);o=scatter(name,cl,P,ix(D),H,1.)
    def up(s,*a): P,H,D=base(s.frame_current);move(o,P,ix(D),H)
    bpy.app.handlers.frame_change_pre.append(up)
