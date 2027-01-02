"""CC0 Poly Haven materials (1k) + sky."""
import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/tex/')
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'film-build/1.0'}),timeout=60).read()
want=sys.argv[1:]
def one(a):
    res='1k'
    try: f=json.loads(g('https://api.polyhaven.com/files/'+a))
    except Exception as e: return a,'ERR',str(e)
    o=[]
    if 'hdri' in f:
        u=f['hdri']['2k']['hdr']['url']; open(D+a+'.hdr','wb').write(g(u)); return a,'hdr'
    for k,t in [('Diffuse','d'),('nor_gl','n'),('Rough','r')]:
        if k in f: open(D+f'{a}_{t}.jpg','wb').write(g(f[k][res]['jpg']['url'])); o.append(t)
    return a,o
for r in ThreadPoolExecutor(8).map(one,want): print(*r)
