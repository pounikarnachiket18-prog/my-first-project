"""Approval shots B (freshwater riverbed) and C (submerged tram).  usage: shot_B_C.py B|C out_prefix [pct] [samples]"""
import sys, os, json, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "lib"))
from core import *; import water, riverbed as rb, fish, tram, growth
which, out = sys.argv[1:3]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 35; smp = int(sys.argv[4]) if len(sys.argv) > 4 else 24
T0 = time.time(); sc = reset(); water.save_caustic(out+"_caustic.png", 1.3); water.water_body(out+"_caustic.png", clarity=1.15 if which == 'B' else 1.25)
r = np.random.default_rng(7)
S = {k: fish.School(k) for k in fish.SP}; bvh = None
def swim(sp, p, yaw, pitch=0., s=1.):
    """Place a fish only where its body clears the tram, the bed and other fish."""
    from mathutils import Vector
    R = fish.SP[sp]['L']*s*.5; d = np.array([math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch)])
    for k in (-1, -.5, 0, .5, 1):
        q = np.array(p)+d*k*R
        if q[2] < rb.height(q[0], q[1], pads)+.28*R: return False
        if bvh and bvh.find_nearest(Vector(q))[3] < .30*R+.02: return False
        if any(np.linalg.norm(q-a) < .5*(R*.6+b*.6) for a, b in placed): return False
    placed.append((np.array(p, float), R)); S[sp].put(p, yaw, pitch, r.random(), int(r.integers(-1, 2)), s); return True
placed = []
def school(sp, n, c, e, yaw, spread=.25):
    k = 0
    for _ in range(n*6):
        if k == n: break
        p = np.array(c)+r.normal(0, 1, 3)*e; k += swim(sp, p, yaw+r.normal(0, spread), r.normal(0, .10), r.uniform(.75, 1.2))
if which == 'B':
    pads = (); cl = (0, -7.6, .95); tg = (.3, 0, 1.75); fo = 5.2
    rb.bed(pads); R, A, Bm, rock = rb.dress(3, 13, cam=cl[:2], rocks=80, stones=650, grass=190, weeds=70, clear=[(0, -5.6, 1.3)])
    for me, e in rb.scan("dead_tree_trunk_02")[:1]: s = 4.6/max(e); rb.put(me, (1.0, -.9, float(rb.height(1., -.9))-.08), .5, s, (0, .05))
    for x, y, s in ((-1.7, -3.6, .75), (-2.3, -2.6, 1.2), (1.75, -4.1, .45), (2.6, 1.6, 1.5)): rock(x, y, s)
    for x, y, k, s in ((-1.15, -5.1, 0, .8), (-1.45, -4.7, 2, .9), (1.35, -5.0, 5, .75), (1.75, -4.4, 1, 1.0), (-.95, -4.2, 4, .8)): rb.put(A[k], (x, y, float(rb.height(x, y))), .2, s)
    for x, y, k, s in ((1.55, -3.4, 0, 1.), (-1.9, -3.9, 3, .9), (2.1, -2.7, 2, 1.15)): rb.put(Bm[k], (x, y, float(rb.height(x, y))), k, s)
    swim('carp', (-.35, -3.9, 1.02), .15, .02); swim('carp', (.75, -2.7, .72), .42, -.05, .85); swim('perch', (.62, -5.0, .78), 2.85, .03); swim('perch', (.25, -4.4, 1.42), 3.2, 0, .9); swim('perch', (1.0, -4.0, 1.6), 2.9, .05, .85)
    school('roach', 46, (-.4, -.6, 3.4), (1.5, 1.2, .55), .25); school('roach', 16, (1.6, -2.6, 2.5), (.5, .6, .25), 2.9)
else:
    ang = math.radians(-63); cx, cy = 1.25-6.5*math.cos(ang), -1.5-6.5*math.sin(ang); pads = [(cx, cy, 6.5, 1.3, ang, -.02)]; cl = (-.75, -8.6, 1.25); tg = (.10, 0, 2.15); fo = 7.2
    # stripped as in the story (no seats, doors, glass, running gear), then aged and colonised
    col, root, M, B = tram.build("sunk", number="1907", age=.55, algae=.74, lit=0, glass=False, doors=False, seats=False, trucks=False, polefit=False)
    root.location = (cx, cy, -.52); root.rotation_euler = (math.radians(3.2), math.radians(1.0), ang); bpy.context.view_layer.update()
    rb.bed(pads); R, A, Bm, rock = rb.dress(5, 15, pads=pads, cam=cl[:2], rocks=70, stones=620, grass=210, weeds=70, clear=[(-.6, -6., 1.3)])
    bvh = growth.colonise(list(col.objects), 2, mussels=7500, sponges=110, tufts=300, zmin=.05)
    for me, e in rb.scan("dead_tree_trunk_02")[:1]: s = 3.4/max(e); rb.put(me, (-2.7, -1.6, float(rb.height(-2.7, -1.6, pads))-.05), 1.0, s, (0, .04))
    for x, y, s in ((-2.35, -4.5, .8), (1.25, -5.3, .5), (.7, -4.4, .28), (2.9, -2.6, 1.1)): rock(x, y, s)
    for x, y, k, s in ((-2.2, -5.0, 0, .9), (-2.5, -4.6, 3, 1.), (.75, -6.0, 5, .7), (1.25, -4.8, 1, 1.), (-1.9, -4.0, 4, .9), (1.6, -4.2, 2, 1.1)): rb.put(A[k], (x, y, float(rb.height(x, y, pads))), .2, s)
    for x, y, k, s in ((1.9, -3.7, 0, 1.), (-2.6, -3.7, 3, 1.)): rb.put(Bm[k], (x, y, float(rb.height(x, y, pads))), k, s)
    swim('carp', (-1.15, -4.3, .95), .2, .02); swim('carp', (-.35, -3.4, .62), .45, -.03, .9); swim('catfish', (.45, -5.0, .42), 2.95, .02, .8)
    for p, y, k in (((-.55, -5.4, 1.75), 2.9, .9), ((-.15, -4.8, 1.62), .35, .8), ((-.8, -5.0, 1.42), 2.8, 1.)): swim('perch', p, y, .03, k)
    c, s = math.cos(ang), math.sin(ang)
    W = lambda u, v, z: (cx+u*c-v*s, cy+u*s+v*c, z)                 # tram-local → world
    for k in range(26): swim('perch' if k % 3 else 'roach', W(r.uniform(-5, 5.6), r.uniform(-.6, .6), r.uniform(.7, 1.7)), ang+r.choice([0, math.pi])+r.normal(0, .5), r.normal(0, .1), .9)
    for u in (0, 4.72, -4.72): swim('perch', W(u, -1.35, 1.15), ang+math.pi/2+r.normal(0, .3), 0, 1.)          # nosing through the doorways
    school('roach', 60, (-.7, .3, 4.15), (1.5, 1.6, .5), -.35); school('roach', 26, (-2.2, -1.8, 2.7), (.6, 1., .35), 1.2)
    school('roach', 40, (3.5, 9, 5), (3, 2, .7), 2.7)
cam = camera(cl, tg, 25, focus=fo, fstop=3.2 if which == 'B' else 4.5); bpy.context.view_layer.update()
cycles(1080, 1920, pct, smp, out+".exr", 6); print("scene", round(time.time()-T0), "s  objects", len(bpy.data.objects)); json.dump(water.cam_info(cam), open(out+"_cam.json", "w"))
if '--crop' in sys.argv: rr = sc.render; rr.use_border = rr.use_crop_to_border = True; rr.border_min_x, rr.border_max_x, rr.border_min_y, rr.border_max_y = 0, .3, 0, .12
if '--save' in sys.argv: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out+".blend", compress=True)
T0 = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time()-T0), "s")
