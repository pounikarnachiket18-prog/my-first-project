"""v2 renderer.  python3 render2.py --out DIR [--frames A-B | --times 3.5,10] [--samples 8] [--res 720]
Normal shots -> DIR/f_%05d.jpg (res x res).  Split-screen shots -> DIR/a_%05d.jpg + DIR/b_%05d.jpg
(each res/2 x res, vertical sensor fit = the centre half of a square frame).
Anchors (screen-space label points) -> DIR/anchors_<tag>.json"""
import sys, os, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy_extras.object_utils import world_to_camera_view
import build_scene, anim2

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--frames', default=None)
ap.add_argument('--times', default=None)
ap.add_argument('--every', type=int, default=1)
ap.add_argument('--samples', type=int, default=8)
ap.add_argument('--res', type=int, default=720)
ap.add_argument('--skip-existing', action='store_true')
ap.add_argument('--anchors-only', action='store_true')
ap.add_argument('--list', default=None)
args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

os.makedirs(args.out, exist_ok=True)
S = build_scene.build(v2=True)
anim2.setup(S)
build_scene.setup_render(args.res, args.samples)
sc = bpy.context.scene
sc.view_settings.exposure = 0.35
cam = S.cam.data

if args.list:
    items = [(int(x), int(x) / anim2.FPS) for x in args.list.split(',')]
elif args.times:
    items = [(None, float(x)) for x in args.times.split(',')]
else:
    a, b = (int(x) for x in args.frames.split('-'))
    items = [(f, f / anim2.FPS) for f in range(a, b + 1, args.every)]


def anchors_now():
    an = {}
    for k, fn in anim2.ANCHORS.items():
        try:
            co = world_to_camera_view(sc, S.cam, fn(S))
        except Exception:
            continue
        if co.z > 0 and -0.3 < co.x < 1.3 and -0.3 < co.y < 1.3:
            an[k] = [round(co.x, 4), round(1 - co.y, 4)]
    return an


anchors = {}
t_start = time.time()
for n, (f, t) in enumerate(items):
    i, sh = anim2.shot_at(t)
    split = sh.get('split', False)
    tag = f'{f:05d}' if f is not None else f'{t:07.2f}'
    passes = ['A', 'B'] if split else ['A']
    rec = dict(shot=i, name=sh['name'], split=split)
    for p in passes:
        anim2.apply(S, t, p)
        if split:
            sc.render.resolution_x, sc.render.resolution_y = args.res // 2, args.res
            cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
        else:
            sc.render.resolution_x = sc.render.resolution_y = args.res
            cam.sensor_fit = 'AUTO'
        bpy.context.view_layer.update()
        rec['a' if p == 'A' else 'b'] = anchors_now()
        name = (('a_' if p == 'A' else 'b_') if split else 'f_') + tag + '.jpg'
        path = os.path.join(args.out, name)
        if args.anchors_only or (args.skip_existing and os.path.exists(path)):
            continue
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f'RENDER {name} {time.time() - t0:.1f}s [{n + 1}/{len(items)}] elapsed {(time.time() - t_start) / 60:.1f}m', flush=True)
    anchors[f if f is not None else t] = rec
tagname = args.frames or ('list' if args.list else 'stills')
with open(os.path.join(args.out, f'anchors_{tagname}.json'), 'w') as fh:
    json.dump(anchors, fh)
