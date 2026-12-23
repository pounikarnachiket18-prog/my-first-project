"""Fetch CC0 textures/models/HDRIs from Poly Haven into assets/ (git-ignored)."""
import json, os, sys, urllib.request, concurrent.futures as cf
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "assets")
def _get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "asset-fetch/1.0"}), timeout=60).read()
def _save(u, p):
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); d = _get(u); open(p, "wb").write(d)
def texture(n, res="1k"):
    f = json.loads(_get(f"https://api.polyhaven.com/files/{n}"))
    for k, s in (("Diffuse", "col"), ("nor_gl", "nor"), ("Rough", "rough")):
        if k in f: _save(f[k][res]["jpg"]["url"], f"{ROOT}/textures/{n}_{s}.jpg")
def model(n, res="1k"):
    f = json.loads(_get(f"https://api.polyhaven.com/files/{n}"))["blend"][res]["blend"]
    _save(f["url"], f"{ROOT}/models/{n}/{n}.blend")
    for k, v in f["include"].items(): _save(v["url"], f"{ROOT}/models/{n}/{k}")
def hdri(n, res="2k"):
    f = json.loads(_get(f"https://api.polyhaven.com/files/{n}")); _save(f["hdri"][res]["hdr"]["url"], f"{ROOT}/hdri/{n}.hdr")
TEX = ["poly_wool_herringbone","wool_boucle","bark_brown_02","bark_willow","jolcham_oak_bark_01","sakura_bark","rustic_stone_wall_02","stone_wall_04","white_sandstone_bricks_03","sandstone_brick_wall_01","yellow_stone_wall","roof_slates_03","grey_roof_tiles_02","grass_path_2","leafy_grass","forest_leaves_02","brown_mud_leaves_01","stone_pathway","old_stone_wall","sparse_grass"]
MOD = ["fern_02","celandine_01","dandelion_01","grass_medium_01","grass_medium_02","shrub_03","periwinkle_plant"]
HDR = ["kloofendal_48d_partly_cloudy_puresky","qwantani_late_afternoon_puresky","farm_field_puresky","kloppenheim_06_puresky","kloofendal_misty_morning_puresky","qwantani_sunrise_puresky"]
if __name__ == "__main__":
    jobs = [(texture, t) for t in TEX]+[(model, m) for m in MOD]+[(hdri, h) for h in HDR]
    with cf.ThreadPoolExecutor(8) as ex:
        for (fn, n), r in zip(jobs, [ex.submit(fn, n) for fn, n in jobs]):
            try: r.result()
            except Exception as e: print("FAIL", n, e)
