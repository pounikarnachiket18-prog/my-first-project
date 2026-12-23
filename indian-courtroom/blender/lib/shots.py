"""Every storyboard set-up: who does what, and where the camera is. World metres."""
from mathutils import Vector
V = Vector; B = .78; J0, C0, W0, H0 = (0, .06, 0), (-1.08, .06, 0), (1.9, .06, 0), (-1.9, .06, 0)
def place(a, loc, rz=0): a.__init__(a.rig.name.split("_")[0], loc, rz)
MW, MH = V((.37, -.98, 1.16)), V((.80, -.79, 1.16))
def court(A, je="stern", jv="_", jl=MW, jh=None, lean=8, ce="neutral", cl=(-1.0, -.7, B), ch=None, blink=0, head=.8, twist=0):
    j, c = A["Judge"], A["Clerk"]; place(j, J0); place(c, C0); j.sit(lean=lean, twist=twist); c.sit(lean=8)
    for S, (at, pt, bk, cu) in (jh or {"L": ((.20, -.50, B+.035), (-.35, -1, -.05), (0, 0, 1), 14), "R": ((-.20, -.50, B+.035), (.35, -1, -.05), (0, 0, 1), 14)}).items(): j.hand(S, at, pt, bk, cu)
    for S, (at, pt, bk, cu) in (ch or {"L": ((-.92, -.50, B+.035), (-.3, -1, -.05), (0, 0, 1), 16), "R": ((-1.24, -.50, B+.035), (.3, -1, -.05), (0, 0, 1), 16)}).items(): c.hand(S, at, pt, bk, cu)
    j.look(jl, head); c.look(cl, .8); j.face(je, jv, blink=blink); c.face(ce); return j, c
LW, LH = V((1.9, -.86, .93)), V((-1.9, -.86, .93)); T = .763
def homeset(A, we="nervous", wv="_", wl=None, he="cold", hv="_", hl=None, cops=False, wh=None, hh=None, wlean=6, hlean=6, gun=True, wt=0, ht=0, whead=.8, hhead=.8):
    w, h, i, c = A["Woman"], A["Husband"], A["Inspector"], A["Constable"]; place(w, W0); place(h, H0); place(i, (0.02, 2.15, 0) if cops else (0, 40, 0)); place(c, (.12, 3.0, 0) if cops else (1, 40, 0)); w.sit(lean=wlean, twist=wt); h.sit(lean=hlean, twist=ht)
    for S, (at, pt, bk, cu) in (wh or {"L": ((2.06, -.50, T+.035), (-.5, -1, -.05), (0, 0, 1), 16), "R": ((1.74, -.50, T+.035), (.5, -1, -.05), (0, 0, 1), 16)}).items(): w.hand(S, at, pt, bk, cu)
    # his right hand stays out of frame, resting on his thigh with the pistol, until the police see it
    hd = hh or {"L": ((-1.72, -.50, T+.035), (-.4, -1, -.05), (0, 0, 1), 16), "R": ((-2.13, -.22, .665), (-.15, -1, -.12), (-.75, .0, .65), 62)}
    for S, (at, pt, bk, cu) in hd.items(): h.hand(S, at, pt, bk, cu, thumb=20 if cu > 50 else None)
    w.look(wl or LW+V((0, 0, .13)), whead); h.look(hl or LH+V((0, 0, .13)), hhead); w.face(we, wv); h.face(he, hv); i.stand(); c.stand(); i.face("stern"); c.face("stern"); i.look((-1.9, 0, 1.0), .7); c.look((1.0, 0, 1.1), .6); return w, h, i, c
S = SHOTS = {}
def shot(id, st, **kw):
    def d(f): S[id] = dict(set=st, f=f, **kw); return f
    return d
# --- live feeds shown on the monitors / laptops
@shot("feed_w", "home")
def _(A): w, *_ = homeset(A); e = w.eyes(); return dict(cam=(1.9, -.98, 1.12), at=(1.9, e.y, e.z-.10), lens=33, res=(480, 624), ui="muted", dst="w")
@shot("feed_h", "home")
def _(A): _, h, *_ = homeset(A); e = h.eyes(); return dict(cam=(-1.9, -.98, 1.12), at=(-1.9, e.y, e.z-.10), lens=33, res=(480, 624), ui="live", dst="h")
@shot("feed_j", "courtroom")
def _(A): j, _ = court(A, jl=(.12, -1.05, 1.27)); e = j.eyes(); return dict(cam=(.12, -1.05, 1.30), at=(0, e.y, e.z-.04), lens=26, res=(960, 615), ui="live", dst="j")
@shot("t_court", "courtroom")
def _(A): court(A); return dict(cam=(.0, -3.9, 2.1), at=(0, .3, 1.35), lens=24)
@shot("t_home", "home")
def _(A): homeset(A, cops=True); return dict(cam=(.1, -2.9, 2.2), at=(0, .9, .85), lens=17)
