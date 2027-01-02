"""frames -> clean 1080x1920 master: Lanczos upscale, light grade, whip joins using the 8 tail frames of each shot. Usage: assemble.py [framesdir] [out.mp4] [step]"""
import sys,os,re,glob,subprocess,numpy as np,cv2
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));A=os.path.dirname(H); FR=sys.argv[1] if len(sys.argv)>1 else A+'/render'; OUT=sys.argv[2] if len(sys.argv)>2 else H+'/../../video/public/tirupati/master.mp4'; ST=int(sys.argv[3]) if len(sys.argv)>3 else 1
S=eval(re.search(r'SHOTS=(\[.*?\])\n',open(H+'/shots.py').read()).group(1)); W,HH=(1080,1920) if ST==1 else (540,960); J=8; AL=eval(re.search(r'ALIAS=(\{.*?\})',open(H+'/shots.py').read()).group(1))
def load(s,f):
    if s in AL: f+=AL[s][1]; s=AL[s][0]
    if ST>1: f=1+((f-1)//ST)*ST
    p=f'{FR}/{s}/{f:04d}.png'
    while not os.path.exists(p) and ST>1 and f>1: f-=ST; p=f'{FR}/{s}/{f:04d}.png'
    im=cv2.imread(p); assert im is not None,p
    return cv2.resize(im,(W,HH),interpolation=cv2.INTER_LANCZOS4).astype('f4')/255
yy,xx=np.mgrid[0:HH,0:W].astype('f4'); V=1-.10*np.clip(((xx/W-.5)**2*1.1+(yy/HH-.5)**2*1.5)*2.2-.25,0,1)[...,None]
TEMPLE=('s12','s12a','s13','s13b','s13c','s13e','si1','sn1','sn2','sq','sqd','gn')
WARM={'s01':(1.05,.985,.93),'s13':(1.01,1.,.985),'s11':(1.01,1.,.98)}
def grade(x,s):
    x=x*np.array(WARM.get(s,(1,1,1))[::-1],'f4'); x=np.clip(x,0,1); b=cv2.GaussianBlur(cv2.resize(np.clip(x-.72,0,1),(W//8,HH//8)),(0,0),9); x=x+cv2.resize(b,(W,HH))*(.55 if s[:2] in('sn','gn') else .30)        # soft bloom
    l=x.mean(-1,keepdims=True); mx,mn=x.max(-1,keepdims=True),x.min(-1,keepdims=True); x=l+(x-l)*(1.10+(.10 if s=='s01' else .34)*(1-np.clip((mx-mn)*1.8,0,1)))      # vibrance: lifts dull colours most, leaves strong ones alone; x=np.clip(x,0,1); x=x+.045*(1-x)**3*x**.5                               # open the deepest shadows a little
    if ST==1: x=x+(x-cv2.GaussianBlur(x,(0,0),1.3))*.38
    return np.clip(x*V,0,1)
_r=np.random.default_rng(9); NO=[cv2.resize(_r.random((a*2,a)).astype('f4'),(W*2,HH*2),interpolation=cv2.INTER_CUBIC) for a in(4,9,20,44)]
def smooth(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def clouds(x,t,z=None,full=.93):        # t 0..1: warm cloud bank parts from the centre; z: how far we have flown into it
    z=1.0+.55*t if z is None else z; M=np.float32([[1/z,0,W*(1-.5/z)],[0,1/z,HH*(1-.5/z)]]); n=0
    for q,(o,a) in enumerate(zip(NO,(.50,.27,.15,.08))): m=M.copy(); m[0,2]+=(40+q*22)*(z-1)/.55*W/1080; n=n+a*cv2.warpAffine(o,m,(W,HH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    d=np.abs(xx/W-.5)*1.5+np.abs(yy/HH-.47)*.55; al=smooth(.0,.30,n-.5+d*.55+.36-1.24*t)*(1-smooth(.72,1.,t)); sh=(.86+.22*(n-.35))[...,None]
    return x*(1-al[...,None]*full)+np.array((.84,.91,.97),'f4')*sh*al[...,None]*full
_p=np.random.default_rng(4); PT=[dict(x=_p.uniform(-.05,1.05),y=_p.uniform(-.95,1.),v=_p.uniform(.0030,.0052),s=_p.uniform(.006,.0125),ph=_p.uniform(0,6.3),w=_p.uniform(.05,.11),c=[(.12,.55,.96),(.10,.72,.98),(.30,.16,.80),(.88,.93,.96)][_p.choice(4,p=[.42,.28,.2,.1])]) for _ in range(64)]
def petals(x,f):        # marigold and rose petals drifting down over the final frame
    L=np.zeros((HH,W,4),'f4')
    for p in PT:
        py=p['y']+p['v']*f
        if not -.03<py<1.03: continue
        px=p['x']+.018*np.sin(p['ph']+p['w']*f*.6); a=p['ph']+p['w']*f; r=p['s']*W; sq=.25+.75*abs(np.cos(a*1.3)); c=(int(px*W*16),int(py*HH*16)); b=p['c']; l=.72+.28*np.sin(a*1.3)
        cv2.ellipse(L,c,(int(r*16),int(r*.62*sq*16)),np.degrees(a),0,360,(b[0]*l,b[1]*l,b[2]*l,1.),-1,cv2.LINE_AA,4)
    L=cv2.GaussianBlur(L,(0,0),W/1080*1.1); return x*(1-L[...,3:])+L[...,:3]
def fx(x,s,f):
    if s=='s13' and f<=84: x=clouds(x,(f-1)/84)
    if s=='gt':          # the sun blazes through the window: soft halo and rays round the bright disc
        m=(x.min(-1)>.80)*(np.abs(xx/W-.5)<.085)*np.clip((x.mean(-1)-.80)/.15,0,1); m=cv2.resize(m.astype('f4'),(W//6,HH//6),interpolation=cv2.INTER_AREA)
        if m.sum()>6:
            h,w=m.shape;M=cv2.moments(m);c=(M['m10']/M['m00'],M['m01']/M['m00']);ray=0
            for k in range(24): z=1+.075*k; ray=ray+cv2.warpAffine(m,np.float32([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]]),(w,h))*(1-k/24)**1.5
            L=cv2.GaussianBlur(m,(0,0),5)*.9+cv2.GaussianBlur(m,(0,0),22)*2.6+cv2.GaussianBlur(ray,(0,0),2)*.05; L=np.clip(cv2.resize(L,(W,HH)),0,.9)[...,None]*np.array((.42,.74,1.),'f4'); x=1-(1-np.clip(x,0,1))*(1-L)
    if s=='s13e' and f>14: x=petals(x,f-14)
    return x
import trans as TR
CI,CO=15,18         # cloud joins: frames to close before the cut, and to open after it (the temple reveal opens slower, in fx)
@lru_cache(maxsize=40)
def raw(s,f): return grade(load(s,f),s)
def frame(si,f):        # f 1-based inside the shot
    s,n=S[si]; get=lambda q:(lambda k:raw(q,int(k))); nx=S[si+1][0] if si<len(S)-1 else None; ki=TR.JOIN[s] if si else None; ko=TR.JOIN[nx] if nx else None
    if ki and ki!='cloud' and f<=TR.POST: x=TR.join(ki,get(S[si-1][0]),S[si-1][1],get(s),(TR.PRE+f)/TR.D)
    elif ko and ko!='cloud' and f>n-TR.PRE: x=TR.join(ko,get(s),n,get(nx),(f-n+TR.PRE)/TR.D)
    else:
        x=raw(s,f)
        if ki=='cloud' and f<=8: k=TR.E((f+1)/10); x=raw(S[si-1][0],S[si-1][1]+f)*(1-k)+x*k
    if ki=='cloud' and s!='s13' and f<=CO: t=(f/CO)**1.15; x=clouds(x,t,1+.9*t,.97)
    if ko=='cloud' and f>n-CI: t=(n-f+1)/CI; x=clouds(x,.94*t**.85,1-.34*t,.93 if nx=='s13' else .97)
    x=fx(x,s,f); return (np.clip(x,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    L=[(i,f) for i,(s,n) in enumerate(S) for f in range(1,n+1)]; os.makedirs(os.path.dirname(os.path.abspath(OUT)),exist_ok=True)
    P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HH}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','13' if ST==1 else '22','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    with ThreadPoolExecutor(4) as ex:
        for c in range(0,len(L),24):
            for im in ex.map(lambda q:frame(*q),L[c:c+24]): P.stdin.write(im.tobytes())
    P.stdin.close();sys.exit(P.wait())
