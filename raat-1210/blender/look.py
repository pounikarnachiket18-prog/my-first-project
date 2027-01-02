"""look.py ID,ID scale% spp -> tmp/look/ID.png : single posed frames for look development"""
import base, sys, os, math, bpy
from mathutils import Vector, Matrix
from lib import stage; stage.B = base.B
from lib import render as R, act, materials as M
from lib.sets import box, link
import places as P
V = Vector; UP = (0, 0, 1)
def headm(a): return a.T.to_3x3()@a.P.M("head").to_3x3()@a.P.rest["head"].to_3x3().inverted()
def stand(a, loc, rz=0, lean=0):
    a.rig.location = loc; a.rig.rotation_euler = (0, 0, rz); a.T = Matrix.Translation(loc)@Matrix.Rotation(rz, 4, 'Z'); a.I = a.T.inverted(); a.stand(); a.P.rot("spine03", x=lean); a.P.rot("spine02", x=lean*.5)
def sit(a, loc, rz=0, **k):
    a.rig.location = loc; a.rig.rotation_euler = (0, 0, rz); a.T = Matrix.Translation(loc)@Matrix.Rotation(rz, 4, 'Z'); a.I = a.T.inverted(); a.sit(**k)
def to_ear(a, S, obj, off=.104, low=.5, d=.0, sp=0, w=(.050, .030, -.050), curl=52):
    """hold obj (long axis Z, talking side -Y) at the ear of side S and close the hand round it"""
    sg = 1 if S == "L" else -1; H = headm(a); e = a.eyes(); hs = 1.10; ear = e+H@V((sg*off, .076, -.022)); mth = e+H@V((sg*.066, -.030, -.108)); z = (ear-mth).normalized(); y = H@V((sg, .25, 0)); y = (y-z*y.dot(z)).normalized(); x = y.cross(z); c = ear.lerp(mth, low)+y*d
    obj.matrix_world = Matrix.Translation(c)@Matrix((x, y, z)).transposed().to_4x4(); wr = c+H@V((sg*w[0], w[1], w[2])); a.hand(S, wr, z*.75+H@V((-sg*.10, -.30, .15)), H@V((sg*.9, .30, .05)), curl, elbow=tuple(H@V((sg*.7, -.3, -.8))), thumb=24); return c
def mobile():
    o = box("Mobile", (0, 0, 0), (.074, .0085, .156), M.simple("mob", (.012, .012, .016), .18), .004); s = box("MobS", (0, -.0045, 0), (.068, .001, .146), P.glow("mobg", (.55, .75, 1.), .12), 0); s.parent = o; return o
L = {}
def look(s, who): return lambda f: (L.setdefault(f.__name__, (s, who, f)), f)[1]
@look("shop", ())
def clock(A): P.set_clock(0, 10, 0); return dict(cam=(-1.16, 1.52, 2.07), at=(-1.02, 2.5, 2.10), lens=42, f=4, ev=1.0)
@look("shop", ("RIDER",))
def shop(A):
    P.set_clock(0, 10, 4); r = A["Rider"]; stand(r, (.02, .55, 0), .05, 3); r.look(V((.30, -1.6, 1.50)), .7, roll=-4); r.mix({"nervous": .35}, {}, 0); r.hand("L", (.30, .06, .965), (-.45, -1, -.03), UP, 12, elbow=(.8, .6, -.3)); to_ear(r, "R", bpy.data.objects["PhHand"], d=.012); e = r.eyes(); return dict(cam=(.30, -2.55, 1.62), at=(-.10, .5, 1.45), lens=27, f=5, focus=e, ev=.15)
@look("shop", ("RIDER",))
def boyclose(A):
    f = shop(A); r = A["Rider"]; r.look(V((.55, -.6, 1.30)), .25); r.mix({"shock": .30, "nervous": .7}, {"a": .3}, 0); to_ear(r, "R", bpy.data.objects["PhHand"], d=.012); e = r.eyes(); return dict(cam=(.40, -.72, 1.60), at=(e.x+.0, e.y, e.z-.07), lens=48, f=2.2, focus=e, ev=.15)
def girl(A, ex, v, gz):
    w, m = A["Ladki"], A["Aadmi"]; sit(w, (0, .12, 0), 0, seat=.44, lean=9); w.look(V((.10, -1.4, .98)), .8, roll=-3, gaze=gz); w.mix(ex, v, 0, {"mouth-corner-puller": .38}); w.hand("R", (-.04, -.24, .60), (.55, -.6, -.35), (0, -.3, 1), 40); to_ear(w, "L", mobile(), off=.088, d=.004, w=(.046, .030, -.045), curl=46); stand(m, (-.70, 2.05, 0), .12, 5); m.look(w.eyes(), .8); m.mix({"angry": .8, "cold": .4}, {}, 0); return w
@look("room", ("LADKI", "AADMI"))
def ladki(A): w = girl(A, {"fear": .62, "pleading": .70}, {"E": .25}, V((-1.5, -.6, 1.05))); e = w.eyes(); return dict(cam=(.16, -1.02, 1.12), at=(e.x-.05, e.y, e.z-.06), lens=44, f=2.4, focus=e, ev=.2)
@look("room", ("LADKI", "AADMI"))
def wide(A): w = girl(A, {"fear": .5, "pleading": .5}, {}, V((-1.0, 1.0, 1.05))); return dict(cam=(.62, -1.75, 1.22), at=(-.16, .4, 1.22), lens=33, f=4, focus=w.eyes(), ev=.2)
@look("hall", ("NAKLI",))
def peep(A):
    n = A["Nakli"]; stand(n, (0, -.72, 0), math.pi, 4); n.look(V((0, .1, 1.55)), 1, roll=5); n.mix({"cold": .5, "warm": .25}, {}, 0); P.pizza_box("carry", (0, -.36, 1.02), math.pi); [n.hand(x, (sg*-.155, -.42, 1.015), (0, 1, .1), (0, 0, 1), 18) for x, sg in (("L", 1), ("R", -1))]; return dict(cam=(0, -.075, 1.58), at=(0, -.72, 1.44), lens=17, f=9, focus=n.eyes(), ev=.5, hide=("leaf", "pan", "peep", "rose", "plate", "Door"))
@look("hall", ("LADKI",))
def door(A):
    w = A["Ladki"]; stand(w, (.02, .25, 0), math.pi, 0); w.look(V((-.5, 1.9, 1.42)), .6, roll=-4, gaze=V((-1.6, .55, 1.0))); w.mix({"fear": .7, "pleading": .55}, {"E": .2}, 0); to_ear(w, "L", mobile(), off=.088, d=.004, w=(.050, .018, -.050), curl=46); w.hand("R", (.24, .07, 1.22), (.1, -.2, 1), (0, -1, 0), 8, elbow=(.8, .4, -.7)); e = w.eyes(); return dict(cam=(-.20, 1.45, 1.40), at=(-.08, .2, 1.37), lens=42, f=3, focus=e, ev=.25)
@look("shop", ())
def hanger(A): return dict(cam=(-1.95, 1.45, 1.80), at=(-2.20, 2.5, 1.84), lens=38, f=4, ev=.9)
if __name__ == "__main__":
    ids, pc, spp = sys.argv[1].split(","), float(sys.argv[2]), int(sys.argv[3]); os.makedirs(base.ROOT+"/tmp/look", exist_ok=True)
    for i in ids:
        s, who, f = L[i]; A = R.open_set(s, who); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = round(1080*pc/200)*2, round(1920*pc/200)*2; sc.cycles.samples = spp; fr = f(A); [a.apply(1) for a in A.values()]; sc.frame_set(1); R.camera(fr); [setattr(o, "hide_render", True) for o in bpy.data.objects if fr.get("hide") and o.name.startswith(fr["hide"])]; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = f"{base.ROOT}/tmp/look/{i}.png"; bpy.ops.render.render(write_still=True); print("LOOK", i, flush=True)
