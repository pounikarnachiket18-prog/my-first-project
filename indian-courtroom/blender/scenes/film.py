"""Film renderer. film.py SHOT FIRST LAST scale% spp [step] -> frames/SHOT/0001.jpg.. Skips frames that already exist, so it can be stopped and restarted."""
import sys, os, bpy, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import stage, render as R; from lib.film import F, START, LEN, FPS
sid, a, b, pc, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); step = int(sys.argv[6]) if len(sys.argv) > 6 else 1; out = os.environ.get("OUT") or os.path.join(stage.B, "..", "..", "frames", sid); os.makedirs(out, exist_ok=True); sh = F[sid]; N = LEN.get(sid, 0); b = min(b, N) if N else b
A = R.open_set(sh["set"], sh["who"]); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = [round(q*pc/200)*2 for q in sh.get("res", (1080, 1920))]; s.render.resolution_percentage = 100; s.cycles.samples = spp; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95; s.cycles.seed = 0
if os.environ.get("THREADS"): s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ["THREADS"])
for f in range(a, b+1, step):
    p = f"{out}/{f:04d}.jpg"
    if os.path.exists(p): continue
    t0 = time.time(); t = (f-1)/FPS
    for o in [o for o in bpy.data.objects if o.name.startswith("TMP_") and o.name != "TMP_l"]: bpy.data.objects.remove(o)
    fr = sh["f"](A, t, N/FPS, START.get(sid, 0)+t); [x.apply(1) for x in A.values()]; s.frame_set(1); R.camera(fr); R.area(fr); R.hide(A, fr.get("hide", ()))
    if "scr" in fr: R.screens(lambda k: fr["scr"].get(k))
    t1 = time.time(); s.render.filepath = p; bpy.ops.render.render(write_still=True); print("FRAME", sid, f, "pose %.1f render %.1f" % (t1-t0, time.time()-t1), flush=True)
