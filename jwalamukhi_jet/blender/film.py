"""Every shot of the film, rendered to linear pictures with depth plus a note of the camera and effects for sim/comp.py. Resumable.
usage: film.py <outdir> <shot,shot|all> w h spp step threads [first last]      MTN = mountain file; frames count at 30 fps from the shot's start"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *
from terrain import mountain, bombs, firelight, chain, CHAIN
import jumbo, sets, airport, time, json
from jumbo import skin
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
lerp = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
def wob(t, s, a): return a * (math.sin(t * 2.1 + s) + .6 * math.sin(t * 3.7 + 2 * s) + .35 * math.sin(t * 6.1 + 3 * s)) / 1.95
MOON = (.62, -.72, .55); HD = 142.3; Fw = Vector((math.cos(math.radians(HD)), math.sin(math.radians(HD)), 0)); Rt = Vector((Fw.y, -Fw.x, 0))
NIGHT = dict(moon=MOON, mcol=[.62, .78, 1.05], sky=[.030, .048, .095], hcol=[.018, .030, .060]); ASH = dict(moon=MOON, mcol=[.46, .43, .46], sky=[.026, .027, .036], hcol=[.018, .017, .021], haze=2600.)
SEA = dict(z0=620., th=1150., tint=[1, 1, 1], dens=1.); MURK = dict(z0=2600., th=3400., tint=[.66, .55, .48], dens=.30)
class Film:
    def __init__(f, w, h, spp, th): f.a = (w, h, spp, th)
    def start(f, exposure=.0, sky_=None):
        reset(); f.s = setup_render(*f.a[:3], exposure, f.a[3]); f.s.cycles.transparent_max_bounces = 16; f.S = coll("SET"); world(**(sky_ or {})); c = look_cam((0, 0, 0), (1, 0, 0), 50); f.cam = c; v = f.s.view_layers[0]; v.use_pass_z = True; r = f.s.render; r.use_persistent_data = True; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; f.fx = dict(exposure=.75, lights=NIGHT, clouds=None, chain=False); f.key = []; f.people = None; f.eng = []; f.fan = 0.
    def lamp(f, off, e, c, sz, to=(0, 0, 0), link=None, root=None):
        l = bpy.data.lights.new("key", 'AREA'); l.energy = e; l.color = c; l.size = sz; o = bpy.data.objects.new("key", l); f.S.objects.link(o); o.location = off; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(off) - Vector(to)).to_track_quat('Z', 'Y'); o.visible_camera = False; o.visible_glossy = False
        if link: o.light_linking.receiver_collection = bpy.data.collections[link]
        if root: o.parent = root
        return l
    def jet(f, side=-1, key=1., gear=False, lights=False, warm=1.):
        f.root, C, f.m, f.engs = jumbo.build(); f.C = C
        if gear: jumbo.gear(C, f.m, f.root)
        if lights: jumbo.landing_lights(C, f.root)
        for off, en, c, sz in (((45, side * 85, 38), 3.4e5, (.80, .88, 1), 45), ((60, side * 50, -14), 1.1e5 * warm, (1, .86, .68), 40), ((-70, -side * 60, 45), 3.2e5, (.62, .76, 1), 30)): f.lamp(off, en * key * .24, c, sz, link='JUMBO', root=f.root)
        f.ex = [jumbo.exhaust(C, e, i) for i, e in enumerate(f.engs)]; f.power([0] * 4, [0] * 4, 0, 0)
    def power(f, flame, glow, t, spin=None):
        for i, s in enumerate(f.ex): s(flame[i], glow[i], t)
        f.m['burn'].node_tree.nodes["BURN"].outputs[0].default_value = 2. + 14 * max(flame)
        if spin is not None:
            for i, e in enumerate(f.engs): q = next(c for c in e.children if c.name.startswith("FAN")); q.rotation_mode = 'XYZ'; q.rotation_euler.x = spin if not isinstance(spin, (list, tuple)) else spin[i]
    def fly(f, P, hd, pitch=0., roll=0.): place(f.root, Vector(P), hd, pitch, roll); bpy.context.view_layer.update(); f.M = f.root.matrix_world.copy(); return f.M
    def look(f, pos, to, fov, rel=True, roll=0.):
        if rel: pos, to = f.M @ Vector(pos), f.M @ Vector(to); up = f.M.to_3x3() @ Vector((0, 0, 1)) if rel == 2 else Vector((0, 0, 1))
        else: pos, to = Vector(pos), Vector(to); up = Vector((0, 0, 1))
        z = (pos - to).normalized(); x = up.cross(z).normalized(); y = z.cross(x); R = Matrix((x, y, z)).transposed() @ Matrix.Rotation(math.radians(roll), 3, 'Z'); f.cam.rotation_mode = 'QUATERNION'; f.cam.location = pos; f.cam.rotation_quaternion = R.to_quaternion(); f.cam.data.angle = math.radians(fov); f.cp, f.R, f.fov = pos, R, fov
    def meta(f): return dict(f.fx, cam=list(f.cp), R=[list(r) for r in f.R], fov=f.fov, root=[list(r) for r in f.root.matrix_world])
# ---- electric fire
def glass_arcs(f, t, o, n=9, gain=1.):
    """Branching blue discharges that grow from the window frames and wander over the panes; a fresh set every tenth of a second."""
    out = []; e = int(t * 10)
    for q, w in ((e, 1.), (e - 1, .45)):
        g = np.random.default_rng(1000 + q)
        for _ in range(n):
            a = sets.PANES[int(g.choice(3, p=[.45, .38, .17]))]; sd = g.choice((1, -1)); side = int(g.integers(4)); u, v = ((0, g.random()), (1, g.random()), (g.random(), 0), (g.random(), 1))[side]; du, dv = ((1, 0), (-1, 0), (0, 1), (0, -1))[side]; P = []; L = g.uniform(.35, 1.); m = int(16 * L) + 5; d = math.atan2(dv, du) + g.normal(0, .5)
            for i in range(m):
                if not (0 <= u <= 1 and 0 <= v <= 1): break
                z0, z1 = a[2] + (a[4] - a[2]) * u, a[3] + (a[5] - a[3]) * u; P.append(list(f.M @ Vector(skin(math.radians(sd * (a[0] + (a[1] - a[0]) * u)), z0 + (z1 - z0) * v, o)))); d += g.normal(0, .55); u += .055 * math.cos(d); v += .075 * math.sin(d)
                if g.random() < .16 and len(P) > 3:
                    U, V, D_, Q = u, v, d + g.choice((-1, 1)) * .9, []
                    for _ in range(int(g.integers(3, 9))):
                        if not (0 <= U <= 1 and 0 <= V <= 1): break
                        Q.append(list(f.M @ Vector(skin(math.radians(sd * (a[0] + (a[1] - a[0]) * U)), z0 + (z1 - z0) * V, o)))); D_ += g.normal(0, .5); U += .04 * math.cos(D_); V += .055 * math.sin(D_)
                    if len(Q) > 1: out.append(dict(p=Q, a=.45 * w * gain))
            if len(P) > 2: out.append(dict(p=P, a=w * g.uniform(.5, 1.) * gain))
    return out
def lip_arcs(f, t, eng, n=16, gain=1.):
    out = []; e = int(t * 10); M_ = eng.matrix_world
    for q, w in ((e, 1.), (e - 1, .4)):
        g = np.random.default_rng(3000 + q)
        for _ in range(n):
            a = g.random() * 6.283; r = 1.30; x = .02; P = []; d = g.normal(0, .3); inw = g.random() < .6
            for i in range(int(g.integers(6, 15))): P.append(list(M_ @ Vector((x, r * math.sin(a), r * math.cos(a))))); a += .05 * d + g.normal(0, .05); r += (-.062 if inw else .035) * g.uniform(.4, 1.4); x += g.normal(-.02 if inw else .03, .03)
            out.append(dict(p=P, a=w * g.uniform(.4, 1.) * gain))
    return out
# ---- shots: setup(f) then pose(f, t)
SH = {}
def shot(name, a, b, step=2):
    def d(c): SH[name] = (a, b, step, c); return c
    return d
def field(f, side=-1): moon((-.5, -.7, .6), .35); airport.build(); f.jet(side, 1.1, gear=True, lights=True); f.fx.update(exposure=.75, lights=dict(NIGHT, hcol=[.02, .032, .062]))
Z = -jumbo.GROUND
@shot("roll", 0, 1.8)
class _:
    def setup(f): field(f)
    def pose(f, t): x = -1650 + 2.5 * t + 3.2 * t * t; f.fly((x, 0, Z + .01 * math.sin(t * 9)), 0); f.power([0] * 4, [.1] * 4, t, t * 1.0); f.look((-1553 - 2 * t, -15 + 2.5 * t, 1.5 + .5 * t), (x + 6, 0, 7.2), 41 - 2 * t, False)
@shot("pass", 1.8, 3.3)
class _:
    def setup(f): field(f)
    def pose(f, t): x = -505 + 78 * t; f.fly((x, 0, Z + .02 * math.sin(t * 21)), 0, .8 * ss(.8, 1.5, t)); f.power([.05] * 4, [.1] * 4, t, t * 1.1); f.look((-392 + 6 * t, -34, 1.7), (x + 11 - 4 * t, 0, 7.6 + wob(t, 1, .10)), 60 - 5 * t, False, 1.5)
@shot("lift", 3.3, 5.0)
class _:
    def setup(f): field(f)
    def pose(f, t): u = max(0, t + .25); x = 20 + 72 * t; z = Z + 1.5 + 9.2 * u ** 1.55; f.fly((x, 0, z), 0, 6 + 7 * ss(0, 1.3, t), 1.5 * t); f.power([.08] * 4, [.1] * 4, t, t * 1.1); f.look((160, -24, 1.5), (x + 13, 2, z + 5 + wob(t, 2, .15)), 60, False)
@shot("climb", 5.0, 6.8)
class _:
    def setup(f): moon(MOON, 1.7); f.jet(-1, 1.05); f.fx.update(clouds=dict(SEA, seed=3), exposure=.8); f.fan = 0
    def pose(f, t): P = Vector((20000, -20000, 1330)) + Fw * 135 * t + Vector((0, 0, 215 * t)); f.fly(P, HD, 13, -5 + 4 * t); f.power([.05] * 4, [0] * 4, t, t * 1.1); f.look(lerp((86, -48, -20), (70, -62, -6), t / 1.8), (4 + wob(t, 1, .4), 0, 3 + wob(t, 2, .3)), 47)
def range_(f, side=1, key=1.):
    moon(MOON, 1.5); mountain(f.S, os.environ["MTN"]); bombs(f.S); firelight(f.S); chain(f.S); f.jet(side, key); f.fx.update(clouds=dict(SEA, seed=7, hole=2700.), chain=True)
@shot("reveal", 6.8, 9.0)
class _:
    def setup(f): range_(f, 1, 1.25)
    def pose(f, t): P = -Fw * (14300 - 170 * t) + Vector((0, 0, 4650)) + Rt * 350; f.fly(P, HD, 1, -7 + 6 * t); f.power([.05] * 4, [0] * 4, t, t * 1.1); f.look(lerp((-104, 34, 34), (-122, 10, 44), ss(0, 2.2, t)), (120, 0, -6), 57); f.fx.update(plume=2 + 5.5 * t, flash=max(0, 1 - abs(t - .75) / .12) + .8 * max(0, 1 - abs(t - 1.02) / .08) + 1.1 * max(0, 1 - abs(t - 1.75) / .16), bolt=11 if t < 1.4 else 23)
def murk(f, **k): f.fx.update(clouds=dict(MURK, seed=5, **k), lights=ASH, exposure=.85)
def rush(f, v=150., n=1500, c=(.62, .55, .48)): f.fx["streak"] = dict(v=list(f.M.to_3x3() @ Vector((-v, 0, 0))), n=n, c=list(c))
@shot("nose", 9.0, 10.8)
class _:
    def setup(f): moon(MOON, .8); f.jet(1, .75); murk(f); f.l = f.lamp((34, 4, 6.5), 0, (.45, .55, 1), 2., (28, 1, 3.5), 'JUMBO', f.root); f.m['deck'].node_tree.nodes["DECK"].outputs[0].default_value = .35
    def pose(f, t): f.fly(Vector((9000, -9000, 3700)) + Fw * 120 * t, HD, 1 + wob(t, 3, .5), wob(t, 1, 2.2)); a = .55 + .45 * abs(math.sin(t * 17) * math.sin(t * 7.3 + 1)); f.l.energy = 900 * a; f.look(lerp((41., 10.5, 5.8), (35.8, 5.8, 4.7), ss(0, 1.8, t)), (28.2, 1.0 + wob(t, 2, .08), 3.25 + wob(t, 5, .06)), 40); f.fx["sparks"] = glass_arcs(f, t, .05, 12, 1.); rush(f)
def cockpit(f, cp="tense", co="tense", amber=1., blue=1.):  # cp None leaves the seats empty
    f.root = empty("ROOT", f.S); f.root.rotation_mode = 'QUATERNION'; C = sets.deck(f.root); P = f.people = sets.People(f.root, ('crew',)); cp and P.sit("CP", cp, (sets.SEATX, .56, sets.SEATZ), C, 0, .42); cp == "mic" and P.handset(C); co and P.sit("CO", co, (sets.SEATX, -.56, sets.SEATZ), C, .4, .38); f.dk = C
    f.a1 = f.lamp((26.0, 0, 4.30), 11 * amber, (1, .80, .60), .5, (27, 0, 3), root=f.root); f.a2 = f.lamp((27.60, 0, 3.46), 7 * amber, (1, .74, .46), .6, (26.7, 0, 3.6), root=f.root); f.b1 = f.lamp((28.4, .2, 3.9), 16 * blue, (.55, .72, 1), .9, (26.7, .1, 3.5), root=f.root); f.b2 = f.lamp((25.0, 1.1, 4.1), 9, (.7, .8, 1), .5, (26.8, 0, 3.6), root=f.root)
@shot("deck", 10.8, 12.6)
class _:
    def setup(f): cockpit(f); murk(f)
    def pose(f, t): f.fly(Vector((9000, -9000, 3700)) + Fw * 120 * t, HD, 1, wob(t, 1, 2.)); a = .5 + .5 * abs(math.sin(t * 17) * math.sin(t * 7.3 + 1)); f.b1.energy = 60 * a; f.look(lerp((24.42, .10, 3.90), (24.95, -.02, 3.80), ss(0, 1.8, t)), (28 + wob(t, 3, .02), wob(t, 1, .03), 3.60 + wob(t, 2, .02)), 57, 2); f.fx["sparks"] = glass_arcs(f, t, -.01, 15, 1.15); rush(f, 150, 900)
@shot("glow", 12.6, 14.2)
class _:
    def setup(f): moon(MOON, .8); f.jet(1, .7); murk(f)
    def pose(f, t): f.fly(Vector((9000, -9000, 3700)) + Fw * 120 * t, HD, 1, wob(t, 1, 2.)); a = .6 + .4 * abs(math.sin(t * 13) * math.sin(t * 6.1 + 1)); f.power([.2, .7 * a, 0, 0], [2, 5.5 * a, 1, 1], t, t * 1.1); f.look(lerp((24.5, 19.5, -2.0), (20.5, 15.6, -2.4), ss(0, 1.6, t)), (5.2, 12.4 + wob(t, 2, .05), -2.8 + wob(t, 4, .05)), 40); f.fx["sparks"] = lip_arcs(f, t, f.engs[1]); rush(f)
def aisle(f, clips, cam=0, seed=2, light=1., mask=True, skip=.10):
    f.root = empty("ROOT", f.S); f.root.rotation_mode = 'QUATERNION'; C, se = sets.cabin(f.root); f.people = sets.People(f.root, ('paxa', 'paxb')); f.mk = sets.masks(C, f.root, se) if mask else None; g = np.random.default_rng(seed); W = ["PA", "PB", "PC", "PD", "PE", "PF", "PG", "PH", "PI"]; last = None; hug = lc = None
    for (r, c), a in sorted(se.items(), key=lambda q: (-q[0][0], q[0][1])):
        if r < 1 or (r < 8 and g.random() < skip): continue
        w = [q for q in W if q != last][int(g.integers(8))]; cc = [q for q in clips if q != lc] or clips; cl = lc = cc[int(g.integers(len(cc)))]; p = g.random()
        if hug: cl, hug = hug, None
        elif cl == "hug": cl = "clap" if c in (2, 6, 9) else "hugr"; hug = "hugl" if cl == "hugr" else None
        last = w; f.people.sit(w, cl, a, C, p, g.uniform(.36, .5))
    f.ce = [f.lamp((x, y, 1.6), 20 * light, (1, .86, .70), .8, (x - 1, y, 0), root=f.root) for x in (-7, -3.5, 0) for y in (1.42, -1.42)]; f.kf = f.lamp((1.7, .75, 1.30), 42 * light, (1, .91, .80), .8, (-2.0, .7, .3), root=f.root); f.kg = f.lamp((1.7, -.75, 1.30), 42 * light, (1, .91, .80), .8, (-2.0, -.7, .3), root=f.root); f.cove = bpy.data.materials["coveglow"].node_tree.nodes["COVE"]
@shot("cabin", 14.2, 16.0)
class _:
    def setup(f): aisle(f, ["cough", "look", "grip", "cough"]); f.fx.update(exposure=.55)
    def pose(f, t): f.fly((9000, -9000, 3700), HD, 0, 0); q = 1. if (t * 7) % 3 > .5 else .55; [setattr(l, 'energy', 20 * q) for l in f.ce]; f.cove.outputs[0].default_value = 3. * q; f.mk(t, .20, min(1., .12 + t * .75)); f.look((1.75 - .32 * t, 1.18 + wob(t, 1, .02), .98 + wob(t, 2, .02)), (-6, .78 + wob(t, 3, .05), .30), 53, 2, wob(t, 4, 1.6)); f.fx["smoke"] = dict(d=.055 + .035 * t, c=[.40, .35, .30], t=t)
OFF = (.55, 1.25, 1.85, 2.45)                            # seconds into the shot at which each engine gives up
@shot("fail", 16.0, 19.0)
class _:
    def setup(f): moon(MOON, 1.); f.jet(-1, .85, warm=.5); murk(f, ); f.fx["clouds"]["dens"] = .09
    def pose(f, t):
        f.fly(Vector((9000, -9000, 3700)) + Fw * 110 * t, HD, 1 - 1.2 * t, wob(t, 1, 2.5)); order = (0, 2, 1, 3); fl = [0] * 4
        for k, e in enumerate(order): o = OFF[k]; fl[e] = (.55 + .45 * abs(math.sin(t * 11 + e)) + 1.1 * max(0, 1 - abs(t - o + .10) / .14)) * (1 - ss(o - .02, o + .12, t))
        f.power(fl, [q * 3 for q in fl], t, t * 1.0); f.look(lerp((-74, 11, -15), (-66, -7, -12), ss(0, 3, t)), (8, wob(t, 2, .3), 1.5 + wob(t, 3, .3)), 65); rush(f, 130, 1100)
@shot("dead", 19.0, 21.0)
class _:
    def setup(f): range_(f, 1, .85)
    def pose(f, t): P = Vector((8200, -5200, 3650)) + Vector((.47, -.88, 0)) * 85 * t - Vector((0, 0, 9 * t)); f.fly(P, -62, -3, 6 - 5 * t); f.power([0] * 4, [0] * 4, t, t * .25); f.look(P + Vector(lerp((66, -62, 13), (72, -66, 17), t / 2)), P + Vector((-9, 5, 10)), 60, False); f.fx.update(plume=20 + 5.5 * t, flash=.9 * max(0, 1 - abs(t - 1.3) / .15), bolt=31)
@shot("capt", 21.0, 24.2)
class _:
    def setup(f): cockpit(f, "mic", "fly", 1.25, .9); murk(f)
    def pose(f, t): f.fly(Vector((9000, -9000, 3500)) + Fw * 100 * t, HD, -2, wob(t, 1, 1.4)); f.b1.energy = 20 + 14 * max(0, math.sin(t * 3.1) * math.sin(t * 7)); f.look(lerp((27.76, .04, 3.73), (27.62, .16, 3.73), ss(0, 3.2, t)), (26.75, .53 + wob(t, 2, .006), 3.62 + wob(t, 3, .006)), 58, 2); f.fx["clouds"]["dens"] = .10
@shot("pax", 24.2, 26.0)
class _:
    def setup(f): aisle(f, ["pray", "grip", "look", "pray"], seed=11, light=.9); f.fx.update(exposure=.6)
    def pose(f, t): f.fly((9000, -9000, 3700), HD, 0, 0); f.mk(t + 4, .24); f.look((1.05 - .22 * t, -1.18 + wob(t, 1, .015), .90 + wob(t, 2, .015)), (-5, -.95 + wob(t, 3, .04), .30), 48, 2, wob(t, 4, 1.8)); f.fx["smoke"] = dict(d=.045, c=[.40, .36, .32], t=t + 3)
def ridges(f, key=1., side=-1): moon(MOON, 2.6); mountain(f.S, os.environ["MTN"], 0.); chain(f.S, False); f.fx.update(clouds=dict(SEA, seed=9, z0=350., hole=2500., chain=True), exposure=1.)
@shot("fall", 26.0, 29.0)
class _:
    def setup(f): ridges(f); f.jet(-1, 1.05)
    def pose(f, t): P = Vector((6300, -6400, 3900)) + Fw * 125 * t - Vector((0, 0, 150 * t)); f.fly(P, HD, -15 - 1.5 * t, -16 + 9 * t + wob(t, 1, 1.5)); f.power([0] * 4, [0] * 4, t, t * .3); f.look(lerp((-88, 40, 40), (-76, -16, 34), ss(0, 3, t)), (42, 0, -4), 56, 1, wob(t, 2, 1.5)); f.fx["streak"] = dict(v=list(f.M.to_3x3() @ Vector((-150, 0, 0))), n=500, c=[.5, .6, .8])
@shot("alt", 29.0, 30.6)
class _:
    def setup(f): cockpit(f, None, None, 1.1, .7); f.alt = sets.altimeter(f.dk, f.root, (27.40, .50, 3.20)); murk(f); f.fx["clouds"]["dens"] = .06
    def pose(f, t): f.fly((9000, -9000, 3500), HD, -8, wob(t, 1, 1.4)); f.alt(17900 - 3100 * t); f.look(lerp((27.02, .44, 3.27), (27.09, .47, 3.235), t / 1.6), (27.40, .50 + wob(t, 2, .003), 3.20 + wob(t, 3, .003)), 34, 2, wob(t, 4, 2))
@shot("ridge", 30.6, 32.0)
class _:
    def setup(f): cockpit(f); ridges(f)
    def pose(f, t): f.fly(-Fw * (3350 - 150 * t) + Rt * 60 + Vector((0, 0, 2230 - 45 * t)), HD, -5 + 1.5 * t, 5 * math.sin(t * 2.2)); f.b1.energy = 20; f.look(lerp((25.2, .08, 3.76), (25.75, .04, 3.72), t / 1.4), (28, wob(t, 1, .02), 3.57 + wob(t, 2, .015)), 56, 2)
@shot("light", 32.0, 34.2, 1)
class _:
    def setup(f): moon(MOON, 1.8); f.jet(1, 1.); f.fx.update(clouds=dict(SEA, seed=4), exposure=.85)
    def pose(f, t): q = ss(.5, 1.3, t); f.sp = .5 * t + 1.6 * max(0, t - .5) ** 2; f.fly(Vector((20000, -20000, 2150)) + Fw * 110 * t, HD, -3 + 3 * q, wob(t, 1, 1.)); f.power([0, 1.5 * q * (1 + .5 * max(0, 1 - abs(t - 1.0) / .2)), 0, 0], [0, 4.5 * q, 0, 0], t, f.sp); f.look(lerp((19.5, 17.5, -3.6), (22.5, 19., -2.2), ss(0, 2.2, t)), (4.6, 12.2 + wob(t, 2, .04 + .05 * q), -2.8 + wob(t, 4, .04 + .05 * q)), 40)
@shot("power", 34.2, 37.0)
class _:
    def setup(f): ridges(f); f.jet(-1, 1.15)
    def pose(f, t): P = Vector((2600, -3000, 3020)) + Fw * 130 * t + Vector((0, 0, 16 * t + 10 * t * t)); f.fly(P, HD, 1 + 3 * t, 7 - 5 * t); on = [ss(.1 + .45 * k, .4 + .45 * k, t) for k in range(4)]; fl = [on[1], 1., on[2], on[3]]; f.power([.75 * q for q in fl], [q for q in fl], t, t * 1.1); f.look(lerp((78, -46, -9), (58, -74, 5), ss(0, 2.8, t)), (6, 1 + wob(t, 1, .3), 2 + wob(t, 3, .3)), 60)
@shot("glass", 37.0, 42.0)
class _:
    def setup(f): cockpit(f, "peek", "peek", 1., .8); moon((-.5, -.7, .6), .3); airport.build(); f.fx.update(exposure=.85, lights=dict(NIGHT, hcol=[.02, .032, .062]))
    def pose(f, t): f.fly((-3350 + 74 * t, wob(t * .5, 1, 2.), 104 - 4.2 * t), wob(t * .5, 4, .5), 1.2, wob(t * .6, 2, 1.8)); f.b1.energy = 14; f.look(lerp((24.95, .20, 3.80), (25.45, .22, 3.76), ss(0, 5, t)), (28.2, .21 + wob(t, 1, .01), 3.52 + wob(t, 2, .01)), 55, 2); f.fx["frost"] = 1.
@shot("touch", 42.0, 44.2)
class _:
    def setup(f): field(f)
    def pose(f, t):
        T0 = .85; x = -1350 + 74 * t; h = max(0, 2.6 * (T0 - t)) + (.10 * math.sin((t - T0) * 9) * math.exp(-(t - T0) * 4) if t > T0 else 0); f.fly((x, 0, Z + h - .05 * (t > T0)), 0, 4.6 - 3.0 * ss(T0 + .1, T0 + 1.2, t), 0); f.power([.05] * 4, [.1] * 4, t, t * 1.1); f.look((-1212 + 10 * t, -36, 1.9), (x + 6, 0, 7.2 + wob(t, 1, .12)), 61 - 6 * t, False); g = np.random.default_rng(5); Q = []
        for wx, wy in ((.6, 5.5), (.6, -5.5), (-2.7, 1.95), (-2.7, -1.95)):
            for i in range(9):
                a = t - T0 - i * .035
                if a > 0: e = g.normal(0, 1, 3); Q.append([-1350 + 74 * (T0 + i * .035) + wx + 22 * (1 - math.exp(-a * 2)) + e[0], wy + e[1] * (.3 + a), .7 + 1.7 * a + .3 * e[2], 1.1 + 4.2 * a ** .7, .42 * math.exp(-a * 1.3)])
        f.fx["puffs"] = Q
@shot("joy", 44.2, 46.4)
class _:
    def setup(f): aisle(f, ["cheer", "hug", "clap", "cheer", "hug"], seed=21, light=1.5, mask=True, skip=.04); f.fx.update(exposure=.65)
    def pose(f, t): f.fly((0, 0, 0), 0); f.mk(t + 9, .05); f.look((1.75 - .3 * t, 1.18 + wob(t, 1, .02), 1.02 + wob(t, 2, .02)), (-6, .72 + wob(t, 3, .05), .36), 54, 2)
@shot("radar", 46.4, 48.0)
class _:
    def setup(f):
        f.root = empty("ROOT", f.S); f.root.rotation_mode = 'QUATERNION'; C = coll("RADAR"); k = M("crt", (.004, .012, .007), .12, Coat_Weight=1.); P = k.coord("Object"); s = k.node("SeparateXYZ", {0: P}); y = k.math('MULTIPLY', s.outputs[1], -1.); z = k.math('ADD', s.outputs[2], .07); r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', y, y), k.math('MULTIPLY', z, z))); a = k.math('ARCTAN2', y, z); v = k.node("Value"); f.sw = v; ln = lambda x, w: k.math('LESS_THAN', k.math('ABSOLUTE', x), w); g = 0.
        inn = k.math('MULTIPLY', k.math('LESS_THAN', k.math('ABSOLUTE', a), 1.05), k.math('LESS_THAN', r, .172)); g = k.math('MAXIMUM', ln(k.math('SUBTRACT', k.math('FRACT', k.math('DIVIDE', r, .0425)), .5), .020), k.math('MAXIMUM', ln(a, .006), k.math('MAXIMUM', ln(k.math('SUBTRACT', k.math('ABSOLUTE', a), .52), .005), ln(k.math('SUBTRACT', k.math('ABSOLUTE', a), 1.04), .006)))); d = k.math('SUBTRACT', v.outputs[0], a); tr = k.math('MULTIPLY', k.math('GREATER_THAN', d, 0.), k.math('EXPONENT', k.math('MULTIPLY', d, -3.2))); e = k.math('ADD', k.math('MULTIPLY', g, .55), k.math('MULTIPLY', tr, k.math('ADD', .30, k.math('MULTIPLY', k.noise(900, 2, P), .35)))); e = k.math('ADD', e, k.math('MULTIPLY', ln(d, .012), 1.6)); k.set("Emission Color", (.12, 1, .38, 1)); k.link(k.math('MULTIPLY', k.math('MULTIPLY', e, inn), 2.6), k.b.inputs["Emission Strength"]); B = Batch("crt", k.m, C); B.box((.012, 0, 0), (.01, .29, .27)); B.done()
        B = Batch("bez", M("bezel2", (.035, .036, .039), .42).m, C); [B.box((-.004, 0, z_), (.045, .36, .034)) for z_ in (.140, -.140)]; [B.box((-.004, y_, 0), (.045, .034, .30)) for y_ in (.158, -.158)]; o = B.done(); q = o.modifiers.new("b", 'BEVEL'); q.width = .007; q.segments = 3; B = Batch("knob", M("knob", (.08, .08, .085), .35).m, C); [(B.tube((-.026, y_, -.196), (-.062, y_, -.196), .019, .016, 28), B.box((-.064, y_, -.187), (.003, .003, .014))) for y_ in (.12, .04, -.04, -.12)]; B.done(); B = Batch("scr", M("screw", (.5, .5, .5), .3, 1.).m, C); [B.tube((-.026, y_, z_), (-.030, y_, z_), .0065, n=16) for y_ in (.158, -.158) for z_ in (.14, -.14)]; B.done(); sets.quad("back", [(.02, .7, -.7), (.02, -.7, -.7), (.02, -.7, .7), (.02, .7, .7)], sets.emi("rp", OUT + "panel.png", .55), C, ((.10, 0), (.42, 0), (.42, 1.3), (.10, 1.3))); parent_all(C, f.root); f.lamp((-.6, .5, .5), 5, (1, .78, .5), .4, root=f.root); f.lamp((-.5, -.6, .1), 2.4, (.5, .7, 1), .4, root=f.root)
    def pose(f, t): f.fly((0, 0, 0), 0); f.sw.outputs[0].default_value = -1.15 + 1.75 * t; f.look(lerp((-.80, .14, .09), (-.64, .04, .03), ss(0, 1.6, t)), (0, 0, -.012), 40, 2, -1.5 + t)
@shot("end", 48.0, 50.0)
class _:
    def setup(f): range_(f, -1, 1.15)
    def pose(f, t): c = Vector((9900, -7700, 5000)); P = c + Fw * (235 + 26 * t) - Rt * (86 - 92 * t) + Vector((0, 0, -34 + 8 * t)); f.fly(P, HD - 74, 3, -8); f.power([.05] * 4, [0] * 4, t, t * 1.1); f.look(c + Fw * 60 * t, Vector((0, 0, 3850)), 61, False); f.fx.update(plume=30 + 5.5 * t, flash=1.1 * max(0, 1 - abs(t - .55) / .13) + .7 * max(0, 1 - abs(t - .78) / .08) + 1.2 * max(0, 1 - abs(t - 1.5) / .18), bolt=11 if t < 1.1 else 41)
if __name__ == "__main__":
    a = sys.argv; out = a[1]; os.makedirs(out, exist_ok=True); w, h, spp, st, th = map(int, a[3:8]); f = Film(w, h, spp, th)
    for n in (list(SH) if a[2] == "all" else a[2].split(",")):
        A, B, step, c = SH[n]; N = round((B - A) * 30); fr = [i for i in (range(int(a[8]), int(a[9]) + 1) if len(a) > 9 else range(0, N + 2)) if i % (step if st == 2 else st) == 0 or len(a) > 9]; fr = [i for i in fr if not os.path.exists(f"{out}/{n}_{i:04d}.json") and not os.path.exists(f"{out}/../done/{n}_{i:04d}.png")]
        if not fr: continue
        t0 = time.time(); f.start(); c.setup(f); print(n, "set up", round(time.time() - t0, 1), flush=True)
        for i in fr:
            t0 = time.time(); t = i / 30; c.pose(f, t); f.people and f.people.update(t); p = f"{out}/{n}_{i:04d}"; f.s.render.filepath = p + ".exr"; f.s.render.use_file_extension = False; bpy.ops.render.render(write_still=True); m = f.meta(); m["t"] = t; m["n"] = n; json.dump(m, open(p + ".tmp", "w")); os.replace(p + ".tmp", p + ".json"); print(n, i, round(time.time() - t0, 1), flush=True)
