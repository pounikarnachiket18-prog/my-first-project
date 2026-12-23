"""story order -> edit/src/timeline.json (frames at 24 fps). Part 1: this film's own story. Part 2: the reference reel's story beats."""
import re,json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=eval(re.search(r"^SHOTS=(dict\(.*?\)\))",open(R+"/blender/film.py").read(),re.M).group(1))
ORDER="dock hero asteroid strike breakup reentry fanout fall marine sealink pune ride crash dash zeromile delhi flee plumes match stadium turf pitch run  hook scale rewind skylab outback roof deorbit nemo night".split()
def table():
    t=0; o=[]
    for k in ORDER: n=round(S[k][1]*24)-round(S[k][0]*24); o.append([k,t,t+n]); t+=n
    return o
if __name__=="__main__": T=table(); json.dump(T,open(R+"/edit/src/timeline.json","w")); print(T[-1][2],"frames",round(T[-1][2]/24,1),"s"); print([(k,round(a/24,2)) for k,a,b in T])
