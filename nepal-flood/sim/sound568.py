"""Effects for shots 5, 6, 8 (each its own stem so the avalanche can sit between). sound568.py <outdir>"""
import sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;od=sys.argv[1];r=np.random.default_rng(8)
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2):return sosfilt(butter(o,f,fs=SR,output='sos'),x,axis=0)
nm=lambda x:x/np.sqrt(np.mean(x**2)+1e-12)
class Tr:
    def __init__(k,frames):k.n=int(frames/30*SR);k.T=np.arange(k.n)/SR;k.m=np.zeros((k.n,2))
    def noise(k):return r.standard_normal((k.n,2))
    def env(k,*p):t,v=zip(*p);return np.interp(k.T,t,v)[:,None]
    def put(k,s,t,g,pan=0.):
        i=int(t*SR);m=min(len(s),k.n-i)
        if i>=0 and m>0:k.m[i:i+m,0]+=s[:m]*g*np.sqrt((1-pan)/2);k.m[i:i+m,1]+=s[:m]*g*np.sqrt((1+pan)/2)
    def whoosh(k,a,p,b,lo,hi,g):e=np.clip(np.where(k.T<p,(k.T-a)/(p-a),(b-k.T)/(b-p)),0,1)**2;k.m+=nm(bp(k.noise(),lo,hi))*e[:,None]*g
    def verb(k,sec,cut,wet):L=int(sec*3*SR);ir=lp(r.standard_normal((L,2))*np.exp(-np.arange(L)/SR/(sec*.4))[:,None],cut);ir/=np.sqrt((ir**2).sum(0));k.m+=wet*np.stack([fftconvolve(k.m[:,c],ir[:,c])[:k.n] for c in(0,1)],1)
    def save(k,name):
        k.m*=np.clip(k.T/.02,0,1)[:,None]*np.clip((k.T[-1]-k.T)/.03,0,1)[:,None];x=np.tanh(k.m*1.15)*.8;wavfile.write(f"{od}/{name}.wav",SR,(x*32767).astype(np.int16));b=SR//2;print(name,[round(float(20*np.log10(np.sqrt((x[i:i+b]**2).mean())+1e-9))) for i in range(0,k.n-b,b)],"peak",round(float(np.abs(x).max()),2))
def thud(f,d,br):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*t+f*.018*(1-np.exp(-t/.03))))*np.exp(-t/(d*.22))+br*lp(r.standard_normal(len(t)),1600)*np.exp(-t/.025)
def ping(f,d):t=np.arange(int(d*4*SR))/SR;return sum(a*np.sin(2*np.pi*f*q*t) for q,a in((1,1),(2.76,.35),(5.4,.12)))*np.exp(-t/d)*np.clip(t/.004,0,1)
def crack(d=.05,lo=500,hi=5200):n=int(d*4*SR);return bp(r.standard_normal(n),lo,hi)*np.exp(-np.arange(n)/SR/d*2.2)
# 5: thin high air, pass over peaks, soft light tones as each river draws, no music bed
t=Tr(180);t.m+=nm(bp(t.noise(),180,900))*t.env((0,.05),(2,.075),(2.9,.10),(4.4,.05),(6,.018));t.whoosh(.2,1.6,2.6,200,1500,.10);t.whoosh(2.3,3.1,4.6,120,900,.20);t.m+=nm(lp(t.noise(),120))*t.env((0,.05),(3,.08),(6,.04));t.put(thud(44,1.6,.15),58/30,.40)
for k,(fr,f) in enumerate(((78,392),(92,330),(98,196),(118,440),(132,262))):t.put(ping(f,.5),fr/30,.075,(.5,0,-.4,.4,-.3)[k])
t.m+=nm(bp(t.noise(),700,3000))*t.env((0,.006),(2.4,.010),(2.7,.035),(4.5,.02),(6,.008));t.put(thud(52,1.4,.2),98/30,.42,-.3);t.verb(1.0,3500,.35);t.save("s5")
# 6: wind over snow -> ice splits towards us -> fall, hollow blue echo, then hush before the avalanche
t=Tr(96);t.m+=nm(bp(t.noise(),260,1500))*t.env((0,.05),(1.2,.05),(1.7,.02),(3.2,.01))
for k in range(34):x=(k/34)**.75*1.35;t.put(crack(.03+.04*r.random()),x,.10+.45*(k/34)**2,r.uniform(-.4,.4))
t.put(crack(.16,120,4200),1.33,1.1);t.put(thud(38,1.7,.5),1.34,.8);t.whoosh(1.2,2.0,3.2,110,1700,.26);t.m+=nm(lp(t.noise(),170))*t.env((0,0),(1.3,.03),(1.8,.17),(2.9,.10),(3.2,.05))
g=np.arange(int(1.5*SR))/SR;t.put(np.sin(2*np.pi*(74*g-9*g*g)+3*np.sin(2*np.pi*5.2*g))*np.sin(np.pi*g/1.5)**2,1.6,.10)
for k in range(38):t.put(ping(r.uniform(1300,3800),.03+.05*r.random()),1.45+r.random()*1.65,.035*r.random()+.008,r.uniform(-.9,.9))
t.put(crack(.10,200,3000),2.55,.35,.4);t.verb(1.3,2400,.55);t.save("s6")
# 8: ringing hush in the dust, pebbles settling, flags, then wide valley air and lapping water
t=Tr(125);t.m+=nm(lp(t.noise(),240))*t.env((0,.13),(1.0,.07),(2.2,.035),(4.2,.025));t.m+=nm(bp(t.noise(),240,1100))*t.env((0,.012),(1.6,.025),(2.6,.055),(4.2,.05));t.put(thud(48,1.5,.5),.02,.45)
for k in range(46):x=r.exponential(.85);t.put(thud(r.uniform(220,620),.09,1.1),x,.16*np.exp(-x/1.6)*r.random()+.01,r.uniform(-.8,.8))
t.m+=nm(bp(t.noise(),380,2600))*np.clip(np.sin(2*np.pi*9*t.T)+.5*np.sin(2*np.pi*14.3*t.T),0,1)[:,None]*t.env((0,.004),(.7,.035),(1.5,.03),(2.3,.0),(4.2,0));t.whoosh(1.5,2.4,3.5,160,900,.08);t.m+=nm(bp(t.noise(),350,2200))*(1+.7*np.sin(2*np.pi*.9*t.T))[:,None]*t.env((0,0),(2.3,0),(3.4,.022),(4.2,.028));t.put(thud(58,1.,.8),2.75,.16,.6);t.verb(1.2,2600,.35);t.save("s8")
