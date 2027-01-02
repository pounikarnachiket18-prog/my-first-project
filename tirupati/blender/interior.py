"""Indoor pilgrim life: Kalyanakatta (mundan), laddu counters, Annaprasadam dining hall. Posed SDF people with smooth hand cycles."""
from lib import *
from people import SDF,SK,HAIR,GREY,WHITE,CAST,c as c8
import hashlib
from assets import sign,quad
NP_=24
def ik(a,b,l1,l2,pole):
    a,b=np.array(a,'f8'),np.array(b,'f8');d=b-a;L=min(np.linalg.norm(d),(l1+l2)*.995);d=d/np.linalg.norm(d);b=a+d*L;x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,0));p=np.array(pole,'f8');p=p-d*(p@d);p/=np.linalg.norm(p)+1e-9; return a+d*x+p*h,b
def head(sp,vox,mode):
    """head with neck base at the origin, looking +x"""
    sk=SK[sp.get('skin',0)];S=SDF();hd=np.array([.03,0,.145]);hc=sp.get('haircol',HAIR)
    S.cap([0,0,-.05],hd-[0,0,.06],.055,.052,sk,.03); S.ell(hd,[.098,.080,.118],sk,.03); S.ell(hd+[.055,0,-.055],[.05,.052,.05],sk,.03); S.ell(hd+[.102,0,-.012],[.018,.014,.026],sk,.012)
    for y in(1,-1): S.ell(hd+[-.005,y*.082,-.01],[.02,.012,.03],sk,.01)
    if mode=='short': S.ell(hd+[-.022,0,.038],[.097,.088,.098],hc,.008)
    elif mode=='half': S.ell(hd+[-.022,0,.034],[.095,.085,.097],hc,.008)
    elif mode=='bald': S.ell(hd+[-.012,0,.03],[.094,.083,.099],np.array(sk)*1.08 if not sp.get('sandal') else np.array((.62,.42,.14)),.02)
    else:
        S.ell(hd+[-.025,0,.03],[.100,.090,.102],hc,.008); S.ell(hd+[-.125,0,-.03],[.052,.06,.055],hc,.01); S.ell(hd+[-.14,0,0],[.036,.056,.024],(.8,.78,.68) if sp.get('flowers')==1 else (.85,.35,.03),.005)
    def colfn(V,C,i):
        C=C.copy();f=V-hd;fr=f[:,0]>.06
        if mode=='half': m=np.all(np.abs(C-np.array(hc))<1e-6,1)&((f[:,1]<.012+.010*np.sin(f[:,0]*70))|(f[:,0]>.055)); C[m]=np.array(sk)*1.12
        for y in(.032,-.032): C[fr&(np.hypot(f[:,1]-y,(f[:,2]-.018)*1.5)<.0135)]=(.01,.008,.007)
        if sp.get('namam') and mode!='half': C[fr&(np.abs(np.abs(f[:,1])-.018)<.008)&(f[:,2]>.045)&(f[:,2]<.10)]=(.85,.83,.78);C[fr&(np.abs(f[:,1])<.007)&(f[:,2]>.045)&(f[:,2]<.10)]=(.55,.02,.02)
        elif sp['kind'] in('saree','salwar'): C[fr&(np.hypot(f[:,1],f[:,2]-.055)<.010)]=(.5,.01,.02)
        C[fr&(np.abs(f[:,1])<.024)&(np.abs(f[:,2]+.058)<.006)]=np.array(sk)*.45; return C
    return S.mesh(vox*.8,colfn)
def fig(sp,pose,p,vox):
    """pose: barber, tonsure, eat, serve, give, take. p 0..1 cycle. faces +x. returns V,F,C"""
    k=sp['kind'];sk=SK[sp.get('skin',0)];a=np.array(sp['a']);b=np.array(sp['b']);S=SDF();w=.5-.5*math.cos(2*math.pi*p);s1=math.sin(2*math.pi*p);fem=k in('saree','salwar');mode={'bun':'bun','plait':'bun'}.get(sp.get('hair','short'),sp.get('hair','short')); prop=[]
    lg=a if k=='saree' else b; bare=k in('dhoti','dhotibare')
    if pose in('barber','eat'):
        z=.52 if pose=='eat' else .50; sp_=.10 if pose=='eat' else .27; hip=np.array([0,0,z]);K=[np.array([.40,y*sp_,z-.03]) for y in(1,-1)];A=[np.array([.38,y*(sp_+.01),.07]) for y in(1,-1)];lean=.12+.06*w if pose=='eat' else .36
    elif pose=='tonsure': hip=np.array([0,0,.13]);K=[np.array([.27,y*.27,.11]) for y in(1,-1)];A=[np.array([.20,-y*.10,.07]) for y in(1,-1)];lean=.30+.01*s1
    else: hip=np.array([0,0,.86]);K=[np.array([.02,y*.09,.45]) for y in(1,-1)];A=[np.array([0,y*.10,.07]) for y in(1,-1)];lean={'serve':.30+.05*w,'give':.10+.05*w,'take':.10}[pose]
    for y,kn,an in zip((1,-1),K,A):
        h=hip+[0,y*.085,0];S.cap(h,kn,.088 if fem else .080,.066 if fem else .062,lg,.05);S.cap(kn,an,.064,.046,sk if bare else lg,.03)
        ft=np.array([.10,0,-.03]) if pose!='tonsure' else np.array([.03,-y*.09,-.01]); S.cap(an+[-.02,0,-.03],an+ft,.037,.030,sk,.02)
    S.ell(hip+[0,0,.02],[.13,.17,.13] if not(k in('kurta','salwar') and hip[2]>.8) else [.08,.12,.07],a if k in('kurta','salwar') and pose!='tonsure' else lg,.05)
    if fem and pose=='eat': S.ell([.20,0,.50],[.27,.20,.10],lg,.05);S.cap([.38,0,.44],[.37,0,.12],.13,.15,lg,.06)
    if fem and hip[2]>.8: S.skirt([0,0,.96],[0,0,.07],.15,.205,a,.03,.15) if k=='saree' else S.skirt([0,0,.96],[0,0,.44],.142,.195,a,.03,.05,.04)
    if bare and hip[2]>.8: S.skirt([0,0,.96],[0,0,.17],.145,.17,b,.03,.1,.045)
    if k=='kurta' and hip[2]>.8: S.skirt([0,0,.96],[0,0,.46],.148,.185,a,.03,.05,.03)
    sh=hip+np.array([math.sin(lean)*.53,0,math.cos(lean)*.53]);t=np.array(sk) if k=='dhotibare' or (pose=='tonsure' and not fem) else (b if k=='saree' else a)
    S.cap(hip+[.01,0,.09],sh-[.02,0,.10],.138,.145,t,.06);S.cap(sh+[0,.11,-.03],sh+[0,-.11,-.03],.082,.082,t,.06)
    if fem: S.ell(sh+[.075,.06,-.14],[.07,.065,.065],t,.05);S.ell(sh+[.075,-.06,-.14],[.07,.065,.065],t,.05)
    if k=='saree': S.cap(hip+[.10,-.12,.08],sh+[.07,.11,.01],.06,.05,a,.04);S.cap(sh+[-.08,.10,0],hip+[-.16,.06,.10],.06,.09,a,.03);S.cap(sh+[.05,.11,.03],sh+[-.08,.1,.02],.055,.055,a,.03)
    if sp.get('towel') is not None and pose!='tonsure': S.cap(sh+[.08,.08,.04],hip+[.17,.06,.20],.036,.04,sp['towel'],.01);S.cap(sh+[.08,-.08,.04],hip+[.17,-.06,.20],.036,.04,sp['towel'],.01);S.cap(sh+[.07,.08,.05],sh+[-.05,0,.06],.036,.036,sp['towel'],.01);S.cap(sh+[.07,-.08,.05],sh+[-.05,0,.06],.036,.036,sp['towel'],.01)
    bow={'barber':.55,'tonsure':.72,'eat':.35-.12*w,'serve':.55,'give':.28,'take':.28}[pose]; nk=sh+np.array([.03+.05*bow,0,.065]); q=math.cos(bow),math.sin(bow)
    mouth=nk+np.array([q[0]*.14+q[1]*.09,0,q[0]*.09-q[1]*.14]); e=w**1.4
    if pose=='eat': HR=np.array([.50,-.03+.02*s1,.84])*(1-e)+(mouth+[.05,-.01,-.02])*e; HL=np.array([.36,.17,.80])
    elif pose=='barber': HL=np.array([.60,.07,.865]);HR=np.array([.64-.10*w,-.085+.03*s1,.90+.035*math.sin(math.pi*w)])
    elif pose=='tonsure': HL=np.array([.24,.07,.19]);HR=np.array([.25,-.06,.20])
    elif pose=='serve': HL=np.array([.16,.30,.80]);HR=np.array([.56-.10*w,-.12+.22*w*0,1.04-.10*(1-w)])
    elif pose=='give': HL=np.array([.34+.16*w,.08,1.12]);HR=np.array([.34+.16*w,-.08,1.12])
    else: HL=np.array([.40+.03*w,.05,1.10]);HR=np.array([.40+.03*w,-.05,1.10])
    slv=np.array(sk) if (k=='dhotibare' or (pose=='tonsure' and not fem)) else t
    hn=[]
    for y,H in((1,HL),(-1,HR)):
        so=sh+[0,y*.175,-.03];el,ha=ik(so,H,.28,.27,(-.35,y*.55,-.8));S.cap(so,el,.052,.043,slv,.03);S.cap(el,ha,.040,.030,slv if k=='kurta' else sk,.02);d=(ha-el)/np.linalg.norm(ha-el);S.ell(ha+d*.032,[.036,.032,.026],sk,.02);hn.append((ha,d,y))
        if fem: S.cap(ha-d*.055,ha-d*.05,.034,.034,(.75,.45,.08),.003)
        if y==-1: hr=ha+d*.05
        else: hl=ha+d*.05
    V,F,C=S.mesh(vox); hV,hF,hC=head(sp,vox,mode if pose!='tonsure' else sp.get('ton','half')); x,z=hV[:,0].copy(),hV[:,2].copy();hV[:,0]=x*q[0]+z*q[1];hV[:,2]=-x*q[1]+z*q[0];hV=hV+nk
    Vs,Fs,Cs=[V,hV],[F,hF+len(V)],[C,hC]
    def part(P,vx=.008): v,f,cc=P.mesh(vx);o=sum(map(len,Vs));Vs.append(v);Fs.append(f+o);Cs.append(cc)
    for ha,d,y in hn:          # fingers: fine mesh, curled a little
        sd_=np.cross(d,[0,0,1.]);sd_/=np.linalg.norm(sd_)+1e-9;dn=np.cross(sd_,d);dn*=-np.sign(dn[2]+1e-9);cu=.55 if pose in('eat','barber','serve') else .2;G=SDF();c0=ha+d*.045
        for q in range(4):
            o=c0+sd_*(q-1.5)*.0165+d*.012;L_=(.030,.034,.032,.026)[q];m=o+d*L_+dn*L_*cu*.5;G.cap(o-d*.02,m,.0105,.0095,sk,.004);G.cap(m,m+d*L_*(1-cu*.5)*.8+dn*L_*cu,.0095,.0075,sk,.004)
        o=ha+d*.02+sd_*y*(-.024);G.cap(o,o+d*.035+sd_*y*-.016+dn*.012,.0125,.0105,sk,.004);G.cap(o+d*.035+sd_*y*-.016+dn*.012,o+d*.060+sd_*y*-.008+dn*.022,.0105,.008,sk,.004); part(G,.006)
    if pose=='barber': part(SDF().cap(hr+[-.02,0,0],hr+[.055,.045,-.02],.007,.006,(.10,.07,.05),.003).cap(hr+[.05,.045,-.02],hr+[.10,.05,-.035],.009,.009,(.75,.76,.78),.003))
    if pose=='serve': part(SDF().cap(hr,hr+[.10,.03,-.17],.009,.009,(.7,.71,.73),.004).ell(hr+[.12,.035,-.20],[.06,.06,.028],(.72,.73,.75),.006).ell(hr+[.12,.035,-.185],[.052,.052,.03],(.86,.84,.76),.003)); part(SDF().cap(hl+[0,0,-.13],hl+[0,0,-.30],.135,.115,(.62,.63,.65),.01).ell(hl+[0,0,-.06],[.118,.118,.07],(.84,.82,.74),.003).cap(hl+[0,-.13,-.11],hl+[0,0,0],.006,.006,(.5,.5,.52),.003).cap(hl+[0,.13,-.11],hl+[0,0,0],.006,.006,(.5,.5,.52),.003))
    V,F,C=np.concatenate(Vs),np.concatenate(Fs),np.concatenate(Cs); return V*sp.get('h',1.),F,C
def figs(name,pose,who,vox,nph=NP_):
    """collection: who x phases"""
    os.makedirs(ROOT+'/data/cache',exist_ok=True); src=hashlib.md5((open(__file__).read().split('# ---- sets')[0]+repr(who)).encode()).hexdigest()[:8];f=f'{ROOT}/data/cache/fig_{pose}_{src}_{vox}_{nph}.npz'
    if not os.path.exists(f):
        import multiprocessing as mp
        with mp.get_context('fork').Pool(3) as P: R=P.starmap(fig,[(s,pose,q/nph,vox) for s in who for q in range(nph)])
        D={}
        for j,(V,F,C) in enumerate(R):D[f'V{j}'],D[f'F{j}'],D[f'C{j}']=V,F,C
        np.savez(f,**D)
    D=np.load(f);cl=lib_coll(name)
    for j in range(len(who)*nph): mesh(f'{name}_{j:04d}',D[f'V{j}'],D[f'F{j}'],[MAT('cloth')],None,D[f'C{j}'],True,coll=cl)
    return cl
class Seated:
    def __init__(s,name,pose,who,idx,P,R,vox,period=72,seed=0,nph=NP_):
        r=np.random.default_rng(seed);s.n=nph;s.k=np.asarray(idx);s.o=scatter(name,figs(name+'L',pose,who,vox,nph),P,s.k*nph,R,1.);s.ph=r.uniform(0,1,len(P));s.T=period*r.uniform(.85,1.25,len(P));s.up(bpy.context.scene);bpy.app.handlers.frame_change_pre.append(s.up)
    def up(s,sc,*a): move(s.o,None,s.k*s.n+(np.floor(((s.ph+sc.frame_current/s.T)%1)*s.n)).astype(int)%s.n,None)
# ---- sets ----
def area(loc,size,energy,col=(1,.95,.86),rot=(0,0,0)):
    L=bpy.data.lights.new('area','AREA');L.shape='RECTANGLE';L.size,L.size_y=size;L.energy=energy;L.color=col;o=bpy.data.objects.new('area',L);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.visible_camera=False;return o
def rbox(g,p,d,mat,col): g.box(p,d,mat,col)
def garland(g,p,q,sag=.35,n=46):
    for k in range(n):
        t=k/(n-1);x=np.array(p)*(1-t)+np.array(q)*t-[0,0,sag*4*t*(1-t)];g.lathe(x,[(.01,-.055),(.06,0),(.01,.055)],'plain',[(.85,.31,.02),(.88,.58,.04)][k//5%2],n=6)
def hall(L,Wd,H,wall=(.80,.74,.62),floor=(.72,.68,.62),beam=(.62,.20,.14),win=True):
    """long hall along x from 0..L, half-width Wd, tall openings with daylight on -y"""
    g=Geo();g.box((L/2-2,0,-.05),(L+8,2*Wd+2,.1),'steps',floor);g.box((L/2-2,0,H+.1),(L+8,2*Wd+.6,.2),'plaster',(.86,.84,.78))
    for k in range(int(L/4)+2):
        x=k*4-2
        g.box((x,0,H-.18),(.35,2*Wd,.36),'plaster',beam)
        for y in(1,-1):
            g.box((x,y*Wd,H/2),(.55,.55,H),'carved',(.84,.76,.64));g.rectsweep((x,y*Wd,H-.9),.28,.28,[(0,0),(.06,.05),(.16,.22),(.16,.30),(.02,.36)],'carved',(.84,.76,.64));g.rectsweep((x,y*Wd,0),.28,.28,[(.14,0),(.14,.25),(.04,.35),(0,.4)],'carved',(.84,.76,.64))
        if k<int(L/4)+1:
            g.box((x+2,Wd,1.0),(3.5,.25,2.0),'plaster',wall);g.box((x+2,Wd,H-.55),(3.5,.25,1.1),'plaster',wall);g.box((x+2,Wd,1.02),(3.46,.29,.10),'plaster',beam)
            g.box((x+2,-Wd,.45),(3.5,.25,.9),'plaster',wall);g.box((x+2,-Wd,H-.4),(3.5,.25,.8),'plaster',wall)
            for y in(Wd,-Wd):
                for q in range(9): g.box((x+.45+q*.39,y,(2. if y>0 else .9)+.9*(H-3)/2+.2),(.035,.035,H-(3.1 if y>0 else 1.7)),'metal',(.35,.22,.12))
            g.box((x+2,0,H-.10),(1.5,.35,.06),'emit',(1,.95,.84))
            fx=x+2
            for y in(Wd*.5,-Wd*.5): # ceiling fans
                g.box((fx,y,H-.45),(.03,.03,.7),'metal',(.5,.5,.5));g.lathe((fx,y,H-.85),[(.01,0),(.12,.02),(.12,.09),(.01,.11)],'plain',(.75,.73,.68),n=10);[g.box((fx+.34*math.cos(a),y+.34*math.sin(a),H-.80),(.56,.12,.012),'plain',(.72,.70,.64),rz=a) for a in(.3,2.4,4.5)]
    g.box((L+2,0,H/2),(.3,2*Wd,H),'plaster',wall); return g
def laddu_lib(name='lad',n=3,N=1150,fine=True):
    """Srivari laddu: coarse boondi on a ball, cashew halves, raisins, cardamom (ref 'Tirupati laddu ... DSC 0004.jpg')"""
    cl=lib_coll(name)
    for v in range(n):
        r=np.random.default_rng(v+5);m=N if fine else 150;i=np.arange(m)+.5;ph=np.arccos(1-2*i/m);th=math.pi*(1+5**.5)*i;D=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)];D+=r.normal(0,.03,D.shape);D/=np.linalg.norm(D,axis=1)[:,None]
        bump=1+.055*fbm(D[:,0]*3+9*v,D[:,1]*3+D[:,2]*2,1.3,3,v);s=(.052 if fine else .15)*r.uniform(.7,1.35,m)
        a=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],'f8');T=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
        for _ in range(1+fine):
            E={};nv=list(a);NT_=[]
            def md(p,q):
                kk=(min(p,q),max(p,q))
                if kk not in E:x=(nv[p]+nv[q]);E[kk]=len(nv);nv.append(x/np.linalg.norm(x))
                return E[kk]
            for t in T: x,y,z=md(t[0],t[1]),md(t[1],t[2]),md(t[2],t[0]);NT_+=[[t[0],x,z],[x,t[1],y],[z,y,t[2]],[x,y,z]]
            a=np.array(nv);T=np.array(NT_)
        V=(a[None]*s[:,None,None]+(D*bump[:,None]*.95)[:,None]).reshape(-1,3);F=(T[None]+np.arange(m)[:,None,None]*len(a)).reshape(-1,3);pal=np.array([(.60,.30,.055),(.66,.36,.08),(.52,.23,.04),(.70,.43,.12)]);C=np.repeat(pal[r.integers(4,size=m)]*r.uniform(.85,1.1,(m,1)),len(a),0)
        g=Geo();g.add(V,F,'laddu',C,True);g.add(a*.93,T,'laddu',(.42,.19,.03),True)
        if fine:
            for q in range(26):
                d=r.normal(size=3);d/=np.linalg.norm(d);u=np.cross(d,r.normal(size=3));u/=np.linalg.norm(u);w=np.cross(d,u);kd=q%3; sz=[(.17,.085,.055),(.10,.07,.06),(.11,.045,.04)][kd];cc=[(.80,.66,.40),(.16,.055,.02),(.33,.40,.14)][kd]
                X=a[:,0:1]*sz[0]*u+a[:,1:2]*sz[1]*w+a[:,2:3]*sz[2]*d
                if kd==0: X+=(a[:,0:1]**2)*.06*w
                g.add(X+d*1.0,T,'laddu',cc,True)
        V,C,F,M,Sm=g.arr(); g.build(f'{name}{v}',coll=cl)
    return cl
def tray(g,p,rx,ry=None,mat='goldpaint'):
    if ry is None: g.lathe(p,[(.01,0),(rx*.94,.005),(rx,.05),(rx*1.02,.055),(rx*.97,.05),(rx*.9,.018),(.01,.015)],mat,(1,1,1),n=40)
    else: g.box((p[0],p[1],p[2]+.01),(2*rx,2*ry,.02),mat,(.7,.71,.73)); [g.box((p[0]+sx*rx,p[1],p[2]+.045),(.015,2*ry,.09),mat,(.7,.71,.73)) for sx in(1,-1)]; [g.box((p[0],p[1]+sy*ry,p[2]+.045),(2*rx,.015,.09),mat,(.7,.71,.73)) for sy in(1,-1)]
