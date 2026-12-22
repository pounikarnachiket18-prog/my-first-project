"""Original score + sound design + narration for the film. Everything is synthesised here; nothing comes from the reference reel.
usage: film_audio.py [vo_timeline.json] [vo_dir]  -> audio/mix.wav, audio/mix_no_voice.wav, audio/stems/*.wav"""
import json,os,sys,wave,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.signal import resample_poly
from dsp import *
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D=79.0; ST=R+"/audio/stems"; os.makedirs(ST,exist_ok=True); r=RNG
VO0=dict(N01=.4,N02=6.1,N03=12.0,N04=14.9,N05=20.0,N06=23.55,N07=29.3,N08=32.5,N09=39.75,N10=47.5,N11=50.75,N12=54.4,N13=58.0,N14=61.35,N15=69.95,N16=75.85)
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
        f=midi(n(m))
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
    # II. pursuit, 20-47: ticking pulse, driving organ ostinato
    bt=.4375; ch=[("D3","F3","A3"),("Bb2","D3","F3"),("G2","Bb2","D3"),("A2","C#3","E3")]; ba=["D2","Bb1","G1","A1"]; ost=[0,2,1,2,0,2,1,2]; t0=20.85; i=0
    while t0<46.9:
        c=ch[(i//8)%4]; k=(t0-20.85)/26; nt=c[ost[i%8]]; T(t0,organ(n(nt)+12*(1+(i%8 in(3,7))),bt*.75,.45+.4*k,.012,.18),.30+.42*k)
        if i%8==0:
            T(t0,organ(ba[(i//8)%4],bt*8,.6,.05,.4),.8); T(t0,pad(c,bt*8,600+1500*k,.4,.8),.8+.5*k); dry.add(t0,boom(1.6,70,38,.35+.3*k)[:SR],.9)
        if i%8==4: dry.add(t0,boom(1.2,64,40,.22+.25*k),.8)
        tk=hp(noise(.03),3500)*np.exp(-t_(.03)*160); dry.add(t0,pan(tk,.35 if i%2 else -.35),.10+.07*k); t0+=bt; i+=1
    # III. aftermath cities, 47-57.8: held, falling, thinning
    for t1,c,b in((47.,("D3","A3","F4"),"D2"),(50.4,("Bb2","F3","D4"),"Bb1"),(54.,("G2","D3","Bb3","D4"),"G1")): T(t1,pad(c,3.6,1100,.5,1.),1.3); [T(t1,organ(q,3.5,.55),.42) for q in c]; T(t1,organ(b,3.5,.5),.7)
    for i in range(24): dry.add(47+i*bt,pan(hp(noise(.03),3500)*np.exp(-t_(.03)*160),.35 if i%2 else -.35),.12)
    # IV. silence over India, then the truth, 57.8-70
    for t1,q in((58.6,"D5"),(59.9,"A4"),(61.2,"F4")): T(t1,piano(q,5,.6),.6)
    for t1,c,b in((61.4,("F3","C4","A4"),"F2"),(64.2,("C3","G3","E4"),"C2"),(67.,("Bb2","F3","D4"),"Bb1")): T(t1,pad(c,2.8,850,1.,2.),1.1); [T(t1,organ(q,2.8,.25,.8),.26) for q in c]; T(t1,organ(b,2.8,.2,.8),.45)
    for i,q in enumerate(["C5","A4","F4","A4","G4","E4","C4","E4","F4","D4","Bb3","D4"]): T(61.6+i*.7,piano(q,3,.42),.5)
    # V. home, 69.8-79: resolves to F major
    for t1,c,b,d in((69.8,("F3","A3","C4","F4"),"F2",2.9),(72.7,("Bb2","F3","D4","G4"),"Bb1",2.9),(75.6,("F3","C4","A4","C5"),"F2",3.4)): T(t1,pad(c,d,1000,.8,1.5),1.1); [T(t1,organ(q,d,.35,.5),.34) for q in c]; T(t1,organ(b,d,.3,.5),.6)
    for i,q in enumerate(["F4","A4","C5","F5","D5","C5","A4","C5"]): T(70.2+i*.72,piano(q,4,.5),.55)
    T(76.6,piano("F5",3,.6),.6); T(76.6,boom(2.4,60,36,.4),.5)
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
def sfx():
    B=Bus(D); A=B.add
    # orbit: heard from inside, structure-borne hum
    hum=lambda d,v=1.: fade(lp(noise(d,"brown"),160)*2.2+.05*np.sin(2*np.pi*119*t_(d))+.03*np.sin(2*np.pi*238*t_(d)),.6,.6)*v
    A(0,hum(20.),.30)
    for t in(5.3,6.0,6.9,7.7): A(t,fade(lp(nz(.22,120,2600),1800),.01,.12),.22)      # thruster pulses
    for t in(8.6,9.3,9.9,10.35,10.7): A(t,beep(1320,.06),.16)
    A(10.92,reverb(boom(1.6,95,46,.8)+metal(1.6,140,.8,3.)[:int(1.6*SR)],1.4,.25,1500),.75)   # soft capture
    for k in range(8): A(11.15+k*.055,lp(metal(.25,330,.5,16),2400),.35)                      # hooks
    A(13.2,riser(1.5,.4),.3); A(19.2,riser(1.65,1.),.45)
    # strike
    for t in np.arange(20.0,23.3,.526): A(t,beep(740,.2),.32); A(t+.22,beep(560,.2),.26)
    A(20.85,reverb(boom(3.,90,30,1.1)+metal(3.,95,1.2,1.4)+hp(noise(3.),1500)*np.exp(-t_(3.)*20)*.5,2.6,.3,2600),1.0)
    for _ in range(46): A(21+r.exponential(.8),pan(lp(metal(.5,r.uniform(260,900),.4,9),4200),r.uniform(-.8,.8)),r.uniform(.05,.3))
    A(21.3,groan(2.3,82,50),.9); A(20.9,hum(2.6),.8)
    # break-up: joints let go
    for t,v in((.10,.8),(.35,.5),(.45,.8),(.70,.7),(1.0,.9),(1.2,.7),(1.45,.9)): A(23.4+t,reverb(boom(2.2,100,34,.8*v)+metal(2.2,r.uniform(70,130),1.1*v,1.8),2.4,.3,2200),.62)
    A(23.4,groan(1.6,60,40),.9); A(24.6,groan(1.8,95,44),.8); A(24.45,fade(hp(nz(1.4,800,7000),900)*np.exp(-t_(1.4)*2),.01,.3),.30)
    # re-entry
    d=2.95; t=t_(d); pl=(lp(noise(d,"brown"),500)*5+nz(d,300,3500)*.9)*(1+.4*lp(r.standard_normal(len(t)),18)*16)*np.linspace(.45,1,len(t)); A(26.35,fade(np.tanh(pl)*.8,.25,.12),.85); A(26.5,groan(2.4,120,60),.5)
    A(29.15,reverb(roar(2.9,.35,1.),3.,.4,2200),.7); [A(29.35+i*.22,roar(1.5,.4,.6),.45) for i in range(5)]
    # Mumbai
    A(32.0,traffic(2.62,1.2),.62); A(32.2,roar(2.6,.72),.85); A(34.6,waves(3.2),.6); A(34.6,traffic(3.2,.3),.22); A(34.5,roar(1.2,.8),.8); A(35.62,impact(5.,1.,True),.95)
    # Ahmedabad
    A(37.8,wind(1.6),.6); A(37.8,waves(1.6),.25); A(37.8,roar(1.7,.6),.75); A(39.4,crowd(2.62,1.,.97),.95); A(40.37,reverb(bat(),1.2,.25,5000),.95); A(40.7,roar(1.6,.75),.6)
    A(42.0,crowd(2.6,.5),.5); A(42.0,wind(5.),.4); A(41.95,roar(2.45,.80),1.05); A(44.10,impact(7.,1.25),1.15); A(44.12,braam("D2",3.),.8); A(44.7,fade(nz(2.4,200,3800)*swell(2.4,.8),.2,.25),.55)
    # Pune
    A(47.0,traffic(3.42,1.),.62); A(47.0,roar(1.95,.86),.85); A(48.80,impact(3.6,.85),.85)
    for _ in range(40): A(48.95+r.exponential(.45),pan(bp(noise(.06),2500,9000)*np.exp(-t_(.06)*60),r.uniform(-.7,.7)),r.uniform(.05,.25))
    # Nagpur
    A(50.4,traffic(2.2,.6),.34); A(50.4,roar(2.3,.55),.9); A(52.6,wind(1.4),.45); A(52.75,lp(impact(3.,.6),420),.8)
    # New Delhi
    A(54.0,traffic(1.6,.4),.26); A(54.0,wind(3.8),.4); A(53.95,roar(1.6,.88),.9); A(55.5,impact(4.5,1.15),1.0)
    # aftermath: almost nothing
    A(57.8,hum(3.4),.12); A(61.2,hum(4.4),.24); A(61.7,fade(lp(noise(3.8,"brown"),420)*3.2+nz(3.8,200,1300)*.2,.35,.5),.42)
    A(65.8,reverb(roar(3.6,.5,.45),4.,.5,1500),.45)
    A(69.8,traffic(9.1,.45),.24); A(69.8,waves(9.1),.42); A(75.7,riser(.9,.35),.2)
    x=B.x[:,:int(D*SR)]; g=np.ones(x.shape[1],np.float32); i=int(57.72*SR); k=int(.10*SR); g[i-k:i]=np.linspace(1,.0,k); g[i:i+int(.12*SR)]=np.linspace(0,1,int(.12*SR))
    # hard cut to silence after Delhi: tails recorded before the cut stop with the picture
    B2=Bus(D); return x*g
def wread(p):
    with wave.open(p) as w: sr,ch=w.getframerate(),w.getnchannels(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    x=x.reshape(-1,ch).T; g=np.gcd(sr,SR); return resample_poly(x,SR//g,sr//g,axis=1).astype(np.float32) if sr!=SR else x
def wwrite(p,x):
    with wave.open(p,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).T.copy().tobytes())
def stem(name,fn):
    p=f"{ST}/{name}.wav"
    if not os.path.exists(p): x=fn(); wwrite(p,x/np.max(np.abs(x))*.92); print("stem",name,flush=True)
    x=wread(p); N=int(D*SR); return np.pad(x,((0,0),(0,max(0,N-x.shape[1]))))[:,:N]
def master(x,out):
    raw=ST+"/_pre.wav"; wwrite(raw,np.tanh(x*1.1)/np.tanh(1.1)*.85); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",raw,"-af","loudnorm=I=-15:TP=-1.5:LRA=13","-ar",str(SR),out],check=True); os.remove(raw)
if __name__=="__main__":
    dur=json.load(open(R+"/audio/vo_temp/durations.json")); sys.path.insert(0,R+"/tools"); from script_hi import SCRIPT
    tp=R+"/production/vo_timeline.json"; json.dump(dict(total=D,lines=[dict(id=i,start=VO0[i],dur=dur[i],text=h) for i,h,_ in SCRIPT]),open(tp,"w"),ensure_ascii=False,indent=1)
    tl=json.load(open(sys.argv[1] if len(sys.argv)>1 else tp)); vd=sys.argv[2] if len(sys.argv)>2 else R+"/audio/vo_temp"; N=int(D*SR); mus=stem("music",score); fx=stem("sfx",sfx); vo=np.zeros((2,N),np.float32)
    for a,b in zip(tl["lines"],tl["lines"][1:]+[dict(id="END",start=D)]):
        if a["start"]+a["dur"]>b["start"]: print("OVERLAP",a["id"],round(a["start"]+a["dur"]-b["start"],2))
    for l in tl["lines"]: x=wread(f"{vd}/{l['id']}.wav").mean(0); x=hp(x,75); x=x/np.max(np.abs(x))*.8; i=int(l["start"]*SR); j=min(N,i+len(x)); vo[:,i:j]+=x[:j-i]
    wwrite(ST+"/vo.wav",vo); act=(np.abs(vo[0])>.015).astype(np.float32); k=int(.30*SR); cs=np.concatenate([[0],np.cumsum(act)]); q=np.arange(N); env=np.clip((cs[np.minimum(q+k//2,N)]-cs[np.maximum(q-k//2,0)])/k*1.6,0,1); env=lp(env,8,1)
    F=np.tanh(fx*2.4)/np.tanh(2.4); master(vo+mus*.62*(1-.58*env)+F*.70*(1-.70*env),R+"/audio/mix.wav"); master(mus*.62+F*.70,R+"/audio/mix_no_voice.wav"); print("MIXED")
