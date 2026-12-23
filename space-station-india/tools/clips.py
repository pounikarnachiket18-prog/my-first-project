"""finished frames -> graded 1080x1920 clips for the Remotion edit. usage: clips.py [shot ...]
grade: highlight bloom, light vignette, fine grain (same on every shot, so space and cities sit together)"""
import sys,os,ast,re,subprocess,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F="/home/user/data/film"; T="/home/user/data/film_tween"; O=R+"/edit/public/clips"; os.makedirs(O,exist_ok=True)
SH=eval(re.search(r"^SHOTS=(dict\(.*?\)\))",open(R+"/blender/film.py").read(),re.M).group(1)); rng=np.random.default_rng(1)
yy,xx=np.mgrid[-1:1:1920j,-1:1:1080j]; V=(1-.17*np.clip((xx**2*.55+yy**2*.75),0,1.3)**1.5)[...,None].astype(np.float32); G=[gaussian_filter(rng.standard_normal((1920,1080)).astype(np.float32),.7)*.016 for _ in range(6)]
def grade(p,i,s):
    im=Image.open(p).convert("RGB"); x=np.asarray(im,np.float32)/255; h=np.clip(x-.80,0,1)*(1.6 if s=="night" else 1.); sm=h[::4,::4]; b=sum(np.stack([gaussian_filter(sm[...,c],q) for c in range(3)],-1)*g for q,g in((2,.5),(7,.6),(18,.7))); b=np.asarray(Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).resize((1080,1920),Image.BICUBIC),np.float32)/255
    u=np.asarray(im.resize((1080,1920),Image.LANCZOS),np.float32)/255; y=1-(1-u)*(1-b*.85); y=y*V+G[i%6][...,None]; return (np.clip(y,0,1)*255+.5).astype(np.uint8)
if __name__=="__main__":
    for s in sys.argv[1:] or SH:
        a,b=SH[s]; N=round(b*24)-round(a*24); fs=[next((p for p in(f"{F}/{s}/{i:04d}.png",f"{T}/{s}/{i:04d}.png") if os.path.exists(p)),None) for i in range(N)]
        if None in fs: print("INCOMPLETE",s,sum(f is not None for f in fs),"/",N); continue
        q=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p -g 12 {O}/{s}.mp4".split(),stdin=subprocess.PIPE)
        for i,p in enumerate(fs): q.stdin.write(grade(p,i,s).tobytes())
        q.stdin.close(); q.wait(); print("CLIP",s,N,flush=True)
