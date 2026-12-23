"""the channel's own narration ($VO, not in the repo), cut at its pauses and laid on the scenes it speaks about"""
import os,subprocess,numpy as np
from dsp import SR,lp,hp
LINES=[(0,8.0,"dock",.45),(8.02,11.75,"breakup",.05),(11.8,15.35,"reentry",.15),(15.4,17.24,"fall",.25),(17.25,18.65,"pune",.10),(18.66,21.1,"ride",.35),(21.12,21.96,"zeromile",.15),(21.98,22.7,"delhi",.20),(22.72,25.24,"match",.10),(25.26,26.38,"pitch",.05),
 (26.4,29.05,"hook",.10),(29.1,32.65,"hook",2.75),(32.7,36.85,"scale",.05),(36.9,40.6,"rewind",.10),(40.62,44.05,"skylab",.25),(44.1,50.2,"outback",.10),(50.22,55.98,"roof",.10),(56.0,62.03,"usdv",.10),(62.06,66.95,"push",1.35),(67.0,73.5,"night",.35),(73.55,75.07,"night",7.05)]
def voice(T,N):
    p=os.environ.get("VO","/home/user/data/vo/vo.mp3"); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-af","highpass=f=75,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=4dB,equalizer=f=3200:t=q:w=1:g=2","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32); o=np.zeros(N,np.float32)
    for a,b,k,d in LINES:
        c=x[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); c[:f]*=np.linspace(0,1,f); c[-f:]*=np.linspace(1,0,f); i=int((T[k][0]+d)*SR); c=c[:N-i]; r=np.sqrt(np.mean(np.sort(c**2)[-len(c)//2:])); o[i:i+len(c)]+=c*np.clip(.20/r,.6,2.2)*(1.6 if d==7.05 else 1.25 if k=="push" else 1.)
    m=(np.abs(o)>.012).astype(np.float32); k=int(.30*SR); m=np.convolve(m[::64],np.ones(2*k//64+1),"same")>0; du=np.repeat(m.astype(np.float32),64)[:N]; du=np.pad(du,(0,N-len(du))); return o*1.0,np.clip(lp(du,3),0,1)
