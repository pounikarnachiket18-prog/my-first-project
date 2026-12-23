"""Storyboard set-ups S01-S27. Each returns the key pose of the shot; `move` is the planned camera move."""
import math, bpy
from mathutils import Vector, Matrix
from .shots import *; V = Vector; from . import sets as S; from .shots import shot, B, T, MW, MH, LW, LH, place, court, homeset
UP = (0, 0, 1)
def tmp(o, n="x"): o.name = "TMP_"+n; return o
def sheets(at, rz=0, rx=0, n=1, img="order", w=.21, h=.297, bend=0):
    """order file: page stack on a legal-size board with red tabs"""
    M4 = Matrix.Translation(at)@Matrix.Rotation(rz, 4, 'Z')@Matrix.Rotation(rx, 4, 'X'); pg = S.M.simple("pages", (.72, .67, .56), .95); red = S.M.simple("redtape", S.M.srgb("#a81f24"), .7); t = .0022*n; O = []
    if n > 1: O += [S.box("pg", (0, 0, -t/2), (w, h, t), pg, .001), S.box("bd", (0, 0, -t-.002), (w+.016, h+.016, .003), S.M.simple("filecov0", S.M.srgb("#b08a55"), .9), .001)]+[S.box("tab", (w/2+.006, h*(.34-i*.11), -t*(i+1)/7), (.022, .020, .0008), S.M.simple(f"tab{i%3}", S.M.srgb(["#d9422f", "#e7a92c", "#3a78b5"][i % 3]), .6), 0) for i in range(6)]
    O.append(S.paper("top", (0, 0, .0006), w, h, S.A+f"/build/scr_{img}.png")); bpy.context.view_layer.update()
    for o in O: o.matrix_world = M4@o.matrix_world; tmp(o)
    return M4
def note(at, rz=0): o = tmp(S.paper("note", at, .115, .084, S.A+"/build/scr_note.png", rz), "note"); return o
R0 = {"L": ((.20, -.50, B+.035), (-.35, -1, -.05), UP, 14), "R": ((-.20, -.50, B+.035), (.35, -1, -.05), UP, 14)}
CR = {"L": ((-.92, -.50, B+.035), (-.3, -1, -.05), UP, 16), "R": ((-1.24, -.50, B+.035), (.3, -1, -.05), UP, 16)}
def steeple(): return {"L": ((.115, -.40, B+.10), (-.75, -.45, .10), (.4, -.6, .6), 34), "R": ((-.115, -.40, B+.10), (.75, -.45, .10), (-.4, -.6, .6), 34)}
# ---- additional screen feeds
@shot("feed_wt", "home")
def _(A): homeset(A, we="fear", wl=(1.0, 2.5, 1.5), wt=38, whead=.62, wlean=0); return dict(cam=(1.9, -.98, 1.12), at=(1.9, 0, 1.13), lens=33, res=(480, 624), ui="muted", dst="wt")
@shot("feed_ht", "home")
def _(A): homeset(A, he="shock", hl=(-1.0, 2.5, 1.5), ht=-38, hhead=.62, hlean=0); return dict(cam=(-1.9, -.98, 1.12), at=(-1.9, 0, 1.16), lens=33, res=(480, 624), ui="live", dst="ht")
@shot("feed_ws", "home")
def _(A): w, *_ = homeset(A, we="pleading", wv="E"); e = w.eyes(); return dict(cam=(1.9, -.98, 1.12), at=(1.9, e.y, e.z-.10), lens=33, res=(480, 624), ui="muted", dst="ws")
@shot("feed_wl", "home")
def _(A): w, *_ = homeset(A, we="nervous", wv="A"); e = w.eyes(); return dict(cam=(1.9, -.98, 1.12), at=(1.9, e.y, e.z-.10), lens=33, res=(480, 624), ui="live", dst="wl")
# ---- the film
@shot("S01", "courtroom")
def _(A): court(A, "stern", jl=MW, jh=steeple(), cl=(-1.1, -.62, B)); return dict(cam=(-.75, -3.6, 1.75), at=(-.12, 0, 1.38), lens=30, scr={"w": "wl"})
@shot("S02", "courtroom")
def _(A):
    j, c = court(A); place(j, (.16, -.20, 0)); j.sit(lean=16); j.hand("R", *R0["R"]); j.press("L", (.431, -.945, .947), (.05, -1, .10), (-.15, .1, 1), 74, 6); j.look(MW); return dict(cam=(.03, -.42, 1.20), at=(.385, -.96, 1.10), lens=36, f=2.0, focus=(.43, -.95, 1.0), scr={"w": "wl"})
@shot("S03", "courtroom")
def _(A): j, c = court(A, "suspicious", jl=MW, jh=steeple(), lean=10); e = j.eyes(); return dict(cam=(.62, -1.30, 1.24), at=(e.x+.0, e.y, e.z-.09), lens=84, f=2.4, focus=e, hide=("Mon",))
@shot("S04", "courtroom")
def _(A):
    j, c = court(A, "stern", jl=MW, head=.55, ce="suspicious", cl=(-.62, -.42, B), jh={"L": R0["L"], "R": ((-.40, -.40, B+.032), (-.95, -.35, -.12), (0, .0, 1), 10)}); note((-.63, -.47, B+.0085), -.25); return dict(cam=(-.42, -1.72, 1.52), at=(-.52, -.05, 1.10), lens=27, f=4, focus=(-.4, -.1, 1.1))
@shot("S05", "courtroom")
def _(A):
    court(A, jl=MW, cl=(-.8, -.5, B), jh={"L": R0["L"], "R": ((-.33, -.38, B+.030), (-.85, -.5, -.10), UP, 12)}, ch={"L": ((-.80, -.42, B+.034), (.80, -.60, -.12), UP, 12), "R": CR["R"]}); note((-.62, -.545, B+.0085), .10); return dict(cam=(-.60, -.88, B+.34), at=(-.62, -.52, B), lens=42, f=2.8, focus=(-.62, -.55, B), ev=.1)
@shot("S06", "home")
def _(A): w, *_ = homeset(A, we="pleading", wv="E", wh={"L": ((2.12, -.46, T+.036), (.25, -1, -.05), UP, 12), "R": ((1.74, -.50, T+.035), (.5, -1, -.05), UP, 16)}); return dict(cam=(1.12, -1.62, 1.38), at=(1.90, -.25, 1.02), lens=42, f=4, focus=w.eyes())
@shot("S07", "home")
def _(A): w, *_ = homeset(A, we="nervous", wl=(2.25, -.62, .95), whead=.75); e = w.eyes(); return dict(cam=(1.52, -1.05, 1.16), at=(1.93, -.02, e.z+.10), lens=50, f=2.4, focus=e, bubble="family")
@shot("S08", "courtroom")
def _(A): court(A, jl=MH, head=.9); return dict(cam=(.36, .27, 1.44), at=(.53, -.86, 1.15), lens=36, f=3.2, focus=(.74, -.74, 1.16), scr={"w": "ws"})
@shot("S09", "courtroom")
def _(A): j, c = court(A, "stern", "A", jl=MW, jh=steeple()); e = j.eyes(); return dict(cam=(.30, -1.18, 1.32), at=(.0, e.y, e.z-.045), lens=80, f=2.4, focus=e, hide=("Mon",))
@shot("S10", "courtroom")
def _(A): court(A); return dict(cam=(.27, -.46, 1.20), at=(.375, -.98, 1.150), lens=38, f=4, focus=(.37, -.98, 1.16), scr={"w": "ws"})
@shot("S11", "home")
def _(A): h = homeset(A, hlean=4)[1]; return dict(cam=(-1.62, .20, 1.40), at=(-1.91, -.86, .92), lens=60, f=2.8, focus=(-1.9, -.85, .9))
@shot("S12", "home")
def _(A): h = homeset(A, he="cold", hv="E")[1]; e = h.eyes(); return dict(cam=(-2.02, -1.24, 1.13), at=(e.x-.0, e.y, e.z-.08), lens=72, f=2.4, focus=e)
@shot("S13", "courtroom")
def _(A): j, c = court(A, "suspicious", "O", jl=MW, jh={"L": R0["L"], "R": ((-.17, -.36, B+.12), (.25, -.75, .35), (-.5, -.1, .8), 30)}, lean=12); e = j.eyes(); return dict(cam=(-.14, -1.16, 1.12), at=(e.x+.01, e.y, e.z-.05), lens=64, f=2.4, focus=e, hide=("Mon",))
@shot("S14", "home")
def _(A): w, *_ = homeset(A, we="pleading", wv="I", wl=LW); e = w.eyes(); return dict(cam=(1.72, -.92, 1.14), at=(e.x, e.y, e.z-.03), lens=56, f=2., focus=e)
@shot("S15", "courtroom")
def _(A): j, c = court(A, "neutral", "E", jl=(.2, -1.2, 1.2), jh=R0, lean=6); e = j.eyes(); return dict(cam=(.02, -1.34, 1.00), at=(0, e.y, e.z-.08), lens=54, f=2.8, focus=e, hide=("Mon",))
@shot("S16", "courtroom")
def _(A):
    j, c = court(A, "stern", "O", jl=(0, -.52, 1.02), head=.75, cl=(-.1, -.5, 1.0), jh={"L": ((.165, -.36, B+.14), (-.35, -1, -.05), (.75, .1, -.45), 38), "R": ((-.165, -.36, B+.14), (.35, -1, -.05), (-.75, .1, -.45), 38)}); sheets((0, -.50, B+.185), 0, .42, 14); return dict(cam=(-.50, -1.62, 1.42), at=(.0, -.15, 1.12), lens=40, f=4, focus=j.eyes())
@shot("S17", "courtroom")
def _(A):
    j, c = court(A, "stern", "E", jl=(0, -.56, B+.05), head=.8, jh={"L": ((.20, -.42, B+.040), (-.55, -1, -.10), UP, 14), "R": ((-.20, -.36, B+.034), (.5, -1, -.05), UP, 14)}); sheets((0, -.66, B+.052), 0, .0, 18); e = j.eyes(); return dict(cam=(-.16, -1.16, 1.02), at=(.0, -.30, 1.06), lens=30, f=4, focus=e)
@shot("S18", "home")
def _(A): h = homeset(A, he="angry", hv="_", hl=(-1.9, -1.0, 1.08), hlean=34)[1]; e = h.eyes(); return dict(cam=(-1.88, -.90, 1.02), at=(e.x, e.y, e.z-.045), lens=32, f=2.8, focus=e)
@shot("S19", "home")
def _(A): h = homeset(A, he="cold", hv="A", hlean=20)[1]; e = h.eyes(); return dict(cam=(-2.42, -1.02, 1.10), at=(e.x+.02, e.y, e.z-.07), lens=48, f=2.4, focus=e)
@shot("S20", "home")
def _(A):
    w, h, i, c = homeset(A); place(i, (.16, 3.16, 0)); i.stand(); i.face("stern"); i.look((-.1, 2.4, 1.45)); i.hand("R", (-.06, 2.80, 1.40), (.0, -1, .22), (.35, .1, 1), 98, thumb=44); place(c, (.62, 3.36, 0)); c.stand(); c.face("stern"); c.look((-.1, 2.4, 1.4)); return dict(cam=(-.62, 3.72, 1.62), at=(.03, 2.70, 1.56), lens=27, f=5.6, focus=(-.02, 2.66, 1.5), light=((-.7, 3.75, 2.5), (.05, 2.65, 1.5), 22))
@shot("S21", "courtroom")
def _(A): court(A, jl=MW, jh=R0); return dict(cam=(.02, .06, 1.42), at=(.57, -.89, 1.14), lens=36, f=5, focus=(.55, -.88, 1.16), hide=("Judge",), scr={"w": "wt", "h": "ht"})
@shot("S22", "home")
def _(A):
    w, h, i, c = homeset(A, cops=True); bpy.data.objects["DoorPivot"].rotation_euler[2] = 1.45; place(i, (-.02, 1.75, 0)); i.stand(); i.face("stern"); i.look((-1.9, .1, 1.1), .8); place(c, (.16, 2.85, 0)); c.stand(); c.look((1, 0, 1.1)); return dict(cam=(.42, -.55, .92), at=(.0, 2.1, 1.30), lens=34, f=5, focus=(0, 1.75, 1.6))
HG = {"L": ((-1.72, -.50, T+.035), (-.4, -1, -.05), UP, 16), "R": ((-2.27, -.02, .60), (-.10, -.80, -.55), (-1, .05, .1), 74)}
def gunhand(h): return S.pistol(h.grip("R")@Matrix.Rotation(math.pi/2*0, 4, 'X'))
@shot("S23", "home")
def _(A):
    w, h, i, c = homeset(A, we="fear", he="shock", cops=True, wl=(0, 2.0, 1.5), hl=(-.2, 2.0, 1.5), wt=30, ht=-30, whead=.6, hhead=.6, hh=HG); gunhand(h); bpy.data.objects["DoorPivot"].rotation_euler[2] = 1.45; place(i, (-.10, 1.55, 0)); i.stand(); i.look((-1.9, 0, 1.0)); place(c, (.30, 2.10, 0)); c.stand(); c.look((1.5, 0, 1.1)); return dict(cam=(-3.15, -2.85, 1.62), at=(.02, .55, .98), lens=25)
@shot("S24", "home")
def _(A):
    w, h, i, c = homeset(A, he="shock", hh=HG, ht=-20, hl=(-.3, 2, 1.5), hhead=.5); gunhand(h); q = h.w("wrist.R"); return dict(cam=(-3.02, .02, .86), at=(q.x+.0, q.y-.09, q.z-.03), lens=50, f=2.8, focus=(q.x, q.y-.08, q.z), light=((-3.3, -.6, 1.6), tuple(q), 14))
@shot("S25", "home")
def _(A):
    w, h, i, c = homeset(A, he="shock", hv="O", cops=True, hh=HG, hl=LH+V((0, 0, .10))); bpy.data.objects["DoorPivot"].rotation_euler[2] = 1.45; place(i, (-1.50, .98, 0), -.45); i.stand(); i.look((-1.9, .05, 1.1)); i.hand("R", (-1.74, .42, 1.16), (-.35, -.9, -.2), (-.3, 0, 1), 20); e = h.eyes(); return dict(cam=(-2.14, -1.32, 1.12), at=(e.x+.10, e.y, e.z+.02), lens=42, f=3.2, focus=e)
@shot("S26", "courtroom")
def _(A): j, c = court(A, "neutral", "A", jl=MH, jh=steeple(), lean=10); e = j.eyes(); return dict(cam=(.42, -1.12, 1.25), at=(e.x+.01, e.y, e.z-.03), lens=84, f=2.2, focus=e, hide=("Mon",))
@shot("S27", "courtroom")
def _(A): j, c = court(A, "knowing", jl=(.05, -2, 1.28), jh=steeple(), lean=6); e = j.eyes(); return dict(cam=(.0, -1.72, 1.36), at=(0, e.y, e.z+.10), lens=40, f=2.8, focus=e, bubble="muted")
@shot("bub_family", "home", extra=("GIRL", "BOY"))
def _(A):
    """memory seen in her thought bubble: the family before, at the front door"""
    w, h, i, c = homeset(A); g, b = A["Girl"], A["Boy"]; place(w, (.34, 1.62, 0), -.12); w.stand(); w.face("warm"); place(h, (-.40, 1.72, 0), .15); h.stand(); h.face("warm")
    place(g, (.20, 1.22, 0), -.08); g.stand(); g.face("warm"); place(b, (-.24, 1.26, 0), .08); b.stand(); b.face("warm")
    for a in (w, h, g, b): a.look((0, -1.6, 1.25), .6)
    return dict(cam=(0, -1.75, 1.32), at=(-.02, 1.5, 1.20), lens=36, hide=("ear",), res=(760, 640), light=((-.8, -1.0, 2.5), (0, 1.5, 1.1), 90))
