"""Builds one stage of the big-dam story and renders a still: scene.py SHOT out.png [--w 720 --spp 48]"""
import sys, os, argparse, math, time, bpy, bmesh, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=48); a = ap.parse_args()
from common import fbm, ss, lerp; from big import *; from mesh import *; import bigmat, props, rocks, kit
from materials import M
RS = np.random.RandomState; T0 = time.time()
# lvl: (upstream, downstream) water level, None = dry between cofferdams;  sun = (elevation, azimuth the light comes from, 0 = +y, 90 = +x)
SHOTS = {
 '1_stones': dict(cam=((-7, -62, 11.5), (2, 40, 1.5)), fov=54, lvl=(0, 0), sun=(42, 215), ter={}),
 '2_washaway': dict(cam=((-20, -40, 14), (1.5, 6, 2.5)), fov=50, lvl=(0, 0), sun=(42, 215), ter={}),
 '3_tunnel': dict(cam=None, fov=62, lvl=(0, 0), sun=(44, 95), ter=dict(site=1, approach=1, plug=1)),
 '4_river_turns': dict(cam=((-34, 322, 122), (47, 92, -17)), fov=53, lvl=(4.5, None), sun=(46, 300), ter=dict(site=1, approach=1, up=1, dn=1)),
 '5_dry_bed': dict(cam=((-34, -212, 62), (3, 10, -4)), fov=50, lvl=(4.5, 0), dry=True, sun=(44, 222), ter=dict(site=1, approach=1, up=1, dn=1)),
 '6_rising': dict(cam=((-46, -196, 58), (4, 0, 27)), fov=50, lvl=(4.5, 0), dry=True, sun=(40, 226), ter=dict(site=1, approach=1, up=1, dn=1)),
 '7_pressure': dict(cam=((196, -4, 44), (0, -4, 33)), fov=51, lvl=(54, -3), sun=(45, 110), ter=dict(site=1), cut=0.),
 '8_lake': dict(cam=((-76, -214, 128), (-6, 60, 24)), fov=53, lvl=(56, 0), sun=(40, 228), ter=dict(site=1)),
 '9_city': dict(cam=((-10, -660, 112), (0, -80, 20)), fov=46, lvl=(56, 0), sun=(3, 285), ter=dict(site=1), night=True),
}
K = a.shot; S = SHOTS[K]; TER = S['ter']; cut = S.get('cut'); night = S.get('night'); built = K in ('7_pressure', '8_lake', '9_city')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bigmat.build(); H = lambda x, y: terrain(x, y, **TER)

# ---------------------------------------------------------------- sky and sun
wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True; t = wd.node_tree; t.nodes.clear(); n_ = t.nodes.new; L_ = t.links.new
tc = n_('ShaderNodeTexCoord'); mp = n_('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(205)); im = n_('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(A + '/hdr/' + ('qwantani_dusk_1_puresky' if night else 'kloofendal_48d_partly_cloudy_puresky') + '.exr'); cl = n_('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs[0].default_value = 1; cl.inputs[7].default_value = (1.35, 1.35, 1.35, 1)
bg = n_('ShaderNodeBackground'); bg.inputs[1].default_value = .09 if night else 1.; o = n_('ShaderNodeOutputWorld'); L_(tc.outputs['Generated'], mp.inputs[0]); L_(mp.outputs[0], im.inputs[0]); L_(im.outputs[0], cl.inputs[6]); L_(cl.outputs[2], bg.inputs[0]); L_(bg.outputs[0], o.inputs[0])
if night:      # painted dusk: warm band on the horizon into deep blue
    sx = n_('ShaderNodeSeparateXYZ'); L_(tc.outputs['Generated'], sx.inputs[0]); rp = n_('ShaderNodeValToRGB'); L_(sx.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (1., .38, .13, 1); e[1].position = .7; e[1].color = (.012, .028, .10, 1)
    for q_, c_ in ((.09, (.80, .30, .18, 1)), (.19, (.36, .18, .26, 1)), (.33, (.08, .09, .22, 1))): e.new(q_).color = c_
    L_(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .62
sl = bpy.data.lights.new('sun', 'SUN'); sl.angle = math.radians(1.2); so = bpy.data.objects.new('sun', sl); sc.collection.objects.link(so); el, az = [math.radians(v) for v in S['sun']]; so.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); sl.energy = .25 if night else 4.6; sl.color = (1, .55, .35) if night else (1, .93, .82)
set_haze(*((250, 1700, (.30, .15, .17), .5) if night else (160, 1700, (.55, .68, .82), 1.)))

# ---------------------------------------------------------------- terrain
xs = spaced(-1300, 1300, 1.0, -120, 140, 1.035, 15); ys = spaced(-1000, 2300, 1.0, -170, 215, 1.03, 15)
if cut is not None: xs = np.append(xs[xs < cut - .4], cut)
X, Y = np.meshgrid(xs, ys); Z = H(X, Y); gy, gx = np.gradient(Z, ys, xs); slp = np.hypot(gx, gy); d = rd(X, Y); site = TER.get('site', 0) * ss(-330, -280, Y) * ss(330, 270, Y); ap_a, ap_c = portal_ac(X, Y)
wl = np.where(Y > 0, S['lvl'][0], S['lvl'][1] or 0); fill = np.zeros_like(X)
for k_, y0, w_ in (('up', UC, 38), ('dn', DC, 28)):
    if TER.get(k_): fill = np.maximum(fill, ss(w_ + 3, w_ - 3, np.abs(Y - y0)) * (d < 4))
near = np.exp(-np.maximum(d, 0) / 14); bedm = ss(3.5, .5, d) * (1 - fill) * ss(800, 700, Y); road = site * ss(11, 13.5, d + 5 * 0) * ss(29, 26, d) * ss(.7, .3, slp)
dirt = np.clip(np.maximum(road, fill * .75) + site * .55 * ss(60, 20, d) * (d > 0) + (S.get('dry', 0)) * .55 * ss(2, -4, d) * ss(DC, DC + 20, Y) * ss(UC, UC - 20, Y), 0, 1)
if TER.get('approach'): m = (ap_a > -120) & (ap_a < 60) & (np.abs(ap_c) < 60) & (d > 2); dirt = np.where(m, .25, dirt)
rock = np.clip(ss(.95, 1.5, slp) * (1 - .6 * road) + fill * .5 * ss(.3, .5, slp), 0, 1); wet = ss(2.2, .2, Z - np.where(S.get('dry') and 1, np.where((Y < UC) & (Y > DC), -8.5, wl), wl)) * (d < 25)
q = lambda f, o, sd: np.clip(.5 + .5 * fbm(X * f, Y * f, o, sd), 0, 1)[..., None]; C = lambda *c: np.array(c); g = lerp(C(.030, .085, .012), C(.12, .20, .026), q(.03, 5, 201)); g = lerp(g, C(.018, .055, .009), ss(.4, .62, q(.11, 4, 202)))
F = grid_faces(len(ys), len(xs)); hole = np.zeros(len(F), bool)
if TER.get('approach'): ac, cc = ap_a.ravel()[F].mean(1), ap_c.ravel()[F].mean(1); hole = (np.abs(cc) < 13) & (ac > 4.) & (ac < 12)
raw_mesh('terrain', np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), F[~hole], M['bterrain'], True, {'mask': (np.stack([bedm.ravel(), rock.ravel(), dirt.ravel()], 1), 'FLOAT_COLOR'), 'gcol': (g.reshape(-1, 3), 'FLOAT_COLOR'), 'wet': (np.clip(wet, 0, 1).ravel(), 'FLOAT')})

# ---------------------------------------------------------------- river
def river():
    Lu, Ld = S['lvl']; ox = spaced(-420 if Lu > 10 else -130, 420 if Lu > 10 else 130, .8, -44, 44, 1.05, 6); wy = spaced(-1000, 2300, .8, -140, 210, 1.03, 12); OX, WY = np.meshgrid(ox, wy); WX = xc(WY) + OX
    if cut is not None: WX = np.minimum(WX, cut)
    x, y = WX.ravel(), WY.ravel(); tz = H(x, y); gap = (y < 10) & (y > -48) if built else ((y < UC) & (y > DC) if TER.get('up') else np.zeros(len(x), bool)); z = np.where(y > 0, Lu, 0 if Ld is None else Ld).astype(float); dep = np.maximum(z - tz, 0)
    foam = np.zeros(len(x)); mud = np.zeros(len(x)); spd = np.full(len(x), .5); dd = rd(x, y); foam += .35 * ss(-7, 0, dd) * (Lu < 10) + .5 * ss(.35, .75, fbm(x / 14, y / 45, 3, 7)); fa = np.stack([x * .16, y * .055, 0 * x], 1)
    if K == '4_river_turns':
        from scipy.interpolate import CubicSpline
        P = np.array([(0, 900), (-6, 420), (-4, 300), (4, 235), (28, 186), (60, 153.5), (92, 120), (120, 90)], float); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; ug = np.arange(0, u[-1], 1.5); c = CubicSpline(u, P)(ug); from scipy.spatial import cKDTree; dn, i = cKDTree(c).query(np.stack([x, y], 1)); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; nn = (x - c[i, 0]) * -tg[i, 1] + (y - c[i, 1]) * tg[i, 0]
        e = u[-2] - ug[i]; w_ = lerp(16, 40, ss(40, 170, e)); fa = np.stack([nn / w_ * 5.5, ug[i] * .055, 0 * x], 1); core = ss(1.05, .55, np.abs(nn) / w_); fast = ss(190, 30, e); foam = np.clip(core * fast * .75 + .35 * ss(-6, 0, dd) + .6 * fast * ss(.5, .95, np.abs(nn) / w_) * core + .5 * ss(45, 5, e) * core, 0, 1.); spd = .3 + .7 * core * fast; z += core * fast * (.9 * fbm(nn / 4, ug[i] / 9, 3, 5)) - 2.0 * ss(60, 0, e) * core
        ed = ss(1, 7, np.abs(y - UC)); foam *= ed
    elif K == '2_washaway':
        k = ss(5, -3, y); w_ = 3.4 + .10 * np.maximum(-y + 4, 0); cx_ = .10 * np.minimum(y, 0) - 1.2 * np.sin(y / 13.); mud = np.exp(-((x - cx_) / w_)**2) * k * (1.0 - .6 * ss(5, 75, -y)); r = np.hypot((x - 0) / 6.5, (y - 3) / 5); foam = np.maximum(foam, .95 * np.exp(-((r - 1) / .28)**2)); v = np.abs(np.abs(x) - 5.5 - .33 * np.maximum(4 - y, 0)); foam = np.maximum(foam, .5 * np.exp(-(v / 1.6)**2) * ss(9, 3, y) * ss(-45, 0, y)); z += .55 * np.exp(-((r - 1.05) / .3)**2) * ss(-2, 5, y) + .25 * fbm(x / 3, y / 5, 3, 6)
    elif K == '1_stones':
        for (cx_, cy_, rr, am) in SPL: r = np.hypot(x - cx_, y - cy_); foam = np.maximum(foam, am * (np.exp(-((r - rr) / 1.1)**2) + .7 * np.exp(-((r - rr * 1.8) / .7)**2) + .8 * (r < rr))); z += am * (.55 * np.exp(-((r - rr) / .8)**2) + .22 * np.cos((r - rr) * 1.6) * np.exp(-np.abs(r - rr) / 5))
        z += .28 * fbm(x / 6, y / 11, 3, 6)
    elif built and cut is None: k = np.exp(-(np.maximum(np.abs(x) - 26, 0) / 7)**2) * ss(-190, -95, y) * (y < 0); foam = np.maximum(foam * (y < 0), 1.1 * k); z += k * .9 * fbm(x / 5, y / 6, 3, 5)
    z = np.where(gap | (dep <= 0) & (tz > z + 6), tz - 5, z); Fw = grid_faces(len(wy), len(ox)); al = (x[Fw].max(1) - x[Fw].min(1) > 1e-4) & (rd(x, y)[Fw].min(1) < (420 if Lu > 10 else 25) if True else True); al &= ~gap[Fw].any(1)
    al |= (dep[Fw].max(1) > 0) & ~gap[Fw].any(1) & (x[Fw].max(1) - x[Fw].min(1) > 1e-4)
    al &= y[Fw].max(1) < 820
    if K == '3_tunnel': aa, cc = portal_ac(x, y); al &= ~((aa > -66) & (np.abs(cc) < 70))[Fw].any(1)
    raw_mesh('river', np.stack([x, y, z], 1), Fw[al], M['bwater'], True, {'fa': (fa, 'FLOAT_VECTOR'), 'wd': (np.stack([foam, np.clip(dep / 9, 0, 1), spd], 1), 'FLOAT_COLOR'), 'mud': (mud, 'FLOAT')})
SPL = [(-6.5, -14, 3.6, 1.), (3.2, -4, 2.4, .55)]
river()
if TER.get('approach') and not K == '4_river_turns' and S['lvl'][0] < 10 and K != '3_tunnel': pass

# ---------------------------------------------------------------- rocks and forest
src = rocks.import_rocks()
def lod(me, name, tris, mat):
    o = bpy.data.objects.new(name, me.copy()); sc.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(mat); n = len(o.data.polygons)
    if n > tris: md = o.modifiers.new('d', 'DECIMATE'); md.ratio = tris / n; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); o.location = (0, 0, -900); return o
bank = [lod(src[n], 'bk_' + n, 1100, rocks.rock_mat(src[n], 'bm_' + n, (1.05, .98, .92), v, 0)) for n, v in (('boulder_01', 1.15), ('namaqualand_boulder_03', 1.0), ('namaqualand_boulder_06', .95), ('namaqualand_boulder_02', 1.2), ('rock_07', 1.1), ('rock_09', 1.))]
CP = np.array(S['cam'][0]) if S['cam'] else np.array([0, 200, 20.]); CT = np.array(S['cam'][1]) if S['cam'] else np.array([92, 120, 0.])
def visible(x, y, half=.62):
    v = (CT - CP)[:2]; v = v / np.linalg.norm(v); dx, dy = x - CP[0], y - CP[1]; f = dx * v[0] + dy * v[1]; s = np.abs(-dx * v[1] + dy * v[0]); return (f > -30) & (s < 26 + f * half)
def inst(name, objs, P, Sc, tilt=.0, seed=0):
    q = RS(seed); k = q.randint(0, len(objs), len(P)); Ro = np.stack([q.uniform(-tilt, tilt, len(P)), q.uniform(-tilt, tilt, len(P)), q.uniform(0, 6.28, len(P))], 1)
    for i, o in enumerate(objs):
        m = k == i
        if m.any(): instancer(f'{name}{i}', o, P[m], Ro[m], Sc[m])
def scat(name, n, yr, dr, sr, seed, sink=.35, filt=None):
    q = RS(seed); y = q.uniform(*yr, n); x = xc(y) + q.choice([-1, 1], n) * (hw(y) + q.uniform(*dr, n)); s = sr[0] + (sr[1] - sr[0]) * q.rand(n)**2.4; z = H(x, y); ok = visible(x, y) & (np.ones(n, bool) if cut is None else x < cut - 2); a_, c_ = portal_ac(x, y)
    if TER.get('approach'): ok &= ~((np.abs(c_) < 32) & (a_ > -40) & (a_ < 40)) 
    if built: ok &= ~((y < 16) & (y > -62))
    if filt is not None: ok &= filt(x, y, z)
    Sc = np.stack([s * q.uniform(.8, 1.2, n), s * q.uniform(.8, 1.2, n), s * q.uniform(.6, .9, n)], 1); inst(name, bank, np.stack([x, y, z + Sc[:, 2] * (1 - 2 * sink)], 1)[ok], Sc[ok], .25, seed)
nosite = lambda x, y, z: ~((rd(x, y) > 9) & (rd(x, y) < 30)) if TER.get('site') else np.ones(len(x), bool)
scat('shore', 5000, (-420, 420), (-3, 4), (.5, 2.6), 1); scat('cliff', 1800, (-420, 520), (6, 90), (1.2, 6.5), 2, .5, nosite)
for k_, y0, w_, cr in (('up', UC, 34, 16), ('dn', DC, 25, 9)):
    if TER.get(k_): scat('fill' + k_, 9000, (y0 - w_, y0 + w_), (-76, 2), (.35, 1.5), 5 + w_, .3, lambda x, y, z, y0=y0: np.abs(y - y0) > 7.5)
tr = [props.tree(f'tree{i}', i, h, w, M[m], M['bark'], 1700, 11, .62) for i, (h, w, m) in enumerate(((13, 11, 'leaf'), (15, 11, 'leaf2'), (11, 11, 'leaf'), (14, 9.5, 'leaf2')))]
for o in tr: o.location = (0, 0, -900)
n = 90000; q = RS(21); y = np.where(q.rand(n) < .72, q.uniform(-420, 520, n), q.uniform(-900, 1500, n)); x = xc(y) + q.uniform(-1, 1, n) * np.where(np.abs(y) < 520, 330, 620); dd = rd(x, y); z = H(x, y); s_ = np.hypot(H(x + 2, y) - z, H(x, y + 2) - z) / 2; dens = np.clip(.5 + 1.1 * fbm(x / 45, y / 45, 3, 301), .12, 1); ok = visible(x, y) & (dd > 5) & (s_ < 1.9) & (q.rand(n) < dens) & (z > max(S['lvl'][0] if built else 0, 0) * (y > 0) + .8)
if TER.get('site'): ok &= (dd > 31) | (np.abs(y) > 300)
if TER.get('approach'): a_, c_ = portal_ac(x, y); ok &= ~((a_ > -150) & (a_ < 52) & (np.abs(c_) < 52))
if built or K == '6_rising': ok &= ~((np.abs(y + 15) < 45) & (dd < 85))
if night: ok &= ~((y < -215) & (dd < 200) & (q.rand(n) < .95))
if cut is not None: ok &= x < cut - 7
nearc = np.hypot(x - CP[0], y - CP[1]) > 28; ok &= nearc; inst('forest', tr, np.stack([x, y, z - .5], 1)[ok], q.uniform(.75, 1.3, n)[ok], .06, 31); print('trees', ok.sum(), flush=True)

# ---------------------------------------------------------------- tunnel portal
def portal():
    mb = MB(); W3 = lambda a_, c_, z: (P0[0] + U[0] * a_ + N[0] * c_, P0[1] + U[1] * a_ + N[1] * c_, z); th = np.linspace(math.pi, 0, 25); inn = [(-TR, TF - 3)] + [(TR * math.cos(t_), TS + TR * math.sin(t_)) for t_ in th] + [(TR, TF - 3)]; W_, ZT = 31, BT
    def outp(c_, z):
        if z <= TS: return (math.copysign(W_, c_), z)
        k = min(W_ / max(abs(c_), 1e-6), (ZT - TS) / max(z - TS, 1e-6)); return (c_ * k, TS + (z - TS) * k)
    def ring(a_, pts): return [W3(a_, *p) for p in pts]
    n = len(inn); out = [outp(*p) for p in inn]; V = ring(0, inn) + ring(0, out) + ring(14, inn) + ring(14, out); F_ = []
    for i in range(n - 1): F_ += [(i, i + 1, n + i + 1, n + i), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
    mb.add(V, F_, M['bigcon']); mb.add([W3(-.0, -W_, ZT - .2), W3(0, W_, ZT - .2), W3(15, W_, ZT - .2), W3(15, -W_, ZT - .2)], [(0, 1, 2, 3)], M['bigcon'])
    r2 = [(p[0] * 1.10, TS + (p[1] - TS) * 1.10 if p[1] > TS else p[1]) for p in inn]; V = ring(-.9, inn) + ring(-.9, r2) + ring(.2, inn) + ring(.2, r2); mb.add(V, [f for i in range(n - 1) for f in ((i, i + 1, n + i + 1, n + i), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i), (i, 2 * n + i, 2 * n + i + 1, i + 1))], M['bigcon'])
    for c_ in np.arange(-W_, W_ + .1, 2.6): mb.cyl(W3(.3, c_, ZT), W3(.3, c_, ZT + 1.2), .07, M['crane_y'], 6)
    for z in (ZT + .6, ZT + 1.2): mb.cyl(W3(.3, -W_, z), W3(.3, W_, z), .06, M['crane_y'], 6)
    mb.obj('portal'); sg = kit.logo(W3(-.95, 0, 20.4), 11, (-N[0], -N[1], 0)); return W3
W3 = portal() if TER.get('approach') else None
def bore():
    n1, n2 = 260, 96; ar = np.linspace(-11, 10 * math.pi + 11, n2); th = np.clip(ar / 10, 0, math.pi); dz = np.minimum(ar, 0) + np.minimum(10 * math.pi - ar, 0); aa = np.linspace(1, 190, n1); V = []
    for a_ in aa:
        r = TR - .3 + ss(8, 14, a_) * (1.1 * fbm(np.cos(th) * 2.6 + a_ / 5, np.sin(th) * 2.6 + 7 + dz / 4, 4, 5) + .5 * fbm(ar / 1.3, np.full(n2, a_ / 1.1), 3, 9)); c_, z = r * np.cos(th), TS + r * np.sin(th) + dz; V.append(np.stack([P0[0] + U[0] * a_ + N[0] * c_, P0[1] + U[1] * a_ + N[1] * c_, z], 1))
    raw_mesh('bore', np.vstack(V), grid_faces(n1, n2), M['tunrock'], True); cc_ = np.linspace(-TR - 1, TR + 1, 40); V = np.vstack([np.stack([P0[0] + U[0] * a_ + N[0] * cc_, P0[1] + U[1] * a_ + N[1] * cc_, TF + .8 + .28 * fbm(cc_ / 2.5, np.full(40, a_ / 3), 4, 15) - .25 * np.exp(-((np.abs(cc_ + 1) - 1.5) / .5)**2)], 1) for a_ in aa]); raw_mesh('floor', V, grid_faces(n1, 40), M['tunrock'], True)
if W3: bore()

# ---------------------------------------------------------------- dam
YD = lambda z: 2 - .78 * (54 - z)
def slab(x0, x1, P, mat='bigcon', bev=.12):
    n = len(P); mb = MB(); mb.add([(x0, y, z) for y, z in P] + [(x1, y, z) for y, z in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M[mat]); return mb.obj('mono', bev)
def wallP(h): return [(10, -14), (YD(-14), -14)] + ([(YD(h), h)] if h <= 54 else [(2, 54), (2, h)]) + [(10, h)]
OG = [(10, 44), (8.5, 48), (6, 50), (2.5, 49.4), (-2, 46.6), (-6, 42.8)] + [(YD(z) + .4, z) for z in (38, 32, 26, 20, 14, 8)] + [(-37.5, 4.4), (-41, 2.4), (-45, 1.8), (-49, 2.6), (-52.5, 4.2)]
def sheet(x0, x1, gate=1.):
    P = np.array(OG[1:], float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; nr = np.stack([T_[:, 1], -T_[:, 0]], 1) * -1; nr[nr[:, 1] < 0] *= -1; P = P + nr * 1.1; e = P[-1]; tt = np.linspace(.12, 2.2, 22); jet = np.stack([e[0] - 17 * tt, e[1] + 7 * tt - 4.9 * tt * tt], 1); P = np.vstack([P, jet[jet[:, 1] > -1.5]]); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g_ = np.arange(0, u[-1], .8); Q = np.stack([np.interp(g_, u, P[:, i]) for i in (0, 1)], 1); xx = np.linspace(x0, x1, 30); XX, G = np.meshgrid(xx, g_); jy = ss(75, 100, G); rip = .35 * fbm(XX / 1.3, G / 5, 3, 5) * (1 + 3 * jy); V = np.stack([XX + (XX - (x0 + x1) / 2) * .12 * jy, np.repeat(Q[:, :1], 30, 1), np.repeat(Q[:, 1:], 30, 1) + rip], -1)
    raw_mesh('sheet', V.reshape(-1, 3), grid_faces(len(g_), 30), M['rush'], True, {'st': (np.stack([(XX / 3.2).ravel(), (G / 4.5).ravel(), np.clip(.35 + G / 95, 0, 1).ravel()], 1), 'FLOAT_VECTOR')})
def dam(done):
    for i in range(16):
        x0 = -120 + 15 * i; x1 = x0 + 15; sp = 6 <= i < 10
        if cut is not None:
            if x0 >= cut: continue
            sp = False
        if not done: hgt = [34, 34, 34, 31, 25, 28, 16, 22, 10, 19, 13, 25, 31, 28, 34, 34][i]; slab(x0 + .1, x1 - .1, wallP(hgt)); continue
        slab(x0 + .05, x1 - .05, [(10, -14), (-58, -14), (-58, 1), (-54.5, 3.5)] + OG[::-1] if sp else wallP(62))
        if sp: 
            if night or K == '8_lake' and i in (7, 8): sheet(x0 + 1.6, x1 - 1.6)
    if not done: return
    mb = MB()
    if cut is None:
        for x in np.arange(-30, 31, 15.): prism_x(mb, x - 1.5, x + 1.5, [(12, 40), (12, 63), (-6, 63), (-10, 52), (-8, 42)]); 
        for s in (-1, 1): prism_x(mb, s * 31.6 - .8, s * 31.6 + .8, [(2, 52), (-8, 48), (-44, 9), (-56, 9), (-56, -8), (-20, -8)])
        for i, x in enumerate((-22.5, -7.5, 7.5, 22.5)):
            up = 9 if night or i in (1, 2) else 0; V = [(xx, 3.5 + 3.5 * math.cos(t_) , 55 + up + 5.6 * math.sin(t_)) for t_ in np.linspace(-1.2, 1.2, 9) for xx in (x - 6, x + 6)]; mb.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], M['gate_red']); [mb.box((x, 7.2, 51 + up + k * 2), (12, .4, .3), M['gate_red']) for k in range(5)]
        mb.box((0, 6, 63.4), (64, 8, 1.2), M['bigcon'])
        for x in np.arange(-22.5, 23, 15): mb.box((x, 9, 67.5), (6, 4, 6), M['plaster_white']); mb.box((x, 9, 70.8), (7, 5, .6), M['paint_red'])
        for x in np.r_[np.arange(-118, -30, 11.), np.arange(33, 120, 11.)]: mb.cyl((x, 3, 62), (x, 3, 67), .09, M['steel_dark'], 6); mb.box((x, 4, 67), (.4, 1.8, .2), M['lampw' if night else 'white'])
    e = (120 if cut is None else cut)
    for y in (2.4, 9.6): mb.box(((e - 120) / 2, y, 62.6), (e + 120, .35, 1.2), M['bigcon'])
    # powerhouse at the toe, right bank
    if cut is None: mb.box((56, -62, 6), (36, 17, 20), M['plaster_white']); mb.box((56, -62, 16.6), (38, 19, 1.2), M['paint_blue']); [mb.box((x, -70.6, 8), (3, .2, 7), M['window' if 0 else ('lampw' if night else 'glass')]) for x in np.arange(42, 72, 5.6)]
    mb.obj('crest')
    if cut is None: kit.logo((-50, YD(46) - .9 , 46), 26, (1, 0, 0), (0, .615, .788))
def prism_x(mb, x0, x1, P): n = len(P); mb.add([(x0, y, z) for y, z in P] + [(x1, y, z) for y, z in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M['bigcon'])
if built: dam(True)
elif K == '6_rising': dam(False)

# ---------------------------------------------------------------- shot dressing
def pt(x, y, up=0.): return (x, y, float(H(x, y)) + up)
drops = lod(rocks.river_boulder(0).data, 'drop', 60, M['drops'])
def spray(P, r, seed=0): inst(f'spray{seed}', [drops], np.asarray(P, float), np.asarray(r, float), 1., seed)
def crown(cx_, cy_, R0, h, n, seed):
    q = RS(seed); t_ = q.uniform(0, 6.28, n); u = q.rand(n)**.8; r = R0 * (1 + .75 * u) + q.normal(0, .25, n) * R0 * .35; z = h * 3.6 * u * (1 - u * .72) * q.rand(n)**1.6 * (.75 + .9 * fbm(np.cos(t_) * 2.2 + seed, np.sin(t_) * 2.2, 3, 5)); spray(np.stack([cx_ + r * np.cos(t_), cy_ + r * np.sin(t_), z], 1), .012 + .085 * q.rand(n)**4, seed)
if K == '1_stones':
    for i, (p, r, ro) in enumerate((((-6.5, -14, .5), (2.5, 2.2, 2.0), (0, .2, 1)), ((3.2, -4, 2.6), (2.5, 2.1, 2.2), (.4, .3, 2)), ((-1.2, -20, 13.5), (2.4, 2.1, 2.1), (.9, .5, .4)))):
        o = rocks.river_boulder(i); o.location = p; o.scale = r; o.rotation_euler = ro
    crown(-6.5, -14, 2.7, 3.8, 26000, 1); crown(3.2, -4, 1.9, 1.7, 11000, 2); kit.place(kit.boat(), (17, 52, .15), 2.3, s=1.5)
if K == '2_washaway':
    me = rocks.river_boulder(2); me.location = (0, 3, -.6); me.scale = (4.6, 4.2, 2.9); me.data.materials.clear(); me.data.materials.append(M['fresh']); q = RS(3); mb = MB(); mb.lathe((0, 3, 15.4), (0, 3, 20.2), [(0, .75), (1.5, 2.1), (4.4, 2.2), (4.8, 2.25), (4.8, 2.0), (3.6, 1.9)], M['cab_y'], 28); mb.torus((0, 3, 20.1), (0, 0, 1), 2.22, .14, M['steel_dark'])
    for s in (-1, 1): mb.cyl((s * 2, 3, 20), (0, 3, 24), .09, M['steel_dark'], 6)
    mb.cyl((0, 3, 24), (0, 3, 60), .12, M['steel_dark'], 6); mb.box((0, 3, 24.2), (.9, .7, 1.2), M['paint_red']); mb.obj('bucket'); v_ = np.array([-20, -43.]); v_ /= np.hypot(*v_); kit.logo((v_[0] * 2.28, 3 + v_[1] * 2.28, 18.6), 2.7, (-v_[1], v_[0], 0))
    zz = np.linspace(15.6, 1.4, 60); th = np.linspace(0, 2 * np.pi, 33)[:-1]; V = [((.72 + .5 * ss(5, 1.4, z) + .16 * fbm(np.cos(th) * 2 + 5, np.sin(th) * 2 + z * .35, 3, 4)) * np.array([np.cos(th), np.sin(th)])).T for z in zz]; V = np.vstack([np.c_[v + [0, 3], np.full(32, z)] for v, z in zip(V, zz)]); raw_mesh('pour', V, np.array([(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(59) for j in range(32)]), M['fresh'], True)
    n = 15000; t_ = q.uniform(0, 6.28, n); u = q.rand(n); spray(np.stack([(4.8 + 2.2 * u) * np.cos(t_), 3 + (4.4 + 2 * u) * np.sin(t_), 2.4 * q.rand(n) * 4 * u * (1 - u) * (.4 + .6 * (np.sin(t_) > 0)) * q.rand(n)**.8], 1), .012 + .09 * q.rand(n)**5, 4)
if K in ('4_river_turns', '5_dry_bed', '6_rising', '3_tunnel'):
    T_l, T_t, T_e = kit.truck(0), kit.truck(.72), kit.truck(0, False); E1, E2 = kit.excavator(), kit.excavator(.35, -1.0, -.5, .5); wk = [kit.worker(i, a_) for i, a_ in enumerate((0, .9, .4))]
    def crew(P, seed=0):
        q = RS(seed)
        for x, y in P: kit.place(wk[q.randint(3)], pt(x, y, .05), q.uniform(0, 6.28), s=1.08)
if K == '4_river_turns':
    zc = 16.2
    for x, y, r in ((-26, 60, 0), (-13, 58, 0), (24, 62, math.pi)): kit.place(T_l, (x, y, zc), r)
    for x in (-4, 5): kit.place(T_t, (x, 63.2, zc), -math.pi / 2)
    for x, y, r in ((-52, 128, 1.7), (-51, 160, 1.6), (-54, 95, 1.7)): kit.place(T_e, pt(x, y, .1), r)
    kit.place(E1, (13, 62, zc), 1.7); crew([(-2, 57), (9, 56), (11, 57), (17, 58), (-8, 56)]); q = RS(8); n = 260; kit
    n = 26000; ex = q.rand(n)**.6; c_ = q.uniform(-13, 13, n); a_ = -1 - 34 * (1 - ex); spray([W3(aa, cc, 2.6 + 2.6 * h * e_) for aa, cc, h, e_ in zip(a_, c_, q.rand(n)**2, ex)], .03 + .16 * q.rand(n)**4, 8)
if K == '5_dry_bed':
    q = RS(12)
    for x, y, r in ((-14, -40, 1.3), (-4, -12, 1.5), (12, -58, -1.7), (20, -22, -1.5), (-24, -75, .9), (3, -86, 1.6)): kit.place(T_l if r > 0 else T_e, pt(x, y, .15), r)
    for x, y, r, e_ in ((9, 0, 2.6, E1), (-18, -18, .4, E2), (24, -48, 2.9, E1), (-6, -66, .2, E2)): kit.place(e_, pt(x, y, .1), r)
    crew([(x, y) for x, y in zip(q.uniform(-26, 26, 26), q.uniform(-92, 0, 26))], 2); mb = MB()
    for x in (-20, -17.6, 17.6, 20): P = [(x + .5 * math.sin(y / 9), y, max(float(H(x, y)), -7) + .5) for y in np.arange(-92, -161, -3.)]; mb.tube(P, .42, M['hose'], 9); mb.box((x, -91, float(H(x, -91)) + 1), (1.9, 2.6, 2), M['paint_red'])
    mb.obj('hoses'); kit.place(T_l, (-12, -125, 9.1), 0); kit.place(T_e, (16, -123, 9.1), math.pi)
if K == '6_rising':
    for x, y, h, an, dr in ((-41, 22, 86, -.5, 26), (38, 20, 78, 2.75, 30), (4, -58, 62, 1.9, 12)): kit.place(kit.crane(h, 52, 0, dr, 32), pt(x, y, .5), an)
    for x, y, r in ((-14, -86, 1.2), (12, -78, 1.6), (22, -96, -1.6)): kit.place(T_l, pt(x, y, .15), r)
    kit.place(E1, pt(-4, -74, .1), 1.2); q = RS(5); crew(zip(q.uniform(-24, 24, 14), q.uniform(-100, -70, 14)), 3); kit.place(T_l, (-14, -125, 9.1), 0)
    hs = [34, 34, 34, 31, 25, 28, 16, 22, 10, 19, 13, 25, 31, 28, 34, 34]; mb = MB()
    for i, h in enumerate(hs):
        x0 = -120 + 15 * i; y0 = YD(h)
        for y, s in ((y0 - .1, 1), (10.1, 1)): mb.box((x0 + 7.5, y, h + .8), (14.6, .2, 2.4), M['wood'])
        for k in range(28): mb.cyl((x0 + 1 + (k % 14) * 1.0, y0 + 2 + (k // 14) * 5, h - .2), (x0 + 1 + (k % 14) * 1.0, y0 + 2 + (k // 14) * 5, h + 2.), .05, M['steel_dark'], 4)
        for k in range(3): kit.place(wk[(i + k) % 3], (x0 + 3 + 4 * k + q.rand(), lerp(y0, 10, q.uniform(.3, .8)), h), q.uniform(0, 6), s=1.08)
    mb.obj('forms'); kit.logo((-37.5, YD(20) - .75, 20), 13, (1, 0, 0), (0, .615, .788))
if K == '3_tunnel':
    kit.place(E2, W3(47, 2.5, TF + .75), math.atan2(U[1], U[0]) + .5, s=1.05); kit.place(T_l, W3(26, -4.2, TF + .75), math.atan2(U[1], U[0]) ); q = RS(1)
    for a_, c_ in ((58, -3), (60, -4.2), (66, 5.2), (36, 4.5), (78, -5)): kit.place(wk[int(a_) % 3], W3(a_, c_, TF + .75), q.uniform(0, 6))
    mb = MB()
    for a_ in np.arange(14, 150, 9.):
        for s in (-1, 1):
            p = W3(a_, s * 8.2, 7.2); mb.lathe((p[0], p[1], p[2] - .2), (p[0], p[1], p[2] + .2), [(0, .05), (.08, .19), (.3, .19), (.4, .05)], M['lampw'], 10); l = bpy.data.lights.new('l', 'POINT'); l.energy = 520; l.color = (1, .68, .36); l.shadow_soft_size = .25; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = W3(a_, s * 7.6, 7.0)
    for s in (-1, 1): mb.tube([W3(a_, s * 8.5, 7.5 - .35 * abs(math.sin((a_ - 14) / 9 * math.pi))) for a_ in np.arange(14, 150, 1.5)], .035, M['rubber'], 5)
    mb.tube([W3(a_, 4.5, 11.2) for a_ in np.arange(12, 160, 6.)], 1.0, M['crane_y'], 18); mb.obj('lamps')
    S['cam'] = (W3(88, -1.2, -3.2), W3(20, .3, .8))
if K == '7_pressure':
    mb = MB(); y = np.r_[np.linspace(-260, 330, 700)]; zt = H(np.zeros_like(y), y) + .02; V = np.r_[np.c_[0 * y + .02, y, zt], np.c_[0 * y + .02, y, 0 * y - 110]]; n = len(y); raw_mesh('ground', V, np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]), M['bearth'], False)
    P = wallP(62); mb.add([(.06, yy, z) for yy, z in P], [tuple(range(len(P)))], M['bigcut']); mb.obj('cutface'); y = np.linspace(10, 330, 160); zz = np.linspace(0, 1, 40); YY, G = np.meshgrid(y, zz); bt = np.minimum(H(np.zeros_like(y), y) - .3, 53); Zw = 54 + (bt[None] - 54) * G; raw_mesh('secw', np.stack([0 * YY.ravel() + .05, YY.ravel(), Zw.ravel()], 1), grid_faces(40, 160), M['sec_water'], False, {'dep': ((54 - Zw.ravel()) / 64, 'FLOAT'), 'tm': (np.zeros(YY.size), 'FLOAT')})
    for i, z in enumerate((48, 38, 28, 18, 8, -2)):
        L = 5 + 4.6 * i; w_ = .75 + .13 * i; mb = MB(); yy = 11; mb.add([(1.2, yy, z), (1.2, yy + 3.4 + w_, z + 1.5 * w_ + .6), (1.2, yy + 3.4 + w_, z + .55 * w_), (1.2, yy + 4 + L, z + .55 * w_), (1.2, yy + 4 + L, z - .55 * w_), (1.2, yy + 3.4 + w_, z - .55 * w_), (1.2, yy + 3.4 + w_, z - 1.5 * w_ - .6)], [(0, 1, 2, 3, 4, 5, 6)], M['arrow']); o = mb.obj('arrow'); k_ = i / 5; o.color = (1., .62 - .5 * k_, .12 - .1 * k_, 1)
if K == '8_lake':
    kit.place(kit.boat(), (-20, 95, 56.1), .5, s=2.2); kit.place(kit.boat(), (34, 190, 56.1), 2.0, s=2.2)
if night or K == '8_lake':
    q = RS(6); n = 5000; x = q.uniform(-30, 30, n); spray(np.stack([x, q.normal(-92, 8, n), np.abs(q.normal(0, 3.2, n))], 1)[np.abs(x) < (31 if night else 15)], (.08 + .3 * q.rand(n)**3)[np.abs(x) < (31 if night else 15)], 6)
if night:
    q = RS(77); mb = MB(); done = []; lm = MB()
    for sx in (-1, 1):
        for row in range(7):
            y = -205.
            while y > -760:
                w_ = q.uniform(11, 20); de = q.uniform(11, 17); d_ = 24 + row * 27 + q.uniform(-2, 2); y -= w_ / 2; x = float(xc(y)) + sx * (float(hw(y)) + d_)
                if q.rand() < .9 and np.hypot(x - CP[0], y - CP[1]) > 95:
                    z = float(H(x, y)); h = 3.3 * q.randint(2, 6 + 2 * (row > 1) + 6 * (q.rand() < .22)); 
                    if y < -430: h = min(h, 16)
                    mb.box((x, y, z + h / 2 - 2), (de, w_ - 3, h + 4), M[f'bld{q.randint(4)}']); mb.box((x, y, z + h + .3), (de + .5, w_ - 2.5, .5), M['plaster_white'])
                    if q.rand() < .6: mb.cyl((x + 2, y, z + h), (x + 2, y, z + h + 2.2), 1.1, M['black'], 10)
                y -= w_ / 2 + q.uniform(0, 3)
        for y in np.arange(-190, -760, -13.):
            for d_ in (8.5, 37): x = float(xc(y)) + sx * (float(hw(y)) + d_); z = float(H(x, y)); lm.cyl((x, y, z), (x, y, z + 6.5), .09, M['steel_dark'], 5); lm.lathe((x, y, z + 6.3), (x, y, z + 7), [(0, .1), (.2, .42), (.5, .42), (.7, .1)], M['lampw'], 8)
    mb.obj('city'); yb = -300.; xb = float(xc(yb)); z = 11.; mb = MB(); mb.box((xb, yb, z), (150, 11, 1.4), M['bigcon']); [mb.box((xb + x, yb, 1), (3.2, 9, 20), M['bigcon']) for x in (-36, -12, 12, 36)]
    for x in np.arange(-70, 71, 10.): [lm.lathe((xb + x, yb + s * 5, z + 5.6), (xb + x, yb + s * 5, z + 6.2), [(0, .1), (.2, .4), (.4, .4), (.6, .1)], M['lampw'], 8) or lm.cyl((xb + x, yb + s * 5, z), (xb + x, yb + s * 5, z + 5.6), .08, M['steel_dark'], 5) for s in (-1, 1)]
    mb.obj('bridge'); lm.obj('lamps')
    for x in (-24, 0, 24): l = bpy.data.lights.new('f', 'SPOT'); l.energy = 9e5; l.color = (1, .72, .42); l.spot_size = 1.5; l.shadow_soft_size = 2; o = bpy.data.objects.new('f', l); sc.collection.objects.link(o); o.location = (x * 3.2, -120, 14); o.rotation_euler = (Vector((x * 2.4, -10, 34)) - o.location).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- camera and render
c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(S['fov']); c.clip_end = 6000; c.clip_start = .1; P, T = S['cam']; co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler()
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
y = sc.cycles; y.samples = a.spp; y.use_adaptive_sampling = True; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.max_bounces = 5; y.diffuse_bounces = 3 if K == '3_tunnel' else 2; y.glossy_bounces = 2; y.transparent_max_bounces = 8; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 14
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.0 if night else (.9 if K == '3_tunnel' else .42)
print('built', round(time.time() - T0, 1), flush=True); r.filepath = os.path.abspath(a.out); bpy.ops.render.render(write_still=True); print('done', round(time.time() - T0, 1))
