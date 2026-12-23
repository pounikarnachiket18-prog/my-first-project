"""Download the CC0 Poly Haven files used by the scenes into assets/ph/ (git-ignored)."""
import json, os, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'ph'); H = {'User-Agent': 'blender-asset-fetch/1.0'}
TEX = ['asphalt_02', 'dirt', 'brown_mud_leaves_01', 'plastered_wall_02', 'yellow_plaster', 'concrete_wall_006', 'bark_brown_02', 'worn_planks', 'forrest_ground_01', 'old_wood_floor']
HDR = ['autumn_field_puresky', 'kloofendal_28d_misty_puresky']; MOD = ['tree_small_02', 'island_tree_01', 'shrub_01', 'shrub_02', 'grass_medium_01']
def get(u, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); d = U.urlopen(U.Request(u, headers=H), timeout=120).read(); open(p + '.part', 'wb').write(d); os.replace(p + '.part', p)
def api(n): return json.load(U.urlopen(U.Request('https://api.polyhaven.com/files/' + n, headers=H), timeout=60))
def one(a):
    k, n = a
    try:
        f = api(n)
        if k == 't':
            for m, o in (('Diffuse', 'col'), ('Rough', 'rough'), ('nor_gl', 'nor')):
                if m in f: x = f[m].get('2k') or f[m]['1k']; get((x.get('jpg') or x['png'])['url'], f'{R}/tex/{n}_{o}.jpg')
        elif k == 'h': get(f['hdri']['2k']['hdr']['url'], f'{R}/hdri/{n}.hdr')
        else:
            b = f['blend']['1k']['blend']; get(b['url'], f'{R}/mod/{n}/{n}.blend')
            for p, q in b['include'].items(): get(q['url'], f'{R}/mod/{n}/{p}')
        return n + ' ok'
    except Exception as e: return f'{n} FAILED {e!r}'
if __name__ == '__main__':
    with ThreadPoolExecutor(8) as x: print('\n'.join(x.map(one, [('t', n) for n in TEX] + [('h', n) for n in HDR] + [('m', n) for n in MOD])))
