"""Download CC0 Poly Haven assets. usage: fetch_assets.py OUTDIR"""
import json, os, sys, urllib.request as u
from concurrent.futures import ThreadPoolExecutor
out = sys.argv[1]
H = {"User-Agent": "asset-fetch/1.0"}
def get(url): return u.urlopen(u.Request(url, headers=H), timeout=120).read()
def save(url, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    b = get(url); open(p + ".part", "wb").write(b); os.rename(p + ".part", p)
MODELS = ["jacaranda_tree", "island_tree_02", "fern_02", "shrub_02", "shrub_03", "shrub_04", "weed_plant_02",
          "nettle_plant", "grass_medium_01", "rock_07", "rock_09", "rock_moss_set_01", "namaqualand_boulder_02", "pachira_aquatica_01"]
TEX = ["asphalt_02", "cliff_side", "cracked_red_ground", "hessian_230", "bark_brown_02", "brown_mud_leaves_01", "aerial_grass_rock", "lichen_rock"]
HDR = ["belfast_sunset_puresky", "industrial_sunset_02_puresky", "kloofendal_overcast_puresky"]
jobs = []
def model(m):
    f = json.loads(get("https://api.polyhaven.com/files/" + m))["blend"]["1k"]["blend"]
    j = [(f["url"], f"{out}/models/{m}/{m}.blend")]
    for rel, x in f.get("include", {}).items():
        p = os.path.normpath(f"{out}/models/{m}/{rel}")
        assert p.startswith(os.path.normpath(out))
        j.append((x["url"], p))
    return j
def tex(t):
    f = json.loads(get("https://api.polyhaven.com/files/" + t)); j = []
    for k, n in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor"), ("Displacement", "disp")):
        if k in f: j.append((f[k]["2k"]["jpg"]["url"], f"{out}/tex/{t}_{n}.jpg"))
    return j
def hdr(h):
    f = json.loads(get("https://api.polyhaven.com/files/" + h)); return [(f["hdri"]["2k"]["hdr"]["url"], f"{out}/hdri/{h}.hdr")]
with ThreadPoolExecutor(8) as ex:
    for r in [ex.submit(fn, n) for fn, l in ((model, MODELS), (tex, TEX), (hdr, HDR)) for n in l]:
        try: jobs += r.result()
        except Exception as e: print("ERR", repr(e))
    for r in [ex.submit(save, *j) for j in jobs]:
        try: r.result()
        except Exception as e: print("ERR", repr(e))
