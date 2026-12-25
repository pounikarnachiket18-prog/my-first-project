"""Acting toolkit: seated/standing poses with planted hands, gaze, expressions and visemes."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
from . import anim as an
EXP = {
 "neutral": {},
 "smile": {"mouth-corner-puller": 1.25, "mouth-retraction": .10, "eye-left-slit": .10, "eye-right-slit": .10, "eyebrows-left-inner-up": .10, "eyebrows-right-inner-up": .10},
 "soft": {"mouth-corner-puller": .60, "eye-left-slit": .05, "eye-right-slit": .05, "mouth-part-later": .06},
 "joy": {"mouth-corner-puller": 1.20, "mouth-part-later": .42, "mouth-upward-retraction": .14, "mouth-retraction": .15, "eye-left-slit": .24, "eye-right-slit": .24, "eyebrows-left-up": .25, "eyebrows-right-up": .25},
 "longing": {"eyebrows-left-inner-up": .50, "eyebrows-right-inner-up": .50, "mouth-corner-puller": .22, "mouth-part-later": .10, "eye-left-slit": .06, "eye-right-slit": .06},
 "wonder": {"eyebrows-left-up": .45, "eyebrows-right-up": .45, "eye-left-opened-up": .45, "eye-right-opened-up": .45, "mouth-part-later": .22, "mouth-open": .07},
 "tender": {"mouth-corner-puller": .75, "eyebrows-left-inner-up": .38, "eyebrows-right-inner-up": .38, "eye-left-slit": .12, "eye-right-slit": .12},
 "warm": {"mouth-corner-puller": .95, "eye-left-slit": .10, "eye-right-slit": .10, "eyebrows-left-up": .2, "eyebrows-right-up": .2},
 "stern": {"eyebrows-left-down": .55, "eyebrows-right-down": .55, "eye-left-slit": 0.11, "eye-right-slit": 0.11, "mouth-compression": .25},
 "suspicious": {"eyebrows-left-down": .75, "eyebrows-right-down": .35, "eyebrows-right-extern-up": .5, "eye-left-slit": 0.20, "eye-right-slit": 0.16, "mouth-compression": .3},
 "nervous": {"eyebrows-left-inner-up": .55, "eyebrows-right-inner-up": .55, "eye-left-opened-up": .35, "eye-right-opened-up": .35, "mouth-depression": .10, "mouth-compression": .15},
 "pleading": {"eyebrows-left-inner-up": .7, "eyebrows-right-inner-up": .7, "eye-left-opened-up": .25, "eye-right-opened-up": .25, "mouth-depression": .18, "mouth-part-later": .15},
 "fear": {"eyebrows-left-inner-up": .7, "eyebrows-right-inner-up": .7, "eyebrows-left-up": .4, "eyebrows-right-up": .4, "eye-left-opened-up": .9, "eye-right-opened-up": .9, "mouth-retraction": .3, "mouth-open": .14},
 "cold": {"eyebrows-left-down": .30, "eyebrows-right-down": .30, "eye-left-opened-up": .15, "eye-right-opened-up": .15},
 "angry": {"eyebrows-left-down": 1., "eyebrows-right-down": 1., "eye-left-slit": 0.16, "eye-right-slit": 0.16, "nose-left-elevation": .35, "nose-right-elevation": .35},
 "shock": {"eyebrows-left-up": 1., "eyebrows-right-up": 1., "eye-left-opened-up": 1., "eye-right-opened-up": 1., "mouth-open": .25},
 "knowing": {"eyebrows-left-extern-up": .35, "eyebrows-right-down": .3, "eye-left-slit": 0.09, "eye-right-slit": 0.09, "mouth-corner-puller": .35}}
VIS = {"_": {}, "A": {"mouth-open": .38, "mouth-part-later": .15}, "E": {"mouth-open": .25, "mouth-retraction": .45, "mouth-part-later": .25}, "I": {"mouth-open": .12, "mouth-retraction": .6, "mouth-part-later": .3}, "O": {"mouth-open": .38, "mouth-protusion": .55}, "U": {"mouth-open": .16, "mouth-pursing": .6}, "M": {"mouth-compression": .8}, "F": {"mouth-upward-retraction": .35, "mouth-open": .06}, "S": {"mouth-part-later": .35, "mouth-open": .06}}
VIS2 = {"A": {"mouth-open": .30, "mouth-part-later": .10}, "a": {"mouth-open": .17, "mouth-part-later": .10}, "E": {"mouth-open": .17, "mouth-retraction": .34, "mouth-part-later": .16}, "I": {"mouth-open": .09, "mouth-retraction": .42, "mouth-part-later": .2}, "O": {"mouth-open": .24, "mouth-protusion": .5}, "U": {"mouth-open": .10, "mouth-pursing": .5}, "M": {"mouth-compression": .75}, "F": {"mouth-upward-retraction": .2, "mouth-open": .05}, "S": {"mouth-part-later": .22, "mouth-open": .05, "mouth-retraction": .12}, "T": {"mouth-open": .09, "mouth-part-later": .10}}
class Actor:
    def __init__(s, name, loc=(0, 0, 0), rz=0):
        s.rig = next(o for o in bpy.data.objects if o.name.startswith(name+"_rig")); s.body = next(o for o in bpy.data.objects if o.name.startswith(name+"_body")); s.P = an.Pose(s.rig); s.kb = s.body.data.shape_keys.key_blocks; [setattr(q, 'slider_max', 2.) for q in s.kb[1:]]; s.rig.location = loc; s.rig.rotation_euler = (0, 0, rz); s.T = Matrix.Translation(loc)@Matrix.Rotation(rz, 4, 'Z'); s.I = s.T.inverted()
    def w(s, bone): return s.T@s.P.head(bone)
    def eyes(s): return (s.w("eye.L")+s.w("eye.R"))/2
    def face(s, e="neutral", v="_", k=1., blink=0.):
        for q in s.kb[1:]: q.value = 0
        for d, m in ((EXP[e], k), (VIS[v], 1.)):
            for n, x in d.items(): s.kb[n].value = min(2, s.kb[n].value+x*m)
        if blink:
            for S in ("left", "right"): s.kb[f"eye-{S}-closure"].value = blink
    def mix(s, E, V=None, blink=0., extra=None):
        """blend of expressions {name: weight}, mouth shapes {name: weight} and an eyelid closure 0-1"""
        val = {}
        for tab, src in ((EXP, E), (VIS2, V or {})):
            for n, w in src.items():
                for q, x in tab[n].items(): val[q] = val.get(q, 0)+x*w
        for q, x in (extra or {}).items(): val[q] = val.get(q, 0)+x
        talk = min(1, sum((V or {}).values()))
        for q in ("mouth-depression", "mouth-compression"):   # a held mouth relaxes while speaking, except on m/p/b
            if talk and q in val: val[q] = val[q]-(1-.6*(1-talk))*sum(EXP[n].get(q, 0)*w for n, w in E.items())
        for S in ("left", "right"): val[f"eye-{S}-closure"] = blink; val[f"eye-{S}-opened-up"] = val.get(f"eye-{S}-opened-up", 0)*(1-blink); val[f"eye-{S}-slit"] = val.get(f"eye-{S}-slit", 0)*(1-blink)
        for q in s.kb[1:]: q.value = max(0, min(2, val.get(q.name, 0)))
    def sit(s, seat=.47, lean=4, twist=0, feet=-.42, side=0):
        P = s.P; P.reset(); r = P.rest; hip = r["upperleg01.L"].to_translation(); P.move("root", (0, 0, seat+.105-hip.z)); P.rot("root", x=-6)
        for n, q in (("spine05", .1), ("spine04", .3), ("spine03", .3), ("spine02", .2), ("spine01", .1)): P.rot(n, x=(8+lean)*q, z=twist*q, y=side*q)
        for S in "LR":
            sg = 1 if S == "L" else -1; a = r["foot."+S].to_translation(); P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, Vector((sg*.13, feet+(.04 if S == "R" else 0), a.z)), (sg*.10, -1, .6)); P.orient("foot."+S, Quaternion((0, 0, 1), math.radians(8*sg)))
    def stand(s):
        P = s.P; P.reset(); P.move("root", (0, 0, -.01)); r = P.rest
        for S in "LR":
            sg = 1 if S == "L" else -1; a = r["foot."+S].to_translation(); P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, Vector((a.x*.6, a.y, a.z)), (0, -1, 0)); an.rest_arm(P, S, fwd=.03, out=.08, bend=.2, curl=18)
    def hand(s, S, at, point=(0, -1, 0), back=(0, 0, 1), curl=14, thumb=None, elbow=None, index=None):
        """wrist to world point `at`, fingers along `point`, back of the hand facing `back` (all world space)"""
        P = s.P; sg = 1 if S == "L" else -1; R = s.I.to_3x3(); t = s.I@Vector(at); d = (R@Vector(point)).normalized(); up = R@Vector(back); up = (up-d*up.dot(d)).normalized(); pole = R@Vector(elbow) if elbow else Vector((sg*.9, .7, -.6)); P.ik("upperarm01."+S, "lowerarm01."+S, "wrist."+S, t, pole)
        def dorsal(): w = P.head("wrist."+S); return (P.head("finger2-1."+S)-w).cross(P.head("finger5-1."+S)-w)*sg
        def roll(ax): c = dorsal(); c = (c-ax*c.dot(ax)).normalized(); u = (up-ax*up.dot(ax)).normalized(); return math.degrees(math.atan2(c.cross(u).dot(ax), c.dot(u)))
        fa = (P.head("wrist."+S)-P.head("lowerarm01."+S)).normalized(); a = roll(fa); P.axis("lowerarm01."+S, fa, a*.35); P.axis("lowerarm02."+S, fa, a*.45); w = P.head("wrist."+S); P.aim("wrist."+S, P.head("finger3-1."+S), w+d); P.axis("wrist."+S, d, roll(d)); P.fingers(S, curl, thumb=thumb, index=index)
    def press(s, S, tip, point, back, curl=70, index=8, **k):
        """put the tip of the index finger on a world point"""
        at = Vector(tip)-Vector(point).normalized()*.17; b0 = dict(s.P.basis)
        for _ in range(4): s.P.basis = dict(b0); s.P._m = {}; s.hand(S, at, point, back, curl, index=index, **k); at = at+(Vector(tip)-s.T@s.P.tail("finger2-3."+S))
    def grip(s, S):
        """frame of a closed hand: origin at the palm, x along the knuckles' pointing direction, z from little finger to index"""
        P = s.P; w = P.head("wrist."+S); i, l = P.head("finger2-1."+S), P.head("finger5-1."+S); z = (i-l).normalized(); x = ((i+l)/2-w); x = (x-z*x.dot(z)).normalized(); y = z.cross(x); mid = P.head("finger3-2."+S); pal = y if (mid-(i+l)/2).dot(y) > 0 else -y
        return s.T@(Matrix.Translation((i+l)/2+pal*.028-x*.012)@Matrix((x, y, z)).transposed().to_4x4())
    def look(s, at, head=.8, eyes_=1., roll=0, gaze=None):
        """turn neck+head part of the way to a world point, eyes make up the rest"""
        P = s.P; e = (P.head("eye.L")+P.head("eye.R"))/2; c = s.I@Vector(at); base = -(P.M("head").to_3x3()@s.P.rest["head"].to_3x3().inverted()@Vector((0, 1, 0))); d = (c-e).normalized(); yaw = lambda v: math.degrees(math.atan2(v.x, -v.y)); pit = lambda v: -math.degrees(math.asin(max(-1, min(1, v.normalized().z)))); dy, dp = yaw(d)-yaw(base), pit(d)-pit(base)
        if "Meher" in s.rig.name: dp = max(dp, -15/max(head, .1))      # her long front lock is carried by the head: past this it would lift off the shoulder, so the eyes do the rest
        for n, q in (("neck01", .2), ("neck02", .2), ("neck03", .15), ("head", .45)): P.rot(n, x=dp*head*q, z=dy*head*q, y=roll*q)
        c = s.I@Vector(gaze) if gaze is not None else c
        for E in "LR":
            h = P.head("eye."+E); f = -(P.M("eye."+E).to_3x3()@P.rest["eye."+E].to_3x3().inverted()@Vector((0, 1, 0))); q = f.rotation_difference((c-h).normalized()); ax, an_ = q.to_axis_angle(); P.axis("eye."+E, ax, max(-32, min(32, math.degrees(an_)*eyes_)))
    def apply(s, f=1): s.P.key(f)
