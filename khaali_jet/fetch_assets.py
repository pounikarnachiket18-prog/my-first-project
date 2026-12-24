"""Downloads the CC0 Poly Haven assets used by the film."""
import json, os, urllib.request as u, concurrent.futures as cf
P = os.path.dirname(os.path.abspath(__file__)) + "/assets/"
def g(x): return u.urlopen(u.Request(x, headers={"User-Agent": "asset-fetch"}), timeout=100).read()
def j(a): return json.loads(g(f"https://api.polyhaven.com/files/{a}"))
def save(url, p):
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); d = g(url); open(p, 'wb').write(d)
def tex(a, res='2k'):
    f = j(a)
    for m, n in (('Diffuse', 'diff'), ('Rough', 'rough'), ('nor_gl', 'nor')):
        if m in f and res in f[m]: save(f[m][res]['jpg']['url'], P + f"tex/{a}_{n}.jpg")
def mod(a, res='1k'):
    f = j(a)['blend'][res]['blend']; save(f['url'], P + f"models/{a}/{a}.blend")
    for k, v in f['include'].items(): save(v['url'], P + f"models/{a}/{k}")
def hdr(a, res='4k'): save(j(a)['hdri'][res]['hdr']['url'], P + f"hdri/{a}.hdr")
J = [(tex, a) for a in ('snow_02', 'snow_field_aerial', 'rock_face_03', 'roof_slates_02', 'stacked_stone_wall', 'weathered_brown_planks', 'dark_wooden_planks', 'painted_plaster_wall', 'blue_plaster_weathered', 'stone_wall_04')]
J += [(mod, a) for a in ('fir_tree_01', 'fir_sapling_medium', 'wicker_basket_01', 'wooden_crate_01', 'brass_pot_01', 'namaqualand_boulder_02')] + [(hdr, 'kloofendal_48d_partly_cloudy_puresky')]
with cf.ThreadPoolExecutor(8) as e:
    for (fn, a), r in zip(J, [e.submit(f, a) for f, a in J]):
        try: r.result(); print('ok', a)
        except Exception as x: print('ERR', a, repr(x)[:120])
