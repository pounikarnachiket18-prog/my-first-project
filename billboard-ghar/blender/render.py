"""Resumable frame renderer.  python render.py OUTDIR START END [STEP] [PERCENT] [SAMPLES] [THREADS]  (frame numbers are 1-based, 30 fps)"""
import sys, os, bpy, time
out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; pc = int(sys.argv[5]) if len(sys.argv) > 5 else 100; sp = int(sys.argv[6]) if len(sys.argv) > 6 else 0; th = int(sys.argv[7]) if len(sys.argv) > 7 else 0
os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=f"{os.environ['DAM_ASSETS']}/build/film.blend"); sc = bpy.context.scene; r = sc.render; r.resolution_percentage = pc; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20
if sp: sc.cycles.samples = sp
if th: r.threads_mode = 'FIXED'; r.threads = th
for f in range(a, b+1, st):
    p = f'{out}/f{f:04d}.png'
    if os.path.exists(p): continue
    lock = p+'.lock'
    try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))      # lets several workers share one range
    except FileExistsError: continue
    t = time.time(); sc.frame_set(f); sc.cycles.seed = f; r.filepath = p[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(r.filepath, p); os.remove(lock); print(f'F {f} {time.time()-t:.1f}s', flush=True)
