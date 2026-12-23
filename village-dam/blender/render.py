"""usage: render.py SHOT outdir --w 720 --spp 16 [--frames a:b:s] [--times t1,t2]"""
import sys, os, argparse, time, math, bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=16); ap.add_argument('--frames'); ap.add_argument('--times'); ap.add_argument('--threads', type=int, default=0); ap.add_argument('--budget', type=float, default=1e9); ap.add_argument('--save'); ap.add_argument('--cam'); ap.add_argument('--signs', choices=['full', 'crop'])
a = ap.parse_args()
from common import *; from shots import SHOTS, cam; import world, mesh
S = SHOTS[a.shot]; t0 = time.time(); W = world.World(cut=S.get('cut'), village=a.shot in 'I' , t0=S['t'][0], t1=S['t'][1]); sc = W.sc
RD = None
if S.get('ride'): import ride; RD = ride.Ride(W, world.M)
c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(S['fov']); c.clip_end = 2000; c.clip_start = .02 if S.get('ride') else .05
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
if a.threads: r.threads_mode = 'FIXED'; r.threads = a.threads
y = sc.cycles; y.samples = a.spp; y.use_adaptive_sampling = a.spp > 12; y.adaptive_threshold = .04; y.adaptive_min_samples = 8; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'FAST'; y.denoising_quality = 'BALANCED'
y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transmission_bounces = 2; y.transparent_max_bounces = 6; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 12; y.pixel_filter_type = 'BLACKMAN_HARRIS'; y.filter_width = 1.5
y.use_fast_gi = False; y.debug_use_spatial_splits = False
r.use_motion_blur = False
BR = None
if a.signs: import branding, json; BR = branding.Signs(world.M)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .42
if S.get('uw'): pass
print('built', round(time.time() - t0, 1), flush=True); os.makedirs(a.out, exist_ok=True)
OF = 24; NO = int(DUR * OF)   # output frame rate
f0, f1 = round(S['t'][0] * OF), round(S['t'][1] * OF)
if a.times: fr = [round(float(x) * OF) for x in a.times.split(',')]
elif a.frames: fr = list(range(*[int(x) for x in a.frames.split(':')]))
else: fr = list(range(f0 - (24 if f0 == 0 else 8), min(f1 + 8, NO)))
T0 = time.time()
for f in fr:
    p = f'{a.out}/{a.shot}_{f:04d}.png'
    if os.path.exists(p) and not a.times: continue
    if time.time() - T0 > a.budget: break
    t = f / OF; t1 = time.time(); W.update(t); RD and RD.update(t); P, T = cam(a.shot, t)
    if a.cam: q = [float(x) for x in a.cam.split(',')]; P, T = q[:3], q[3:]
    co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler()
    if 'fov2' in S: c.angle = math.radians(lerp(S['fov'], S['fov2'][2], float(ss(S['fov2'][0], S['fov2'][1], t))))
    if S.get('uw'): mesh.set_haze(0.2, 7.5, (.012, .20, .27), 1.)
    if BR:
        BR.update(t); Q = BR.outlines(sc, co)
        if a.signs == 'crop':       # only the patch of the frame around the signs, for compositing in assemble.py
            if not Q: continue
            q = np.concatenate(Q); lo = np.clip(q.min(0) - .012, 0, 1); hi = np.clip(q.max(0) + .012, 0, 1); RX, RY = r.resolution_x, r.resolution_y
            x0, y0, x1, y1 = int(lo[0] * RX), int(lo[1] * RY), int(np.ceil(hi[0] * RX)), int(np.ceil(hi[1] * RY))
            r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = (x0 + .5) / RX, min((x1 + .5) / RX, 1); r.border_min_y, r.border_max_y = 1 - (y1 - .5 * (y1 < RY)) / RY, 1 - (y0 - .5 * (y0 > 0)) / RY   # half a pixel in, so truncation lands on the box
            json.dump(dict(box=[x0, y0, x1, y1], hulls=[(k * [RX, RY]).tolist() for k in Q]), open(p[:-4] + '.json', 'w'))
    y.seed = f + 100; r.filepath = p + '.tmp.png'; tu = time.time() - t1; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print(f, round(tu, 2), round(time.time() - t1, 2), flush=True)
if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
