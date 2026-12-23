"""Animated shots. fn(A, t, d, T): cast, seconds into the shot, shot length, film time -> camera set-up for that frame."""
import math, bpy; from mathutils import Matrix
from .shots import *; from .board import R0, CR, UP, HG, steeple, sheets, note, gunhand, tmp
from .life import *; from .life import START, LEN, FPS
from .anim import ss, ease
F = {}
def film(id, st, who=None, **kw):
    def g(f): F[id] = dict(id=id, set=st, f=f, who=who, **kw); return f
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

# ================================================================ helpers
def seat(a, loc, t, lean, hands, look, gaze=None, E=None, v=None, bl=0, extra=None, sd=1., head=.8, roll=0, twist=0, sway=.5, T0=3.6, ev=1.):
    """seated performance: planted hands, breathing spine, drifting head, darting eyes, face"""
    b = breath(t, sd*1.3, T0); place(a, loc); a.sit(lean=lean-.9*b+sway*wob(t, sd), twist=twist+.4*sway*wob(t, sd*2.1, .2))
    for S, (at, pt, bk, cu) in hands.items(): a.hand(S, V(at)+V((0, 0, .0015*b)), pt, bk, cu+1.5*wob(t, sd*3.3, .3), thumb=20 if cu > 50 else None)
    lk = V(look); a.look(lk+V((.014*wob(t, sd*1.9), 0, .011*wob(t, sd*2.7))), head, roll=roll+1.1*wob(t, sd*4.1, .24), gaze=V(gaze if gaze is not None else look)+dart(t, sd*2.3, .013*ev, .8))
    a.mix(E or {}, v, bl, extra); return b
def mixh(a, b, k): return {S: tuple(V(p).lerp(V(q), k) if not isinstance(p, (int, float)) else lerp(p, q, k) for p, q in zip(a[S], b[S])) for S in a}
_BW = [("M", 1), ("A", 2), ("T", 1), ("E", 1.6), ("S", 1), ("O", 1.6), ("T", 1), ("I", 1.4), ("F", 1), ("a", 1.4), ("M", 1), ("U", 1.3), ("a", 1), ("T", 1), ("A", 2), ("_", 1.8)]
def babble(t, seed=0., rate=11.):
    """silent talking, for people we see but do not hear"""
    t = NOW[0]; L = sum(w for _, w in _BW); o = {}; a = .62+.38*math.sin(t*2.1+seed*3)
    for off in (-.035, 0, .035):
        x = ((t+off)*rate+seed*7.7) % L
        for n, w in _BW:
            if x < w: break
            x -= w
        if n != "_": o[n] = o.get(n, 0)+(.5 if off == 0 else .25)*(1 if n in "MF" else a)
    return o
def bump(t, c, w): return math.exp(-((t-c)/w)**2)
WH = {"L": ((2.06, -.50, .798), (-.5, -1, -.05), UP, 16), "R": ((1.74, -.50, .798), (.5, -1, -.05), UP, 16)}
HH = {"L": ((-1.72, -.50, .798), (-.4, -1, -.05), UP, 16), "R": ((-2.13, -.22, .665), (-.15, -1, -.12), (-.75, .0, .65), 62)}
EW, EH, EJ = V((1.9, -.19, 1.17)), V((-1.9, -.19, 1.20)), V((0, -.20, 1.27))      # where their eyes rest, for framing
HG = {"L": HG["L"], "R": (*HG["R"][:3], 56)}
AW, AH = V((1.9, -.86, 1.08)), V((-1.9, -.86, 1.09))                             # their webcams
SW, SH = MW+V((0, 0, .08)), MH+V((0, 0, .08))                                     # the two monitors, as the judge looks at them
def woman(A, t, E, v=None, look=None, hands=None, lean=6, **k): return seat(A["Woman"], W0, t, lean, hands or WH, look or AW, E=E, v=v, sd=1.1, T0=2.5, **k)
def husband(A, t, E, v=None, look=None, hands=None, lean=6, **k): return seat(A["Husband"], H0, t, lean, hands or HH, look or AH, E=E, v=v, sd=2.4, T0=4.2, sway=.35, **k)
def judge(A, t, E, v=None, look=None, hands=None, lean=8, **k): return seat(A["Judge"], J0, t, lean, hands or R0, look or SW, E=E, v=v, sd=.7, **k)
def clerk(A, t, look=(-1.05, -.66, .86), hands=None, E=None, **k): return seat(A["Clerk"], C0, t, 8, hands or CR, look, E=E or {"neutral": 1}, sd=3.2, **k)
def away(A, *n):
    for q in n:
        if q in A: place(A[q], (0, 60, 0))
def gun(h):
    e = bpy.data.objects.get("KEEP_pistol")
    if not e:
        e = S.pistol(h.grip("R")); e.name = "KEEP_pistol"
        for o in e.children_recursive: o.name = "KEEP_"+o.name[4:]
    e.matrix_world = h.grip("R")@Matrix.Translation((.022, 0, -.004)); return e
from . import sets as S
def door(a): bpy.data.objects["DoorPivot"].rotation_euler[2] = a
FR = lambda k, f: __import__("os").path.join(stage.B, "..", "..", "frames", k+"_ui", f"{max(1, f):04d}.jpg")
def feed(k, t, off=0): return FR(k, min(LEN2[k], int(round(NOW[0]*FPS))+1+off))

# ================================================================ live feeds seen on the screens (rendered first)
LIKE = dict(fw02="S02", fw08="S08", fh08="S08", fw10="S10", fj11="S11", fw21="S21", fh21="S21", fam="S07"); LEN2 = {k: LEN[s] for k, s in LIKE.items()}
FW, FH = dict(cam=(1.9, -.98, 1.12), at=(1.9, -.19, 1.075), lens=33), dict(cam=(-1.9, -.98, 1.12), at=(-1.9, -.19, 1.105), lens=33)
@film("fw02", "home", ("WOMAN",), res=(480, 624), n=LEN2["fw02"], like="S02", ui=lambda f: "live" if f < 27 else "muted")
def _(A, t, d, T): woman(A, t, {"pleading": .7, "nervous": .4}, babble(t, 1), bl=blink(t, (.55, 1.4)), roll=1.5*wob(t, 7, .5)); return dict(FW)
@film("fw08", "home", ("WOMAN",), res=(480, 624), n=LEN2["fw08"], like="S08", ui=lambda f: "muted")
def _(A, t, d, T): k = ss(1.5, 1.9, t)*(1-ss(2.2, 2.5, t)); woman(A, t, {"pleading": .8, "nervous": .3}, {} if t > 1.55 else babble(t, 2.2), look=AW, gaze=AW.lerp(V((.5, -.4, 1.05)), .5*k), bl=blink(t, (.4, 1.5, 2.45))); return dict(FW)
@film("fh08", "home", ("HUSBAND",), res=(480, 624), n=LEN2["fh08"], like="S08", ui=lambda f: "live")
def _(A, t, d, T): husband(A, t, {"cold": 1.}, bl=blink(t, (1.05,)), roll=2.5*ss(1.3, 2.1, t)); return dict(FH)
@film("fw10", "home", ("WOMAN",), res=(480, 624), n=LEN2["fw10"], like="S10", ui=lambda f: "muted")
def _(A, t, d, T): v, e = speak("L06", START["S10"]+t); woman(A, t, {"pleading": .7, "nervous": .4}, v, look=AW+V((0, 0, -.05*bump(t, .3, .15))), gaze=AW.lerp(V((.5, -.4, 1.05)), .45*bump(t, .62, .12)), bl=blink(t, (.6, 1.45)), extra={"eyebrows-left-inner-up": .15*e, "eyebrows-right-inner-up": .15*e}); return dict(FW)
@film("fj11", "courtroom", ("JUDGE",), res=(960, 615), n=LEN2["fj11"], like="S11", ui=lambda f: "live")
def _(A, t, d, T): v, e = speak("L07", START["S11"]+t); judge(A, t, {"stern": .6}, v, look=(.12, -1.05, 1.27), extra={"eyebrows-left-up": .35*ss(.3, .55, t), "eyebrows-right-up": .25*ss(.3, .55, t)}); return dict(cam=(.12, -1.05, 1.30), at=(0, -.20, 1.23), lens=26, hide=("Mon",))
def turn(t): return ease((t-1.05)/.34)
@film("fw21", "home", ("WOMAN",), res=(480, 624), n=LEN2["fw21"], like="S21", ui=lambda f: "muted")
def _(A, t, d, T): k = turn(t); w = woman(A, t, {"nervous": .7*(1-k), "fear": k}, look=AW.lerp(V((1.0, 2.5, 1.5)), k), gaze=AW.lerp(V((.9, 2.5, 1.5)), ease((t-.98)/.12)), lean=6-6*k, twist=38*k, head=lerp(.8, .62, k), bl=blink(t, (.35, 1.12))); return dict(cam=(1.9, -.98, 1.12), at=(1.9, lerp(-.19, 0, k), lerp(1.075, 1.13, k)), lens=33)
@film("fh21", "home", ("HUSBAND",), res=(480, 624), n=LEN2["fh21"], like="S21", ui=lambda f: "live")
def _(A, t, d, T): k = turn(t); husband(A, t, {"cold": 1-k, "shock": .8*k}, look=AH.lerp(V((-1.0, 2.5, 1.5)), k), gaze=AH.lerp(V((-.9, 2.5, 1.5)), ease((t-.98)/.12)), lean=6-6*k, twist=-38*k, head=lerp(.8, .62, k), bl=blink(t, (1.10,))); return dict(cam=(-1.9, -.98, 1.12), at=(-1.9, lerp(-.19, 0, k), lerp(1.105, 1.16, k)), lens=33)

# ================================================================ the film
@film("S01", "courtroom")
def _(A, t, d, T):
    judge(A, t, {"stern": .8}, hands=steeple(), bl=blink(t, (.7,))); w = .012*math.sin(t*9)
    clerk(A, t, hands={"L": CR["L"], "R": ((-1.14+w, -.52+.006*math.sin(t*23), B+.036), (.3, -1, -.05), UP, 38)}, bl=blink(t, (1.2,)))
    return cam(dict(cam=(-.80, -3.85, 1.80), at=(-.14, 0, 1.40), lens=30), dict(cam=(-.66, -3.30, 1.70), at=(-.10, 0, 1.36)), ease(t/d*.7+.15))
@film("S02", "courtroom")
def _(A, t, d, T):
    j = A["Judge"]; away(A, "Clerk"); place(j, (.16, -.20, 0)); j.sit(lean=16+.3*wob(t, 1)); j.hand("R", *R0["R"]); tip = V((.33, -.72, 1.03)).lerp(V((.431, -.945, .947)), ease((t-.12)/.62)); tip = tip.lerp(V((.41, -.86, .965)), ease((t-.98)/.5))
    j.press("L", tip, (.05, -1, .10), (-.15, .1, 1), 74, 6); j.look(SW); return cam(dict(cam=(.03, -.42, 1.20), at=(.385, -.96, 1.10), lens=36, f=2.4, focus=(.43, -.95, 1.0), scr={"w": feed("fw02", t), "h": feed("fh08", t)}), dict(cam=(.06, -.46, 1.17), at=(.395, -.96, 1.075), lens=39), ease(t/d*.8+.1), .002, t)
@film("S03", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    k = ss(.35, .8, t); judge(A, t, {"stern": lerp(.8, .35, k), "suspicious": .75*k}, look=SW+V((0, 0, .02)), hands=steeple(), lean=10+1.5*k, roll=4*k, bl=blink(t, (.28,)), extra={"eye-left-opened-up": .2, "eye-right-opened-up": .2})
    return cam(dict(cam=(.60, -1.32, 1.25), at=(.01, -.21, 1.185), lens=78, f=2.4, focus=A["Judge"].eyes(), hide=("Mon",)), dict(lens=86, cam=(.58, -1.26, 1.24)), ease(t/d*.8+.1), .002, t, focus=A["Judge"].eyes())
@film("S04", "courtroom")
def _(A, t, d, T):
    k = ease((t-.35)/.95); r = ease((t-1.62)/.6); w = V((-.13, -.44, B+.032)).lerp(V((-.44, -.40, B+.032)), k); nt = V((w.x-.20, w.y-.07, B+.0085)); back = V(R0["R"][0]); h = w.lerp(back, r)+V((0, 0, .05*math.sin(math.pi*r)))
    pt = V((-.95, -.35, -.12)).lerp(V((.35, -1, -.05)), r); judge(A, t, {"stern": .9}, look=SW, head=.6, hands={"L": R0["L"], "R": (h, pt, UP, lerp(8, 14, r))}, bl=blink(t, (.9,)))
    g = ease((t-1.75)/.6); cl = V(CR["L"][0]).lerp(V((-.80, -.44, B+.034)), g)+V((0, 0, .03*math.sin(math.pi*g))); see = ease((t-.75)/.3)
    clerk(A, t, look=V((-1.1, -.62, .86)).lerp(nt, see), hands={"L": (cl, V((-.3, -1, -.05)).lerp(V((.75, -.65, -.12)), g), UP, 14), "R": CR["R"]}, E={"neutral": 1-see, "suspicious": .8*see}, bl=blink(t, (.72, 2.3)), extra={"eyebrows-left-up": .4*see, "eyebrows-right-up": .4*see})
    note(nt, -.25); return cam(dict(cam=(-.28, -1.74, 1.50), at=(-.38, -.05, 1.10), lens=28, f=4, focus=(-.4, -.1, 1.1)), dict(cam=(-.56, -1.66, 1.48), at=(-.55, -.08, 1.07), lens=29), ease(t/d*.85+.05), .002, t)
@film("S05", "courtroom")
def _(A, t, d, T):
    k = ease((t-.05)/.6); p = ease((t-1.35)/.8); c = V((-.92, -.38, B+.05)).lerp(V((-.738, -.490, B+.031)), k)+V((-.055*p, .024*p, 0)); r = ease((t-.0)/.7)
    judge(A, t, {"stern": .8}, hands={"L": R0["L"], "R": (V((-.36, -.40, B+.030)).lerp(V(R0["R"][0]), r), V((-.85, -.5, -.10)).lerp(V((.35, -1, -.05)), r), UP, 12)}); clerk(A, t, look=(-.7, -.55, B), hands={"L": (c, (.80, -.60, -.14), UP, 11), "R": CR["R"]})
    note((-.62-.055*p, -.545+.024*p, B+.0085), .10+.06*p); return cam(dict(cam=(-.60, -.90, B+.38), at=(-.62, -.52, B), lens=40, f=3.2, focus=(-.62, -.55, B), ev=.1), dict(cam=(-.615, -.83, B+.29), at=(-.645, -.53, B), lens=46), ease(t/d*.8+.05), .001, t)
@film("S06", "home", ("WOMAN",))
def _(A, t, d, T):
    g = .5+.5*math.sin(t*4.4); q = .5+.5*math.sin(t*4.4-.9); up = ss(.1, .5, t)
    woman(A, t, {"pleading": .85}, babble(t, 3.1), look=AW+V((0, 0, -.02+.05*wob(t, 9, .6))), lean=8+1.5*math.sin(t*2.2), roll=3*wob(t, 5, .5), bl=blink(t, (.6, 1.75)), hands={"L": ((2.09, -.44, .80+up*(.05+.07*g)), (-.35, -1, .25*up), (.35, 0, 1), 20), "R": ((1.75, -.45, .80+up*(.03+.06*q)), (.45, -1, .2*up), (-.35, 0, 1), 20)})
    return cam(dict(cam=(1.02, -1.52, 1.38), at=(1.84, -.25, 1.02), lens=41, f=4, focus=A["Woman"].eyes()), dict(cam=(1.42, -1.66, 1.34), at=(1.92, -.24, 1.03)), ease(t/d*.85+.07), .003, t, focus=A["Woman"].eyes())
@film("S07", "home", ("WOMAN",))
def _(A, t, d, T):
    k = ss(.0, .5, t); sw = bump(t, 1.6, .12); woman(A, t, {"nervous": .5, "pleading": .55}, look=AW.lerp(V((2.25, -.62, .95)), .55+.45*k), gaze=(2.2, -.66, .88), head=.75, lean=5, roll=-2-2*k, bl=blink(t, (.22, 1.25)), extra={"mouth-compression": .5*sw}, ev=.6)
    return cam(dict(cam=(1.52, -1.08, 1.16), at=(1.93, -.02, 1.275), lens=49, f=2.4, focus=A["Woman"].eyes()), dict(cam=(1.55, -1.0, 1.165), lens=51), ease(t/d*.7+.15), .003, t, focus=A["Woman"].eyes())
@film("S08", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    k = ease((t-.75)/.6); judge(A, t, {"stern": 1.}, look=SW.lerp(SH, k), head=.9); return cam(dict(cam=(.36, .27, 1.44), at=(.44, -.90, 1.15), lens=37, f=2.8, focus=(.37, -.98, 1.16), scr={"w": feed("fw08", t), "h": feed("fh08", t)}), dict(cam=(.40, .22, 1.43), at=(.66, -.84, 1.15), lens=41, focus=(.80, -.79, 1.16)), k, .002, t)
@film("S10", "courtroom", ("JUDGE",))
def _(A, t, d, T): judge(A, t, {"stern": 1.}); return cam(dict(cam=(.27, -.44, 1.205), at=(.375, -.98, 1.150), lens=37, f=5, focus=(.37, -.98, 1.16), scr={"w": feed("fw10", t), "h": feed("fh08", t)}), dict(cam=(.285, -.50, 1.19), at=(.375, -.98, 1.14)), ease(t/d*.8+.1), .002, t)
@film("S11", "home", ("HUSBAND",))
def _(A, t, d, T):
    tap = .010*max(0, math.sin(t*13)); hh = {"L": ((-1.72, -.50, .798+tap*.4), (-.4, -1, -.05), UP, 16+tap*900), "R": HH["R"]}; husband(A, t, {"cold": 1.}, hands=hh, lean=4)
    return cam(dict(cam=(-1.66, .16, 1.36), at=(-1.955, -.86, .845), lens=66, f=3.5, focus=(-1.9, -.85, .94), scr={"j": feed("fj11", t)}), dict(cam=(-1.68, .09, 1.335), lens=69), ease(t/d*.8+.1), .003, t)
@film("S12", "home", ("HUSBAND",))
def _(A, t, d, T):
    v, e = speak("L08", T); s = path(t, [(0, 0.), (.88, 1.), (1.17, 0.)], .13); q = ss(2.3, 2.7, t)       # his eyes slip to her just before the lie
    husband(A, t, {"cold": .9, "stern": .15+.2*bump(t, 1.9, .5), "knowing": .35*q}, v, look=AH+V((0, 0, -.02*bump(t, .45, .15)-.03*bump(t, 2.2, .2))), gaze=AH.lerp(V((-.4, -.35, 1.05)), .55*s), bl=blink(t, (.86, 2.86)), roll=2.2*q, lean=6+2*ss(1.1, 1.8, t))
    return cam(dict(cam=(-2.03, -1.28, 1.13), at=(-1.9, -.20, 1.13), lens=68, f=2.4, focus=A["Husband"].eyes()), dict(cam=(-2.0, -1.16, 1.13), at=(-1.9, -.21, 1.135), lens=74), ease(t/d*.8+.1), .002, t, focus=A["Husband"].eyes())
@film("S13", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    v, e = speak("L09", T); g = path(t, [(0, 0.), (.45, 1.), (2.2, .55), (3.45, 1.), (5.3, .3)], .45); q = ss(4.3, 4.9, t); p = ss(2.3, 2.7, t)*(1-ss(3.3, 3.6, t))
    hd = {"L": R0["L"], "R": (V((-.20, -.48, B+.04)).lerp(V((-.17, -.36, B+.13)), g)+V((.012*wob(t, 3, .6), 0, .014*e*g)), V((.35, -1, -.05)).lerp(V((.25, -.80, .38)), g), V((0, 0, 1)).lerp(V((-.5, -.1, .8)), g), lerp(14, 28, g))}
    judge(A, t, {"stern": lerp(.7, .3, q), "suspicious": .15+.5*q}, v, look=SW+V((0, 0, .02-.05*bump(t, .3, .16)-.05*bump(t, 1.55, .2)-.03*bump(t, 2.75, .2))), hands=hd, lean=9+3*ss(3.3, 4.2, t), roll=1.5*p+4*q, bl=blink(t, (.5, 2.35, 3.5)), extra={"eye-left-opened-up": .28, "eye-right-opened-up": .28, "eyebrows-left-up": .35*q+.12*e, "eyebrows-right-up": .3*q+.12*e})
    a = lerp(-.24, .34, ease(t/d*.9+.05)); R_ = lerp(1.06, .98, t/d); return cam(dict(cam=(R_*math.sin(a), -.20-R_*math.cos(a), 1.15), at=(0, -.21, 1.19), lens=62, f=2.6, focus=A["Judge"].eyes(), hide=("Mon",)), {}, 0, .002, t, focus=A["Judge"].eyes())
@film("S15", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    v, e = speak("L11", T); k = ss(2.55, 3.2, t); g = path(t, [(0, 0.), (.55, 1.), (1.9, 0.), (3.2, 1.), (4.4, .4)], .4)
    hd = {"L": R0["L"], "R": (V(R0["R"][0]).lerp(V((-.19, -.44, B+.11)), g)+V((0, 0, .012*e*g)), V((.35, -1, -.05)).lerp(V((.15, -1, .40)), g), V((0, 0, 1)).lerp(V((-.55, 0, .75)), g), lerp(14, 26, g))}
    judge(A, t, {"neutral": 1-k, "stern": .35+.2*k, "knowing": .35*k}, v, look=V((.12, -1.2, 1.24))+V((0, 0, -.06*bump(t, .25, .17)-.06*bump(t, 1.5, .25)-.05*bump(t, 4.6, .22))), hands=hd, lean=5+5*k, roll=2.5*k, bl=blink(t, (.62, 2.35, 3.9)), extra={"eyebrows-left-up": .28*k+.1*e, "eyebrows-right-up": .28*k+.1*e, "eye-left-opened-up": .22, "eye-right-opened-up": .22})
    return cam(dict(cam=(.02, -1.40, 1.00), at=(0, -.2, 1.17), lens=54, f=2.8, focus=A["Judge"].eyes(), hide=("Mon",)), dict(cam=(-.03, -1.28, 1.02), at=(0, -.2, 1.175)), ease(t/d*.85+.05), .002, t, focus=A["Judge"].eyes())
def two(z, tilt=0): return {"L": ((.165, -.36, z), (-.35, -1, -.05), (.75, .1, -.45), 38), "R": ((-.165, -.36, z), (.35, -1, -.05), (-.75, .1, -.45), 38)}
@film("S16", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    k = ease((t-.05)/.75); z = lerp(B+.055, B+.185, k)-.010*bump(t, .92, .12); tl = lerp(.08, .42, k); k2 = ss(1.0, 1.4, t)
    judge(A, t, {"stern": .8, "neutral": .2}, babble(t, .4, 7) if t > 1.65 else {}, look=V((0, -.52, 1.02)), head=.72, gaze=V((.05*math.sin(t*3), -.52, z+.05)), hands=two(z-.045), lean=7-2*k, bl=blink(t, (.95,)), extra={"mouth-compression": .3*bump(t, .4, .3)})
    sheets((0, -.50, z), 0, tl, 14); return cam(dict(cam=(-.52, -1.66, 1.30), at=(.0, -.20, 1.00), lens=39, f=4, focus=A["Judge"].eyes()), dict(cam=(-.46, -1.56, 1.42), at=(.0, -.16, 1.12), lens=41), ease(t/d*.85+.05), .002, t, focus=A["Judge"].eyes())
def leaf(k, at, w=.21, h=.297):
    """a page being turned over its left edge; k 0 flat on the stack .. 1 turned"""
    n = 14; P = []; F_ = []; x = z = 0.
    for i in range(n+1):
        u = i/n; P += [(x-w/2, -h/2, z+.0012), (x-w/2, h/2, z+.0012)]; a = math.pi*ease(min(1, max(0, k*1.45-.45*(1-u)*(1 if k < .5 else 1))))*.985; x += math.cos(a)*w/n; z += math.sin(a)*w/n
        if i < n: F_.append((2*i, 2*i+2, 2*i+3, 2*i+1))
    me = bpy.data.meshes.new("TMP_leaf"); me.from_pydata(P, [], F_); uv = me.uv_layers.new()
    for f_ in me.polygons:
        for l in f_.loop_indices: vi = me.loops[l].vertex_index; uv.data[l].uv = ((vi//2)/n, vi % 2)
    me.materials.append(S.imgmat("top_m", S.A+"/build/scr_order.png", 0, .85)); me.polygons.foreach_set("use_smooth", [True]*n); o = bpy.data.objects.new("TMP_leaf", me); bpy.context.scene.collection.objects.link(o); o.location = at; return V(at)+V((P[-1][0], 0, P[-1][2]))
@film("S17", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    k = min(1, max(0, (t-.55)/.85)); top = V((0, -.66, B+.054)); sheets((0, -.66, B+.052), 0, .0, 18); edge = leaf(k, top) if 0 < k < 1 else (leaf(0, top) if k == 0 else top+V((-.105, 0, 0)))
    rest = V((.20, -.42, B+.040)); g = ease((t-.28)/.27); rel = ease((t-.55-.85*.52)/.4); hp = rest.lerp(V((edge.x+.045, -.52, max(edge.z+.015, B+.07))), g*(1-rel)) if k > 0 or g else rest
    rd = ease((t-.1)/1.9); judge(A, t, {"stern": .7}, babble(t, 1.5, 11), look=V((0, -.60, B+.06)), head=.72, gaze=V((-.07+.14*((t*1.6) % 1), -.60-.05*rd, B+.05)), lean=9, hands={"L": (hp, V((-.55, -1, -.10)).lerp(V((-.75, -.7, -.2)), g*(1-rel)), UP, lerp(14, 34, g*(1-rel))), "R": ((-.23, -.36, B+.034), (.35, -1, -.05), UP, 14)}, bl=blink(t, (.6, 1.7)), extra={"eyebrows-left-up": .2, "eyebrows-right-up": .2})
    return cam(dict(cam=(-.16, -1.20, 1.04), at=(.0, -.30, 1.06), lens=30, f=4, focus=A["Judge"].eyes()), dict(cam=(-.05, -1.16, 1.06), at=(0, -.31, 1.05)), ease(t/d*.8+.1), .002, t, focus=A["Judge"].eyes())
@film("S18", "home", ("HUSBAND",))
def _(A, t, d, T):
    k = ease((t-.55)/1.1); husband(A, t, {"cold": 1-k, "angry": .75*k, "stern": .3}, look=V((-1.9, -1.0, 1.10)), lean=lerp(7, 37, k), roll=3*k, bl=blink(t, (.5, 1.75)), extra={"mouth-compression": .3*k, "nose-left-elevation": .15*k})
    return cam(dict(cam=(-1.88, -.95, 1.04), at=(-1.9, -.2, 1.13), lens=31, f=3.2, focus=A["Husband"].eyes()), dict(cam=(-1.88, -.93, 1.03), at=(-1.9, -.4, 1.045), lens=34), k, .001, t, focus=A["Husband"].eyes())
@film("S19", "home", ("HUSBAND",))
def _(A, t, d, T):
    v, e = speak("L14", T); s = path(t, [(0, 0.), (1.82, 1.), (2.45, .15)], .22); husband(A, t, {"angry": .45*(1-s), "cold": .6, "knowing": .5*s}, v, look=AH.lerp(V((-.7, -.5, 1.1)), .30*s)+V((0, 0, -.04*bump(t, .15, .12)-.03*bump(t, 1.3, .2))), gaze=AH.lerp(V((-.5, -.4, 1.05)), .7*s), lean=20-4*s, roll=3*s, bl=blink(t, (.4, 1.80)), hands={"L": ((-1.72, -.47, .80+.05*bump(t, .9, .45)), (-.35, -1, .02), UP, 18), "R": HH["R"]}, extra={"eyebrows-left-up": .2*e, "eyebrows-right-up": .2*e})
    return cam(dict(cam=(-2.42, -1.04, 1.10), at=(-1.87, -.33, 1.075), lens=46, f=2.6, focus=A["Husband"].eyes()), dict(cam=(-2.36, -1.02, 1.10), lens=49), ease(t/d*.8+.1), .004, t, focus=A["Husband"].eyes())
KN = (.10, .32, .54)
@film("S20", "home", ("INSPECTOR", "CONSTABLE"))
def _(A, t, d, T):
    i, c = A["Inspector"], A["Constable"]; door(0); w = min([abs(t-q) for q in KN]); hit = max(0, 1-w/.09); low = ease((t-.78)/.55); pull = .075*(1-ease(hit))*(1 if t < .66 else 0); b = breath(t, .3)
    place(i, (.16, 3.16, 0)); i.stand(); i.P.rot("spine03", x=1.5*b); li = ss(1.0, 1.5, t)-ss(2.1, 2.45, t); i.look(V((-.1, 2.4, 1.45)), .8, roll=7*li, gaze=V((-.05, 2.6, 1.42))+dart(t, 3, .02)); i.mix({"stern": .9}, {}, blink(t, (.85, 2.0)))
    h = V((-.045, 2.825+pull, 1.40+.012*(pull > 0))).lerp(V((-.02, 3.02, 1.08)), low); i.hand("R", h, V((.0, -1, .0+.30*pull/.075)).lerp(V((-.1, -.8, .1)), low), (.35, .1, 1), lerp(70, 24, low), thumb=lerp(50, 14, low))
    place(c, (.62, 3.36, 0)); c.stand(); c.mix({"stern": 1}, {}, blink(t, (1.4,))); c.look((-.1, 2.4, 1.4)); return cam(dict(cam=(-.62, 3.72, 1.62), at=(.03, 2.70, 1.56), lens=27, f=5.6, focus=(-.02, 2.66, 1.5), light=((-.7, 3.75, 2.5), (.05, 2.65, 1.5), 22)), dict(cam=(-.58, 3.64, 1.60), lens=29), ease(t/d*.8+.1), .003+.004*hit, t)
@film("S21", "courtroom", ("JUDGE",))
def _(A, t, d, T): judge(A, t, {"stern": 1}); k = ease((t-.8)/1.5); return cam(dict(cam=(.02, .06, 1.42), at=(.57, -.89, 1.14), lens=36, f=5, focus=(.55, -.88, 1.16), hide=("Judge",), scr={"w": feed("fw21", t), "h": feed("fh21", t)}), dict(cam=(.10, -.07, 1.38), at=(.58, -.89, 1.15), lens=39), k, .002, t)
def walk(a, t, start, rz, step=.58, T_=.46, ph=0., look=(0, 0), arm=.13):
    """planted-foot walk from a start point, heading along rz (0 = into the room)"""
    q = t+ph; y0 = (ph/T_-.62)*step; loc = V(start)-Matrix.Rotation(rz, 3, 'Z')@V((0, -y0, 0)); place(a, loc, rz); an.Walk(a.P, step, T_, 5, .06, arm).pose(q, look); return a
from . import anim as an
@film("S22", "home")
def _(A, t, d, T):
    k = ease((t-.0)/.24); door(1.47*k+.05*math.exp(-((t-.30)/.07)**2)-.10*bump(t, .42, .09)); hold(A, t, 1.1)
    i = walk(A["Inspector"], t, (.0, 3.42, 0), 0., look=(-24*ss(.6, 1.1, t), 2)); i.mix({"stern": 1.}, {}, blink(t, (.5,))); c = walk(A["Constable"], t, (.10, 4.35, 0), 0., ph=.31, look=(12, 2)); c.mix({"stern": 1.}, {})
    sh = .012*bump(t, .24, .10); return cam(dict(cam=(.42, -.62, .94), at=(.0, 2.1, 1.30), lens=33, f=5, focus=i.eyes()), dict(cam=(.40, -.42, .92), at=(-.02, 1.9, 1.34), lens=35), ease(t/d*.8+.1), .005+sh, t*1.6, focus=i.eyes())
def hold(A, t, s=1., wl=(.2, 1.9, 1.5), hl=(-.3, 1.9, 1.5)):
    """the couple frozen mid-turn when the door opens"""
    if "Woman" in A: woman(A, t, {"fear": s*.9}, look=wl, twist=30, head=.6, lean=3, bl=blink(t, (.62,)), hands={"L": ((2.08, -.46, .80), (-.35, -1, -.05), UP, 20), "R": ((1.74, -.46, .80), (.5, -1, -.05), UP, 22)})
    if "Husband" in A: husband(A, t, {"shock": .85*s}, look=hl, twist=-30, head=.6, lean=3, hands=HG, bl=blink(t, (1.0,))); gun(A["Husband"])
@film("S23", "home")
def _(A, t, d, T):
    door(1.47); hold(A, t, 1., (.2, 1.4, 1.5), (-.5, 1.4, 1.5)); i = walk(A["Inspector"], t, (-.02, 1.92, 0), -.42, step=.50, T_=.50, look=(-10, 3)); i.mix({"stern": 1.}, {}); c = walk(A["Constable"], t, (.14, 2.72, 0), .28, step=.50, T_=.50, ph=.3, look=(14, 3)); c.mix({"stern": 1.}, {})
    return cam(dict(cam=(-3.10, -2.70, 1.50), at=(.02, .55, 1.02), lens=25), dict(cam=(-3.18, -2.92, 1.72), at=(.24, .55, .96), lens=24), ease(t/d*.85+.05), .002, t)
@film("S24", "home", ("HUSBAND",))
def _(A, t, d, T):
    h = A["Husband"]; g = ss(.45, .75, t); hd = {"L": HG["L"], "R": (V(HG["R"][0])+V((.0, .02*g, -.02*g+.0015*math.sin(t*40)*g)), HG["R"][1], HG["R"][2], 54+5*g)}; husband(A, t, {"shock": .8}, look=(-.3, 2, 1.5), twist=-20, head=.5, hands=hd); gun(h); q = V((-2.27, -.02, .60)); k = ease((t+.05)/.7)
    return cam(dict(cam=(-3.02, .0, 1.08), at=(-2.02, .02, 1.02), lens=46, f=3.2, focus=(-2.05, 0, 1.0), light=((-3.3, -.6, 1.6), tuple(q), 14)), dict(cam=(-3.0, .02, .85), at=(q.x, q.y-.09, q.z-.03), focus=(q.x, q.y-.08, q.z), lens=52), k, .003, t)
@film("S25", "home", ("HUSBAND", "INSPECTOR", "CONSTABLE"))
def _(A, t, d, T):
    v, e = speak("L17", T); h, i, c = A["Husband"], A["Inspector"], A["Constable"]; door(1.47); ar = ease((t-.75)/.55); hit = bump(t, 1.34, .10)
    husband(A, t, {"shock": .55, "fear": .35, "nervous": .3}, v, look=AH+V((0, 0, .03-.02*hit)), lean=5+2.5*hit, hands=HG, gaze=AH.lerp(V((-1.2, .3, 1.3)), .55*ss(1.45, 1.55, t)*(1-ss(1.9, 2.0, t))), bl=blink(t, (.12, 1.36, 2.3)), ev=1.4, extra={"eyebrows-left-inner-up": .2, "eyebrows-right-inner-up": .2}); gun(h)
    s = ease(t/.7); place(i, V((-1.40, 1.10, 0)).lerp(V((-1.53, .50, 0)), s), -.30); i.stand(); i.P.rot("spine03", x=9*ar); i.look((-1.9, .05, 1.1)); i.mix({"stern": 1.}, {}, blink(t, (.9,))); i.hand("R", V((-1.70, .42, 1.06)).lerp(V((-1.735, .135, 1.195-.010*hit)), ar), V((-.1, -.9, -.4)).lerp(V((-.04, -1, -.50)), ar), (.05, -.2, 1), lerp(24, 22, ar))
    place(c, (-.35, 2.25, 0), .1); c.stand(); c.look((1.5, 0, 1.1)); c.mix({"stern": 1.}, {}); return cam(dict(cam=(-2.14, -1.36, 1.12), at=(-1.80, -.19, 1.215), lens=41, f=3.2, focus=h.eyes()), dict(cam=(-2.12, -1.24, 1.12), lens=43), ease(t/d*.8+.1), .005, t, focus=h.eyes())
@film("S26", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    v, e = speak("L18", T); k = ss(1.7, 2.3, t); judge(A, t, {"neutral": 1., "stern": .45, "cold": .4}, v, look=SH+V((0, 0, .02-.04*bump(t, .5, .2)-.05*bump(t, 2.25, .22))), hands=steeple(), lean=10+1.5*k, bl=blink(t, (.2, 2.62)), roll=-1.5*k, extra={"eyebrows-left-up": .12*e, "eyebrows-right-up": .12*e, "eye-left-opened-up": .25, "eye-right-opened-up": .25})
    return cam(dict(cam=(.44, -1.20, 1.245), at=(.055, -.215, 1.200), lens=78, f=2.4, focus=A["Judge"].eyes(), hide=("Mon",)), dict(cam=(.40, -1.08, 1.24), lens=83), ease(t/d*.8+.1), .002, t, focus=A["Judge"].eyes())
@film("S27", "courtroom", ("JUDGE",))
def _(A, t, d, T):
    v, e = speak("L18", T); k = ss(2.55, 3.1, t); judge(A, t, {"stern": .35*(1-k), "neutral": 1-k, "knowing": .25+.65*k}, v, look=V((.05, -2, 1.28))+V((0, 0, -.10*bump(t, .9, .25)-.12*bump(t, 2.85, .3))), hands=steeple(), lean=8-4*ss(2.5, 3.4, t), roll=2*k, bl=blink(t, (.5, 1.9, 3.05)), extra={"eyebrows-left-up": .15*e, "eyebrows-right-up": .15*e})
    return cam(dict(cam=(.0, -1.50, 1.34), at=(0, -.20, 1.33), lens=42, f=2.8, focus=A["Judge"].eyes(), hide=("Mon",)), dict(cam=(.0, -1.78, 1.37), at=(0, -.2, 1.355), lens=40), ease(t/d*.95+.03), .002, t, focus=A["Judge"].eyes())
@film("fam", "home", ("WOMAN", "HUSBAND", "GIRL", "BOY"), res=(760, 640), n=LEN2["fam"], like="S07")
def _(A, t, d, T):
    door(0); P_ = (("Woman", (.34, 1.62, 0), -.12, 1.1), ("Husband", (-.40, 1.72, 0), .15, 2.4), ("Girl", (.20, 1.22, 0), -.08, 3.7), ("Boy", (-.24, 1.26, 0), .08, 5.2))
    for n, loc, rz, sd in P_:
        a = A[n]; place(a, loc, rz); a.stand(); a.P.rot("spine03", x=1.2*breath(t, sd), y=1.4*wob(t, sd, .3)); a.look(V((0, -1.6, 1.25))+V((.05*wob(t, sd), 0, .03*wob(t, sd*2))), .6, roll=3*wob(t, sd*1.7, .3)); a.mix({"warm": 1.}, {}, blink(t, (.5+sd*.17, 1.6+sd*.1)))
    return dict(cam=(0, -1.75, 1.32), at=(-.02, 1.5, 1.20), lens=36, hide=("ear",), light=((-.8, -1.0, 2.5), (0, 1.5, 1.1), 90))
LEN.update({k: v["n"] for k, v in F.items() if v.get("n")})
