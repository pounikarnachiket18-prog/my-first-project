"""70 s cut opening on the asteroid (no docking): quick pictures through the disaster, 1.25x through the true story, voice 1.3x at its own pitch.
usage: short_cut.py plan | audio | video N OF | join      needs the graded film ($MASTER) and the film's audio stems"""
import sys,os,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+"/audio"]
from timeline import table
MASTER=os.environ.get("MASTER","/home/user/data/master.mp4"); W_="/home/user/data/short"; FPS=30; TOTAL=2100; VT=1.3; os.makedirs(W_,exist_ok=True)
OUT=H+"/../output/FALL_OF_THE_SPACE_STATION_70s.mp4"; SKIP=("dock","hero")
HOLD=dict(fall=1.5,marine=1.5,run=1.5,match=1.5,stadium=1.5,ride=1.5,delhi=1.5)      # source frames per output frame; other action shots 2, everything else 1
CALM={"hero","asteroid","hook","scale","rewind","skylab","outback","roof","usdv","deorbit","push","sea","night"}; HIT=30
SH={k:(a,b) for k,a,b in table()}
def plan():
    P=[]; seg=[]
    for k,(a,b) in SH.items():
        if k in SKIP: continue
        parts=[(a,a+HIT,1.),(a+HIT,b-1,1.)] if k=="strike" else [(a,b,1. if k in CALM else HOLD.get(k,2.))]
        for x,y,q in parts:
            n0=len(P); u=float(x)
            while u<y-1e-6: P.append(u); u+=q
            seg.append([k,x,y,n0,len(P)])
    return P,seg
P,SEG=plan()
X=[]; Y=[]
for s in SEG: X+=[s[1]/24,s[2]/24-1e-6]; Y+=[s[3]/FPS,s[4]/FPS-1e-6]
def warp(t): return float(np.interp(t,X,Y)) if t>=X[0] else t-X[0]
def new(k): q=[s for s in SEG if s[0]==k]; return q[0][3]/FPS,q[-1][4]/FPS
def lines():
    from voice import LINES
    from timeline import table as _; T={k:v[0]/24 for k,v in SH.items()}; o=[]; end=.08
    L=[(0,1.80,.08),(4.44,8.0,None)]+[(a,b,warp(T[k]+d)) for a,b,k,d in LINES[1:]]
    for a,b,t in L:
        t=end+.10 if t is None else max(t,end+.06); o.append((a,b,t)); end=t+(b-a)/VT
    return o
def stretch(x,ratio):
    """shorter without changing pitch"""
    import pylibrb as R; O=R.Option; r=R.RubberBandStretcher(48000,x.shape[0],O.PROCESS_OFFLINE|O.ENGINE_FINER|O.CHANNELS_TOGETHER,ratio); x=np.ascontiguousarray(x,np.float32); r.set_expected_input_duration(x.shape[1]); r.set_max_process_size(4096); C=[x[:,i:i+4096] for i in range(0,x.shape[1],4096)]; o=[]
    for i,c in enumerate(C): r.study(np.ascontiguousarray(c),i==len(C)-1)
    for i,c in enumerate(C):
        r.process(np.ascontiguousarray(c),i==len(C)-1)
        while r.available()>0: o.append(np.array(r.retrieve(r.available())))
    y=np.concatenate(o,1); n=int(round(x.shape[1]*ratio)); return np.pad(y,((0,0),(0,max(0,n-y.shape[1]))))[:,:n]
ANCHOR=dict(sealink=1.0,pune=1.25,crash=.62,dash=1.32,delhi=1.55,flee=.97,stadium=1.78,turf=.5,pitch=1.36,run=1.0,ride=1.18,marine=.0)      # the impact that must land on its frame
def audio():
    from dsp import SR,lp; import film_audio as F; from score import suspense; assert SR==48000
    N=int(len(P)/FPS*SR); fx=F.wread(F.ST+"/sfx.wav"); o=np.zeros((2,N+SR),np.float32); sr=1.45
    def lay(a,b,t,ratio,fi,fo):
        a=max(0,a); c=stretch(fx[:,int(a*SR):int(b*SR)],ratio); n=c.shape[1]; e=np.ones(n,np.float32); i,j=int(fi*SR),int(fo*SR); e[:i]=np.sin(np.linspace(0,np.pi/2,i)); e[n-j:]*=np.cos(np.linspace(0,np.pi/2,j)); p=int(t*SR)
        if p<0: c=c[:,-p:]; e=e[-p:]; p=0
        m=min(c.shape[1],o.shape[1]-p); o[:,p:p+m]+=(c*e)[:,:m]
    hk=[s for s in SEG if s[0]=="hook"][0]; st=[s for s in SEG if s[0]=="strike"]; h0=st[1][1]/24; hit=st[1][3]/FPS; se=st[1][4]/FPS
    lay(X[0],h0+(se-hit)*1.25+.25,0,1/1.25,.02,.25)      # opening straight through the impact
    for k,x,y,n0,n1 in SEG:
        if k in CALM or k=="strike": continue
        t0,t1=n0/FPS,n1/FPS; tail=.0 if k=="run" else .22; an=ANCHOR.get(k); s0=x/24 if an is None else x/24+an-(warp(x/24+an)-t0)*sr
        lay(s0-.03*sr,s0+(t1-t0+tail)*sr,t0-.03,1/sr,.03,max(.02,tail))
    lay(hk[1]/24,SEG[-1][2]/24,hk[3]/FPS,1/1.25,.02,.02); fx=o[:,:N]; fx=np.tanh(fx*1.7)/np.tanh(1.7); print("effects",flush=True)
    T={k:(v[0]/24,v[1]/24) for k,v in SH.items()}; mu=suspense(T,N/SR,warp)[:,:N]; mu=mu/np.abs(mu).max()*.92; print("score",flush=True)
    raw=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",os.environ.get("VO","/home/user/data/vo/vo.mp3"),"-af","highpass=f=75,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=4dB,equalizer=f=3200:t=q:w=1:g=2","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32); v=np.zeros(N,np.float32)
    for a,b,t in lines():
        c=raw[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); c[:f]*=np.linspace(0,1,f); c[-f:]*=np.linspace(1,0,f); c=stretch(c[None],1/VT)[0]; i=int(t*SR); c=c[:N-i]; r=np.sqrt(np.mean(np.sort(c**2)[-len(c)//2:])); v[i:i+len(c)]+=c*np.clip(.20/r,.6,2.2)*(1.6 if a>73.5 else 1.25 if 62<a<63 else 1.)
    m=(np.abs(v)>.012).astype(np.float32); k=int(.25*SR); m=np.convolve(m[::64],np.ones(2*k//64+1),"same")>0; du=np.repeat(m.astype(np.float32),64)[:N]; du=np.clip(lp(np.pad(du,(0,N-len(du))),3),0,1)
    e=np.sqrt(np.maximum(0,lp((fx**2).mean(0),5))); dk=1/(1+(e/.20)**2*.9); up=np.where(np.arange(N)<hk[3]/FPS*SR,1.,1.75).astype(np.float32)
    g=int(.03*SR); end=np.ones(N,np.float32); end[-g:]=np.linspace(1,0,g)
    np.save(W_+"/bed.npy",((fx*.80*(1-.36*du)+mu*dk*.95*(1-.34*du))*up*end)); np.save(W_+"/voice.npy",v*.74)
    F.master(((fx*.80*(1-.36*du)+mu*dk*.95*(1-.34*du))*up+v*.74)*end,W_+"/mix.wav"); print("mixed",N/SR)
def video(i,n):
    """one worker: its share of the output frames, read straight from the film; half frames are made by RIFE, never across a cut"""
    from tween import S as NET
    lo,hi=len(P)*i//n,len(P)*(i+1)//n; Q=P[lo:hi]; a=int(Q[0]); b=int(np.ceil(Q[-1])); w,h=1080,1920
    r=subprocess.Popen(["ffmpeg","-v","error","-threads","1","-i",MASTER,"-vf",f"trim=start_frame={a}:end_frame={b+1},setpts=PTS-STARTPTS","-pix_fmt","rgb24","-f","rawvideo","-"],stdout=subprocess.PIPE)
    z=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","10","-pix_fmt","yuv420p","-threads","1",f"{W_}/p{i}.mp4"],stdin=subprocess.PIPE)
    B={}; at=a; k=0
    def get(f):
        nonlocal at
        while at<=f: B[at]=np.frombuffer(r.stdout.read(w*h*3),np.uint8).reshape(h,w,3); at+=1; [B.pop(q) for q in [q for q in B if q<at-4]]
        return B[f]
    pad=lambda x:np.pad(x.astype(np.float32)/255,((0,0),(0,72),(0,0)),mode="edge").transpose(2,0,1)[None]
    ends={s[2]-1 for s in SEG}
    for u in Q:
        f=int(u); x=get(f)
        if u!=f and f not in ends:
            y=get(f+1)
            if np.abs(x[::30,::30].astype(float)-y[::30,::30]).mean()<45: q=NET.run(None,dict(img0=pad(x),img1=pad(y),timestep=np.array([u-f],np.float32)))[0][0].transpose(1,2,0)[:h,:w]; x=(np.clip(q,0,1)*255+.5).astype(np.uint8); k+=1
        z.stdin.write(x.tobytes())
    z.stdin.close(); z.wait(); r.kill(); print("part",i,len(Q),"made",k,flush=True)
def join(n=4):
    open(W_+"/l.txt","w").write("".join(f"file '{W_}/p{i}.mp4'\n" for i in range(n)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",W_+"/l.txt","-i",W_+"/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","20","-maxrate","9M","-bufsize","14M","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",OUT],check=True); print("joined")
if __name__=="__main__":
    c=sys.argv[1]
    if c=="plan":
        print(len(P),len(P)/FPS); [print(f"{k:9s}{n0/FPS:6.2f}-{n1/FPS:6.2f}") for k,x,y,n0,n1 in SEG]; print([(a,round(t,2),round(t+(b-a)/VT,2)) for a,b,t in lines()])
    if c=="audio": audio()
    if c=="video": video(int(sys.argv[2]),int(sys.argv[3]))
    if c=="join": join()
