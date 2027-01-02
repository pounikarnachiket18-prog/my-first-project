"""render.py SHOT outdir [--w 720 --spp 6 --frames a:b:s | --at .0,.5,1] [--threads n]   frames are skipped when they already exist"""
import argparse, time, os, json, math
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=6); ap.add_argument('--frames'); ap.add_argument('--at'); ap.add_argument('--threads', type=int, default=0); a = ap.parse_args()
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import scenes; from scenes import *; import wow; from wow import *; ALL = {**scenes.ALL, **wow.ALL}; from timeline import *; from bpy_extras.object_utils import world_to_camera_view as w2c
t0 = time.time(); mats(); pl('trou', (.10, .10, .12), .8); pl('m_fish', (.50, .52, .50), .3, .4)
s = Sh('cavem'); p = s.pos(); raw = s.mix(.5, s.img('brown_mud_rocks_01', s.scale(p, .17), box=True), s.img('worn_rock_natural_01', s.scale(p, .09), box=True)); M['cavem'] = s.out(s.bsdf(s.tint(raw, (1.25, .84, .56), .85), .85, nrm=s.bump(s.math('ADD', s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], s.noise(p, 1.4, 5)), .9, .25), spec=.3), haze=False)
fn, hz, ev = ALL[a.shot]()
if hz: set_haze(*hz)
else: set_haze(1e6, 1e6, (0, 0, 0), 0.)
c = bpy.data.cameras.new('cam'); co = link(bpy.data.objects.new('cam', c)); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 9000; c.clip_start = .08
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; r.fps = FPS; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20; r.use_motion_blur = True; r.motion_blur_shutter = .45
if a.threads: r.threads_mode = 'FIXED'; r.threads = a.threads
y = sc.cycles; y.samples = a.spp; y.use_adaptive_sampling = False; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'FAST'; y.denoising_quality = 'BALANCED'; y.max_bounces = 4; y.diffuse_bounces = 2 if not hz else 1; y.glossy_bounces = 3; y.transmission_bounces = 2; y.transparent_max_bounces = 14; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 12; y.use_light_tree = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = ev
N = nframes(a.shot)
if a.at: fr = sorted({min(N - 1, round(float(u) * (N - 1))) for u in a.at.split(',')})
elif a.frames: fr = [f for f in range(*[int(v) for v in a.frames.split(':')]) if f < N]
else: fr = list(range(N))
os.makedirs(a.out, exist_ok=True); pth = lambda f: f'{a.out}/{f:04d}.png'; fr = [f for f in fr if a.at or not os.path.exists(pth(f))]; prev = {}; A_ = {}
def pose(f):
    """state of every moving object at frame f (may be fractional)"""
    d = fn(f / FPS - X / 2); P, T, F = d['cam']; d['move'] = d.get('move', []) + [(co, P, tuple((Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler()))]; c.angle = math.radians(F); return d
def key(d, f):
    for m in d['move']:
        o = m[0]; o.location = m[1]; o.rotation_euler = m[2]
        if len(m) > 3: o.scale = m[3]; o.keyframe_insert('scale', frame=f)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; print(a.shot, 'built', round(time.time() - t0, 1), 's', len(fr), 'frames', flush=True)
for f in fr:
    t1 = time.time(); g = 10 * (f + 2)
    for o in {id(m[0]): m[0] for m in (prev.get('move') or [])}.values(): o.animation_data_clear()
    d = pose(f + 1); key(d, g + 1); d = pose(f); key(d, g); prev = d; sc.frame_set(g); y.seed = f
    q = pth(f); r.filepath = q + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(q + '.tmp.png', q)
    if d.get('anchors'):
        bpy.context.view_layer.update(); json.dump({k: list(w2c(sc, co, Vector(v)))[:2] for k, v in d['anchors'].items()}, open(f'{a.out}/{f:04d}.json', 'w'))
    print(a.shot, f, round(time.time() - t1, 1), flush=True)
