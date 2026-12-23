"""slow-motion frames for the ramped shots of part 2, made by RIFE straight from the rendered frames (never across a cut). usage: slow.py [shot ...]   env ALT: folder with stand-in preview frames"""
import sys,os,glob,numpy as np
from PIL import Image
from tween import F,L,S as NET
from timeline import SLOW,source,table
O="/home/user/data/film_slow"; ALT=os.environ.get("ALT","")
def th(p): x=np.asarray(Image.open(p).convert("L").resize((36,64)),float); return x
if __name__=="__main__":
    N={k:b-a for k,a,b in table()}
    for k in sys.argv[1:] or SLOW:
        d=f"{F}/{k}"; P={int(os.path.basename(p)[:4]):p for p in glob.glob(f"{d}/[0-9]*.png")}
        if ALT and os.path.isdir(f"{ALT}/{k}"): P={**{int(os.path.basename(p)[:4]):p for p in glob.glob(f"{ALT}/{k}/[0-9]*.png")},**P} if not P else P
        os.makedirs(f"{O}/{k}",exist_ok=True); K=sorted(P); cut={}; c={}
        for i in range(N[k]):
            v=min(source(k,i)[0],K[-1]); lo=max(x for x in K if x<=v+1e-3); hi=min(x for x in K if x>=v-1e-3); t=0 if hi==lo else (v-lo)/(hi-lo); out=f"{O}/{k}/{i:04d}.png"
            if hi!=lo and (lo,hi) not in cut: a,b=th(P[lo]),th(P[hi]); cut[lo,hi]=np.abs(a-b).mean()>28
            if t<.04 or t>.96 or cut.get((lo,hi)): Image.open(P[lo if t<.5 else hi]).convert("RGB").save(out,compress_level=1); continue
            if c.get("k")!=(lo,hi): c=dict(k=(lo,hi),a=L(P[lo]),b=L(P[hi]))
            x,h,w=c["a"]; y=c["b"][0]; o=NET.run(None,dict(img0=x,img1=y,timestep=np.array([t],np.float32)))[0][0].transpose(1,2,0)[:h,:w]; Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(out,compress_level=1)
        print("SLOW",k,N[k],"cuts",[q for q,z in cut.items() if z],flush=True)
