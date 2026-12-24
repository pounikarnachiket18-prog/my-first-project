"""All shots. Each function builds its set and returns frame(t) -> meta for the water compositor. t is seconds from the shot start.
Usage: shots.py SHOT [--step K] [--off O] [--spp N] [--pct P] [--frames a,b,c] [--threads N]"""
import sys, time, json, argparse
from env import *; from people import Person; from capsule import Capsule; import shallow as SH, deep as DP; from shallow import flock
HD = os.environ.get("HDRI", os.path.join(WORK, "..", "hdri"))
# name: (first frame, last frame+1, dissolve frames into the next shot)
TL = dict(s01a=(0, 150, 0), s01b=(150, 270, 0), s02a=(270, 345, 0), s02b=(345, 435, 0), s02c=(435, 490, 0), s02d=(490, 540, 10), s03a=(540, 645, 10), s03b=(645, 765, 10), s03c=(765, 870, 14), s04a=(870, 948, 12), s04c=(948, 1002, 10), s04b=(1002, 1056, 10),
  f1=(1056, 1110, 0), f2=(1110, 1176, 0), f3=(1176, 1212, 0), f4=(1212, 1266, 12),      # shark against giant squid
  s05a=(1266, 1314, 8), s05b=(1314, 1356, 8), s05c=(1356, 1398, 8), s05d=(1398, 1440, 8), s05e=(1440, 1500, 8), s05f=(1500, 1542, 12), k1=(1542, 1668, 14),
  s06a=(1668, 1776, 10), s06b=(1776, 1842, 10), s06c=(1842, 1902, 10), s06d=(1902, 1980, 14), s07a=(1980, 2100, 12), s07b=(2100, 2175, 10), s07c=(2175, 2250, 0), s08a=(2250, 2310, 0), s08g=(2310, 2610, 0))
SPP = dict(s01a=6, s01b=6, s02a=6, s02b=6, s02c=6, s03c=6, s04b=6, s08a=6, s08g=5, s07a=5, s07c=5, s06a=5, s06d=5, k1=5, s05a=3, s05b=3, s05c=4, s05d=3, s05e=3, s05f=3)
e01 = lambda x: float(ss(0, 1, x))
def sw(t, f, a=1., p=0.): return a*math.sin(TAU*f*t+p)
def hand(t, a=.01): return np.array([sw(t, .23, a)+sw(t, .61, a*.35, 1), sw(t, .19, a, 2)+sw(t, .53, a*.35), sw(t, .27, a, 4)+sw(t, .71, a*.3, 3)])
def dur(n): a, b, d = TL[n]; return (b-a)/30.

# ================================================================== surface
def ship_set(sun=3.2, cap=True):
    sky(f"{HD}/kloppenheim_06_puresky_2k.exr", 1.0, 2.2); L = light('SUN', sun, (1., .90, .76), 2.2, (-60, -40, 46), (0, 0, 0)); sh = Ship(); return sh
NAVY, ORNG, HV = (.020, .034, .075), (.62, .13, .012), (.55, .66, .03); WH, YL = (.74, .74, .72), (.80, .48, .02)
class Deck:
    """Deck team. Each entry: (x, y), yaw, person options, pose name. 'line' handlers hold a tag line made fast to the capsule."""
    def __init__(s, L, z=None): s.z = DECK if z is None else z; s.L = [(np.array(p, float), yaw, Person(**k), how, aux) for p, yaw, k, how, aux in L]; s.rope = simple("TagLine", (.62, .50, .30), .8); s.ln = [bpy.data.curves.new("line", 'CURVE') if how == 'line' else None for *_, how, _ in s.L]; [s.mk(c) for c in s.ln if c]
    def mk(s, c): c.dimensions = '3D'; c.bevel_depth = .009; q = c.splines.new('POLY'); q.points.add(23); c.materials.append(s.rope); bpy.context.scene.collection.objects.link(bpy.data.objects.new("line", c))
    def pose(s, t, cap=None, dz=0.):
        for i, ((p, yaw, h, how, aux), c) in enumerate(zip(s.L, s.ln)):
            f = np.array([math.cos(yaw), math.sin(yaw), 0]); l = np.array([-f[1], f[0], 0]); w = math.sin(t*1.1+i*1.7); o = np.array([p[0], p[1], s.z+dz]); at = lambda a, b_, z: o+f*a+l*b_+np.array([0, 0, z]); R = dict(spine=(.02*w, .10, .06*w), head=(0, .0, .10*math.sin(t*.7+i)))
            if how == 'line':
                A = np.array(cap.root.matrix_world@Vector(aux)); H = at(.42+.02*w, .02, 1.12+.015*w); H2 = at(.20, -.10, .96); R.update(spine=(0, -.10+.03*w, .05*w), thl=(0, -.42, 0), shl=(0, .30, 0), thr=(0, .16, 0), shr=(0, .22, 0), head=(0, -.12, .08*w)); h.pose(o, yaw, R, dict(l=H-f*.07, r=H2-f*.07), hip=h.hipz-.055, curl=1.35); u = np.linspace(0, 1, 16)[:, None]; P = np.concatenate([A+(H-A)*u-np.array([0, 0, 1.])*(.16*4*u*(1-u)), [H2], [at(.12, -.16, .5), at(.16, -.18, .18), at(.25, -.10, .02), at(.40, .10, .015), at(.30, .28, .015), at(.12, .18, .015), at(.22, -.02, .015)]]); c.splines[0].points.foreach_set("co", np.c_[P, np.ones(len(P))].astype(np.float32).ravel()); c.update_tag()
            elif how == 'signal': R.update(head=(0, -.22, .05*w)); h.pose(o, yaw, R, dict(r=at(.30, -.42, 1.72+.05*math.sin(t*4)), l=at(.10, .30, .95)), curl=.35)
            elif how == 'radio': R.update(head=(0, -.05, .15*w)); h.pose(o, yaw, R, dict(r=at(.17, -.12, 1.50), l=at(.18, .26, 1.0)), curl=1.4)
            elif how == 'reach': R.update(spine=(0, .30+.03*w, 0), head=(0, .15, 0)); h.pose(o, yaw, R, {q: np.array(aux[k])+[0, 0, dz] for k, q in enumerate("lr")}, curl=1.0)
            else: h.pose(o, yaw, dict(R, ual=(.12, .15, 0), uar=(-.12, .12, 0), fal=(0, -.35, 0), far=(0, -.30, 0)), curl=.8)
def s01a():
    sh = ship_set(3.4); oc = Ocean(320., 512, 14.5, 1.45, 11); c = camera(27, near=.5); t = NT(oc.mat.node_tree)      # white water along the hull
    cap = Capsule(lights=False); cap.pose((sh.af+1.2, 0, DECK+2.05)); dk = Deck([((-37, 3.), 2.8, dict(top=ORNG, hat=WH, vest=HV), 'radio', 0), ((-38.4, -3.2), 2.4, dict(top=NAVY, hat=YL, vest=HV, skin='b'), 'stand', 0), ((-41.2, 3.6), -2.2, dict(top=ORNG, hat=YL), 'signal', 0), ((-33.5, -4), 1., dict(top=NAVY, hat=WH, skin='c'), 'stand', 0)])
    out = [n for n in oc.mat.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0]; old = out.inputs[0].links[0].from_socket; q = t.sep(t.n('NewGeometry').outputs['Position']); ab = lambda v: t.m('ABSOLUTE', v); bw = t.ramp(q[0], 10, 47, 8.4, .4); dy = t.m('MAXIMUM', t.m('SUBTRACT', ab(q[1]), bw), 0.); dx = t.m('MAXIMUM', t.m('SUBTRACT', ab(q[0]), 45.), 0.); d = t.m('SQRT', t.m('ADD', t.m('MULTIPLY', dx, dx), t.m('MULTIPLY', dy, dy))); near = t.ramp(d, 6.5, .2); tail = t.m('MULTIPLY', t.ramp(q[0], -40, -48), t.m('MULTIPLY', t.ramp(q[0], -190, -46, 0., .75), t.ramp(ab(q[1]), 10., 3.))); k = t.m('MULTIPLY', t.m('MAXIMUM', near, tail), t.ramp(t.noise(t.n('NewGeometry').outputs['Position'], .55, 8, .72), .40, .58)); t.set(out.inputs[0], t.n('MixShader', {0: t.m('MINIMUM', k, .92), 1: old, 2: t.pr(Base_Color=(.80, .86, .88), Roughness=.8)}))
    def f(t):
        oc.pose(t+20); sh.root.location = (0, 0, .35*math.sin(t*.8)); sh.root.rotation_euler = (.014*math.sin(t*.7), .010*math.sin(t*.6+1), 0); cap.pose((sh.af+1.2, 0, DECK+2.05+.35*math.sin(t*.8))); dk.pose(t, cap, .35*math.sin(t*.8)); k = e01(t/5.6*.9+.05); p = lerp(np.array([-118., -96., 46.]), np.array([-86., -58., 24.]), k); look(c, p, lerp(np.array([2., 6., 13.]), np.array([-10., 1., 10.]), k)); return dict(air=1, haze=((.58, .64, .70), .0016), grade=dict(exposure=.95, contrast=1.16, sat=1.02, vig=.34, tint=(.97, 1., 1.05), bloom=.08))
    return f
DECKCREW = lambda: Deck([((-39.5, 2.35), 2.55, dict(top=ORNG, hat=WH, vest=HV, skin='a'), 'line', (1.0, 1.0, -1.45)), ((-39.3, -2.45), -2.5, dict(top=NAVY, hat=YL, vest=HV, skin='c', height=1.82), 'line', (1.0, -1.0, -1.45)), ((-43.7, 2.9), -.7, dict(top=ORNG, hat=WH, skin='b', height=1.72), 'signal', 0), ((-44.2, -2.6), .5, dict(top=NAVY, hat=WH, vest=HV, skin='a', old=.7), 'radio', 0)])
def deck_set(sun=3.0):
    sh = ship_set(sun); oc = Ocean(260., 384, 11, .8, 9); cap = Capsule(); cap.cabin_power(1.4); b = MB(); st = simple("Cable", (.05, .05, .055), .4, .8); b.tube([(sh.af+.4, 0, DECK+9.), (sh.af+.4, 0, DECK+4.45)], .032, st, 8); b.ell((sh.af+.4, 0, DECK+4.48), (.12, .10, .16), st, 12, 8); b.obj("cable"); q = MB(); y = simple("CraneYellow", (.78, .42, .02), .42); [q.box((sh.af+1+x, sd*.98, DECK+.13), (.5, .35, .26), y) for x in (-1.2, 1.) for sd in (-1, 1)]; q.obj("cradle", smooth=False); return sh, oc, cap, (sh.af+.7, 0, DECK+2.02)
def s01b():
    sh, oc, cap, P = deck_set(); dk = DECKCREW(); c = camera(27, dof=3.2)
    def f(t):
        oc.pose(t+30); cap.pose(np.array(P)+[0, .02*math.sin(t*1.1), .03*math.sin(t*.8)], .012*math.sin(t*.9), 0, .010*math.sin(t*1.1)); bpy.context.view_layer.update(); dk.pose(t, cap); k = e01(t/4.6+.08); p = lerp(np.array([-29.6, -2.6, DECK+1.95]), np.array([-32.9, -1.3, DECK+1.70]), k)+hand(t, .012); look(c, p, lerp(np.array([-41.5, .1, DECK+3.3]), np.array([-41.8, 0, DECK+2.75]), k), focus=float(np.linalg.norm(p-np.array(P)))-1.2); return dict(air=1, haze=((.62, .68, .74), .001), grade=dict(exposure=.95, contrast=1.14, sat=1.04, vig=.36, tint=(1., 1., 1.03)))
    return f
def s02a():
    sh, oc, cap, P = deck_set(); wk = Person(1.78, 'a', top=ORNG, hat=WH, vest=HV); dk2 = Deck([((-41.0, 2.55), -2.2, dict(top=NAVY, hat=YL, vest=HV, skin='c'), 'stand', 0)]); c = camera(42, dof=2.0); H0 = cap.hatch.location.copy(); hinge = Vector((-.30, .52, 1.79)); wr = MB(); wr.box((-43.3, -1.45, DECK+2.0), (1.3, .8, .06), simple("ShipSteel", (.30, .31, .32), .45, .7)); [wr.tube([(-43.3+x, -1.45+y, DECK), (-43.3+x, -1.45+y, DECK+2.0)], .03, simple("ShipSteel", (.3, .3, .3), .4), 6) for x in (-.6, .6) for y in (-.35, .35)]; wr.obj("stand")
    def f(t):
        oc.pose(t+40); cap.pose(P); dk2.pose(t); k = ss(.1, 1.45, t); a = -.85*(1-float(k)); cap.hatch.matrix_local = Matrix.Translation(hinge)@Matrix.Rotation(a, 4, 'X')@Matrix.Translation(H0-hinge)@Matrix.Rotation(-max(0, t-1.5)*2.6, 4, 'Z'); bpy.context.view_layer.update(); HM = cap.root.matrix_world@Matrix.Translation(hinge)@Matrix.Rotation(a, 4, 'X')@Matrix.Translation(H0-hinge); up = .10*float(k); g1, g2 = np.array(HM@Vector((.10, -.50, .05))), np.array(HM@Vector((-.22, -.46, .05))); wk.pose(np.array(P)+[-.86, -.80, 1.16], .80, dict(spine=(0, .22+.38*float(k), 0), hip=(0, .20+.22*float(k), 0), head=(0, .10, .1), thl=(0, -.95, 0), shl=(0, .85, 0), thr=(0, -.75, 0), shr=(0, .75, 0)), dict(l=g2-[.05, .03, -.03], r=g1-[.05, .06, -.03]), hip=.86, curl=.9); q = e01(t/2.8); p = lerp(np.array([P[0]+3.1, -2.7, P[2]+2.9]), np.array([P[0]+3.5, -2.1, P[2]+1.9]), q)+hand(t, .008); look(c, p, lerp(np.array([P[0]-.25, 0, P[2]+1.85]), np.array([P[0]+.1, 0, P[2]+1.15]), q), focus=float(np.linalg.norm(p-np.array([P[0]-.1, 0, P[2]+1.7])))); return dict(air=1, haze=((.62, .68, .74), .001), grade=dict(exposure=.95, contrast=1.15, sat=1.03, vig=.38, tint=(1., 1., 1.03)))
    return f
def s02c():
    sh = ship_set(3.0); oc = Ocean(200., 512, 11, .72, 11); cap = Capsule(); cap.lamp_power(.12, 200); cap.cabin_power(1.5); dk = Deck([((-44.3, 2.7), 3.1, dict(top=ORNG, hat=WH, vest=HV), 'signal', 0), ((-44.3, -2.7), 3.1, dict(top=NAVY, hat=YL, vest=HV, skin='c'), 'stand', 0)]); st = simple("Cable", (.05, .05, .055), .4, .8); x = sh.af-7.2; b = MB(); b.tube([(sh.af-2.6, 0, DECK+8.4), (x, 0, DECK+8.0)], .03, st); b.tube([(sh.af-2.6, 3.4, DECK+9.6), (x, 0, DECK+8.4), (sh.af-2.6, -3.4, DECK+9.6)], .18, simple("CraneYellow", (.78, .42, .02), .42), 10); b.lathe([(.38, -.12), (.45, -.1), (.33, 0), (.45, .1), (.38, .12)], (x, 0, DECK+8.0), 'y', st, 24); b.obj("arm"); w = MB(); w.tube([(0, 0, 0), (0, 0, 14)], .035, st, 8); w.ell((0, 0, .06), (.075, .075, .15), st, 12, 8); cb = w.obj("wire"); c = camera(27, dof=8)
    def f(t):
        oc.pose(t+52); dk.pose(t); z = 5.6-3.55*float(ss(-.4, 2.2, t))-.2*t; cap.pose((x, .10*math.sin(t*1.6), z), math.pi-.55, 0, .025*math.sin(t*1.6)); rg = -.30*np.array([math.cos(math.pi-.55), math.sin(math.pi-.55)]); cb.location = (x+rg[0], .1*math.sin(t*1.6)+rg[1], z+2.40); cb.scale = (1, 1, max(.1, (DECK+8.0-z-2.40)/14)); p = np.array([x-8.6+.5*t, -5.6, 1.75+oc.at(x-8, -6)*.35])+hand(t, .03); look(c, p, (x+.6, 0, 3.5-.35*t), .008*math.sin(t)); return dict(air=1, haze=((.62, .68, .74), .001), grade=dict(exposure=.95, contrast=1.16, sat=1.02, vig=.36, tint=(.97, 1., 1.05)))
    return f
def s02b():
    sh = ship_set(2.2); oc = Ocean(260., 256, 11, .8, 9); ck = Cockpit(crew=True); c = camera(17.5, near=.02, dof=2.8); P = np.array([sh.af+.7, 0, DECK+2.02]); l = light('AREA', 5., (1., .93, .85), .5, P+[-.3, 0, .95], P+[.1, 0, -.3])
    def f(t):
        oc.pose(t+44); k = e01(t/3.2); ck.pose(P, 0, 0, .008*math.sin(t)); ck.screens(t+3, 0, float(ss(-.2, .7, t)), noise=.8, lost=False); [setattr(o, 'rotation_euler', (0, .05*math.sin(t*.9+i), (.22 if i else -.18)*math.sin(t*.8+i*2))) for i, o in enumerate(ck.crew)]; p = P+lerp(np.array([-1.04, .02, .30]), np.array([-.72, 0, .20]), k)+hand(t, .004); look(c, p, P+lerp(np.array([.75, 0, -.16]), np.array([.95, 0, -.10]), k), focus=1.6); return dict(air=1, grade=dict(exposure=1.0, contrast=1.12, vig=.40, tint=(.98, 1., 1.03)))
    return f

# ================================================================== sunlight zone
SUN = (.25, .38, -1.)
def sea_light(surf, sun=4.6, amb=1., caus=1.): f = ceiling(surf, SUN, 1., caus); light('SUN', sun, (.80, .97, 1.), 1.2, tuple(-np.array(SUN)*30), (0, 0, 0)); world((.10*amb, .34*amb, .44*amb), (.004*amb, .030*amb, .06*amb), 1., True); return f
class Bubbles:
    def __init__(s, n, src, t0, t1, seed=0, spread=1.3, rise=1.1, r=(.006, .05), top=1e9):
        m, t, out = mat("Bubble"); f = t.n('LayerWeight', {0: .5}).outputs['Facing']; t.set(out.inputs[0], t.n('MixShader', {0: t.ramp(f, .25, .95, .12, .95), 1: t.n('BsdfTransparent', {0: (.9, .97, 1)}), 2: t.n('AddShader', {0: t.n('BsdfGlossy', {0: (.9, .97, 1), 1: .08}), 1: t.n('Emission', {0: (.40, .80, .92), 1: .34})})})); b = MB(); b.ell((0, 0, 0), 1, m, 10, 7); s.u = b.verts(); s.k = len(s.u); B = MB(); [B.add(s.u, b.f, m) for _ in range(n)]; s.o = B.obj("bubbles"); g = np.random.default_rng(seed); s.n = n; s.b = t0+(t1-t0)*g.random(n)**1.4; s.d = g.normal(0, .5, (n, 3))*spread; s.r = r[0]+(r[1]-r[0])*g.random(n)**4; s.w = g.random((n, 3))*TAU; s.src, s.rise, s.top = src, rise, top; s.v = g.uniform(.7, 1.4, n)
    def pose(s, t):
        a = t-s.b; P = np.array([s.src(x) for x in s.b])+s.d*(1+.35*np.clip(a, 0, 9))[:, None]; P[:, 2] += np.clip(a, 0, 99)*s.rise*s.v+.4*s.d[:, 2]; P[:, 0] += .06*np.sin(a*5+s.w[:, 0]); P[:, 1] += .06*np.cos(a*4.4+s.w[:, 1]); r = np.where((a > 0) & (P[:, 2] < s.top), s.r*np.clip(a*6, 0, 1), 0); V = P[:, None]+s.u[None]*r[:, None, None]*np.array([1.1, 1.1, .85]); s.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.o.data.update()
def s02d():
    S = 14.; tick = sea_light(S, 4.4); cap = Capsule(); cap.lamp_power(.25, 500); c = camera(21); z = lambda t: S+.9-3.3*(1-math.exp(-1.5*max(t, 0)))-.75*t; b1 = Bubbles(1500, lambda t: np.array([0, 0, z(t)-.6]), -.2, 2.0, 1, 1.5, 1.5, (.010, .085), S); b2 = Bubbles(700, lambda t: np.array([0, 0, z(t)+1.2]), 0, 2.2, 2, .9, .9, (.006, .05), S); h = MB(); q = np.linspace(-46, 46, 40); P = [[(x+48, y*8.4*np.clip(1-abs((x-0)/47)**5, 0, 1), S-3.6*np.clip(1-abs(x/47)**6, 0, 1)*(1-abs(y)**4)) for y in np.linspace(-1, 1, 17)] for x in q]; h.grid(np.array(P), simple("BootTop", (.24, .025, .015), .5)); h.obj("hull")
    def f(t): tick(t); cap.pose((0, 0, z(t)), math.pi+.75, .03*math.sin(t*3), .05*math.sin(t*2.4)*math.exp(-t*.5)); b1.pose(t); b2.pose(t); k = e01(t/2.2); p = np.array([-5.6+.5*k, -5.0, S-6.4-.5*t])+hand(t, .03); look(c, p, (0, 0, lerp(S-1.0, z(t), k*.75))); return dict(zone='surface', surf=S, sun=SUN, beams=cap.beams(), beam=.4, snow=.5, fall=-.02, grade=dict(exposure=.95, contrast=1.13, sat=1.05))
    return f
def s03a():
    S = 24.; tick = sea_light(S, 4.0); cap = Capsule(); cap.lamp_power(.25, 500); c = camera(20); z = lambda t: 11.2-1.05*t; D = [SH.dolphin(2.3) for _ in range(3)]; fu = SH.School('fusilier', 150, flock(150, (-5.5, -.5, 7.4), (1.35, -.12, -.10), (3.6, 1.6, 1.5), 4, .7)); an = SH.School('anthias', 90, flock(90, (3.6, -4.6, 6.2), (-.42, .10, .12), (1.8, 1.0, 1.4), 7, .3)); bf = SH.School('butterfly', 9, flock(9, (-1.6, -5.4, 5.6), (.24, .05, .10), (1.2, .7, 1.0), 9, .2))
    def f(t):
        tick(t+3); cap.pose((0, 0, z(t)), -1.9+.10*t, .02*math.sin(t), .02*math.sin(t*1.3)); fu.pose(t); an.pose(t); bf.pose(t)
        for i, d in enumerate(D): a = 1.9-.42*t-i*.52; r = 5.6+i*.7; P = np.array([r*math.cos(a), r*math.sin(a)+1.5, 14.4+i*.7-.45*t+.35*math.sin(t*1.5+i)]); d.pose(t+i*.37, P, (r*math.sin(a), -r*math.cos(a), -.35*math.cos(t*1.5+i)-.45), (.35*math.cos(a), .35*math.sin(a), 1))
        p = np.array([-1.6+.35*t, -9.4+.25*t, 5.4-.55*t])+hand(t, .03); look(c, p, (.1, 0, z(t)+.9-.25*t)); return dict(zone='sun', surf=S, sun=SUN, beams=cap.beams(), beam=.5, snow=.7, focus=9., grade=dict(exposure=1.0, contrast=1.12, sat=1.06))
    return f
def s03b():
    S = 26.; tick = sea_light(S, 4.2, 1.05); cap = Capsule(); cap.lamp_power(.35, 600); w = SH.whale_shark(9.); c = camera(23); rm = SH.School('fusilier', 26, lambda t: (P0(t), np.tile(FW, (26, 1))+.05*np.sin(t*2+np.arange(26)[:, None])), 3); g = np.random.default_rng(2); off = np.c_[-g.uniform(.2, 5, 26), g.uniform(-1.3, 1.3, 26), g.uniform(-1.7, -.9, 26)]; A, B = np.array([-3.4, 12.5, 8.6]), np.array([2.75, -6.2, 6.7]); FW = nrm(B-A); LF = nrm(np.cross([0, 0, 1], FW)); UP = np.cross(FW, LF); pos = lambda t: A+(B-A)*(t+.35)/4.9
    def P0(t): return pos(t)+off[:, :1]*FW+off[:, 1:2]*LF+off[:, 2:]*UP
    def f(t):
        tick(t+8); q = pos(t); w.pose(t, q+np.array([0, 0, .12*math.sin(t)]), FW, (.16, 0, 1)); rm.pose(t); cap.pose((-3.1+.1*t, 4.2, 5.9-.5*t), -.75, 0, .02*math.sin(t)); p = np.array([.2, -6.8, 6.3-.18*t])+hand(t, .03); k = e01(t/4.2); look(c, p, lerp(np.array([-1.5, 3., 7.8]), np.array([.35, 0., 6.7]), k)); return dict(zone='sun', surf=S, sun=SUN, beams=cap.beams(), beam=.5, snow=.8, focus=6., grade=dict(exposure=1.0, contrast=1.14, sat=1.05))
    return f
def s03c():
    S = 30.; tick = sea_light(S, 4.4, 1.05); ck = Cockpit(crew=True); M = [SH.manta(4.4), SH.manta(3.9), SH.manta(3.4)]; tu = SH.turtle(1.05); an = SH.School('anthias', 60, flock(60, (5.2, -2.0, 8.7), (-.1, .55, .1), (1.4, 2.2, 1.3), 5, .4)); fu = SH.School('fusilier', 60, flock(60, (9, 4.5, 11.5), (.1, -1.0, 0), (2.4, 3., 1.2), 8, .5)); c = camera(18.5, dof=5)
    def f(t):
        tick(t+14); z = 10.-.45*t; ck.pose((0, 0, z), .03*math.sin(t*.6), 0, .012*math.sin(t)); ck.screens(t+9, 120+16*t, .8); [setattr(o, 'rotation_euler', (0, -.14+.05*math.sin(t*.7+i), (.30 if i else .10)-.16*t*(1 if i else .7))) for i, o in enumerate(ck.crew)]
        for i, (m, x, y0, h) in enumerate(zip(M, (6.6, 9.6, 12.5), (3.6, 5.8, 1.5), (10.4, 12.2, 9.4))): m.pose(t+i*.9+.4, (x-.35*t, y0-1.45*t, h+.10*t-.3*i*.1*t), (-.22, -1, .06), (-.30, 0, 1))
        tu.pose(t, (4.3-.12*t, -1.45+.38*t, 9.05-.05*t), (-.28, 1, .10), (-.45, 0, 1)); an.pose(t); fu.pose(t); p = np.array([-.86+.07*t, 0, z+.16])+hand(t, .004); look(c, p, (1.5, 0, z+.10+.03*t), focus=5.); return dict(zone='sun', near=1.2, surf=S, sun=SUN, snow=.5, shaft=.9, grade=dict(exposure=1.05, contrast=1.12, sat=1.05, vig=.38))
    return f

# ================================================================== twilight and midnight
def deep_light(amb=.02, col=(.25, .55, 1.)): world(tuple(amb*k for k in col), tuple(amb*.15*k for k in col), 1., True)
def boom(loc, at, e=6., angle=46, col=(.92, .97, 1.), size=.05):
    """The capsule's boom light: a real spot that also lights the water in the compositor."""
    l = light('SPOT', e, col, size, loc, at, angle, .7); d = nrm(np.array(at, float)-np.array(loc, float)); return l, dict(o=list(loc), d=list(d), a=angle/2, e=e/900., col=col)
def s04a():
    cap = Capsule(); c = camera(23); deep_light(.10); light('SUN', .5, (.35, .72, 1.), 12, (4, 8, 40), (0, 0, 0)); z = lambda t: -1.25*t; ln = SH.School('lantern', 260, flock(260, (5.0, 1.0, -3.2), (-1.55, -.75, .35), (3.2, 2.2, 2.4), 3, .6)); ln2 = SH.School('lantern', 40, flock(40, (2.6, -5.2, -1.6), (-1.0, -.1, .2), (1.5, .5, 1.0), 6, .3))
    def f(t): cap.pose((0, 0, z(t)), -.62+.06*t, .02*math.sin(t), .02*math.sin(t*1.2)); k = float(ss(.7, 1., t))*(1-.35*float(ss(.78, .82, t))*float(ss(.90, .86, t))); cap.lamp_power(k); ln.pose(t); ln2.pose(t); p = np.array([4.6-.2*t, -7.2+.35*t, z(t)*.92-1.2])+hand(t, .02); look(c, p, (.75, 0, z(t)+.15)); return dict(zone=('twi1', 'twi2', e01(t/3.2)), beams=cap.beams(), surf=60., sun=SUN, shaft=.6, focus=7., amb=1.0, grade=dict(exposure=1.25, contrast=1.12, vig=.40))
    return f
def macro(name, build, size, zone, path, capat, capyaw, cam0, cam1, at0, at1, lens=40, f=2.8, key=None, rim=None, lampw=900, grade={}, extra=None, amb=.012, snow=1., lamp=lambda t: 1., cappitch=0., fill=.5, kg=4.):
    """Creature portrait: the capsule holds station behind the animal, its headlights and boom do the lighting."""
    cap = Capsule(); a = build(); c = camera(lens, near=.005, dof=f); deep_light(amb); D = dur(name); B = []; Ls = []
    for q in (key, rim):
        if q: l, bm = boom(*q); B.append((l, bm, q[2]))
    ex = extra(cap, a) if extra else None; R0 = float(np.linalg.norm(np.array(cam1, float)-np.array(at1, float))); fl = light('AREA', 0, (.80, .92, 1.), R0*.7, (0, 0, 1), (0, 0, 0)); fl.visible_glossy = False; ke = key[2]*kg if key else 1.
    def fr(t):
        k = t/D; ek = e01(k*.86+.07); P = path(t); a.pose(t+.5, *P); cap.lamp_power(lamp(t), lampw); cap.pose(np.array(capat)+np.array([0, 0, -.05*t]), capyaw, cappitch, .012*math.sin(t))
        for i, (l, bm, e) in enumerate(B): l.data.energy = e*lamp(t)*(kg if i == 0 else 1.6); bm['e'] = e*lamp(t)/900*3.
        if ex: ex(t)
        p = lerp(np.array(cam0, float), np.array(cam1, float), ek)+hand(t, size*.012); q = lerp(np.array(at0, float), np.array(at1, float), ek); look(c, p, q, focus=float(np.linalg.norm(p-(np.array(P[0]) if a else q)))-size*.12); v = p-q; sd = np.cross([0, 0, 1.], v); aim(fl, tuple(q+v*.9-sd*.55+np.array([0, 0, R0*.6])), tuple(q)); fl.data.energy = ke*fill*lamp(t); return dict(zone=zone, beams=cap.beams()+[b for _, b, _ in B], focus=float(np.linalg.norm(p-q)), coc=1.6*size/.1*.35+2.2, snow=snow, snowbox=((size*9, 420, size*.006), (size*34, 1100, size*.011), (12., 1600, .006)), fall=size*.10, drift=(size*.10, size*.05), beamfar=14., grade=dict(dict(exposure=1.2, contrast=1.12, vig=.42), **grade))
    return fr
def s04b():
    return macro('s04b', lambda: DP.comb_jelly(.10), .10, 'twi2', lambda t: ((.004*math.sin(t), 0, .004*t), (.55-.03*t, -.25, .80), (.8, .1, -.4)), (-9., 4.2, .7), -1.05, (.05, -.31, -.02), (-.03, -.235, .015), (-.01, 0, .0), (0, 0, .01), 42, 2.0, key=((-.42, .16, .30), (0, 0, 0), .55), rim=((.35, .32, -.10), (0, 0, 0), .45), lampw=420, amb=.05, grade=dict(exposure=1.25, tcap=.5))
def s04c():
    def ex(cap, a): h = DP.hatchetfish(46, flock(46, (.50, .95, .06), (-.24, -.03, .02), (.40, .28, .30), 4, .05, .06)); return lambda t: h.pose(t)
    return macro('s04c', lambda: DP.atolla(.15), .15, 'twi2', lambda t: ((-.01, 0, .02*t), (.30, -.62, .72), (0, 0, 1)), (3.0, 4.6, .3), -2.2, (.10, -.60, .10), (.02, -.47, .13), (.02, .02, -.035), (0, .0, -.02), 34, 2.4, key=((.30, -.35, .50), (0, 0, 0), .9), rim=((-.50, .40, .12), (0, 0, 0), 1.1), lampw=420, amb=.03, extra=ex, grade=dict(exposure=1.15))
def s04d():
    cap = Capsule(); q = DP.giant_squid(2.0); c = camera(22); deep_light(.035); cap.lamp_power(1., 520); cap.cabin_power(.8); l = light('AREA', 420, (.45, .72, 1.), 3, (-6, -7, 6), (0, 0, 0))
    def f(t): cap.pose((0, 0, -.25*t), .06*t, 0, .02*math.sin(t)); k = t/3.4; q.pose(t, (4.9-.2*t, 5.2-3.1*t, 1.25-.45*t+.2*math.sin(t)), (-.10, -1, -.05), (.1, 0, 1)); p = np.array([-3.4+.25*t, -5.4+.15*t, 1.9-.30*t])+hand(t, .025); look(c, p, (3.0, .2, .45-.25*t)); return dict(zone='twi2', beams=cap.beams(), focus=8., snow=1.3, beam=4., grade=dict(exposure=1.55, contrast=1.12, vig=.42))
    return f
def s05a():
    return macro('s05a', lambda: DP.octo('vampire', .13), .30, ('twi2', 'mid', .7), lambda t: ((.03*math.sin(t*.7), 0, .015*t-.01), (.42, -.16, .85), (.78, -.36, -.42)), (-3.4, 4.6, .9), -.95, (.36, -1.02, -.06), (.24, -.76, .03), (-.08, .03, -.05), (-.08, .02, -.03), 34, 2.6, key=((.55, -.55, .60), (0, 0, 0), 4.2), rim=((-.75, .55, .35), (0, 0, 0), 4.2), lampw=800, amb=.012, grade=dict(exposure=1.2))
def s05b():
    P = lambda t: np.array([-.30+.215*t, .10-.05*t, .012*math.sin(t*2)])
    return macro('s05b', lambda: DP.dragonfish(.40), .12, 'mid', lambda t: (P(t), (.93, -.36, .03), (0, 0, 1)), (3.6, 4.4, .8), -2.3, (-.02, -.62, -.03), (.06, -.55, -.01), (-.24, .06, -.02), (-.04, .03, -.03), 36, 2.4, key=((.40, -.30, .32), (0, 0, 0), .60), rim=((-.35, .40, .30), (0, 0, 0), 1.6), lampw=800, amb=.008, grade=dict(exposure=1.25))
def s05c():
    cap = Capsule(); cap.lamp_power(1., 1500); deep_light(.02); g, h = seabed(60, 380, .8, 5, mud("SlopeMud"), .20); rocks(230, 3.2, h, 4, (.006, .11), avoid=.24); A = [DP.giant_isopod(.36), DP.giant_isopod(.30)]; c = camera(30, near=.01, dof=4.5); k, bm = boom((.75, -.95, .85), (0, 0, .05), 3.6); am = DP.Amphipods(12, flock(12, (.1, .7, .28), (-.10, -.05, .0), (.8, .7, .20), 4, .06, .1), .035, 3)
    def f(t):
        for i, (a, p0, fw) in enumerate(zip(A, ((-.16, 0), (-.95, .85)), ((.86, -.40), (.6, -.7)))): d = nrm(np.array(fw)); x, y = p0[0]+d[0]*.075*t, p0[1]+d[1]*.075*t; e = .1; a.pose(t*1.4+i, (x+d[0]*.17, y+d[1]*.17, h(x, y)+.008), (d[0], d[1], (h(x+d[0]*e, y+d[1]*e)-h(x-d[0]*e, y-d[1]*e))/(2*e)))
        am.pose(t); cap.pose((-4.6+.55*t, 5.6-.2*t, 2.9-.16*t), -.72, .30, .02*math.sin(t)); p = np.array([.40-.03*t, -.74+.03*t, h(.4, -.7)+.125+.012*t])+hand(t, .003); look(c, p, (-.06, .06, .10), focus=.62); return dict(zone='mid', beams=cap.beams()+[dict(bm, e=.010)], focus=.7, coc=3., snowbox=((1.6, 420, .0012), (6., 1300, .003), (16., 1600, .006)), beamfar=16., grade=dict(exposure=.92, vig=.42))
    return f
def s05d():
    g = [None]
    def bld(): g[0] = DP.gulper(.80); return g[0]
    def path(t): g[0].gape = .30+.70*float(ss(.25, .95, t)); return ((-.34+.16*t, .30-.16*t, .04-.02*t), (.90, -.42, -.04), (0, .05, 1))
    return macro('s05d', bld, .28, 'mid', path, (-3.6, 4.2, 1.0), -.85, (.22, -1.05, -.08), (.26, -.92, -.04), (-.26, .16, -.03), (-.16, .06, -.05), 32, 2.8, key=((.60, -.60, .55), (0, 0, 0), 2.7, 50), rim=((-.70, .55, .30), (-.1, .1, 0), 4.6, 60), lampw=900, amb=.007, kg=2.4, fill=1.1, grade=dict(exposure=1.7))
def s05e():
    lk = lambda t: float(ss(.45, 1.4, t))
    return macro('s05e', lambda: DP.anglerfish(.18), .18, 'mid', lambda t: ((.055+.018*t, -.03-.012*t, .004*math.sin(t*1.5)), (.60, -.80, .02), (0, 0, 1)), (3.4, 5.0, 1.0), -2.15, (.24, -.56, .035), (.175, -.42, .012), (.055, -.03, .055), (.045, -.02, .015), 36, 2.2, key=((.10, -.62, .55), (0, 0, 0), 1.05), rim=((-.45, .40, .28), (0, 0, 0), 2.6), lampw=700, amb=.004, lamp=lk, grade=dict(exposure=1.25))
def s05f():
    return macro('s05f', lambda: DP.octo('dumbo', .17), .38, ('mid', 'abyss', .3), lambda t: ((-.10+.10*t, .0, .10-.10*t), (.34, -.16, .92), (.88, -.36, -.32)), (-1.6, 5.2, .75), -1.15, (.55, -1.45, -.10), (.45, -1.22, -.12), (-.02, .1, .10), (.0, .06, .02), 30, 4.0, key=((.75, -.60, .75), (0, 0, 0), 3.2, 50), rim=((-.85, .75, .45), (0, 0, 0), 6., 60), lampw=1500, amb=.010, grade=dict(exposure=1.2))

# ================================================================== abyss
def silt(t, t0, c, n=46, seed=0, r=(.5, 1.6), life=5., a=.5, spread=1.8, rise=.22):
    g = np.random.default_rng(seed); o = []
    if t < t0: return o
    q = t-t0; k = 1-math.exp(-1.3*q)
    for i in range(n): th = g.random()*TAU; d = spread*(.55+.6*g.random()); o.append((c[0]+math.cos(th)*d*(.45+.75*k), c[1]+math.sin(th)*d*(.45+.75*k), c[2]+.05+rise*g.random()*2.2*k, (r[0]+(r[1]-r[0])*g.random())*(.35+.75*k), a*(.35+.65*g.random())*min(1, q*2.5)*max(0, 1-q/life)))
    return o
def s06a():
    cap = Capsule(); cap.lamp_power(1., 2600); deep_light(.030); g, h = seabed(150, 520, 1., 2, mud("AbyssMud", (.34, .29, .22), (.20, .165, .125))); rocks(420, 11, h, 6, (.03, .30), avoid=.5); c = camera(20); pg = [DP.sea_pig(.16) for _ in range(5)]; g0 = np.random.default_rng(3); pp = [(-2.8, -6.6), (-1.9, -5.7), (-3.4, -5.0), (1.2, -7.1), (2.4, -5.6)]
    def f(t):
        z = 7.6-1.22*t-.10*math.sin(t); cap.pose((0, 2.2, max(h(0, 2.2)+2.3, z)), -1.95+.05*t, .16, .015*math.sin(t)); [a.pose(t+i, (x+.02*t, y, h(x, y)+.0), (1, .3*math.sin(i*2), 0)) for i, (a, (x, y)) in enumerate(zip(pg, pp))]; p = np.array([-1.5+.22*t, -10.2+.45*t, h(-1, -10)+1.25])+hand(t, .02); look(c, p, (0, 2, 3.1-.36*t)); return dict(zone='abyss', beams=cap.beams(), beam=.75, focus=9., snow=1.5, beamfar=30., fall=.10, silt=silt(t, 2.9, (0, 1.2, h(0, 1)), 40, 1, (.7, 1.8), 6, .30, 2.4), grade=dict(exposure=1.35, contrast=1.12, vig=.42))
    return f
def s06b():
    cap = Capsule(); cap.lamp_power(1., 1700); deep_light(.012); g, h = seabed(70, 400, .6, 8, mud("AbyssMud", (.34, .29, .22), (.20, .165, .125))); rocks(260, 3, h, 9, (.006, .07), avoid=.3); a = DP.tripod(.36); c = camera(32, near=.01, dof=4.); k, bm = boom((.85, -.75, .85), (0, 0, .35), 3.0)
    def f(t): a.pose(t, (.10, -.02, h(0, 0)-.004), (.80, -.60, 0)); cap.pose((-3.0+.18*t, 5.6, 1.75), -1.0, .12, .01*math.sin(t)); q = e01(t/3.); p = lerp(np.array([.42, -1.16, .10]), np.array([.16, -1.05, .20]), q)+hand(t, .004); look(c, p, lerp(np.array([-.04, .05, .27]), np.array([-.03, .04, .30]), q), focus=1.08); return dict(zone='abyss', beams=cap.beams()+[dict(bm, e=.012)], focus=1.1, coc=4., snow=1.4, snowbox=((2., 480, .0014), (7., 1500, .003), (18., 1800, .006)), beamfar=18., fall=.05, grade=dict(exposure=.90, vig=.42))
    return f
def s06c():
    cap = Capsule(); cap.lamp_power(1., 1700); deep_light(.012); g, h = seabed(70, 420, .5, 12, mud("AbyssMud", (.34, .29, .22), (.20, .165, .125), 1.6)); rocks(300, 2.4, h, 11, (.004, .05), avoid=.12); A = [DP.sea_pig(.12*k) for k in (1, .85, 1.1, .9, .8)]; P = [(-.02, 0), (-.27, .24), (.26, .36), (-.12, .62), (.42, .80)]; c = camera(33, near=.01, dof=3.6); k, bm = boom((.45, -.45, .55), (0, 0, .05), .75); am = DP.Amphipods(26, flock(26, (.45, .15, .17), (-.16, .02, .012), (.55, .5, .14), 5, .05, .12), .045, 2)
    def f(t): [a.pose(t+i*1.3, (x+.016*t, y-.006*t, h(x, y)-.002), (.86, -.42+.25*math.sin(i*2.2), 0)) for i, (a, (x, y)) in enumerate(zip(A, P))]; am.pose(t); cap.pose((2.6, 5.4, 1.6), -2.0, .12, .01*math.sin(t)); q = e01(t/3.); p = lerp(np.array([.20, -.44, .055]), np.array([.10, -.36, .085]), q)+hand(t, .002); look(c, p, lerp(np.array([-.03, .05, .05]), np.array([-.02, .07, .052]), q), focus=.40); return dict(zone='abyss', beams=cap.beams()+[dict(bm, e=.004)], focus=.42, coc=2.2, snow=1.3, snowbox=((.9, 420, .0007), (5., 1400, .002), (16., 1800, .006)), beamfar=18., fall=.03, grade=dict(exposure=.78, vig=.42))
    return f
def s06d():
    cap = Capsule(); cap.lamp_power(1., 5200); deep_light(.045); m = rockmat(); q = np.linspace(-1, 1, 460); gx = np.concatenate([np.linspace(-40, 8, 150), np.linspace(8, 34, 220)[1:], np.linspace(34, 60, 30)[1:]]); gy = np.sign(q)*(np.abs(q)*.2+.8*np.abs(q)**2.4)*90; X, Y = np.meshgrid(gx, gy, indexing='ij'); ed = 15+4.5*(fbm(np.stack([Y*.05, 0*Y, 0*Y], -1), 4, 3)-.5)*3+2.5*(fbm(np.stack([Y*.3, 0*Y, 0*Y], -1), 3, 7)-.5); dn = np.clip(X-ed, 0, None); r = fbm(np.stack([X*.3, Y*.12, 0*X], -1), 5, 4); Zz = hfield(X, Y, 21, .7)-dn**1.35*(1.5+2.2*r)-ss(0, 2.5, dn)*1.6*r; b = MB(); b.grid(np.stack([X, Y, Zz], -1), m); b.obj("edge", recalc=False); rocks(260, 12, lambda x, y: float(hfield(np.array([x]), np.array([y]), 21, .7)[0]) if x < 13 else -30, 5, (.05, .7), m); c = camera(20); light('SUN', .22, (.35, .70, 1.), 12, (-30, 20, 40), (0, 0, 0)); fl = light('AREA', 260, (.45, .75, 1.), 4, (0, 0, 0), (1, 0, 0))
    def f(t): x = 1.5+4.3*t; aim(fl, (x-7, -6, 8), (x, 0, 3.5)); cap.pose((x, 0, 3.7-.05*t-.35*float(ss(2, 3.4, t))), 0, .10+.16*float(ss(1.2, 3.2, t)), .02*math.sin(t)); p = np.array([x-9.5-.3*t, -2.6+.3*t, 6.0+.35*t])+hand(t, .03); look(c, p, (x+7.5, 0, 1.3-1.3*float(ss(.8, 3.3, t)))); return dict(zone=('abyss', 'hadal', e01(t/3)), beams=cap.beams(), focus=10., snow=1.2, beam=.55, beamfar=36., grade=dict(exposure=1.45, vig=.42))
    return f

# ================================================================== hadal
def s07a():
    cap = Capsule(); cap.lamp_power(1., 26000); m = rockmat(); cliff(300, 230, 30, 1, 3, 13., m, z0=-120, y0=70, lean=.16); cliff(300, 230, -31, -1, 8, 14., m, z0=-120, y0=70, lean=.13); cliff(170, 230, 0, 1, 5, 14., m, z0=-120, y0=0, lean=.12); o = bpy.data.objects["cliff.002"]; o.matrix_world = Matrix.Translation((0, 150, 0))@Matrix.Rotation(math.pi/2, 4, 'Z'); world((.030, .085, .14), (.0008, .003, .006), 1., True); light('SUN', 19., (.35, .70, 1.), 9, (60, -30, 120), (0, 0, 0)); light('SUN', 6., (.30, .65, 1.), 30, (-40, -60, 60), (0, 0, 0)); [setattr(o.data, 'use_shadow', False) for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']; c = camera(17.5)
    def f(t): z = 21-4.6*t; cap.pose((1.5, 26, z), -2.25+.05*t, .22, .01*math.sin(t)); p = np.array([-6.+.5*t, -34+1.1*t, 13.-2.6*t])+hand(t, .06); look(c, p, (.5, 30, 7.0-4.2*t)); return dict(zone='hadal', fog=.50, amb=1.6, beams=cap.beams(), beam=1.9, beamfar=80., snow=1., snowbox=((9., 700, .005), (34., 2000, .010), (80., 1600, .02)), snowgain=2.4, fall=.10, focus=50., grade=dict(exposure=1.7, contrast=1.15, vig=.46))
    return f
def s07b():
    cap = Capsule(); cap.lamp_power(1., 1700); deep_light(.012); m = rockmat(); w = cliff(24, 14, 3.6, 1, 4, 1.5, m, 200, 200, z0=-7, lean=.10); w.matrix_world = Matrix.Rotation(.95, 4, 'Z'); a = [DP.snailfish(.26), DP.snailfish(.21)]; am = DP.Amphipods(34, flock(34, (.55, .55, -.02), (-.10, -.06, .03), (.9, .7, .6), 8, .08, .14), .042, 5); c = camera(32, near=.01, dof=3.4); k, bm = boom((.65, -.60, .55), (0, 0, 0), .85); k2, bm2 = boom((-.60, .55, .40), (0, 0, 0), 2.0, 60)
    def f(t): a[0].pose(t, (.06+.075*t, -.02-.028*t, .01+.012*math.sin(t)), (.88, -.46, .04), (.05, -.1, 1)); a[1].pose(t+2, (-.34+.05*t, .62-.02*t, .20-.02*t), (.75, -.62, -.1)); am.pose(t); cap.pose((-2.6, 4.7, 1.1-.05*t), -1.02, .10, .01*math.sin(t)); q = e01(t/3.); p = lerp(np.array([.36, -.74, -.035]), np.array([.33, -.60, .005]), q)+hand(t, .003); look(c, p, lerp(np.array([-.04, .03, .02]), np.array([.10, .0, .01]), q), focus=.68); return dict(zone='hadal', beams=cap.beams()+[dict(bm, e=.005), dict(bm2, e=.008)], focus=.7, coc=3.2, snow=1.3, snowbox=((1.6, 440, .0011), (6., 1500, .003), (18., 1700, .006)), beamfar=16., fall=.03, grade=dict(exposure=.85, vig=.42))
    return f
def trench_floor(seed=31, wl=True):
    m = rockmat(); g, h = seabed(130, 460, 1.1, seed, mud("HadalMud", (.36, .30, .21), (.21, .17, .12))); rocks(300, 14, h, 7, (.05, .8), m, avoid=2.2); return m, h
def s07c():
    cap = Capsule(); cap.lamp_power(1., 2400); deep_light(.028); m, h = trench_floor(); cliff(120, 70, 17, 1, 5, 7., m, z0=-6, y0=20); cliff(120, 70, -19, -1, 9, 7., m, z0=-6, y0=20); c = camera(21); light('AREA', 120, (.5, .78, 1.), 4, (-5, -9, 7), (0, 0, 1)); am = DP.Amphipods(24, flock(24, (-.6, -5.3, h(0, -5)+.45), (.15, .05, .04), (1.0, .8, .4), 3, .1, .2), .05, 6); z0 = h(0, 0)+1.70
    def f(t): z = z0+max(0, 1.75*(1-t/1.15))**1.2 if t < 1.15 else z0-.0+.05*math.exp(-(t-1.15)*4)*math.cos((t-1.15)*9); cap.pose((0, 0, z), -1.85, 0, .008*math.sin(t*2)); am.pose(t); p = np.array([-.9+.12*t, -7.1+.25*t, h(-.9, -7)+1.45-.05*t])+hand(t, .012)+(np.array([0, 0, .02])*math.sin(t*40)*math.exp(-(t-1.15)*7) if t > 1.15 else 0); look(c, p, (.1, 0, z0+.55)); return dict(zone='hadal', beams=cap.beams(), beam=.9, focus=6., snow=1.2, silt=silt(t, 1.0, (0, -.3, h(0, 0)), 70, 2, (.5, 1.5), 7, .55, 2.0, .3), grade=dict(exposure=1.35, vig=.44))
    return f

# ================================================================== the unknown
def s08a():
    ck = Cockpit(crew=True, full=False); world((.0008, .003, .006), (0, 0, 0), 1.); c = camera(38, near=.01, dof=1.8); fl = light('AREA', 1.6, (.55, .80, 1.), .5, (-.5, .3, .9), (.5, 0, -.4)); S = ck.scr["Sonar"][1]
    def f(t): ck.screens(t+4.2, 10935, .92, blip=float(ss(.35, .60, t)), ang=38, rng=.58+.03*t, size=.9+.10*t); ck.pose((0, 0, 0)); q = e01(t/2.2); p = lerp(np.array([.13, .13, .10]), np.array([.24, .05, .02]), q)+hand(t, .002); look(c, p, lerp(S+[0, .0, .01], S, q), focus=float(np.linalg.norm(p-S))); [setattr(o, 'rotation_euler', (0, .12, -.3 if i else .3)) for i, o in enumerate(ck.crew)]; return dict(air=1, grade=dict(exposure=1.05, contrast=1.14, vig=.45, bloom=.16))
    return f
from titan_shots import f1, f2, f3, f4, k1, s08g
def livery_box(sc, ship):
    """Screen area (0-1, y up) holding every part of the livery that faces the camera, or None. ship: also the ship's markings."""
    import capsule, env; from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); c = sc.camera; P = []
    for s, sub in [(x, 1) for x in capsule.BUILT[-1:]]+[(x, 0) for x in env.BUILT[-1:] if ship]:
        L = s.root.matrix_world.inverted()@c.matrix_world.translation; see = dict(L=L.y < -1.2, R=L.y > 1.2, S=L.x < -1.5, F=True)
        for k, o in s.brand.items():
            if not see[k]: continue
            v = [q.co for q in o.data.vertices]; v = list(v)[::7]+[v[0], v[-1]] if len(v) > 8 else v
            if k == 'F': v = [Vector((1.03, y, z)) for y in (-.7, .7) for z in (1.30, 1.94)]
            if sub and k in 'LR': v = v+[Vector((x, -1.40 if k == 'L' else 1.40, z)) for x in (-.75, .65) for z in (-.04, .25)]      # the older, larger name sat here
            q = [w2c(sc, c, o.matrix_world@x) for x in v]; q = [x for x in q if x.z > .02]
            if q: b = (min(x.x for x in q), min(x.y for x in q), max(x.x for x in q), max(x.y for x in q)); P += [b] if b[2] > 0 and b[0] < 1 and b[3] > 0 and b[1] < 1 else []
    if not P: return None
    g = 80 if c.data.dof.use_dof and not ship else 16; b = [min(p[0] for p in P)-g/720, min(p[1] for p in P)-g/1280, max(p[2] for p in P)+g/720, max(p[3] for p in P)+g/1280]; return [float(min(1, max(0, x))) for x in b]
def main():
    A = argparse.ArgumentParser(); A.add_argument("shot"); A.add_argument("--step", type=int, default=1); A.add_argument("--off", type=int, default=0); A.add_argument("--spp", type=int); A.add_argument("--pct", type=int, default=100); A.add_argument("--frames"); A.add_argument("--threads", type=int, default=0); A.add_argument("--livery", action="store_true", help="render only the area around the capsule livery, as patches for finished plates"); A.add_argument("--meta", action="store_true", help="write only camera and light data for the odd in-between frames"); A.add_argument("--out", default=os.path.join(WORK, "plates")); a = A.parse_args()
    s, e, d = TL[a.shot]; n = e-s+d; a.off, a.step = (1, 2) if a.meta else (a.off, a.step); fr = [int(x) for x in a.frames.split(",")] if a.frames else list(range(a.off, n, a.step)); out = os.path.join(a.out, a.shot); os.makedirs(out, exist_ok=True); fr = [f for f in fr if not os.path.exists(f"{out}/{f:04d}.json")]
    if not fr: print("SKIP", a.shot); return
    t0 = time.time(); reset(); import organic; organic._EYE.clear(); fn = globals()[a.shot](); [(setattr(o, 'visible_glossy', False), setattr(o, 'visible_transmission', False)) for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and a.shot[:3] not in ('s01', 's02')]; print("BUILD", a.shot, round(time.time()-t0, 1), flush=True); cycles(720, 1280, a.pct, a.spp or SPP.get(a.shot, 4), 1, 6, a.threads); sc = bpy.context.scene
    for f in fr:
        t1 = time.time(); t = f/30.; sc.cycles.seed = f; m = fn(t); m.update(t=t, f=s+f, cam=cam_info(sc.camera)); p = f"{out}/{f:04d}"
        if a.meta: m["tween"] = 1; json.dump(m, open(p+".json", "w"), default=float); continue
        if a.livery:
            bx = livery_box(sc, a.shot in ('s01a', 's02b'))
            if bx is None: json.dump(dict(box=None), open(p+".json", "w")); continue
            r = sc.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = bx; m = dict(box=bx)
        sc.render.filepath = p+".exr"; t2 = time.time(); bpy.ops.render.render(write_still=True); json.dump(m, open(p+".json", "w"), default=float); print("FRAME", a.shot, f, "pose %.1f render %.1f" % (t2-t1, time.time()-t2), flush=True)
    print("DONE", a.shot, flush=True)
if __name__ == "__main__": main()
