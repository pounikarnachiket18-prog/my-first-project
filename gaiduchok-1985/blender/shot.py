"""Render one shot of the film. python3 blender/shot.py ID pct spp [first last step] [--w 720]
Frames are 0-based within the shot, 24 fps -> renders/frames/ID/%04d.png (graded). Frames already on disk are skipped.  --still u  renders one test frame at u in 0..1."""
import sys, os, json, time
H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, H + '/' + d) for d in ('lib', 'scenes')]
from PIL import Image
import s05_street as S, grade as G, moves as MV, shots_a, shots_b, shots_c

SH = {k: v for m in (shots_a, shots_b, shots_c) for k, v in m.SHOTS.items()}
KEY = [None]
DUR = {s['id']: s['t1'] - s['t0'] for s in json.load(open(H + '/../docs/shots.json'))}


def frame(sc, pose, D, pre, i, out, w, pct, spp):
    """One frame: EXR -> grade -> PNG, written atomically so an interrupted render never leaves a half file."""
    t = i / 24; pose(t / D, t); sc.frame_set(i); cam = MV.apply(sc, KEY[0], t / D, t, D); x = out + '.exr'; S.render(sc, x, pct, spp, w, w * 16 // 9); c, z = G.load(x); Image.fromarray(G.grade(G.smear(c, z, *cam), z, pre, i)).save(out + '.tmp.png'); os.replace(out + '.tmp.png', out); os.remove(x)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; k = KEY[0] = a[0]; w = 720; dr = '--draft' in sys.argv      # --draft: 360x640, 24 fps, exact length, renders/draft
    if dr: S.FAST = True
    if '--cuts' in sys.argv:                                                 # three small frames from every cut, for checking moves
        S.FAST = True; D = DUR[k]; sc, pose, pre = SH[k](); os.makedirs('renders/tmp/cuts', exist_ok=True); U = MV.cuts(k) + [1.]
        for j in range(len(U) - 1):
            for r in (.06, .45, .92): i = round((U[j] + (U[j + 1] - U[j]) * r) * D * 24); frame(sc, pose, D, pre, i, os.path.abspath(f'renders/tmp/cuts/{k}_{j}_{i:03d}.png'), 270, 100, 6)
        sys.exit()
    if '--still' in sys.argv:
        u = float(a.pop()); D = DUR[k]; t0 = time.time(); sc, pose, pre = SH[k](); t1 = time.time(); os.makedirs('renders/tmp/still', exist_ok=True); frame(sc, pose, D, pre, round(u * D * 24), os.path.abspath(f'renders/tmp/still/{k}_{int(u*100):02d}.png'), 1080, int(a[1]), int(a[2])); print(f'STILL {k} build {t1-t0:.0f}s frame {time.time()-t1:.0f}s'); sys.exit()
    D = DUR[k]; n = round(D * 24) + (0 if dr else 24); w = 360 if dr else w; pct, spp = int(a[1]), int(a[2]); f0, f1, st = (int(a[3]), int(a[4]), int(a[5])) if len(a) > 5 else (0, n, 1); d = os.path.abspath(f'renders/{"draft" if dr else "frames"}/{k}'); os.makedirs(d, exist_ok=True); todo = [i for i in range(f0, min(f1, n), st) if not os.path.exists(f'{d}/{i:04d}.png')]
    if todo:
        sc, pose, pre = SH[k]()
        for i in todo: t0 = time.time(); frame(sc, pose, D, pre, i, f'{d}/{i:04d}.png', w, pct, spp); print(k, i, f'{time.time()-t0:.1f}s', flush=True)
