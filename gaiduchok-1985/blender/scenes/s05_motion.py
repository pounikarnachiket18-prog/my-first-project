"""Low-cost motion test of the benchmark street. s05_motion.py first last pct spp  (24 fps; skips frames already on disk)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s05_street as S, bpy
from mathutils import Vector
a, z, pct, spp = map(int, sys.argv[1:5]); out = os.path.abspath('renders/tmp/motion'); os.makedirs(out, exist_ok=True)
sc, M = S.build(); S.light(sc); base = [(p.arm.location.copy(), p.arm.rotation_euler.z) for p, *_ in M['folk']]; vb = {k: M[k].root.location.copy() for k in ('car', 'car2')}
ease = lambda t: t * t * (3 - 2 * t)


def pose(f):
    t = f / 24
    for (p, act, ph, hold), (l, r) in zip(M['folk'], base):
        k = .55 if p.kind in ('girl', 'boy') else 1.; T = 1.12 * (.86 if k < 1 else 1.)
        if act == 'w': p.walk(ph + t / T, .72 if k < 1 else 1., hold=hold); d = 1.43 * k * t / T; p.arm.location = l + Vector((math.sin(r) * d, -math.cos(r) * d, abs(math.sin(2 * math.pi * (ph + t / T))) * .02 * k - .012))
        else: p.stand(turn=ph + 6 * math.sin(t * 1.1 + ph), nod=3 * math.sin(t * .8 + ph))
    for k, v, s in (('car', 7.5, 1), ('car2', 7.0, -1)):
        o = M[k]; o.root.location = vb[k] + Vector((0, s * v * t, .006 * math.sin(t * 9))); [setattr(e, 'rotation_euler', (0, v * t / q, 0)) for e, q in o.wheels]
    e = ease(min(1, t / 4)); S.camera(sc, (2.9 - .15 * e, -.8 + .75 * e, 1.45 + .05 * e), (.35, 30, 3.8), 35, 8.8, 5.6)


if __name__ == '__main__':
    for f in range(a, z + 1):
        p = f'{out}/{f:04d}.exr'
        if os.path.exists(p): continue
        pose(f); sc.frame_set(f); S.render(sc, p, pct, spp)
