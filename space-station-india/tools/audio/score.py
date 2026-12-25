"""Original suspense score, synthesised here and cut to the picture: every hit, breath and silence is placed from edit/src/timeline.json.
D minor. Pulse 144 bpm in the chase, a slow heartbeat in space, almost nothing in the true story."""
import os
from dsp import *
from film_audio import rec,fade,nz,boom,braam,ride,R
r=np.random.default_rng(77); C={}
def saws(m,d,k=5,sp=11):
    t=t_(d); f=midi(m); o=np.zeros((2,len(t)),np.float32)
    for i in range(k): o+=pan((2*((f*2**(r.uniform(-sp,sp)/1200)*t+r.random())%1)-1).astype(np.float32),r.uniform(-.7,.7))
    return o/k**.5
def spic(m,b,d=.17):
    """short bowed low-string note, brighter as it is dug into"""
    key=(m,round(b,1),d)
    if key not in C:
        t=t_(d); x=saws(m,d,6,9)+.55*saws(m-12,d,4,7); e=np.minimum(1,t/.006)*np.exp(-t*(15-4*b)); y=lp(x,260+2600*b**1.5,2)*e; y+=bp(noise(d),1800,5200)*np.exp(-t*70)*.10*b; C[key]=(y*np.minimum(1,(d-t)/.02)*.5).astype(np.float32)
    return C[key]
def bow(ms,d,fc0,fc1,a=1.,rel=.6,trem=0.):
    """held strings: filter opens over the note; optional nervous tremolo"""
    t=t_(d); x=sum(saws(m,d,5,8) for m in ms)/len(ms)**.5; w=t/d; y=lp(x,fc0,2)*(1-w)+lp(x,fc1,2)*w; e=np.minimum(1,t/a)*np.minimum(1,(d-t)/rel)
    if trem: e=e*(1-trem*.5*(1+np.sin(2*np.pi*12.5*t+.6*np.sin(2*np.pi*.7*t))))
    return (y*e*.30).astype(np.float32)
def shep(d):
    """endless rise: octave-spaced glides that fade in below and out above"""
    t=t_(d); o=0
    for k in range(6): p=(k+1.15*t/d)%6; f=55*2**p; o=o+np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-((p-3)/1.25)**2)
    return (o*(t/d)**1.6*.22).astype(np.float32)
def sweep(d): t=np.linspace(0,1,int(d*SR)); return (nz(d,400,7000)*t**3*.5).astype(np.float32)
def beat(v=1.): x=boom(.9,66,40,1.)[:int(.9*SR)]*v; return fade(x,.002,.2)
def suspense(T,D,W=lambda t:t):
    """W: film time -> cut time, for a shorter cut (the notes keep their tempo, the hits move with the picture)"""
    B=Bus(D); dry=Bus(D); A=B.add; H=dry.add; s=lambda k,d=0.:W(T[k][0]+d); N_=n; tk=rec("taiko",0,1.,.001,.4); tk1=rec("taiko1",0,.65,.001,.25)
    def pulse(t0,t1,v0,v1,bpm=144,tr=0,drums=1.):
        st=60/bpm/4; ch=(("D2","D2","F2","D2","A2","D2","G#2","A2"),("Bb1","Bb1","D2","Bb1","F2","Bb1","E2","F2"),("G1","G1","Bb1","G1","D2","G1","C#2","D2"),("A1","A1","C#2","A1","E2","A1","G2","E2")); k=0; t=t0
        while t<t1-.03:
            w=v0+(v1-v0)*(t-t0)/(t1-t0); c=ch[(k//32)%4]; m=N_(c[k%8])+12+tr; ac=1. if k%8==0 else .82 if k%4==0 else .62 if k%2==0 else .48; A(t,spic(m,min(1,w*ac+.12)),.85*ac*(.5+.5*w))
            if w>.55 and k%2==0: A(t,spic(m+12,min(1,w*ac)),.40*ac*w)
            if drums and k%16 in(0,6,12): H(t,(tk if k%16==0 else tk1),(.62 if k%16==0 else .36)*w*drums); H(t,beat(.7),.55*w*drums) if k%16==0 else None
            t+=st; k+=1
    def hit(t,v=1.,m="D2",d=2.4): A(t,np.vstack([braam(m,d,v)]*2),.80); A(t,np.vstack([braam(N(m,1),d,v*.5)]*2),.30); H(t,tk,.9*v); H(t,boom(2.4,74,28,1.),.55*v)
    N=lambda m,k:{"D2":"Eb2","Bb1":"B1","A1":"Bb1","G1":"Ab1"}[m]
    # I. docking: a heartbeat, a drone that never settles, one high note going sharp
    a=s("asteroid")
    if a>1: A(0,bow([26,38,45],a+.2,130,700,.4,.4),1.0); A(.4,bow([81,82,87],a-.3,700,2600,1.6,.3,.6),.20); x=sweep(2.5); A(.1,np.vstack([x,x]),.40); H(2.62,tk,.8)
    for i in range(9 if a>1 else 0): t=.05+i*.55; (H(t,beat(.8),.50+.03*i),H(t+.2,beat(.55),.36+.02*i)) if t<a-.1 else 0
    # II. the rock: pulse creeps in, the rise, then nothing for a quarter second
    h=s("strike",1.26); pulse(a,h-.30,.10,.75,144,0,.7); x=shep(h-.28-a); A(a,np.vstack([x,x]),.85); x=sweep(2.2); A(h-2.5,np.vstack([x,x]),.50); hit(h,1.3,"D2",3.2); hit(h+2.5,.8,"Bb1",2.2)
    # III. the chase
    pulse(s("breakup"),s("fanout"),.55,.85); hit(s("reentry"),.7,"Bb1",2.); A(s("reentry"),bow([50,53,57,62],s('reentry',3.)-s('reentry'),500,2200,.6,.3,.35),.55); A(s("fanout"),bow([43,50,55,58],s("fall")-s("fanout"),700,1800,.3,.2,.3),.60); pulse(s("fanout"),s("fall"),.40,.70,144,0,.5)
    pulse(s("fall"),s("ride"),.70,.82); A(s("fall"),bow([62,65,69],s('fall',2.42)-s('fall'),600,3200,.1,.05,.4),.55); hit(s("marine"),.65,"Bb1",1.8); hit(s("sealink",1.),.9,"G1",2.2); hit(s("pune",1.25),.8,"A1",1.6)
    pulse(s("ride"),s("zeromile"),.92,1.,144,2,1.25); x=sweep(1.2); A(s("ride")-1.2,np.vstack([x,x]),.45); hit(s("ride"),.8,"D2",1.6); [H(s("ride",u),tk,.75) for u in(.62,1.18,1.80,2.35)]; hit(s("crash",.62),.8,"Bb1",1.6); hit(s("dash",1.32),1.1,"D2",2.2)
    A(s("ride"),bow([64,67,71],s('ride',2.8)-s('ride'),900,3600,.05,.05,.45),.48); A(s("crash"),bow([65,68,71],s("zeromile")-s("crash"),900,3800,.3,.3,.45),.48)
    pulse(s("zeromile"),s("plumes"),.70,.95); A(s("zeromile"),bow([58,62,65],s("flee")-s("zeromile"),700,2600,.4,.2,.35),.45); hit(s("delhi",1.55),1.,"Bb1",2.4); hit(s("flee",.97),.8,"G1",1.6); A(s("flee"),bow([57,61,64,70],s('flee',2.6)-s('flee'),900,3600,.2,.05,.45),.50)
    # IV. the dive: only the rise. The match: a heartbeat under the crowd, then the sky opens
    d_=s("match")-s("plumes"); x=shep(d_+.9); A(s("plumes"),np.vstack([x,x]),1.05); A(s("plumes"),bow([38,45],d_,120,900,.4,.3),.8); m=s("match")
    for u in(1.0,1.75,2.35,2.8): u=s("match",u)-m; H(m+u,beat(.9),.55); H(m+u+.2,beat(.6),.42)
    A(s("match",.9),bow([81,82,88],s("match",3.5)-s("match",.9),700,3000,1.2,.15,.6),.24); q=s("stadium"); q1=s("stadium",1.78); pulse(q,q1-.33,.45,1.,144,0,1.); x=sweep(1.5); A(q1-1.68,np.vstack([x,x]),.60); hit(q1,1.35,"D2",3.2); hit(s("turf",.5),1.0,"D2",1.6)
    pulse(s("pitch"),s("hook")-.02,.90,1.,144,2,1.3); A(s("pitch"),bow([64,67,70,76],s("hook")-s("pitch")-.02,900,4200,.2,.01,.45),.55); hit(s("pitch",1.36),.8,"Bb1",1.6); hit(s("run",1.),.9,"A1",1.0)
    k=int((s("hook")-.02)*SR)
    for Q in(B,dry): g=int(.03*SR); Q.x[:,k-g:k]*=np.linspace(1,0,g); Q.x[:,k:]=0
    # V. the true story: a low held fear, a clock, long gaps
    hk=s("hook"); A(hk+.3,bow([26,38,45],s("rewind")-hk,130,420,1.4,.5),.95); hit(hk+.35,.55,"D2",2.6); A(hk+.6,bow([74,75],5.4,500,1500,2.,.8,.5),.16); [H(hk+.9+i*1.0,beat(.7),.42) for i in range(6)]
    w=s("rewind"); x=sweep(2.3)[::-1].copy(); A(w,np.vstack([x,x]),.35); x=shep(2.4)[::-1].copy(); A(w,np.vstack([x,x]),.55)
    y=s("skylab"); pulse(y,s("outback")-.1,.35,.62,120,0,.7); hit(y,.7,"Bb1",2.4); hit(s("skylab",2.1),.65,"G1",2.)
    o=s("outback"); A(o,bow([31,43],s("roof")-o,110,300,.8,.8),.85)
    for i,q_ in enumerate(("D4","A3","Bb3","F3","E3")): A(o+.5+i*.82,reverb(additive(midi(N_(q_)),2.2,[(1,1,1.6),(2.01,.4,2.6),(3.02,.18,4.)])*np.minimum(1,t_(2.2)/.004)*.25,3.,.5,3000),.42)
    f=s("roof",2.55); [H(f+u,tk1,.10) for u in(.12,.35,.58)]; hit(s("roof",3.35),.75,"A1",2.4)
    z=s("usdv"); y0=s("push",1.2); A(z,bow([26,38,45,50],y0-z+.4,140,800,1.2,.8),.95); A(z+.8,bow([57,62,65],y0-z-.4,400,1700,1.4,.8),.40); [H(z+.3+i*.95,beat(.65),.36) for i in range(4)]; hit(s("deorbit",.42),.8,"D2",2.6)
    x0=s("sea"); A(y0,bow([22,34,46,50],s("night")-y0+.6,160,700,.6,1.),.95); hit(s("sea",1.35),.85,"Bb1",2.6); A(x0+.4,bow([58,62,69],3.2,500,1700,.9,1.),.38)
    e=s("night"); A(e,bow([26,38,50],D-e,150,520,1.2,2.4),.85); A(e+1.4,bow([57,65,69],D-e-1.6,400,1500,1.6,2.2),.36); [H(e+.6+i*1.4,beat(.6),.30) for i in range(3)]; hit(s("night",6.55),.20,"D2",2.6)
    n_=int(D*SR); y=reverb(B.x[:,:n_],2.6,.30,4200)[:,:n_]+dry.x[:,:n_]; y=hp(y-.62*lp(y,85,1),42)      # weight stays, mud goes: it has to work on a phone
    g=[(0,.50),(s("asteroid"),.62),(s("strike"),1.4),(h,1.),(s("plumes")-.1,1.),(s("plumes")+.1,1.5),(m-.05,1.8),(m+.05,.62),(q,.85),(s("stadium",1.5),1.),(s("hook"),.9),(o,.8),(D,.8)]
    return y*np.interp(np.arange(n_)/SR,[a_ for a_,_ in g],[b_ for _,b_ in g]).astype(np.float32)
