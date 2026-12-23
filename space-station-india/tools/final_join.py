import json,os,re,math,subprocess as sp,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter1d
from multiprocessing import Pool
os.chdir("/home/user/my-first-project/space-station-india"); S="/tmp/claude-0/s/759208119143/scratchpad"; F="/home/user/data/film"; K=1.5; W_,H_=1080,1920
T=json.load(open("edit/src/timeline.json")); tl={k:(a,b) for k,a,b in T}; END=T[-1][2]; src=open("edit/src/Film.tsx").read(); at=lambda k,d=0:tl[k][0]/24+d
H=[(a,float(b),float(c)) for a,b,c in re.findall(r"\['(\w+)', ([\d.]+), ([\d.]+)\]",src[src.index("HITS"):src.index("WHIPS")])]; WH=[tl[n][0] for n in re.findall(r"'(\w+)'",re.search(r"WHIPS = \[(.*?)\]",src).group(1))]
sec=lambda x:eval(x.strip(),{"at":at}); TX=[(n,s,sec(a),sec(b)) for n,s,a,b in re.findall(r"\['([^']+)', '([^']*)', (at\([^)]*\)), (at\([^)]*\))\]",src)]+[("408 km up","International Space Station",1.2,4.6)]
TG=[(n,sec(a),sec(b)) for n,a,b in re.findall(r"\['(CGI[^']+)', (at\([^)]*\)), (at\([^)]*\))\]",src)]
B=lambda z:ImageFont.truetype("edit/public/InterDisplay-Bold.otf",z); M=lambda z:ImageFont.truetype("edit/public/InterDisplay-Medium.otf",z); TX=[]; TG=[]; b69,m25,m20,b140,m15=B(69),M(25),M(20),B(140),M(15); logo=Image.open("edit/public/logo.png").convert("RGBA"); logo=logo.resize((560,round(560*logo.height/logo.width)),Image.LANCZOS)
def _label():
    f=ImageFont.truetype("edit/public/Mukta-SemiBold.ttf",40,layout_engine=ImageFont.Layout.RAQM); x="काल्पनिक CGI"; w=round(f.getlength(x)); g=Image.new("RGBA",(w+42,63),(0,0,0,0)); d=ImageDraw.Draw(g); d.rounded_rectangle((0,0,w+41,62),13,fill=(0,0,0,105)); d.text((21,31),x,font=f,fill=(255,255,255,235),anchor="lm"); return g
# wall calendar on the two spoken dates: sprite folder, film second it enters, seconds on screen, height of the calendar's middle
CAL=[("1979",at("rewind",.91),3.95,1320),("2024",at("roof",.02),2.75,840),("aus",at("skylab",1.31),2.5,1350)]
def cal(lay,s):
    for n,t0,T_,cy in CAL:
        i=round((s-t0)*24); q=f"/home/user/data/film_cal/{n}/{i:04d}.png"
        if i<0 or i>=round(T_*24)-1 or not os.path.exists(q): continue
        w,h,my=(1080,960,450) if n=="aus" else (840,1418,951); g=Image.open(q).convert("RGBA").resize((w,h),Image.LANCZOS); u=i/24; a=min(1,(u+.04)/.34); b=max(0,(u-(T_-.30))/.26); off=(1-(1-(1-a)**3))*1350+b**2.2*1500
        x,y=(W_-w)//2,round(cy-my+off); sh=Image.new("RGBA",(W_,H_),(0,0,0,0)); k=Image.new("L",(W_,H_),0); k.paste(g.getchannel("A"),(x+15,y+30)); k=k.resize((270,480)).filter(ImageFilter.GaussianBlur(7)).resize((W_,H_)).point(lambda v:int(v*.5)); sh.putalpha(k); lay.alpha_composite(sh); m=Image.new("RGBA",(W_,H_),(0,0,0,0)); m.paste(g,(x,y)); lay.alpha_composite(m)
LABEL=_label()   # fiction notice, on every frame
E=lambda x:1-(1-min(1,max(0,x)))**4
import sys; sys.path.insert(0,"tools"); from timeline import source,RAMP,SLOW
def srcs():
    out=[]
    for k,a,b in T:
        L=None
        for i0 in range(b-a):
            if k in SLOW: q=f'/home/user/data/film_slow/{k}/{i0:04d}.png'; out.append(q); continue
            v,w=source(k,i0); n=max(1,round(w-v)); i=int(v+1e-6)
            if k in RAMP: out.append(tuple(f'{F}/{k}/{x:04d}.png' if os.path.exists(f'{F}/{k}/{x:04d}.png') else f'{F}_tween/{k}/{x:04d}.png' for x in range(i,i+n))); continue
            q=None if k=="plumes" and False else next((x for x in(f"{F}/{k}/{i:04d}.png",f"{F}_tween/{k}/{i:04d}.png",f"{S}/act/{k}/{i:04d}.png",f"{S}/an/{k}/{i:04d}.png") if os.path.exists(x)),None); L=q or L; out.append(L)
    return out
def wrap(d,s,f,w):
    o=[""]
    for x in s.split(): o=o[:-1]+[(o[-1]+" "+x).strip()] if d.textlength((o[-1]+" "+x).strip(),font=f)<=w else o+[x]
    return o
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(1); yy,xx=np.mgrid[-1:1:1920j,-1:1:1080j]; VG=(1-.17*np.clip((xx**2*.55+yy**2*.75),0,1.3)**1.5)[...,None].astype(np.float32); GR=[gaussian_filter(rng.standard_normal((1920,1080)).astype(np.float32),.7)*.012 for _ in range(6)]
def grade(im,i,s):
    """highlight bloom, light vignette, fine grain"""
    u=np.asarray(im,np.float32)/255; h=np.clip(u[::6,::6]-.80,0,1)*(1.6 if s=="night" else 1.); b=sum(np.stack([gaussian_filter(h[...,c],q) for c in range(3)],-1)*g for q,g in((2,.5),(7,.6),(18,.7))); b=np.asarray(Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).resize((1080,1920),Image.BICUBIC),np.float32)/255
    y=(1-(1-u)*(1-b*.85))*VG+GR[i%6][...,None]; return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def frame(A):
    t,p=A; p=p if isinstance(p,tuple) else (p,); L=Image.fromarray((np.mean([np.asarray(Image.open(x).convert("RGB"),np.float32) for x in p],0)+.5).astype(np.uint8)).resize((W_,H_),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,45,2)); p=p[0]; z,x,y,bl=1,0,0,0
    for n,d,v in H:
        u=t-round((tl[n][0]/24+d)*24)
        if 0<=u<14: e=v*math.exp(-u/3.6); z+=.085*e; x+=19.5*e*math.sin(u*2.3+d*9); y+=25.5*e*math.cos(u*2.9+d*5)
    for w in WH:
        u=t-w+.5
        if abs(u)<4: e=1-abs(u)/4; z+=.3*e; x+=math.copysign(150*e*e,u); bl=max(bl,95*e)
    if z!=1: w,h=W_/z,H_/z; cx,cy=W_/2-x/z,H_/2-y/z; L=L.resize((W_,H_),Image.BICUBIC,box=(max(0,cx-w/2),max(0,cy-h/2),min(W_,cx+w/2),min(H_,cy+h/2)))
    if bl: L=Image.fromarray(gaussian_filter1d(np.asarray(L,np.float32),bl,axis=1,mode="nearest").astype(np.uint8))
    L=Image.fromarray(grade(L,t,"night" if t>=tl["night"][0] else ""))
    s=t/24; lay=Image.new("RGBA",(W_,H_),(0,0,0,0)); d=ImageDraw.Draw(lay); on=False
    for n,sb,a,b in TX:
        if a<=s<b:
            on=True; k=E((s-a-.08)/.42); o=min(1,(b-s)/.33); ls=wrap(d,sb,m25,W_-112) if sb else []; y0=992-33*len(ls)-72; g=np.zeros((H_,W_,4),np.uint8); g[H_-467:,:,3]=(np.linspace(0,107,467)*k*o).astype(np.uint8)[:,None]; lay=Image.fromarray(g); d=ImageDraw.Draw(lay)
            tt=Image.new("RGBA",(W_,84),(0,0,0,0)); fz=69
            while ImageDraw.Draw(tt).textlength(n,font=B(fz))>W_-100: fz-=2
            ImageDraw.Draw(tt).text((56,2+(1-k)*84),n,font=B(fz),fill=(255,255,255,int(255*o))); lay.alpha_composite(tt,(0,y0)); d=ImageDraw.Draw(lay)
            for i,l in enumerate(ls): d.text((56,y0+82+33*i),l,font=m25,fill=(255,255,255,int(235*o*min(1,max(0,(s-a-.37)/.4)))))
    for n,a,b in TG:
        if a<=s<b: on=True; d.text((56,141),n,font=m20,fill=(255,255,255,int(209*min(1,(s-a)/.4,(b-s)/.4))),stroke_width=1,stroke_fill=(0,0,0,70))
    r0,r1=tl["rewind"]
    if False: on=True; u=min(1,max(0,(t-r0-4)/46)); u=1-(1-u)**3 if u>.5 else 7*u**3 if u<.5 else .875; yr=str(round(2026-47*min(1,u))); d.text((W_/2-d.textlength(yr,font=b140)/2,930),yr,font=b140,fill="white")
    if s>=at("night",6.9): on=True; k=E((s-at("night",6.9))/.9); l2=logo.copy(); l2.putalpha(l2.getchannel("A").point(lambda v:int(v*k))); lay.alpha_composite(l2,((W_-l2.width)//2,int(560+(1-k)*25)))
    if False: on=True; d.text((18,1252),"QUICK PREVIEW",font=m15,fill=(255,255,255,150))
    on=True; cal(lay,s); lay.alpha_composite(LABEL,(42,144))
    if on: L=Image.alpha_composite(L.convert("RGBA"),lay).convert("RGB")
    k=min(1,t/10,(END-1-t)/15); return (L if k>=1 else Image.fromarray((np.asarray(L)*max(0,k)).astype(np.uint8))).tobytes()
if __name__=="__main__":
    import sys; Q=srcs(); print(len(Q),"titles",[(n,round(a,1)) for n,_,a,_ in TX],TG)
    if len(sys.argv)>1:
        for t in map(int,sys.argv[2:]): Image.frombytes("RGB",(W_,H_),frame((t,Q[t]))).save(f"{S}/fin_{t:04d}.png")
        sys.exit()
    p=sp.Popen("ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -i audio/film_mix.wav -map 0:v -map 1:a -c:v libx264 -crf 17 -preset fast -maxrate 14M -bufsize 24M -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart output/FALL_OF_THE_SPACE_STATION_FINAL.mp4".split(),stdin=sp.PIPE)
    with Pool(4) as P:
        for b in P.imap(frame,list(enumerate(Q)),chunksize=8): p.stdin.write(b)
    p.stdin.close(); print("exit",p.wait())
