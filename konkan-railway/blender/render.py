"""usage: render.py SHOT outdir [--w 720 --spp 4 --us 0,.5,1 | --frames a:b:s] [--budget s]    frame f of a shot is f / 24 s, 4 handle frames each side"""
import argparse, time, os, math
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int); ap.add_argument('--us'); ap.add_argument('--frames'); ap.add_argument('--threads', type=int, default=0); ap.add_argument('--budget', type=float, default=1e9); a = ap.parse_args()
import film; from film import *; from studio import setup, aim
t0 = time.time(); W = film.build(a.shot); co = setup(W.sc, a.w, a.spp or (10 if a.shot in 'IU' else 4), a.threads); N = round(SH[a.shot][0] * OF); os.makedirs(a.out, exist_ok=True); print(a.shot, 'built', round(time.time() - t0, 1), flush=True)
EV = {'O': .75, 'I': -.75, 'U': -.1, 'R': .85, 'M': .85, 'F': .15, 'W': .95, 'Q': .85}.get(a.shot, .80); W.sc.view_settings.exposure = EV
if a.shot in 'IU': W.sc.cycles.diffuse_bounces = 2
fr = [round(float(u) * N) for u in a.us.split(',')] if a.us else [f for f in range(*[int(v) for v in a.frames.split(':')]) if f < N + 4] if a.frames else list(range(-4, N + 4)); T1 = time.time()
for f in fr:
    p = f'{a.out}/{a.shot}_{f + 100:04d}.png'
    if os.path.exists(p) and not a.us: continue
    if time.time() - T1 > a.budget: break
    t2 = time.time(); u = f / N; t = T0[a.shot] + f / OF; W.update(t, state(a.shot, u, t)); aim(co, *cam(a.shot, u))
    if a.shot == 'P': W.sc.view_settings.exposure = EV + 1.1 * float(1 - ss(424, 438, cam('P', u)[0][0])) + 1.1 * float(ss(500, 512, cam('P', u)[0][0]))
    W.sc.cycles.seed = f + 100; W.sc.render.filepath = p + '.tmp.png'; tu = time.time() - t2; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print(a.shot, f, round(tu, 2), round(time.time() - t2, 2), flush=True)
