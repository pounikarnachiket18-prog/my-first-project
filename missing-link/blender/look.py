"""usage: look.py outdir --w 540 --spp 24 [--shots a,b]   look-development stills"""
import argparse, os, time, math, sys
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--w', type=int, default=540); ap.add_argument('--spp', type=int, default=24); ap.add_argument('--stage', type=int); ap.add_argument('--shots', default='wide,gate,under'); a = ap.parse_args()
from valley import *
CAM = {'cant': ((-20, -330, 215), (0, 0, 118), 62), 'trav': ((-18, -62, 141), (-78, -14, 128), 58), 'hero': ((-300, -330, 215), (40, 10, 112), 62), 'wide': ((-70, -455, 205), (6, 60, 118), 58), 'gate': ((262, -17, 131.5), (330, -2, 138), 60), 'under': ((-52, -205, 22), (-62, 30, 112), 66), 'drive': ((-250, -17, 130), (-120, -14, 140), 62)}
t0 = time.time(); W = Valley(stage=a.stage); sc = W.sc; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 6000; c.clip_start = .1
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; r.use_persistent_data = True; y = sc.cycles; y.samples = a.spp; y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.sample_clamp_indirect = 3
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .42; os.makedirs(a.out, exist_ok=True); print('built', round(time.time() - t0, 1), flush=True)
for s in a.shots.split(','):
    P, T, f = CAM[s]; t1 = time.time(); co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(f); r.filepath = f'{a.out}/{s}.png'; bpy.ops.render.render(write_still=True); print(s, round(time.time() - t1, 1), flush=True)
