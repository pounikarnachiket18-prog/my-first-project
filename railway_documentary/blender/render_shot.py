"""Usage: python3 render_shot.py SHOT QUALITY [STEP]
QUALITY: preview (270x480, 4 spp) | final (540x960, 16 spp; upscaled in assembly)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, lib, shots, people

shot, q = sys.argv[1], sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 and q != "still" else 1
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, "renders", q, shot)
os.makedirs(out, exist_ok=True)
lib.clear_scene()
people.reset()
lib.build_materials()
N = shots.SHOTS[shot]()
pct, spp = {"preview": (25, 4), "still": (25, 8), "check": (50, 12)}.get(q, (50, 12))
if q == "check":
    q = "still"
lib.render_settings(samples=spp, path=os.path.join(out, "####"), pct=pct)
sc = bpy.context.scene
fe = int(os.environ.get("FEND", N))
fs = int(os.environ.get("FSTART", 1))
sc.frame_start, sc.frame_end, sc.frame_step = fs, min(N, fe), step
if q == "preview":
    sc.cycles.max_bounces = 3
if q == "still":
    sc.frame_set(int(sys.argv[3]) if len(sys.argv) > 3 else N // 2)
    sc.render.filepath = out + ".png"
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("DONE", shot, N)
