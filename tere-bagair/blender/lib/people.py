"""Where the townspeople are and what they do. Everyone is a function of film time, so shots cut together on the same crowd."""
import math, random, numpy as np
from mathutils import Vector as V
from . import crowd, world as W
MEN, ALL = crowd.MEN, crowd.NAMES; WOMEN = ALL[3:]
class Walker:
    """goes back and forth on a line; feet stay planted because the pose is locked to the distance covered"""
    def __init__(s, n, x, y0, d, lo, hi, z=0., ph=0, k=1., axis="y"): s.n, s.x, s.y0, s.d, s.lo, s.hi, s.z, s.ph, s.k, s.axis = n, x, y0, d, lo, hi, z, ph, k, axis; s.v = crowd.STEP[n]/crowd.T*k
    def at(s, t):
        f = round(t*30); q = s.lo+((s.y0-s.lo+s.d*s.v*f/30) % (s.hi-s.lo)); p = (s.x+.05*math.sin(q*.7+s.ph), q, s.z) if s.axis == "y" else (q, s.x, s.z); a = (180 if s.d > 0 else 0) if s.axis == "y" else (90 if s.d > 0 else -90); return s.n, f"w{(f+s.ph) % 36:02d}", p, a, s.k
class Still:
    def __init__(s, n, what, p, a, ph=0, k=1.): s.n, s.what, s.p, s.a, s.ph, s.k = n, what, p, a, ph, k
    def at(s, t): tag = f"t{(int(t*10)+s.ph) % 24:02d}" if s.what == "talk" else s.what; return s.n, tag, s.p, s.a+1.2*math.sin(t*.9+s.ph), s.k
def basket(p, r=.24):
    """cane basket heaped with marigolds"""
    W.lathe("basket", [(0, .02), (r*.8, .02), (r, .17), (r*1.06, .19), (r*.96, .19), (r*.9, .12), (0, .12)], W.stone("wood"), 24, p); g = np.random.default_rng(int(abs(p[1]*10))); a = g.uniform(0, 6.283, 130); q = r*np.sqrt(g.random(130)); z = .15+.15*(1-(q/r)**2)*g.uniform(.6, 1, 130); W.scatter("heap", np.c_[p[0]+np.cos(a)*q, p[1]+np.sin(a)*q, p[2]+z], W.flower_protos()["gold"], (1.0, 1.5), tilt=1.2)
def cast(st, E):
    r = random.Random(12); P = []
    if st == "lane":
        for i in range(24): d = 1 if i % 2 else -1; P.append(Walker(ALL[(i*5+i//6) % 6], d*r.uniform(.72, 1.02), -37+i*2.05+r.uniform(-.5, .5), d, -37, 12.5, 0, r.randrange(36), r.uniform(.95, 1.04)))
        for j, (x, y, sx) in enumerate(E["niche"]):      # evening prayer at the wall shrines
            if j % 3 == 1: P.append(Still(ALL[(j*2+1) % 6], "pray", (x-sx*.98, y+.02, 0), 90*sx, j))
        for j, (sx, y) in enumerate(((1, 7.6), (-1, .2), (1, -9.9), (-1, -15.2), (1, -21), (-1, -28))):      # flower sellers by the wall
            W.box("stool", (sx*1.40, y, .22), (.42, .42, .44), W.stone("wood"), .02); P.append(Still(MEN[j % 3], "sit", (sx*1.40, y, 0), -90*sx+12, j)); basket((sx*1.12, y+.52, 0)); basket((sx*1.18, y-.52, 0), .20)
        for j, (sx, y) in enumerate(((-1, 5.6), (1, -5.2), (-1, -11.2), (1, -17.4), (-1, -23.5))):      # neighbours talking
            P += [Still(WOMEN[j % 3], "talk", (sx*1.28, y+.36, 0), 0, j*5), Still(ALL[(j+2) % 6 if ALL[(j+2) % 6] != WOMEN[j % 3] else 0], "talk", (sx*1.24, y-.36, 0), 180, j*5+11)]
    elif st == "lake":
        for i in range(17):
            sx = 1 if i % 2 else -1; k = r.choice((2, 3, 5, 6, 8)); x = sx*r.uniform(4.2, 15); y, z = .9+.42*k, -.28+.165*k+.15; w = r.choice(("pray", "pray", "talk", "sit"))
            if w == "sit": P.append(Still(r.choice(MEN), "sit", (x, .9+.42*(k+1)+.0, z-.13), r.uniform(-12, 12), i))
            else: P.append(Still(ALL[i % 6], w, (x, y, z), r.uniform(-15, 15) if w == "pray" else 90*(-1)**i, i*3))
            if w == "talk": P.append(Still(ALL[(i+3) % 6], "talk", (x+.8*(-1)**i, y, z), -90*(-1)**i, i*3+9))
        for i in range(8): d = 1 if i % 2 else -1; P.append(Walker(ALL[(i*5) % 6], 8.4+.9*(i % 3), -20+i*5, d, -21, 21, 1.68, r.randrange(36), 1, "x"))
    elif st == "garden":
        for i in range(14): d = 1 if i % 2 else -1; P.append(Walker(ALL[(i*5) % 6], r.choice((-16.5, -15.6, 15.5, 16.6)) if i < 9 else -15.9, -27+i*3.9, d, -28, 28, .045, r.randrange(36), 1, "x"))
        for i in range(8): d = 1 if i % 2 else -1; P.append(Walker(ALL[(i*3+i//2) % 6], (1 if i % 4 < 2 else -1)*r.uniform(1.5, 2.2), 18+i*1.7, d, 17.5, 31, .05, r.randrange(36)))
    elif st == "roof":
        T = [q for q in E.get("tops", []) if 14 < math.hypot(q[0], q[1]) < 52 and q[1] > -14 and q[3] > 2.7]; r.shuffle(T)
        for i, (x, y, z, w) in enumerate(T[:44]): P.append(Still(ALL[i % 6], ("stand", "talk", "stand", "pray")[i % 4], (x+r.uniform(-.25, .25)*w, y+r.uniform(-.25, .25)*w, z), r.uniform(0, 360), i*3))
    return P
class People:
    def __init__(s, st, E): s.C = crowd.Crowd(); s.P = cast(st, E); s.on = s.P
    def cue(s, track, a, room=.80):
        """track: [(t, camera, [lead positions])]. Leaves out anyone who would block the lens or walk through the couple during this shot"""
        def clear(p):
            for t, c, L in track:
                q = V(p.at(t)[2]); h = q+V((0, 0, 1.)); d = c-h; d.z = max(0, abs(d.z)-1.)
                if d.length < 1.15 or any(((q-l)*V((1, 1, 0)) if False else V((q.x-l.x, q.y-l.y, 0))).length < room for l in L): return False
                for l in L:      # nobody between the lens and the couple
                    e = V((l.x-c.x, l.y-c.y, 0)); w = V((q.x-c.x, q.y-c.y, 0)); n = e.length
                    if n > .3 and 0 < w.dot(e)/n < n and abs(w.x*e.y-w.y*e.x)/n < .50 and c.z < 2.6: return False
            return True
        s.on = [p for p in s.P if clear(p)]
    def show(s, t): s.C.show([p.at(t) for p in s.on])
