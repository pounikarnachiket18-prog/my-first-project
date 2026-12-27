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
    for k, v in f['include'].items():
        assert '..' not in k; save(v['url'], P + f"models/{a}/{k}")
def hdr(a, res='4k'): save(j(a)['hdri'][res]['hdr']['url'], P + f"hdri/{a}.hdr")
J = [(tex, a) for a in 'brown_mud_leaves_01 brown_mud forest_ground_04 leaves_forest_ground red_laterite_soil_stones aerial_mud_1 bark_willow bark_brown_02 mud_forest weathered_brown_planks corrugated_iron_02 grass_path_2 rock_face_03 mossy_rock'.split()]
J += [(mod, a) for a in 'fern_02 calathea_orbifolia_01 anthurium_botany_01 pachira_aquatica_01 shrub_02 shrub_03 shrub_04 nettle_plant periwinkle_plant weed_plant_02 root_cluster_01 dead_tree_trunk_02 grass_medium_02 jacaranda_tree'.split()] + [(hdr, 'kloofendal_48d_partly_cloudy_puresky')]
with cf.ThreadPoolExecutor(8) as e:
    for (fn, a), r in zip(J, [e.submit(f, a) for f, a in J]):
        try: r.result(); print('ok', a)
        except Exception as x: print('ERR', a, repr(x)[:120])
