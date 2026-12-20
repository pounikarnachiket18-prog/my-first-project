"""Download the Poly Haven (CC0) textures, HDRIs and models the scenes use into assets_ext/ph/.

Textures: diffuse jpg + normal (GL) jpg/png + roughness + displacement at 2k (only data files).
Models: the .blend with its texture includes at 2k (opened by Blender as data; it holds no scripts we run).
HDRIs: 2k .hdr.
"""
import json, os, sys, urllib.request, concurrent.futures as cf

UA = {"User-Agent": "cave-film-asset-fetch/1.0"}
def _open(url, timeout):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets_ext", "ph")
RES = "2k"
TEXTURES = ["rock_wall_08", "rock_face_03", "cliff_side", "marble_cliff_01", "mossy_rock", "rock_wall_10", "dark_rock",
            "brown_mud_02", "brown_mud_leaves_01", "mud_forest", "muddy_tracks", "forest_ground_04", "leaves_forest_ground",
            "leafy_grass", "sparse_grass", "rock_ground", "river_small_rocks", "palm_bark", "bark_brown_02", "gravel_floor"]
HDRIS = ["rainforest_trail", "forest_cave", "mossy_forest", "kloofendal_overcast", "approaching_storm", "misty_pines", "qwantani_night"]
MODELS = ["island_tree_01", "island_tree_02", "island_tree_03", "fern_02", "shrub_01", "shrub_02", "shrub_03", "shrub_04",
          "rock_moss_set_01", "rock_moss_set_02", "boulder_01", "rock_face_01", "rock_face_02", "root_cluster_01",
          "moss_01", "grass_medium_01", "grass_medium_02", "tree_stump_01", "dead_tree_trunk"]

def get(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0: return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".part"
    with _open(url, 120) as r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)
    os.replace(tmp, dst)

def files(asset):
    with _open(f"https://api.polyhaven.com/files/{asset}", 60) as r:
        return json.load(r)

def jobs():
    out = []
    for a in TEXTURES:
        d = files(a)
        for key, fmt in (("Diffuse", "jpg"), ("nor_gl", "jpg"), ("Rough", "jpg"), ("Displacement", "jpg")):
            if key in d and RES in d[key]:
                f = d[key][RES].get(fmt) or d[key][RES].get("png") or d[key][RES].get("exr")
                ext = f["url"].rsplit(".", 1)[1]
                out.append((f["url"], os.path.join(ROOT, "textures", a, f"{key.lower()}.{ext}")))
    for a in HDRIS:
        d = files(a); f = d["hdri"][RES]["hdr"]
        out.append((f["url"], os.path.join(ROOT, "hdris", a + ".hdr")))
    for a in MODELS:
        d = files(a); b = d["blend"][RES]["blend"]
        out.append((b["url"], os.path.join(ROOT, "models", a, a + ".blend")))
        for rel, f in b.get("include", {}).items():
            out.append((f["url"], os.path.join(ROOT, "models", a, rel)))
    return out

if __name__ == "__main__":
    js = jobs()
    print(len(js), "files")
    with cf.ThreadPoolExecutor(6) as ex:
        for fut in cf.as_completed([ex.submit(get, u, d) for u, d in js]):
            fut.result()
    print("ok")
