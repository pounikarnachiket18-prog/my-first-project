"""The poster's picture, one real scene: seven people, what stands behind them, and everything that is watching. poster.py <out folder> <w> <h> <samples> <threads> [name=value ...]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/../blender'; sys.path.insert(0, B); sys.path.insert(0, B+'/shots')
out = sys.argv[1]; w, h, spp = [int(x) for x in sys.argv[2:5]]; th = int(sys.argv[5]); K = dict(hx=.0, hy=.9, hz=3.75, lens=30, cy=-6.2, cz=.75, tz=1.95, y0=2.6, op=.85, r=.95, dn=-.62, k=1.3, sx=0.); K.update({a: float(b) for a, b in (q.split('=') for q in sys.argv[6:])}); k = type('K', (), K); sys.argv[1:] = ['poster']
from lost import *; import hunt
from hunt import Anaconda, rear_spine
reset(); night(k.k); tr = Trail(.6, .2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -16, 16, -9, 34); woods(tr, 4.2, 30, 41, clear=lambda x, y: y < 7 and abs(x) < 3.4, n=620); an = Anaconda(17, k.r); P = crew7(); c = camera((0, -6, 1.6), (0, 0, 1.4), k.lens)
Q = [(0, -1.0, 0, 'stern'), (-.86, -.35, 8, 'shock'), (.86, -.35, -8, 'stern'), (-1.62, .25, 14, 'worry'), (1.62, .25, -14, 'worry'), (-2.3, .8, 18, 'shock'), (2.3, .8, -18, 'shock')]
E = [Watcher((x, y, z), 0, .9, s, 3+i, arms=False) for i, (x, y, z, s) in enumerate(((-2.9, 4.6, 2.3, 1.5), (3.0, 4.8, 2.8, 1.7), (-3.4, 5.4, 4.2, 1.8), (3.5, 5.6, 4.7, 1.6), (-2.5, 6., 5.6, 1.5), (2.4, 6.2, 6.0, 1.4)))]
mi = [Mist((x, y, z), r_, o, col, .5) for x, y, z, r_, o, col in ((-2.4, 3.4, .5, 3.2, .42, '#7fb0d8'), (2.6, 3.8, .6, 3.4, .42, '#7fb0d8'), (0, 6., 2.6, 5., .40, '#8fc4e8'))]
area((0, 7.5, 4.6), (0, 0, 2.2), 3.2, 2600, '#7fc0ff'); area((-3.4, 2.4, 2.6), (0, -.6, 1.2), 1., 620, '#5fa8ff'); area((3.4, 2.2, 2.6), (0, -.6, 1.2), 1., 760, '#ff8a3a'); area((.9, -4.4, 1.0), (0, -.8, 1.2), 1.2, 95, '#ffd0a0'); area((-.6, -2.6, 1.9), (0, .9, 3.6), .8, 230, '#ff9a58'); split_ink()
def f(t):
    an.at(t, rear_spine(tr, k.y0, k.hz, (k.hx, k.hy-k.y0+.9)), k.op, fwd=V3(.0, -1., k.dn))
    for i, (p, (x, y, yw, ex)) in enumerate(zip(P, Q)):
        p.place((x, y, tr.z(x, y)+.02), yw); s = 1 if i % 2 else -1; hl, hr = V3(-.30, -.10, .66), V3(.30, -.10, .66)
        if i == 0: hl, hr = V3(-.34, .02, .72), V3(.36, -.34, .92)
        p.pose(hl=hl, hr=hr, bob=-.02, lean=(5, 0, 3*s), head=(2, 0, 0 if i == 0 else 10*s), fl=(-.16, .05, .055), fr=(.16, -.07, .055)); i < 4 and act(p, t, [(0, ex)], look=((0, (0, .05) if i == 0 else (-.4*s, .5)),), blink=())
    [e.at(t, 1., (0, -.3)) for e in E]; [m.at(1.3*i, i) for i, m in enumerate(mi)]; aim(c, (0, k.cy, k.cz), (0, 0, k.tz)); c.data.lens = k.lens; c.data.shift_x = k.sx; focus(c, (0, -.8, 1.3), 6.)
f.__qualname__ = 'close'; os.makedirs(out, exist_ok=True); film(f, out, [20], w, h, spp, th)
