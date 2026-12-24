"""Downloads the CC0 Poly Haven assets used by the sets into assets/ph (not committed)."""
import json, os, urllib.request, concurrent.futures as cf
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ph"); os.makedirs(OUT, exist_ok=True)
MODELS = ["jacaranda_tree", "shrub_02", "shrub_03", "shrub_04", "periwinkle_plant", "brass_diya_lantern", "Lantern_01", "potted_plant_01", "grass_bermuda_01"]
TEX = ["marble_01", "marble_tiles", "clay_plaster", "large_sandstone_blocks", "cobblestone_floor_04", "leafy_grass", "forest_leaves_02", "bark_willow", "dark_wood", "grey_plaster_02"]
HDR = ["belfast_sunset_puresky", "kloppenheim_06_puresky", "citrus_orchard_puresky", "industrial_sunset_puresky", "kloppenheim_02_puresky"]
def get(u, p=None):
    r = urllib.request.Request(u, headers={"User-Agent": "film-tools"}); d = urllib.request.urlopen(r, timeout=120).read()
    if p is None: return json.loads(d)
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(d)
def one(a):
    k, n = a
    try:
        f = get(f"https://api.polyhaven.com/files/{n}")
        if k == "h": e = f["hdri"]["2k"]["hdr"]; get(e["url"], f"{OUT}/{n}.hdr")
        elif k == "t":
            for m, s in (("Diffuse", "col"), ("nor_gl", "nor"), ("Rough", "rgh")):
                if m in f: get(f[m]["1k"]["jpg"]["url"], f"{OUT}/{n}_{s}.jpg")
        else:
            e = f["blend"]["1k"]["blend"]; get(e["url"], f"{OUT}/{n}/{n}.blend")
            for q, v in e.get("include", {}).items(): get(v["url"], f"{OUT}/{n}/{q}")
        return n, "ok"
    except Exception as x: return n, repr(x)
if __name__ == "__main__":
    J = [("m", n) for n in MODELS]+[("t", n) for n in TEX]+[("h", n) for n in HDR]
    with cf.ThreadPoolExecutor(6) as ex: [print(*r) for r in ex.map(one, J)]
