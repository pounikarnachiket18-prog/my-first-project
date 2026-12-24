"""CC0 surface scans from Poly Haven (polyhaven.com/license). Usage: fetch_textures.py id[:res] ..."""
import json, sys, os, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')
def get(u): return U.urlopen(U.Request(u, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=50).read()
def one(a):
    i, res = (a.split(':')+['1k'])[:2]; j = json.loads(get(f'https://api.polyhaven.com/files/{i}')); out = []
    if 'hdri' in j: maps = {'hdr': j['hdri'][res]['hdr']['url']}
    else: maps = {t: j[k][res]['jpg']['url'] for t, k in (('col', 'Diffuse'), ('nor', 'nor_gl'), ('rough', 'Rough'), ('disp', 'Displacement')) if k in j}
    for t, u in maps.items():
        p = f'{D}/{i}_{t}.{u.rsplit(".", 1)[1]}'
        if not os.path.exists(p): b = get(u); open(p, 'wb').write(b)
        out.append((t, os.path.getsize(p)//1024))
    return i, out
if __name__ == '__main__':
    with ThreadPoolExecutor(6) as ex:
        for a, f in [(a, ex.submit(one, a)) for a in sys.argv[1:]]:
            try: print(f.result())
            except Exception as e: print(a, 'FAILED', repr(e)[:120])
