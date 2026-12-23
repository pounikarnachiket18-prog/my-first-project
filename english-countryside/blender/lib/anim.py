"""Pose/animation system. FK+analytic IK solved per frame in armature space, then keyed. No sliding feet."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
def ss(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def ease(t): t = min(1, max(0, t)); return t*t*t*(t*(6*t-15)+10)
TW = 8
class Pose:
    def __init__(s, rig):
        s.rig = rig; s.b = rig.data.bones; s.rest = {b.name: b.matrix_local.copy() for b in s.b}; s.inv = {k: m.inverted() for k, m in s.rest.items()}; s.par = {b.name: b.parent.name if b.parent else None for b in s.b}
        for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
        s.reset(); s.used = set(); s.lastq = {}
    def reset(s): s.basis = {}; s.pre = Matrix.Identity(4); s._m = {}
    def M(s, n):
        if n in s._m: return s._m[n]
        p = s.par[n]; m = (s.M(p)@s.inv[p]@s.rest[n]) if p else s.rest[n].copy()
        if n in s.basis: m = m@s.basis[n]
        s._m[n] = m; return m
    def head(s, n): return s.M(n).to_translation()
    def tail(s, n): return s.M(n)@Vector((0, s.b[n].length, 0))
    def _set(s, n, R, T=None):
        cur = s.M(n).copy(); h = cur.to_translation(); new = Matrix.Translation(h+(T or Vector()))@R.to_matrix().to_4x4()@Matrix.Translation(-h)@cur
        s.basis[n] = s.basis.get(n, Matrix.Identity(4))@(cur.inverted()@new); s._m = {}; s.used.add(n)
    def rot(s, n, x=0, y=0, z=0):
        """extra armature-space euler rotation in degrees (x: nod fwd(+)=down for -Y facing, z: turn)"""
        s._set(n, (Matrix.Rotation(math.radians(z), 3, 'Z')@Matrix.Rotation(math.radians(y), 3, 'Y')@Matrix.Rotation(math.radians(x), 3, 'X')).to_quaternion())
    def axis(s, n, ax, deg): s._set(n, Quaternion(ax, math.radians(deg)))
    def move(s, n, v): s._set(n, Quaternion(), Vector(v))
    def aim(s, n, frm, to): h = s.head(n); s._set(n, (frm-h).rotation_difference(to-h))
    def ik(s, up, low, end, tgt, pole):
        H, K, A = s.head(up), s.head(low), s.head(end); a = (K-H).length; b = (A-K).length; d = tgt-H; L = min(d.length, (a+b)*.9985); d.normalize()
        x = (a*a-b*b+L*L)/(2*L); h = math.sqrt(max(0, a*a-x*x)); p = Vector(pole); p = (p-d*p.dot(d)).normalized(); s.aim(up, K, H+d*x+p*h); s.aim(low, s.head(end), H+d*L)
    def orient(s, n, R):
        """bone orientation := rest orientation rotated by R (armature space)"""
        cur = s.M(n).to_quaternion(); want = R@s.rest[n].to_quaternion(); s._set(n, want@cur.inverted())
    def fingers(s, S, curl, spread=0, thumb=None):
        w = s.head("wrist."+S); a = s.head("finger2-1."+S)-w; b = s.head("finger5-1."+S)-w; pn = a.cross(b).normalized()
        for f in range(1, 6):
            for k in range(1, 4):
                n = f"finger{f}-{k}.{S}"; d = (s.tail(n)-s.head(n)).normalized(); ax = d.cross(pn).normalized()*(1 if S == "L" else -1)
                c = (thumb if thumb is not None else curl*.45) if f == 1 else curl*(1+.10*(f-2))
                s.axis(n, ax*s.fs, c*(1 if k == 1 else 1.15))
    fs = -1
    def key(s, f):
        for n in s.used:
            p = s.rig.pose.bones[n]; l, q, _ = s.basis.get(n, Matrix.Identity(4)).decompose()
            if n in s.lastq and s.lastq[n].dot(q) < 0: q.negate()
            s.lastq[n] = q.copy(); p.location = l; p.rotation_quaternion = q
            p.keyframe_insert("rotation_quaternion", frame=f)
            if l.length > 1e-6 or n == "root": p.keyframe_insert("location", frame=f)
def head_look(P, yaw=0, pitch=0, roll=0, eyes=(0, 0)):
    for n, w in (("neck01", .2), ("neck02", .2), ("neck03", .15), ("head", .45)): P.rot(n, x=pitch*w, y=roll*w, z=yaw*w)
    for e in "LR": P.rot("eye."+e, x=eyes[1], z=eyes[0])
def rest_arm(P, S, fwd=0, out=.10, bend=.16, curl=16):
    """arm hanging naturally; fwd metres of hand swing (toward -Y)"""
    sg = 1 if S == "L" else -1; sh = P.head("upperarm01."+S); L = (P.head("lowerarm01."+S)-sh).length+(P.head("wrist."+S)-P.head("lowerarm01."+S)).length
    P.rot("clavicle."+S, y=6*sg); sh = P.head("upperarm01."+S)
    tgt = sh+Vector((sg*out, -fwd-.05, -math.sqrt(max(.01, (L*(1-bend*.22))**2-out**2-(fwd+.05)**2)))); P.ik("upperarm01."+S, "lowerarm01."+S, "wrist."+S, tgt, (sg*.55, 1, 0))
    d = (P.head("wrist."+S)-P.head("lowerarm01."+S)).normalized(); P.axis("lowerarm01."+S, d, TW*sg)
    h = P.head("finger3-1."+S); w = P.head("wrist."+S); P.aim("wrist."+S, h, w+(d*.75+Vector((-.10*sg, -.10, -.45))).normalized()); P.fingers(S, curl)
class Walk:
    """planted-footprint walk along -Y in rig space. dist(t) returned for moving the rig-root via 'root' bone"""
    def __init__(s, P, step=.50, T=.62, stoop=6, lift=.055, arm=.15):
        s.P, s.step, s.T, s.stoop, s.lift, s.arm = P, step, T, stoop, lift, arm; r = P.rest
        s.ank = {S: r["foot."+S].to_translation() for S in "LR"}; s.ball = {S: r["toe2-1."+S].to_translation() for S in "LR"}
    def foot(s, S, t):
        off = 0 if S == "L" else 1; c = (t/s.T-off)/2; n = math.floor(c); u = c-n; y0 = -(2*n+off)*s.step; st = .60   # contact at u=0
        a = s.ank[S].copy(); ball = s.ball[S]; heel = Vector((a.x, a.y+.055, 0)); pitch = 0; y = y0
        if u < st:
            v = u/st
            if v < .16: pitch = -17*(1-ease(v/.16)); piv = heel
            else: pitch = 36*ease((v-.55)/.45)**1.3; piv = Vector((a.x, ball.y, .015))
            toe = pitch if v > .16 else 0; dz = 0
        else:
            v = (u-st)/(1-st); e = ease(v)*.85+v*.15; y = y0-2*s.step*e; pitch = 36*(1-ease(v/.55)) if v < .55 else -17*ease((v-.55)/.45); w = ease(v); piv = Vector((a.x, ball.y, .015)).lerp(heel, w); toe = 36*max(0, 1-v/.3); dz = s.lift*math.sin(math.pi*v)**1.2
        R = Matrix.Rotation(math.radians(pitch), 3, 'X'); q = piv+R@(a-piv); q.y += y; q.z += dz; q.x *= .62; return q, pitch, toe
    def pose(s, t, look=(0, 0), eyes=(0, 0), weight=1):
        P = s.P; P.reset(); ph = math.pi*t/s.T; y = -(t/s.T-.62)*s.step   # pelvis progress
        sw = math.sin(ph); bob = -.012-.013*math.cos(2*ph+.5)
        P.move("root", (.020*math.sin(ph+.35), y, bob-.012)); P.rot("root", z=5*math.cos(ph), y=-2.2*math.sin(ph+.2), x=2)
        for n, w in (("spine05", .15), ("spine04", .25), ("spine03", .25), ("spine02", .2), ("spine01", .15)): P.rot(n, x=s.stoop*w, z=-10*math.cos(ph)*w, y=3*math.sin(ph+.2)*w)
        for S in "LR":
            q, pt, toe = s.foot(S, t); P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, q, (.10 if S == "L" else -.10, -1, .0)); P.orient("foot."+S, Matrix.Rotation(math.radians(pt), 3, 'X').to_quaternion())
            for k in range(1, 6): P.rot(f"toe{k}-1.{S}", x=-toe*.8)
            sg = -1 if S == "L" else 1; a = math.cos(ph-.18)*sg; rest_arm(P, S, fwd=s.arm*a+.02, out=.045, bend=.25+.25*max(0, a), curl=20)
        head_look(P, yaw=5*math.cos(ph)*.4+look[0], pitch=-s.stoop*.7+look[1]+.8*math.cos(2*ph), eyes=eyes); return -y
def sit(P, seat=.45, back=-6, breath=0, hands=True, lean=0):
    """seated pose, rig origin under the pelvis on the bench; feet flat"""
    P.reset(); r = P.rest; hip = r["upperleg01.L"].to_translation(); P.move("root", (0, .0, seat+.115-hip.z)); P.rot("root", x=-8)
    for n, w in (("spine05", .1), ("spine04", .3), ("spine03", .3), ("spine02", .2), ("spine01", .1)): P.rot(n, x=(12+lean)*w-breath*.6*w)
    for S in "LR":
        sg = 1 if S == "L" else -1; a = r["foot."+S].to_translation(); P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, Vector((sg*.115, -.44+(.05 if S == "R" else 0), a.z)), (sg*.08, -1, .6)); P.orient("foot."+S, Matrix.Rotation(math.radians(8*sg), 3, 'Z').to_quaternion())
        if hands:
            P.rot("clavicle."+S, y=(5-breath*.5)*sg); P.ik("upperarm01."+S, "lowerarm01."+S, "wrist."+S, Vector((sg*.10, -.265 if S == "L" else -.235, seat+.235+breath*.0015)), (sg*1.0, .9, -.3))
            d = (P.head("wrist."+S)-P.head("lowerarm01."+S)).normalized(); P.axis("lowerarm01."+S, d, -20*sg); w = P.head("wrist."+S); P.aim("wrist."+S, P.head("finger3-1."+S), w+Vector((-.55*sg, -.85, -.42)).normalized()); P.fingers(S, 18)
def keyval(kb, name, f, v): kb[name].value = v; kb[name].keyframe_insert("value", frame=f)
def blink(kb, f, base=0.):
    for S in ("left", "right"):
        n = f"eye-{S}-closure"
        for df, v in ((-3, base), (0, 1), (1, 1), (5, base)): keyval(kb, n, f+df, v)
def stand(P, lean=4, sway=0., hipz=0., turn=0., breath=0., feet=.60, stag=.03):
    """weight on planted feet; lean pitches the trunk from the hips, sway shifts the pelvis sideways"""
    P.reset(); r = P.rest; P.move("root", (sway, .012*lean/6, -.014+hipz)); P.rot("root", x=lean*.35, y=-sway*60, z=turn)
    for n, w in (("spine05", .2), ("spine04", .25), ("spine03", .25), ("spine02", .2), ("spine01", .1)): P.rot(n, x=(lean-breath*.7)*w, y=sway*70*w)
    for S in "LR":
        sg = 1 if S == "L" else -1; a = r["foot."+S].to_translation(); P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, Vector((a.x*feet, a.y-sg*stag, a.z)), (sg*.12, -1, 0)); P.orient("foot."+S, Matrix.Rotation(math.radians(7*sg), 3, 'Z').to_quaternion())
def hand(P, S, tgt, pole=None, point=None, curl=18, thumb=None, twist=0, shrug=4, normal=None):
    """put a wrist somewhere; point = direction the fingers run, twist = forearm roll in degrees"""
    sg = 1 if S == "L" else -1; P.rot("clavicle."+S, y=shrug*sg); P.ik("upperarm01."+S, "lowerarm01."+S, "wrist."+S, Vector(tgt), pole or (sg*.8, .5, -.5))
    d = (P.head("wrist."+S)-P.head("lowerarm01."+S)).normalized(); P.axis("lowerarm01."+S, d, twist*sg)
    if point and normal: P.orient("wrist."+S, palmq(P, S, Vector(point), Vector(normal)))
    elif point: w = P.head("wrist."+S); P.aim("wrist."+S, P.head("finger3-1."+S), w+Vector(point).normalized())
    P.fingers(S, curl, thumb=thumb)
def carried(P, bone, rest_world):
    """armature-space matrix of something fixed to a bone, given where it sat at rest"""
    return P.M(bone)@P.inv[bone]@rest_world
def kneel(P, lean=30, front="L", hip=.50, breath=0., turn=0.):
    """one knee down, the other foot planted ahead"""
    P.reset(); r = P.rest; hz = r["upperleg01.L"].to_translation().z; k = hz/1.02; P.move("root", (0, .06, hip*k-hz)); P.rot("root", x=lean*.35, z=turn)
    for n, w in (("spine05", .2), ("spine04", .25), ("spine03", .25), ("spine02", .2), ("spine01", .1)): P.rot(n, x=(lean-breath*.7)*w*.8)
    for S in "LR":
        sg = 1 if S == "L" else -1; a = r["foot."+S].to_translation()
        if S == front: P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, Vector((sg*.17*k, -.34*k, a.z)), (sg*.35, -1, .8)); P.orient("foot."+S, Matrix.Rotation(math.radians(10*sg), 3, 'Z').to_quaternion())
        else: P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, Vector((sg*.14*k, .46*k, a.z+.045)), (sg*.15, -1, -1.6)); P.orient("foot."+S, Matrix.Rotation(math.radians(62), 3, 'X').to_quaternion())
def grip(P, S):
    """centre of the closed hand: midway between thumb and the middle fingers"""
    return (P.head("finger1-3."+S)*1.0+P.head("finger2-3."+S)*.5+P.head("finger3-3."+S)*.5)*.5
def grab(P, S, at, wrist, it=3, **kw):
    """solve the wrist so that the grip lands on `at`; wrist is only the first guess"""
    w = Vector(wrist)
    for _ in range(it): hand(P, S, w, **kw); w = w+(Vector(at)-grip(P, S))
    hand(P, S, w, **kw); return grip(P, S)
def palmq(P, S, f, n):
    """rotation from rest that points the fingers along f with the palm facing n"""
    h = lambda b: P.rest[b+"."+S].to_translation(); a = (h("finger3-1")-h("wrist")).normalized(); m = (h("finger3-3")-h("finger3-1")).normalized()-a; m = (m-a*m.dot(a)).normalized(); f = f.normalized(); n = (n-f*n.dot(f)).normalized()
    B = lambda u, v: Matrix((u, v, u.cross(v))).transposed()
    return (B(f, n)@B(a, m).transposed()).to_quaternion()
