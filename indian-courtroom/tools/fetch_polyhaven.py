"""Fetch the CC0 Poly Haven files used by the film into assets/ (git-ignored)."""
import json, os, urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); H = {"User-Agent": "blender-asset-fetch/1.0"}
TEX = ["teak_veneer","rosewood_veneer1","walnut_veneer","brown_leather","leather_red_02","cotton_jersey","rough_linen","marble_01","terrazzo_tiles","white_plaster_02","painted_plaster_wall","yellow_plaster","dirty_carpet","quatrefoil_jacquard_fabric","interior_tiles"]
MOD = ["ceiling_fan","book_encyclopedia_set_01","decorative_book_set_01","binder_notebook","classic_laptop","service_pistol","brass_diya_lantern","brass_vase_02","potted_plant_01","potted_plant_02","potted_plant_04","painted_wooden_chair_01","wall_clock","painted_wooden_cabinet","hanging_picture_frame_01","steel_frame_shelves_01","dining_table","dining_chair_02","sofa_02","side_table_01"]
def get(u, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); d = U.urlopen(U.Request(u, headers=H), timeout=90).read(); open(p+".part", "wb").write(d); os.replace(p+".part", p)
def one(a):
    k, n = a
    try:
        f = json.load(U.urlopen(U.Request("https://api.polyhaven.com/files/"+n, headers=H), timeout=60))
        if k == "t":
            for m, o in (("Diffuse","col"),("Rough","rough"),("nor_gl","nor")):
                m = "coll1" if m == "Diffuse" and m not in f else m
                if m in f: x = f[m]["1k"]; get((x.get("jpg") or x["png"])["url"], f"{R}/textures/{n}_{o}.jpg")
        else:
            b = f["blend"]["1k"]["blend"]; get(b["url"], f"{R}/models/{n}/{n}.blend"); [get(q["url"], f"{R}/models/{n}/{p}") for p, q in b["include"].items()]
        return n+" ok"
    except Exception as e: return f"{n} FAILED {e!r}"
if __name__ == "__main__":
    with T(10) as x: print("\n".join(x.map(one, [("t",n) for n in TEX]+[("m",n) for n in MOD])))
