"""Joins between shots. Each join lasts 18 frames (7 before the cut, 11 after) and carries the camera's movement across it.
The 8 tail frames of the outgoing shot and the first frames of the incoming one are re-timed with optical flow, so neither ever freezes."""
import numpy as np,cv2
PRE,POST=7,11;D=PRE+POST
# push/pull: fly in or out | left,right,up,down: the way the camera swings | cloud: through a cloud bank | match: same camera on both sides, near: the same with a small size difference | glow: through golden light
JOIN=dict(s02='cloud',s03='push',s04='push',s05='right',sc='cloud',sp='right',sb='left',s06='pull',s06b='push',s07='cloud',s08='cloud',s09='pull',s10='push',s10b='down',s11='up',sm='push',s12a='right',
  s12='up',s13='cloud',s13b='push',mk='glow',sq='right',sqd='pull',gt='up',gn='push',si1='near',si2='match',s13c='glow',sl='glow',sd='left',sn1='up',sn2='push',s13e='glow')
out_t=lambda u:u*D-.00926*(u*D)**2            # frames advanced in the outgoing shot, easing into its tail
in_t=lambda u:.111*(u*D)+.0247*(u*D)**2       # frames advanced in the incoming shot, gathering speed from rest
E=lambda u:(lambda u:u*u*u*(6*u*u-15*u+10))(np.clip(u,0,1))
def between(a,b,w):
    """frame between a and b (0..1) along the optical flow"""
    if w<.02:return a
    if w>.98:return b
    H,W=a.shape[:2];q=270/W;g=lambda x:(np.clip(cv2.cvtColor(cv2.resize(x,None,fx=q,fy=q,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY),0,1)*255).astype('u1');ga,gb=g(a),g(b)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);up=lambda f:cv2.resize(f,(W,H))/q;f=up(d.calc(ga,gb,None)).astype('f4');r=up(d.calc(gb,ga,None)).astype('f4');y,x=np.mgrid[0:H,0:W].astype('f4')
    A=cv2.remap(a,x-f[...,0]*w,y-f[...,1]*w,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);B=cv2.remap(b,x-r[...,0]*(1-w),y-r[...,1]*(1-w),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);return A*(1-w)+B*w
def at(get,f): i=int(np.floor(f+1e-6));w=f-i;return get(i) if w<.02 else between(get(i),get(i+1),w)
def moved(x,M,n):
    """average of the image under n transforms: true motion blur of the move"""
    H,W=x.shape[:2];o=0
    for m in M: o=o+cv2.warpAffine(x,np.float32([[m[0],0,W/2*(1-m[0])+m[1]*W],[0,m[0],H/2*(1-m[0])+m[2]*H]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return o/len(M)
def slide(a,b,dx,dy,T):
    """one continuous swing: b sits right beside a, the camera pans across both, with real motion blur and a soft seam"""
    H,W=a.shape[:2];o=0;y,x=np.mgrid[0:H,0:W].astype('f4')
    for e in T:
        A=cv2.warpAffine(a,np.float32([[1,0,dx*e*W],[0,1,dy*e*H]]),(W,H),borderMode=cv2.BORDER_REFLECT);B=cv2.warpAffine(b,np.float32([[1,0,-dx*(1-e)*W],[0,1,-dy*(1-e)*H]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        q=(e-(x/W if dx>0 else 1-x/W)) if dx else (e-(y/H if dy>0 else 1-y/H));h=.16*np.sin(np.pi*e)+1e-3;m=np.clip(q/h+.5,0,1)[...,None];m=m*m*(3-2*m);o=o+A*(1-m)+B*m
    return o/len(T)
def join(kind,ga,na,gb,u):
    """ga/gb: graded frame getters (1-based), na: length of the outgoing shot, u 0..1 through the join"""
    a=at(ga,na-PRE+out_t(u));b=at(gb,1+in_t(u)) if kind!='none' else None
    if kind=='match': k=E(u);return a*(1-k)+b*k
    amt=.95 if kind in('push','pull') else .20 if kind=='near' else .30;sg=-1 if kind=='pull' else 1
    v=(E(u+.5/D)-E(u-.5/D));n=int(np.clip(6+v*(150 if kind in('push','pull') else 190),6,26)) if v>.004 else 1;T=[E(u+(j/(max(n-1,1))-.5)/D) for j in range(n)] if n>1 else [E(u)]
    if kind in('left','right','up','down'): dx,dy=dict(left=(1,0),right=(-1,0),up=(0,1),down=(0,-1))[kind];return slide(a,b,dx,dy,T)
    A=[(np.exp(sg*amt*e),0,0) for e in T];B=[(np.exp(-sg*min(amt,.6)*(1-e)),0,0) for e in T]
    k=np.clip((E(u)-.22)/.56,0,1);k=k*k*(3-2*k);o=0
    if k<1:o=o+moved(a,A,n)*(1-k)
    if k>0:o=o+moved(b,B,n)*k
    if kind=='glow':
        H,W=o.shape[:2];y,x=np.mgrid[0:H,0:W].astype('f4');r=np.hypot((x/W-.5)*.9,(y/H-.45));g=np.sin(np.pi*np.clip(u,0,1))**2;L=np.clip(g*1.25-r*1.0*(1.2-.7*g),0,.74)[...,None]*np.array((.56,.84,1.),'f4');o=1-(1-np.clip(o,0,1))*(1-L)
    return o
