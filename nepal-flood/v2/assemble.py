"""assemble.py frames_dir snd_dir out.mp4 [step]: joins the 14 shots with lens transitions at 720x1280 and muxes the mix. step 3 = rough preview at 10 fps."""
import sys,os,subprocess,numpy as np
from PIL import Image
F,SN,OUT=sys.argv[1:4];st=int(sys.argv[4]) if len(sys.argv)>4 else 1;NF=[150,105,120,90,135,105,90,150,90,105,120,135,165,230]
ZOOM={3,4,5,6,13};WHITE={1,7}                       # transition at the END of these shots; all other cuts are straight, on a hit
def zoomblur(a,k):
    """camera punches forward: average of progressively enlarged copies"""
    im=Image.fromarray(a);W,H=im.size;o=np.zeros(a.shape,np.float32);n=10
    for i in range(n):s=1+k*(i/(n-1));w,h=W/s,H/s;o+=np.asarray(im.transform((W,H),Image.EXTENT,((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2),Image.BILINEAR),np.float32)
    return o/n
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","720x1280","-r",str(30/st),"-i","-","-i",f"{SN}/mix.wav","-filter_complex","[1:a]loudnorm=I=-15:TP=-1.5:LRA=16[a]","-map","0:v","-map","[a]","-ar","48000","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
miss=[];last=None;L=7;tot=0
for s,n in enumerate(NF,1):
    for f in range(0,n,st):
        q=f"{F}/s{s}/f{f:04d}.png"
        if os.path.exists(q):a=np.asarray(Image.open(q).convert("RGB"))
        else:miss.append((s,f));a=last if last is not None else np.zeros((1280,720,3),np.uint8)
        last=a;x=a.astype(np.float32);e=max(0,(f-(n-1-L))/L);b=max(0,(L-f)/L)
        if s in ZOOM and e>0:x=zoomblur(a,.42*e**2)*(1+.12*e*e)
        elif s-1 in ZOOM and b>0:x=zoomblur(a,.34*b**2)*(1+.12*b*b)
        if s in WHITE and e>0:x=x*(1-.85*e**1.6)+238*.85*e**1.6
        elif s-1 in WHITE and b>0:x=x*(1-.85*b**1.6)+238*.85*b**1.6
        if s==14:x=x*(1-max(0,(f-(n-20))/20)**1.4)
        p.stdin.write(np.clip(x,0,255).astype(np.uint8).tobytes());tot+=1
p.stdin.close();p.wait();print("frames",tot,"missing",len(miss),miss[:12])
