"""Downloads the CC0 Poly Haven assets used by the film into assets/polyhaven/ (git-ignored, re-runnable)."""
import json, os, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "polyhaven")
TEX = {"river_small_rocks": "2k", "ganges_river_pebbles": "2k", "coast_sand_rocks_02": "2k", "sandy_gravel_02": "2k",
       "cobblestone_floor_08": "2k", "gravel_floor_02": "2k", "brown_planks_09": "1k"}
MOD = {"rock_moss_set_01": "2k", "rock_moss_set_02": "2k", "boulder_01": "2k", "dead_tree_trunk_02": "2k",
       "root_cluster_01": "2k", "dry_branches_medium_01": "1k", "namaqualand_boulder_02": "2k", "stone_01": "1k"}
HDR = {"small_harbour_sunset": "2k", "belfast_sunset_puresky": "2k", "industrial_sunset_02": "2k",
       "sunset_jhbcentral": "2k", "freight_station": "2k"}
HEAD = {"User-Agent": "blender-asset-fetch/1.0"}
def get(url):
    return U.urlopen(U.Request(url, headers=HEAD), timeout=60).read()
def save(url, path):
    if os.path.exists(path): return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    d = get(url); open(path + ".part", "wb").write(d); os.replace(path + ".part", path)
def files(a): return json.loads(get("https://api.polyhaven.com/files/" + a))
def job(kind, a, res):
    f, out = files(a), []
    base = os.path.join(ROOT, a)
    if kind == "hdri": out = [(f["hdri"][res]["hdr"]["url"], f"{base}.hdr")]
    if kind == "tex":
        for m in ("Diffuse", "nor_gl", "Rough", "Displacement", "AO"):
            if m in f: out.append((f[m][res]["jpg"]["url"], f"{base}/{m}.jpg"))
    if kind == "mod":
        g = f["gltf"][res]["gltf"]
        out = [(g["url"], f"{base}/{a}.gltf")] + [(v["url"], f"{base}/{k}") for k, v in g["include"].items()]
    for u, p in out:
        assert os.path.abspath(p).startswith(ROOT)
        save(u, p)
    return a
jobs = [("tex", a, r) for a, r in TEX.items()] + [("mod", a, r) for a, r in MOD.items()] + [("hdri", a, r) for a, r in HDR.items()]
with ThreadPoolExecutor(8) as ex:
    for a in ex.map(lambda j: job(*j), jobs): print("ok", a)
