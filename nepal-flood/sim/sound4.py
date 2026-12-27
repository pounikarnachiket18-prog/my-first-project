"""Synthesised effects for shots 1-4. sound4.py OUT.wav c1 c2 c3 end   (cut frames on the 30 fps timeline)"""
import sys,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;out=sys.argv[1];c1,c2,c3,end=[int(x)/30 for x in sys.argv[2:6]];n=int(end*SR);T=np.arange(n)/SR;r=np.random.default_rng(4);mix=np.zeros((n,2))
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2):return sosfilt(butter(o,f,fs=SR,output='sos'),x,axis=0)
def noise():return r.standard_normal((n,2))
def env(*k):t,v=zip(*k);return np.interp(T,t,v)[:,None]
def nm(x):return x/np.sqrt(np.mean(x**2)+1e-12)
def put(s,t,g,pan=0.):
    i=int(t*SR);m=min(len(s),n-i)
    if i<0 or m<=0:return
    mix[i:i+m,0]+=s[:m]*g*np.sqrt((1-pan)/2);mix[i:i+m,1]+=s[:m]*g*np.sqrt((1+pan)/2)
def thud(f,d,br):
    t=np.arange(int(d*SR))/SR;b=np.sin(2*np.pi*(f*t+f*.6*.03*(1-np.exp(-t/.03))))*np.exp(-t/(d*.22));return b+br*lp(r.standard_normal(len(t)),1800)*np.exp(-t/.02)
def drop(f):
    t=np.arange(int(.09*SR))/SR;return np.sin(2*np.pi*(f*t+f*3.*t*t))*np.exp(-t/.018)*np.clip(t/.002,0,1)
def whoosh(t0,pk,t1,lo,hi,g):
    e=np.clip(np.where(T<pk,(T-t0)/(pk-t0),(t1-T)/(t1-pk)),0,1)**2;mix[:]+=nm(bp(noise(),lo,hi))*e[:,None]*g
# beds: brook, then big river, then stillness
mix+=nm(bp(noise(),500,4200))*env((0,.030),(1.6,.030),(2.6,.016),(3.05,.02),(3.25,.12),(c1,.15),(c1+.3,0))*(1+.35*lp(noise(),9)/.02*.03)
for _ in range(int(c1*26)):put(drop(r.uniform(500,1700)),r.uniform(0,c1),r.uniform(.01,.045),r.uniform(-.8,.8))
mix+=nm(bp(noise(),140,1500))*env((0,0),(c1-.05,0),(c1+.1,.13),(c1+2,.09),(c2-.2,.04),(c2+.1,.10),(c3,.055),(c3+.6,.05),(c3+2.2,.045),(end-.4,.05),(end,.02))
mix+=nm(lp(noise(),260))*env((0,.012),(c1,.02),(c1+2.2,.03),(c2,.05),(c2+3,.045),(c3,.05),(c3+2.4,.03),(end,.015))
# stones land in the stream
for i,(fr,f) in enumerate(((14,120),(28,82),(42,96))):
    t=fr/30;put(thud(f,.38,.9),t,.42,(-.5,.05,.5)[i]);s=np.zeros((n,2));q=int(t*SR);e=np.zeros(n);k=np.arange(n-q)/SR;e[q:]=np.exp(-k/.16)*np.clip(k/.004,0,1);mix+=nm(bp(noise(),700,6500))*e[:,None]*.16
# pebble dam gives way, wave takes the lens
tb=92/30
for k in range(7):put(thud(r.uniform(85,160),.25,.8),tb+k*.055+r.uniform(0,.03),.22,r.uniform(-.6,.6))
whoosh(tb-.05,c1-.03,c1+.45,180,3200,.34);put(thud(42,1.4,.2),c1,.55)
# rushing under the bridge, flags, rise to the peak
fl=nm(bp(noise(),350,2600))*np.clip(np.sin(2*np.pi*13*T)+.4*np.sin(2*np.pi*21*T),0,1)[:,None];mix+=fl*env((0,0),(c1+1.4,0),(c1+1.85,.07),(c1+2.3,0),(end-1.6,0),(end-1.2,.012),(end,.01))
whoosh(c1+1.3,c1+1.95,c1+2.7,250,1900,.13);mix+=nm(bp(noise(),260,900))*env((0,0),(c1+2.2,0),(c1+3.4,.05),(c2,.05),(c2+.3,0))
# giant dam: low concrete drone that swells, then the crack runs down
dr=sum(a*np.sin(2*np.pi*f*T+p) for f,a,p in((41,1,0),(61.7,.6,1),(82.4,.35,2),(123.3,.12,.5)));g=env((0,0),(c2,0),(c2+.15,.03),(c3-.2,.15),(c3+.35,.17),(c3+.9,0));mix+=dr[:,None]*g
put(thud(36,1.8,.25),c2,.5)
for k in range(26):t=c2+72/30+1.15*(k/26)**.8;put(bp(r.standard_normal(int(.05*SR)),700,5200)*np.exp(-np.arange(int(.05*SR))/SR/.007),t,.13+.2*r.random(),r.uniform(-.3,.3))
# flicker, shatter, embers dying away
for f in(5,11):
    q=np.arange(int(.09*SR))/SR;put(np.sign(np.sin(2*np.pi*(90+f*13)*q))*(.4+.6*r.random(len(q)))*np.exp(-q/.06),c3+f/30,.07)
ts=c3+18/30;put(thud(34,2.4,.6),ts,.85);put(thud(58,.8,1.),ts+.02,.5);whoosh(ts-.35,ts+.12,ts+1.9,120,2400,.30)
for k in range(90):put(thud(r.uniform(150,420),.16,.9),ts+.03+r.exponential(.42),.13*r.random()+.02,r.uniform(-.9,.9))
for k in range(150):
    t=ts+.2+r.exponential(.55);f=r.uniform(1500,4200);q=np.arange(int(.3*SR))/SR
    put(np.sin(2*np.pi*f*q)*np.exp(-q/.07),t,.010*r.random(),r.uniform(-1,1))
# valley echo on everything after the first cut
L=int(1.7*SR);ir=r.standard_normal((L,2))*np.exp(-np.arange(L)/SR/.42)[:,None];ir=lp(ir,2600);ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(mix[:,c]*np.clip((T-c1+.2)/.2,.12,1),ir[:,c])[:n] for c in(0,1)],1);mix+=.22*w
mix*=np.clip(T/.05,0,1)[:,None]*np.clip((end-T)/.25,0,1)[:,None];mix=np.tanh(mix/np.abs(mix).max()*1.9)*.72;wavfile.write(out,SR,(mix*32767).astype(np.int16))
b=int(.5*SR);print("rms dB per 0.5s",[round(float(20*np.log10(np.sqrt((mix[i:i+b]**2).mean())+1e-9))) for i in range(0,n-b,b)])
