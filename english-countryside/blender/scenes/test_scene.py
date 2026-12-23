"""Representative visual test: 'He still comes every spring' (scene 13 of the plan).
usage: test_scene.py SHOT(A|B|C) outdir rx ry spp start end [step]"""
import sys, os, bpy, math, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mathutils import Vector, Matrix
from lib import sets as S, cast, characters as ch, anim as an
SHOTS = dict(A=dict(frames=76), B=dict(frames=62), C=dict(frames=78))
def tuck_hem(A):
    """seated: the jumper's side and back hem folds away under the gilet instead of catching on the thighs"""
    import bmesh
    o = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("jumper") and o.name.startswith(A["rig"].name.split("_rig")[0][:6]))
    hip = A["rig"].data.bones["upperleg01.L"].head_local.z; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < hip+.06 and (abs(v.co.x) > .09 or v.co.y > .02)], context="VERTS"); bm.to_mesh(o.data); bm.free()
def setup(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; n = SHOTS[shot]["frames"]; s.frame_start, s.frame_end = 1, n; s.render.fps = 24
    A = ch.build(cast.ARTHUR_OLD); rig = A["rig"]; kb = A["body"].data.shape_keys.key_blocks; P = an.Pose(rig)
    S.bench((0, 0, 0), math.pi); rig.rotation_euler[2] = math.pi    # he faces +Y, the hill
    if shot == "A":     # low tracking walk along the mown path
        W = an.Walk(P, step=.47, T=.66); y0 = -9.4
        rig.location = (0, y0, 0)
        for f in range(1, n+1):
            t = (f-1)/24+.35; d = W.pose(t, look=(4*math.sin(t*.8), 2+3*an.ss(1.4, 2.6, t)), eyes=(0, 0)); P.key(f)
        v = W.step/W.T
        S.heart_garden((0, -6), view=(.5, -2.6, 180, 40))
        cam = S.camera((0, 0, 1), (0, 1, 1), 40, 2.2, 3)
        for f in range(1, n+1, 3):
            t = (f-1)/24; yb = y0+v*(t+.35); c = Vector((1.15-.10*t, yb+3.35-.10*t, .62+.05*t)); S.keycam(cam, f, c, (0.02, yb, 1.02+.03*t), focus=(Vector((0, yb-.05, 1.4))-c).length)
        an.blink(kb, 40, .12)
        for e, val in (("mouth-corner-puller", .30), ("eyebrows-left-inner-up", .25), ("eyebrows-right-inner-up", .25)): kb[e].value = val
        sk = S.sky("golden"); S.aim_sun(sk, 72, 25)
    if shot == "B":     # over the shoulder: the hill
        rig.location = (.30, -.02, 0)
        for f in range(1, n+1, 2): t = f/24; an.sit(P, breath=math.sin(t*1.5)); an.head_look(P, yaw=-3*an.ss(.5, 2.2, t), pitch=-2-3*an.ss(.6, 2, t)); P.key(f)
        S.heart_garden((0, -3.2), view=(0, -4.6, 0, 34)); cam = S.camera((0, 0, 1), (0, 1, 1), 38, 2.8, 3)
        for f in range(1, n+1, 6): t = ease = an.ease((f-1)/(n-1)); S.keycam(cam, f, (-.95+.25*t, -3.35+.45*t, 1.50+.10*t), (1.05-.15*t, 8, 2.0+.12*t), focus=3.6)
        S.country(view=(0, -4.6, 0, 30)); sk = S.sky("golden"); S.aim_sun(sk, -58, 24)
    if shot == "C":     # close: memory turns into a smile
        rig.location = (.30, -.02, 0)
        for f in range(1, n+1):
            t = f/24; b = math.sin(t*1.35-.6); an.sit(P, breath=b); k = an.ss(1.0, 2.4, t); an.head_look(P, yaw=-7+5*k+.8*math.sin(t*.9), pitch=9-13*k, roll=1.5-1.5*k, eyes=(4-4*k, 5-5*k)); P.key(f)
        tuck_hem(A)
        ks = [(1, 0), (30, .02), (60, 1), (78, 1)]
        for f, v in ks:
            for e, a, bb in (("mouth-corner-puller", .15, 1.0), ("eye-left-slit", .05, .28), ("eye-right-slit", .05, .28), ("eyebrows-left-inner-up", .55, .30), ("eyebrows-right-inner-up", .55, .30), ("eyebrows-left-up", 0, .18), ("eyebrows-right-up", 0, .18)): an.keyval(kb, e, f, a+(bb-a)*v)
        an.blink(kb, 27, 0.); 
        S.heart_garden((0, 0), view=(.2, 2.6, 180, 30), near_r=14); cam = S.camera((0, 0, 1), (0, 1, 1), 62, 2.4, 2)
        for f in range(1, n+1, 6): t = (f-1)/(n-1); c = Vector((-.72+.12*t, 2.02-.22*t, 1.24)); S.keycam(cam, f, c, (.27, .05, 1.185), focus=(Vector((.28, .16, 1.23))-c).length)
        sk = S.sky("golden"); S.aim_sun(sk, -40, 27)
    S.tower((14, S.HILL[1]-14, float(S.height(14, S.HILL[1]-14))-1), 1.5)
    S.haze(1500, (.84, .74, .64), .60)
    return s
if __name__ == "__main__":
    sh, out, rx, ry, spp, a, b = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]); step = int(sys.argv[8]) if len(sys.argv) > 8 else 1; th = int(os.environ.get("TH", 0)); t = time.time(); s = setup(sh); os.makedirs(out, exist_ok=True); S.render(rx, ry, spp, threads=th); print("built", time.time()-t, flush=True)
    for f in range(a, b+1, step):
        p = os.path.abspath(f"{out}/{sh}_{f:04d}.png")
        if os.path.exists(p): continue
        t = time.time(); s.frame_set(f); s.render.filepath = p[:-4]+".part.png"; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+".part.png", p); print("frame", sh, f, round(time.time()-t, 1), flush=True)
