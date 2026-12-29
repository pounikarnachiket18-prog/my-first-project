"""Extra shots for the stories-channel cut (composition `Story`). Timed directly on the new clock, so no time map. No branding on the carpet."""
import os, json
from .film import *; from .film import _BW
from . import stage
PLAIN = os.path.join(stage.B, "scr_rug_plain.png")
NEW = {s["id"]: s["frames"] for s in json.load(open(os.path.join(stage.B, "..", "..", "remotion", "src", "story.json")))["segs"] if s["id"] in ("HOOK", "N03", "N23", "N24", "ARREST", "SAFE")}
def plain_rug():
    for im in bpy.data.images:
        if os.path.basename(im.filepath).startswith("scr_rug") and im.filepath != PLAIN: im.filepath = PLAIN; im.reload()
def spin(t):
    for o in bpy.data.objects:
        if "fan" in o.name.lower() and "blade" in o.name.lower(): o.rotation_euler[2] = -t*9.
def lamp(n, loc, to, w, col, size=1.):
    o = bpy.data.objects.get("KEEP_"+n)
    if not o:
        l = bpy.data.lights.new("KEEP_"+n, 'AREA'); l.size = size; o = bpy.data.objects.new("KEEP_"+n, l); bpy.context.scene.collection.objects.link(o)
    o.data.energy = w; o.data.color = col; o.location = loc; o.rotation_euler = (V3(*to)-V3(*loc)).to_track_quat('-Z', 'Y').to_euler(); return o
@film("HOOK", "home", ("WOMAN",), n=NEW["HOOK"])
def _(A, t, d, T):
    """close on her frightened face, as the call sees her; her eyes keep slipping to someone beside her"""
    s = path(t, [(0, 0.), (.55, 1.), (1.0, 0.), (1.75, .9), (2.15, 0.)], .13); woman(A, t, {"nervous": .55, "fear": .38, "pleading": .3}, look=AW.lerp(V((.7, -.4, 1.08)), .12*s), gaze=AW.lerp(V((.5, -.4, 1.05)), .5*s), bl=blink(t, (.52, 1.72)), roll=1.2*wob(t, 7, .5), lean=7)
    return cam(dict(cam=(1.9, -.97, 1.18), at=(1.9, -.19, 1.115), lens=60, f=3.2, focus=A["Woman"].eyes()), dict(lens=67, at=(1.9, -.19, 1.125)), ease(t/d*.8+.1), .002, t, focus=A["Woman"].eyes())
@film("N03", "courtroom", ("JUDGE",), n=NEW["N03"])
def _(A, t, d, T): return F["S03"]["f"](A, t*58/NEW["N03"], 58/30, T)
@film("N23", "home", n=NEW["N23"])
def _(A, t, d, T): plain_rug(); spin(t); return F["S23"]["f"](A, t*.94, 2.35, T)
@film("N24", "home", ("HUSBAND",), n=NEW["N24"])
def _(A, t, d, T): plain_rug(); return F["S24"]["f"](A, t*65/NEW["N24"], 65/30, T)
@film("ARREST", "home", ("HUSBAND", "INSPECTOR", "CONSTABLE"), n=NEW["ARREST"])
def _(A, t, d, T):
    """led away quietly: hands behind his back, an officer at each arm"""
    plain_rug(); door(1.47); h, i, c = A["Husband"], A["Inspector"], A["Constable"]; x, y = 0., 1.05; b = breath(t, .5)
    place(h, (x, y, 0)); h.stand(); h.P.rot("spine03", x=5+1.*b); h.hand("L", (x+.05, y+.20, .93), (-.8, .25, -.45), (0, 1, 0), 30, elbow=(.8, .9, 0)); h.hand("R", (x-.05, y+.23, .90), (.8, .25, -.45), (0, 1, 0), 30, elbow=(-.8, .9, 0))
    h.look(V((.05, -.9, .75)), .75, roll=1.5*wob(t, 2.)); h.mix({"nervous": .5, "cold": .3}, {}, blink(t, (.45,)))
    place(i, (x-.52, y+.16, 0), .30); i.stand(); i.look(V((x, y, 1.45)), .6); i.mix({"stern": .9}, {}, blink(t, (.8,))); i.hand("L", (x-.32, y-.02, 1.20), (.95, -.25, -.1), (-.2, -1, .3), 34)
    place(c, (x+.52, y+.18, 0), -.30); c.stand(); c.look(V((x, y, 1.45)), .6); c.mix({"stern": .9}, {}, blink(t, (1.1,))); c.hand("R", (x+.32, y-.02, 1.20), (-.95, -.25, -.1), (.2, -1, .3), 34)
    return cam(dict(cam=(.12, -1.35, 1.40), at=(0, 1.05, 1.18), lens=46, f=4, focus=h.eyes(), hide=("ear",)), dict(cam=(.05, -1.22, 1.40), lens=47), ease(t/d*.8+.1), .002, t, focus=h.eyes())
@film("SAFE", "home", ("WOMAN", "GIRL", "BOY"), n=NEW["SAFE"])
def _(A, t, d, T):
    """the next morning: she stands with both children by the bright window"""
    w, g, k = A["Woman"], A["Girl"], A["Boy"]; plain_rug(); X, Y = 2.28, 1.55; b = breath(t, .6, 4.); dn = 1-ease((t-1.7)/.9)
    place(w, (X, Y, 0), -.25); w.stand(); w.P.rot("spine03", x=4+1.6*b); w.P.rot("spine02", y=1.*wob(t, 1., .2))
    place(g, (X+.25, Y-.27, 0), -.45); g.stand(); place(k, (X-.27, Y-.25, 0), .05); k.stand()
    for a, sd in ((g, 2.2), (k, 4.1)): a.P.rot("spine03", x=1.3*breath(t, sd), y=1.3*wob(t, sd, .25))
    up = ease((t-.2)/.7)*(1-ease((t-2.0)/.8)); far = V((1.45, -.6, 1.34))
    g.look(far.lerp(w.eyes(), .55*up), .7, roll=4); k.look(far.lerp(w.eyes(), .45*up), .7, roll=-3)
    sh = lambda a, S: a.w("upperarm01."+S)
    w.hand("L", sh(g, "L")+V((.03, .02, .055)), (.1, -.85, -.35), (.2, 0, 1), 26, elbow=(.9, .5, -.3)); w.hand("R", sh(k, "R")+V((-.03, .02, .055)), (-.1, -.85, -.35), (-.2, 0, 1), 26, elbow=(-.9, .5, -.3))
    kids = (g.eyes()+k.eyes())/2; w.look(far.lerp(kids, .75*dn), .75, roll=2.5*wob(t, 3., .2)+2, gaze=far.lerp(kids, dn)); w.mix({"warm": 1.}, {}, blink(t, (.6, 1.75, 3.1)), {"eyebrows-left-inner-up": .12, "eyebrows-right-inner-up": .12})
    g.mix({"warm": 1.}, {}, blink(t, (1.0, 2.6))); k.mix({"warm": 1.}, {}, blink(t, (1.4, 3.0)))
    lamp("sun", (3.9, .2, 2.5), (X, Y, 1.1), 135, (1., .76, .45), .35); lamp("sky", (1.0, -.6, 2.4), (X, Y, 1.1), 16, (1., .92, .82), 1.6); lamp("rim", (1.2, 2.45, 2.3), (X, Y-.1, 1.2), 30, (1., .85, .6), .5)
    return cam(dict(cam=(1.72, .36, 1.34), at=(X-.01, Y-.12, 1.12), lens=27, f=4., focus=w.eyes(), hide=("ear",), ev=.22), dict(cam=(1.80, .44, 1.33), at=(X, Y-.12, 1.13)), ease(t/d*.8+.1), .002, t, focus=w.eyes())
LEN.update(NEW)
