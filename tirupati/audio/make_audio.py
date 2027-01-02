"""Original soundtrack + sound design, fully synthesised (no samples, no existing recordings). Timed to the cut list in blender/shots.py"""
import numpy as np,re,os,sys
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
from scipy.io import wavfile
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; R=np.random.default_rng(7)
SH=eval(re.search(r'SHOTS=(\[.*?\])\n',open(H+'/../blender/shots.py').read()).group(1)); t0=0;T={}
for n,f in SH: T[n]=(t0/30,(t0+f)/30); t0+=f
DUR=t0/30; N=int(DUR*SR)+SR*2; 
def bus(): return np.zeros((N,2))
def tt(d): return np.arange(int(d*SR))/SR
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; 
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    b[i:i+len(x)]+=x*g
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def env(pts): return np.interp(np.arange(N)/SR,*zip(*pts))[:,None]
def at(n,f=0.): a,b=T[n]; return a+(b-a)*f
SA=146.83; SC=[0,2,4,7,9]                          # Sa = D; Mohanam: S R2 G3 P D2
def hz(deg,oc=0): o,k=divmod(deg,5); return SA*2**((SC[k]+12*(o+oc))/12)
# ---- instruments
def tanpura(f,d=5.):
    t=tt(d);x=np.zeros_like(t)
    for h in range(1,26): x+=np.sin(2*np.pi*f*h*t*(1+.00002*h*h)+R.uniform(0,6))*np.exp(-t*(.45+.05*h))*(h**-.75)*(1-np.exp(-t*(30/(1+.35*h))))*(1+.5*np.sin(2*np.pi*(.25+.09*h)*t))
    return x*.12
def flute(seq,d_total):
    """seq [(start,dur,deg)] legato with gamaka slides, breath and vibrato"""
    n=int(d_total*SR);f=np.zeros(n);a=np.zeros(n);last=None
    for s,d,g in seq:
        i,j=int(s*SR),min(n,int((s+d)*SR));
        if j<=i: continue
        t=np.arange(j-i)/SR;fr=hz(g,1);c=np.full(j-i,fr)
        if last and s-last[1]<.12: k=np.exp(-t/.045);c=fr*(last[0]/fr)**k
        else: c=fr*2**(-.9/12*np.exp(-t/.05))
        c*=2**(.22/12*np.sin(2*np.pi*5.1*t)*np.clip((t-.35)/.6,0,1)); f[i:j]=c; e=np.clip(t/.07,0,1)*np.clip((d-t)/.10,0,1)*(.75+.25*np.sin(np.pi*np.clip(t/d,0,1))); a[i:j]=np.maximum(a[i:j],e); last=(fr,s+d)
    f[f==0]=SA*2; ph=2*np.pi*np.cumsum(f)/SR; x=np.sin(ph)+.32*np.sin(2*ph+.4)+.12*np.sin(3*ph)+.05*np.sin(4*ph); br=bp(R.normal(size=n),1200,6000)*.10; return lp(x+br,5200)*lp(a,18,1)*.30
def pluck(f,d=2.2,br=.5,g=1.):
    p=SR/f;n=int(d*SR);k=int(p);b=R.uniform(-1,1,k);b=np.convolve(b,np.ones(3)/3,'same')-np.roll(b,int(k*.18))*.6; out=np.zeros(n);buf=b.copy()
    reps=n//k+1; Y=[]
    for _ in range(reps): Y.append(buf.copy());buf=.997*((1-br*.5)*buf+br*.5*np.roll(buf,1))
    x=np.concatenate(Y)[:n]; t=np.arange(n)/SR; return x*np.exp(-t*1.1)*np.clip((d-t)/.1,0,1)*.28*g
def bell(f,d=6.,hard=1.):
    t=tt(d);x=0
    for r,a,k in((.5,.5,.35),(1,1,.55),(1.19,.55,.8),(1.5,.4,1.),(2.,.7,1.2),(2.52,.35,1.8),(3.01,.3,2.3),(4.1,.22,3.3),(5.4,.15,4.5)): x=x+a*np.sin(2*np.pi*f*r*t+r)*np.exp(-t*k)*hard**(r>2)
    return x*np.clip(t/.002,0,1)*.13
def hand(f,d=1.2): # small ritual hand bell
    return bell(f,d,1.3)*np.exp(-tt(d)*3)
def mrid(k,v=1.):
    if k=='thom': t=tt(.55);x=np.sin(2*np.pi*(66*t+10*np.exp(-t*26)*-.12)+0)*np.exp(-t*7.5)*1.1+np.sin(2*np.pi*132*t)*np.exp(-t*13)*.25
    elif k=='nam': t=tt(.35);x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((293.7,.5,13),(587,.45,16),(881,.25,22)))
    elif k=='dhin': t=tt(.5);x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((73,.9,8),(293.7,.45,12),(587,.3,15)))
    else: t=tt(.10);x=bp(R.normal(size=len(t)),900,4200)*np.exp(-t*55)*1.3+np.sin(2*np.pi*330*t)*np.exp(-t*50)*.3
    x=x.copy();n=min(len(x),240);x[:n]+=R.normal(size=n)*np.linspace(.25,0,n); return x*.55*v
def strings(f,d,bright=1800,a=1.2,r=1.5):
    t=tt(d);o=np.zeros((len(t),2))
    for v in range(6):
        ff=f*2**(R.normal(0,5)/1200);ph=(ff*t+R.random()+.0009*np.sin(2*np.pi*R.uniform(4.6,5.8)*t+v)*ff/5)%1; s=2*ph-1; p=R.uniform(-.7,.7); o+=np.stack([s*(1-p)/2,s*(1+p)/2],1)
    return lp(o,bright,2)*(np.clip(t/a,0,1)*np.clip((d-t)/r,0,1))[:,None]*.055
def choir(f,d):
    t=tt(d);x=0
    for v in range(5): ff=f*2**(R.normal(0,7)/1200); ph=2*np.pi*ff*t+.5*np.sin(2*np.pi*5*t+v); x=x+sum(np.sin(ph*h)/h**1.1 for h in range(1,12))
    return (bp(x,350,900)*1.+bp(x,1000,1350)*.5)*np.clip(t/1.4,0,1)*np.clip((d-t)/1.6,0,1)*.05
def conch(d=3.2):
    t=tt(d);f=SA*2*(1-.06*np.exp(-t/.18));ph=2*np.pi*np.cumsum(f)/SR; x=np.sin(ph)+.5*np.sin(2*ph)+.28*np.sin(3*ph)+.12*np.sin(4*ph); return lp(x+R.normal(size=len(t))*.05,1500)*np.clip(t/.35,0,1)*np.clip((d-t)/.9,0,1)*.16
# ---- music
mus,dry=bus(),bus()
for k in np.arange(0,DUR-2,4.6):
    for j,f in enumerate((SA*.75,SA,SA,SA/2)): put(mus,tanpura(f),k+j*1.15,.42,(-.3,.3,.1,-.1)[j])
def phrase(s,notes,g=.5,pan=.1):
    q=[];c=0
    for d,n in notes:
        if n is not None:q.append((c,d*.97,n))
        c+=d
    put(mus,flute(q,c+.3),s,g,pan)
phrase(.9,[(1.3,2),(.45,3),(1.5,4),(.35,3),(.35,2),(1.6,1),(.5,None),(.8,0),(.4,1),(2.0,2)])
phrase(at('s03')+.3,[(.5,2),(.5,3),(1.4,5),(.3,4),(.3,3),(1.3,4),(.4,3),(.4,2),(1.9,3)],.42)
phrase(at('s05')+.4,[(.9,5),(.3,6),(.9,7),(.3,6),(.5,5),(.3,4),(1.6,5)],.42)
phrase(at('s07')+.3,[(1.2,4),(.4,3),(1.9,2),(.4,1),(.4,2),(2.3,0),(.5,None),(.7,1),(.4,2),(1.8,3)],.46)
phrase(at('s10')+.4,[(.8,3),(.4,4),(1.6,5),(.35,6),(.35,5),(1.8,4),(.4,3),(.4,4),(2.4,5)],.46)
phrase(at('s11')+.5,[(.5,4),(.5,5),(1.2,7),(.3,6),(.3,5),(1.8,6),(.3,5),(.3,4),(1.5,5)],.42)
BT=60/92; B0=at('s02')                                         # tala grid starts with the street
pat=[0,2,4,2,5,4,2,3, 4,5,7,5,6,5,4,2, 3,4,5,4,7,6,5,4, 2,4,3,2,1,2,0,None]
k=0;t=B0
while t<at('s13'):
    quiet=at('s07')<t<at('s09') or at('s10')<t<at('s11')-1
    n=pat[k%32]
    if n is not None and not(quiet and k%4): put(mus,pluck(hz(n,0),2.4,.55),t,.50 if not quiet else .36,-.35+.1*(k%3)); 
    if k%8==0: put(mus,pluck(hz(0,-1),3.,.7),t,.55,-.2)
    k+=1;t+=BT/2
bar=['dhin',None,'ta','nam','thom','ta','nam',None,'dhin','ta','nam','ta','thom','nam','ta','nam']
k=0;t=B0
while t<at('s13')+.05:
    lvl=0
    if at('s02')<=t<at('s03'): lvl=.34
    elif at('s04')<=t<at('s05'): lvl=.34
    elif at('s05')<=t<at('s07'): lvl=.62
    elif at('s09')<=t<at('s10'): lvl=.60
    elif at('s11',.35)<=t: lvl=.66+.34*np.clip((t-at('s11',.35))/(at('s13')-at('s11',.35)),0,1)
    b=bar[k%16]
    if lvl and b: put(dry,mrid(b,lvl*(1. if k%8==0 else .75)*R.uniform(.85,1.05)),t,.85,.12 if b in('ta','nam') else -.08)
    if lvl>.58 and k%2==1 and R.random()<.55: put(dry,mrid('ta',lvl*.4),t+BT/8,.7,.2)
    if lvl>.58 and k%8==4: put(dry,hand(2350,.5),t,.10,.4)
    k+=1;t+=BT/4
def pad(s,e,degs,g,br=1500):
    for d,o in degs: put(mus,strings(hz(d,o),e-s+1.2,br),s-.4,g)
pad(at('s05'),at('s06',.5),[(0,-1),(3,-1),(2,0)],.42);pad(at('s06',.5),at('s07'),[(4,-2),(2,-1),(0,0)],.45)
pad(at('s09'),at('s10'),[(0,-1),(3,-1),(0,0),(2,0)],.50);pad(at('s10'),at('s10b'),[(4,-2),(0,0),(2,0)],.32,1100);pad(at('s10b'),at('s11',.35),[(3,-2),(1,0),(3,0)],.34)
pad(at('s11',.35),at('s12'),[(0,-1),(3,-1),(2,0),(3,0)],.55,2000);pad(at('s12'),at('s13'),[(3,-2),(3,-1),(1,0),(4,0),(1,1)],.66,2600)
s=at('s13');e=at('sl')+.3
pad(s,s+4.1,[(0,-2),(0,-1),(3,-1),(0,0),(2,0),(3,0)],.70,2800);pad(s+4.1,s+6.2,[(4,-2),(2,-1),(0,0),(4,0)],.64,2600);pad(s+6.2,e,[(0,-2),(0,-1),(3,-1),(0,0),(2,0),(0,1)],.78,3200)
for d,o,a,b in((0,0,s,s+4),(3,0,s,s+4),(2,0,s+4.1,s+6.2),(0,1,s+6.2,e),(3,0,s+6.2,e),(2,0,s+6.2,e)): put(mus,choir(hz(d,o),b-a+1),a,.9,0)
phrase(s+.8,[(1.4,5),(.5,6),(1.3,7),(.45,6),(.45,5),(1.3,6),(.4,7),(.4,8),(3.2,7)],.60,0)
put(mus,conch(),s-.35,.75,-.15)
for a,f,g in((at('s02')+.1,392,.30),(at('s08')+.3,330,.22),(s,220,.95),(s+.02,293.7,.7),(s+2.05,220,.5),(s+4.1,261.6*.99,.6),(s+6.2,220,.95),(s+6.22,329.6,.55),(s+8.3,220,.42)): put(mus,bell(f),a,g,R.uniform(-.3,.3))
for k in range(26): put(mus,hand(R.choice([2093,2489,2794]),.9),s+.1+k*.17+R.uniform(0,.03),.16*np.exp(-k*.05),R.uniform(-.6,.6))
for a in(s,s+2.05,s+4.1,s+6.2): put(dry,mrid('thom',1.5),a,1.1);put(dry,lp(mrid('thom',1.8),90),a+.01,1.2)
k=0;t=s
while t<e-.5:
    b=bar[k%16]
    if b and not at('si1',.5)<t<at('s13c')-.1: put(dry,mrid(b,.62),t,.7,.1)
    k+=1;t+=2.05/8
for k in range(14): put(dry,mrid('dhin' if k%2 else 'thom',.3+.05*k),s-14*.085+k*.085,.7)
# inside the temple: drum stops, low voices, conch, then the aarti bell while the camera rests before the Lord
a_=at('si2');b_=at('s13c')
for d,o,g in((0,-1,.9),(3,-1,.6),(0,0,.55)): put(mus,choir(hz(d,o),b_-a_+1),a_-.3,g,0)
pad(a_-.2,b_,[(0,-2),(0,-1),(3,-1)],.55,1200);put(mus,conch(),at('si2',.30),.55,.1)
for q in range(4): put(mus,bell(220),a_+.1+q*(b_-a_)/4,.5)
t=at('si2',.46)
while t<at('si2',.84): put(mus,bell(1180,),t,.085*np.sin(np.pi*np.clip((t-at('si2',.46))/(at('si2',.84)-at('si2',.46)),0,1)),.25);put(mus,hand(1760,.9),t,.10,-.25);t+=.23
phrase(at('si2',.50),[(1.3,7),(.5,8),(1.6,7),(.6,6),(1.4,5)],.45,0)
# pilgrims leaving the check post: bells and hand cymbals with the walk
for q in range(9): put(mus,hand(1560 if q%2 else 1760,.8),at('sp',.06)+q*.52,.08,.3*(-1)**q)
put(mus,bell(330),at('sp',.62),.35)
# laddu and annaprasadam: warm, lighter groove, then the last swell on the final frame
k=0;t=at('sl')
while t<at('gt')-.1:
    n=pat[k%32]
    if n is not None: put(mus,pluck(hz(n,0),2.4,.55),t,.52,-.35+.1*(k%3))
    if k%8==0: put(mus,pluck(hz(0,-1),3.,.7),t,.55,-.2)
    for q in(0,1):
        b=bar[(k*2+q)%16]
        if b: put(dry,mrid(b,.50*(1. if k%4==0 and q==0 else .72)),t+q*BT/4,.8,.1)
    k+=1;t+=BT/2
pad(at('sl'),at('sd'),[(3,-2),(3,-1),(0,0),(4,0)],.46,1900);pad(at('sd'),at('gt'),[(4,-2),(4,-1),(1,0),(2,0)],.52,2200)
# the sun in the gopuram: one rising bell as it enters each window, a held breath, then the night opens out
pad(at('gt')-.2,at('gn'),[(0,-2),(0,-1),(3,-1),(0,0)],.50,1300)
for q,u in enumerate(np.linspace(.10,.65,8)): f_=hz(q%5,q//5);put(mus,bell(f_*2),at('gt',u),.34,(-.3 if q%2 else .3));put(mus,pluck(f_,2.6,.6),at('gt',u),.5)
t=at('gt');k=0
while t<at('gt',.70): put(mus,hand(2637,.25),t,.030,(-.5 if k%2 else .5));t+=.17;k+=1
put(mus,conch(),at('gt',.72),.45,.1)
for d,o in((0,0),(3,0),(2,0)): put(mus,choir(hz(d,o),at('sn1')-at('gn')+.6),at('gn',.06),.42,0)
pad(at('gn'),at('sn1'),[(3,-2),(3,-1),(0,0),(2,0)],.62,2300);phrase(at('gn',.18),[(1.1,2),(.5,3),(1.2,4),(.5,5),(1.4,7)],.46,0);put(mus,bell(220),at('gn')+.05,.5)
# festival market: nadaswaram-like reed over a quick drum, then children crying for toys as the camera rests at the shop
k=0;t=at('mk')
while t<at('s12a')-.1:
    b=bar[k%16]
    if b: put(dry,mrid(b,.62 if k%4==0 else .45),t,.8,.1)
    if k%4==2: put(mus,hand(2100,.25),t,.09,.3)
    k+=1;t+=BT/4
phrase(at('mk',.02),[(.6,7),(.3,8),(.6,9),(.3,8),(.6,7),(.3,6),(.9,7)],.5,0);phrase(at('mk',.80),[(.3,7),(.3,8),(.9,9)],.5,0)
def cry(f0,d,seed):
    q=np.random.default_rng(seed);x=tt(d);u=x/d;f=f0*(.86+.30*np.sin(np.pi*u**.7)-.10*u)*(1+.022*np.sin(2*np.pi*(6.2+q.random())*x)+.006*np.cumsum(q.normal(size=len(x)))/np.sqrt(len(x)));ph=2*np.pi*np.cumsum(f)/SR;o=sum(np.sin(h*ph+q.random()*6)/h**.75 for h in range(1,15))
    y=bp(o[:,None],780+120*q.random(),1350)*1.2+bp(o[:,None],2400,3500)*.55+bp(q.normal(size=(len(x),1)),1500,5000)*.10
    return (y[:,0] if y.ndim>1 else y)*np.clip(u/.10,0,1)*np.clip((1-u)/.22,0,1)*.30
q_=np.random.default_rng(8)
for c_,(f0,pn,g) in enumerate(((430,.35,.20),(520,.6,.14),(470,-.5,.09))):
    t=at('mk',.30)+c_*.5
    while t<at('mk',.84): d=q_.uniform(.55,1.15);e=np.sin(np.pi*np.clip((t-at('mk',.26))/(at('mk',.90)-at('mk',.26)),0,1));put(mus,cry(f0*q_.uniform(.94,1.07),d,int(t*100)),t,g*e,pn);t+=d+q_.uniform(.18,.55)
# fireworks: soft distant thuds and crackle at night
for a_,b_ in(('gn','sn1'),('sn1','sn2'),('sn2','s13e')):
    t=at(a_)+.5
    while t<at(b_)-.3: x=tt(.7);put(mus,lp(R.normal(size=(len(x),1))*np.exp(-x*9)[:,None],170)[:,0]*2.2,t,.16,R.uniform(-.7,.7));x=tt(.5);put(mus,(R.normal(size=len(x))*(R.random(len(x))<.012))*np.exp(-x*4),t+.25,.05,R.uniform(-.7,.7));t+=R.uniform(.45,1.1)
# night: still, deep strings and single bells, then the drum returns under the lit gopuram
pad(at('sn1')-.2,at('sn2'),[(0,-2),(0,-1),(2,0),(4,0)],.62,1500);pad(at('sn2'),at('s13e'),[(3,-2),(3,-1),(0,0),(2,0),(0,1)],.66,2200)
phrase(at('sn1')+.6,[(1.2,4),(.5,5),(1.2,7),(.5,6),(1.6,5)],.50,0)
for k in range(int((at('s13e')-at('sn1'))/1.15)): put(mus,bell([440,523.3,659.3,784][(k*3)%4]),at('sn1')+.2+k*1.15,.16,[-.5,.4][k%2])
put(mus,bell(220),at('sn1')+.05,.6);put(mus,bell(220),at('sn2')+.05,.6)
k=0;t=at('sn2')+.4
while t<at('s13e')-.1:
    b=bar[k%16]
    if b: put(dry,mrid(b,.30+.45*(t-at('sn2'))/(at('s13e')-at('sn2'))),t,.8,.1)
    k+=1;t+=BT/4
q_=at('s13e');pad(q_,DUR,[(0,-2),(0,-1),(3,-1),(0,0),(2,0),(3,0),(0,1)],.80,3200)
for d,o in((0,0),(3,0),(2,0),(0,1)): put(mus,choir(hz(d,o),DUR-q_+1),q_,.9,0)
put(mus,conch(),q_-.3,.6,.1)
for a,f,g in((q_,220,1.),(q_+.02,329.6,.6),(q_+2.05,220,.5),(q_+4.1,261.6*.99,.4)): put(mus,bell(f),a,g,R.uniform(-.3,.3))
for k in range(20): put(mus,hand(R.choice([2093,2489,2794]),.9),q_+.1+k*.17,.14*np.exp(-k*.05),R.uniform(-.6,.6))
for a in(q_,q_+2.05): put(dry,mrid('thom',1.5),a,1.1);put(dry,lp(mrid('thom',1.8),90),a+.01,1.2)
clk=np.zeros((N,2))
for _ in range(46):      # steel tumblers and ladles in the dining hall
    f=R.uniform(2600,5200);x=tt(.16);put(clk,(np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.52*x))*np.exp(-x*46),R.uniform(*T['sd']),R.uniform(.01,.035),R.uniform(-.8,.8))
# ---- ambience and effects
crk=np.zeros((N,2))      # night crickets
for q in range(5):
    t=at('gn');f=R.uniform(3900,4900);pn=R.uniform(-.9,.9)
    while t<at('sn2')+1.: x=tt(.10);put(crk,np.sin(2*np.pi*f*x)*np.abs(np.sin(2*np.pi*31*x))*np.sin(np.pi*x/.10),t,.016,pn);t+=R.uniform(.22,.42)
amb=bus();no=lambda:R.normal(size=(N,2))
fade=.8
def gate(segs): 
    p=[(0,0)]
    for a,b,g in segs: p+=[(max(a-fade/2,0),p[-1][1] if 0 else 0),(a+fade/2,g),(b-fade/2,g),(b+fade/2,0)]
    x=np.arange(N)/SR;o=np.zeros(N)
    for a,b,g in segs:o=np.maximum(o,g*np.clip((x-a+fade/2)/fade,0,1)*np.clip((b+fade/2-x)/fade,0,1))
    return o[:,None]
w=bp(no(),90,750);sl=lp(R.normal(size=(N,1)),.35,1);sl/=np.abs(sl).max();amb+=w*(.65+.6*sl)*gate([(*T['s01'],.50),(*T['s03'],.24),(*T['s05'],.34),(*T['s06'],.26),(*T['s07'],.50),(*T['s08'],.30),(*T['s09'],.34),(*T['s11'],.30),(*T['s12'],.1),(T['s13'][0],DUR,.12),(*T['s06b'],.28),(*T['s12a'],.14)])
for _ in range(95):   # birds
    a=R.choice(['s01','s03','s04','s05','s07','s07','s08','s08','s10','s11']);t=R.uniform(*T[a]);f=R.uniform(2300,4600);pn=R.uniform(-.9,.9);g=R.uniform(.012,.04)
    for k in range(int(R.integers(2,6))): d=R.uniform(.05,.13);x=tt(d);ff=f*(1+R.uniform(-.12,.2)*x/d+.03*np.sin(2*np.pi*38*x));put(amb,np.sin(2*np.pi*np.cumsum(ff)/SR)*np.sin(np.pi*x/d)**1.5,t,g,pn);t+=d+R.uniform(.03,.09)
mur=np.zeros((N,2))    # crowd murmur: many formant bursts
for _ in range(2300):
    seg=[('s02',1.),('s04',.35),('s10b',.5),('s12',1.3),('s13',.8),('s13b',1.3),('s12a',.5),('sm',.8),('sl',1.2),('sd',1.5),('sn1',.35),('sn2',.9),('sp',1.5),('sq',1.3),('sqd',1.4),('gt',.5),('gn',.5),('mk',2.)][R.choice(18,p=[.03,.04,.04,.08,.06,.08,.04,.05,.09,.10,.03,.05,.08,.06,.05,.02,.02,.08])];t=R.uniform(*T[seg[0]]);d=R.uniform(.12,.35);x=tt(d);f=R.uniform(105,250)*(1+R.uniform(-.1,.1)*x/d);src=sum(np.sin(2*np.pi*np.cumsum(f)/SR*h)/h for h in range(1,14));fo=R.uniform(350,900);put(mur,bp(src,fo*.8,fo*1.25,1)*np.sin(np.pi*x/d),t,.030*seg[1],R.uniform(-.9,.9))
amb+=mur*1.1+clk+crk
def step(stone=1): d=.13;x=tt(d);return (bp(R.normal(size=len(x)),240,1900)*np.exp(-x*42)*.8+np.sin(2*np.pi*88*x)*np.exp(-x*36)*.5)
for sh,den,g in(('s02',7,.05),('s04',0,.0),('s08',5,.10),('s12',9,.05),('s13',5,.03),('s13b',8,.05),('sp',11,.06),('sq',5,.04),('gt',5,.03)):
    a,b=T[sh]
    for _ in range(int((b-a)*den)): put(amb,step(),R.uniform(a,b),g*R.uniform(.5,1.2),R.uniform(-.7,.7))
for w_,(o,pn) in enumerate(((0.,-.5),(.27,.0),(.48,.5))):  # the three lead climbers, locked to stride 1.32 m / 0.62 m/s with the 2.05 phase gain
    t=T['s04'][0]+o
    while t<T['s04'][1]: put(amb,step(),t,.30*(1 if t<at('s04',.45) else .5),pn);t+=.52
eng=sum(np.sin(2*np.pi*(f*np.arange(N)/SR)+.9*np.sin(2*np.pi*3.1*np.arange(N)/SR+f))*a for f,a in((46,1),(92,.7),(138,.45),(184,.3),(231,.2)))[:,None]*np.ones((1,2)); amb+=(lp(eng,420)*.10+bp(no(),60,330)*.5)*env([(0,0),(at('s06',.20),0),(at('s06',.36),.7),(at('s06',.49),1.15),(at('s06',.66),.7),(at('s06',.85),.12),(at('s06b')-.05,.3),(at('s06b')+.15,1),(at('s06b',.45),1),(at('s06b',.9),.15),(at('s07'),0),(DUR+2,0)])*.75
# check post: idling queue, scanner beeps, a horn, the boom arm
idl=sum(np.sin(2*np.pi*f*np.arange(N)/SR+1.3*np.sin(2*np.pi*5.3*np.arange(N)/SR))*a for f,a in((38,1),(57,.6),(76,.5),(114,.3)))[:,None]*np.ones((1,2));amb+=(lp(idl,300)*.07+bp(no(),150,900)*.20)*gate([(*T['sc'],1.),(*T['sb'],.8)])
for f_,fr,g_ in((.50,1350,.05),(.56,1350,.05),(.62,1700,.06),(.69,1350,.05)): x=tt(.11);put(amb,np.sin(2*np.pi*fr*x)*np.sin(np.pi*x/.11)**.5,at('sc',f_),g_,-.35)
for q,f in((0,415),(.02,523)): x=tt(.32);put(amb,lp(np.sign(np.sin(2*np.pi*f*x))*np.sin(np.pi*x/.32)**.4,1800),at('sc',.17)+q,.035,.5)
for tt_,f in((at('s06',.47),392),(at('s06',.47)+.28,466)):  # bus horn, distant
    x=tt(.24);put(amb,lp(sum(np.sin(2*np.pi*f*h*x)/h for h in range(1,8)),2400)*np.clip(x/.02,0,1)*np.clip((.24-x)/.05,0,1),tt_,.045,.3)
fall=bp(no(),220,7500)*.5+bp(no(),60,300)*.9;amb+=fall*env([(0,0),(at('s10'),0),(at('s10',.35),.10),(at('s10',.7),.28),(at('s10b')-.1,.34),(at('s10b')+.25,.0),(DUR+2,0)])
sp=hp(no(),900)*.35+bp(no(),300,900)*.3;sm=lp(R.normal(size=(N,1)),14,1);sm=.7+.5*sm/np.abs(sm).max();amb+=sp*sm*env([(0,0),(at('s10b')-.2,0),(at('s10b')+.3,.26),(at('s11')-.2,.34),(at('s11')+.3,0),(DUR+2,0)])
def whoosh(d=1.1,lo=180,hi=2600):
    n=int(d*SR);x=R.normal(size=(n,2));k=np.linspace(0,1,n)[:,None];m=np.sin(np.pi*np.clip(k**1.5,0,1))**2.2; return (bp(x,lo,hi*.45)*(1-k)+bp(x,lo*2.5,hi)*k)*m
wh=bus()
for i,(n,_) in enumerate(SH[1:]):
    put(wh,whoosh(1.1 if n not in('s09','s13','s13e') else 1.7),T[n][0]-(.70 if n not in('s09','s13','s13e') else 1.1),.30 if n!='s08' else .15)
for n,f in(('sp',.42),('sb',.05),('sb',.70),('sc',.40),('sc',.80),('s06',.22),('s06',.8),('s11',.40),('s12',.35),('s07',.2)): put(wh,whoosh(1.3),at(n,f)-.7,.17)
# ---- mix
def rev(d,pre=.02): n=int(d*SR);x=R.normal(size=(n,2))*np.exp(-np.arange(n)/SR*6.9/d)[:,None];x=lp(hp(x,180),5200);x/=np.sqrt((x**2).sum(0));return np.r_[np.zeros((int(pre*SR),2)),x]
def conv(x,ir): return np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
hall=rev(3.4,.03);room=rev(1.1,.01)
music=mus*.80+conv(mus,hall)*.42+dry*.85+conv(dry,room)*.25+conv(dry,hall)*.10
music*=env([(0,0),(.6,.75),(at('s05'),.8),(at('s12'),.92),(at('s13'),1.05),(at('sl')-.2,1.0),(at('sl')+.5,.85),(at('s13e')-.3,.9),(at('s13e'),1.06),(DUR,1.0),(DUR+2,1)])
mix=music*.62+amb*.85+conv(amb,room)*.15+wh*.55
x=np.arange(N)/SR;mix*=(np.clip(x/.25,0,1)*np.clip((DUR-x)/1.9,0,1)**1.3)[:,None]; mix=hp(mix,32)
mix=mix[:int(DUR*SR)];rms=np.sqrt((mix**2).mean());mix=mix/rms*10**(-17.5/20);mix=np.tanh(mix*1.05)/1.05
pk=np.abs(mix).max();mix*=min(1,.89/pk);wavfile.write(H+'/soundtrack.wav',SR,(mix*32767).astype('i2'));print('dur',DUR,'peak',np.abs(mix).max().round(3),'rms',20*np.log10(np.sqrt((mix**2).mean())).round(1))
