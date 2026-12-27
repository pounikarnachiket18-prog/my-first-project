"""Soundtrack of the v2 film, 59.67 s, 48 kHz: effects and an original score, everything synthesised. sound.py out_dir -> fx.wav music.wav mix.wav"""
import numpy as np,sys,os
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=1790/30;N=int(D*SR);r=np.random.default_rng(2);out=sys.argv[1]
C=dict(zip(range(1,16),np.cumsum([0,150,105,120,90,135,105,90,150,90,105,120,135,165,230])/30))          # shot start times
T=np.arange(N)/SR
def flt(x,a=None,b=None,o=2):
    if a and b:s=butter(o,[a,b],'band',fs=SR,output='sos')
    elif a:s=butter(o,a,'high',fs=SR,output='sos')
    else:s=butter(o,b,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
nrm=lambda x:x/(np.sqrt((x**2).mean())+1e-9)
noise=lambda n:r.normal(0,1,(n,2))
FX=np.zeros((N,2));MU=np.zeros((N,2))
def env(*kp):t,v=zip(*kp);return np.interp(T,t,v,left=0,right=0)
def bed(lo,hi,*kp,mod=None):
    """a filtered-noise layer that only exists between its key points"""
    a=max(0,int(kp[0][0]*SR));b=min(N,int(kp[-1][0]*SR));x=nrm(flt(noise(b-a),lo,hi));e=env(*kp)[a:b]
    if mod:f,d=mod;e=e*(1+d*np.sin(2*np.pi*f*T[a:b]+1)+d*.6*np.sin(2*np.pi*f*2.63*T[a:b]))
    FX[a:b]+=x*e[:,None]
def put(B,x,t,g=1.,pan=0.):
    i=int(t*SR);j=max(0,-i);i=max(0,i);x=x[j:j+max(0,N-i)];p=(pan+1)*np.pi/4;B[i:i+len(x)]+=x[:,None]*g*np.array([np.cos(p),np.sin(p)])*1.414 if x.ndim==1 else x*g
def thud(f,d,bend=.8):t=np.arange(int(d*4*SR))/SR;return np.sin(2*np.pi*f*(t+bend*d*(1-np.exp(-t/d*3))/3))*np.exp(-t/d*1.6)*np.clip(t/.003,0,1)
def crack(d,lo,hi):n=int(d*6*SR);t=np.arange(n)/SR;return flt(r.normal(0,1,n),lo,hi)*np.exp(-t/d)*1.6
def boom(f=38,d=1.4):x=thud(f,d,.9);y=flt(r.normal(0,1,len(x)),None,160)*np.exp(-np.arange(len(x))/SR/d*2)*3;return np.tanh((x+y*.7)*1.5)*.7
def thunder(d=3.2,near=1.):
    n=int(d*SR);t=np.arange(n)/SR;x=flt(r.normal(0,1,n),None,130)*5;e=np.zeros(n)
    for _ in range(9):a=r.random()*d*.6;e+=np.where(t>a,np.exp(-(t-a)/(.25+r.random()*.6)),0)*(1-a/d)*r.uniform(.4,1)
    y=x*e*.45
    if near:y[:int(.5*SR)]+=(flt(r.normal(0,1,int(.5*SR)),500,6000)*np.exp(-np.arange(int(.5*SR))/SR/.07))*1.1*near
    return y*np.clip((d-t)/.6,0,1)
def whoosh(d,lo,hi,peak=.7):
    n=int(d*SR);t=np.linspace(0,1,n);x=nrm(flt(r.normal(0,1,n),lo,hi));e=np.where(t<peak,(t/peak)**2.4,((1-t)/(1-peak))**1.5);return x*e
def drip(f):t=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(f*t+f*1.9*t*t))*np.exp(-t/.042)*np.clip(t/.002,0,1)
def groan(d,a,b):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(a*t+(b-a)*t*t/2/d)+2.6*np.sin(2*np.pi*4.1*t)+1.4*np.sin(2*np.pi*11*t))*np.sin(np.pi*t/d)**1.5
c=C
# 1 wind over the ridges, fast air; dive
bed(180,900,(0,.03),(.4,.11),(2.2,.14),(4.0,.20),(5.2,.06),(5.8,0),mod=(.7,.25));bed(1200,5200,(0,.01),(1.5,.028),(4.3,.06),(5.3,0),mod=(1.3,.3));put(FX,whoosh(2.2,250,2600,.75),3.4,.22)
# 2 valley: river, birds gone quiet, then the front
bed(500,3500,(4.7,0),(5.4,.045),(7.,.06),(8.5,.05),(8.8,0));bed(None,120,(5.6,0),(6.8,.12),(8.1,.36),(8.55,.42),(8.8,0));bed(150,1400,(6.2,0),(7.4,.09),(8.5,.27),(8.75,0),mod=(1.9,.2))
for k in range(26):x=6.8+1.7*r.random()**.6;put(FX,thud(r.uniform(50,170),.24,1.1),x,.10+.12*(x-6.8)*r.random(),r.uniform(-.8,.8))
# 3 monsoon: high wind, thunder on the three flashes, rain coming in
bed(140,700,(8.4,0),(8.9,.10),(12.3,.17),(12.8,0),mod=(.5,.3));bed(1500,9000,(10.4,0),(11.7,.05),(12.5,.10),(13.2,.03),(15.2,.012),(15.6,0))
for f,g,p in((66,.42,-.3),(84,.5,.35),(101,.8,0)):put(FX,thunder(3.4,.7 if f<100 else 1.2),c[3]+f/30+.05,g,p)
# 4 one raindrop: the storm goes far away, a glassy shimmer, then the plunge through it
bed(None,300,(12.4,0),(12.8,.06),(15.,.05),(15.6,0));put(FX,whoosh(1.5,900,6500,.85),14.1,.10)
for k in range(9):put(FX,drip(r.uniform(700,1700)),12.8+k*.29+r.random()*.1,.05,r.uniform(-.8,.8))
put(FX,thud(210,.12,.4),15.45,.35);put(FX,drip(430),15.47,.35)
# 5 the map: rising relief (low stone rumble) and rivulets swelling into a river
bed(None,140,(15.5,0),(16.4,.16),(17.6,.10),(18.4,.05),(20.,0));bed(700,4200,(16.8,0),(18,.03),(19.6,.10),(20.1,.03),(20.4,0),mod=(2.1,.2))
for k in range(18):put(FX,thud(1300+90*k,.03,.2),16.9+k*.135,.022,(-1)**k*.5)
# 6 glacier: cold wind, a long deep ice groan, dive
bed(300,1600,(19.8,0),(20.4,.10),(22.4,.12),(23.6,.05),(24.,0),mod=(.8,.35))
for a,g,f in((20.8,.16,66),(22.1,.24,54)):put(FX,groan(1.4,f,f*.75),a,g,r.uniform(-.4,.4))
put(FX,crack(.10,250,4200),22.9,.5,.2);put(FX,whoosh(1.3,300,3200,.9),22.4,.22)
# 7 inside the ice: hollow running water, drips
bed(420,2600,(23.4,0),(23.8,.07),(25.6,.11),(26.6,.05),(26.9,0),mod=(2.3,.4));bed(None,170,(23.4,0),(24,.07),(26.7,.10),(27,0))
for k in range(26):put(FX,drip(r.uniform(520,1500)),23.6+r.random()*2.8,.04+.10*r.random(),r.uniform(-.9,.9))
# 8 lake: silence, rockfall, splash, wave, breach (sim times)
bed(200,900,(26.4,0),(26.8,.05),(28,.05),(31.4,.02),(31.6,0));put(FX,crack(.16,120,3500),27.0,.8,-.4);bed(None,220,(26.9,0),(27.6,.20),(28.6,.34),(30,.32),(31.45,.34),(31.6,0));put(FX,boom(34,1.6),28.35,.75,-.2)
bed(500,7000,(28.2,0),(28.5,.20),(29.2,.12),(30.0,.15),(31.4,.17),(31.6,0));bed(180,1300,(28.6,0),(29.6,.20),(31.4,.26),(31.6,0),mod=(1.6,.2))
for k in range(60):x=27.1+4.2*r.random();put(FX,thud(r.uniform(50,220),.25,1.),x,.04+.13*r.random(),r.uniform(-.9,.9))
# 9 macro soil: rain drumming, roots tearing, a drop into the dark
bed(900,8000,(31.4,0),(31.6,.085),(33.6,.085),(34.3,.015),(34.5,0));bed(None,90,(31.9,0),(33,.14),(34.4,.24),(34.6,.02),(34.9,0))
for k in range(130):put(FX,thud(r.uniform(300,900),.02,.4),31.5+2.6*r.random(),.02+.05*r.random(),r.uniform(-.9,.9))
for k in range(34):x=32+2.2*r.random()**.7;put(FX,crack(.02+.05*r.random(),200,2600),x,.05+.22*(x-32)/2.2*r.random(),r.uniform(-.7,.7))
put(FX,whoosh(.9,60,900,.9),33.6,.35)
# 10 underground: muffled, seeping, pressure, then it slips
bed(None,260,(34.4,0),(34.8,.05),(36.6,.10),(37.9,.28),(38.05,0));bed(600,1800,(34.6,0),(35.4,.025),(36.8,.04),(38,.03),(38.1,0),mod=(3.1,.5))
for k in range(30):put(FX,drip(r.uniform(260,700)),34.7+2.5*r.random(),.05*r.random()+.02,r.uniform(-.8,.8))
put(FX,groan(1.5,48,34),36.5,.45);put(FX,crack(.12,80,1800),36.95,.55)
# 11 the slope goes
bed(None,140,(37.9,0),(38.2,.12),(39.2,.40),(41,.44),(42,.36),(42.4,0));bed(140,1100,(38.2,0),(39.4,.22),(41.4,.30),(42.1,.18),(42.3,0),mod=(1.3,.25));put(FX,boom(30,2.),38.45,.8)
for k in range(110):x=38.5+3.4*r.random()**.8;put(FX,thud(r.uniform(38,160),.3,1.1),x,.06+.16*r.random(),r.uniform(-.9,.9))
for k in range(26):put(FX,crack(.03+.05*r.random(),250,4000),38.7+3.*r.random(),.08+.20*r.random(),r.uniform(-.9,.9))
# 12 river of mud, above it
bed(None,150,(41.9,0),(42.4,.26),(46.4,.42),(46.7,.1),(46.9,0),mod=(1.7,.2));bed(170,1500,(41.9,0),(42.4,.14),(46.3,.30),(46.6,0),mod=(2.4,.18));bed(2200,8000,(42,0),(43,.03),(46.4,.08),(46.6,0))
for k in range(90):x=42.1+4.4*r.random();put(FX,thud(r.uniform(50,180),.26,1.1),x,.05+.05*(x-42)*r.random(),r.uniform(-.9,.9))
for x in(43.0,44.1,45.2,45.9):put(FX,crack(.06,300,4200),x,.35,r.uniform(-.6,.6))
# 13 village; roar arrives, bridge snaps, houses and road go
hit=c[13]+82/30;bed(500,3200,(46.4,0),(46.7,.05),(48.4,.05),(49,0));bed(None,170,(46.4,0),(46.8,.12),(48.6,.32),(49.4,.50),(51.6,.40),(52.2,0));bed(160,1700,(46.5,0),(47.2,.07),(49.2,.33),(51.6,.28),(52.1,0),mod=(1.9,.2))
for x in(hit,hit+.07):put(FX,crack(.05,600,6000),x,.9,.3)
for k,f in enumerate((640,415,980)):
    t=np.arange(int(1.4*SR))/SR;put(FX,sum(np.sin(2*np.pi*f*m*t*(1+.02*np.exp(-t*9)))*np.exp(-t*(3+m)) for m in(1,2.76,5.4))*.5,hit+k*.05,.16,(-.6,.1,.7)[k])
put(FX,boom(32,1.8),hit+.05,.8)
for k in range(60):x=hit-1+3.*r.random();put(FX,crack(.03+.09*r.random(),150,2800),x,.10+.22*r.random(),r.uniform(-.9,.9))
for k in range(70):x=47+4.8*r.random();put(FX,thud(r.uniform(42,170),.3,1.1),x,.05+.12*r.random(),r.uniform(-.9,.9))
# 14 up into silence: air, then only a faint wind and the river far below
bed(200,1400,(51.7,0),(52.2,.17),(54.2,.09),(57,.02),(59.4,0),mod=(.5,.3));put(FX,whoosh(2.6,180,2400,.35),51.7,.24);bed(None,110,(51.8,0),(52.4,.14),(56,.06),(59.5,0))
# ---- score: D minor, low strings, pulse, hits, one theme that returns as major light at the end
def saws(f,n,vs=7,det=.0045,bright=900,seed=0):
    q=np.random.default_rng(seed);t=np.arange(n)/SR;o=np.zeros((n,2))
    for v in range(vs):
        ff=f*(1+det*q.normal());ph=(ff*t+.003*f/110*np.sin(2*np.pi*q.uniform(.12,.4)*t+q.random()*6)+q.random())%1;p=q.uniform(-.8,.8);o+=(2*ph-1)[:,None]*np.array([1-p,1+p])*.5
    return flt(o/vs,None,bright)
def note(f,t,d,g,a=.8,rl=1.2,br=900,sub=.4):
    n=int((d+rl)*SR);tt=np.arange(n)/SR;e=np.clip(tt/a,0,1)**1.4*np.clip((d+rl-tt)/rl,0,1)**1.5;x=saws(f,n,bright=br,seed=int(f*10+t))+sub*np.sin(2*np.pi*f*tt)[:,None]*.5;i=int(t*SR);m=min(n,N-i);MU[i:i+m]+=(x*e[:,None]*g)[:m]
M=lambda m:440*2**((m-69)/12)
def chord(ms,t,d,g,**k):[note(M(m),t,d,g/np.sqrt(len(ms)),**k) for m in ms]
chord((38,50,57,62),0,4.6,.30,a=2.2);chord((38,45,53,57),5,3.3,.30,br=700,a=.5);chord((34,46,53,58),8.5,3.8,.30,br=800);chord((62,69,74),12.5,2.8,.10,a=1.,br=2600,sub=1.);chord((38,50),12.5,2.8,.12,a=1.)
chord((41,53,57,60),15.5,4.3,.30,br=1100);chord((36,48,55,64),20,3.3,.24,a=1.4,br=1500);chord((57,64,71),23.5,2.8,.10,a=.8,br=3000,sub=1.);chord((33,45),23.5,2.9,.16)
chord((34,46,53),26.5,1.8,.22,a=1.4);chord((33,45,52,57),28.35,3.0,.36,a=.05,br=1300);chord((38,45,50),31.5,2.9,.20,a=1.,br=600);chord((37,44,49),34.5,3.4,.20,a=1.6,br=500);chord((38,50,57,65),38.4,3.4,.40,a=.05,br=1500)
chord((34,46,53,58),42,4.4,.36,a=.3,br=1300);chord((31,43,50,58),46.5,2.7,.34,a=.6,br=1200);chord((33,45,52,57,61),hit,2.6,.42,a=.03,br=1700)
chord((38,50,57,62,66),52.2,3.8,.30,a=1.6,br=1800);chord((43,55,59,62,67),55.4,2.0,.24,a=1.,br=1900);chord((38,50,57,62,66,74),57.2,1.7,.28,a=.6,rl=.9,br=2000)
def melody(seq,g):                                   # soft bowed line, one octave
    for m,t,d in seq:
        n=int((d+.7)*SR);tt=np.arange(n)/SR;f=M(m);x=sum(np.sin(2*np.pi*f*h*tt+.012*f/3*np.sin(2*np.pi*5.1*tt)*np.clip(tt-.3,0,1)/h)*w for h,w in((1,1),(2,.42),(3,.22),(4,.09)));put(MU,x*np.clip(tt/.22,0,1)*np.clip((d+.7-tt)/.7,0,1)**1.4,t,g,.12)
melody(((69,.6,1.3),(74,1.9,1.2),(72,3.1,.7),(69,3.8,1.1)),.050);melody(((69,20.4,1.1),(72,21.5,1.),(76,22.5,1.)),.045);melody(((74,52.8,1.3),(76,54.1,1.1),(78,55.2,1.5),(81,56.7,1.8)),.060)
def pulse(t0,t1,bpm,m,g0,g1):
    x=t0;b=60/bpm/2;k=0
    while x<t1-.05:
        n=int(.32*SR);tt=np.arange(n)/SR;u=(x-t0)/(t1-t0);y=flt(np.sign(np.sin(2*np.pi*M(m)*tt)),None,260+500*u)*np.exp(-tt*11)*np.clip(tt/.004,0,1);put(MU,y,x,(g0+(g1-g0)*u)*(1 if k%4==0 else .6),.25*(-1)**k);x+=b;k+=1
pulse(5,8.5,112,38,.05,.13);pulse(8.6,12.4,112,34,.09,.17);pulse(15.6,19.9,112,41,.06,.13);pulse(28.6,31.4,120,33,.10,.18);pulse(38.6,41.9,120,38,.13,.20);pulse(42,46.4,120,34,.12,.20);pulse(46.5,hit-.1,120,31,.12,.22);pulse(hit+.3,52,120,33,.16,.12)
def drum(t,g,f=52):put(MU,np.tanh(thud(f,.5,1.2)*1.6)+crack(.03,120,1400)[:int(.18*SR)].sum()*0,t,g);put(MU,crack(.035,140,1600),t,g*.35)
for t,g in((0,.35),(c[2],.45),(8.45,.55),(c[3],.55),(c[5],.45),(c[6],.40),(28.35,.7),(c[9],.35),(38.45,.75),(c[12],.55),(c[13],.45),(hit,.85),(c[14],.6),(55.4,.25)):drum(t,g);drum(t+.018,g*.5,39)
for a,b,n in((38.6,41.8,14),(42.2,46.3,17),(46.8,hit-.1,10)):
    for k,t in enumerate(np.linspace(a,b,n)):drum(t,.13+.16*k/n,66 if k%3 else 54)
for t,d,g in((c[2],1.4,.05),(8.5,1.3,.10),(28.3,1.5,.10),(38.4,1.6,.12),(hit,1.8,.13)):                              # risers into the hits
    n=int(d*SR);u=np.linspace(0,1,n);x=nrm(flt(noise(n),500,7000))*u[:,None]**3;y=np.sin(2*np.pi*np.cumsum(90+320*u**2)/SR)[:,None]*u[:,None]**2*.8;i=int((t-d)*SR);MU[i:i+n]+=(x+y)*g
def verb(x,d,cut,w):
    n=int(d*SR);t=np.arange(n)/SR;h=flt(noise(n),None,cut)*np.exp(-t/d*5.5)[:,None];h/=np.sqrt((h**2).sum(0));return x+w*np.stack([fftconvolve(x[:,i],h[:,i])[:len(x)] for i in(0,1)],1)
FX=verb(FX,1.3,3500,.25);MU=verb(MU,2.6,4200,.42);fade=np.clip((D-T)/1.1,0,1)[:,None]*np.clip(T/.02,0,1)[:,None]
def db(x):return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
FX*=10**((-19-db(FX))/20);MU*=10**((-21-db(MU))/20);X=(FX+MU)*fade;X=flt(X,28);X=np.tanh(X*1.35)/1.35
os.makedirs(out,exist_ok=True)
for n,x in(("fx",FX*fade),("music",MU*fade),("mix",X)):wavfile.write(f"{out}/{n}.wav",SR,(np.clip(x,-1,1)*32767).astype(np.int16))
print("peak",abs(X).max(),"rms",db(X));print("fx/music dB per shot",[(k,round(db(FX[int(c[k]*SR):int(c[k+1]*SR)])),round(db(MU[int(c[k]*SR):int(c[k+1]*SR)]))) for k in range(1,15)])
