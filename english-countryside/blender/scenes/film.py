"""The film, one function per scene (numbers match docs/02 and remotion/src/film.json).
usage: film.py SCENE outdir rx ry spp start end [step]     finished frames are skipped, so a run can be resumed"""
import sys, os, bpy, bmesh, math, time, random, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mathutils import Vector, Matrix
from lib import sets as S, vegetation as V, materials as M, cast, characters as ch, anim as an, props as PR
Z = lambda P, z=0: np.column_stack([P, np.full(len(P), z)])
FPS = 24
if os.environ.get('LITE'): V.scatter = lambda *a, **k: None; S.country = lambda *a, **k: None; S.cottage = lambda *a, **k: None     # quick pose checks without plants
FRAMES = {"n1": 120, "n2": 100, "n3": 120, "n4": 130, "n5": 130, "01w": 84, "01r": 250, "04g": 132, "11a": 88, "01": 168, "01a": 84, "01b": 84, "02": 144, "03": 96, "04": 144, "05": 168, "06": 120, "07": 192, "08a": 126, "08b": 124, "09a": 48, "09b": 48, "09c": 48, "09d": 48, "10": 160, "11": 172, "14": 216, "12": 252}
EXT = {"01a": 22, "01b": 60, "02": 12, "03": 29, "04": 48, "07": 29, "14": 81}; X = 0      # frames added after the original end so a scene can hold its line of the voice-over; earlier frames stay identical


WIDE = bool(os.environ.get("WIDE"))      # 16:9 cut: same cameras, but the sets need dressing further out to the sides
def feather(rng, x0, x1, y0, y1, dens, L=5, reach=22, ymin=None):
    """points outside a planted box, thinning with distance, so the planting has no edge"""
    k = int(dens*(x1-x0+2*reach)*(y1-y0+2*reach)); P = rng.uniform((x0-reach, y0-reach), (x1+reach, y1+reach), (k, 2)); d = np.hypot(np.maximum(0, np.maximum(x0-P[:,0], P[:,0]-x1)), np.maximum(0, np.maximum(y0-P[:,1], P[:,1]-y1)))
    return P[(d > 0) & (rng.random(k) < np.exp(-d/L)) & (P[:,1] > (y0 if ymin is None else ymin))]
def pitchcam(o, f, loc, pitch, yaw=0, lens=None):
    """camera by angles, safe when looking straight down (pitch 0 = down with +Y up, 90 = level)"""
    o.rotation_mode = 'XYZ'; o.location = loc; o.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    if lens: o.data.lens = lens; o.data.keyframe_insert("lens", frame=f)

def seed_mesh():
    """a drifting dandelion-style seed: stalk, achene and a parachute of fine hairs"""
    V_, F_ = [], []; rng = np.random.default_rng(1)
    def rod(a, b, r):
        a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); u = np.cross(d, [0, .3, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); o = len(V_)
        for p, q in ((a, r), (b, r*.5)): V_.extend([tuple(p+q*(math.cos(t)*u+math.sin(t)*w)) for t in (0, 2.09, 4.19)])
        F_.extend([(o+i, o+(i+1) % 3, o+3+(i+1) % 3, o+3+i) for i in range(3)])
    rod((0, 0, 0), (0, 0, -.030), .00035); rod((0, 0, -.030), (0, 0, -.037), .0012)
    for k in range(70): a = rng.uniform(0, 6.283); e = rng.uniform(.05, .85); L = .021*rng.uniform(.85, 1.1); rod((0, 0, 0), (L*math.cos(a)*math.cos(e), L*math.sin(a)*math.cos(e), L*math.sin(e)), .00022)
    me = bpy.data.meshes.new("seed"); me.from_pydata(V_, [], F_); m, nt, b = M.new("seedhair"); b.inputs['Base Color'].default_value = (.95, .92, .84, 1); b.inputs['Roughness'].default_value = .5
    b.inputs['Emission Color'].default_value = (1, .93, .78, 1); b.inputs['Emission Strength'].default_value = .55; me.materials.append(m); return me

# ---------------------------------------------------------------- 01 the wood with one empty place
def s01(n):
    rng = np.random.default_rng(4); path = lambda y: 1.6*np.sin(np.asarray(y)*.10); YH = 27.0
    m, nt, b = M.new("forestfloor"); g = M.N(nt, 'ShaderNodeNewGeometry'); nt.links.new(M.mix(nt, M.image(nt, "forest_leaves_02_col.jpg", M.scaled(nt, g.outputs[0], .4)), M.srgb("#4d6a2a"), .45), b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(m)
    q = np.arange(-72, 73, 4.6); GX, GY = np.meshgrid(q, q+60); T = np.stack([GX.ravel(), GY.ravel()], 1)+rng.normal(size=(GX.size, 2))*.8; off = np.abs(T[:,0]-path(T[:,1])); clear = np.hypot((T[:,0]-1)/15, (T[:,1]-YH-15)/14.5) < 1   # the empty place, wood on every side
    T = T[(off > 2.1) & (T[:,1] > 2.2) & ~clear & (np.abs(T[:,1]-YH) > 1.6)]; near = T[:,1] < YH+4
    V.scatter("Oaks", [V.tree("woodoak", 30+i, 8000) for i in range(6)], Z(T[near]), (.95, 1.3), 1, amp=.004, tilt=.04); V.scatter("OaksB", [V.tree("woodoak", 40+i, 5000) for i in range(4)], Z(T[~near]), (1.0, 1.35), 11, amp=0, tilt=.04)
    P = rng.uniform((-14, 0), (14, YH-.5), (40000, 2)); P = P[np.abs(P[:,0]-path(P[:,1])) > .55+.35*rng.random(len(P))]; V.scatter("Bells", [V.bluebell(i) for i in range(8)], Z(P), (.9, 1.3), 2)
    P = rng.uniform((-9, 0), (9, YH-1), (19000, 2)); V.scatter("Gr", [V.grass(i, .12) for i in range(5)], Z(P), (.6, 1.1), 3)
    with bpy.data.libraries.load(os.path.abspath("assets/models/fern_02/fern_02.blend")) as (a, bb): bb.objects = a.objects
    fm = [o.data for o in bb.objects if o and o.type == 'MESH']; P = rng.uniform((-10, 1.5), (10, YH-1.5), (230, 2)); P = P[np.abs(P[:,0]-path(P[:,1])) > 1.6]; V.scatter("Ferns", fm, Z(P), (.9, 1.5), 5)
    # the hedge, its one opening, and the light behind it
    gx = float(path(YH)); x = np.arange(-24, 24, .42); x = x[np.abs(x-gx) > 1.05]; E = np.vstack([np.stack([x, YH+rng.normal(size=len(x))*.12], 1), np.stack([x+.2, YH+.7+rng.normal(size=len(x))*.12], 1)])
    V.scatter("Hedge", [V.shrub(i, "hedge", .8, 1500) for i in range(5)], Z(E), (1.1, 1.35), 6, amp=.02, tilt=.05)
    P = rng.uniform((-12, YH+1.4), (15, YH+34), (15000, 2)); P = P[np.abs(P[:,0]-gx) > .7]; V.scatter("Daff", [V.daffodil(i, i < 3) for i in range(9)], Z(P), (.95, 1.3), 8, amp=.12)
    P = rng.uniform((-10, YH+.8), (13, YH+20), (12000, 2)); V.scatter("Gr2", [V.grass(9+i, .16) for i in range(5)], Z(P), (.7, 1.1), 9)
    sd = S.obj("Seed", seed_mesh(), (0, 0, 0), 0, 1.7); cam = S.camera((0, 0, .6), (0, 5, 1.2), 27, 3.2, 3)
    for f in range(1, n+1+X, 2):
        t = (f-1)/24; u = (f-1)/(n-1); y = .2+17.6*(u-.55*(u**3)/3*1.0-.0*u)/(1-.55/3); cx = .72*float(path(y))+.18*(1-u)
        ahead = y+7; c = Vector((cx, y, .62+.30*an.ss(.15, .95, u))); tg = Vector((float(path(ahead))*.85+.1*(1-u), ahead, 1.28+.02*math.sin(t)))
        ya = y+1.15+1.5*an.ss(.45, 1, u); p = Vector((cx+.12+.16*math.sin(t*1.15)+.5*(float(path(ya))-float(path(y))), ya, c.z+.20+.09*math.sin(t*1.7+.6)+.10*u))
        sd.location = p; sd.rotation_euler = (.35*math.sin(t*1.9), .30*math.sin(t*1.4+1), t*.7); sd.keyframe_insert("location", frame=f); sd.keyframe_insert("rotation_euler", frame=f); S.keycam(cam, f, c, tg, focus=(p-c).length+.9*an.ss(.5, 1, u)*6)
    # the narration opens on his name, so he is there from the first frame, walking to the one gap in the hedge
    A = ch.build(cast.ARTHUR_OLD); PA = an.Pose(A["rig"]); W = an.Walk(PA, step=.46, T=.66); A["rig"].matrix_world = wm(float(path(16.6)), 16.6, 184)
    for f in range(1, n+1+X): t = (f-1)/24; W.pose(t+.3, look=(9*math.sin(t*.55), -6*an.ss(3.5, 5.5, t))); PA.key(f)
    sk = S.sky("morning"); S.aim_sun(sk, 14, 40); sk['bg'].inputs[1].default_value = 1.6; sk['sun'].data.energy = 9; S.haze(85, (.95, .90, .58), .85, start=7); return dict(exposure=.9)

# ---------------------------------------------------------------- 01a old England: the village Arthur walks out of
def s01a(n):
    """lane runs away along +Y; church at the end, a parked tractor, the old estate car coming by on its own side of the road"""
    rng = np.random.default_rng(101); S.terrain(); bend = lambda y: .0042*np.maximum(0, np.asarray(y, float)-6)**2
    m, nt, b = M.new("lane"); g = M.N(nt, 'ShaderNodeNewGeometry'); n1 = M.noise(nt, 90, 3, g.outputs[0]); n2 = M.noise(nt, .8, 4, g.outputs[0]); nt.links.new(M.mix(nt, M.mix(nt, (.20, .185, .155), (.31, .285, .24), n1.outputs[0]), (.34, .29, .20), M.ramp(nt, n2.outputs[0], [(.45, (0,)*3), (.7, (.7,)*3)])), b.inputs['Base Color']); nt.links.new(M.bump(nt, n1.outputs[0], .4, .004), b.inputs['Normal']); b.inputs['Roughness'].default_value = .85
    ys = np.linspace(-26, 74, 80); PR.mesh("Lane", [(float(bend(y))+x, y, .015+.03*(1-abs(k-1))) for y in ys for k, x in enumerate((-2.3, 0, 2.3))], [(3*i+j, 3*i+1+j, 3*i+4+j, 3*i+3+j) for i in range(79) for j in range(2)], S.tex("cobble", "rustic_stone_wall_02", .55, (1.35, 1.22, 1.02), rough=.75, var=.25, bumpd=.03, moss=.25))
    for i, (x, y, r, w, gb, dc) in enumerate(((-7.6, 5.5, math.pi/2, 10, 1, "#5f8a7a"), (-7.4, 17.5, math.pi/2+.04, 9, 2, "#7a4a3a"), (-6.6, 30, math.pi/2-.05, 10, 1, "#4f6f8f"), (8.6, 14, -math.pi/2-.05, 9.5, 2, "#8a7a3f"), (11.0, 26, -math.pi/2-.12, 9, 1, "#5f8a7a"), (15.5, 38.5, -math.pi/2-.3, 10, 1, "#7a4a3a"))): S.cottage((x, y, 0), r, w=w, gables=gb, seed=60+i, door=dc)
    PR.church((-1.5, 56, 0), .10); PR.kiosk((3.45, 4.2, 0), -math.pi/2+.5); PR.lamppost((-2.95, 5.2, 0)); PR.lamppost((4.6, 21, 0))
    tr = PR.tractor(); tr.location = (-3.45, -.6, 0); tr.rotation_euler[2] = math.radians(-66)
    for j, (x, y, r) in enumerate(((-3.3, -3.6, .2), (-3.95, -3.3, -.3))): PR.crate((x, y, 0), r, seed=j)
    S.drywall((2.95, -16, 0), (2.95, 2.6, 0), .9, 21); S.drywall((-4.6, -16, 0), (-4.6, -.4, 0), .9, 22); car = PR.estate(); car.rotation_euler[2] = -math.pi/2
    A = ch.build(cast.ARTHUR_OLD); P = an.Pose(A["rig"]); W = an.Walk(P, step=.46, T=.66); A["rig"].matrix_world = wm(-.45, -8.2, 180)
    for f in range(1, n+1+X):
        t = (f-1)/24; cy = 21-6.2*t; car.location = (float(bend(cy))+1.22, cy, .03); car.rotation_euler[2] = -math.pi/2-math.atan(.0084*max(0, cy-6)); car.keyframe_insert("location", frame=f); car.keyframe_insert("rotation_euler", frame=f)
        for w in car["wheels"]: o = bpy.data.objects[w]; o.rotation_euler[1] = -(cy/.31); o.keyframe_insert("rotation_euler", frame=f)
        W.pose(t+.3, look=(-14*an.ss(.7, 1.5, t), -3)); PA = P
        hi = an.ss(.8, 1.4, t)*(1-an.ss(2.4, 2.9, t)); rest = P.head("wrist.R"); an.hand(P, "R", rest.lerp(rest+Vector((-.16, -.22, .52)), hi), (-1, .4, -.6), Vector((-.1, -.4, -.9)).lerp(Vector((-.2, -.1, 1)), hi), 20-12*hi, thumb=14); P.key(f)      # a small wave to the driver
    def verge(x0, x1, y0, y1, k): Q = rng.uniform((x0, y0), (x1, y1), (k, 2)); return Q
    Q = np.vstack([verge(-4.4, -2.3, -16, 2, 9000), verge(2.3, 5.0, -16, 11, 12000), verge(-12, -4.8, -16, -.5, 9000), verge(-3.0, -2.3, 2, 34, 4000)]); V.scatter("Verge", [V.grass(i, .16) for i in range(6)], Z(Q), (.55, 1.15), 3)
    Q = np.vstack([verge(-4.35, -2.5, -15, 2, 260), verge(2.45, 2.8, -15, 3, 140), verge(-3.0, -2.4, 3, 30, 260)]); V.scatter("VDaisy", [V.daisy(i, H=.16) for i in range(4)], Z(Q), (.8, 1.3), 5); Q = np.vstack([verge(-3.0, -2.45, 2.6, 32, 420), verge(2.45, 2.85, -12, 2, 160)]); V.scatter("VDaff", [V.daffodil(i, i < 3) for i in range(6)], Z(Q), (.8, 1.1), 6, amp=.06)
    T = np.array([(-13, -5), (-15, 24), (17, 4), (21, 20), (-13, 46), (12, 54), (24, 50), (-20, 58), (9, 70), (-9, 74)], float); old, V.STATIC = V.STATIC, True; V.scatter("Trees", [V.tree("oak", 10+i, 14000) for i in range(3)], Z(T), (.8, 1.05), 7, amp=0, tilt=.03); V.STATIC = old; S.country(); S.tower((60, S.HILL[1]-14, float(S.height(60, S.HILL[1]-14))-1), 2.0)
    cam = S.camera((0, -14, 1.5), (0, 0, 2), 33, 5.6, 6)
    for f in range(1, n+1+X): t = (f-1)/24; u = (f-1)/(n-1); c = Vector((.35-.25*u, -13.9+2.0*u, 1.32-.08*u)); tg = Vector((-.35, 6, 2.6)); S.keycam(cam, f, c, tg, focus=5.6)
    sk = S.sky("morning"); S.aim_sun(sk, 238, 30); S.haze(700, (.86, .84, .76), .75, start=14); return {}

def s01b(n):      # the wood: second half of the original seven-second shot, without the seed (it would hang on Arthur's back)
    kw = s01(168); bpy.data.objects["Seed"].hide_render = True; return dict(off=84, **kw)

# ---------------------------------------------------------------- 01w old England: waterfall, bridge, mill, viaduct, steam train
def s01w(n):
    from lib import heritage as HR
    from mathutils import noise as mn
    rng = np.random.default_rng(51); S.terrain(); N = n+X; ss, ease = an.ss, an.ease; xs = lambda y: -2.6*np.sin(np.asarray(y, float)*.055)*np.clip((np.asarray(y, float)-2)/20, 0, 1)*np.clip((60-np.asarray(y, float))/30, 0, 1)*0-7*np.clip((np.asarray(y, float)-25)/18, 0, 1)**1.5; s_ = lambda a, b, v: (lambda q: q*q*(3-2*q))(np.clip((v-a)/(b-a), 0, 1))
    def hv(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); d = np.abs(x-xs(y)); h = .05+2.45*s_(3.6, 8.6, d)+1.2*s_(9, 40, d)+.18*np.sin(x*.7+y*.4)*s_(4, 7, d); pl = s_(46.5, 47.8, y)*(1-s_(-3.4, 7, x)); return h*(1-pl)+15.1*pl+3.0*s_(20, 70, x)*s_(30, 80, y)
    gx, gy = np.concatenate([np.arange(-90, -30, 3), np.arange(-30, 30, .55), np.arange(30, 120, 3)]), np.concatenate([np.arange(-30, 70, .55), np.arange(70, 170, 3)]); GX, GY = np.meshgrid(gx, gy); g = HR.grid("Valley", np.stack([GX, GY, hv(GX, GY)], 2), bpy.data.materials["ground"])
    HR.cliff(-46, 7.5, 45.6, 15.2, at=-7, seed=2, slope=True); HR.waterfall(-7, 45.0, 15.25, .3, 4.2, N); H1 = lambda P, dz=0: np.column_stack([P, hv(P[:,0], P[:,1])+dz])
    # river: moving ripples, white where the fall lands
    m, nt, b = M.new("river"); ge = M.N(nt, 'ShaderNodeNewGeometry'); mp = M.N(nt, 'ShaderNodeMapping'); nt.links.new(ge.outputs[0], mp.inputs[0]); mp.inputs['Scale'].default_value = (1.7, .55, 1)
    for f in (1, N): mp.inputs['Location'].default_value[1] = 1.5*(f-1)/24; mp.inputs['Location'].keyframe_insert("default_value", frame=f)
    for l in nt.animation_data.action.layers: [setattr(q, "interpolation", 'LINEAR') for st in l.strips for cb in st.channelbags for fc in cb.fcurves for q in fc.keyframe_points]
    n1 = M.noise(nt, 1.3, 5, mp.outputs[0]); sp = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs[0], sp.inputs[0]); mr = M.N(nt, 'ShaderNodeMapRange'); nt.links.new(sp.outputs[1], mr.inputs[0]); mr.inputs[1].default_value = 22; mr.inputs[2].default_value = 43; mr.inputs[3].default_value = -.10; mr.inputs[4].default_value = .30; ad = M.N(nt, 'ShaderNodeMath', operation='ADD'); nt.links.new(n1.outputs[0], ad.inputs[0]); nt.links.new(mr.outputs[0], ad.inputs[1])
    fo = M.ramp(nt, ad.outputs[0], [(.56, (0,)*3), (.70, (1,)*3)]); nt.links.new(M.mix(nt, (.035, .085, .075), (.86, .92, .93), fo), b.inputs['Base Color']); nt.links.new(M.mix(nt, (.06,)*3, (.7,)*3, fo), b.inputs['Roughness']); nt.links.new(M.bump(nt, n1.outputs[0], .55, .05), b.inputs['Normal'])
    yy = np.linspace(-30, 46, 60); HR.grid("River", np.array([[(float(xs(y))+o, y, .36) for o in (-7, -3, 0, 3, 7)] for y in yy]), m)
    HR.puffs("Spray", 9, N, lambda i, t: (Vector((-7+2.6*math.sin(i*2.4)+.3*math.sin(t+i), 42.6-.5*(i % 3), .9+.55*(i % 4)+.25*math.sin(t*1.3+i))), 1.25+.35*math.sin(i*1.7)+.18*math.sin(t*1.6+i*2)), HR.puffmat("spray", (.95, .98, 1), .62, 1.6))
    # stones in and beside the water
    me = []; rk = S.tex("riverstone", "rustic_stone_wall_02", .9, (1.0, .95, .85), var=.3, bumpd=.03, moss=.6)
    for k in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=.5); o = bpy.context.object; q = o.data; bpy.data.objects.remove(o); q.materials.append(rk); q.polygons.foreach_set("use_smooth", np.ones(len(q.polygons), bool)); me.append(q)
        for v in q.vertices: v.co = Vector((v.co.x*1.25, v.co.y, v.co.z*.72))*(1+.45*mn.noise(v.co*2.2+Vector((k*5, 0, 0))))
    y = rng.uniform(-8, 44, 420); P = np.stack([xs(y)+rng.choice([-1, 1], 420)*rng.uniform(2.9, 5.6, 420), y], 1); P = P[np.abs(P[:,1]-20) > 3.4]; V.scatter("Stones", me, np.column_stack([P, np.full(len(P), .28)]), (.3, 1.15), 3, amp=0, tilt=.3)
    # bridge and the car on it
    BY = 20.; deck = HR.bridge(BY); car = PR.estate(); m2 = S.tex("cobble", "rustic_stone_wall_02", .55, (1.35, 1.22, 1.02), rough=.75, var=.25, bumpd=.03, moss=.25); dz = lambda x: deck(x) if abs(x) < 9 else float(hv(x, BY)); sm = lambda x: sum(dz(x+q) for q in (-1.2, -.6, 0, .6, 1.2))/5+.05
    rx = np.concatenate([np.arange(-60, 60, 1.)]); HR.grid("BridgeLane", np.array([[(x, BY+o, max(sm(x), float(hv(x, BY+o))+.03 if abs(x) > 9.5 else 0)) for o in (-1.9, 0, 1.9)] for x in rx]), m2)
    for f in range(1, N+1):
        x = -10.5+4.8*(f-1)/24; car.location = (x, BY-.3, sm(x)); car.rotation_euler = (0, -math.atan((sm(x+1)-sm(x-1))/2), 0); car.keyframe_insert("location", frame=f); car.keyframe_insert("rotation_euler", frame=f)
        for w in car["wheels"]: o = bpy.data.objects[w]; o.rotation_euler[1] = x/.31; o.keyframe_insert("rotation_euler", frame=f)
    # the works of older hands
    HR.windmill((-17.5, 53, 15.1), .35, N, .95); HR.viaduct(-2, 10, 118, 28.); T_ = HR.train(); vx = lambda t: 38-7.5*t
    for f in (1, N): T_.location = (vx((f-1)/24), 118, 28.1); T_.keyframe_insert("location", frame=f)
    for l in T_.animation_data.action.layers: [setattr(q, "interpolation", 'LINEAR') for st in l.strips for cb in st.channelbags for fc in cb.fcurves for q in fc.keyframe_points]
    def smoke(i, t): age = (i*.27+t) % 4.6; b0 = vx(t-age)-4.4; return Vector((b0+.9*age, 118+.25*age, 32.4+2.6*age**.75+.3*math.sin(i*2))), .45+.95*age**.8 if age < 4.1 else max(.01, (4.6-age)*6.6)
    HR.puffs("Smoke", 17, N, smoke, HR.puffmat("steam", (.96, .96, .97), .80, 1.3))
    S.cottage((-14.5, 33, float(hv(-14.5, 33))-.1), .30, w=9, gables=1, seed=61, door="#5f8a7a"); S.cottage((19, 47, float(hv(19, 47))-.1), -.35, w=9, gables=2, seed=62, door="#7a4a3a"); S.cottage((27, 74, float(hv(27, 74))-.1), -.2, w=9, gables=1, seed=63, door="#4f6f8f"); PR.lamppost((9.8, 23.4, float(hv(9.8, 23.4)))); pass
    # green
    P = rng.uniform((-16, -7), (16, 19), (90000, 2)); d_ = np.abs(P[:,0]-xs(P[:,1])); P = P[(d_ > 4.4) & (np.abs(P[:,1]-BY) > 2.6)]; V.scatter("G", [V.grass(i, .20) for i in range(6)], H1(P), (.6, 1.25), 3); P = rng.uniform((-24, 19), (24, 45), (60000, 2)); d_ = np.abs(P[:,0]-xs(P[:,1])); P = P[(d_ > 4.8) & (np.abs(P[:,1]-BY) > 2.4)]; V.scatter("G2", [V.grass(i, .26, 16) for i in range(5)], H1(P), (.8, 1.5), 4)
    P = rng.uniform((-9, -6), (9, 12), (5200, 2)); d_ = np.abs(P[:,0]-xs(P[:,1])); P = P[(d_ > 4.8) & (d_ < 8.5)]; V.scatter("Daff", [V.daffodil(i, i < 5) for i in range(9)], H1(P), (.9, 1.25), 8, amp=.12); P = rng.uniform((-16, -6), (16, 44), (1500, 2)); d_ = np.abs(P[:,0]-xs(P[:,1])); P = P[(d_ > 4.6) & (np.abs(P[:,1]-BY) > 2.6)]; V.scatter("Dais", [V.daisy(i, H=.2) for i in range(4)]+[V.bluebell(i) for i in range(4)], H1(P), (.9, 1.4), 9)
    with bpy.data.libraries.load(os.path.abspath("assets/models/fern_02/fern_02.blend")) as (a, bb): bb.objects = a.objects
    fm = [o.data for o in bb.objects if o and o.type == 'MESH']; P = rng.uniform((-9, -5), (9, 44), (260, 2)); d_ = np.abs(P[:,0]-xs(P[:,1])); P = P[(d_ > 4.2) & (d_ < 7) & (np.abs(P[:,1]-BY) > 3)]; V.scatter("Ferns", fm, H1(P), (1., 1.8), 5)
    S.obj("Willow", V.tree("willow", 4), (10.4, 15, float(hv(10.4, 15))-.1), .4, .95); T = np.array([(-21, 38), (-24, 27), (-22, 43), (24, 34), (11, 60), (33, 60), (6.5, 47.5), (3.2, 49.5)], float); old, V.STATIC = V.STATIC, True; V.scatter("Trees", [V.tree("oak", 10+i, 14000) for i in range(3)], H1(T, -.1), (.8, 1.1), 7, amp=0, tilt=.03)
    q = np.stack([rng.uniform(-60, 3, 60), rng.uniform(51, 76, 60)], 1); q = q[(np.abs(q[:,0]+7) > 3.4) & (np.hypot(q[:,0]+17.5, q[:,1]-53) > 6.5)]; V.scatter("TopTrees", [V.tree("oak", 20+i, 5000, lsize=1.8) for i in range(4)], H1(q, -.1), (.7, 1.05), 8, amp=0, tilt=.03); q = np.stack([rng.uniform(-10, 110, 90), rng.uniform(70, 150, 90)], 1); q = q[(np.abs(q[:,1]-118) > 9) & (np.hypot(q[:,0]-30, q[:,1]-90) > 14) & ((q[:,1] > 118) | (q[:,0] > 46))]; V.scatter("FarTrees", [V.tree("oak", 50+i, 1500, lsize=3.4) for i in range(4)], H1(q, -.3), (.8, 1.2), 9, amp=0, tilt=.03); V.STATIC = old; S.country()
    cam = S.camera((0, -7, 2), (0, 20, 5), 30, 8, 20)
    for f in range(1, N+1): u = ss(-1.0, 4.6, (f-1)/24); c = Vector((1.5-1.1*u, -8.5+5.2*u, 2.0+2.6*u)); S.keycam(cam, f, c, (-1.6+2.6*u, 30, 6.0+1.0*u), focus=24)
    sk = S.sky("morning"); S.aim_sun(sk, 232, 34); sk['sun'].data.energy = 5; sk['bg'].inputs[1].default_value = 1.35; S.haze(620, (.84, .86, .86), .80, start=20); return dict(exposure=.15)

# ---------------------------------------------------------------- 01r the opening, one unbroken move: old car on the lane, through the planted oaks, out into the empty place
def s01r(n):
    from scipy.interpolate import PchipInterpolator as PI
    rng = np.random.default_rng(41); S.terrain(); ss, ease = an.ss, an.ease; EDGE = 31.0; th = math.radians(-28); d = np.array([math.cos(th), math.sin(th)]); nr = np.array([-d[1], d[0]]); C0 = np.array([0, -12.5]); R = lambda s, o: C0+np.outer(np.atleast_1d(s), d)+np.outer(np.atleast_1d(o), nr); off = lambda P: (P-C0)@nr; along = lambda P: (P-C0)@d
    # the lane, its walls with one gap, and what stands beside it
    m, nt, b = M.new("lane"); g = M.N(nt, 'ShaderNodeNewGeometry'); n1 = M.noise(nt, 90, 3, g.outputs[0]); n2 = M.noise(nt, .8, 4, g.outputs[0]); nt.links.new(M.mix(nt, M.mix(nt, (.15, .145, .14), (.23, .22, .20), n1.outputs[0]), (.30, .26, .19), M.ramp(nt, n2.outputs[0], [(.45, (0,)*3), (.7, (.7,)*3)])), b.inputs['Base Color']); nt.links.new(M.bump(nt, n1.outputs[0], .4, .004), b.inputs['Normal']); b.inputs['Roughness'].default_value = .85
    sv = np.linspace(-70, 60, 70); PR.mesh("Lane", [(*R(s, o)[0], .02+.03*(1-abs(k-1))) for s in sv for k, o in enumerate((-2.7, 0, 2.7))], [(3*i+j, 3*i+3+j, 3*i+4+j, 3*i+1+j) for i in range(69) for j in range(2)], m)
    for a, b_, sd in ((-46, -4.9, 4), (.7, 26, 5)): S.drywall((*R(a, 4.1)[0], 0), (*R(b_, 4.1)[0], 0), .95, sd)
    PR.fingerpost((*R(-5.6, 3.35)[0], 0)); PR.kiosk((*R(-9.6, 3.35)[0], 0), th); tr = PR.tractor(); tr.location = (*R(6.8, 5.9)[0], 0); tr.rotation_euler[2] = th+.35
    car = PR.estate(); car.rotation_euler[2] = th
    for f in range(1, n+1+X):
        s = 9.0*((f-1)/24-2.35); car.location = (*R(s, 1.3)[0], .035); car.keyframe_insert("location", frame=f)
        for w in car["wheels"]: o = bpy.data.objects[w]; o.rotation_euler[1] = s/.31; o.keyframe_insert("rotation_euler", frame=f)
    # the wood, planted in rows; the place left empty beyond it
    m, nt, b = M.new("forestfloor"); g = M.N(nt, 'ShaderNodeNewGeometry'); nt.links.new(M.mix(nt, M.image(nt, "forest_leaves_02_col.jpg", M.scaled(nt, g.outputs[0], .4)), M.srgb("#4d6a2a"), .45), b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    fl = np.array([(-60, 26), (60, -26), (60, EDGE), (-60, EDGE)], float); fl[:2] = R([-52, 52], 8.4); PR.mesh("Floor", [(x, y, .012) for x, y in fl], [(0, 1, 2, 3)], m, smooth=False)
    gx = np.concatenate([-2.5-4.3*np.arange(16), 2.5+4.3*np.arange(16)]); Xg, Yg = np.meshgrid(gx, np.arange(-34, 128, 4.7)); T = np.stack([Xg.ravel(), Yg.ravel()], 1)+rng.normal(size=(Xg.size, 2))*np.array([.22, .45]); clear = np.hypot(T[:,0]/27, (T[:,1]-EDGE-32)/31.5) < 1; lane = (T[:,1] > EDGE-3) & (np.abs(T[:,0]) < 6) & (T[:,1] < EDGE+30)
    T = T[(off(T) > 8.6) & ~clear & ~lane]; vis = np.abs(np.degrees(np.arctan2(T[:,0]+2, T[:,1]+32))) < 62; T = T[vis]; near = (T[:,1] < EDGE+6) & (np.abs(T[:,0]) < 13)
    V.scatter("Oaks", [V.tree("woodoak", 30+i, 8000) for i in range(6)], Z(T[near]), (1.0, 1.3), 1, amp=.004, tilt=.03); old, V.STATIC = V.STATIC, True; V.scatter("OaksB", [V.tree("woodoak", 40+i, 5000) for i in range(4)], Z(T[~near]), (1.0, 1.3), 11, amp=0, tilt=.03); V.STATIC = old
    P = rng.uniform((-15, -14), (15, EDGE+1), (62000, 2)); P = P[(np.abs(P[:,0]) > .55+.45*rng.random(len(P))) & (off(P) > 7.6)]; V.scatter("Bells", [V.bluebell(i) for i in range(8)], Z(P), (.9, 1.35), 2)
    P = rng.uniform((-10, -14), (10, EDGE+1), (26000, 2)); P = P[off(P) > 6.5]; V.scatter("Gr", [V.grass(i, .12) for i in range(5)], Z(P), (.6, 1.1), 3)
    with bpy.data.libraries.load(os.path.abspath("assets/models/fern_02/fern_02.blend")) as (a, bb): bb.objects = a.objects
    fm = [o.data for o in bb.objects if o and o.type == 'MESH']; P = rng.uniform((-10, -10), (10, EDGE-1), (240, 2)); P = P[(np.abs(P[:,0]) > 1.7) & (off(P) > 8)]; V.scatter("Ferns", fm, Z(P), (.9, 1.5), 5)
    P = rng.uniform((-16, -30), (12, 0), (60000, 2)); o_ = off(P); P = P[(o_ < -2.75) | ((o_ > 2.75) & (o_ < 7.6) & (np.abs(o_-4.1) > .26))]; V.scatter("Verge", [V.grass(i, .19) for i in range(6)], Z(P), (.6, 1.3), 13)
    P = rng.uniform((-13, -29), (10, -2), (2600, 2)); o_ = off(P); P = P[(o_ < -2.9) | ((o_ > 2.9) & (o_ < 3.8))]; V.scatter("VDaisy", [V.daisy(i, H=.20) for i in range(4)]+[V.daisy(i, ("#d8402c", "#f0603c"), .24, "poppy") for i in range(2)]+[V.daisy(i, ("#f2cf3a", "#ffe97a"), .2, "buttercup") for i in range(2)], Z(P), (.8, 1.35), 14)
    P = np.vstack([rng.uniform((-16, EDGE), (16, EDGE+34), (52000, 2)), rng.uniform((-5, EDGE+4), (5, EDGE+18), (12000, 2))]); V.scatter("Glade", [V.grass(9+i, .17) for i in range(6)], Z(P), (.6, 1.25), 9); P = rng.uniform((-14, EDGE+1), (14, EDGE+34), (1500, 2)); V.scatter("GDaisy", [V.daisy(20+i, H=.18) for i in range(4)]+[V.daisy(20+i, ("#f2cf3a", "#ffe97a"), .2, "buttercup") for i in range(2)], Z(P), (.8, 1.25), 15)
    A = ch.build(cast.ARTHUR_OLD); PA = an.Pose(A["rig"]); A["rig"].matrix_world = wm(-.75, EDGE+20.5, 168)
    for f in range(1, n+1+X): t = (f-1)/24; an.stand(PA, lean=4, breath=math.sin(t*1.4), sway=.012*math.sin(t*.6)); [an.rest_arm(PA, sd, fwd=.02, out=.06, bend=.25) for sd in "LR"]; an.head_look(PA, yaw=-24*ease((t-7.6)/1.8)+8, pitch=2, eyes=(-4, 0)); PA.key(f)
    # camera: speed is a smooth curve, so nothing starts, stops or corners suddenly
    vt = PI([0, 2.0, 3.7, 6.0, 7.9, 10.45], [3.4, 5.2, 12.0, 12.2, 3.4, .9]); fine = np.linspace(0, 10.5, 4201); yy = -28+np.concatenate([[0], np.cumsum((vt(fine[1:])+vt(fine[:-1]))/2*np.diff(fine))]); cx = PI([0, 1.6, 3.3, 5, 6.8, 10.5], [-3.6, -2.2, -.12, .10, -.05, .25]); cz = PI([0, 1.8, 3.4, 5.5, 7.4, 10.5], [3.7, 2.7, 1.5, 1.45, 1.75, 2.15]); yaw = PI([0, 1.5, 3.1, 5, 10.5], [-19, -8, 1.2, 0, -1]); pit = PI([0, 2, 3.8, 6, 8, 10.5], [-3.5, -2.5, 2.0, 2.2, 1.5, .8])
    cam = S.camera((0, -28, 3), (0, 0, 2), 27, 5.6, 9); print("cam y", [(round(q, 1), round(float(np.interp(q, fine, yy)), 1)) for q in (0, 2, 3, 3.7, 4.4, 6, 7, 8, 10.4)], flush=True)
    for f in range(1, n+1+X):
        t = (f-1)/24; c = Vector((float(cx(t)), float(np.interp(t, fine, yy)), float(cz(t)))); a, e = math.radians(float(yaw(t))), math.radians(float(pit(t))); tg = c+Vector((math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e)))*10; S.keycam(cam, f, c, tg, focus=13-4*ss(3, 4, t)+ss(6.3, 8, t)*1.0)
    S.country(); S.tower((14, S.HILL[1]-14, float(S.height(14, S.HILL[1]-14))-1), 2.0); sk = S.sky("morning"); S.aim_sun(sk, 62, 40); sk['bg'].inputs[1].default_value = 1.35; sk['sun'].data.energy = 6.2
    for f in range(1, n+1+X, 3): u = ss(3.0, 4.6, (f-1)/24)*(1-ss(6.2, 7.5, (f-1)/24)); sk['bg'].inputs[1].default_value = 1.35+8.0*u; sk['bg'].inputs[1].keyframe_insert("default_value", frame=f); sk['sun'].data.energy = 6.2+22*u; sk['sun'].data.keyframe_insert("energy", frame=f)       # the eye opens as it goes in under the leaves
    S.haze(330, (.93, .92, .74), .80, start=10); r = bpy.context.scene.render; r.use_motion_blur = True; r.motion_blur_shutter = .22
    keep = {car.name, *(o.name for o in car.children_recursive)}
    for o in bpy.data.objects:
        if o.name not in keep and o.type == 'MESH': o.cycles.use_motion_blur = False
    return dict(exposure=.35)

# ---------------------------------------------------------------- 04g the churchyard: daffodils for Emily
def gravemat():
    m, nt, b = M.new("gravestone")
    if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); a = M.noise(nt, 3.2, 6, tc.outputs['Object']); c = M.noise(nt, 60, 4, tc.outputs['Object']); g = M.noise(nt, 7, 5, tc.outputs['Object']); k = M.mix(nt, M.srgb("#b9ab8c"), M.srgb("#d8ccb0"), a.outputs[0]); k = M.mix(nt, k, M.srgb("#7d8a55"), M.ramp(nt, g.outputs[0], [(.54, (0,)*3), (.70, (.55,)*3)])); nt.links.new(k, b.inputs['Base Color']); nt.links.new(M.bump(nt, c.outputs[0], .5, .003), b.inputs['Normal']); b.inputs['Roughness'].default_value = .92
    return m
def headstone(name, w=.64, h=.98, d=.12, seed=0, kind=0):
    a = np.linspace(math.pi, 0, 15); top = [(w/2*math.cos(q), h-w*.36+w*.36*math.sin(q)) for q in a] if kind == 0 else [(-w/2, h*.86), (-w*.34, h*.86), *[(w*.34*math.cos(q), h*.86+w*.30*math.sin(q)) for q in a], (w*.34, h*.86), (w/2, h*.86)]
    pr = [(-w/2, -.1), *top, (w/2, -.1)]; k = len(pr); V_ = [(x, -d/2, z) for x, z in pr]+[(x, d/2, z) for x, z in pr]; F_ = [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, i+k, (i+1) % k+k, (i+1) % k) for i in range(k)]
    return PR.mesh(name, V_, F_, gravemat(), smooth=False, bev=.012)
def s04g(n):
    rng = np.random.default_rng(44); S.terrain(); ss, ease = an.ss, an.ease; F0 = Vector((-.12, .06, 0)); face_ = Vector((-.8, .6, 0)); W = wm(.46, -.25, -122); I = W.inverted(); D = I.to_3x3()
    rot = -.30; Rs = Matrix.Translation((-.02, .47, 0))@Matrix.Rotation(rot, 4, 'Z'); st = headstone("EmilyStone"); st.matrix_world = Rs@Matrix.Rotation(-.02, 4, 'X')
    ink = M.simple("cutletters", (.055, .048, .040), .9); fp = next((p for p in ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") if os.path.exists(p)), None); fo = bpy.data.fonts.load(fp) if fp else None
    for tx, z, sz in (("EMILY", .665, .125), ("1945 \u2013 1995", .545, .062), ("beloved wife", .435, .054), ("of Henry", .370, .054)):
        c = bpy.data.curves.new("Txt", 'FONT'); c.body = tx; c.size = sz; c.align_x = 'CENTER'; c.extrude = .0012; c.materials.append(ink)
        if fo: c.font = fo
        o = S.link(bpy.data.objects.new("Txt", c)); o.matrix_world = st.matrix_world@Matrix.Translation((0, -.0605, z))@Matrix.Rotation(math.pi/2, 4, 'X')
    # the bunch he carries: garden daffodils tied with her green ribbon
    B = S.link(bpy.data.objects.new("Bunch", None)); dm = [V.daffodil(i, True) for i in range(6)]
    zt = max(v.co.z for v in dm[0].vertices); k_ = .34/zt
    for i in range(13): a = i*2.4; r_ = .030*math.sqrt(i); o = S.obj("BD", dm[i % 6], (.35*r_*math.cos(a), .35*r_*math.sin(a), -.13), 0, k_*rng.uniform(.92, 1.06)); o.rotation_euler = (-1.5*r_*math.sin(a)*2.2, 1.5*r_*math.cos(a)*2.2, a); o.parent = B
    V_, F_ = [], []; PR.lathe(V_, F_, [(.021, -.018), (.023, 0), (.021, .018)], 16); rb = PR.mesh("Tie", V_, F_, M.simple("ribbongreen", M.srgb("#5f8a6a"), .5)); rb.parent = B
    A = ch.build(cast.ARTHUR); P = an.Pose(A["rig"]); A["rig"].matrix_world = W; [setattr(o, "hide_render", True) for o in A["parts"] if o.name.endswith("_gilet")]; qa = (Matrix.Rotation(rot, 3, 'Z')@Matrix.Rotation(math.radians(38), 3, 'X')@Matrix.Rotation(math.radians(-14), 3, 'Y')).to_quaternion(); qb = (Matrix.Rotation(rot-.15, 3, 'Z')@Matrix.Rotation(math.radians(-32), 3, 'X')).to_quaternion(); top = Rs@Vector((.20, -.03, .955)); lay = Vector((-.02, .15, .155))
    for f in range(1, n+1+X):
        t = (f-1)/24; dn = ease((t-.35)/1.6); bk = ease((t-2.25)/1.5); to = ease((t-2.5)/1.35); br = math.sin(t*1.25)
        an.kneel(P, lean=24+26*dn-20*bk, front="R", hip=.47, breath=br, turn=0)
        hold = Vector((-.08, -.12, .62)).lerp(lay, dn); q = qa.slerp(qb, dn); BM = Matrix.Translation(hold)@q.to_matrix().to_4x4(); keyob(B, f, BM)
        rest = Vector((.02, -.36, .50)); at = hold.lerp(rest, bk)+Vector((0, 0, .05*math.sin(math.pi*bk))); an.grab(P, "L", I@at, I@(at+Vector((.10, -.10, .07))), pole=(.8, .4, -.4), point=D@Vector((-.62, .60, -.42)), curl=42-22*bk, thumb=26-10*bk, twist=-10)
        r0 = W@Vector((-.17, -.30, .60)); an.hand(P, "R", I@(r0.lerp(top+Vector((.06, -.09, .045)), to)+Vector((.03, -.05, .10))*math.sin(math.pi*to)), (-.8, .5, -.3), (D@Vector((-.45, .75, -.35))).lerp(D@Vector((-.62, .75, -.16)), to), 24-12*to, thumb=12)
        an.head_look(P, yaw=4-8*to, pitch=10+8*dn-2*bk+7*ss(3.6, 4.8, t), roll=-3*bk, eyes=(0, 9)); P.key(f)
    expr(A, n, eyebrows_left_inner_up=[(1, .5), (60, .8), (n, 1.)], eyebrows_right_inner_up=[(1, .5), (60, .8), (n, 1.)], eye_left_slit=[(1, .2), (n, .35)], eye_right_slit=[(1, .2), (n, .35)]); kb = A["body"].data.shape_keys.key_blocks; an.blink(kb, 40, .12); an.blink(kb, 92, .12)
    # the yard around her: older stones, the church, yews, a wall
    for i, (x, y, r_, kd, sc) in enumerate(((2.3, 1.3, -.1, 1, 1), (3.9, .8, .08, 0, .9), (2.0, 4.0, .05, 0, 1.05), (4.2, 4.4, -.12, 1, 1.1), (6.3, 3.4, .1, 0, .9), (.1, 5.6, .06, 1, .95), (6.6, 7.0, -.06, 0, 1.1), (2.9, 7.6, .1, 0, 1.), (-2.4, 6.4, -.05, 0, .95), (-.6, 9.4, .08, 1, 1.05), (5.0, 10.4, -.04, 0, 1.))): o = headstone(f"Old{i}", .58+.05*(i % 3), .82+.10*(i % 4), .11, i, kd); o.location = (x, y, 0); o.rotation_euler = (rng.normal()*.05, rng.normal()*.05, r_); o.scale = (sc,)*3
    PR.church((13.5, 27, 0), -.55); S.drywall((-9, 15.5, 0), (24, 14, 0), 1.0, 8)
    P2 = rng.uniform((-4.5, -4), (10, 14), (62000, 2)); gm = (np.abs(P2[:,0]-.02) < .33) & (np.abs(P2[:,1]-.47) < .09); V.scatter("G", [V.grass(i, .11) for i in range(6)], Z(P2[~gm]), (.6, 1.15), 3); P2 = rng.uniform((-4, -3), (9, 12), (420, 2)); P2 = P2[np.hypot(P2[:,0], P2[:,1]) > .7]; V.scatter("Dais", [V.daisy(i, H=.11) for i in range(4)], Z(P2), (.8, 1.2), 5)
    q = np.array([(1.5, 17.5), (-6, 19), (6.2, 19.5), (-12, 14), (24, 20)], float); old, V.STATIC = V.STATIC, True; V.scatter("YardTrees", [V.tree("oak", 10+i, 14000) for i in range(3)], Z(q), (.8, 1.1), 7, amp=0, tilt=.03); V.STATIC = old; S.country()
    if WIDE:
        wr = np.random.default_rng(64); S.drywall((24, 14, 0), (27, -4, 0), 1.0, 9); Pw = feather(wr, -4.5, 10, -4, 14, 230, 5, 14); V.scatter("Gw", [V.grass(i, .11) for i in range(6)], Z(Pw), (.6, 1.15), 65)
        for i, (x, y, r_, kd, sc) in enumerate(((8.8, 1.2, .1, 1, 1.), (10.4, 4.6, -.06, 0, 1.05), (13.5, 1.8, .05, 0, .95), (14.5, 6.4, -.1, 1, 1.05), (9.6, 9.0, .04, 0, 1.))): o = headstone(f"OldW{i}", .60, .90+.08*(i % 3), .11, 40+i, kd); o.location = (x, y, 0); o.rotation_euler = (wr.normal()*.05, wr.normal()*.05, r_); o.scale = (sc,)*3
        V.scatter("YardTreesW", [V.tree("oak", 10+i, 14000) for i in range(3)], Z(np.array([(30, 9), (34, 2), (27.5, 17), (37, 12)], float)), (.85, 1.15), 66, amp=0, tilt=.03)
    cam = S.camera((-2.3, -2.4, 1), (0, 0, .7), 60 if WIDE else 50, 2.8, 3)
    for f in range(1, n+1+X): u = ss(-1.2, 6.6, (f-1)/24); c = Vector((-2.62+.42*u, -2.55+.35*u, 1.12-.10*u)); S.keycam(cam, f, c, (.10+.02*u, .02, .74-.03*u), focus=(Vector((.0, .15, .75))-c).length)
    sk = S.sky("mist"); S.aim_sun(sk, 285, 26); sk['sun'].data.energy = 2.2; sk['sun'].data.color = (.95, .93, .90); sk['bg'].inputs[1].default_value = 1.15; S.haze(260, (.72, .78, .84), .72, start=8); return dict(exposure=.1)

# ---------------------------------------------------------------- 02 Arthur and Clara at the gate
def face(c, **kv):
    for k, x in kv.items(): c["body"].data.shape_keys.key_blocks[k.replace("_", "-")].value = x
def s02(n):
    rng = np.random.default_rng(6); S.terrain(); A = ch.build(cast.ARTHUR); C = ch.build({**cast.CLARA, "crown": 1}); crown = next(o for o in C["parts"] if o.name.endswith("_crown")); PA, PC = an.Pose(A["rig"]), an.Pose(C["rig"]); GY = .47
    hat = [o for o in C["parts"] if o.name.endswith(("_hat", "_ribbon"))]; bpy.context.view_layer.update(); T0 = hat[0].matrix_world.copy()
    for o in hat: o.parent = None; o.matrix_world = T0; o.rotation_mode = 'QUATERNION'
    bod, sash = (next(o for o in C["parts"] if o.name.endswith(q)) for q in ("_bodice", "_sash")); zz = [v.co.z for v in sash.data.vertices]; vg = sash.vertex_groups.new(name="topedge")
    for v in sash.data.vertices: vg.add([v.index], min(1, max(0, (v.co.z-min(zz))/(max(zz)-min(zz))*1.6-.35)), 'REPLACE')
    sw = sash.modifiers.new("hug", 'SHRINKWRAP'); sw.target = bod; sw.wrap_mode = 'ON_SURFACE'; sw.offset = .004; sw.vertex_group = "topedge"
    flip = Matrix.Rotation(math.pi, 4, 'Z'); WA, WC = Matrix.Translation((-.36, 0, 0))@flip, Matrix.Translation((.33, -.02, 0))@flip
    for c, W in ((A, WA), (C, WC)): c["rig"].matrix_world = W
    ease, ss = an.ease, an.ss
    for f in range(1, n+1+X):
        t = (f-1)/24; g = ss(1.7, 2.3, t)*(1-ss(4.6, 5.6, t))
        # Clara: gust, hands fly half up, then a laugh towards him
        an.stand(PC, lean=5-3*ss(2.1, 2.7, t), sway=.012*math.sin(t*.9), breath=math.sin(t*1.7), turn=15*ss(2.6, 3.6, t))
        an.hand(PC, "R", (-.20, -.45, 1.215), (-.9, .1, -.6), (.75, -.6, -.12), 26, twist=-20); up = ss(2.15, 2.6, t)*(1-ss(3.6, 4.6, t))
        an.hand(PC, "L", Vector((.10, -.45, 1.215)).lerp(Vector((.26, -.24, 1.56)), up), (.9, .2, -.5), (-.55+.4*up, -.7+.3*up, -.12+.9*up), 26-12*up, twist=-20)
        k = ss(2.7, 3.5, t); an.head_look(PC, yaw=-6*(1-k)+58*k, pitch=1+4*g*(1-k)-6*k, roll=-5*k, eyes=(-3+10*k, -3*k)); PC.key(f)
        W0 = WC@an.carried(PC, "head", T0)      # hat where it belongs on her head
        lift = ease((t-2.05)/.62)*(1-ease((t-3.15)/1.35)); fl = math.sin(t*9)*.25*ss(2.1, 2.4, t)*(1-ss(2.7, 2.95, t))
        H = Matrix.Translation(Vector((-.07, .04, .25))*lift)@W0@Matrix.Rotation(.42*lift+.25*fl, 4, 'Y')@Matrix.Rotation(-.30*lift+.3*fl, 4, 'X')
        for o in hat: o.matrix_world = H; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        crown.hide_render = lift < .06; crown.keyframe_insert("hide_render", frame=f)
        # Arthur: his near hand meets the brim in the air and sets it back
        an.stand(PA, lean=11-6*ss(2.2, 2.8, t), sway=-.02*ss(2.2, 2.8, t)*(1-ss(4.8, 5.8, t)), breath=math.sin(t*1.5+1), turn=-12*ss(2.3, 3, t))
        an.hand(PA, "L", (.16, -.45, 1.225), (.9, .1, -.6), (-.75, -.6, -.12), 26, twist=-20)
        brim = WA.inverted()@(H@Vector((.215, .02, -.012))); rest = Vector((-.13, -.45, 1.225)); r_ = ease((t-2.25)/.62)*(1-ease((t-4.75)/1.1)); w = Vector((-1, -.12, .25)).normalized()
        grip = brim-w*.140; tgt = rest.lerp(grip, r_)+Vector((0, -.10, .05))*math.sin(math.pi*r_)*(t < 3)
        an.hand(PA, "R", tgt, (-.35, .5, -.85), Vector((.75, -.6, -.12)).lerp(w, r_), 26+20*r_, thumb=26-6*r_, twist=-20+35*r_)
        k = ss(2.0, 2.6, t); an.head_look(PA, yaw=5*(1-k)-44*k, pitch=2-4*k+7*ss(3.4, 4.4, t), roll=3*k, eyes=(-9*k, -2*k)); PA.key(f)
    for c, d in ((A, .55), (C, .6)):
        kb = c["body"].data.shape_keys.key_blocks
        for e, v in (("mouth-corner-puller", 1.), ("eye-left-slit", .25), ("eye-right-slit", .25)):
            for f, x in ((1, d*v), (60, d*v), (84, v), (n, v)): an.keyval(kb, e, f, x)
    kb = C["body"].data.shape_keys.key_blocks
    for f, x in ((62, 0), (82, .55), (118, .45), (n, .2)): an.keyval(kb, "mouth-part-later", f, x)
    an.blink(kb, 30); an.blink(A["body"].data.shape_keys.key_blocks, 44); an.blink(kb, 122)
    # the hill pasture and the valley with Larkfold in it
    S.gate((0, GY, 0)); S.drywall((-9.5, GY+.05, 0), (-1.86, GY, 0), 1.05, 3); S.drywall((1.86, GY, 0), (9.5, GY+.05, 0), 1.05, 5)
    if WIDE: wr = np.random.default_rng(60); Pw = feather(wr, -7, 7, -5, 13, 182, 6.5, 26); Pw = Pw[np.abs(Pw[:,1]-GY) > .14]; V.scatter("Gw", [V.grass(i, .15) for i in range(6)], Z(Pw), (.6, 1.15), 61)
    P = rng.uniform((-7, -5), (7, 13), (46000, 2)); P = P[np.abs(P[:,1]-GY) > .14]; V.scatter("G", [V.grass(i, .15) for i in range(6)], Z(P), (.6, 1.15), 3); P = rng.uniform((-7, -4), (7, 14), (1900, 2)); P = P[(np.hypot(P[:,0], P[:,1]) > .6) & (np.abs(P[:,1]-GY) > .2)]
    V.scatter("F", [V.daisy(i, H=.15) for i in range(4)]+[V.daisy(i, ("#f2cf3a", "#ffe97a"), .17, "buttercup") for i in range(3)], Z(P), (.8, 1.2), 4)
    for i, (x, y, r, w, gb) in enumerate(((-26, 104, .3, 9, 1), (-9, 118, -.2, 8, 2), (10, 108, .15, 10, 1), (27, 124, -.35, 9, 2), (-20, 137, .1, 11, 2), (17, 143, -.1, 8, 1))): S.cottage((x, y, 0), r, w=w, gables=gb, seed=i+1)
    q = np.array([(-36, 112), (-17, 101), (1, 126), (19, 100), (35, 114), (-30, 128), (6, 140), (-3, 100), (26, 138), (-12, 146), (40, 132)], float); V.scatter("VillageTrees", [V.tree("oak", 60+i, 4000, lsize=2.2) for i in range(3)], Z(q), (.8, 1.2), 5, amp=0)
    S.obj("oak", V.tree("oak", 11), (-8.5, 15, 0), 1, 1.55); S.obj("cherry", V.tree("cherry", 5), (7.6, 12, 0), 0, 1.25); S.country(); S.tower((6, S.HILL[1]-14, float(S.height(6, S.HILL[1]-14))-1), 2.0)
    cam = S.camera((0, -5, 3), (0, 1, 1), 40, 4, 5)
    for f in range(1, n+1+X, 2): u = ease((f-1)/24/4.4); c = Vector((.95-.10*u, -6.6+3.35*u, 4.3-2.55*u)); S.keycam(cam, f, c, (.02, 3.2-2.2*u, 1.55-.02*u), focus=(Vector((0, 0, 1.6))-c).length)
    sk = S.sky("morning"); S.aim_sun(sk, 118, 34); S.haze(1000, (.74, .82, .90), .72); return {}

# ---------------------------------------------------------------- 03 two cups, every morning
def keyob(o, f, W): o.rotation_mode = 'QUATERNION'; o.matrix_world = W; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
def smile(c, n, v, keys=((1, 1), (2, 1)), slit=.25):
    kb = c["body"].data.shape_keys.key_blocks
    for e, a in (("mouth-corner-puller", 1), ("eye-left-slit", slit), ("eye-right-slit", slit)):
        for f, x in keys: an.keyval(kb, e, f, x*v*a)
def s03(n):
    rng = np.random.default_rng(8); S.terrain(); A = ch.build(cast.ARTHUR); C = ch.build({**cast.CLARA, "crown": 1}); [setattr(o, "hide_render", True) for o in C["parts"] if o.name.endswith(("_hat", "_ribbon"))]; PA, PC = an.Pose(A["rig"]), an.Pose(C["rig"]); ss, ease = an.ss, an.ease
    WA = Matrix.Translation((-.42, .02, 0))@Matrix.Rotation(math.radians(82), 4, 'Z'); WC = Matrix.Translation((.37, .04, 0))@Matrix.Rotation(math.radians(-80), 4, 'Z'); A["rig"].matrix_world = WA; C["rig"].matrix_world = WC; IA, IC = WA.inverted(), WC.inverted(); da = IA.to_3x3(); dc = IC.to_3x3()
    TB = Vector((.0, -.44, 0)); PR.round_table(TB, h=.87); m1 = PR.mug("MugHis"); m1.location = TB+Vector((-.20, -.10, .87)); m1.rotation_euler[2] = 2.4; m2 = PR.mug("MugHers", "#e9dcc6", "#c4684c")
    for f in range(1, n+1+X):
        t = (f-1)/24; p = ease(t/1.25); up = ease((t-1.45)/.9); breath = math.sin(t*1.6)
        mug = Vector((-.15, -.30, 1.05)).lerp(TB+Vector((-.07, .12, .87)), p); keyob(m2, f, Matrix.Translation(mug)@Matrix.Rotation(math.radians(200), 4, 'Z'))
        an.stand(PA, lean=3+20*p*(1-up)+4*up, hipz=-.02*p*(1-up), sway=.01, breath=breath, turn=-8*(1-up)); h = mug+Vector((-.108, -.024, .060)); hang = IA.inverted()@Vector((-.40, -.22, .98))
        an.hand(PA, "R", IA@(h.lerp(hang, up)+Vector((-.04, -.02, .06))*math.sin(math.pi*up)), (-.8, .7, -.2), da@Vector((.9, .22, -.10)).lerp(Vector((.1, 0, -1)), up), 48-24*up, thumb=30-12*up, twist=-30+20*up)
        an.rest_arm(PA, "L", fwd=.03, out=.06, bend=.2); an.head_look(PA, yaw=-14*(1-up), pitch=14*p*(1-up)+11*up, roll=3*up, eyes=(0, 6*(1-up)+3*up)); PA.key(f)
        c = ease((t-1.35)/.95); an.stand(PC, lean=-4+16*c, sway=-.008, breath=math.sin(t*1.8+1)); collar = WA@PA.head("neck01")+Vector((.105, -.045, -.045)); pat = Vector((0, 0, -.010*math.sin(max(0, t-2.5)*5.5)*ss(2.5, 2.8, t)*(1-ss(3.5, 4, t))))
        for sd, off, rx in (("L", Vector((.125, -.050, -.215)), -.05), ("R", Vector((.105, .075, -.050)), .06)):
            rest = Vector((.24, -.16 if sd == "L" else .22, .90)); an.hand(PC, sd, IC@((rest+Vector((-.02, 0, 0))*math.sin(t)).lerp(collar+off+pat, c)), ((.9 if sd == "L" else -.9), .3, -.6), dc@Vector((-.3, -rx*6, -.6)).lerp(Vector((-.85, rx, .42)), c), 30-4*c, thumb=14, twist=-15)
        an.head_look(PC, yaw=6*(1-c), pitch=10*(1-c)-9*c, roll=-5*c, eyes=(0, 5*(1-c)-3*c)); PC.key(f)
    smile(A, n, .9, ((1, .45), (36, .5), (62, 1))); smile(C, n, 1., ((1, .55), (34, .6), (58, 1))); an.blink(A["body"].data.shape_keys.key_blocks, 33); an.blink(C["body"].data.shape_keys.key_blocks, 50); an.blink(A["body"].data.shape_keys.key_blocks, 84)
    S.cottage((1.2, 7.6, 0), .06, w=9.5, gables=1, seed=1, door="#5f8a7a")
    m, nt, b = M.new("lane"); g = M.N(nt, 'ShaderNodeNewGeometry'); nt.links.new(M.mix(nt, M.image(nt, "stone_pathway_col.jpg", M.scaled(nt, g.outputs[0], .75)), (1.32, 1.28, 1.05), 1., 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95
    PR.mesh("Terrace", [(1.35*math.cos(a), -.1+1.15*math.sin(a), .012) for a in np.linspace(0, 6.283, 40, endpoint=False)], [tuple(range(40))], m, smooth=False); PR.mesh("Path", [(.9, .8, .010), (1.9, .8, .010), (2.2, 5, .010), (1.2, 5, .010)], [(0, 1, 2, 3)], m, smooth=False)
    P = rng.uniform((-7, -3), (7, 6), (30000, 2)); pr = np.hypot(P[:,0]/1.35, (P[:,1]+.1)/1.15) > 1.02; ph = ~((P[:,1] > .7) & (np.abs(P[:,0]-(1.4+.071*(P[:,1]-.8))) < .52)); V.scatter("Lawn", [V.grass(i, .085, 30) for i in range(5)], Z(P[pr & ph]), (.7, 1.2), 3, amp=.08)
    def bed(x0, y0, x1, y1, kinds, k, sc=(.55, .95)):
        for j, kd in enumerate(kinds): P = rng.uniform((x0, y0), (x1, y1), (k, 2)); V.scatter("Bed"+kd+str(x0), [V.shrub(i, kd) for i in range(3)], Z(P), sc, 7+j, amp=.03)
    bed(-5, 3.7, .7, 4.7, ("lavender", "rose", "hydrangea"), 10); bed(2.6, 3.7, 6, 4.7, ("rose", "hydrangea"), 9); bed(-3.6, 1.6, -2.0, 3.4, ("rose", "lavender"), 6); bed(2.7, 1.2, 3.8, 3.2, ("lavender", "hydrangea"), 6)
    cl = [(rng.uniform(-3.4, 1.0), 4.75, max(0, 2.5+.6*math.sin(i*.4)+rng.normal()*.3)) for i in range(130)]; V.scatter("Climb", [V.shrub(30+i, "rose", .30, 420) for i in range(4)], np.array(cl), (.7, 1.2), 3, amp=.02, tilt=.5)
    S.obj("cherry", V.tree("cherry", 5), (-4.6, 4.4, 0), 0, 1.05); S.obj("maple", V.tree("maple", 3), (5.6, 6.4, 0), 1, 1.1); S.country()
    if WIDE:
        S.drywall((6.2, 9.4, 0), (30, 6.5, 0), 1.0, 12); S.drywall((-14, 9.0, 0), (-4.0, 9.6, 0), 1.0, 13); Pw = feather(np.random.default_rng(62), -7, 7, -3, 6, 214, 4, 12); V.scatter("LawnW", [V.grass(i, .085, 30) for i in range(5)], Z(Pw), (.7, 1.2), 63, amp=.08)
        V.scatter("TreesW", [V.tree("oak", 20+i, 14000) for i in range(3)], Z(np.array([(11, 15), (16.5, 13), (24, 17), (-10, 16), (-16, 14)], float)), (.85, 1.15), 64, amp=.02); bed(6.2, 2.6, 8.6, 4.4, ("lavender", "rose"), 7); bed(-8.4, 3.0, -5.4, 4.6, ("lavender", "hydrangea"), 7)
    cam = S.camera((0, -3, 1.4), (0, 0, 1.3), 50, 2.4, 3)
    for f in range(1, n+1+X, 2): u = an.ss(-.5, 4.6, (f-1)/24); a = math.radians(-24+34*u); c = Vector((-.03+3.1*math.sin(a), -3.1*math.cos(a), 1.44+.05*u)); S.keycam(cam, f, c, (-.045, 0, 1.30+.09*u), focus=(Vector((-.05, -.08, 1.5))-c).length)
    sk = S.sky("morning"); S.aim_sun(sk, 222, 36); S.haze(1000, (.74, .82, .90), .72); return {}

# ---------------------------------------------------------------- 04 1995
def s04(n):
    C = ch.build(cast.CLARA); hat = [o for o in C["parts"] if o.name.endswith(("_hat", "_ribbon"))]
    for o in hat: o.parent = None
    for o in list(bpy.data.objects):
        if o.name.startswith("Clara") and o not in hat: bpy.data.objects.remove(o)
    PR.kitchen(); T = Matrix.Translation((-1.05, 1.86, 1.60))@Matrix.Rotation(math.radians(96), 4, 'X')@Matrix.Rotation(.25, 4, 'Z')
    for o in hat: o.matrix_world = T
    A = ch.build(cast.ARTHUR); PA = an.Pose(A["rig"]); W = Matrix.Translation((.0, .70, 0)); A["rig"].matrix_world = W; ss, ease = an.ss, an.ease
    for o in A["parts"]:
        if o.name.endswith("_gilet"): o.hide_render = True      # indoors, and no branding in this scene
    m1 = PR.mug("MugHis"); m2 = PR.mug("MugHers", "#e9dcc6", "#c4684c", tea=False); m1.location = (-.20, .37, .776); m1.rotation_euler[2] = .6; I = W.inverted(); set_ = Vector((.20, .37, .776))
    for f in range(1, n+1+X):
        t = (f-1)/24; p = ease(t/1.3); back = ease((t-3.0)/2.2); br = math.sin(t*1.15); sag = ss(1.4, 2.6, t)
        mug = Vector((.20, .40, .98)).lerp(set_, p).lerp(Vector((.10, .40, 1.12)), back); keyob(m2, f, Matrix.Translation(mug)@Matrix.Rotation(2.0-.5*back, 4, 'Z')@Matrix.Rotation(-.12*back, 4, 'X'))
        an.stand(PA, lean=8+15*p*(1-back)-3*back+2*sag, breath=br*.8, sway=.006*math.sin(t*.7))
        an.hand(PA, "L", I@(mug+Vector((.052, .108, .058))), (.8, .5, -.5), (-.42, -.95, -.10), 46, thumb=30, twist=-25, shrug=4-7*sag)
        an.hand(PA, "R", Vector((-.20, -.27, .850)).lerp(Vector((-.085, -.250, 1.135)), back), (-.8, .5, -.5), Vector((.22, -.9, -.28)).lerp(Vector((.62, -.62, .20)), back), 20+26*back, thumb=16, twist=-15, shrug=4-7*sag)
        an.head_look(PA, yaw=9*p*(1-back)-3*back, pitch=12+4*sag+2*back, roll=-2*back, eyes=(3*p*(1-back), 8+3*back)); PA.key(f)
    kb = A["body"].data.shape_keys.key_blocks
    for e, a, b in (("eyebrows-left-inner-up", .15, .85), ("eyebrows-right-inner-up", .15, .85), ("eye-left-slit", .05, .28), ("eye-right-slit", .05, .28), ("mouth-corner-puller", .12, 0)):
        for f, x in ((1, a), (34, a), (72, b), (n, b)): an.keyval(kb, e, f, x)
    an.blink(kb, 52, .1); an.blink(kb, 104, .1)
    s = bpy.context.scene; w = bpy.data.worlds.new("Dusk"); s.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.50, .62, .80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
    def area(nm, loc, tgt, size, e, col): l = bpy.data.lights.new(nm, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e; l.color = col; o = S.link(bpy.data.objects.new(nm, l)); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
    area("WindowLight", (-2.35, .45, 1.55), (.3, .6, 1.0), (1.5, 1.1), 150, (.72, .84, 1.0)); area("Fill", (0, -3.6, 2.2), (0, .5, 1.1), (1.6, 1.2), 9, (.80, .88, 1.0)); area("Ember", (1.6, .9, .5), (.4, .7, 1.1), (.4, .4), 3.5, (1, .62, .34))
    cam = S.camera((0, -4, 1.4), (0, 1, 1.2), 37 if WIDE else 44, 3.5, 4)
    for f in range(1, n+1+X, 6): u = (f-1)/(n-1); c = Vector((-.10+.10*u, -1.62+.20*u, 1.36-.02*u)) if WIDE else Vector((0, -5.0+.40*u, 1.40-.02*u)); S.keycam(cam, f, c, (0, .8, (1.12 if WIDE else 1.20)+.04*u), focus=(Vector((0, .7, 1.4))-c).length)
    return dict(exposure=.08 if WIDE else .35)

# ---------------------------------------------------------------- 05-07 the field
def wm(x, y, deg): return Matrix.Translation((x, y, 0))@Matrix.Rotation(math.radians(deg), 4, 'Z')
def expr(c, n, **kv):
    """facial keys: name=[(frame, value), ...] with _ for -"""
    kb = c["body"].data.shape_keys.key_blocks
    for k, seq in kv.items():
        for f, v in seq: an.keyval(kb, k.replace("_", "-"), f, v)
def field_edge(rng, soilbox, view=None):
    """rough grass round the worked ground, first pale-sun country behind"""
    x0, y0, x1, y1 = soilbox; P = rng.uniform((x0-7, y0-7), (x1+7, y1+16), (42000, 2)); o = (P[:,0] < x0+.3) | (P[:,0] > x1-.3) | (P[:,1] < y0+.3) | (P[:,1] > y1-.3); V.scatter("G", [V.grass(i, .13) for i in range(6)], Z(P[o]), (.6, 1.15), 3)
    Q = rng.uniform((x0, y0), (x1, y1), (900, 2)); V.scatter("Weeds", [V.grass(30+i, .06, 12) for i in range(4)], Z(Q, .03), (.6, 1.1), 4, amp=.06)
def fieldlight(): sk = S.sky("morning"); S.aim_sun(sk, 128, 27); sk['sun'].data.color = (1, .87, .70); sk['sun'].data.energy = 3.9; S.haze(1000, (.80, .83, .84), .74); return sk
def s05(n):
    rng = np.random.default_rng(12); S.terrain(); PR.soil(-9, -6, 9, 12, 300, holes=((0, -.52, .26, .035),)); field_edge(rng, (-9, -6, 9, 12))
    A, B, D = ch.build(cast.ARTHUR), ch.build(cast.BEN), ch.build(cast.MAEVE); PA, PB, PD = (an.Pose(c["rig"]) for c in (A, B, D)); WA, WB, WD = wm(0, 0, 0), wm(-.74, .46, 20), wm(.78, .56, -20); ss, ease = an.ss, an.ease
    for c, W in ((A, WA), (B, WB), (D, WD)): c["rig"].matrix_world = W
    s0 = PR.sapling(0, ball=False); s0.location = (0, -.52, .055); sp = PR.spade(); held = PR.sapling(2); PR.crate((.70, -.30, .03), -.18, seed=1); PR.crate((1.5, .30, .03), .25, seed=3)
    clods = [PR.mesh(f"Clod{i}", *(lambda V_, F_: (V_, F_))(*blob(i)), bpy.data.materials["soil"]) for i in range(16)]
    for i, o in enumerate(clods): a = rng.uniform(0, 6.283); q = rng.uniform(.10, .34); o.location = (q*math.cos(a), -.52+q*math.sin(a), .045); o.scale = (rng.uniform(.6, 1.3),)*3
    for f in range(1, n+1+X):
        t = (f-1)/24; press = max(0, math.sin((t-.2)*4.4))*(1-ss(2.5, 3.1, t)); up = ease((t-2.6)/1.6); wob = .035*press
        an.kneel(PA, lean=44-26*up-2*press, breath=math.sin(t*1.6)); ang = .55*math.sin(t*2.1)*(1-ss(2.3, 2.9, t))
        for sd, sg in (("L", 1), ("R", -1)):
            a = ang*sg; c = Vector((sg*(.115+.02*math.cos(a)), -.44+.05*math.sin(a), .125-.028*press)); kneeh = Vector((.17, -.33, .60)) if sd == "L" else Vector((-.13, -.36, .52)); an.hand(PA, sd, c.lerp(kneeh, up), (sg*.9, .35, .1), Vector((-.42*sg, -.72, -.42)).lerp(Vector((-.25*sg, -.8, -.5)), up), 14+12*up, thumb=8, twist=-15)
        an.head_look(PA, yaw=-16*ss(3.4, 4.2, t)+34*ss(5.0, 5.8, t), pitch=20-14*up-4*ss(3.4, 4.2, t), eyes=(-6*ss(3.2, 3.8, t)+12*ss(4.9, 5.4, t), 8*(1-up))); PA.key(f)
        s0.rotation_euler = (wob*.5*math.sin(t*3), .02*math.sin(t*1.7)+wob*math.cos(t*4.4), 0); s0.keyframe_insert("rotation_euler", frame=f)
        an.stand(PB, lean=10, sway=.012*math.sin(t*.8), breath=math.sin(t*1.4+1)); IB = WB.inverted(); tip = Vector((-.58, .03, 1.02)); keyob(sp, f, Matrix.Translation(tip+Vector((0, 0, -.96)))@Matrix.Rotation(math.radians(20), 4, 'Z')@Matrix.Rotation(-.06, 4, 'X')) if f == 1 else None
        for sd, sg in (("L", 1), ("R", -1)): an.hand(PB, sd, IB@(tip+Vector((sg*.030, .085, .065+.030*(sg > 0)))), (sg*.9, .5, -.4), (-.12*sg, -.85, -.42), 44, thumb=20, twist=-10)
        an.head_look(PB, yaw=8+6*ss(3, 4, t), pitch=17-5*ss(3, 4, t), eyes=(4, 5)); PB.key(f)
        an.stand(PD, lean=5, sway=-.01*math.sin(t*.7), breath=math.sin(t*1.5+2)); ho = Vector((.02, -.31, 1.02+.004*math.sin(t*1.5+2))); keyob(held, f, WD@Matrix.Translation(ho)@Matrix.Rotation(.10, 4, 'X')@Matrix.Rotation(.8, 4, 'Z')@Matrix.Scale(.64, 4))
        an.hand(PD, "L", ho+Vector((.115, .055, -.085)), (.8, .5, -.5), (-.80, -.42, .30), 34, thumb=16, twist=30); an.hand(PD, "R", ho+Vector((-.105, .050, .085)), (-.8, .5, -.5), (.80, -.42, -.10), 40, thumb=16, twist=0)
        an.head_look(PD, yaw=-14, pitch=16-5*ss(3.4, 4.4, t), eyes=(-5, 5)); PD.key(f)
    smile(A, n, .7, ((1, .1), (84, .15), (112, .7), (n, .8))); smile(B, n, .8, ((1, .4), (90, .5), (120, 1))); smile(D, n, .75, ((1, .5), (90, .6), (118, 1)))
    expr(A, n, eyebrows_left_inner_up=[(1, .4), (112, .6)], eyebrows_right_inner_up=[(1, .4), (112, .6)]); [an.blink(c["body"].data.shape_keys.key_blocks, f) for c, f in ((A, 78), (A, 126), (B, 100), (D, 112), (B, 150))]
    S.country(); S.tower((20, S.HILL[1]-14, float(S.height(20, S.HILL[1]-14))-1), 2.0); S.obj("oak", V.tree("oak", 11), (-13, 21, 0), 1, 1.7)
    cam = S.camera((0, -2, .5), (0, 0, .5), 42, 2.6, 2)
    for f in range(1, n+1+X, 2):
        t = (f-1)/24; u = ease((t-2.1)/2.6); d = .12*t; c = Vector((.46-.42*u, -1.72+d*.5-2.75*u, .52+.72*u)); tg = Vector((0, -.46, .13)).lerp(Vector((.09, .05, 1.02)), u); S.keycam(cam, f, c, tg, focus=(Vector((0, -.48, .2)).lerp(Vector((0, -.25, 1.05)), u)-c).length)
    fieldlight(); return {}
def blob(seed):
    r = np.random.default_rng(seed); V_, F_ = [], []; PR.lathe(V_, F_, [(.001, -.016), (.018, -.012), (.026, 0), (.019, .012), (.001, .016)], 9); return [tuple(np.array(v)*r.uniform(.8, 1.25)) for v in V_], F_

def rows(name, P, t0, scale=(.95, 1.25), seed=3):
    """staked whips that spring up at time t0 (seconds), in planting order"""
    if os.environ.get('LITE') and len(P) > 900: P, t0 = P[::3], t0[::3]
    me = [PR.staked(i) for i in range(4)]; r = np.random.default_rng(seed); col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    for i, (p, t) in enumerate(zip(P, t0)):
        o = bpy.data.objects.new(name, me[i % 4]); col.objects.link(o); o.location = (p[0], p[1], .03); o.rotation_euler[2] = r.uniform(0, 6.28); s = r.uniform(*scale); o.scale = (s,)*3
        if t is not None and t > 0:
            f = 1+t*24
            for ff, q in ((f-.01, .001), (f+5, 1.12), (f+9, 1.0)): o.scale = (s*q,)*3; o.keyframe_insert("scale", frame=ff)
def s06(n):
    rng = np.random.default_rng(13); S.terrain(); PR.soil(-34, -9, 34, 62, 420, amp=.03); A, B, D = ch.build(cast.ARTHUR), ch.build(cast.BEN), ch.build(cast.MAEVE); ss, ease = an.ss, an.ease
    pl = [(A, wm(-1.3, 0, 0), 0.), (B, wm(.9, 1.5, 8), .9), (D, wm(1.95, -.7, -10), 1.7)]; saps = []
    for c, W, ph in pl:
        P = an.Pose(c["rig"]); c["rig"].matrix_world = W; hp = c is not A
        s_ = S.obj("Mine", PR.staked(len(saps))); s_.matrix_world = W@Matrix.Translation((0, -.52, .03)); saps.append(s_)
        for f in range(1, n+1+X, 2):
            t = (f-1)/24; pr = max(0, math.sin(t*4.2+ph)); an.kneel(P, lean=38-3*pr+6*math.sin(t*1.1+ph), front="L" if c is not D else "R", breath=math.sin(t*1.6+ph))
            for sd, sg in (("L", 1), ("R", -1)): an.hand(P, sd, Vector((sg*.12, -.44, .14-.03*pr)), (sg*.9, .35, .1), (-.42*sg, -.72, -.42), 14, thumb=8, twist=-15)
            an.head_look(P, pitch=16, yaw=10*math.sin(t*.9+ph)); P.key(f)
    PR.crate((-.35, -.9, .03), .3, seed=1); PR.crate((1.9, .8, .03), -.3, seed=2); PR.crate((1.05, -1.75, .03), .5, seed=5)
    g = np.arange(-30, 31, 1.75); gy = np.arange(-6, 58, 1.9); GX, GY = np.meshgrid(g, gy); P = np.stack([GX.ravel(), GY.ravel()], 1)+rng.normal(size=(GX.size, 2))*.07; dd = np.hypot(P[:,0]-.9, P[:,1]-.6); near = np.array([min(np.hypot(p[0]-W.translation.x, p[1]-W.translation.y) for _, W, _ in pl) for p in P]); keep = near > 1.05
    keep &= ~(np.hypot(P[:,0]-22, (P[:,1]-46)*1.0) < 11)      # the start of the empty place, just touching the frame edge
    P = P[keep]; dd = dd[keep]; t0 = .15+4.1*np.clip((dd/62), 0, 1)**.62+rng.random(len(P))*.10; rows("Rows", P, t0)
    field_edge(rng, (-34, -9, 34, 62)); S.country(); S.tower((6, S.HILL[1]-14, float(S.height(6, S.HILL[1]-14))-1), 2.0)
    cam = S.camera((0, -5, 3), (0, 0, 1), 34, 5, 6)
    for f in range(1, n+1+X, 2): t = (f-1)/24; u = ease((t+.5)/6.0); c = Vector((-3.4-1.6*u, -5.2-7.5*u, 3.0+8.2*u)); tg = Vector((.75, .5, .35)).lerp(Vector((1.6, 15, 1.4)), u); S.keycam(cam, f, c, tg, focus=(Vector((.6, .4, .5))-c).length)
    sk = fieldlight(); return {}
def s07(n):
    """1-100 over Ben's shoulder; 101- close on Arthur"""
    rng = np.random.default_rng(14); S.terrain(); PR.soil(-9, -7, 9, 9, 260); A, B = ch.build(cast.ARTHUR), ch.build(cast.BEN); PA, PB = an.Pose(A["rig"]), an.Pose(B["rig"]); WA, WB = wm(0, .46, 0), wm(.02, -.40, 180); IA, IB = WA.inverted(), WB.inverted(); ss, ease = an.ss, an.ease; A["rig"].matrix_world = WA; B["rig"].matrix_world = WB; s_ = PR.sapling(1)
    for f in range(1, n+1+X):
        t = (f-1)/24; off = ease((t-.2)/1.3); cl = ease((t-2.0)/1.0); bk = ease((t-5.6)/1.4)
        ball = Vector((.02, -.13, .98)).lerp(Vector((.01, .02, 1.10)), off)+Vector((0, -.07, -.05))*cl; keyob(s_, f, Matrix.Translation(ball)@Matrix.Rotation(.10*math.sin(t*1.3), 4, 'Y')@Matrix.Rotation(.5, 4, 'Z')@Matrix.Scale(.60, 4))
        an.stand(PB, lean=5+3*off-2*cl, breath=math.sin(t*1.5), sway=.01*math.sin(t*.9))
        for sd, wx, wz, pt in (("L", -.100, -.075, (.75, .55, .30)), ("R", .100, -.055, (-.75, .55, .22))): sg = 1 if sd == "L" else -1; an.hand(PB, sd, IB@(ball+Vector((wx, -.070, wz))), (sg*.8, .5, -.5), WB.to_3x3().inverted()@Vector(pt), 34, thumb=16, twist=25)
        an.head_look(PB, yaw=0, pitch=2-9*off+3*cl, eyes=(0, 0)); PB.key(f)
        an.stand(PA, lean=3+4*cl-2*bk, breath=math.sin(t*1.2+.5), sway=-.008*math.sin(t*.7)); side = IA.inverted()@Vector((-.30, -.06, .94)); top = ball+Vector((-.085, .125, .055))
        an.hand(PA, "R", IA@side.lerp(top, cl), (-.8, .5, -.4), Vector((0, -.15, -1)).lerp(Vector((.62, -.72, -.18)), cl), 18+22*cl, thumb=14, twist=-10); side = IA.inverted()@Vector((.30, -.06, .94)); top = ball+Vector((.095, .130, -.045)); an.hand(PA, "L", IA@side.lerp(top, ease((t-2.4)/1.0)), (.8, .5, -.4), Vector((0, -.15, -1)).lerp(Vector((-.70, -.62, .05)), ease((t-2.4)/1.0)), 18+20*cl, thumb=14, twist=0)
        no = ss(3.2, 3.5, t)*(1-ss(4.9, 5.4, t)); an.head_look(PA, yaw=9*no*math.sin((t-3.2)*5.2)+16*bk, pitch=9*off*(1-ss(1.7, 2.3, t))-3*ss(1.8, 2.4, t)*(1-bk)+11*bk, roll=2*no, eyes=(6*bk, 5*off*(1-ss(1.6, 2.1, t))+9*bk)); PA.key(f)
    expr(A, n, eyebrows_left_inner_up=[(1, .15), (50, .2), (84, .6), (n, .75)], eyebrows_right_inner_up=[(1, .15), (50, .2), (84, .6), (n, .75)], mouth_corner_puller=[(1, .15), (70, .2), (104, .55), (140, .6), (n, .45)], eye_left_slit=[(1, 0), (110, .2), (n, .3)], eye_right_slit=[(1, 0), (110, .2), (n, .3)], mouth_part_later=[(76, 0), (82, .35), (88, .05), (112, 0), (117, .4), (122, .1), (127, .35), (134, 0)])
    expr(B, n, eyebrows_left_up=[(1, 0), (24, .7), (90, .4)], eyebrows_right_up=[(1, 0), (24, .7), (90, .4)]); [an.blink(A["body"].data.shape_keys.key_blocks, f) for f in (46, 95, 144)]
    q = np.stack([a.ravel() for a in np.meshgrid(np.arange(-8.4, 8.5, 1.6), np.arange(3.4, 30, 1.8))], 1).astype(float); rows("Rows", q+rng.normal(size=q.shape)*.06, [None]*len(q)); q = np.stack([a.ravel() for a in np.meshgrid(np.arange(-8.4, -2.9, 1.6), np.arange(-4, 3.3, 1.8))], 1).astype(float); rows("RowsL", q, [None]*len(q), seed=5)
    field_edge(rng, (-9, -7, 9, 9)); S.country(); S.tower((26, S.HILL[1]-14, float(S.height(26, S.HILL[1]-14))-1), 2.0); PR.crate((-.95, .95, .03), .5, seed=1)
    cam = S.camera((0, -3, 1.5), (0, 0, 1.4), 50, 2.4, 2)
    for f in range(1, n+1+X, 1):
        if f <= 100: u = (f-1)/99; c = Vector((-1.78+.14*u, -1.22+.06*u, 1.50)); tg = Vector((.0, .04, 1.27)); S.keycam(cam, f, c, tg, focus=(Vector((-.05, .22, 1.35))-c).length, lens=42)
        else: u = (f-101)/(n-101); c = Vector((.52-.06*u, -1.02+.10*u, 1.66-.02*u)); tg = Vector((.0, .40, 1.62-.03*u)); S.keycam(cam, f, c, tg, focus=(Vector((.02, .30, 1.68))-c).length, lens=58)
    fieldlight(); return {}

# ---------------------------------------------------------------- 08 the secret garden
def goldlight(az, el): sk = S.sky("golden"); S.aim_sun(sk, az, el); S.tower((14, S.HILL[1]-14, float(S.height(14, S.HILL[1]-14))-1), 1.5); S.haze(1500, (.84, .74, .64), .60); return sk
def s08a(n):
    A = ch.build(cast.ARTHUR); P = an.Pose(A["rig"]); W = wm(-.36, -3.0, -90); I = W.inverted(); A["rig"].matrix_world = W; ss, ease = an.ss, an.ease; hole = Vector((-.76, -3.15, .02)); PR.soil(-1.18, -3.52, -.34, -2.74, 70, amp=.02)
    tr = PR.trowel(); bb = PR.bulb(); PR.trug((-.55, -3.78, .0), .5)
    for f in range(1, n+1+X):
        t = (f-1)/24; dig = 1-ss(1.5, 2.0, t); place = ease((t-1.5)/1.2); pat = ss(3.0, 3.4, t); up = ease((t-4.0)/1.0); s = math.sin(t*5.2)
        an.kneel(P, lean=62-34*up+2*s*dig, front="R", hip=.43+.05*up, breath=math.sin(t*1.5)); h = hole+Vector((.06+.03*s*dig, .11, .21+.035*s*dig))
        h = h.lerp(Vector((-.62, -2.70, .24)), ss(1.6, 2.4, t)); gr = an.grab(P, "R", I@h, I@(h+Vector((.10, .02, .08))), pole=(-.9, .35, .2), point=Vector((.30, -.75, -.6)), curl=44, thumb=30, twist=-20)
        keyob(tr, f, W@Matrix.Translation(gr)@Matrix.Rotation(math.radians(24-10*s*dig), 4, 'X')@Matrix.Rotation(.3, 4, 'Z'))
        b0 = Vector((-.62, -3.38, .34)); b1 = hole+Vector((0, 0, .045)); hb = b0.lerp(b1, place)+Vector((0, 0, .05*math.sin(math.pi*place)))
        pp = Vector((-.74, -3.15, .075-.022*max(0, math.sin((t-3)*7))*(1-up))).lerp(Vector((-.50, -3.14, .56)), up); pt = Vector((-.30, -.75, -.55)).lerp(Vector((-.25, -.9, -.32)), pat); gt = hb.lerp(pp, pat)
        gl = W@an.grab(P, "L", I@gt, I@(gt+Vector((.10, -.04, .08))), pole=(.9, .35, .2), point=pt, curl=36-20*pat, thumb=24-10*pat, twist=-15)
        keyob(bb, f, Matrix.Translation(gl.lerp(hole+Vector((0, 0, -.012-.05*pat)), ss(2.62, 2.8, t))-Vector((0, 0, .01)))@Matrix.Rotation(.5*(1-place), 4, 'Y'))
        an.head_look(P, yaw=-22*up, pitch=-2-2*up, eyes=(-6*up, 8*(1-up))); P.key(f)
    smile(A, n, .55, ((1, .25), (90, .3), (n, 1)), .2); expr(A, n, eyebrows_left_inner_up=[(1, .35), (n, .5)], eyebrows_right_inner_up=[(1, .35), (n, .5)]); kb = A["body"].data.shape_keys.key_blocks; an.blink(kb, 40); an.blink(kb, 98)
    S.heart_garden((-1, -3), view=(-2.9, -4.3, 66, 44), bare=(-.78, -3.16, .30)); cam = S.camera((-2, -4, .6), (0, -3, .6), 40, 2.4, 2)
    for f in range(1, n+1+X, 3): u = an.ss(-1.0, 6.4, (f-1)/24); c = Vector((-2.45+.10*u, -4.75+1.15*u, .56+.10*u)); S.keycam(cam, f, c, (-.42, -3.02+.02*u, .66+.06*u), focus=(Vector((-.55, -3.0, .7))-c).length)
    S.country(view=(-2.9, -4.3, 66, 40)); goldlight(-62, 26); return {}
def s08b(n):
    A = ch.build(cast.ARTHUR); P = an.Pose(A["rig"]); W = wm(-.08, -.80, 180); I = W.inverted(); D = W.to_3x3().inverted(); A["rig"].matrix_world = W; ss, ease = an.ss, an.ease; b = S.bench((0, 0, 0), math.pi)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; TOP = {}
    for k in range(41): x = -.5+k*.025; best = max((h[1] for y in np.linspace(-.45, -.2, 26) for h in [sc.ray_cast(dg, (x, y, 1.6), (0, 0, -1), distance=1.0)] if h[0] and h[4].name.lower().startswith("bench")), key=lambda q: q.z, default=Vector((x, -.31, .86))); TOP[k] = best
    def rail(x): return Vector((x, TOP[20].y, TOP[int(min(40, max(0, round((x+.5)/.025))))].z*.5+.5*(TOP[max(0, int((x+.5)/.025)-3)].z+TOP[min(40, int((x+.5)/.025)+3)].z)*.5))
    print("rail", [round(rail(x).z, 3) for x in (-.4, -.2, 0, .1, .2, .3, .4)], [round(TOP[q].z, 3) for q in range(20, 41, 4)], flush=True)
    for f in range(1, n+1+X):
        t = (f-1)/24; k = ease((t+.1)/3.2); x = .02+.40*k; r = rail(x); an.stand(P, lean=13+7*k, sway=-.014*k, breath=math.sin(t*1.3), turn=0)
        an.hand(P, "R", I@(r+Vector((.03, -.115, .032-.018*k))), (-.7, .7, -.3), D@Vector((-.35, .93, -.06)), 8, thumb=8, twist=25, normal=Vector((0, 0, -1))); an.rest_arm(P, "L", fwd=.05, out=.05, bend=.22)
        an.head_look(P, yaw=-10-8*k, pitch=15, roll=-2*k, eyes=(-4, 8)); P.key(f)
    smile(A, n, .45, ((1, .3), (n, 1)), .3); expr(A, n, eyebrows_left_inner_up=[(1, .5), (n, .7)], eyebrows_right_inner_up=[(1, .5), (n, .7)]); an.blink(A["body"].data.shape_keys.key_blocks, 34, .1)
    S.heart_garden((0, -1), view=(1.2, 1.3, 212, 34)); cam = S.camera((1, 1, 1), (0, 0, 1), 46, 2.4, 2)
    for f in range(1, n+1+X, 2): u = ease(((f-1)/24+.3)/4.3); c = Vector((1.02-.10*u, 1.42-.22*u, 1.22)) if WIDE else Vector((1.02-.22*u, 1.42-.62*u, 1.22-.04*u)); S.keycam(cam, f, c, Vector((.02, -.50, 1.24)).lerp(Vector((.14, -.46, 1.20) if WIDE else (.33, -.36, .97)), u), focus=(Vector((.12, -.55, 1.45)).lerp(Vector((.40, -.34, .92)), u)-c).length)
    goldlight(-62, 27); return {}

# ---------------------------------------------------------------- 09 knee, shoulder, sky: one orbit, four years, a passing trunk turns each page
MID = {**cast.ARTHUR, "name": "ArthurMid", "macro": {**cast.ARTHUR["macro"], "age": .90}, "hair": "#6d6458", "hair_tip": "#8f877a", "beard": "#8a8377", "beard_tip": "#aaa497", "grey": .28, "wrinkle": .5}
def litter(name, tex, tint, r=34):
    m, nt, b = M.new(name); g = M.N(nt, 'ShaderNodeNewGeometry'); n = M.noise(nt, .5, 4, g.outputs[0]); im = M.image(nt, tex, M.scaled(nt, g.outputs[0], .6)) if tex else None
    if tex: c = M.mix(nt, im, tint, 1., 'MULTIPLY')
    else: c = M.mix(nt, tint, (.42, .40, .30), M.ramp(nt, n.outputs[0], [(.52, (0,)*3), (.66, (.8,)*3)])); n2 = M.noise(nt, 5, 5, g.outputs[0]); nt.links.new(M.bump(nt, n2.outputs[0], .5, .03), b.inputs['Normal'])
    nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; return PR.mesh(name, [(r*math.cos(a), r*math.sin(a), .010) for a in np.linspace(0, 6.283, 80, endpoint=False)], [tuple(range(80))], m, smooth=False)
GSUN = 108
def grow(k, n):
    G0 = 48*k; who = (cast.ARTHUR, cast.ARTHUR, MID, cast.ARTHUR_OLD)[k]; A = ch.build(who); P = an.Pose(A["rig"]); W = an.Walk(P, step=.47, T=.64); v = W.step/W.T; rng = np.random.default_rng(90+k); S.terrain(); ss, ease = an.ss, an.ease
    phi = lambda g: math.radians(-58+116*(g-1)/191)
    ph = phi(G0+24); look = Vector((-math.sin(ph), math.cos(ph), 0)); right = Vector((math.cos(ph), math.sin(ph), 0)); off = (.42, .50, -.62, -1.0)[k]; mid = look*off; tm = (.95, .95, .95, .75)[k]; p0 = mid-right*(v*(tm+.35)-.29); th = ph+math.pi/2; Wm = Matrix.Translation(p0)@Matrix.Rotation(th, 4, 'Z'); A["rig"].matrix_world = Wm; I = Wm.inverted()
    topz = (.52, 1.46, 0, 0)[k]
    for f in range(1, n+1+X):
        t = (f-1)/24; W.pose(t+.35, look=((-12, -10, -8, 6)[k]*ss(.2, .8, t), (12, 4, -10, -16)[k]*ss(.2, .9, t)), eyes=((-6, -4, -3, 2)[k], (8, 2, -5, -8)[k])); root = P.head("neck01"); near = 1-min(1, abs(t-tm)/.55); w = ss(0, .8, near)
        if k in (1, 3):      # a hand to the leaves, later to the trunk
            sd = "R" if k == 1 else "L"; sg = -1 if k == 1 else 1; rest = P.head("wrist."+sd); tgt = I@(Vector((0, 0, 1.30)) if k == 1 else -look*.34+Vector((0, 0, 1.34))-right*.05); an.hand(P, sd, rest.lerp(tgt, w), (sg*.8, .5, -.5), Vector((sg*.1, -.5, -.8)).lerp(Vector((sg*.9, -.35, .15)), w), 20-8*w, thumb=12)
        P.key(f)
    smile(A, n, .5, ((1, .6), (n, 1)), .15)
    # the same oak, and its neighbours in their rows
    kind, sc, sat = (("whip", .74, "#7fa83a"), ("saplingA", 1.62, None), ("oakW", 1.0, None), ("woodoak", 1.0, None))[k]
    V.SPEC["saplingA"] = {**V.SPEC["sapling"], "leaf": ("oak", 3, .062, .06), "col": ("#b5651f", "#e0a83c")}; V.SPEC["oakW"] = {**V.SPEC["oak"], "n": (13, 5, 4), "start": (.30, .25, .2), "ang": (50, 44, 42), "ratio": (.40, .50, .50), "gnarl": (.03, .11, .16, .2), "trop": (.03, .10, .08, .0), "taper": (.75, .75, .8, .85), "H": (3.9, .058), "leaf": ("oak", 2, .085, .10), "col": ("#6e4a26", "#a5794a")}
    mk = {0: lambda i: V.tree("whip", 70+i, 110), 1: lambda i: V.tree("saplingA", 80+i, 700), 2: lambda i: V.tree("oakW", 40+i, 260), 3: lambda i: V.tree("woodoak", 30+i, 12000)}[k]
    S.obj("TheOak", mk(0), (0, 0, 0), .6, sc); g = np.arange(-36, 37, (2.6, 2.9, 4.2, 7.2)[k]); GX, GY = np.meshgrid(g, g); T = np.stack([GX.ravel(), GY.ravel()], 1)+rng.normal(size=(GX.size, 2))*.18; d = np.hypot(*T.T); keep = d > (1.3, 1.6, 3.2, 6.4)[k]
    c0 = np.array([[4.3*math.sin(phi(G0+q)), -4.3*math.cos(phi(G0+q))] for q in (1, 24, 48)]); keep &= np.min([np.hypot(*(T-c).T) for c in c0], 0) > (1.1, 1.5, 3.0, 5.0)[k]; T = T[keep]; pth = np.abs((T-np.array(mid[:2]))@np.array(look[:2])) > .5; T = T[pth]
    old, V.STATIC = V.STATIC, k >= 1; V.scatter("Oaks", [mk(1+i) for i in range(4)], Z(T), (sc*.85, sc*1.12), 5, amp=.03 if k == 0 else 0, tilt=.03); V.STATIC = old
    Q = rng.uniform(-17, 17, (30000, 2)); Q = Q[np.hypot(*Q.T) < 17]; pq = np.abs((Q-np.array(mid[:2]))@np.array(look[:2])) > .34
    if k == 0: V.scatter("G", [V.grass(i, .13) for i in range(6)], Z(Q[pq]), (.6, 1.1), 3)
    if k == 1: litter("litter", "forest_leaves_02_col.jpg" if os.path.exists(S.A+"/textures/forest_leaves_02_col.jpg") else "brown_mud_leaves_01_col.jpg", (1.0, .84, .58)); V.scatter("G", [V.grass(60+i, .14, mat=V.leafmat("strawgrass", "#a88a3a", "#d9bf6a")) for i in range(5)], Z(Q[pq][::2]), (.6, 1.1), 3)
    if k == 2: litter("snow", None, (.80, .84, .90)); V.scatter("G", [V.grass(70+i, .12, 14, mat=V.leafmat("frostgrass", "#a9a58a", "#dfe3e0")) for i in range(5)], Z(Q[pq][::5]), (.6, 1.1), 3)
    if k == 3: V.scatter("G", [V.grass(i, .16) for i in range(6)], Z(Q[pq]), (.6, 1.1), 3); V.scatter("Bells", [V.bluebell(i) for i in range(5)], Z(Q[pq][::4]), (.8, 1.2), 6)
    # foreground trunk wipe, in camera space
    vv, ff = [], []; PR.lathe(vv, ff, [(.78 if WIDE else .42, -2.2), (.78 if WIDE else .42, 2.2)], 72 if WIDE else 40); wipe = PR.mesh("WipeTrunk", vv, ff, V.barkmat("bark_oak", "jolcham_oak_bark_01", (1, .95, .88), moss=.6)); wipe.visible_shadow = False
    cam = S.camera((0, -4, 1.3), (0, 0, 1), 38, 3.2, 4)
    for f in range(1, n+1+X):
        gf = G0+f; p = phi(gf); u = ease((gf-150)/46) if k == 3 else 0; R = 4.3+.5*u; c = Vector((R*math.sin(p), -R*math.cos(p), (1.05, 1.15, 1.25, 1.30)[k]*0+1.05+.0016*gf+.15*u)); tg = Vector((0, 0, 1.02+.0012*gf+4.3*u)); S.keycam(cam, f, c, tg, focus=(Vector((0, 0, min(5.5, 1.1+4*u)))+mid*(1-u)*.5-c).length)
        x = min(((.20 if WIDE else .11)*(e-gf) for e in (48.5, 96.5, 144.5)), key=abs); Cm = Matrix.Translation(c)@(tg-c).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); keyob(wipe, f, Cm@Matrix.Translation((x, 0, -1.02))@Matrix.Rotation(-math.pi/2, 4, 'X')); wipe.hide_render = abs(x) > (2.1 if WIDE else 1.0); wipe.keyframe_insert("hide_render", frame=f)
    if k in (1, 2):     # the whole valley follows the season
        nt = bpy.data.materials["ground"].node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); old = b.inputs['Base Color'].links[0].from_socket; nt.links.new(M.mix(nt, old, ((.36, .25, .09), (.80, .84, .90))[k-1], (.45, .80)[k-1]), b.inputs['Base Color'])
    k == 2 or S.country(); sk = S.sky(("morning", "golden", "mist", "morning")[k]); S.aim_sun(sk, math.degrees(-ph)*0+(-75, -80, -70, GSUN)[k], (34, 22, 20, 38)[k])
    if k == 1: sk['sun'].data.energy = 6
    if k == 3: sk['sun'].data.energy = 7; sk['sun'].data.color = (1, .90, .74); sk['bg'].inputs[1].default_value = 2.6
    S.haze(1000, ((.80, .83, .84), (.86, .76, .62), (.80, .84, .90), (.78, .84, .84))[k], .72); return dict(exposure=(0, 0, -.3, .32)[k])
def s09a(n): return grow(0, n)
def s09b(n): return grow(1, n)
def s09c(n): return grow(2, n)
def s09d(n): return grow(3, n)

# ---------------------------------------------------------------- 10 from the road, only a wood
def s10(n):
    """lane runs along X; the wood stands beyond the wall at +Y"""
    rng = np.random.default_rng(10); S.terrain(); ss, ease = an.ss, an.ease; A = ch.build(cast.WALKER); P = an.Pose(A["rig"]); W = an.Walk(P, step=.40, T=.56, stoop=3); v = W.step/W.T; Wm = wm(-1.75, .15, 90); A["rig"].matrix_world = Wm
    dog = PR.Dog(); car = PR.estate()
    for f in range(1, n+1+X):
        t = (f-1)/24; dd = W.pose(t+.4, look=(-22*ss(.8, 1.6, t)*(1-ss(2.6, 3.2, t)), 2), eyes=(3, 0)); hold = P.head("wrist.R"); an.hand(P, "R", hold.lerp(Vector((-.25, -.26-dd, .98+.01*math.sin(t*9))), .85), (-.8, .5, -.5), Vector((0, -.9, -.3)), 60, thumb=30); P.key(f)
        gh = Wm@an.grip(P, "R"); xd = -1.75+.55+v*(t+.05)-.28*ss(1.2, 2.6, t); neck = dog.pose(f, Vector((xd, -.42, 0)), t, look=62*ss(1.0, 1.6, t)*(1-ss(3.4, 4.2, t)), lift=16*ss(1.0, 1.6, t)); PR.lead(f, gh, neck)
        cx = 26-11.5*t; car.location = (cx, -2.15, 0); car.rotation_euler[2] = math.pi; car.keyframe_insert("location", frame=f)
        for w in car["wheels"]: o = bpy.data.objects[w]; o.rotation_euler[1] = -(cx/.31); o.keyframe_insert("rotation_euler", frame=f)
    an.blink(A["body"].data.shape_keys.key_blocks, 50); smile(A, n, .3)
    m, nt, b = M.new("tarmac"); g = M.N(nt, 'ShaderNodeNewGeometry'); n1 = M.noise(nt, 120, 3, g.outputs[0]); n2 = M.noise(nt, .8, 4, g.outputs[0]); nt.links.new(M.mix(nt, M.mix(nt, (.16, .155, .145), (.24, .23, .21), n1.outputs[0]), (.27, .24, .19), M.ramp(nt, n2.outputs[0], [(.45, (0,)*3), (.7, (.7,)*3)])), b.inputs['Base Color']); nt.links.new(M.bump(nt, n1.outputs[0], .4, .004), b.inputs['Normal']); b.inputs['Roughness'].default_value = .85
    PR.mesh("Lane", [(x, y, .012+.02*(1-abs(k-1))) for x in np.linspace(-60, 90, 60) for k, y in enumerate((-3.6, -1.6, .75))], [(3*i+j, 3*i+3+j, 3*i+4+j, 3*i+1+j) for i in range(59) for j in range(2)], m)
    S.drywall((-9, 1.75, 0), (13, 1.75, 0), .92, 4); S.drywall((13, 1.75, 0), (46, 1.9, 0), .92, 5)
    Q = rng.uniform((-9, .72), (24, 3.4), (22000, 2)); Q = Q[(np.abs(Q[:,1]-1.75) > .24)]; V.scatter("Verge", [V.grass(i, .20) for i in range(6)], Z(Q), (.6, 1.25), 3); Q = rng.uniform((-9, .95), (18, 1.5), (420, 2)); V.scatter("VergeBells", [V.bluebell(i) for i in range(5)], Z(Q), (.8, 1.2), 4); Q = rng.uniform((-9, .8), (18, 1.55), (500, 2)); V.scatter("VergeDaisy", [V.daisy(i, H=.16) for i in range(4)], Z(Q), (.8, 1.3), 5); Q = rng.uniform((-3, -7), (14, -3.55), (9000, 2)); V.scatter("Near", [V.grass(i, .20) for i in range(6)], Z(Q), (.6, 1.2), 6)
    PR.fingerpost((.30, 1.22, 0))
    if not os.environ.get("LITE"):
        GX, GY = np.meshgrid(np.arange(-46, 95, 5.6), np.arange(7.5, 78, 5.6)); T = np.stack([GX.ravel(), GY.ravel()], 1)+rng.normal(size=(GX.size, 2))*.8; near = T[:,1] < 20; old, V.STATIC = V.STATIC, True; V.scatter("WoodNear", [V.tree("oak", 10+i, 20000) for i in range(4)], Z(T[near]), (.95, 1.25), 7, amp=0, tilt=.03); V.scatter("WoodFar", [V.tree("oak", 20+i, 2600, lsize=2.5) for i in range(5)], Z(T[~near]), (.95, 1.25), 8, amp=0, tilt=.03); V.STATIC = old
        U = np.stack([rng.uniform(-40, 80, 170), rng.uniform(3.6, 7.5, 170)], 1); V.scatter("Scrub", [V.shrub(i, "hedge", .8, 1500) for i in range(5)], Z(U), (.7, 1.3), 9, amp=.02)
    S.country(); S.tower((60, S.HILL[1]-14, float(S.height(60, S.HILL[1]-14))-1), 2.0)
    cam = S.camera((0, -8, 1), (0, 0, 1), 74, 3.2, 8)
    for f in range(1, n+1+X): t = (f-1)/24; u = ease((t-3.0)/3.6); x = -1.45+v*t*.92; c = Vector((x+.2, -8.6-1.5*u, 1.12+12.2*u)); tg = Vector((x+.25, .1, 1.12)).lerp(Vector((x+2.5, 34, 10.5)), u); S.keycam(cam, f, c, tg, focus=8.6+30*u)
    sk = S.sky("morning"); S.aim_sun(sk, 205, 38); S.haze(1100, (.76, .83, .88), .72); return {}

# ---------------------------------------------------------------- 11 the pilot looks down
def s11(n):
    S.terrain(); ss, ease = an.ss, an.ease; H = 165.; B = PR.balloon(); A = ch.build(cast.IMOGEN); P = an.Pose(A["rig"]); R0 = Vector((0, -46, H)); fl = B["flame"]
    for f in range(1, n+1+X):
        t = (f-1)/24; bk = Matrix.Translation(R0+Vector((.30*t, .22*t, .10*math.sin(t*.9))))@Matrix.Rotation(.012*math.sin(t*1.1), 4, 'X')@Matrix.Rotation(.014*math.sin(t*.8+1), 4, 'Y'); keyob(B["root"], f, bk)
        burn = 1-ss(1.35, 1.5, t); lean = ease((t-1.9)/1.3); still = ss(3.2, 3.6, t); Wm = bk@Matrix.Translation((.04, .16-.02*lean, .10))@Matrix.Rotation(math.pi, 4, 'Z'); keyob(A["rig"], f, Wm)
        I = (Matrix.Translation((.04, .16-.02*lean, .10))@Matrix.Rotation(math.pi, 4, 'Z')).inverted(); an.stand(P, lean=2+22*lean, breath=math.sin(t*1.5)*(1-.7*still), feet=.7)
        cord = Vector((.10, .02, 2.02)); rim = lambda x: Vector((x, .565, 1.20)); dn = Vector((0, 0, -1))
        r = (cord if burn > .5 else cord).lerp(rim(.36), ease((t-1.45)/.9)); an.hand(P, "R", I@(r+Vector((.02, -.09, -.03 if t < 1.5 else .05))), (-.8, .5, -.4), (0, -.3, 1) if t < 1.55 else (.1, -.95, -.25), 52-22*lean, thumb=20, normal=None if t < 1.9 else dn)
        an.hand(P, "L", I@(rim(-.30)+Vector((-.01, -.10, .045))), (.8, .5, -.4), (-.1, -.95, -.25), 30, thumb=16, normal=dn)
        an.head_look(P, yaw=-26*(1-lean)-10*lean, pitch=-20*burn*(1-lean)+20*lean, eyes=(3, 6*lean)); P.key(f)
        fl.scale = (1, 1, max(.001, burn*(1+.14*math.sin(f*2.7)))); fl.keyframe_insert("scale", frame=f); B["light"].data.energy = 260*burn*(1+.2*math.sin(f*2.7)); B["light"].data.keyframe_insert("energy", frame=f)
    expr(A, n, eyebrows_left_up=[(1, .1), (66, .1), (84, .8), (n, .9)], eyebrows_right_up=[(1, .1), (66, .1), (84, .8), (n, .9)], mouth_open=[(1, 0), (74, 0), (92, .22), (n, .2)]); an.blink(A["body"].data.shape_keys.key_blocks, 46); an.blink(A["body"].data.shape_keys.key_blocks, 70)
    cam = S.camera((0, 0, 1), (0, 1, 1), 34, 5.6, 3)
    for f in range(1, n+1+X):
        t = (f-1)/24; o = R0+Vector((.30*t, .22*t, 0)); u = ease((t-2.6)/3.2); a = math.radians(142-164*u); rr = 3.7-2.05*u; c = o+Vector((rr*math.sin(a)+.25*u, .05-rr*math.cos(a)*(.85+.15*u)+.25*(1-u), 1.80+.77*u+.25*math.sin(math.pi*u))); tg = (o+Vector((0, .25, 1.72))).lerp(o+Vector((-.25, 3.2, -1.5)), u); S.keycam(cam, f, c, tg, focus=(o+Vector((.05, .3, 1.75))-c).length+6*ss(4.4, 5.8, t))
    if not os.environ.get("LITE"):      # the wood from the air, its secret still below the frame edge
        V.STATIC = True; rng = np.random.default_rng(4); GX, GY = np.meshgrid(np.arange(-190, 190, 6.0), np.arange(-70, 330, 6.0)); T = np.stack([GX.ravel(), GY.ravel()], 1)+rng.normal(size=(GX.size, 2))*.6; q = (T[:,0]/170)**2+((T[:,1]-150)/150)**2 < 1+.12*np.sin(np.arctan2(T[:,0], T[:,1]-150)*5); T = T[q & ~S.inside(T-np.array([0, 60]), S.heart()*1.075)]; V.scatter("Oaks", [V.tree("oak", 20+i, 2600, lsize=2.5) for i in range(5)], Z(T, 0)+np.column_stack([np.zeros((len(T), 2)), S.height(T[:,0], T[:,1])]), (.85, 1.15), 8, amp=0, tilt=.03)
        S.country()
    S.tower((14, S.HILL[1]-14, float(S.height(14, S.HILL[1]-14))-1), 2.0); sk = S.sky("golden"); S.aim_sun(sk, 78, 20); sk['sun'].data.energy = 6.5; S.haze(2600, (.86, .77, .66), .62); return {}

# ---------------------------------------------------------------- 11a the balloon over the valley at first light
def s11a(n):
    S.terrain(); ss, ease = an.ss, an.ease; B = PR.balloon(); fl = B["flame"]; A = ch.build(cast.IMOGEN); P = an.Pose(A["rig"]); N = n+X
    for f in range(1, N+1):
        t = (f-1)/24; bk = Matrix.Translation(Vector((9-2.6*t, 62-6.0*t, 71+.5*t+.15*math.sin(t*.9))))@Matrix.Rotation(.45+.05*t, 4, 'Z')@Matrix.Rotation(.012*math.sin(t*1.1), 4, 'X'); keyob(B["root"], f, bk); LM = Matrix.Translation((.04, .16, .10))@Matrix.Rotation(math.pi*.9, 4, 'Z'); keyob(A["rig"], f, bk@LM); I = LM.inverted()
        an.stand(P, lean=2, breath=math.sin(t*1.5), feet=.7); an.hand(P, "R", I@Vector((.12, -.07, 1.99)), (-.8, .5, -.4), (0, -.3, 1), 52, thumb=20); an.rest_arm(P, "L", fwd=.03, out=.05, bend=.2); an.head_look(P, yaw=10, pitch=-8); P.key(f)
        burn = ss(.5, .62, t)*(1-ss(2.1, 2.3, t)); fl.scale = (1.3, 1.3, max(.001, 1.4*burn*(1+.14*math.sin(f*2.7)))); fl.keyframe_insert("scale", frame=f); B["light"].data.energy = 5200*burn*(1+.2*math.sin(f*2.7)); B["light"].data.keyframe_insert("energy", frame=f)
    if not os.environ.get("LITE"):
        rng = np.random.default_rng(4); Xg, Yg = np.meshgrid(np.arange(-150, 150, 6.0), np.arange(90, 330, 6.0)); T = np.stack([Xg.ravel(), Yg.ravel()], 1)+rng.normal(size=(Xg.size, 2))*.6; q = (T[:,0]/150)**2+((T[:,1]-205)/112)**2 < 1+.12*np.sin(np.arctan2(T[:,0], T[:,1]-205)*5); T = T[q]; V.STATIC = True; V.scatter("Oaks", [V.tree("oak", 20+i, 2600, lsize=2.5) for i in range(5)], Z(T, 0)+np.column_stack([np.zeros((len(T), 2)), S.height(T[:,0], T[:,1])]), (.85, 1.15), 8, amp=0, tilt=.03); S.country()
    S.tower((14, S.HILL[1]-14, float(S.height(14, S.HILL[1]-14))-1), 2.0); cam = S.camera((0, 0, 70), (0, 60, 80), 30)
    for f in range(1, N+1): u = ss(-1.2, 5.0, (f-1)/24); c = Vector((-7+4*u, 8+5*u, 70.5+2*u)); S.keycam(cam, f, c, (6.0-6.5*u, 62, 77.5+2.5*u))
    sk = S.sky("golden"); S.aim_sun(sk, 236, 17); sk['sun'].data.energy = 6.8; S.haze(1500, (.92, .80, .68), .70); return {}

# ---------------------------------------------------------------- 12 the heart, and where its point leads
def s12(n):
    V.STATIC = True
    S.heart_garden((0, 0), detail=.5, near_r=3, carpet=True); S.bench((0, 0, 0), math.pi); S.country(); S.tower((6, S.HILL[1]-8, float(S.height(6, S.HILL[1]-8))-1), 2.2)
    cam = S.camera((0, 0, 150), (0, 1, 0), 23)
    for f in range(1, n+1+X):
        t = (f-1)/24; a = an.ease((t-4.3)/6.1); d = .5*an.ss(0, 5, t)
        pitchcam(cam, f, (0, 5-1.5*d-(130 if WIDE else 112)*a, 158-9*t*.35*(1-a)-(56 if WIDE else 46)*a), (73 if WIDE else 79.5)*a, 180*(1-an.ease((t-2.0)/5.2)), lens=21+10*(1-a) if WIDE else None)      # first the heart the right way up, then we turn and lift to where its point is aimed
    B = PR.balloon(); B["flame"].hide_render = True; B["light"].hide_render = True; [setattr(c, "visible_shadow", False) for c in B["root"].children]      # no stray dark disc on the wood; we look down past the balloon: it drifts off the heart like a lid being lifted
    for f in range(1, n+1+X): t = (f-1)/24; k = an.ss(-.6, 5.4, t); keyob(B["root"], f, Matrix.Translation((3-86*k, 7+34*k, 104-6*k))@Matrix.Rotation(.25*t, 4, 'Z')@Matrix.Rotation(.02*math.sin(t), 4, 'X'))
    sk = S.sky("golden"); az, el = -62, 32; S.aim_sun(sk, az, el); sk['sun'].data.color = (1, .80, .52); sk['sun'].data.energy = 5.6
    # a cloud's shadow slides away: soft-edged sheet between sun and wood, never seen by the camera
    m, nt, b = M.new("cloudshadow"); out = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tc = M.N(nt, 'ShaderNodeTexCoord'); ln = M.N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); nt.links.new(tc.outputs['Object'], ln.inputs[0]); nz = M.noise(nt, .012, 4, tc.outputs['Object'])
    r = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); nt.links.new(nz.outputs[0], r.inputs[0]); r.inputs[1].default_value = 90; nt.links.new(ln.outputs['Value'], r.inputs[2]); mr = M.N(nt, 'ShaderNodeMapRange'); nt.links.new(r.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 150; mr.inputs[2].default_value = 205; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1
    tr = M.N(nt, 'ShaderNodeBsdfTransparent'); nt.links.new(M.mix(nt, (.10, .10, .13), (1, 1, 1), mr.outputs[0]), tr.inputs[0]); nt.links.new(tr.outputs[0], out.inputs[0]); m["hz"] = 1
    me = bpy.data.meshes.new("cloud"); me.from_pydata([(-330, -330, 0), (330, -330, 0), (330, 330, 0), (-330, 330, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); c = S.obj("CloudShadow", me); c.visible_camera = c.visible_diffuse = c.visible_glossy = False
    e, a_ = math.radians(el), math.radians(az); h = 420; off = Vector((math.sin(a_)*h/math.tan(e), math.cos(a_)*h/math.tan(e), h))
    for f in range(1, n+1+X, 4): k = an.ss(.4, 5.6, (f-1)/24); c.location = off+Vector((20+330*k, 5-60*k, 0)); c.keyframe_insert("location", frame=f)
    S.haze(3600, (.84, .76, .66), .6); return {}

# ---------------------------------------------------------------- 14 it was never empty
def s14(n):
    from scenes.test_scene import tuck_hem
    V.STATIC = True; ss, ease = an.ss, an.ease; C = ch.build(cast.CLARA); hat = [o for o in C["parts"] if o.name.endswith(("_hat", "_ribbon"))]
    for o in hat: o.parent = None
    for o in list(bpy.data.objects):
        if o.name.startswith("Clara") and o not in hat: bpy.data.objects.remove(o)
    lo = min(v.co.z for o in hat for v in o.data.vertices); print("hat low", round(lo, 3))
    for o in hat: o.matrix_world = Matrix.Translation((-.47, .015, .468-lo))@Matrix.Rotation(.5, 4, 'Z')
    A = ch.build(cast.ARTHUR_OLD); P = an.Pose(A["rig"]); W = wm(.30, -.02, 180); I = W.inverted(); D = W.to_3x3().inverted(); A["rig"].matrix_world = W; S.bench((0, 0, 0), math.pi)
    for f in range(1, n+1+X):
        t = (f-1)/24; k = ease((t-.25)/1.35); an.sit(P, breath=math.sin(t*1.35)); lap = P.head("wrist.L").copy(); tgt = I@Vector((-.075, .035, .492)); up = Vector((0, 0, .09*math.sin(math.pi*k)))
        an.hand(P, "L", lap.lerp(tgt, k)+up, (1., .7, -.2), Vector((-.55, -.85, -.42)).lerp(D@Vector((-.72, .66, -.10)), k), 18-8*k, thumb=12, normal=Vector((-.2, .1, -1)), twist=20*k)
        an.head_look(P, yaw=20*k-9*ss(2.6, 4.2, t), pitch=2+13*k-14*ss(2.6, 4.2, t), roll=3*k, eyes=(6*k, 5*k)); P.key(f)
    tuck_hem(A); smile(A, n, .8, ((1, .35), (40, .5), (72, 1)), .28); expr(A, n, eyebrows_left_inner_up=[(1, .4), (60, .5)], eyebrows_right_inner_up=[(1, .4), (60, .5)]); an.blink(A["body"].data.shape_keys.key_blocks, 22, .1); an.blink(A["body"].data.shape_keys.key_blocks, 66, .1)
    S.heart_garden((0, 0), detail=1.15, near_r=13, carpet=.25, even=True)
    cm = bpy.data.materials.get("carpet")      # the far-view flower colour fades in as the camera climbs
    if cm: nt = cm.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr = M.N(nt, 'ShaderNodeBsdfTransparent'); mx = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); mx.name = "climb"
    rng = np.random.default_rng(14); pm = M.simple("petal", (1., .80, .22), .5)
    for i in range(110):
        L = rng.uniform(.014, .024); o = PR.mesh("Petal", [(L*.55*math.cos(b)*(1-.25*math.sin(b)), L*math.sin(b), .25*L*math.sin(b)**2) for b in np.linspace(0, 6.283, 10, endpoint=False)]+[(0, 0, 0)], [(j, (j+1) % 10, 10) for j in range(10)], pm); a, r = rng.uniform(math.pi*.9, math.pi*2.1), rng.uniform(1.3, 6.5); p0 = Vector((r*math.cos(a), r*math.sin(a), rng.uniform(.2, .6))); t0 = rng.uniform(-.6, 3.2); sp = rng.uniform(.5, 1.5); w = rng.uniform(1, 3, 3); q = rng.uniform(0, 6, 3)
        for f in range(1, n+1+X, 4): t = max(0, (f-1)/24-t0); o.location = p0+Vector((.35*t+.22*(math.sin(w[0]*t+q[0])-math.sin(q[0])), .10*t+.22*(math.sin(w[1]*t+q[1])-math.sin(q[1])), sp*t*t*.35/(1+.12*t))); o.rotation_euler = (w[0]*t+q[0], w[1]*t+q[1], w[2]*t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    cam = S.camera((0, 2, 1), (0, 0, 1), 40, 4, 2)
    for f in range(1, n+1+X):
        t = (f-1)/24; u = ease((t-2.2)/9.9); z = 1.62*math.exp(u*math.log((120 if WIDE else 168)/1.62)); el = math.radians(17+53*ss(0, .75, u)); tg = Vector((-.06, 0, .80)).lerp(Vector((0, 8, 0)), ss(.35, 1, u)); d = (z-tg.z)/math.sin(el)
        if cm: q = cm.node_tree.nodes["climb"].inputs[0]; q.default_value = ss(9, 62, z) if WIDE else ss(18, 125, z); q.keyframe_insert("default_value", frame=f)
        S.keycam(cam, f, tg+Vector((0, d*math.cos(el), d*math.sin(el))), tg, focus=max(.5, d-.05), lens=40-14*ss(.1, .9, u))
    S.country(); goldlight(-62, 27); return {}

# ================================================================ five extra scenes of the two-minute 16:9 cut
def dots(name, P, r, col, e):
    """many small glowing points as one mesh (stars)"""
    vv, ff = [], []
    for p, q in zip(P, r):
        o = len(vv); vv += [(p[0]+q*a, p[1]+q*b, p[2]+q*c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; ff += [(o+a, o+b, o+c) for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    o = PR.mesh(name, vv, ff, glow(name, col, e), smooth=False); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def glow(name, col, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = e; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs[0]); m["hz"] = 1; return m
def skygrad(stops, strength=1.):
    """painted night sky: stops = [(height 0..1, colour)]"""
    w = bpy.data.worlds.new("Night"); bpy.context.scene.world = w; nt = w.node_tree; bg = nt.nodes["Background"]; tc = M.N(nt, 'ShaderNodeTexCoord'); sp = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(M.ramp(nt, sp.outputs[2], stops), bg.inputs[0]); bg.inputs[1].default_value = strength
def sunlamp(az, el, e, col, ang=1.): l = bpy.data.lights.new("Sun", 'SUN'); l.energy = e; l.color = col; l.angle = math.radians(ang); o = S.link(bpy.data.objects.new("Sun", l)); a, q = math.radians(az), math.radians(el); o.rotation_euler = Vector((math.sin(a)*math.cos(q), math.cos(a)*math.cos(q), math.sin(q))).to_track_quat('Z', 'Y').to_euler(); return o
def petals(n, k, box, seed=5):
    rng = np.random.default_rng(seed); pm = M.simple("blossom", (.95, .55, .66), .5); fa = [(j, (j+1) % 8, 8) for j in range(8)]
    for i in range(k):
        L = rng.uniform(.016, .028); o = PR.mesh("Petal", [(L*.6*math.cos(b), L*math.sin(b), .3*L*math.sin(b)**2) for b in np.linspace(0, 6.283, 8, endpoint=False)]+[(0, 0, 0)], fa, pm); p = np.array([rng.uniform(a, b) for a, b in box]); v = rng.uniform(.35, .7); w = rng.uniform(1, 3, 3); q = rng.uniform(0, 6, 3)
        for f in range(1, n+1+X, 4): t = (f-1)/24; o.location = (p[0]+.25*t+.2*math.sin(w[0]*t+q[0]), p[1]+.2*math.sin(w[1]*t+q[1]), p[2]-v*t); o.rotation_euler = (w[0]*t*1.5+q[0], w[1]*t*1.5+q[1], w[2]*t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
def avenue(rng, first=-7):
    """the blossom avenue: theirs in n1, his in n5"""
    S.terrain(); m, nt, b = M.new("lane"); g = M.N(nt, 'ShaderNodeNewGeometry'); nt.links.new(M.mix(nt, M.image(nt, "stone_pathway_col.jpg", M.scaled(nt, g.outputs[0], .55)), (1.35, 1.26, 1.04), 1., 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; PR.mesh("Path", [(-1.45, -14, .012), (1.45, -14, .012), (1.45, 60, .012), (-1.45, 60, .012)], [(0, 1, 2, 3)], m, smooth=False)
    y = np.arange(first, 58, 4.3); T = np.concatenate([np.stack([sg*(4.3+rng.uniform(-.3, .3, len(y))), y+rng.uniform(-.4, .4, len(y))], 1) for sg in (-1, 1)]); T2 = np.concatenate([np.stack([sg*(9.5+rng.uniform(-.8, .8, len(y))), y+2+rng.uniform(-.8, .8, len(y))], 1) for sg in (-1, 1)]); old, V.STATIC = V.STATIC, True; V.scatter("Cherries", [V.tree("blossom", 5+i, 46000) for i in range(3)], Z(np.concatenate([T, T2])), (1.25, 1.55), 3, amp=0, tilt=.03); V.STATIC = old
    P = np.concatenate([rng.uniform((-9, -9), (9, 12), (52000, 2)), rng.uniform((-9, 12), (9, 45), (30000, 2))]); P = P[np.abs(P[:,0]) > 1.42+.08*rng.random(len(P))]; V.scatter("G", [V.grass(i, .14) for i in range(6)], Z(P), (.6, 1.2), 3); Pw = feather(rng, -9, 9, -9, 12, 90, 5, 12); V.scatter("Gw", [V.grass(i, .14) for i in range(6)], Z(Pw), (.6, 1.2), 4)
    P = rng.uniform((-3.6, -8), (3.6, 34), (9000, 2)); P = P[(np.abs(P[:,0]) > 1.6) & (rng.random(len(P)) < np.exp(-(np.abs(P[:,0])-1.6)/.9))]; V.scatter("Daff", [V.daffodil(i, i < 4) for i in range(8)], Z(P), (.85, 1.2), 5, amp=.10); P = rng.uniform((-8, -8), (8, 30), (1800, 2)); P = P[np.abs(P[:,0]) > 1.6]; V.scatter("Bells", [V.bluebell(i) for i in range(4)]+[V.daisy(i, H=.16) for i in range(4)], Z(P), (.8, 1.25), 6)
    pm = M.simple("fallen", (.93, .58, .68), .6); vv, ff = [], []      # petals already on the stones
    for x, y_, a, r in zip(np.where(rng.random(5200) < .5, -1, 1)*(1.5-1.3*rng.random(5200)**1.5), rng.uniform(-9, 30, 5200), rng.uniform(0, 6.28, 5200), rng.uniform(.010, .019, 5200)): o = len(vv); vv += [(x+r*math.cos(a+q)*(1 if j % 2 else .6), y_+r*math.sin(a+q)*(1 if j % 2 else .6), .0165) for j, q in enumerate(np.linspace(0, 6.283, 6, endpoint=False))]; ff.append(tuple(range(o, o+6)))
    PR.mesh("Fallen", vv, ff, pm, smooth=False)
def avenuelight(el): sk = S.sky("golden"); S.aim_sun(sk, 4, el); sk['sun'].data.energy = 7.5; sk['sun'].data.color = (1, .82, .58); sk['bg'].inputs[1].default_value = 1.9; S.country(); S.haze(420, (.98, .84, .72), .80, start=14); return sk
def shaft(who, el, k=1.):
    """a clear ray of evening sun down the lane: only the walkers stand in its way"""
    o = sunlamp(3, el, 5.5*k, (1, .76, .46), .8); a = bpy.data.collections.new("Lit"); b = bpy.data.collections.new("Block")
    for q in [bpy.data.objects["Path"], bpy.data.objects["Fallen"]]+[w for w in who if w.type == 'MESH']: a.objects.link(q)
    for q in who:
        if q.type in ('MESH', 'CURVES'): b.objects.link(q)
    o.light_linking.receiver_collection = a; o.light_linking.blocker_collection = b
def fill(cam, e):
    """soft bounce that travels with the camera, so faces against the sun can be read"""
    l = bpy.data.lights.new("Fill", 'AREA'); l.shape = 'DISK'; l.size = 2.6; l.energy = e; l.color = (1, .90, .80); o = S.link(bpy.data.objects.new("Fill", l)); o.parent = cam; o.location = (-.9, 1.0, .3); o.visible_camera = False
def pair(A, C, n, y0, step=.43, T=.64, look=1.):
    """two walkers in step, hand in hand, coming down the path towards -Y; returns metres walked per second"""
    PA, PC = an.Pose(A["rig"]), an.Pose(C["rig"]); WA, WC = an.Walk(PA, step=step, T=T, stoop=5), an.Walk(PC, step=step, T=T, stoop=3); MA, MC = Matrix.Translation((-.31, y0, 0)), Matrix.Translation((.31, y0, 0)); A["rig"].matrix_world = MA; C["rig"].matrix_world = MC; ss = an.ss
    for f in range(1, n+1+X):
        t = (f-1)/24; k = ss(.7, 1.5, t)*(1-ss(3.9, 4.8, t))*look; h = .82+.012*math.sin(2*math.pi*t/T)
        d = WA.pose(t+.2, look=(34*k, 2*k), eyes=(8*k, 0)); an.hand(PA, "L", Vector((.298, -d+.035+.07*math.sin(math.pi*t/T), h+.02)), (.6, .8, -.3), (.18, -.25, -1), 30, thumb=20, twist=0); PA.key(f)
        d = WC.pose(t+.2, look=(-40*k, -7*k), eyes=(-8*k, -4*k)); an.hand(PC, "R", Vector((-.298, -d+.005+.07*math.sin(math.pi*t/T), h+.02)), (-.6, .8, -.3), (-.18, -.25, -1), 30, thumb=20, twist=0); PC.key(f)
    return step/T
def sn1(n):
    rng = np.random.default_rng(71); A, C = ch.build(cast.ARTHUR), ch.build(cast.CLARA); avenue(rng); v = pair(A, C, n, 3.2); smile(A, n, .9, ((1, .45), (30, 1), (n, 1))); smile(C, n, 1., ((1, .5), (26, 1), (n, 1))); [an.blink(c["body"].data.shape_keys.key_blocks, f) for c, f in ((A, 20), (C, 44), (A, 78), (C, 100))]; petals(n, 260, ((-4, 4), (-6, 12), (.6, 5.5)))
    cam = S.camera((0, -4, 1.4), (0, 0, 1.2), 42, 2.8, 5)
    for f in range(1, n+1+X): t = (f-1)/24; y = 3.2-v*(t+.2-.62*.64); u = an.ss(-.6, 5.4, t); c = Vector((.95-.75*u, y-4.9+1.2*u, .75+.62*u)); S.keycam(cam, f, c, (0, y, 1.10+.16*u), focus=(Vector((0, y, 1.4))-c).length)
    avenuelight(20); shaft([o for o in bpy.data.objects if o.name.startswith(("Clara", "Arthur"))], 30, .7); fill(cam, 110); return dict(exposure=.35)
def sn5(n):
    rng = np.random.default_rng(71); A, C = ch.build(cast.ARTHUR_OLD), ch.build(cast.CLARA); avenue(rng, 1.8); v = pair(A, C, n, 3.2, step=.36, T=.72, look=.0)
    her = [o for o in bpy.data.objects if o.name.startswith("Clara") and o.type != 'ARMATURE']
    for o in her: o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False      # only her shadow walks with him
    smile(A, n, .6, ((1, .4), (n, 1)), .2); [an.blink(A["body"].data.shape_keys.key_blocks, f, .05) for f in (22, 70)]; petals(n, 220, ((-4, 4), (-7, 11), (.6, 5.5)), 8)
    cam = S.camera((0, -4, 1.4), (0, 0, 1.2), 34, 5.6, 5)
    for f in range(1, n+1+X): t = (f-1)/24; y = 3.2-v*(t+.2-.62*.72); u = an.ease((t-.7)/3.6); c = Vector((.10, y-6.2-.5*u, 1.35+1.15*u)); S.keycam(cam, f, c, (.12, y-1.5*u, 1.12-.62*u), focus=(Vector((0, y-.8*u, 1.3-.6*u))-c).length)
    avenuelight(24); shaft([o for o in bpy.data.objects if o.name.startswith(("Clara", "ArthurOld"))], 31); fill(cam, 100); return dict(exposure=.35)
def snowcap(lo=.35, hi=.8, col=(.80, .85, .93)):
    """snow lies on whatever faces the sky"""
    for m in bpy.data.materials:
        if not m.node_tree or m.get("hz") or m.get("nosnow"): continue
        nt = m.node_tree; o = next((q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links: continue
        src = o.inputs[0].links[0].from_socket; g = M.N(nt, 'ShaderNodeNewGeometry'); sp = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], sp.inputs[0]); mr = M.N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi
        d = M.N(nt, 'ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*col, 1); mx = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
WINTER = {"n": (13, 5, 4), "start": (.30, .25, .2), "ang": (50, 44, 42), "ratio": (.40, .50, .50), "gnarl": (.03, .11, .16, .2), "trop": (.03, .10, .08, .0), "taper": (.75, .75, .8, .85), "H": (3.9, .058), "leaf": ("oak", 2, .085, .10), "col": ("#6e4a26", "#a5794a")}
def sn2(n):
    rng = np.random.default_rng(72); S.terrain(); litter("snow", None, (.80, .84, .90), r=60); cl, cr, cw = (1.2, 7.6), .06, 9.5; S.cottage((*cl, 0), cr, w=cw, gables=1, seed=1, door="#5f8a7a"); R = Matrix.Translation((*cl, 0))@Matrix.Rotation(cr, 4, 'Z'); fr = -2.7
    PR.round_table((0, 0, 0), .42, .74); [(setattr(q, "location", (*l_, .745)), setattr(q, "rotation_euler", (0, 0, a_))) for q, l_, a_ in ((PR.mug("MugHis"), (-.17, -.10), 2.4), (PR.mug("MugHers", band="#b5654a"), (.13, -.02), .5))]; a1, a2 = [], []; PR.lathe(a1, a2, [(.001, .105), (.018, .102), (.030, .092), (.036, .080)], 20, (.13, -.02, .745)); PR.mesh("CupSnow", a1, a2, M.simple("cupsnow", (.86, .89, .95), .8))      # hers has filled with snow
    V.SPEC["oakW"] = {**V.SPEC["oak"], **WINTER}; tr = [V.tree("oakW", 40+i, 60) for i in range(4)]; S.obj("Bare", tr[0], (-6.4, 5.0, 0), .6, 1.35); S.obj("Bare2", tr[1], (9.4, 9.0, 0), 2, 1.6); V.scatter("Bares", tr, Z(np.array([(-13, 14), (-9, 20), (13, 17), (17, 12), (-18, 9), (21, 20), (6, 22), (-3, 24)], float)), (1.3, 1.9), 5, amp=0, tilt=.03); S.drywall((6.3, 9.4, 0), (30, 6.5, 0), 1.0, 12); S.drywall((-18, 9.0, 0), (-4.1, 9.6, 0), 1.0, 13)
    Q = rng.uniform((-9, 3.6), (7, 4.7), (26, 2)); Q = Q[np.abs(Q[:,0]-1.7) > .9]; V.scatter("Beds", [V.shrub(i, "lavender") for i in range(3)], Z(Q), (.5, .85), 7, amp=0)
    S.country(); snowcap()
    pl = glow("lamplight", (1, .50, .15), 2.3); x, z, ww, hh = -cw*.32, 1.45, 1.35, 1.15; go = bpy.data.objects["cot1_glass"]; gy = min(v.co.y for v in go.data.vertices if abs(v.co.x-x) < ww/2+.02 and abs(v.co.z-z) < hh/2+.02); print("glass front", gy, fr); o = PR.mesh("LitWindow", [(x-ww/2, gy-.003, z-hh/2), (x+ww/2, gy-.003, z-hh/2), (x+ww/2, gy-.003, z+hh/2), (x-ww/2, gy-.003, z+hh/2)], [(0, 1, 2, 3)], pl, smooth=False); o.matrix_world = R
    l = bpy.data.lights.new("Spill", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = ww, hh; l.energy = 95; l.color = (1, .55, .22); q = S.link(bpy.data.objects.new("Spill", l)); q.location = R@Vector((x, fr-.30, z)); q.rotation_euler = (R.to_3x3()@Vector((0, -1, -.45))).to_track_quat('-Z', 'Y').to_euler()
    H = ch.build(cast.ARTHUR)
    Ph = an.Pose(H["rig"]); sk_ = M.simple("shade", (.012, .008, .006), .9); nt = sk_.node_tree; ou = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); ge = M.N(nt, 'ShaderNodeNewGeometry'); sp = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs[0], sp.inputs[0]); gt = M.N(nt, 'ShaderNodeMath', operation='GREATER_THAN'); nt.links.new(sp.outputs[2], gt.inputs[0]); gt.inputs[1].default_value = z-hh/2+.01; tr_ = M.N(nt, 'ShaderNodeBsdfTransparent'); mx = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(tr_.outputs[0], mx.inputs[1]); bk = M.N(nt, 'ShaderNodeEmission'); bk.inputs[0].default_value = (.03, .012, .006, 1); nt.links.new(bk.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
    for q in [q for q in bpy.data.objects if q.name.startswith("Arthur") and q.type == 'MESH']:
        q.data.materials.clear(); q.data.materials.append(sk_); q.visible_shadow = False; bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .70], context='VERTS'); bm.to_mesh(q.data) if len(bm.verts) and not q.data.shape_keys else None; bm.free()
    for q in [q for q in bpy.data.objects if q.name.startswith("Arthur") and (q.type == 'CURVES' or any(w in q.name for w in ("boot", "sole")))]: q.hide_render = True
    hz_ = H["rig"].data.bones["head"]; hp = H["rig"].matrix_world@hz_.head_local; cv, cf = [], []; PR.lathe(cv, cf, [(.001, .0), (.075, .02), (.098, .08), (.104, .14), (.088, .20), (.05, .232), (.001, .24)], 24, (hp.x, hp.y-.02, hp.z)); cap = PR.mesh("ArthurCap", cv, cf, sk_); cap.visible_shadow = False; cap.parent = H["rig"]; cap.parent_type = 'BONE'; cap.parent_bone = "head"; cap.matrix_parent_inverse = (H["rig"].matrix_world@H["rig"].pose.bones["head"].matrix@Matrix.Translation((0, hz_.length, 0))).inverted()
    H["rig"].matrix_world = R@Matrix.Translation((x, gy-.0045, -.02))@Matrix.Diagonal((1, .0012, 1, 1))@Matrix.Rotation(math.radians(14), 4, 'Z')
    for f in range(1, n+1+X, 3): t = (f-1)/24; an.stand(Ph, lean=5, breath=math.sin(t*1.4)); [an.rest_arm(Ph, q_, fwd=.05, out=.05, bend=.3) for q_ in "LR"]; an.head_look(Ph, pitch=6+16*an.ss(1.2, 2.8, t)); Ph.key(f)
    fm = glow("flake", (.80, .87, 1.), .9); base = PR.mesh("Flake", [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], fm, smooth=False); fo = base; base = base.data; bpy.data.objects.remove(fo)
    for i in range(900):
        o = S.obj("Fl", base, sc=float(rng.uniform(.006, .013))); o.visible_shadow = False; p = rng.uniform((-6, -3.0, -1.5), (6, 7, 6)); v = rng.uniform(.55, .9); w, h = rng.uniform(.6, 1.6), rng.uniform(0, 6)
        for f in range(1, n+1+X, 6): t = (f-1)/24; o.location = (p[0]+.22*t+.14*math.sin(w*t+h), p[1]+.10*math.sin(w*t*1.2+h), p[2]+4-v*t if p[2] < 0 else p[2]-v*t+.8); o.keyframe_insert("location", frame=f)
    skygrad([(.0, (.050, .075, .150)), (.35, (.016, .030, .080)), (1., (.005, .010, .035))], 1.5); sunlamp(215, 40, .5, (.55, .70, 1.), 2.); S.haze(160, (.045, .070, .140), 1., start=10)
    cam = S.camera((0, -3, 1.4), (0, 0, 1.3), 38, 2.8, 3)
    for f in range(1, n+1+X, 2): u = an.ss(-.6, 4.7, (f-1)/24); c = Vector((.42-.20*u, -1.28+.24*u, 1.05+.10*u)); S.keycam(cam, f, c, Vector((-.35, 4.0, 1.30)).lerp(Vector((-.75, 4.0, 1.42)), u), focus=1.27*(1-an.ease(u*1.15-.15))+6.0*an.ease(u*1.15-.15))
    return dict(exposure=.55)
def sn3(n):
    rng = np.random.default_rng(73); S.terrain(); PR.soil(-30, -12, 30, 40, 380, amp=.03); A = ch.build(cast.ARTHUR); P = an.Pose(A["rig"]); W = an.Walk(P, step=.42, T=.66, stoop=6); v = W.step/W.T; MW = wm(-1.9, .55, 78); A["rig"].matrix_world = MW; ss, ease = an.ss, an.ease
    fr, ge = [], []; [PR.lathe(fr, ge, pr, 20) for pr in ([(.001, 0), (.062, 0), (.066, .02), (.050, .032)], [(.052, .170), (.060, .178), (.030, .215), (.012, .225), (.001, .226)])]
    for a in range(4): PR.tube(fr, ge, [(.054*math.cos(a*1.571), .054*math.sin(a*1.571), .02), (.054*math.cos(a*1.571), .054*math.sin(a*1.571), .18)], .004)
    PR.tube(fr, ge, [(.05*math.cos(q), 0, .20+.10*math.sin(q)) for q in np.linspace(0, math.pi, 12)], .0035); L = PR.mesh("Lantern", fr, ge, M.simple("lampiron", (.05, .05, .045), .4)); g1, g2 = [], []; PR.lathe(g1, g2, [(.001, .04), (.016, .05), (.020, .085), (.008, .125), (.001, .135)], 16); fl = PR.mesh("Flame", g1, g2, glow("flame", (1, .50, .14), 60)); fl.visible_shadow = False
    l = bpy.data.lights.new("LampLight", 'POINT'); l.energy = 80; l.color = (1, .55, .22); l.shadow_soft_size = .05; lo = S.link(bpy.data.objects.new("LampLight", l))
    for f in range(1, n+1+X):
        t = (f-1)/24; d = W.pose(t+.3, look=(-14*ss(1.6, 2.6, t), 6-24*ss(1.8, 3.0, t)), eyes=(-4, -4*ss(1.8, 3, t))); an.hand(P, "R", Vector((-.27, -d-.22, 1.02+.012*math.sin(t*9.5))), (-.8, .6, -.3), (0, -.75, -.5), 58, thumb=34); P.key(f); gp = MW@an.grip(P, "R"); BM = Matrix.Translation(gp-Vector((0, 0, .298)))@Matrix.Rotation(.10*math.sin(t*4.7), 4, 'Y'); keyob(L, f, BM); keyob(fl, f, BM); lo.location = BM@Vector((0, 0, .10)); lo.keyframe_insert("location", frame=f); l.energy = 80*(1+.07*math.sin(f*1.9)); l.keyframe_insert("energy", frame=f)
    smile(A, n, .5, ((1, .2), (n, 1)), .1)
    Xg, Yg = np.meshgrid(np.arange(-28, 29, 1.75), np.arange(-9, 38, 1.9)); T = np.stack([Xg.ravel(), Yg.ravel()], 1)+rng.normal(size=(Xg.size, 2))*.07; pth = np.abs(math.sin(math.radians(78))*(T[:,1]-.55)+math.cos(math.radians(78))*(T[:,0]+1.9)); T = T[(pth > .62) | (np.abs(T[:,0]) > 7)]; T = T[~((np.abs(T[:,0]-.3) < 1.3) & (T[:,1] < -.4) & (T[:,1] > -7))]; rows("Rows", T, [None]*len(T)); field_edge(rng, (-30, -12, 30, 40)); S.country(); S.tower((6, S.HILL[1]-14, float(S.height(6, S.HILL[1]-14))-1), 2.0)
    base = PR.mesh("FF", [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], glow("firefly", (1, .60, .10), 7), smooth=False); fo = base; base = base.data; bpy.data.objects.remove(fo)
    for i in range(420):      # fireflies wander among the whips, then lift until they are stars
        y = rng.uniform(-3, 26); o = S.obj("Fire", base); o.visible_shadow = o.visible_diffuse = False; p = Vector((rng.uniform(-3-.55*(y+6), 3+.55*(y+6)), y, rng.uniform(.25, 1.7))); w = rng.uniform(.7, 1.9, 3); q = rng.uniform(0, 6.28, 3); t0 = rng.uniform(.3, 2.8); up = rng.uniform(1.6, 3.6); r = rng.uniform(.010, .016)*(1+.08*max(0, y))
        for f in range(1, n+1+X, 3): t = (f-1)/24; k = max(0, t-t0); o.location = p+Vector((.35*math.sin(w[0]*t+q[0]), .3*math.sin(w[1]*t+q[1]), .18*math.sin(w[2]*t+q[2])+.42*up*k*k/(1+.25*k))); o.scale = (r*(.55+.45*math.sin(2.6*w[0]*t+q[2])),)*3; o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
    k = 800; a = rng.uniform(-1.3, 1.3, k); e = np.arcsin(rng.uniform(.10, .98, k)); D = 1400; dots("Stars", np.stack([D*np.sin(a)*np.cos(e), D*np.cos(a)*np.cos(e), D*np.sin(e)], 1), 1.0+1.7*rng.random(k)**6, (.85, .90, 1.), 7)
    skygrad([(.0, (.95, .42, .16)), (.07, (.62, .26, .24)), (.20, (.16, .13, .30)), (.5, (.030, .050, .150)), (1., (.010, .018, .070))], .62); sunlamp(205, 34, 1.5, (.60, .66, 1.), 3.); S.haze(500, (.34, .20, .24), .55, start=15)
    cam = S.camera((0, -5, 1.4), (0, 0, 1.2), 34, 2.8, 5)
    for f in range(1, n+1+X): t = (f-1)/24; x = -1.9+v*(t-.12)*.92; u = ease((t-1.6)/3.3); c = Vector((.15+.35*x, -4.7-.3*u, 1.0-.12*u)); S.keycam(cam, f, c, Vector((.25+.55*x, .6, 1.12)).lerp(Vector((.35+.5*x, 6, 5.6)), u), focus=5.2+7*u)
    return dict(exposure=.65)
def sn4(n):
    """2012: the opening valley again, and something new in its sky"""
    s01w(n); old = bpy.context.scene.camera; bpy.data.objects.remove(old); B = PR.balloon(); fl = B["flame"]; ss = an.ss
    for f in range(1, n+1+X):
        t = (f-1)/24; keyob(B["root"], f, Matrix.Translation(Vector((13.5-1.5*t, 74-1.6*t, 11.5+2.5*t+.12*t*t)))@Matrix.Rotation(.5+.06*t, 4, 'Z')@Matrix.Rotation(.02*math.sin(t*1.1), 4, 'X')); burn = ss(1.0, 1.15, t)*(1-ss(2.7, 2.9, t)); fl.scale = (1.3, 1.3, max(.001, 1.4*burn*(1+.14*math.sin(f*2.7)))); fl.keyframe_insert("scale", frame=f); B["light"].data.energy = 5200*burn*(1+.2*math.sin(f*2.7)); B["light"].data.keyframe_insert("energy", frame=f)
    cam = S.camera((0, -7, 2), (0, 20, 5), 30, 8, 24)
    for f in range(1, n+1+X): u = ss(-.8, 5.8, (f-1)/24); S.keycam(cam, f, Vector((-1.5+1.7*u, 1.5+3.0*u, 1.55+1.5*u)), Vector((1.5, 30, 6.0)).lerp(Vector((2.3, 30, 11.0)), u), focus=30)
    sun = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'); a, e = math.radians(238), math.radians(23); sun.rotation_euler = Vector((math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); sun.data.color = (1, .78, .50); sun.data.energy = 6.2; S.haze(620, (.92, .84, .76), .80, start=20); return dict(exposure=.12)

def open_ends():
    """cameras and props are keyed every few frames: run the first and last step straight on, so no shot brakes into its cut"""
    for act in bpy.data.actions:
        for fc in [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
            k = fc.keyframe_points
            if len(k) < 6 or k[-1].interpolation == 'CONSTANT' or k[1].co.x-k[0].co.x > 4.5 or k[1].co.x-k[0].co.x < 1.5: continue
            k[0].interpolation = k[-2].interpolation = 'LINEAR'; fc.extrapolation = 'LINEAR'
def setup(sc):
    global X; X = EXT.get(sc, 0)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; n = FRAMES[sc]; s.frame_start, s.frame_end = 1, n+X; s.render.fps = FPS; kw = globals()["s"+sc](n); open_ends(); return s, kw
if __name__ == "__main__":
    sc, out, rx, ry, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); fl = [int(x) for x in sys.argv[6].split(',')]; a = fl[0]; b = int(sys.argv[7]) if len(sys.argv) > 7 else a; step = int(sys.argv[8]) if len(sys.argv) > 8 else 1; t = time.time(); s, kw = setup(sc); off = kw.pop('off', 0); os.makedirs(out, exist_ok=True); S.render(rx, ry, spp, threads=int(os.environ.get("TH", 0)), **kw); print("built", round(time.time()-t, 1), flush=True)
    for f in (fl if len(fl) > 1 else range(a, b+1, step)):
        p = os.path.abspath(f"{out}/{sc}_{f:04d}.png")
        if os.path.exists(p): continue
        t = time.time(); s.frame_set(f+off); s.render.filepath = p[:-4]+".part.png"; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+".part.png", p); print("frame", sc, f, round(time.time()-t, 1), flush=True)
