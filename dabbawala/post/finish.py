"""Assemble frames -> 1080x1920 24fps silent master. usage: finish.py out.mp4 [--still t,t dir] [--sec a b]"""
import cv2,numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/assets/fonts/';FR=R+'/frames/';FPS=24;W,H=1080,1920
cv2.setNumThreads(1)
CUT=[('s1',10),('s2',6),('s3',13),('s4',10),('s5',6),('s6',7),('s7',7),('s7b',6),('s8',8),('rw',7),('s10',10)]
sm=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)))
# rewind: scene, from, to (sec), screen time
RW=[('s8',6.45,.1,2.1),('s7b',5.6,.3,1.3),('s6',5.0,3.2,1.2),('s4',9.3,.4,2.4)]
TL=[]
for s,d in CUT:
    n=d*FPS
    if s!='rw':TL+=[(s,i,i/FPS,n) for i in range(n)]
    else:
        for q,a,b,d2 in RW:
            m=round(d2*FPS);TL+=[(q,round((a+(b-a)*i/(m-1))*FPS),-i/FPS,m) for i in range(m)]
font=lambda n,s:ImageFont.truetype(F+n,s)
logo=Image.open(R+'/assets/art/logo.png').convert('RGBA');logo=logo.resize((172,int(172*logo.height/logo.width)),3)
base=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('RGBA',(W,H),(0,0,0,0));sh.paste((0,0,0,150),(58,92),logo.split()[3]);base=Image.alpha_composite(base,sh.filter(ImageFilter.GaussianBlur(9)));base.alpha_composite(logo,(58,90))
def pill(im,box,fill,rad):
    x0,y0,x1,y1=box;s=3;m=Image.new('L',(int((x1-x0)*s),int((y1-y0)*s)),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),rad*s,fill=fill[3]);m=m.resize((int(x1-x0),int(y1-y0)),3)
    c=Image.new('RGBA',m.size,fill[:3]+(255,));c.putalpha(m);im.alpha_composite(c,(int(x0),int(y0)))
CH=[('VLP',.35,'Vile Parle'),('3',3.1,'Station'),('9',5.8,'Dabbawala'),('EX',7.5,'Express Towers'),('12',9.65,'12th floor')];END=11.4
WD=[200,130,130,170,150];GAP=16
def chips(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0));k=sm((t-.05)/.4)*(1-sm((t-12.55)/.4))
    if k<=0:return im
    x=(W-sum(WD)-GAP*4)/2;y=1500+40*(1-k)
    for i,(c,t0,lab) in enumerate(CH):
        t1=CH[i+1][1] if i<4 else END;on=sm((t-t0)/.25);act=on*(1-sm((t-t1)/.25));fin=sm((t-END)/.3)
        g=np.array([16,20,24]);w=np.array([247,241,228]);r=np.array([206,12,20]);hot=max(act,fin);col=g*(1-on)+(w*(1-hot)+r*hot)*on;z=1+.10*act*(1+.5*np.sin(min(1,max(0,(t-t0)/.45))*np.pi))
        cx=x+WD[i]/2;cy=y+62;hw,hh=WD[i]/2*z,62*z;pill(im,(cx-hw,cy-hh,cx+hw,cy+hh),tuple(int(v) for v in col)+(int(150+100*on),),28)
        tc=(255,255,255,120) if on<.5 else ((255,255,255,255) if hot>.5 else (30,24,22,255));ImageDraw.Draw(im).text((cx,cy),c,font=font('Poppins-ExtraBold.ttf',int(64*z)),fill=tc,anchor='mm')
        if act>.02:
            f=font('Poppins-Bold.ttf',50);w2=f.getlength(lab)+64;yy=y-92+14*(1-act);q=Image.new('RGBA',(W,H),(0,0,0,0));pill(q,(W/2-w2/2,yy-42,W/2+w2/2,yy+42),(12,15,18,205),42);ImageDraw.Draw(q).text((W/2,yy+1),lab,font=f,fill=(255,255,255,255),anchor='mm');q.putalpha(q.split()[3].point(lambda v:int(v*act)));im.alpha_composite(q)
        x+=WD[i]+GAP
    if k<1:im.putalpha(im.split()[3].point(lambda v:int(v*k)))
    return im
def floorc(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0));k=sm((t-2.3)/.3)*(1-sm((t-5.95)/.3))
    if k>0:
        def q(x):x=max(0,min(1,x));return x*x*x*(x*(x*6-15)+10)
        n=1+int(round(11*q((t-2.2)/3.3)));pill(im,(W/2-105,1500,W/2+105,1650),(206,12,20,int(245*k)),36);ImageDraw.Draw(im).text((W/2,1577),str(n),font=font('Poppins-ExtraBold.ttf',96),fill=(255,255,255,int(255*k)),anchor='mm')
    return im
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);V=1-.26*np.clip(((xx/W-.5)**2*1.1+(yy/H-.5)**2*1.25)*2-.12,0,1)[...,None]
def over(a,im):
    o=np.asarray(im)[...,[2,1,0,3]].astype(np.float32);al=o[...,3:]/255;return a*(1-al)+o[...,:3]*al
def frame(i):
    s,f,t,n=TL[i];p=f'{FR}{s}/{f:04d}.jpg';a=cv2.imread(p)
    if a is None:raise SystemExit('missing '+p)
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);b=cv2.GaussianBlur(a,(0,0),1.6);a=np.clip(a+.55*(a-b),0,255)
    sml=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(np.clip(sml-198,0,255),(0,0),11);a=a+cv2.resize(g,(W,H))*(.75 if s=='s10' else .45)
    lt=abs(t);z=1.
    if s!='s2' and i>0:z=1+.07*(1-sm(lt/.32))
    if t<0:z=1.0+.05*(1-sm(lt/.2))
    if z>1.0005:a=cv2.warpAffine(a,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    a=a*V
    if s=='s3' and t<.33: # melt out of the lid close-up
        q=cv2.resize(cv2.imread(f'{FR}s2/0143.jpg'),(W,H)).astype(np.float32)*V;k=sm(t/.33);a=q*(1-k)+a*k
    if s=='s10' and t<.45:a=a*sm(t/.45+.12)
    r=np.random.default_rng(i);a=a+r.normal(0,1.5,(H,W,1)).astype(np.float32)
    if s=='s3' and t>=0:a=over(a,chips(t))
    if s=='s8' and t>=0:a=over(a,floorc(t))
    a=over(a,base);return np.clip(a,0,255).astype(np.uint8)
if __name__=='__main__':
    if '--still' in sys.argv:
        k=sys.argv.index('--still');o=sys.argv[k+2];os.makedirs(o,exist_ok=True)
        for t in sys.argv[k+1].split(','):cv2.imwrite(f'{o}/{float(t):05.1f}.jpg',frame(int(float(t)*FPS)))
        sys.exit()
    a,b=0,len(TL)
    if '--sec' in sys.argv:k=sys.argv.index('--sec');a,b=[int(float(x)*FPS) for x in sys.argv[k+1:k+3]]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for fr in P.imap(frame,range(a,b),chunksize=4):p.stdin.write(fr.tobytes())
    p.stdin.close();sys.exit(p.wait())
