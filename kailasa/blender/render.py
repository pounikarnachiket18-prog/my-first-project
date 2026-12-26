"""usage: render.py SHOT outdir --w 720 --spp 4 [--us 0,.5,1 | --frames a:b:s] [--budget s]    frame f of a shot is f / 24 s; 5 handles each side"""
import sys, os, argparse, time, math
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=4); ap.add_argument('--us'); ap.add_argument('--frames'); ap.add_argument('--threads', type=int, default=0); ap.add_argument('--budget', type=float, default=1e9); a = ap.parse_args()
from film import *; import shots
t0 = time.time(); W = Film(a.shot); sc = W.sc; c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 6000; c.clip_start = .05; W.light(shots.SH[a.shot][1])
if a.shot in ('C1', 'C2', 'F'): c.dof.use_dof = True; c.dof.aperture_fstop = dict(C1=5.6, C2=2.8, F=4.)[a.shot]; c.dof.focus_distance = dict(C1=3.2, C2=1.55, F=2.8)[a.shot]
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
if a.threads: r.threads_mode = 'FIXED'; r.threads = a.threads
y = sc.cycles; y.samples = a.spp; y.use_adaptive_sampling = False; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'FAST'; y.denoising_quality = 'BALANCED'
y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transmission_bounces = 2; y.transparent_max_bounces = 8; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 12; y.pixel_filter_type = 'BLACKMAN_HARRIS'; y.filter_width = 1.5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = dict(day=.55, trench=.75, gold=.55, rain=.75, dusk=.75)[shots.SH[a.shot][1]]
L = shots.SH[a.shot][0]; N = round(L * shots.OF); os.makedirs(a.out, exist_ok=True); print('built', round(time.time() - t0, 1), flush=True)
fr = [round(float(u) * N) for u in a.us.split(',')] if a.us else [f for f in range(*[int(v) for v in a.frames.split(':')]) if f < N + 5] if a.frames else list(range(-4, N + 4)); T1 = time.time()
for f in fr:
    p = f'{a.out}/{a.shot}_{f + 100:04d}.png'
    if os.path.exists(p) and not a.us: continue
    if time.time() - T1 > a.budget: break
    t2 = time.time(); u = f / N; t = f / shots.OF; W.update(t, shots.state(a.shot, u, t)); P, T, F = shots.cam(a.shot, u); co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(F)
    y.seed = f + 100; r.filepath = p + '.tmp.png'; tu = time.time() - t2; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print(a.shot, f, round(tu, 2), round(time.time() - t2, 2), flush=True)
