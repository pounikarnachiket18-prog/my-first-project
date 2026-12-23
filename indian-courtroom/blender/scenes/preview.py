"""Motion check. preview.py SHOT,SHOT N scale% spp -> tmp/prev/SHOT.jpg, N evenly spaced frames side by side"""
import sys, os, bpy, time, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
from lib import stage, render as R; from lib.film import F, START, LEN, FPS
ids, n, pc, spp = sys.argv[1].split(","), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); out = os.path.join(stage.B, "..", "..", "tmp", "prev"); os.makedirs(out, exist_ok=True); cur = None
for sid in ids:
    sh = F[sid]; N = LEN[sid]; t0 = time.time()
    if cur != (sh["set"], sh["who"]): A = R.open_set(sh["set"], sh["who"]); cur = (sh["set"], sh["who"]); s = bpy.context.scene; s.render.image_settings.file_format = 'JPEG'; s.cycles.samples = spp
    s.render.resolution_x, s.render.resolution_y = [round(q*pc/200)*2 for q in sh.get("res", (1080, 1920))]; s.render.resolution_percentage = 100; ims = []
    try:
        for i in range(n):
            f = 1+round((N-1)*i/(n-1)); fr = R.frame(sh, A, (f-1)/FPS, N/FPS, START.get(sid, 0)); p = f"{out}/_{os.getpid()}.jpg"; s.render.filepath = p; bpy.ops.render.render(write_still=True); im = Image.open(p).convert("RGB"); ImageDraw.Draw(im).text((4, 3), f"{sid} {f}", fill="yellow"); ims.append(im)
    except Exception: traceback.print_exc(); print("FAIL", sid, flush=True); cur = None; continue
    w, h = ims[0].size; o = Image.new("RGB", ((w+3)*n, h)); [o.paste(q, (k*(w+3), 0)) for k, q in enumerate(ims)]; o.save(f"{out}/{sid}.jpg", quality=92); print("PREV", sid, round(time.time()-t0, 1), flush=True)
