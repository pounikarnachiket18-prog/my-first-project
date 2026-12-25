"""Opening ideas, tried as stills (HOOKS=1 film.py H1,H2,H3 --at ...). Not part of the film until one is chosen."""
import math, numpy as np
from . import shells, world as W
from .shots import *
from .shots import shot, SHOWN, V, R, lp, ss, ease, put, stand, run, alive, orb, sky_l
shells.CUE += [(199.9, "H1", -.62, .66, .40, "willow", ("#ffb648", "#ffb648"), 0), (200.5, "H1", .62, .72, .42, "peony", ("#ff4f86", "#fff0d2"), 0), (200.72, "H1", -.30, .84, .30, "peony", ("#36d6e0", "#fff0d2"), 0), (200.2, "H1", .1, .9, .4, "crackle", ("#ffb648", "#fff0d2"), 0)]
HAND = V((.06, -.02, 1.95))
def cam_(u): return dict(cam=V((-.55, -2.25, .95)), at=V((.12, 0, 1.36)), lens=24, f=3.2)
def him(I, look, **k): stand(I, (.52, .16, 0), -62); I.hand("R", HAND+V((.05, .02, .06)), (-.3, 0, 1), (.5, 1, 0), 45, elbow=(-.4, -.6, -.2)); I.look(look, .8); alive(I, 0, k, 1)
@shot("H1", 200., 201.6, "roof", *[""]*8)
def _(E, I, H, t, u):
    put(H, (-.12, 0, 0), lp(-70, 60, u)); H.stand(); H.hand("R", HAND, (0, 0, 1), (0, -1, 0), 35, elbow=(-.6, -.2, .3)); H.look(V((-.5, -2.2, 1.4)), .5); alive(H, t, dict(joy=1), 2); him(I, H.eyes(), smile=1); H.dr = dict(turn=R(160), lift=.16); sky_l(E, t); return dict(cam_(u), focus=H.w("head"), light=((-1.6, -2.4, 2.1), (0, 0, 1.3), 38, "#ffd6ae"))
def ghost(n, blow, seed=4):
    """rose petals still holding the shape of a dancing woman; blow 0..1 tears them away"""
    g = np.random.default_rng(seed); k = g.choice(4, n, p=(.60, .22, .09, .09)); a = g.uniform(0, math.tau, n); q = g.random(n); P = np.zeros((n, 3)); z = 1.02*(1-q**.6); r = .13+.62*(1-z/1.02)**1.25
    P[:] = np.c_[np.cos(a)*r, np.sin(a)*r, z]; m = k == 1; z = 1.02+.42*q; r = .125+.045*np.sin((z-1.02)/.42*math.pi); P[m] = np.c_[np.cos(a)*r*1.15, np.sin(a)*r*.8, z][m]
    m = k == 2; d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P[m] = (d*(.085, .10, .125)+(0, 0, 1.59))[m]; m = k == 3; A, B = np.array((.14, 0, 1.40)), np.array((.18, -.02, 1.93)); P[m] = (A+(B-A)*q[:, None]+g.normal(size=(n, 3))*.028)[m]; P += (-.12, 0, 0)
    w = np.clip(blow*1.9-g.random(n)*1.0-.25*(1-P[:, 2]/1.9), 0, None)[:, None]; s = g.normal(size=(n, 3)); return P+w*(np.array((-1.5, -.7, .55))+s*(.55, .7, .5))+np.c_[np.sin(P[:, 2]*5+blow*6), np.cos(P[:, 2]*4+blow*5), np.zeros(n)]*w*.35, g.uniform(0, 6.28, (n, 3))+blow*5
@shot("H2", 210., 211.6, "roof", *[""]*8)
def _(E, I, H, t, u):
    him(I, V((-.12, 0, 1.5)), longing=.8, wonder=.5); P, Q = ghost(5200, lp(.05, 1, u)); SHOWN.add("ghost")
    if "ghost" not in E: E["ghost"] = W.petals("ghost", P, 5, "petal", (.75, 1.25))
    W.move_points(E["ghost"], P, Q); sky_l(E, t); return dict(cam_(u), focus=(-.12, 0, 1.4), light=((-1.6, -2.4, 2.1), (0, 0, 1.3), 30, "#cdd8ff"))
@shot("H3", 220., 221.6, "lane", *[""]*8)
def _(E, I, H, t, u):
    run(H, (0, -6-2.6*t, 0), 48, t); h = H.w("head"); c = h+V((-.62, 1.0, .02)); H.look(c, .8); H.hand("R", c+V((.22, -.42, -.36)), (-.4, .7, .1), (0, 0, -1), 12); alive(H, t, dict(joy=1), 2); H.dr = dict(wind=V((.3, 1.4, .25))); return dict(cam=c, at=h+V((.06, 0, -.12)), lens=17, f=2.8, focus=h, roll=-4)
