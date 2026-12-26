"""Synthesised soundtrack: rain, engine, wipers, waterfalls, horn and an original tune. usage: sound.py OUT.wav"""
import sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
R=48000; T=30.0; N=int(R*T); t=np.arange(N)/R; r=np.random.default_rng(8)
CUT=dict(E=0,A=4.5,G=9.5,F=13.5,B=17.5,C=21,D=24.75); END=dict(E=4.5,A=9.5,G=13.5,F=17.5,B=21,C=24.75,D=30)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=R,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=R,output='sos'),x)
def env(v,sm=.12):
    e=np.zeros(N)
    for k,a in v.items(): e[int(CUT[k]*R):int(END[k]*R)]=a
    n=int(sm*R); return np.convolve(np.pad(e,n,'edge'),np.hanning(n)/np.hanning(n).sum(),'same')[n:-n]
st=lambda f:np.stack([f(r.normal(size=N)) for _ in range(2)],1)
rain=st(lambda x:bp(x,900,9000,1)*.5+bp(x,250,900,1)*.35)
drops=np.zeros((N,2))
for _ in range(2600):
    i=r.integers(0,N-3000); f=r.uniform(900,3800); n=int(R*r.uniform(.006,.022)); d=np.sin(2*np.pi*f*np.arange(n)/R*(1+.3*np.arange(n)/n))*np.exp(-np.arange(n)/n*5)*r.random()**2; p=r.random(); drops[i:i+n,0]+=d*p; drops[i:i+n,1]+=d*(1-p)
roof=np.zeros(N)
for _ in range(900):
    i=int((13.4+4.1*r.random())*R); n=1400; roof[i:i+n]+=bp(r.normal(size=n),300,1400)*np.exp(-np.arange(n)/260)*r.random()
mix=rain*env(dict(E=.16,A=.18,G=.18,F=.06,B=.17,C=.17,D=.10),.25)[:,None]+drops*env(dict(E=.05,A=.08,G=.08,F=.05,B=.09,C=.08,D=.06))[:,None]+roof[:,None]*.12
# old diesel: firing pulses with slow load changes
rpm=1150+110*np.sin(t*.8)+60*np.sin(t*2.1+1)+t*4; ph=np.cumsum(rpm/60*3/R); e=sum(np.sin(2*np.pi*ph*h+h*.7)*a for h,a in((.5,.5),(1,1),(1.5,.35),(2,.55),(3,.3),(4,.2),(6,.10))); e=np.tanh(e*.9)+bp(r.normal(size=N),120,900)*(.5+.5*np.sin(2*np.pi*ph))*.5; e=lp(e,900)
near=np.interp(t,[0,4.5,4.51,9.5,9.51,13.5,17.5,21,24.7,24.76,30],[.03,.06,.04,.15,.17,.19,.20,.17,.14,.11,.015]); mix+=(e*near*.62)[:,None]
tyre=st(lambda x:bp(x,1500,6000,1)); mix+=tyre*env(dict(E=0,A=.02,G=.06,F=.02,B=.10,C=.07,D=.03),.2)[:,None]
fall=st(lambda x:bp(x,180,3500,1)); fe=np.interp(t,[0,4.4,5,9.4,9.6,11,13.4,16,17.4,18,24,30],[.12,.10,.07,.05,.14,.06,.0,.02,.05,.02,.05,.02]); mix+=fall*fe[:,None]
# wipers, locked to the picture (0.72 sweeps a second from the start of the cab shot)
for k in range(-1,12):
    c=13.5+(k/2+.25)/.72-.0
    if 13.5<=c-.35 and c+.35<17.6: n=int(.55*R); i=int((c-.5)*R); q=np.arange(n)/n; mix[i:i+n]+=(bp(r.normal(size=n),500,2600)*np.sin(np.pi*q)**1.5*.10+np.sin(2*np.pi*(420+90*q)*np.arange(n)/R)*np.sin(np.pi*q)**6*.012)[:,None]; j=int(c*R); mix[j:j+1500]+=(lp(r.normal(size=1500),300)*np.exp(-np.arange(1500)/300)*.5)[:,None]
def horn(at,L,f,a):
    n=int(L*R); q=np.arange(n)/R; w=sum(np.sin(2*np.pi*f*m*q*h)/h**.8 for m in(1,1.26) for h in range(1,8)); w=bp(w,280,3200)*np.minimum(1,np.minimum(q/.03,(L-q)/.06)); ec=np.zeros(n+R); ec[:n]+=w
    for d,g in((.31,.28),(.62,.13)): i=int(d*R); ec[i:i+n]+=lp(w,1300)[:len(ec)-i]*g
    i=int(at*R); m=min(len(ec),N-i); mix[i:i+m]+=ec[:m,None]*a
horn(8.1,.22,370,.045); horn(8.42,.55,370,.045); horn(26.6,.25,370,.014); horn(26.95,.6,370,.014)
for at in(1.2,2.9,25.6,27.7,28.6):   # distant birds
    for k in range(r.integers(2,5)): n=int(.11*R); q=np.arange(n)/n; f=2500+500*r.random()+700*np.sin(np.pi*q); i=int((at+k*.17)*R); mix[i:i+n]+=(np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*q)**2)[:,None]*np.array([.010,.016])
# ---- original tune: 72 bpm, D major pentatonic colour, plucked strings, reed drone and a wooden flute
mus=np.zeros((N+4*R,2)); B=60/72; hz=lambda m:440*2**((m-69)/12)
def add(at,x,p,a): i=int(at*R); m=min(len(x),len(mus)-i); mus[i:i+m,0]+=x[:m]*a*(1-p); mus[i:i+m,1]+=x[:m]*a*p
def pluck(m,L=2.4): n=int(L*R); q=np.arange(n)/R; f=hz(m); return sum(np.sin(2*np.pi*f*h*(1+.00025*h*h)*q)*np.exp(-q*(1.5+h*.9))/h**1.1 for h in range(1,9))*np.minimum(1,q/.003)
def reed(ms,L): n=int(L*R); q=np.arange(n)/R; w=sum(np.sin(2*np.pi*hz(m)*h*q+2*np.sin(q*.9+h))/h**1.5 for m in ms for h in range(1,7)); return w*np.minimum(1,np.minimum(q/.9,(L-q)/1.1))
def flute(m,L): n=int(L*R); q=np.arange(n)/R; f=hz(m)*(1+.0045*np.sin(2*np.pi*5*q)*np.clip((q-.25)*3,0,1))*(1-.03*np.exp(-q*28)); p=2*np.pi*np.cumsum(f)/R; return (np.sin(p)+.28*np.sin(2*p)+.08*np.sin(3*p)+bp(r.normal(size=n),hz(m)*.9,hz(m)*2.6,1)*.05)*np.minimum(1,np.minimum(q/.09,(L-q)/.16))
CH=[(50,57,62,66),(47,54,62,66),(43,50,59,62),(45,52,61,64),(50,57,62,66),(43,50,59,62),(47,54,62,66),(45,52,61,64),(50,57,62,69)]
for b,c in enumerate(CH):
    at=b*4*B; add(at,reed(c[:3],4*B+1.1),.5,.016)
    for i,j in enumerate((0,2,3,1,2,3,2,1)): 
        if at+i*B/2<28: add(at+i*B/2+r.normal()*.006,pluck(c[j]+(12 if j else 0)),.35+.3*(i%2),.050*(1.15 if i==0 else r.uniform(.75,1)))
for b,m,L in((4,78,1.5),(5.5,76,.5),(6,74,1),(7,69,1),(8,71,2.5),(10.5,74,.5),(11,76,1),(12,73,3),(16.5,69,.5),(17,74,1),(18,78,1.5),(19.5,81,.5),(20,79,2),(22,78,.5),(22.5,76,.5),(23,74,1),(24,71,2),(26,74,.75),(26.75,76,1.25),(28,76,1.5),(29.5,73,.5),(30,74,.8),(31,78,1),(32,74,4)): add(b*B,flute(m,L*B+.12),.58,.055)
n=int(2.6*R); ir=np.stack([lp(r.normal(size=n)*np.exp(-np.arange(n)/R*2.6),4200) for _ in range(2)],1); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(mus[:,k],ir[:,k])[:len(mus)] for k in range(2)],1); mus=(mus+.42*wet)[:N]
mix=mix*.62+mus*1.5; mix*=np.minimum(1,np.minimum(t/.5,(T-t)/1.8))[:,None]; mix=np.tanh(mix/np.percentile(np.abs(mix),99.9)*.72)
wavfile.write(sys.argv[1],R,(mix*32000).astype(np.int16))
