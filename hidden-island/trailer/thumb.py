"""The thumbnail's picture: the captain, and what is behind them. thumb.py <out folder> <w> <h> <samples> [threads] [name=value ...]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/../blender'; sys.path.insert(0, B); sys.path.insert(0, B+'/shots')
out = sys.argv[1]; w, h, spp = [int(x) for x in sys.argv[2:5]]; th = int(sys.argv[5]); K = dict(hx=-.62, hy=.55, hz=1.95, cx=.50, lens=25, cy=-1.75, cz=1.02, tz=1.36, tx=-.06, y0=2.3, op=1., r=.46, dn=-.10); K.update({k: float(v) for k, v in (a.split('=') for a in sys.argv[6:])}); k = SimpleNamespace(**K) if 'SimpleNamespace' in globals() else type('K', (), K); sys.argv[1:] = ['thumb']
from hunt import *; import hunt
reset(); dawn(**hunt.HUNT); tr = Trail(.6, .2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -16, 16, -9, 34); woods(tr, 3.2, 28, 41, clear=lambda x, y: y < 5 and abs(x) < 4.2, n=540); an = Anaconda(15, k.r); p = cast('captain'); c = camera((0, -6, 1.6), (0, 0, 1.4), k.lens)
area((2.4, -2.2, 2.4), (.5, 0, 1.3), .8, 95, '#fff0d8'); area((-2.6, -1.4, .5), (-.6, .6, 1.8), .9, 75, '#ffd9a8'); area((-1.6, 2.6, 3.6), (-.3, .6, 1.8), 1.2, 260, '#c9ffb0'); area((2.6, 2.2, 2.6), (.5, 0, 1.4), .9, 420, '#ff8a4a'); split_ink()
def f(t):
    z = tr.z(k.cx, 0); hd = V3(k.hx, k.hy, k.hz); an.at(t, rear_spine(tr, k.y0, k.hz, (k.hx, k.hy-k.y0+.9)), k.op, fwd=V3(.10, -1., k.dn)); p.place((k.cx, 0, z), 6); p.pose(hl=(-.30, -.30, 1.30), hr=(.34, -.30, 1.30), bob=-.05, lean=(6, 0, 4), head=(-6, 0, 0), fl=(-.15, .05, .055), fr=(.15, -.05, .055)); act(p, t, [(0, 'terror')], look=((0, (-.85, .45)),), blink=()); aim(c, (0, k.cy, k.cz), (k.tx, .3, k.tz)); c.data.lens = k.lens; focus(c, (k.cx, 0, 1.3), 7.)
f.__qualname__ = 'close'; os.makedirs(out, exist_ok=True); film(f, out, [20], w, h, spp, th)
