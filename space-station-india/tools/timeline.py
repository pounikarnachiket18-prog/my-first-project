"""story order -> edit/src/timeline.json (frames at 24 fps). Part 1: this film's own story. Part 2: the reference reel's story beats."""
import re,json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=eval(re.search(r"^SHOTS=(dict\(.*?\)\))",open(R+"/blender/film.py").read(),re.M).group(1))
ORDER="dock hero asteroid strike breakup reentry fanout fall marine sealink pune ride crash dash zeromile delhi flee plumes match stadium turf pitch run  hook scale rewind skylab outback roof usdv deorbit push sea night".split()
# speed ramps: shot -> (seconds on screen, [(screen s, shot s) ...]). The docking races past and only catches its breath at contact
RAMP={"dock":(3.6,[(0,0),(.35,.9),(2.45,8.75),(2.95,9.75),(3.6,13.)]),"hero":(1.4,[(0,0),(1.4,3.6)])}
# part 2 is played slower so each spoken line sits on its own scene; the Florida room waits, then the roof goes at full speed
for _k,_T in dict(hook=6.2,scale=4.1,rewind=3.5,outback=6.3,night=9.4).items(): RAMP[_k]=(_T,[(0,0),(_T,(round(S[_k][1]*24)-round(S[_k][0]*24))/24)])
RAMP["roof"]=(5.9,[(0,0),(3.3,.75),(5.9,(round(S["roof"][1]*24)-round(S["roof"][0]*24))/24)])
RAMP["usdv"]=(2.4,[(0,0),(2.4,3.)]); RAMP["deorbit"]=(2.4,[(0,.65),(2.4,3.05)])
SLOW=["hook","scale","rewind","outback","roof","usdv","deorbit","night"]
def screen(k,u):
    """shot second -> screen second"""
    if k not in RAMP: return u
    Y,X=zip(*[(y,x) for x,y in RAMP[k][1]]); u=min(max(u,Y[0]),Y[-1]); return next(X[j]+(X[j+1]-X[j])*(u-Y[j])/(Y[j+1]-Y[j]) for j in range(len(Y)-1) if u<=Y[j+1]+1e-6)
def source(k,i):
    """film frame i of shot k -> the span of shot frames it covers"""
    if k not in RAMP: return i,i+1
    X,Y=zip(*RAMP[k][1]); g=lambda t:next(Y[j]+(Y[j+1]-Y[j])*(t-X[j])/(X[j+1]-X[j]) for j in range(len(X)-1) if t<=X[j+1]+1e-6); T=RAMP[k][0]; a,b=(round(g(min(T,u/24))*24,3) for u in(i,i+1)); return a,b
def table():
    t=0; o=[]
    for k in ORDER: n=round(RAMP[k][0]*24) if k in RAMP else round(S[k][1]*24)-round(S[k][0]*24); o.append([k,t,t+n]); t+=n
    return o
if __name__=="__main__": T=table(); json.dump(T,open(R+"/edit/src/timeline.json","w")); print(T[-1][2],"frames",round(T[-1][2]/24,1),"s"); print([(k,round(a/24,2)) for k,a,b in T])
