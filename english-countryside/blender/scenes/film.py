"""The film, one function per scene (numbers match docs/02 and remotion/src/film.json).
usage: film.py SCENE outdir rx ry spp start end [step]     finished frames are skipped, so a run can be resumed"""
import sys, os, bpy, math, time, random, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mathutils import Vector, Matrix
from lib import sets as S, vegetation as V, materials as M, cast, characters as ch, anim as an
Z = lambda P, z=0: np.column_stack([P, np.full(len(P), z)])
FPS = 24
if os.environ.get('LITE'): V.scatter = lambda *a, **k: None; S.country = lambda *a, **k: None; S.cottage = lambda *a, **k: None     # quick pose checks without plants
FRAMES = {"01": 168, "02": 144, "12": 288}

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
    q = np.arange(-72, 73, 4.6); X, Y = np.meshgrid(q, q+60); T = np.stack([X.ravel(), Y.ravel()], 1)+rng.normal(size=(X.size, 2))*.8; off = np.abs(T[:,0]-path(T[:,1])); clear = np.hypot((T[:,0]-1)/15, (T[:,1]-YH-15)/14.5) < 1   # the empty place, wood on every side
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
    for f in range(1, n+1, 2):
        t = (f-1)/24; u = (f-1)/(n-1); y = .2+17.6*(u-.55*(u**3)/3*1.0-.0*u)/(1-.55/3); cx = .72*float(path(y))+.18*(1-u)
        ahead = y+7; c = Vector((cx, y, .62+.30*an.ss(.15, .95, u))); tg = Vector((float(path(ahead))*.85+.1*(1-u), ahead, 1.28+.02*math.sin(t)))
        ya = y+1.15+1.5*an.ss(.45, 1, u); p = Vector((cx+.12+.16*math.sin(t*1.15)+.5*(float(path(ya))-float(path(y))), ya, c.z+.20+.09*math.sin(t*1.7+.6)+.10*u))
        sd.location = p; sd.rotation_euler = (.35*math.sin(t*1.9), .30*math.sin(t*1.4+1), t*.7); sd.keyframe_insert("location", frame=f); sd.keyframe_insert("rotation_euler", frame=f); S.keycam(cam, f, c, tg, focus=(p-c).length+.9*an.ss(.5, 1, u)*6)
    sk = S.sky("morning"); S.aim_sun(sk, 14, 40); sk['bg'].inputs[1].default_value = 1.6; sk['sun'].data.energy = 9; S.haze(85, (.95, .90, .58), .85, start=7); return dict(exposure=.9)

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
    for f in range(1, n+1):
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
    P = rng.uniform((-7, -5), (7, 13), (46000, 2)); P = P[np.abs(P[:,1]-GY) > .14]; V.scatter("G", [V.grass(i, .15) for i in range(6)], Z(P), (.6, 1.15), 3); P = rng.uniform((-7, -4), (7, 14), (1900, 2)); P = P[(np.hypot(P[:,0], P[:,1]) > .6) & (np.abs(P[:,1]-GY) > .2)]
    V.scatter("F", [V.daisy(i, H=.15) for i in range(4)]+[V.daisy(i, ("#f2cf3a", "#ffe97a"), .17, "buttercup") for i in range(3)], Z(P), (.8, 1.2), 4)
    for i, (x, y, r, w, gb) in enumerate(((-26, 104, .3, 9, 1), (-9, 118, -.2, 8, 2), (10, 108, .15, 10, 1), (27, 124, -.35, 9, 2), (-20, 137, .1, 11, 2), (17, 143, -.1, 8, 1))): S.cottage((x, y, 0), r, w=w, gables=gb, seed=i+1)
    q = np.array([(-36, 112), (-17, 101), (1, 126), (19, 100), (35, 114), (-30, 128), (6, 140), (-3, 100), (26, 138), (-12, 146), (40, 132)], float); V.scatter("VillageTrees", [V.tree("oak", 60+i, 4000, lsize=2.2) for i in range(3)], Z(q), (.8, 1.2), 5, amp=0)
    S.obj("oak", V.tree("oak", 11), (-8.5, 15, 0), 1, 1.55); S.obj("cherry", V.tree("cherry", 5), (7.6, 12, 0), 0, 1.25); S.country(); S.tower((6, S.HILL[1]-14, float(S.height(6, S.HILL[1]-14))-1), 2.0)
    cam = S.camera((0, -5, 3), (0, 1, 1), 40, 4, 5)
    for f in range(1, n+1, 2): u = ease((f-1)/24/4.4); c = Vector((.95-.10*u, -6.6+3.35*u, 4.3-2.55*u)); S.keycam(cam, f, c, (.02, 3.2-2.2*u, 1.55-.02*u), focus=(Vector((0, 0, 1.6))-c).length)
    sk = S.sky("morning"); S.aim_sun(sk, 118, 34); S.haze(1000, (.74, .82, .90), .72); return {}

# ---------------------------------------------------------------- 12 the heart, and where its point leads
def s12(n):
    V.STATIC = True
    S.heart_garden((0, 0), detail=.5, near_r=3, carpet=True); S.bench((0, 0, 0), math.pi); S.country(); S.tower((6, S.HILL[1]-8, float(S.height(6, S.HILL[1]-8))-1), 2.2)
    cam = S.camera((0, 0, 150), (0, 1, 0), 23)
    for f in range(1, n+1):
        t = (f-1)/24; a = an.ease((t-4.6)/6.6); d = .5*an.ss(0, 5, t)
        pitchcam(cam, f, (0, 5-1.5*d-112*a, 158-9*t*.35*(1-a)-46*a), 79.5*a)
    sk = S.sky("golden"); az, el = -62, 32; S.aim_sun(sk, az, el); sk['sun'].data.color = (1, .80, .52); sk['sun'].data.energy = 5.6
    # a cloud's shadow slides away: soft-edged sheet between sun and wood, never seen by the camera
    m, nt, b = M.new("cloudshadow"); out = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tc = M.N(nt, 'ShaderNodeTexCoord'); ln = M.N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); nt.links.new(tc.outputs['Object'], ln.inputs[0]); nz = M.noise(nt, .012, 4, tc.outputs['Object'])
    r = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); nt.links.new(nz.outputs[0], r.inputs[0]); r.inputs[1].default_value = 90; nt.links.new(ln.outputs['Value'], r.inputs[2]); mr = M.N(nt, 'ShaderNodeMapRange'); nt.links.new(r.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 150; mr.inputs[2].default_value = 205; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1
    tr = M.N(nt, 'ShaderNodeBsdfTransparent'); nt.links.new(M.mix(nt, (.10, .10, .13), (1, 1, 1), mr.outputs[0]), tr.inputs[0]); nt.links.new(tr.outputs[0], out.inputs[0]); m["hz"] = 1
    me = bpy.data.meshes.new("cloud"); me.from_pydata([(-330, -330, 0), (330, -330, 0), (330, 330, 0), (-330, 330, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); c = S.obj("CloudShadow", me); c.visible_camera = c.visible_diffuse = c.visible_glossy = False
    e, a_ = math.radians(el), math.radians(az); h = 420; off = Vector((math.sin(a_)*h/math.tan(e), math.cos(a_)*h/math.tan(e), h))
    for f in range(1, n+1, 4): k = an.ss(.4, 5.6, (f-1)/24); c.location = off+Vector((20+330*k, 5-60*k, 0)); c.keyframe_insert("location", frame=f)
    S.haze(3600, (.84, .76, .66), .6); return {}

def setup(sc):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; n = FRAMES[sc]; s.frame_start, s.frame_end = 1, n; s.render.fps = FPS; return s, globals()["s"+sc](n)
if __name__ == "__main__":
    sc, out, rx, ry, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); fl = [int(x) for x in sys.argv[6].split(',')]; a = fl[0]; b = int(sys.argv[7]) if len(sys.argv) > 7 else a; step = int(sys.argv[8]) if len(sys.argv) > 8 else 1; t = time.time(); s, kw = setup(sc); os.makedirs(out, exist_ok=True); S.render(rx, ry, spp, threads=int(os.environ.get("TH", 0)), **kw); print("built", round(time.time()-t, 1), flush=True)
    for f in (fl if len(fl) > 1 else range(a, b+1, step)):
        p = os.path.abspath(f"{out}/{sc}_{f:04d}.png")
        if os.path.exists(p): continue
        t = time.time(); s.frame_set(f); s.render.filepath = p[:-4]+".part.png"; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+".part.png", p); print("frame", sc, f, round(time.time()-t, 1), flush=True)
