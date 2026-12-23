"""Animated shots. fn(A, t, d, T): cast, seconds into the shot, shot length, film time -> camera set-up for that frame."""
import math, bpy
from .shots import *; from .board import R0, CR, UP, HG, steeple, sheets, note, gunhand, tmp
from .life import *; from .life import START, LEN, FPS
from .anim import ss, ease
F = {}
def film(id, st, who=None, **kw):
    def g(f): F[id] = dict(set=st, f=f, who=who, **kw); return f
    return g
def lerp(a, b, k): return a+(b-a)*k
def V3(*a): return Vector(a)
def cam(a, b, k, hand=0., t=0, **kw):
    """move between two set-ups; hand = handheld sway in metres"""
    s = V3(wob(t, 1.3, .3), wob(t, 5.1, .22)*.5, wob(t, 8.7, .37)*.8)*hand; o = dict(a); o.update(kw)
    for n in ("cam", "at", "focus"):
        if n in a: o[n] = Vector(a[n]).lerp(Vector(b.get(n, a[n])), k)+(s if n == "cam" else s*.35 if n == "at" else V3(0, 0, 0))
    for n in ("lens", "roll"):
        if n in a: o[n] = lerp(a[n], b.get(n, a[n]), k)
    return o
def ready():
    """rest eye position used for framing, so the camera does not follow the breathing"""
    return None
@film("S09", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    j = A["Judge"]; place(j, J0); v, e = speak("L05", T); b = breath(t, .4); q = ss(1.35, 1.75, t)        # the question lands on "se judi hain"
    j.sit(lean=lerp(7, 10.5, ss(.1, .9, t))-.9*b+.5*wob(t, 2)); [j.hand(S, V3(*at)+V3(0, 0, .002*b), pt, bk, cu) for S, (at, pt, bk, cu) in steeple().items()]
    nod = 2.6*math.exp(-((t-.36)/.16)**2)+1.6*math.exp(-((t-1.05)/.18)**2); look = MW+V3(.012*wob(t, 3), 0, .07-.045*nod/2+.035*q+.010*wob(t, 6))
    j.look(look, .82, roll=1.2*wob(t, 4, .25)+3.2*q, gaze=MW+V3(0, 0, .085)+dart(t, 2.2, .014, .75))
    j.mix({"stern": lerp(.7, .3, q), "suspicious": .10+.2*q}, v, blink(t, (.12, 1.28)), {"eye-left-opened-up": .30, "eye-right-opened-up": .30, "eyebrows-left-up": .30*q+.10*e, "eyebrows-right-up": .22*q+.10*e})
    c0 = dict(cam=(.31, -1.30, 1.225), at=(0, -.19, 1.195), lens=74, f=2.4, focus=j.eyes(), hide=("Mon",)); return cam(c0, dict(cam=(.29, -1.12, 1.215), at=(0, -.21, 1.190), lens=80), ease(t/d*.8+.1), .003, t, focus=j.eyes())
@film("S14", "home", ("WOMAN", "HUSBAND"))
def _(A, t, d, T):
    w, h = A["Woman"], A["Husband"]; place(h, (-30, 0, 0)); place(w, W0); v, e = speak("L10", T); b = breath(t, .1, 2.3)      # quick shallow breaths
    side = path(t, [(0, 1.), (.16, 0.), (1.52, .85), (1.98, 0.)], .22); LK = LW+V3(0, 0, .13); HIM = V3(.4, -.35, 1.05)      # she checks on someone beside her, out of frame
    w.sit(lean=5+1.1*b+.6*wob(t, 1), twist=-3*side); [w.hand(S, at, pt, bk, cu) for S, (at, pt, bk, cu) in {"L": ((2.06, -.50, .798), (-.5, -1, -.05), UP, 16), "R": ((1.74, -.50, .798), (.5, -1, -.05), UP, 16)}.items()]
    look = LK.lerp(HIM, .16*side)+V3(.01*wob(t, 2.2), 0, .012*wob(t, 3.7)-.03*math.exp(-((t-.55)/.2)**2)); w.look(look, .8, roll=1.6*wob(t, 5, .3)-2.5*ss(1.6, 2.3, t), gaze=(LW+V3(0, 0, .16)).lerp(HIM, side*.62)+dart(t, 4.4, .012, .55))
    sw = math.exp(-((t-2.68)/.10)**2)
    w.mix({"pleading": .75, "nervous": .35, "fear": .28*side}, v, blink(t, (.17, .98, 1.50, 2.62)), {"mouth-compression": .5*sw, "eyebrows-left-inner-up": .12*e, "eyebrows-right-inner-up": .12*e})
    c0 = dict(cam=(1.72, -.94, 1.14), at=(1.9, -.185, 1.10), lens=54, f=2., focus=w.eyes()); return cam(c0, dict(cam=(1.75, -.86, 1.135), lens=57), ease(t/d*.7+.15), .006, t, focus=w.eyes())
