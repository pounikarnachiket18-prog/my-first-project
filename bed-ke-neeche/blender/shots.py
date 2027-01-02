"""shots.py ID,ID scale% spp : posed stills of the key shots (times are those of the reference)"""
import base, sys, os, math, bpy
import look as K
from look import stand, sit, to_ear, headm, V, UP
from mathutils import Matrix
from lib import stage; stage.B = base.B
from lib import render as R, materials as M
from lib.sets import box, plane_img, imgmat, link
import places as P
def phone(n="Ph", col="#a8242e"):
    o = box(n, (0, 0, 0), (.075, .009, .158), M.simple(n+"_c", M.srgb(col), .3), .004); q = plane_img(n+"_s", (0, -.0050, 0), .069, .150, imgmat(n+"_call", base.IMG("call"), 1.1, .2)); q.parent = o
    for k, (x, y, z, w, d, h, c) in enumerate(((.018, .0060, .056, .030, .005, .036, "#3a0d12"), (.018, .0088, .064, .012, .002, .012, "#050507"), (.018, .0088, .048, .012, .002, .012, "#050507"), (-.008, .0060, .064, .006, .003, .006, "#f4efe0"))): b = box(f"{n}_b{k}", (x, y, z), (w, d, h), M.simple(f"phb{c}", M.srgb(c), .12), .0015 if k else .003); b.parent = o
    return o
def ear(a, S="R", col="#a8242e"): to_ear(a, S, phone(a.rig.name[:3]+"Ph", col), off=.088, d=.004, w=(.050, .018, -.050), curl=46)
def lying(a, loc, yaw=0, roll=0):
    """on the side, head towards -x, face towards -y"""
    T = Matrix.Translation(loc)@Matrix.Rotation(yaw, 4, 'Z')@Matrix.Rotation(roll, 4, 'X')@Matrix.Rotation(-math.pi/2, 4, 'Y'); a.rig.rotation_mode = 'XYZ'; a.rig.location = T.to_translation(); a.rig.rotation_euler = T.to_euler(); a.T = T; a.I = T.inverted(); a.stand()
L = {}
def shot(s, who): return lambda f: (L.setdefault(f.__name__, (s, who, f)), f)[1]
def under(A, ex={"cold": .8}):
    c = A["Chor"]; lying(c, (1.02, .46, .235), .10); c.look(V((-.45, -2.6, .30)), .6); c.mix(ex, {}, 0); return c
@shot("bedroom", ("CHOR", "RIYA"))
def s01(A):      # 0.0 the phone under the bed and the face behind it
    c = under(A); p = phone(); p.matrix_world = Matrix.Translation((-.36, -.20, .0055))@Matrix.Rotation(.5, 4, 'Z')@Matrix.Rotation(-math.pi/2, 4, 'X'); r = A["Riya"]; sit(r, (.17, -.10, 0), -.75, seat=.22, lean=55, feet=-.30); r.look(V((.3, -1.5, .2)), .4); r.hand("R", (-.14, -.26, .07), (-1, .25, -.2), (0, -.3, 1), 20, elbow=(-.3, -.5, .6)); l = bpy.data.lights.new("TMP_g", 'AREA'); l.energy = 1.6; l.size = .16; l.color = (.75, .9, 1.); o = link(bpy.data.objects.new("TMP_g", l)); o.location = (-.50, -.20, .05); o.rotation_euler = (V((-.72, .5, .26))-o.location).to_track_quat('-Z', 'Y').to_euler()
    e = c.eyes(); return dict(cam=(-.50, -1.25, .36), at=(-.36, .3, .34), lens=33, f=5, focus=e, ev=.55)
def riya(A, ex, v, at, gz=None, roll=-3):
    r = A["Riya"]; sit(r, (.0, .32, 0), 0, seat=.66, lean=3, feet=-.38); r.look(V(at), .8, roll=roll, gaze=V(gz) if gz else None); r.mix(ex, v, 0); ear(r); r.hand("L", (.20, -.06, .80), (-.2, -1, -.2), (.2, -.2, 1), 24); return r
@shot("bedroom", ("RIYA",))
def s02(A): r = riya(A, {"nervous": .5, "shock": .25}, {"a": .7}, (-.35, -2.0, 1.28)); e = r.eyes(); return dict(cam=(-.24, -.82, 1.36), at=(e.x-.03, e.y, e.z-.07), lens=42, f=2.8, focus=e, ev=.35)
@shot("bedroom", ("RIYA",))
def s09(A): r = riya(A, {"fear": .8, "pleading": .4}, {}, (-.2, -2.0, 1.3), (-1.2, -.8, .5)); e = r.eyes(); return dict(cam=(-.10, -.72, 1.36), at=(e.x-.03, e.y, e.z-.07), lens=46, f=2.6, focus=e, ev=.35)
def mum(A, ex, v, gz=None):
    m = A["Mummy"]; stand(m, (0, .25, 0), .06, 2); m.look(V((-.15, -1.6, 1.42)), .8, roll=3, gaze=V(gz) if gz else None); m.mix(ex, v, 0); ear(m, "R", "#1d3f6e"); return m
@shot("mother", ("MUMMY",))
def s05(A): m = mum(A, {"shock": .45, "pleading": .7}, {"a": .8}); e = m.eyes(); return dict(cam=(-.10, -.98, e.z+.02), at=(e.x+.02, e.y, e.z-.06), lens=44, f=3, focus=e, ev=.3)
@shot("bedroom", ("RIYA", "CHOR"))
def s20(A):      # 39.3 chaar: he is standing behind her
    r = A["Riya"]; stand(r, (.15, -1.75, 0), 0, 2); r.look(V((.0, -3.4, 1.45)), .8, gaze=V((.5, -3.4, 1.4))); r.mix({"fear": .75, "pleading": .4}, {}, 0); ear(r); c = A["Chor"]; stand(c, (-.33, -.45, 0), .08, 4); c.look(r.eyes(), .8, roll=-4); c.mix({"cold": 1., "angry": .35}, {}, 0); e = r.eyes(); return dict(cam=(.0, -2.95, 1.48), at=(.0, -1.7, 1.38), lens=40, f=4, focus=e, ev=.35)
@shot("corridor", ("RIYA", "SAAYA"))
def s28(A):      # 54.7 the second man behind her
    r = A["Riya"]; stand(r, (.30, -1.75, 0), math.pi, 2); r.look(V((.05, .4, 1.45)), .8, gaze=V((.4, .2, 1.4))); r.mix({"fear": 1., "pleading": .3}, {"E": .2}, 0); ear(r); s = A["Saaya"]; stand(s, (-.30, -3.75, 0), math.pi, 5); e = r.eyes(); return dict(cam=(.10, -.45, 1.50), at=(.08, -1.8, 1.42), lens=34, f=5, focus=e, ev=.35)
@shot("gate", ("GUARD", "CHOR", "SAAYA"))
def guard(A):    # NEW 52.0 the guard sees two men go in
    g = A["Guard"]; stand(g, (-.30, -.12, 0), .05, 8); g.look(V((1.0, 1.1, 1.45)), .62, roll=4, gaze=V((1.1, 2.2, 1.3))); g.mix({"suspicious": .8, "nervous": .25}, {}, 0); g.hand("R", (-.20, -.50, .80), (.35, -.8, -.2), (-.3, -.2, 1), 42, elbow=(-.9, .3, -.5)); g.hand("L", (.02, -.48, .79), (.1, -1, -.12), UP, 12, elbow=(.9, .3, -.5))
    a = A["Chor"]; stand(a, (.62, 2.35, 0), math.pi-.1, 3); a.look(V((.1, 0, 1.45)), .5); a.mix({"cold": 1}, {}, 0); s = A["Saaya"]; stand(s, (1.16, 3.0, 0), math.pi, 4)
    for q, k in ((a, 1), (s, -1)):
        for S, z in (("L", k), ("R", -k)): r = q.P.rest["foot."+S].to_translation(); q.P.ik("upperleg01."+S, "lowerleg01."+S, "foot."+S, V((r.x*.7, r.y-.20*z, r.z+(.05 if z < 0 else 0))), (0, -1, 0))
    return dict(cam=(.20, -1.95, 1.58), at=(.18, .6, 1.45), lens=29, f=5, focus=g.eyes(), ev=.45)
if __name__ == "__main__":
    ids, pc, spp = sys.argv[1].split(","), float(sys.argv[2]), int(sys.argv[3])
    for i in ids:
        s, who, f = L[i]; A = R.open_set(s, who); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = round(1080*pc/200)*2, round(1920*pc/200)*2; sc.cycles.samples = spp; fr = f(A); [a.apply(1) for a in A.values()]; sc.frame_set(1); R.camera(fr); sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = f"{base.ROOT}/tmp/look/{i}.png"; bpy.ops.render.render(write_still=True); print("LOOK", i, flush=True)
