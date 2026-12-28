"""Builds one stage of the big-dam story and renders a still: scene.py SHOT out.png [--w 720 --spp 48]"""
import sys, os, argparse, math, time, bpy, bmesh, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--frames'); ap.add_argument('--budget', type=float, default=1e9); a = ap.parse_args()
from common import fbm, ss, lerp; from big import *; from mesh import *; import bigmat, props, rocks, kit
from materials import M
PL = []; _pl = kit.place
def _log(objs, loc, rz=0., pitch=0., s=1.):      # every placed prop is remembered so the frame loop can move it
    o = _pl(objs, loc, rz, pitch, s); PL.append(dict(kind=objs[0].name.split('.')[0], obs=o, base=[c.matrix_world.copy() for c in o], loc=np.array(loc, float), rz=rz, s=s)); return o
kit.place = _log; from timeline import DUR
RS = np.random.RandomState; ANIM = bool(a.frames); UPD = []      # UPD: functions of the shot's own time in seconds, called before every frame
T0 = time.time()
# lvl: (upstream, downstream) water level, None = dry between cofferdams;  sun = (elevation, azimuth the light comes from, 0 = +y, 90 = +x)
SHOTS = {
 '1_stones': dict(cam=((-10, -86, 21), (4, 60, 4)), fov=60, lvl=(0, 0), sun=(30, 262), ter={}),
 '2_washaway': dict(cam=((-18, -52, 20), (3, 9, 5)), fov=52, lvl=(0, 0), sun=(33, 250), ter={}),
 '3_tunnel': dict(cam=None, fov=62, lvl=(0, 0), sun=(30, 95), ter=dict(site=1, approach=1, plug=1)),
 '4_river_turns': dict(cam=((-44, 408, 166), (58, 92, -46)), fov=51, lvl=(4.5, None), sun=(38, 325), ter=dict(site=1, approach=1, up=1, dn=1)),
 '5_dry_bed': dict(cam=((-46, -318, 138), (4, -6, -10)), fov=56, lvl=(4.5, 0), dry=True, sun=(50, 212), ter=dict(site=1, approach=1, up=1, dn=1)),
 '6_rising': dict(cam=((-70, -262, 74), (2, 0, 38)), fov=62, lvl=(4.5, 0), dry=True, sun=(34, 236), ter=dict(site=1, approach=1, up=1, dn=1)),
 '7_pressure': dict(cam=((330, -16, 74), (0, -16, 54)), fov=49, lvl=(92, -3), sun=(45, 110), ter=dict(site=1), cut=0.),
 '8_lake': dict(cam=((-120, -330, 212), (8, 70, 44)), fov=60, lvl=(94, 0), sun=(36, 232), ter=dict(site=1)),
 '9_city': dict(cam=((-14, -800, 190), (0, -120, 34)), fov=50, lvl=(94, 0), sun=(3, 285), ter=dict(site=1), night=True),
}
SHOTS.update({      # extra animation shots
 '3a_portal': dict(cam=((36, 262, 62), (134, 118, 8)), fov=50, lvl=(0, 0), sun=(38, 325), ter=dict(site=1, approach=1, plug=1)),
 '4a_closing': dict(cam=((-46, 158, 50), (8, 58, 2)), fov=54, lvl=(1.5, 0), sun=(40, 300), ter=dict(site=1, approach=1)),
 '8a_gate': dict(cam=((62, 196, 34), (134, 120, 13)), fov=52, lvl=(4.5, None), sun=(38, 325), ter=dict(site=1, approach=1, up=1, dn=1)),
 '9a_turbine': dict(cam=((9, -15, -487), (-.6, 0, -501)), fov=56, lvl=(0, 0), sun=(38, 325), ter={}),
})
K = a.shot; S = SHOTS[K]; TER = S['ter']; cut = S.get('cut'); night = S.get('night'); built = K in ('7_pressure', '8_lake', '9_city')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bigmat.build(); H = lambda x, y: terrain(x, y, **TER)

# ---------------------------------------------------------------- sky and sun
wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True; t = wd.node_tree; t.nodes.clear(); n_ = t.nodes.new; L_ = t.links.new
tc = n_('ShaderNodeTexCoord'); mp = n_('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(205)); im = n_('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(A + '/hdr/' + ('qwantani_dusk_1_puresky' if night else 'kloofendal_48d_partly_cloudy_puresky') + '.exr'); cl = n_('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs[0].default_value = 1; cl.inputs[7].default_value = (1.35, 1.35, 1.35, 1)
bg = n_('ShaderNodeBackground'); bg.inputs[1].default_value = .09 if night else 1.2; o = n_('ShaderNodeOutputWorld'); L_(tc.outputs['Generated'], mp.inputs[0]); L_(mp.outputs[0], im.inputs[0]); L_(im.outputs[0], cl.inputs[6]); L_(cl.outputs[2], bg.inputs[0]); L_(bg.outputs[0], o.inputs[0])
if not night:      # golden hour: the same cloudy sky warmed towards the horizon
    sx = n_('ShaderNodeSeparateXYZ'); L_(tc.outputs['Generated'], sx.inputs[0]); rp = n_('ShaderNodeValToRGB'); L_(sx.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (1.5, .92, .50, 1); e[1].position = .7; e[1].color = (.62, .80, 1.05, 1)
    for q_, c_ in ((.10, (1.35, .88, .58, 1)), (.24, (1.05, .86, .80, 1)), (.42, (.80, .86, 1.0, 1))): e.new(q_).color = c_
    ml = n_('ShaderNodeMix'); ml.data_type = 'RGBA'; ml.blend_type = 'MULTIPLY'; ml.inputs[0].default_value = 1; L_(cl.outputs[2], ml.inputs[6]); L_(rp.outputs[0], ml.inputs[7]); L_(ml.outputs[2], bg.inputs[0])
if night:      # painted dusk: warm band on the horizon into deep blue
    sx = n_('ShaderNodeSeparateXYZ'); L_(tc.outputs['Generated'], sx.inputs[0]); rp = n_('ShaderNodeValToRGB'); L_(sx.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (1., .38, .13, 1); e[1].position = .7; e[1].color = (.012, .028, .10, 1)
    for q_, c_ in ((.09, (.80, .30, .18, 1)), (.19, (.36, .18, .26, 1)), (.33, (.08, .09, .22, 1))): e.new(q_).color = c_
    L_(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .62
sl = bpy.data.lights.new('sun', 'SUN'); sl.angle = math.radians(1.2); so = bpy.data.objects.new('sun', sl); sc.collection.objects.link(so); el, az = [math.radians(v) for v in S['sun']]; so.rotation_euler = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); sl.energy = .25 if night else 6.2; sl.color = (1, .55, .35) if night else (1, .78, .52)
set_haze(*((420, 2600, (.34, .17, .19), .5) if night else (300, 3000, (.80, .73, .67), .98)))

# ---------------------------------------------------------------- terrain
xs = spaced(-1700, 1700, 1.2, -170, 190, 1.035, 15); ys = spaced(-1300, 3000, 1.2, -170, 215, 1.03, 15)
if cut is not None: xs = np.append(xs[xs < cut - .4], cut)
X, Y = np.meshgrid(xs, ys); Z = H(X, Y); gy, gx = np.gradient(Z, ys, xs); slp = np.hypot(gx, gy); d = rd(X, Y); site = TER.get('site', 0) * ss(-330, -280, Y) * ss(330, 270, Y); ap_a, ap_c = portal_ac(X, Y)
wl = np.where(Y > 0, S['lvl'][0], S['lvl'][1] or 0); fill = np.zeros_like(X)
for k_, y0, w_ in (('up', UC, 38), ('dn', DC, 28)):
    if TER.get(k_): fill = np.maximum(fill, ss(w_ + 3, w_ - 3, np.abs(Y - y0)) * (d < 4))
near = np.exp(-np.maximum(d, 0) / 14); bedm = ss(3.5, .5, d) * (1 - fill) * ss(1700, 1550, Y); road = site * ss(11, 13.5, d + 5 * 0) * ss(29, 26, d) * ss(.7, .3, slp)
dirt = np.clip(np.maximum(road, fill * .75) + site * .55 * ss(60, 20, d) * (d > 0) + (S.get('dry', 0)) * .55 * ss(2, -4, d) * ss(DC, DC + 20, Y) * ss(UC, UC - 20, Y), 0, 1)
if TER.get('approach'): m = (ap_a > -120) & (ap_a < 60) & (np.abs(ap_c) < 75) & (d > 2); dirt = np.where(m, .9 if K == '3a_portal' else .25, dirt)
rock = np.clip(ss(.95, 1.5, slp) * (1 - .6 * road) + fill * .5 * ss(.3, .5, slp), 0, 1); wet = ss(2.2, .2, Z - np.where(S.get('dry') and 1, np.where((Y < UC) & (Y > DC), -8.5, wl), wl)) * (d < 25)
q = lambda f, o, sd: np.clip(.5 + .5 * fbm(X * f, Y * f, o, sd), 0, 1)[..., None]; C = lambda *c: np.array(c); g = lerp(C(.030, .085, .012), C(.12, .20, .026), q(.03, 5, 201)); g = lerp(g, C(.018, .055, .009), ss(.4, .62, q(.11, 4, 202)))
F = grid_faces(len(ys), len(xs)); hole = np.zeros(len(F), bool)
if TER.get('approach'): ac, cc = ap_a.ravel()[F].mean(1), ap_c.ravel()[F].mean(1); hole = (np.abs(cc) < TR + 3) & (ac > 4.) & (ac < 12)
raw_mesh('terrain', np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), F[~hole], M['bterrain'], True, {'mask': (np.stack([bedm.ravel(), rock.ravel(), dirt.ravel()], 1), 'FLOAT_COLOR'), 'gcol': (g.reshape(-1, 3), 'FLOAT_COLOR'), 'wet': (np.clip(wet, 0, 1).ravel(), 'FLOAT')})

# ---------------------------------------------------------------- river
def river():
    Lu, Ld = S['lvl']; ox = spaced(-620 if Lu > 10 else -190, 620 if Lu > 10 else 190, 1., -86, 86, 1.05, 6); wy = spaced(-1300, 1800, 1., -140, 210, 1.03, 12); OX, WY = np.meshgrid(ox, wy); WX = xc(WY) + OX
    if cut is not None: WX = np.minimum(WX, cut)
    x, y = WX.ravel(), WY.ravel(); tz = H(x, y); gap = (y < 10) & (y > -88) if built else ((y < UC) & (y > DC) if TER.get('up') else np.zeros(len(x), bool)); z = np.where(y > 0, Lu, 0 if Ld is None else Ld).astype(float); dep = np.maximum(z - tz, 0)
    foam = np.zeros(len(x)); mud = np.zeros(len(x)); arr = np.zeros(len(x)); spd = np.full(len(x), .5); dd = rd(x, y); foam += .35 * ss(-7, 0, dd) * (Lu < 10) + .5 * ss(.35, .75, fbm(x / 14, y / 45, 3, 7)); fa = np.stack([x * .16, y * .055, 0 * x], 1)
    if K in ('4_river_turns', '8a_gate'):
        from scipy.interpolate import CubicSpline
        P = np.array([(0, 900), (-6, 420), (-4, 300), (4, 235), (40, 208), (134 - 38, 160), (134, 120), (162, 90)], float); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; ug = np.arange(0, u[-1], 1.5); c = CubicSpline(u, P)(ug); from scipy.spatial import cKDTree; dn, i = cKDTree(c).query(np.stack([x, y], 1)); tg = np.gradient(c, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; nn = (x - c[i, 0]) * -tg[i, 1] + (y - c[i, 1]) * tg[i, 0]
        nn2, al2 = np.zeros(len(x)), np.zeros(len(x)); cs, ts, us = c[::3], tg[::3], ug[::3]
        for b_ in range(0, len(x), 20000):      # blend neighbouring stretches of the path so the map never folds sharply
            sl_ = slice(b_, b_ + 20000); dx_, dy_ = x[sl_, None] - cs[None, :, 0], y[sl_, None] - cs[None, :, 1]; d2 = dx_**2 + dy_**2; W2 = np.exp(-(d2 - d2.min(1, keepdims=True)) / 900.); W2 /= W2.sum(1, keepdims=True); al2[sl_] = (W2 * (us + dx_ * ts[:, 0] + dy_ * ts[:, 1])).sum(1); nn2[sl_] = (W2 * (dy_ * ts[:, 0] - dx_ * ts[:, 1])).sum(1)
        nn, al_ = nn2, np.clip(al2, 0, u[-1]); e = u[-2] - al_; w_ = lerp(25, 82, ss(50, 230, e)); fa = np.stack([nn / w_ * 5.5, al_ * .055, 0 * x], 1); core = ss(1.05, .55, np.abs(nn) / w_); fast = ss(230, 30, e); foam = np.clip(core * fast * .75 + .35 * ss(-6, 0, dd) + .6 * fast * ss(.5, .95, np.abs(nn) / w_) * core + .5 * ss(45, 5, e) * core, 0, 1.); spd = .3 + .7 * core * fast; z += core * fast * (.9 * fbm(nn / 4, al_ / 9, 3, 5)) - 2.6 * ss(70, 0, e) * core
        from scipy.ndimage import gaussian_filter as gf; G_ = lambda v, s_: gf(v.reshape(OX.shape), s_).ravel(); z = np.where(y > UC, Lu + G_((z - Lu) * (y > UC), 3.5), z); foam = G_(foam, 3.); spd = G_(spd, 3.)      # no crease where the curved flow map folds
        ed = ss(1, 7, np.abs(y - UC)); foam *= ed
        arr = G_(np.clip((235 - e) / 235, 0, 1), 3.) * 1.7 * (K == '4_river_turns')
    elif K == '2_washaway':
        k = ss(5, -3, y); w_ = 3.4 + .10 * np.maximum(-y + 4, 0); cx_ = .10 * np.minimum(y, 0) - 1.2 * np.sin(y / 13.); arr = np.maximum(4 - y, 0) / 34.; mud = np.exp(-((x - cx_) / w_)**2) * k * (1.0 - .6 * ss(5, 75, -y)); r = np.hypot((x - 0) / 6.5, (y - 3) / 5); foam = np.maximum(foam, np.maximum(.95 * np.exp(-((r - 1) / .28)**2), .8 * (r < 1) * ANIM)); v = np.abs(np.abs(x) - 5.5 - .33 * np.maximum(4 - y, 0)); foam = np.maximum(foam, .5 * np.exp(-(v / 1.6)**2) * ss(9, 3, y) * ss(-45, 0, y)); z += .55 * np.exp(-((r - 1.05) / .3)**2) * ss(-2, 5, y) + .25 * fbm(x / 3, y / 5, 3, 6)
    elif K == '1_stones' and ANIM: pass
    elif K == '1_stones':
        for (cx_, cy_, rr, am) in SPL: r = np.hypot(x - cx_, y - cy_); foam = np.maximum(foam, am * (np.exp(-((r - rr) / 1.1)**2) + .7 * np.exp(-((r - rr * 1.8) / .7)**2) + .8 * (r < rr))); z += am * (.55 * np.exp(-((r - rr) / .8)**2) + .22 * np.cos((r - rr) * 1.6) * np.exp(-np.abs(r - rr) / 5))
        z += .28 * fbm(x / 6, y / 11, 3, 6)
    elif built and cut is None: k = (night is not None) * np.exp(-(np.maximum(np.abs(x) - 42, 0) / 9)**2) * ss(-300, -125, y) * (y < 0); foam = np.maximum(foam * (y < 0), 1.1 * k); z += k * .9 * fbm(x / 5, y / 6, 3, 5)
    pa_, pc_ = portal_ac(x, y); inb = (pa_ > -4) & (pa_ < 75) & (np.abs(pc_) < TR + 1.5) if K in ('4_river_turns', '8a_gate') else np.zeros(len(x), bool)      # water carries on into the tunnel
    z = np.where((gap | (dep <= 0) & (tz > z + 6)) & ~inb, tz - 5, z); Fw = grid_faces(len(wy), len(ox)); al = (x[Fw].max(1) - x[Fw].min(1) > 1e-4) & (rd(x, y)[Fw].min(1) < (620 if Lu > 10 else 25) if True else True); al &= ~gap[Fw].any(1)
    al |= (dep[Fw].max(1) > 0) & ~gap[Fw].any(1) & (x[Fw].max(1) - x[Fw].min(1) > 1e-4)
    al &= y[Fw].max(1) < 1720
    if inb.any(): al |= inb[Fw].all(1); al &= ~((pa_ > 5) & ~inb & (rd(x, y) > 0) & (np.abs(pc_) < 60))[Fw].any(1); dep = np.where(inb, 9., dep)
    if K in ('3_tunnel', '3a_portal'): aa, cc = portal_ac(x, y); al &= ~((aa > -66) & (np.abs(cc) < 70))[Fw].any(1)
    if K == '2_washaway': arr = np.where(np.hypot(x, y - 3) < 9.5, 0, arr)
    if K == '4a_closing': g_ = np.exp(-(np.maximum(np.abs(x - 4) - 26, 0) / 8)**2); foam = np.maximum(foam, g_ * ss(82, 58, y) * ss(-70, 40, y) * 1.05)
    if K == '1_stones' and ANIM: al &= ~((np.abs(x[Fw].mean(1) + 1) < 35) & (y[Fw].mean(1) > -60) & (y[Fw].mean(1) < 34))
    yc_ = y[Fw].mean(1); cut_ = UC if K == '4a_closing' else 0 if built else None
    for nm_, sel in ((('riverU', al & (yc_ > cut_)), ('riverD', al & (yc_ <= cut_))) if cut_ is not None else (('river', al),)):
        if sel.any(): RIV[nm_] = raw_mesh(nm_, np.stack([x, y, z], 1), Fw[sel], M['bwater'], True, {'fa': (fa, 'FLOAT_VECTOR'), 'wd': (np.stack([foam, np.clip(dep / 9, 0, 1), spd], 1), 'FLOAT_COLOR'), 'mud': (mud, 'FLOAT'), 'arr': (arr, 'FLOAT')})
RIV = {}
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
    if TER.get('approach'): ok &= ~((np.abs(c_) < 47) & (a_ > -40) & (a_ < 40)) 
    if built: ok &= ~((y < 16) & (y > -100))
    if filt is not None: ok &= filt(x, y, z)
    Sc = np.stack([s * q.uniform(.8, 1.2, n), s * q.uniform(.8, 1.2, n), s * q.uniform(.6, .9, n)], 1); inst(name, bank, np.stack([x, y, z + Sc[:, 2] * (1 - 2 * sink)], 1)[ok], Sc[ok], .25, seed)
nosite = lambda x, y, z: ~((rd(x, y) > 9) & (rd(x, y) < 30)) if TER.get('site') else np.ones(len(x), bool)
scat('shore', 7000, (-420, 520), (-3, 4), (.5, 2.6), 1); scat('cliff', 1800, (-420, 520), (6, 90), (1.2, 6.5), 2, .5, nosite)
for k_, y0, w_, cr in (('up', UC, 34, 16), ('dn', DC, 25, 9)):
    if TER.get(k_): scat('fill' + k_, 19000, (y0 - w_, y0 + w_), (-160, 2), (.35, 1.5), 5 + w_, .3, lambda x, y, z, y0=y0: np.abs(y - y0) > 7.5)
tr = [props.tree(f'tree{i}', i, h, w, M[m], M['bark'], 1700, 11, .62) for i, (h, w, m) in enumerate(((13, 11, 'leaf'), (15, 11, 'leaf2'), (11, 11, 'leaf'), (14, 9.5, 'leaf2')))]
for o in tr: o.location = (0, 0, -900)
n = 150000; q = RS(21); y = np.where(q.rand(n) < .6, q.uniform(-420, 520, n), q.uniform(-1000, 2500, n)); x = xc(y) + q.uniform(-1, 1, n) * np.where(np.abs(y) < 520, 420, 760); dd = rd(x, y); z = H(x, y); s_ = np.hypot(H(x + 2, y) - z, H(x, y + 2) - z) / 2; dens = np.clip(.5 + 1.1 * fbm(x / 45, y / 45, 3, 301), .12, 1); ok = visible(x, y) & (dd > 5) & (s_ < 1.9) & (q.rand(n) < dens) & (z > max(S['lvl'][0] if built else 0, 0) * (y > 0) + .8)
if TER.get('site'): ok &= (dd > 31) | (np.abs(y) > 300)
if TER.get('approach'): a_, c_ = portal_ac(x, y); ok &= ~((a_ > -150) & (a_ < 52) & (np.abs(c_) < 68))
if built or K == '6_rising': ok &= ~((np.abs(y + 40) < 75) & (dd < 150))
if night: ok &= ~((y < -215) & (dd < 420) & (q.rand(n) < .97))
if cut is not None: ok &= x < cut - 7
FALLS = [] if cut is not None or night else [(s_, y_, w_) for s_, y_, w_ in ((1, 190, 13), (-1, 262, 15), (1, 390, 18), (-1, 480, 22), (1, 640, 26), (-1, 800, 30), (1, 980, 34)) if y_ > (340 if TER.get('site') else 0)]
for s_, y_, w_ in FALLS: ok &= ~((np.sign(x - xc(y)) == s_) & (np.abs(y - y_) < w_ * .8 + 9) & (dd < 190))
for i_, (s_, y_, w_) in enumerate(FALLS):      # cascades down the valley sides
    dn_ = np.linspace(-3, 170, 150); cr_ = np.linspace(-1, 1, 14); DN, CR_ = np.meshgrid(dn_, cr_, indexing='ij'); hw_ = w_ * (.62 - .25 * DN / 170); fy = y_ + 4 * np.sin(DN / 23 + i_) + CR_ * hw_; fx = xc(fy) + s_ * (hw(fy) + DN); mid = H(xc(fy[:, 6]) + s_ * (hw(fy[:, 6]) + dn_), fy[:, 6]); fz = np.maximum(H(fx, fy) + .8, mid[:, None] + 1.1 - .9 * CR_**2) + .5 * fbm(DN / 3, CR_ * 3 + i_ * 9, 3, 5)
    raw_mesh('fall', np.stack([fx, fy, np.maximum(fz, 4 if ANIM and K == '8_lake' else S['lvl'][0] - .5)], -1).reshape(-1, 3), grid_faces(150, 14), M['rush'], True, {'st': (np.stack([CR_ * w_ / 5, -DN / 3.2, np.full(DN.shape, .85)], -1).reshape(-1, 3), 'FLOAT_VECTOR')})
if cut is None:      # the great falls at the head of the valley, facing the camera
    for i_, (x_, w_) in enumerate(((-150, 34), (30, 60), (170, 40))):
        yy = np.linspace(1660, 2230, 260); cr_ = np.linspace(-1, 1, 16); YY, CR_ = np.meshgrid(yy, cr_, indexing='ij'); xx = x_ + float(xc(1750)) + CR_ * w_ / 2; zz = np.maximum(H(xx, YY), H(np.full_like(yy, x_ + float(xc(1750))), yy)[:, None]) + 2.5; raw_mesh('greatfall', np.stack([xx, YY - 3, np.maximum(zz, 4 if ANIM and K == '8_lake' else S['lvl'][0] - 1)], -1).reshape(-1, 3), grid_faces(260, 16), M['rush'], True, {'st': (np.stack([CR_ * w_ / 14, -zz / 9, np.full(YY.shape, .95)], -1).reshape(-1, 3), 'FLOAT_VECTOR')}); ok &= ~((np.abs(x - x_ - float(xc(1750))) < w_ * .7) & (y > 1600))
nearc = np.hypot(x - CP[0], y - CP[1]) > 28; ok &= nearc; bl_ = q.rand(n) < .045 + .10 * (fbm(x / 60, y / 60, 2, 333) > .3); fs = q.uniform(.75, 1.3, n); PT = np.stack([x, y, z - .5], 1)
ft = [props.tree(f'fl{i}', 40 + i, 11, 11, M[m], M['bark'], 1900, 11, .62) for i, m in enumerate(('palash', 'gulmohar', 'cassia'))]
for o in ft: o.location = (0, 0, -900)
inst('forest', tr, PT[ok & ~bl_], fs[ok & ~bl_], .06, 31); inst('bloom', ft, PT[ok & bl_], fs[ok & bl_], .06, 32); print('trees', ok.sum(), flush=True)

# ---------------------------------------------------------------- tunnel portal
def portal():
    mb = MB(); W3 = lambda a_, c_, z: (P0[0] + U[0] * a_ + N[0] * c_, P0[1] + U[1] * a_ + N[1] * c_, z); th = np.linspace(math.pi, 0, 25); inn = [(-TR, TF - 3)] + [(TR * math.cos(t_), TS + TR * math.sin(t_)) for t_ in th] + [(TR, TF - 3)]; W_, ZT = 45, BT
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
    mb.obj('portal'); sg = kit.logo(W3(-.95, 0, 30.), 17, (-N[0], -N[1], 0)); return W3
W3 = portal() if TER.get('approach') else None
def bore():
    n1, n2 = 260, 96; ar = np.linspace(-12, TR * math.pi + 12, n2); th = np.clip(ar / TR, 0, math.pi); dz = np.minimum(ar, 0) + np.minimum(TR * math.pi - ar, 0); aa = np.linspace(1, 190, n1); V = []
    for a_ in aa:
        r = TR - .3 + ss(8, 14, a_) * (1.1 * fbm(np.cos(th) * 2.6 + a_ / 5, np.sin(th) * 2.6 + 7 + dz / 4, 4, 5) + .5 * fbm(ar / 1.3, np.full(n2, a_ / 1.1), 3, 9)); c_, z = r * np.cos(th), TS + r * np.sin(th) + dz; V.append(np.stack([P0[0] + U[0] * a_ + N[0] * c_, P0[1] + U[1] * a_ + N[1] * c_, z], 1))
    raw_mesh('bore', np.vstack(V), grid_faces(n1, n2), M['tunrock'], True); cc_ = np.linspace(-TR - 1, TR + 1, 90); V = np.vstack([np.stack([P0[0] + U[0] * a_ + N[0] * cc_, P0[1] + U[1] * a_ + N[1] * cc_, TF + .8 + .28 * fbm(cc_ / 2.5, np.full(90, a_ / 3), 4, 15) - .25 * np.exp(-((np.abs(cc_ + 1) - 1.5) / .5)**2)], 1) for a_ in aa]); raw_mesh('floor', V, grid_faces(n1, 90), M['tunrock'], True)
if W3: bore()

# ---------------------------------------------------------------- dam
YD = lambda z: 2 - .78 * (CR - 8 - z); DZ = CR - 62; DY = -.78 * DZ
HS = [60, 60, 60, 60, 60, 58, 54, 50, 44, 48, 38, 42, 30, 36, 21, 33, 27, 40, 36, 46, 42, 52, 56, 60, 60, 60, 60, 60, 60]
def slab(x0, x1, P, mat='bigcon', bev=.12):
    n = len(P); mb = MB(); mb.add([(x0, y, z) for y, z in P] + [(x1, y, z) for y, z in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M[mat]); return mb.obj('mono', bev)
def wallP(h): return [(10, -14), (YD(-14), -14)] + ([(YD(h), h)] if h <= CR - 8 else [(2, CR - 8), (2, h)]) + [(10, h)]
OG = [(y_, z_ + DZ) for y_, z_ in ((10, 44), (8.5, 48), (6, 50), (2.5, 49.4), (-2, 46.6), (-6, 42.8))] + [(YD(z) + .4, z) for z in np.linspace(38 + DZ, 8, 10)] + [(y_ + DY, z_) for y_, z_ in ((-37.5, 4.4), (-41, 2.4), (-45, 1.8), (-49, 2.6), (-52.5, 4.2))]
def sheet(x0, x1, gate=1.):
    P = np.array(OG[1:], float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; nr = np.stack([T_[:, 1], -T_[:, 0]], 1) * -1; nr[nr[:, 1] < 0] *= -1; P = P + nr * 1.1; e = P[-1]; tt = np.linspace(.12, 2.2, 22); jet = np.stack([e[0] - 17 * tt, e[1] + 7 * tt - 4.9 * tt * tt], 1); P = np.vstack([P, jet[jet[:, 1] > -1.5]]); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g_ = np.arange(0, u[-1], .8); Q = np.stack([np.interp(g_, u, P[:, i]) for i in (0, 1)], 1); xx = np.linspace(x0, x1, 30); XX, G = np.meshgrid(xx, g_); jy = ss(120, 155, G); rip = .35 * fbm(XX / 1.3, G / 5, 3, 5) * (1 + 3 * jy); V = np.stack([XX + (XX - (x0 + x1) / 2) * .12 * jy, np.repeat(Q[:, :1], 30, 1), np.repeat(Q[:, 1:], 30, 1) + rip], -1)
    return raw_mesh('sheet', V.reshape(-1, 3), grid_faces(len(g_), 30), M['rush'], True, {'st': (np.stack([(XX / 3.2).ravel(), (G / 4.5).ravel(), np.clip(.35 + G / 140, 0, 1).ravel()], 1), 'FLOAT_VECTOR')})
SHEETS = []; GATES = []; ACT = []; FORMS = []
def dam(done):
    for i in range(29):      # twelve wall blocks, five spillway doors, twelve wall blocks
        sp = 12 <= i < 17; x0 = -E + 15 * i if i < 12 else -SP + 18 * (i - 12) if sp else SP + 15 * (i - 17); x1 = x0 + (18 if sp else 15)
        if cut is not None: x1 = min(x1, cut)
        if cut is not None:
            if x0 >= cut: continue
            sp = False
        if not done: hgt = HS[i]; slab(x0 + .1, x1 - .1, wallP(hgt)); continue
        slab(x0 + .05, x1 - .05, [(10, -14), (-58 + DY, -14), (-58 + DY, 1), (-54.5 + DY, 3.5)] + OG[::-1] if sp else wallP(CR))
        if sp: 
            if night: SHEETS.append(sheet(x0 + 1.6, x1 - 1.6))
    if not done: return
    mb = MB()
    if cut is None:
        for x in np.arange(-SP, SP + 1, 18.): prism_x(mb, x - 1.6, x + 1.6, [(12, 40 + DZ), (12, 63 + DZ), (-6, 63 + DZ), (-10, 52 + DZ), (-8, 42 + DZ)]); 
        for s in (-1, 1): prism_x(mb, s * (SP + 1.6) - .9, s * (SP + 1.6) + .9, [(2, 52 + DZ), (-8, 48 + DZ), (-44 + DY, 9), (-56 + DY, 9), (-56 + DY, -8), (-20, -8)])
        for i, x in enumerate(np.arange(-36, 37, 18.)):      # the five doors
            up = 9.5 if night and not ANIM else 0; mg_ = mb; mb = MB(); V = [(xx, 3.5 + 3.5 * math.cos(t_) , 55 + DZ + up + 5.6 * math.sin(t_)) for t_ in np.linspace(-1.2, 1.2, 9) for xx in (x - 7.4, x + 7.4)]; mb.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], M['gate_red']); [mb.box((x, 3.2 + 3.5 * math.cos((k - 2) * .5) - .1, 55 + DZ + up + 5.6 * math.sin((k - 2) * .5)), (14.8, .7, .5), M['gate_red']) for k in range(5)]; GATES.append(mb.obj('gate')); mb = mg_
        mb.box((0, 6, CR + 1.4), (2 * SP + 4, 8, 1.2), M['bigcon'])
        for x in np.arange(-36, 37, 18): mb.box((x, 9, CR + 5.5), (7, 4, 6), M['plaster_white']); mb.box((x, 9, CR + 8.8), (8, 5, .6), M['paint_red'])
        for x in np.r_[np.arange(-E + 2, -SP - 2, 11.), np.arange(SP + 3, E, 11.)]: mb.cyl((x, 3, CR), (x, 3, CR + 5), .09, M['steel_dark'], 6); mb.box((x, 4, CR + 5), (.4, 1.8, .2), M['lampw' if night else 'white'])
    e = (E if cut is None else cut)
    for y in (2.4, 9.6): mb.box(((e - E) / 2, y, CR + .6), (e + E, .35, 1.2), M['bigcon'])
    # powerhouse at the toe, right bank
    if cut is None: mb.box((66, -92, 6), (36, 17, 20), M['plaster_white']); mb.box((66, -92, 16.6), (38, 19, 1.2), M['paint_blue']); [mb.box((x + 10, -100.6, 8), (3, .2, 7), M['window' if 0 else ('lampw' if night else 'glass')]) for x in np.arange(42, 72, 5.6)]
    mb.obj('crest')
    if cut is None: kit.logo((-86, YD(76) - .9 , 76), 40, (1, 0, 0), (0, .615, .788))
def prism_x(mb, x0, x1, P): n = len(P); mb.add([(x0, y, z) for y, z in P] + [(x1, y, z) for y, z in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M['bigcon'])
if built: dam(True)
elif K == '6_rising' and not ANIM: dam(False)

# ---------------------------------------------------------------- shot dressing
def pt(x, y, up=0.): return (x, y, float(H(x, y)) + up)
drops = lod(rocks.river_boulder(0).data, 'drop', 60, M['drops'])
def spray(P, r, seed=0):
    if ANIM: return
    inst(f'spray{seed}', [drops], np.asarray(P, float), np.asarray(r, float), 1., seed)
def crown(cx_, cy_, R0, h, n, seed):
    q = RS(seed); t_ = q.uniform(0, 6.28, n); u = q.rand(n)**.8; r = R0 * (1 + .75 * u) + q.normal(0, .25, n) * R0 * .35; z = h * 3.6 * u * (1 - u * .72) * q.rand(n)**1.6 * (.75 + .9 * fbm(np.cos(t_) * 2.2 + seed, np.sin(t_) * 2.2, 3, 5)); spray(np.stack([cx_ + r * np.cos(t_), cy_ + r * np.sin(t_), z], 1), .012 + .085 * q.rand(n)**4, seed)
if K == '1_stones' and not ANIM:
    for i, (p, r, ro) in enumerate((((-6.5, -14, .5), (2.5, 2.2, 2.0), (0, .2, 1)), ((3.2, -4, 2.6), (2.5, 2.1, 2.2), (.4, .3, 2)), ((-1.2, -20, 13.5), (2.4, 2.1, 2.1), (.9, .5, .4)))):
        o = rocks.river_boulder(i); o.location = p; o.scale = r; o.rotation_euler = ro
    crown(-6.5, -14, 2.7, 3.8, 26000, 1); crown(3.2, -4, 1.9, 1.7, 11000, 2); kit.place(kit.boat(), (17, 52, .15), 2.3, s=1.5)
if K == '2_washaway':
    me = MOUND = rocks.river_boulder(2); me.location = (0, 3, -.6); me.scale = (4.6, 4.2, 2.9); me.data.materials.clear(); me.data.materials.append(M['fresh']); q = RS(3); mb = MB(); mb.lathe((0, 3, 15.4), (0, 3, 20.2), [(0, .75), (1.5, 2.1), (4.4, 2.2), (4.8, 2.25), (4.8, 2.0), (3.6, 1.9)], M['cab_y'], 28); mb.torus((0, 3, 20.1), (0, 0, 1), 2.22, .14, M['steel_dark'])
    for s in (-1, 1): mb.cyl((s * 2, 3, 20), (0, 3, 24), .09, M['steel_dark'], 6)
    mb.cyl((0, 3, 24), (0, 3, 60), .12, M['steel_dark'], 6); mb.box((0, 3, 24.2), (.9, .7, 1.2), M['paint_red']); mb.obj('bucket'); v_ = np.array([-20, -43.]); v_ /= np.hypot(*v_); kit.logo((v_[0] * 2.28, 3 + v_[1] * 2.28, 18.6), 2.7, (-v_[1], v_[0], 0))
    zz = np.linspace(15.6, -1.2 if ANIM else 1.4, 60); th = np.linspace(0, 2 * np.pi, 33)[:-1]; V = [((.72 + .5 * ss(5, 1.4, z) + .16 * fbm(np.cos(th) * 2 + 5, np.sin(th) * 2 + z * .35, 3, 4)) * np.array([np.cos(th), np.sin(th)])).T for z in zz]; V = np.vstack([np.c_[v + [0, 3], np.full(32, z)] for v, z in zip(V, zz)]); raw_mesh('pour', V, np.array([(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(59) for j in range(32)]), M['fresh'], True)
    n = 15000; t_ = q.uniform(0, 6.28, n); u = q.rand(n); spray(np.stack([(4.8 + 2.2 * u) * np.cos(t_), 3 + (4.4 + 2 * u) * np.sin(t_), 2.4 * q.rand(n) * 4 * u * (1 - u) * (.4 + .6 * (np.sin(t_) > 0)) * q.rand(n)**.8], 1), .012 + .09 * q.rand(n)**5, 4)
if K in ('4_river_turns', '5_dry_bed', '6_rising', '3_tunnel', '3a_portal', '4a_closing', '8a_gate'):
    T_l, T_t, T_e = kit.truck(0), kit.truck(.72), kit.truck(0, False); E1, E2 = kit.excavator(), kit.excavator(.35, -1.0, -.5, .5); wk = [kit.worker(i, a_) for i, a_ in enumerate((0, .9, .4))]
    def crew(P, seed=0):
        q = RS(seed)
        for x, y in P: kit.place(wk[q.randint(3)], pt(x, y, .05), q.uniform(0, 6.28), s=1.08)
if K == '4_river_turns':
    zc = 16.2; q = RS(18)
    for x in (-74, -60, -47, -34, -21): kit.place(T_l, (x, 59 + q.uniform(-1, 1), zc), 0)
    for x in (44, 58, 71): kit.place(T_e, (x, 62, zc), math.pi)
    for x in (-8, 2, 12, 24): kit.place(T_t, (x, 63.2, zc), -math.pi / 2)
    for x, y, r in ((-93, 130, 1.7), (-94, 165, 1.6), (-95, 205, 1.7)): kit.place(T_e, pt(x, y, .1), r)
    kit.place(E1, (18, 62, zc), 1.7); kit.place(E2, (33, 61, zc), 2.0); crew([(x, y) for x, y in zip(q.uniform(-70, 70, 22), q.uniform(55, 60, 22))])
    n = 40000; ex = q.rand(n)**.6; c_ = q.uniform(-21, 21, n); a_ = -1 - 48 * (1 - ex); spray([W3(aa, cc, 2.4 + 3.6 * h * e_) for aa, cc, h, e_ in zip(a_, c_, q.rand(n)**2, ex)], .04 + .2 * q.rand(n)**4, 8)
if K == '5_dry_bed':
    q = RS(12)
    for i in range(26): x, y = -60 + 24 * (i % 6) + q.uniform(-7, 7), -84 + 21 * (i // 6) + q.uniform(-6, 6); r = 1.4 + q.uniform(-.5, .5); kit.place(T_l if i % 2 else T_e, pt(x, y, .15), r if i % 2 else -r)
    for i in range(15): x, y = -50 + 25 * (i % 5) + q.uniform(-6, 6), -74 + 26 * (i // 5) + q.uniform(-4, 4); kit.place((E1, E2)[i % 2], pt(x, y, .1), q.uniform(0, 6.28))
    crew([(x, y) for x, y in zip(q.uniform(-66, 66, 110), q.uniform(-92, 4, 110))], 2); mb = MB()
    for x in (-52, -49, -46, 40, 43, 46): P = [(x + .5 * math.sin(y / 9), y, max(float(H(x, y)), -7) + .7) for y in np.arange(-92, -166, -3.)]; mb.tube(P, .62, M['hose'], 9); mb.box((x, -91, float(H(x, -91)) + 1), (1.9, 2.6, 2), M['paint_red'])
    mb.obj('hoses')
    for x in (-68, -30, -12, 8, 62): kit.place(T_l, (x, -127, 9.1), 0)
    for x in (-44, 24, 52): kit.place(T_e, (x, -123, 9.1), math.pi)
if K == '6_rising':
    for x, y, h, an, dr in ((-150, 24, 132, -.4, 30), (-72, 24, 118, .5, 34), (20, 26, 138, 2.6, 40), (96, 24, 122, 3.4, 30), (150, 24, 134, 3.0, 26), (-34, -100, 92, .9, 20), (48, -100, 84, 2.0, 16)): kit.place(kit.crane(h, 62, 0, dr, 38), pt(x, y, .5), an)
    q = RS(5)
    for i in range(9): kit.place(T_l if i % 2 else T_e, pt(-60 + 14 * i, -106 + 7 * math.sin(i * 2.3), .15), q.uniform(-.4, .4) + (0 if i % 2 else math.pi))
    kit.place(E1, pt(-14, -98, .1), 1.2); kit.place(E2, pt(30, -110, .1), 2.2); crew(zip(q.uniform(-66, 66, 60), q.uniform(-116, -92, 60)), 3)
    for x in (-66, -44, -20, 6, 30, 58): kit.place(T_l, (x, -127, 9.1), 0)
    mb = MB()
    for i, h in enumerate([] if ANIM else HS):
        x0 = -E + 15 * i if i < 12 else -SP + 18 * (i - 12) if i < 17 else SP + 15 * (i - 17); y0 = YD(h)
        for y, s in ((y0 - .1, 1), (10.1, 1)): wd_ = 18 if 12 <= i < 17 else 15; mb.box((x0 + wd_ / 2, y, h + .8), (wd_ - .4, .2, 2.4), M['wood'])
        for k in range(28): mb.cyl((x0 + 1 + (k % 14) * 1.0, y0 + 2 + (k // 14) * 5, h - .2), (x0 + 1 + (k % 14) * 1.0, y0 + 2 + (k // 14) * 5, h + 2.), .05, M['steel_dark'], 4)
        for k in range(3): kit.place(wk[(i + k) % 3], (x0 + 3 + 4 * k + q.rand(), lerp(y0, 10, q.uniform(.3, .8)), h), q.uniform(0, 6), s=1.08)
    if not ANIM: mb.obj('forms'); kit.logo((-97.5, YD(38) - .8, 38), 14.5, (1, 0, 0), (0, .615, .788))
if K == '3_tunnel':
    kit.place(E2, W3(47, 2.5, TF + .75), math.atan2(U[1], U[0]) + .5, s=1.05); kit.place(T_l, W3(26, -4.2, TF + .75), math.atan2(U[1], U[0]) ); q = RS(1)
    for a_, c_ in ((58, -3), (60, -4.2), (66, 5.2), (36, 4.5), (78, -5)): kit.place(wk[int(a_) % 3], W3(a_, c_, TF + .75), q.uniform(0, 6))
    mb = MB()
    for a_ in np.arange(14, 150, 9.):
        for s in (-1, 1):
            p = W3(a_, s * 13.6, 10.5); mb.lathe((p[0], p[1], p[2] - .2), (p[0], p[1], p[2] + .2), [(0, .05), (.08, .19), (.3, .19), (.4, .05)], M['lampw'], 10); l = bpy.data.lights.new('l', 'POINT'); l.energy = 1500; l.color = (1, .68, .36); l.shadow_soft_size = .25; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location = W3(a_, s * 12.8, 10.3)
    for s in (-1, 1): mb.tube([W3(a_, s * 14.1, 10.8 - .35 * abs(math.sin((a_ - 14) / 9 * math.pi))) for a_ in np.arange(14, 150, 1.5)], .035, M['rubber'], 5)
    mb.tube([W3(a_, 7.5, 16.2) for a_ in np.arange(12, 160, 6.)], 1.0, M['crane_y'], 18); mb.obj('lamps')
    n = 900; sd = q.choice([-1, 1], n); cc = sd * (TR - .6 - 4.5 * q.rand(n)**2); aa = q.uniform(12, 150, n); r_ = .12 + .75 * q.rand(n)**4; inst('rubble', bank, np.array([W3(p_, c_, TF + .9 + .25 * k_) for p_, c_, k_ in zip(aa, cc, r_)]), r_, .5, 3)
    S['cam'] = (W3(104, -2.2, -2.6), W3(20, .6, 3.2))
if K == '7_pressure':
    mb = MB(); y = np.r_[np.linspace(-340, 420, 800)]; zt = H(np.zeros_like(y), y) + .02; V = np.r_[np.c_[0 * y + .02, y, zt], np.c_[0 * y + .02, y, 0 * y - 110]]; n = len(y); raw_mesh('ground', V, np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]), M['bearth'], False)
    P = wallP(CR); mb.add([(.06, yy, z) for yy, z in P], [tuple(range(len(P)))], M['bigcut']); mb.obj('cutface'); y = np.linspace(10, 420, 160); zz = np.linspace(0, 1, 40); YY, G = np.meshgrid(y, zz); bt = np.minimum(H(np.zeros_like(y), y) - .3, 91); Zw = 92 + (bt[None] - 92) * G; raw_mesh('secw', np.stack([0 * YY.ravel() + .05, YY.ravel(), Zw.ravel()], 1), grid_faces(40, 160), M['sec_water'], False, {'dep': ((92 - Zw.ravel()) / 104, 'FLOAT'), 'tm': (np.zeros(YY.size), 'FLOAT')})
    for i, z in enumerate((82, 65, 48, 31, 14, -3)):
        L = 8 + 7.6 * i; w_ = 1.25 + .22 * i; mb = MB(); yy = 11; mb.add([(1.2, yy, z), (1.2, yy + 3.4 + w_, z + 1.5 * w_ + .6), (1.2, yy + 3.4 + w_, z + .55 * w_), (1.2, yy + 4 + L, z + .55 * w_), (1.2, yy + 4 + L, z - .55 * w_), (1.2, yy + 3.4 + w_, z - .55 * w_), (1.2, yy + 3.4 + w_, z - 1.5 * w_ - .6)], [(0, 1, 2, 3, 4, 5, 6)], M['arrow']); o = mb.obj('arrow'); ACT.append(o); k_ = i / 5; o.color = (1., .62 - .5 * k_, .12 - .1 * k_, 1)
if K == '8_lake':
    kit.place(kit.boat(), (-40, 130, 94.1), .5, s=2.2); kit.place(kit.boat(), (48, 260, 94.1), 2.0, s=2.2)
if night:
    q = RS(6); n = 14000; spray(np.stack([q.uniform(-46, 46, n), q.normal(-124, 11, n), np.abs(q.normal(0, 6, n))], 1), .08 + .35 * q.rand(n)**3, 6)
if night:
    q = RS(77); mb = MB(); done = []; lm = MB()
    for sx in (-1, 1):
        for row in range(13):
            y = -240.
            while y > -1150:
                w_ = q.uniform(15, 27); de = q.uniform(15, 24); d_ = 26 + row * 31 + q.uniform(-3, 3); y -= w_ / 2; x = float(xc(y)) + sx * (float(hw(y)) + d_); r_ = np.hypot(x - CP[0], y - CP[1])
                if q.rand() < .93 and r_ > 150:
                    z = float(H(x, y)); fl = q.randint(6, 13) + int(row > 0) * q.randint(0, 12) + (q.rand() < .30) * q.randint(12, 28) * (row > 0); h = 3.3 * fl; h = min(h, 40 + .28 * max(r_ - 150, 0) + 60 * (row > 3)); m_ = M[f'bld{q.randint(4)}']
                    mb.box((x, y, z + h / 2 - 2), (de, w_ - 3, h + 4), m_); mb.box((x, y, z + h + .3), (de + .5, w_ - 2.5, .6), M['plaster_white'])
                    if fl > 18: mb.box((x, y, z + h + 5), (de * .6, (w_ - 3) * .6, 10), m_); mb.cyl((x, y, z + h + 10), (x, y, z + h + 24), .22, M['steel_dark'], 5); lm.lathe((x, y, z + h + 24), (x, y, z + h + 25), [(0, .1), (.3, .55), (.7, .55), (1, .1)], M['redl'], 6)
                    elif q.rand() < .6: mb.cyl((x + 2, y, z + h), (x + 2, y, z + h + 2.4), 1.2, M['black'], 10)
                y -= w_ / 2 + q.uniform(1, 5)
        for y in np.arange(-215, -1100, -13.):
            for d_ in (8.5, 41): x = float(xc(y)) + sx * (float(hw(y)) + d_); z = float(H(x, y)); lm.cyl((x, y, z), (x, y, z + 6.5), .09, M['steel_dark'], 5); lm.lathe((x, y, z + 6.3), (x, y, z + 7), [(0, .1), (.2, .42), (.5, .42), (.7, .1)], M['lampw'], 8)
    mb.obj('city'); yb = -400.; xb = float(xc(yb)); z = 11.; mb = MB(); mb.box((xb, yb, z), (150, 11, 1.4), M['bigcon']); [mb.box((xb + x, yb, 1), (3.2, 9, 20), M['bigcon']) for x in (-36, -12, 12, 36)]
    for x in np.arange(-70, 71, 10.): [lm.lathe((xb + x, yb + s * 5, z + 5.6), (xb + x, yb + s * 5, z + 6.2), [(0, .1), (.2, .4), (.4, .4), (.6, .1)], M['lampw'], 8) or lm.cyl((xb + x, yb + s * 5, z), (xb + x, yb + s * 5, z + 5.6), .08, M['steel_dark'], 5) for s in (-1, 1)]
    mb.obj('bridge'); lm.obj('lamps')
    for x in (-24, 0, 24): l = bpy.data.lights.new('f', 'SPOT'); l.energy = 2.4e6; l.color = (1, .72, .42); l.spot_size = 1.5; l.shadow_soft_size = 2; o = bpy.data.objects.new('f', l); sc.collection.objects.link(o); o.location = (x * 4.6, -190, 14); o.rotation_euler = (Vector((x * 3.6, -20, 56)) - o.location).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- egrets crossing the frame
if K not in ('3_tunnel', '7_pressure', '9_city', '9a_turbine'):
    mb = MB(); V = [(.42, 0, .02), (-.30, 0, .02), (.34, 1.0, .72), (-.16, .95, .66), (-.30, 2.3, .95), (.34, -1.0, .72), (-.16, -.95, .66), (-.30, -2.3, .95)]; mb.add(V, [(0, 2, 3, 1), (2, 4, 3), (0, 1, 6, 5), (5, 6, 7)], M['egret']); mb.lathe((-1.0, 0, -.02), (1.1, 0, .05), [(0, .02), (.5, .07), (1.0, .11), (1.5, .05), (2.1, .01)], M['egret'], 8); bd = kit.stash([mb.obj('egret')])
    v_ = Vector(CT - CP); L__ = v_.length; v_.normalize(); rt = v_.cross(Vector((0, 0, 1))).normalized(); up_ = rt.cross(v_); q = RS(14); D_ = {'1_stones': 75, '2_washaway': 60}.get(K, 150); hf = D_ * math.tan(math.radians(S['fov'] / 2))
    for i in range(13): s_ = (i % 2) * 2 - 1; r_ = (i + 1) // 2; P = Vector(CP) + v_ * (D_ + 2.2 * r_) + rt * (hf * (.25 if K == '4_river_turns' else -.20) + (s_ * 2.4 * r_ + q.uniform(-.7, .7)) * D_ / 75) + up_ * (hf * (.84 if K == '4_river_turns' else .60) + (-1.5 * r_ + q.uniform(-.5, .5)) * D_ / 75); kit.place(bd, P, math.atan2(rt.y, rt.x) + 1.15 + q.uniform(-.15, .15), q.uniform(-.2, .1), s=.85 * D_ / 75)

# ---------------------------------------------------------------- camera and render
c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(S['fov']); c.clip_end = 6000; c.clip_start = .1; P, T = S['cam']; co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler()
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = a.w; r.resolution_y = a.w * 16 // 9; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
y = sc.cycles; y.samples = a.spp; y.use_adaptive_sampling = not ANIM; y.adaptive_threshold = .03; y.adaptive_min_samples = 4; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.max_bounces = 3 if ANIM else 5; y.diffuse_bounces = 3 if K == '3_tunnel' else 1 if ANIM else 2; y.glossy_bounces = 1 if ANIM else 2; y.transparent_max_bounces = 8; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 14
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 1.0 if night else (.9 if K == '3_tunnel' else .42)
print('built', round(time.time() - T0, 1), flush=True)
def look(P, T): co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler()
if ANIM: exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anim.py')).read(), 'anim.py', 'exec'), globals())
if not ANIM: r.filepath = os.path.abspath(a.out); bpy.ops.render.render(write_still=True)
else:
    r.use_persistent_data = True; os.makedirs(a.out, exist_ok=True)
    for f in range(*[int(v) for v in a.frames.split(':')]):
        p = os.path.abspath(f'{a.out}/{K}_{f:04d}.png')
        if os.path.exists(p): continue
        if time.time() - T0 > a.budget: break
        t1 = time.time(); [u(f / 24.) for u in UPD]; t2 = time.time(); y.seed = f + 7; r.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print('frame', f, round(t2 - t1, 2), round(time.time() - t2, 2), flush=True)
print('done', round(time.time() - T0, 1))
