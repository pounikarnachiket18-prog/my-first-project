"""Sound effects plus an original suspense score (score.py), no narration. Real recordings (licensed Epidemic Sound / vidIQ library files in $SFX, not redistributed in this repo)
layered with synthesised lows. Nothing comes from the reference reel.   usage: film_audio.py  -> audio/film_sfx.wav, audio/stems/*.wav"""
import json,os,sys,wave,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.signal import resample_poly
from dsp import *
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TL={k:(a/24,b/24) for k,a,b in json.load(open(R+"/edit/src/timeline.json"))}; D=TL["night"][1]; ST=R+"/audio/stems"; os.makedirs(ST,exist_ok=True); r=RNG
LIB=os.environ.get("SFX","/home/user/data/sfx")
def fade(x,a=.02,b=.05): x=np.array(x,np.float32); a,b=int(a*SR),int(b*SR); x[...,:a]*=np.linspace(0,1,a); x[...,-b:]*=np.linspace(1,0,b); return x
def nz(d,a,b,col="pink"): return bp(noise(d,col),a,b)
def swell(d,p=2.): t=np.linspace(0,1,int(d*SR)); return t**p
# ------------------------------------------------------------ score
def organ(note,d,br=.5,a=.35,rel=1.2):
    """pipe-organ style tone: several ranks, slow chiff, gentle beating"""
    f=midi(n(note)) if isinstance(note,str) else midi(note); x=0
    for det,g in((-3.5,.5),(0,1),(4,.5)): x=x+g*additive(f,d+rel,[(.5,.35,None),(1,1,None),(2,.62*br+.1,None),(3,.30*br,None),(4,.34*br,None),(6,.14*br,None),(8,.10*br,None)],detune_cents=det)
    N=len(x); t=np.arange(N)/SR; e=np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d+rel-t)/rel)); return (x*e*.16).astype(np.float32)
def pad(notes,d,fc=900,a=2.,rel=2.):
    t=t_(d+rel); o=np.zeros((2,len(t)),np.float32)
    for m in notes:
        f=midi(n(m) if isinstance(m,str) else m)
        for k in range(5):
            ph=f*2**(r.uniform(-9,9)/1200)*t+r.uniform(); s=2*(ph%1)-1; o+=pan(s.astype(np.float32),r.uniform(-.8,.8))
    e=np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d+rel-t)/rel)); return lp(o,fc,2)*e*.05
def piano(note,d=3.5,v=1.): f=midi(n(note)); return additive(f,d,[(1,1,1.1),(2.002,.45,1.7),(3.006,.22,2.5),(4.015,.12,3.4),(5.03,.06,4.5)])*np.minimum(1,t_(d)/.004)*.28*v
def boom(d=3.5,f0=62,f1=27,v=1.): t=t_(d); f=f1+(f0-f1)*np.exp(-t*7); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.5)*v+lp(noise(d,"brown"),140)*np.exp(-t*2.)*v*.8).astype(np.float32)
def braam(note,d=2.6,v=1.): 
    t=t_(d); f=midi(n(note)); o=0
    for k in(1,1.004,.5,1.5): ph=f*k*t; o=o+(2*(ph%1)-1)
    fc=np.exp(-t*1.2); return (np.tanh((lp(o,700)*fc+lp(o,260)*(1-fc)*.8)*.7)*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.8)*v*.5).astype(np.float32)
def score():
    B=Bus(D); dry=Bus(D); T=lambda t,x,g=1.:B.add(t,x,g)
    # I. awe, 0-20: four-bar organ progression in D minor, rising inner line
    prog=[("D3","A3","D4","F4"),("Bb2","F3","D4","G4"),("F3","C4","F4","A4"),("C3","G3","E4","G4")]; bass=["D2","Bb1","F2","C2"]
    for i in range(4):
        t0=i*5.; T(t0,pad(prog[i],5.,700+i*170,1.6,2.5),.9)
        for q in prog[i][: 2+min(2,i)]: T(t0,organ(q,4.9,.25+.12*i),.42+.06*i)
        T(t0,organ(bass[i],4.9,.3,.6),.5)
    mot=["A4","D5","E5","F5","E5","D5","C5","D5"]
    for i in range(int(20/ .625)): 
        t0=i*.625; 
        if t0>=2.5 and t0<19.4: T(t0,piano(mot[i%8],2.4,.30+.35*(t0/20)),.55)
    bt=.4375; ch=[("D3","F3","A3"),("Bb2","D3","F3"),("G2","Bb2","D3"),("A2","C#3","E3")]; ba=["D2","Bb1","G1","A1"]; ost=[0,2,1,2,0,2,1,2]
    def drive(t0,t1,k0,k1,up=0):
        s0=t0; i=0
        while t0<t1-.05:
            c=ch[(i//8)%4]; k=k0+(k1-k0)*(t0-s0)/(t1-s0); nt=c[ost[i%8]]; T(t0,organ(n(nt)+up+12*(1+(i%8 in(3,7))),bt*.75,.45+.4*k,.012,.18),.30+.42*k)
            if i%8==0: L_=min(bt*8,t1-t0); T(t0,organ(n(ba[(i//8)%4])+up,L_,.6,.05,.4),.8); T(t0,pad([n(q)+up if isinstance(q,str) else q for q in c],L_,600+1500*k,.4,.8),.8+.5*k); dry.add(t0,boom(1.6,70,38,.35+.3*k)[:SR],.9)
            if i%8==4: dry.add(t0,boom(1.2,64,40,.22+.25*k),.8)
            tk=hp(noise(.03),3500)*np.exp(-t_(.03)*160); dry.add(t0,pan(tk,.35 if i%2 else -.35),.10+.07*k); t0+=bt; i+=1
    drive(20.85,50.9,0,1.)                                     # II. pursuit, five cities
    for q in("D3","A3","F4"): T(51.2,organ(q,2.4,.2,.6,1.2),.30)      # III. dusk from orbit
    T(51.2,organ("D2",2.4,.2,.4),.45); T(51.5,piano("A4",4,.5),.6); T(52.4,piano("D5",4,.5),.6)
    drive(55.6,64.6,.55,1.25,2)                                # IV. the night match, a tone higher
    for t1,q in((65.6,"D5"),(66.6,"A4"),(67.6,"F4")): T(t1,piano(q,5,.6),.6)   # V. the truth
    for t1,c,b in((65.2,("F3","C4","A4"),"F2"),(68.0,("C3","G3","E4"),"C2"),(70.8,("Bb2","F3","D4"),"Bb1")): T(t1,pad(c,2.8,850,1.,2.),1.1); [T(t1,organ(q,2.8,.25,.8),.26) for q in c]; T(t1,organ(b,2.8,.2,.8),.45)
    for i,q in enumerate(["A4","G4","E4","C4","E4","F4","D4","Bb3"]): T(68.0+i*.7,piano(q,3,.42),.5)
    for t1,c,b,d in((73.6,("F3","A3","C4","F4"),"F2",2.4),(75.9,("Bb2","F3","D4","G4"),"Bb1",2.2),(78.0,("F3","C4","A4","C5"),"F2",2.8)): T(t1,pad(c,d,1000,.8,1.2),1.1); [T(t1,organ(q,d,.35,.5),.34) for q in c]; T(t1,organ(b,d,.3,.5),.6)
    for i,q in enumerate(["F4","A4","C5","F5","D5","C5"]): T(73.9+i*.68,piano(q,4,.5),.55)
    T(78.1,piano("F5",3,.6),.6); T(78.1,boom(2.4,60,36,.4),.5)
    w=reverb(B.x[:,:int(D*SR)],4.2,.42,3800)[:,:int(D*SR)]; return w+dry.x[:,:int(D*SR)]*1.0
# ------------------------------------------------------------ sound design
def metal(d,f=110,v=1.,dec=2.2):
    """groaning / ringing structure: inharmonic modes"""
    return additive(f*r.uniform(.94,1.06),d,[(k,1/(1+i*.55),dec*(1+i*.35)) for i,k in enumerate((1,1.51,2.27,2.94,4.13,5.4,6.8))])*v*.3
def groan(d,f0=70,f1=48): t=t_(d); f=np.linspace(f0,f1,len(t))*(1+.05*np.sin(2*np.pi*3.1*t+2*np.sin(2*np.pi*.9*t))); p=np.cumsum(f)/SR; s=np.sign(np.sin(2*np.pi*p))*np.abs(np.sin(2*np.pi*p))**.3; return fade(bp(s,90,900)*np.sin(np.pi*t/d),.05,.2)*.35
def roar(d,near=.6,v=1.):
    """fragment passing: burning roar with a doppler-ish sweep, peaking at `near` of d"""
    t=np.linspace(0,1,int(d*SR)); e=np.exp(-((t-near)/.26)**2); a=bp(noise(d,"brown"),40,420)*5; b=bp(noise(d,"pink"),500,2600)*.8; fl=1+.35*lp(r.standard_normal(len(t)),14)*18; x=(a*fl+b*e)*e; p=np.linspace(-.7,.6,len(t)); th=(p+1)*np.pi/4; return np.vstack([x*np.cos(th),x*np.sin(th)]).astype(np.float32)*v
def impact(d=6.,v=1.,wet=False):
    t=t_(d); cr=hp(noise(d),900)*np.exp(-t*16)*.7; body=lp(noise(d,"brown"),220)*np.exp(-t*.95)*6; mid=bp(noise(d,"pink"),180,1500)*np.exp(-t*2.4)*1.7; deb=np.zeros(len(t),np.float32)
    for _ in range(90): i=int(r.exponential(1.1)*SR)+int(.15*SR); g=r.uniform(.05,.4); c=bp(noise(.09),400 if wet else 700,2600 if wet else 5200)*np.exp(-t_(.09)*45)*g; deb[i:i+len(c)]+=c[:max(0,len(t)-i)] if i<len(t) else 0
    x=np.tanh((boom(d,85,24,1.6)+cr+body+mid+deb*(1.6 if not wet else .8))*.9); 
    if wet: x=x*.75+bp(noise(d),900,6500)*np.exp(-((t-1.0)/.9)**2)*.30
    return reverb(fade(x*v,.001,1.5),3.4,.30,2600)
def traffic(d,horn=1.,v=1.):
    t=t_(d); o=np.zeros((2,len(t)),np.float32); o+=np.vstack([lp(noise(d,"brown"),330)*1.4,lp(noise(d,"brown"),330)*1.4])+np.vstack([nz(d,400,2200),nz(d,400,2200)])*.18
    for _ in range(int(d*1.6)):   # passing vehicles
        q=r.uniform(1.,2.); i=int(r.uniform(-.3,d)*SR); tt=t_(q); e=np.exp(-((tt/q-.5)/.2)**2); f=r.choice([58,75,95,120])*(1.08-.14*tt/q); eng=(2*((np.cumsum(f)/SR)%1)-1); x=(lp(eng,650)*.30+nz(q,300,1800)*.4)*e; a,b=(-.8,.8) if r.random()<.5 else(.8,-.8); th=(np.linspace(a,b,len(tt))+1)*np.pi/4; s=np.vstack([x*np.cos(th),x*np.sin(th)]); i=max(0,i); j=min(o.shape[1],i+s.shape[1]); o[:,i:j]+=s[:,:j-i]*.6
    for _ in range(int(d*1.1*horn+.5)):
        q=r.choice([.12,.2,.38]); f=r.choice([392,440,494,540]); tt=t_(q); x=sum(np.sign(np.sin(2*np.pi*f*k*tt)) for k in(1,1.26)); x=fade(bp(x,500,3200),.006,.03)*r.uniform(.05,.13)
        for rep in range(r.integers(1,3)): i=int(r.uniform(0,max(.1,d-.6))*SR)+int(rep*q*1.6*SR); s=pan(x,r.uniform(-.8,.8)); j=min(o.shape[1],i+s.shape[1]); o[:,i:j]+=s[:,:max(0,j-i)]
    return fade(o,.05,.12)*v
def crowd(d,v=1.,cheer=None):
    t=t_(d); o=np.zeros((2,len(t)),np.float32)
    for c in(0,1):
        for a,b,g in((250,700,1.),(700,1600,.8),(1600,3400,.35)): x=nz(d,a,b); m=1+.5*lp(r.standard_normal(len(t)),2.5)*60; o[c]+=x*g*np.clip(m,.3,2.2)
    if cheer is not None: o*=.35+1.5*np.exp(-np.maximum(0,t-cheer-.5)*.9)*(1/(1+np.exp(-(t-cheer-.22)*16)))
    return fade(o,.04,.15)*v*.6
def bat(): t=t_(.25); return (np.sin(2*np.pi*720*t)*np.exp(-t*75)+np.sin(2*np.pi*1650*t)*np.exp(-t*120)*.6+hp(noise(.25),1800)*np.exp(-t*220)*.8).astype(np.float32)
def beep(f=880,d=.16): t=t_(d); return fade(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*2*f*t),.004,.02)*.22
def waves(d,v=1.): t=t_(d); return fade(np.vstack([nz(d,200,1800)*(.6+.4*np.sin(2*np.pi*.14*t+k)) for k in(0,1.3)]),.2,.3)*v*.5
def wind(d,v=1.): t=t_(d); return fade(np.vstack([nz(d,150,900)*(1+.4*np.sin(2*np.pi*.3*t+k)) for k in(0,2)]),.1,.2)*v*.4
def riser(d,v=1.): t=np.linspace(0,1,int(d*SR)); f=80*2**(t*2.2); return fade((nz(d,300,6000)*.5+(2*((np.cumsum(f)/SR)%1)-1)*.15)*t**2.4,.02,.02)*v
RC={}; PG=[(.17,.40),(.53,.32)]
def rec(name,t0=0.,d=2.,a=.02,b=.15,f=None,rate=1.,w=1.):
    """a slice of a real recording, level-matched to -14 dB RMS (peaks caught by the mix limiter)"""
    if name not in RC:
        import glob; p=glob.glob(f"{LIB}/{name}.*")[0]; q=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout; RC[name]=np.frombuffer(q,np.float32).reshape(-1,2).T
    x=RC[name][:,int(t0*SR):int((t0+d*rate)*SR)]
    if rate!=1.: m=int(x.shape[1]/rate); i=np.linspace(0,x.shape[1]-1,m); x=np.stack([np.interp(i,np.arange(x.shape[1]),c) for c in x])
    if f: x=np.stack([bp(c,*f) if f[0] else lp(c,f[1]) for c in x])
    g=.2/max(1e-4,np.sqrt(np.mean(np.sort(np.abs(x).ravel())[-x.size//2:]**2))); m_=x.mean(0); x=m_+(x-m_)*w; return fade(x*g,a,min(b,d*.5))
def ride(x,pts):
    """volume automation: (seconds, gain) points"""
    t=np.arange(x.shape[1])/SR; return x*np.interp(t,[p[0] for p in pts],[p[1] for p in pts]).astype(np.float32)
INS=[(31.9,"fall"),(40.35,"ride"),(43.45,"dash"),(61.35,"turf"),(64.78,"run")]      # effect times below were written before the action shots were cut in: M() opens the gaps
CUT=16.6-TL["asteroid"][0]      # the docking is speed-ramped: everything after it moves up
sys.path.insert(0,R+"/tools"); import timeline as tm
P2="hook scale rewind skylab outback roof deorbit nemo night".split(); OL={k:(round(tm.S[k][1]*24)-round(tm.S[k][0]*24))/24 for k in P2}
def place(t):
    """old effect time -> (film time, slow-motion factor, shot)"""
    t=t-CUT+sum(TL[k][1]-TL[k][0] for u,k in INS if t>=u); h=TL["hook"][0]
    if t<h-.35: return t,1.,None
    u=t-h
    for k in P2:
        if u<OL[k]-.12 or k=="night": break
        u-=OL[k]
    g=tm.screen("roof",.8) if k=="roof" else 0; return TL[k][0]+(u if u<0 else g-.8+u if k=="roof" and u<.8 else tm.screen(k,u)),(TL[k][1]-TL[k][0])/OL[k],k
def M(t): return place(t)[0]
def action(A):
    """the action unit's own sound, in film time"""
    f=TL["fall"][0]; A(f-.05,ride(rec("windfall",0,2.6,.03,.06),[(0,.5),(2.2,1.5)]),.95); A(f,ride(rec("fire",6,2.42,.04,.05),[(0,.7),(2.3,1.7)]),.80); A(f,rec("jet",2.4,2.4,.05,.06),.55); A(f+.1,rec("creak",7.2,2.2,.05,.2,(200,3000)),.50); A(f+.9,rec("screech",0,1.4,.1,.1,None,.85),.45); [A(f+u,pan(rec("plates",7.,.6,.002,.3).mean(0),p_),.40) for u,p_ in((.35,-.7),(.8,.6),(1.3,-.3),(1.75,.8))]
    f=TL["ride"][0]; A(f-.04,ride(rec("moto1",.6,2.86,.02,.05),[(0,.9),(2.7,1.3)]),1.05); A(f,rec("moto2",1.2,2.7,.1,.05,(80,900)),.45); A(f,nz(2.75,300,2600)[None].repeat(2,0),.16)
    for t,p_ in((.62,.5),(1.18,-.6),(1.80,.6),(2.35,-.4)): A(f+t-.42,pan(rec("flyby",1.35,.44,.08,.01).mean(0),p_),.55); A(f+t,pan(rec("smash",1.95,1.2,.002,.5).mean(0),p_*.6),1.0); A(f+t,rec("blast_real",0,1.,.002,.4),.62); A(f+t,boom(1.3,105,36,1.1),.75); A(f+t+.15,rec("gravel",2.,.8,.01,.3),.30)
    A(f+.5,pan(rec("skid2",.4,.9,.02,.3).mean(0),.6),.40); A(f+1.25,pan(rec("traffic_kol",9.,.6,.02,.15).mean(0),-.7),.45); A(f+2.05,rec("skid1",.3,.72,.02,.05),.42)
    f=TL["dash"][0]; A(f,rec("traffic_in",27,.6,.02,.3),.42); A(f-.05,rec("jet",3.5,.42,.03,.05),.60); A(f+.34,rec("smash",0,1.2,.002,.4),1.0); A(f+.34,boom(1.4,95,36,.9),.7); A(f+.55,rec("skid2",.4,.80,.02,.06),1.0); A(f+.60,rec("skid1",.3,.76,.02,.06),.75); A(f+.88,rec("crash2",.72,1.,.002,.4),.60)
    for t,g in((1.32,1.),(2.04,.8)): A(f+t,rec("crash1",.75,1.4,.002,.5),1.35*g); A(f+t,rec("metal_blow",8.9,1.3,.002,.5),.75*g); A(f+t+.01,rec("glass",0,1.3,.002,.4),.70*g); A(f+t,boom(1.6,110,34,1.4*g),.95)
    A(f+1.6,rec("steam",0,.8,.05,.3,(900,9000)),.35)
    f=TL["turf"][0]; A(f-.02,rec("flyby",1.75,.55,.03,.02),1.1); A(f,ride(rec("fire",3,.55,.02,.03),[(0,.6),(.5,1.5)]),.6); A(f+.5,rec("blast_massive",.45,2.2,.002,.7),1.40); A(f+.5,rec("metal_blow",0,1.9,.002,.6),.85); A(f+.5,boom(3.,90,22,1.9),1.1); A(f+.65,rec("gravel",0,1.4,.02,.5),.55)
    f=TL["run"][0]; A(f,rec("panic",3.2,1.95,.03,.03),.62); A(f,rec("feet",6.4,1.95,.02,.03),.85); A(f,ride(rec("pant",0,1.9,.02,.04),[(0,1),(1.9,1.3)]),.75); A(f,rec("fire",8,1.95,.05,.03),.42); A(f+.35,rec("flyby",1.6,.5,.12,.1),.45); A(f+1.0,rec("smash",1.95,1.,.002,.1),1.15); A(f+1.0,rec("blast_real",0,1.,.002,.1),.75); A(f+1.0,boom(1.2,100,32,1.3),.9)
def sfx():
    B=Bus(D); action(B.add)
    def A(t,x,g=1.):
        q,z,k=place(t)
        if k and k!="roof" and x.shape[-1]>.6*OL[k]*SR and z>1.02: m=int(x.shape[-1]*z); i=np.linspace(0,x.shape[-1]-1,m); f_=lambda c:np.interp(i,np.arange(len(c)),c).astype(np.float32); x=f_(x) if x.ndim==1 else np.stack([f_(c) for c in x])      # beds slow down with the picture
        B.add(q,x,g)
    B.add(TL["roof"][0],rec("birds",30,3.3,.1,.05,(0,2400)),.16); T0=lambda s,**k:s
    # ---- the docking at speed: air rushing through the hull, thrusters stuttering, one hard clunk as the latches catch
    G=B.add; d=TL["hero"][0]; c=2.62; G(0,ride(rec("rocket",12,d+1.5,.03,.3,(0,900)),[(0,.5),(2.3,1.3),(c,.35),(3.1,.8),(d+1.4,.5)]),.55); G(0,ride(nz(d+1.4,250,4200)[None].repeat(2,0),[(0,.15),(2.2,1.),(c,.12),(3.2,.7),(d+1.3,.3)]),.42)
    [G(t,rec("steam",0,.3,.003,.15,(200,5000)),.50) for t in(.15,.5,.82,1.1,1.36,1.6,1.82)]; [G(c-.75+i*.085,beep(1320+i*40,.04),.20) for i in range(8)]; G(1.0,rec("riser",4.05,1.6,.2,.01),.50)
    G(c,reverb(rec("dock",0,1.6,.002,.6),1.2,.22,2200),1.15); G(c,boom(1.6,95,42,1.1),.9); G(d-.12,rec("flyby",1.3,1.3,.04,.4,(0,3200)),.75); G(d+.3,rec("alarm",0,1.0,.01,.1,(300,4200)),.25)
    # ---- the asteroid: a rumble you feel first, grit ticking past, then the alarm
    A(16.4,ride(rec("rocket",12,4.1,.6,.05,(0,260)),[(0,.15),(2.8,.8),(4.0,1.3)]),1.0); A(16.6,ride(rec("gravel",0,2.6,.2,.3,(400,8000)),[(0,.3),(2.5,1.)]),.30); A(17.0,rec("creak",7.2,2.2,.3,.4,(0,300)),.50); A(17.7,rec("alarm",0,2.35,.01,.05,(300,5200)),.42); A(18.3,rec("riser",3.95,1.75,.2,.01),.62); A(19.25,rec("flyby",1.05,.85,.1,.04,(0,1800)),.9)
    # ---- through the wing (glass, foil), then the truss
    h=20.05; A(h,rec("glass",0,1.3,.002,.4),.80); A(h,rec("smash",1.95,1.3,.002,.4),.75); A(h+.12,rec("glass",0,1.3,.002,.5,None,.72),.6); A(h,boom(1.2,95,40,.8),.6); A(h+.05,rec("plates",.03,.5,.002,.2),.45)
    q=20.47; A(q,rec("blast_massive",15.45,3.,.002,.8),1.35); A(q,rec("metal_blow",0,2.6,.002,.5),1.30); A(q,rec("metal_blow",8.9,2.4,.002,.6,None,.8),.85); A(q,rec("crash1",.75,1.6,.002,.6),.75); A(q,boom(3.6,88,24,1.6),1.1); A(q+.15,rec("screech",0,2.3,.05,.5),.75); A(q+.25,rec("steam",0,2.0,.02,.6,(700,9000)),.45); A(q+.5,rec("creak",7.,2.,.05,.3),.7)
    for t,p in((.35,-.6),(.62,.5),(.95,-.2),(1.3,.7),(1.75,-.7),(2.15,.3)): A(q+t,pan(rec("plates",(2.0,5.0,7.0,10.0,13.0)[int(t*7)%5]-.02,.7,.002,.35).mean(0),p),.50)
    # ---- break-up: every joint lets go
    for t,v,z in((.35,.9,8.9),(.70,.8,4.1),(1.0,.8,7.2),(1.2,.95,9.4),(1.45,.9,11.6),(1.72,1.1,8.9),(2.3,.7,4.4)): A(23.+t,rec("metal_blow",z,1.6,.004,.8),.85*v); A(23.+t,boom(2.2,100,32,.9*v),.6); A(23.+t+.06,rec("plates",7.0,.8,.002,.4),.28)
    A(23.,rec("creak",7,3.6,.02,.6),.95); A(23.9,rec("screech",0,2.2,.05,.5),.62); A(24.0,rec("steam",0,1.9,.02,.7,(700,9000)),.45); A(24.6,rec("blast_far",.06,2.2,.002,.8),.75); A(24.9,ride(rec("rocket",30,2.,.5,.1,(0,240)),[(0,.3),(2.,1.)]),.8)
    # ---- re-entry: fire all round, metal screaming
    A(26.7,ride(rec("fire",6,3.15,.15,.08),[(0,1.0),(3.1,2.1)]),1.15); A(26.8,ride(nz(3.0,400,5200)[None].repeat(2,0),[(0,.3),(2.9,1.)]),.30); A(26.9,rec("creak",7.2,2.6,.1,.4,(0,1600)),.65); A(27.9,rec("screech",0,1.8,.2,.5,None,.7),.35); A(28.6,rec("flyby",.8,1.3,.05,.1),.9)
    for i,t in enumerate((29.75,30.05,30.35,30.65,30.95)): A(t,pan(rec("jet",2.6,1.6,.15,.7,None,1.+.08*i).mean(0),(-.6,.5,-.2,.7,0)[i]),.55)
    A(29.8,ride(rec("rocket",8,2.2,.1,.05,(0,220)),[(0,.9),(2.2,.6)]),.5)
    # ---- Mumbai: Marine Drive traffic, then the pass and the sea
    A(32.0,rec("traffic_in",26,2.65,.03,.08),.55); A(32.0,rec("seawall",24,2.6,.05,.1),.14); A(31.95,rec("flyby",1.75,2.4,.02,.7),1.25); A(32.0,rec("jet",2.9,1.6,.02,.6),.6); A(32.3,rec("creak",7.2,1.4,.05,.4,(200,3000)),.35); A(33.2,rec("fire",4,1.5,.3,.2),.35); A(33.4,rec("gasp",0,1.3,.01,.4),.28)
    A(34.6,rec("seawall",16,3.2,.03,.1),.36); A(34.55,rec("flyby",1.2,1.25,.02,.12),1.0); A(35.60,rec("water_blast",0,2.2,.002,.5),1.25); A(35.60,rec("blast_real",0,1.8,.002,.5),.55); A(35.75,rec("water_blast",5.,2.0,.01,.4),.80); A(35.6,boom(3.,80,25,1.2),.8)
    # ---- Pune highway: wing comes down beside the road, brakes everywhere
    A(37.8,rec("traffic_kol",3.4,2.6,.03,.08),.55); A(37.8,rec("flyby",.95,1.6,.02,.2),1.0); A(39.05,rec("blast_massive",.45,1.6,.002,.2),1.25); A(39.05,rec("metal_blow",8.9,1.5,.002,.4),.85); A(39.05,rec("smash",1.9,1.3,.002,.3),.70); A(39.05,boom(2.4,85,28,1.),.7); A(39.45,rec("skid1",.3,1.2,.02,.3),.50); A(39.5,rec("glass",0,1.3,.002,.4),.35)
    # ---- pile-up at bumper height (times are the simulated contacts)
    c=40.4; A(c,rec("traffic_in",27,1.1,.02,.4),.35); A(c+.05,rec("jet",3.4,.75,.05,.12),.55); A(c+.62,rec("smash",0,1.3,.002,.5),.95); A(c+.62,boom(1.6,95,36,.9),.7); A(c+.75,rec("skid2",.4,1.6,.02,.3),.72); A(c+.95,rec("skid1",.3,2.0,.02,.4),.72)
    for t,g,q,s0,p in((1.16,1.,"crash1",.75,-.4),(1.58,.95,"crash2",.72,.1),(1.66,.7,"crash1",3.0,-.3),(2.32,.9,"crash2",2.7,-.1)): A(c+t,rec(q,s0,1.5,.002,.7),.95*g); A(c+t,boom(1.,110,48,.5*g),.55); A(c+t+.03,rec("glass",0,1.3,.002,.4),.30*g)
    A(c+.9,rec("burn",12,2.4,.1,.2),.30); A(c+.8,rec("panic",1.4,2.4,.15,.25),.30); A(c+.4,rec("feet",6.4,2.8,.1,.2),.20); A(c+2.55,rec("traffic_kol",9.0,.7,.02,.15),.40)
    # ---- Nagpur
    A(43.6,rec("birds",30,1.8,.03,.1),.20); A(43.6,rec("traffic_kol",30,1.8,.03,.1),.22); A(43.5,rec("jet",2.3,2.1,.1,.3),.85); A(43.6,rec("fire",9,1.8,.3,.2),.30); A(44.7,rec("blast_far",0,2.,.01,.9),.50)
    # ---- New Delhi
    A(45.4,rec("birds",60,1.6,.03,.1),.24); A(45.3,rec("flyby",.85,1.75,.05,.15),1.0); A(46.95,rec("blast_massive",15.35,1.9,.002,.4),1.15); A(46.95,rec("blast_real",16.45,2.,.002,.5),.80); A(46.95,boom(3.4,80,24,1.4),.9); A(47.5,rec("gravel",2.,1.6,.02,.4),.35)
    # ---- people running at India Gate
    f=48.6; A(f,rec("panic",3.2,2.65,.04,.12),.62); A(f,rec("feet",2.1,2.65,.03,.12),.62); A(f,rec("feet",20.,2.65,.03,.12,None,1.12),.34); A(f+.1,rec("jet",2.9,.95,.1,.1),.50); A(f+.97,rec("smash",1.95,1.6,.002,.4),1.0); A(f+.97,rec("blast_real",0,1.5,.002,.4),.60); A(f+.97,boom(1.8,95,32,1.),.8); A(f+1.5,rec("gravel",2.,1.1,.02,.3),.35)
    for t,p in((.25,.5),(.7,-.6),(1.5,.7),(1.95,-.3),(2.2,.2)): A(f+t,pan(rec("plates",6.95,.6,.002,.3).mean(0),p),.40)
    # ---- the dive: air building from nothing to a roar, straight into the bowl
    A(51.2,ride(rec("flyby",.1,1.9,.3,.2,(0,1600)),[(0,.1),(1.9,.7)]),.6); A(51.3,ride(nz(4.0,180,3800)[None].repeat(2,0),[(0,.02),(1.4,.25),(2.45,1.),(2.9,.8),(4.0,0)]),.80); A(51.4,ride(rec("jet",1.0,2.5,.3,.1),[(0,.1),(2.4,1.)]),.65); A(52.2,rec("riser",4.05,1.6,.2,.01),.40)
    m=53.8; A(m-.25,ride(rec("crowd",7,3.5,.1,.1,None,1.,1.4),[(0,.08),(.9,.5),(1.6,1.),(3.5,1.)]),.80); A(m+.6,rec("flyby",1.6,1.4,.1,.6),.55); A(m+1.45,rec("feet",6.4,.4,.02,.1),.22); A(m+1.90,reverb(rec("bat",1.05,.45,.001,.2),1.0,.22,5000),1.5); A(m+1.98,ride(rec("crowd",21.7,1.3,.06,.12,None,1.,1.4),[(0,.35),(.3,1.1),(1.3,.7)]),1.0)
    A(m+2.15,ride(rec("rocket",12,1.2,.4,.05,(0,700)),[(0,.1),(1.1,1.)]),.95); A(m+2.6,rec("gasp",0,1.1,.02,.3),.85)
    q=57.; A(q,ride(rec("crowd",22.6,1.9,.03,.1,None,1.,1.4),[(0,.5),(1.9,.8)]),.45); A(q,ride(rec("panic",6,1.85,.2,.05),[(0,.2),(1.8,1.)]),.50); A(q-.30,rec("flyby",.25,2.1,.05,.06),1.25); A(q,ride(rec("fire",3,1.8,.1,.04),[(0,.3),(1.8,1.2)]),.70)
    A(q+1.78,rec("blast_massive",.45,2.75,.002,.3),1.35); A(q+1.78,rec("blast_real",16.45,2.6,.002,.6),1.05); A(q+1.78,rec("metal_blow",8.9,2.7,.002,.4),.70); A(q+1.78,boom(4.,85,22,1.8),1.1); A(q+1.78,rec("cine",.72,2.7,.002,.5),.55)
    A(q+2.35,rec("panic",.1,2.1,.2,.1,None,1.,1.3),.85); A(q+2.2,rec("gravel",2.,2.2,.05,.2),.45); A(q+2.6,rec("fire",8,1.8,.4,.1),.35)
    for t,p in((1.0,.6),(1.4,-.5),(2.7,-.6),(3.2,.4),(3.7,-.2),(4.05,.7)): A(q+t,pan(rec("plates",16.7,.7,.002,.3).mean(0),p),.32)
    # ---- on the turf: fire behind, players sprinting past the lens, one more piece comes down
    p_=61.4; A(p_,rec("panic",1.7,3.35,.03,.04,None,1.,1.3),.72); A(p_,rec("burn",24.5,3.35,.03,.04),.50); A(p_,rec("fire",5,3.35,.05,.04),.42); A(p_,rec("feet",22,3.35,.03,.04,(90,1500)),.62); A(p_+.35,rec("jet",3.0,1.1,.2,.08),.75)
    A(p_+1.36,rec("smash",1.95,1.9,.002,.4),1.25); A(p_+1.36,rec("blast_real",0,1.9,.002,.4),.90); A(p_+1.36,boom(2.,100,30,1.4),1.0); A(p_+1.8,rec("gravel",2.,1.4,.02,.1),.45); A(p_+1.4,rec("creak",7.2,2.,.1,.05),.45); A(p_+2.35,rec("feet",2.1,1.05,.03,.04),.55); A(p_+1.9,rec("riser",4.1,1.5,.1,.01),.60)
    for t,p in((.3,-.6),(.75,.5),(1.9,.7),(2.3,-.5),(2.7,.2),(3.0,-.7)): A(p_+t,pan(rec("plates",6.95,.6,.002,.3).mean(0),p),.42)
    x=B.x; i=int((TL["hook"][0]-.02)*SR); k=int(.05*SR); x[:,i-k:i]*=np.linspace(1,0,k); x[:,i:]=0      # hard cut to silence
    # ================= part 2, the real story. Same street as the ending, but on fire
    h=64.8; A(h+.35,ride(rec("rocket",20,2.7,.25,.06,(0,900)),[(0,.4),(2.6,1.2)]),.85); A(h+.35,rec("fire",10,2.7,.3,.06),.55); A(h+.3,rec("traffic_in",31,2.75,.2,.08),.34); A(h+.9,rec("creak",7.2,2.1,.2,.2,(0,1800)),.55); A(h+1.3,rec("gasp",0,1.2,.05,.4),.35)
    h=67.8; A(h-.1,rec("flyby",.9,1.9,.05,.6,(0,2600)),.75); A(h,rec("crowd",7,3.5,.15,.2,None,1.,1.4),.30); A(h+1.9,rec("dock",0,1.8,.004,.8,(0,1400)),.55); A(h+1.9,boom(1.8,70,34,.7),.55); A(h+2.2,rec("creak",0,1.3,.2,.4,(0,900)),.30)
    h=71.3; A(h,ride(nz(2.5,250,4200)[None].repeat(2,0),[(0,.9),(1.3,.5),(2.3,.03),(2.5,0)]),.50); [A(h+u,beep(1500-i*18,.03),.20) for i,u in enumerate(np.cumsum(.045+.012*np.arange(17)))]; A(h+2.2,boom(1.4,80,40,.7),.6)
    h=73.8; A(h-.05,ride(rec("fire",14,4.1,.1,.1),[(0,.9),(2.,1.4),(4.,1.)]),.95); A(h,rec("rocket",44,4.,.15,.15,(0,300)),.55); A(h+.2,rec("creak",7.2,2.4,.2,.4,(0,1600)),.55)
    for t,v,z in((.75,1.,8.9),(1.2,.7,4.1),(1.55,.95,7.2),(2.1,1.1,11.6)): A(h+t,rec("metal_blow",z,1.6,.004,.7),.85*v); A(h+t,boom(1.8,95,34,.8*v),.55); A(h+t+.05,rec("plates",7.,.8,.002,.4),.26)
    h=77.8; A(h,wind(4.5,1.),.75); A(h+.5,rec("creak",0,2.2,.4,.9,(0,1400)),.22); A(h+2.6,rec("gravel",2.,1.2,.2,.6,(500,8000)),.14)
    h=82.3; A(h,rec("birds",30,.82,.05,.02,(0,2400)),.16); A(h+.55,rec("flyby",1.4,.27,.05,.01),.55); A(h+.8,rec("smash",1.95,1.6,.002,.5),1.25); A(h+.8,boom(1.4,105,38,1.1),.85); A(h+.83,rec("plates",.03,.7,.002,.3),.75); A(h+.9,rec("gravel",0,2.0,.02,.7),.60); A(h+1.38,rec("plates",7.,.6,.002,.3),.38); A(h+1.75,rec("plates",13.,.6,.002,.3),.22)
    # ---- the real plan, Point Nemo, home
    f=TL["usdv"][0]; G=B.add; G(f,ride(rec("rocket",30,3.2,.4,.2,(0,300)),[(0,.5),(3.,.8)]),.42); G(f+.1,rec("creak",0,2.4,.4,.8,(0,700)),.25); [G(f+u,rec("steam",0,.35,.004,.2,(200,4000)),.34) for u in(.5,1.3,2.2)]; G(f-.1,rec("flyby",1.1,2.0,.1,.7,(0,2200)),.50)
    f=TL["deorbit"][0]; G(f+.42,ride(rec("rocket",12,2.05,.03,.12,(0,1600)),[(0,1.3),(.5,1.),(2.,.85)]),1.0); G(f+.42,boom(2.6,85,28,1.4),.95); G(f+.42,ride(nz(2.0,200,3000)[None].repeat(2,0),[(0,.9),(.6,.5),(2.,.3)]),.40); G(f+.6,rec("creak",7.2,2.2,.1,.4,(0,1400)),.45)
    # ---- the wall calendar: pages flying back to July 1979, then March 2024; the marker rings the day
    c=TL["rewind"][0]+.91; G(c-.12,rec("flyby",1.75,.5,.1,.1,(300,6000)),.22)
    for i in range(10): G(c+.22+1.18*(i/9)**.9+.05,pan(rec(("page1","page2")[i%2],*PG[i%2],.004,.08,None,1.+.05*(i%3)).mean(0),(-.3,.3)[i%2]),.36+.02*i)
    G(c+1.86,rec("page1",*PG[0],.004,.1,(0,1800)),.55); G(c+2.08,rec("marker",.05,.42,.01,.08),.75)
    c=TL["skylab"][0]+1.31; G(c-.08,rec("flyby",1.75,.5,.1,.1,(300,6000)),.24); G(c+.2,ride(rec("jet",2.6,.80,.1,.05),[(0,.2),(.75,1.)]),.45); G(c+.95,rec("blast_far",.06,1.5,.002,.6),.62); G(c+.95,boom(1.2,95,40,.8),.45); [G(c+1.05+.07*i,pan(rec("plates",7.0,.3,.002,.15).mean(0),(-.4,.3)[i%2]),.14) for i in range(5)]; G(c+1.50,rec("bat",1.05,.18,.001,.1,(0,3000)),.45)
    c=TL["roof"][0]+.02; [G(c+t,rec(n,*PG[j],.004,.08),.70) for t,n,j in((.05,"page1",0),(.24,"page2",1))]; G(c+.83,rec("marker",.05,.42,.01,.08),.80)
    f=TL["push"][0]; G(f-.05,ride(rec("rocket",12,3.4,.05,.10,(0,1500)),[(0,.8),(3.3,1.1)]),.95); G(f+1.1,ride(rec("fire",6,2.25,.5,.08),[(0,.3),(2.2,1.7)]),.95); G(f+1.2,ride(nz(2.15,400,5200)[None].repeat(2,0),[(0,.1),(2.1,.9)]),.30); G(f+.9,rec("creak",7.2,2.3,.1,.3,(0,1800)),.60); G(f+2.0,rec("screech",0,1.3,.2,.2,None,.7),.35)
    f=TL["sea"][0]; h=f+1.35; G(f-.15,rec("seawall",4,3.9,.15,.25),.42); G(f-.1,wind(3.8,1.),.45); G(f+.05,ride(rec("fire",6,1.35,.2,.03),[(0,.2),(1.3,1.)]),.45); G(h-1.45,rec("flyby",.95,1.5,.1,.05),.85); G(h,rec("water_blast",0,2.2,.002,.6),1.25); G(h,rec("blast_real",0,1.8,.002,.6),.55); G(h+.15,rec("water_blast",5.,2.,.01,.5),.80); G(h,boom(3.,80,25,1.3),.9)
    A(94.4,rec("seawall",0,7.4,.4,.8),.34); A(94.6,rec("traffic_in",0,4.5,.5,1.4,(0,2600)),.16); B.add(TL["night"][0]+6.5,rec("logo",0,2.8,.02,.8),.20)
    return x[:,:int(D*SR)]
def wread(p):
    with wave.open(p) as w: sr,ch=w.getframerate(),w.getnchannels(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    x=x.reshape(-1,ch).T; g=np.gcd(sr,SR); return resample_poly(x,SR//g,sr//g,axis=1).astype(np.float32) if sr!=SR else x
def wwrite(p,x):
    with wave.open(p,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).T.copy().tobytes())
def stem(name,fn):
    p=f"{ST}/{name}.wav"
    if not os.path.exists(p): x=fn(); wwrite(p,x/np.max(np.abs(x))*.92); print("stem",name,flush=True)
    x=wread(p); N=int(D*SR); return np.pad(x,((0,0),(0,max(0,N-x.shape[1]))))[:,:N]
def master(x,out,lufs=-15.5):
    """one fixed gain and a peak limiter: quiet scenes stay quiet"""
    import re; raw=ST+"/_pre.wav"; wwrite(raw,x/max(1.,np.abs(x).max())*.98); q=subprocess.run(["ffmpeg","-nostats","-i",raw,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr; I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",q)[-1])
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",raw,"-af",f"volume={lufs-I:.2f}dB,alimiter=limit=.82:attack=3:release=90:level=0","-ar",str(SR),out],check=True); os.remove(raw)
if __name__=="__main__":
    from score import suspense; N=int(D*SR); fx=stem("sfx",sfx); mu=stem("music",lambda:suspense(TL,D)); lv=lambda x:np.tanh(x*1.7)/np.tanh(1.7); fx=lv(fx)
    e=np.sqrt(np.maximum(0,lp((fx**2).mean(0),5))); dk=1/(1+(e/.20)**2*.9)      # the score steps back under the big hits
    master(fx*.9,R+"/audio/film_sfx.wav")
    from voice import voice; v,du=voice(TL,N); h=int(TL["hook"][0]*SR); up=np.where(np.arange(N)<h,1.,1.75).astype(np.float32)      # the true story is quiet: lift its bed
    master((fx*.80*(1-.36*du)+mu*dk*.95*(1-.34*du))*up+v*.74,R+"/audio/film_mix.wav"); print("MIXED: voice, effects, suspense score")
    m=wread(R+"/audio/film_mix.wav"); db=lambda x:round(float(20*np.log10(np.sqrt(np.mean(x**2))+1e-6)),1)
    for a,b,k in((16.6,19,"asteroid nears"),(20.05,20.4,"wing"),(20.47,21.4,"ASTEROID HIT"),(23,26,"break-up"),(27,29.7,"re-entry"),(32,34.5,"Mumbai"),(35.6,36.6,"sea hit"),(39,40,"Pune hit"),(41,43.4,"pile-up"),(46.9,48,"Delhi hit"),(48.6,51.1,"running"),(51.2,53.7,"dive"),(54,55.6,"match before ball"),(55.9,57,"cheer"),(58.8,60.5,"STADIUM HIT"),(61.4,64.7,"on the turf"),(64.8,65.1,"silence"),(65.2,69,"real plan"),(73.5,80,"home")): i,j=int(M(a)*SR),int(M(b)*SR); print(f"{k:18s} {db(m[:,i:j]):6} dB")
