"""Render frames.  python3 render.py --out DIR [--frames A-B] [--times 3.5,10] [--samples 16] [--res 720]
Writes DIR/f_%05d.jpg and DIR/anchors_A_B.json (screen-space label anchors)."""
import sys, os, json, time, argparse, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy_extras.object_utils import world_to_camera_view
import build_scene
if os.environ.get('JCB_V5', '0') == '1':
    import anim5 as anim
else:
    import anim

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--frames', default=None)
ap.add_argument('--times', default=None)
ap.add_argument('--samples', type=int, default=16)
ap.add_argument('--res', type=int, default=720)
ap.add_argument('--skip-existing', action='store_true')
args = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

os.makedirs(args.out, exist_ok=True)
S = build_scene.build()
build_scene.setup_render(args.res, args.samples)
# v3/v4 dashboard props: let the graphics track Ganpati Bappa and the radio
for _k, _n in (('ganpati', 'ganpati'), ('radio', 'radio_v3')):
    if _n in bpy.data.objects:
        anim.ANCHORS[_k] = (lambda _o: (lambda S: _o.matrix_world @ __import__('mathutils').Vector((0.0, 0.0, 0.1))))(bpy.data.objects[_n])
sc = bpy.context.scene

if args.times:
    items = [(None, float(x)) for x in args.times.split(',')]
else:
    a, b = (int(x) for x in args.frames.split('-'))
    items = [(f, f / anim.FPS) for f in range(a, b + 1)]

anchors = {}
prev_sig, prev_path = None, None
t_start = time.time()
for n, (f, t) in enumerate(items):
    st, si = anim.apply(S, t)
    bpy.context.view_layer.update()
    name = f'f_{f:05d}.jpg' if f is not None else f't_{t:07.2f}.jpg'
    path = os.path.join(args.out, name)
    # anchors
    an = {}
    for k, fn in anim.ANCHORS.items():
        co = world_to_camera_view(sc, S.cam, fn(S))
        if co.z > 0 and -0.2 < co.x < 1.2 and -0.2 < co.y < 1.2:
            an[k] = [round(co.x, 4), round(1 - co.y, 4)]
    anchors[f if f is not None else t] = dict(shot=si, a=an)
    sig = (si, tuple(round(v, 5) for v in st['ms'].values() if isinstance(v, float)),
           tuple(round(st[k], 4) for k in ('lx', 'ly', 'rx', 'ry', 'tl', 'tr', 'lock', 'thr', 'press', 'door')),
           tuple(round(anim.highlight(h, t), 3) for h in anim.HL), tuple(round(v, 5) for v in S.cam.location),
           tuple(round(v, 5) for v in S.cam.rotation_euler), round(S.cam.data.lens, 3),
           t >= anim.POWER_ON, t >= anim.RABBIT_AT, t >= anim.ENGINE_ON,
           tuple(round(c.location.z, 3) for c in S.clumps))
    if args.skip_existing and os.path.exists(path):
        prev_sig, prev_path = sig, path
        continue
    if sig == prev_sig and prev_path and os.path.exists(prev_path):
        shutil.copyfile(prev_path, path)
        print(f'DUP {name}', flush=True)
    else:
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        el = time.time() - t_start
        print(f'RENDER {name} {time.time() - t0:.1f}s  [{n + 1}/{len(items)}] elapsed {el / 60:.1f}m', flush=True)
    prev_sig, prev_path = sig, path
tag = args.frames or 'stills'
with open(os.path.join(args.out, f'anchors_{tag}.json'), 'w') as fh:
    json.dump(anchors, fh)
