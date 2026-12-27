"""Synthesised sound for the avalanche test: crack, rumble, rock hits, wind, dust roar."""
import numpy as np,sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sr=48000;D=186/30;n=int(D*sr);t=np.arange(n)/sr;r=np.random.default_rng(1);cut=81/30
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x)
env=lambda p:np.interp(t,*zip(*p));N=lambda:r.standard_normal(n)
def ch(s):
    x=bp(N(),24,75)*3.2*env([(0,.1),(.5,.6),(2.6,.9),(2.71,.45),(4.4,1.),(5.4,1.25),(D,.2)])
    x+=bp(N(),75,420)*1.1*env([(0,.05),(.6,.5),(2.65,1.),(2.71,.3),(4.5,.9),(5.3,1.2),(D,.1)])
    x+=bp(N(),500,3800)*.32*env([(0,.35),(1.5,.6),(2.68,.8),(2.71,.12),(4.3,.4),(5.2,1.),(5.7,.7),(D,.05)])
    for i in range(170):                                   # rock hits
        a=r.uniform(.3,5.3);k=int(a*sr);m=int(sr*r.uniform(.05,.22));m=min(m,n-k);q=np.arange(m)/sr;f=r.uniform(70,420);x[k:k+m]+=np.exp(-q*r.uniform(18,45))*(np.sin(6.283*f*q)+.7*r.standard_normal(m))*r.uniform(.05,.4)*(.4+.6*r.random())
    q=t;x+=1.7*np.exp(-q*7)*bp(N(),60,5000)+1.3*np.exp(-q*3)*np.sin(6.283*(38*q-3*q*q))     # opening crack
    return x
o=np.stack([ch(0),ch(1)],1);o=np.tanh(o/np.percentile(np.abs(o),99.5)*1.15)*.85;f=int(.25*sr);o[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write(sys.argv[1],sr,(o*32767).astype(np.int16))
