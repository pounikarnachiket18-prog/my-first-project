"""The Door Nobody Opens: shot list and renderer.   film.py SHOT outdir --w 720 --spp 6 [--us .1,.5 | --step 2 --part 0/2]"""
import sys, os, argparse, time
D = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(D + p) for p in ('', '/../../kailasa/blender', '/../../village-dam/blender')]
from kit import *
import kit, relief as RL
FPS = 24
SH = dict(A=8.5, B=8.0, C=6.0, D=3.6, I=4.0, E=16.0, T=3.0, P=4.2, N=4.2, W=3.6, R=9.0, Z=14.4, S=4.0, H=5.0, K=5.0, V=3.0, Y=4.2, G=3.6, Q=5.2)        # seconds; the cut (order and in/out points) is in assemble.py
ss = lambda x: x * x * (3 - 2 * x); cl = lambda x, a=0., b=1.: min(max((x - a) / (b - a), 0.), 1.); lerp = lambda a, b, k: np.array(a, float) * (1 - k) + np.array(b, float) * k
def path(K, u):
    """smooth curve through key values [(u, vector)]"""
    from scipy.interpolate import PchipInterpolator as PI; a = np.array([k for k, _ in K]); v = np.array([np.atleast_1d(q) for _, q in K], float); return PI(a, v, axis=0)(u)
def noise1(t, s=0): return sum(math.sin(t * f * 2 * math.pi + p + s * 1.7) * a for f, a, p in ((1.3, .30, 0), (2.9, .28, 1), (5.3, .22, 2), (8.7, .20, 4)))
class Film:
    def __init__(f, name): f.name = name; bpy.ops.wm.read_factory_settings(use_empty=True); f.ex = 0.; f.look = 'AgX - Medium High Contrast'; getattr(f, 'b_' + name)(); f.cam = bpy.context.scene.camera or camera((0, 0, 0), (1, 0, 0), 45, 1.); f.L0 = [(l, l.data.energy) for l in bpy.data.objects if l.type == 'LIGHT']; f.F0 = [(o, o.location.copy()) for o in bpy.data.objects if o.name.startswith('flame')]
    def view(f, P, T, fov, foc=None, fs=4.):
        c = f.cam; c.location = P; c.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); d = c.data; d.angle = math.radians(fov); d.dof.use_dof = foc is not None; d.dof.focus_distance = foc or 1; d.dof.aperture_fstop = fs
    def flick(f, t, amp=.10, level=None, only=None):
        for i, (l, e) in enumerate(f.L0): l.data.energy = e * (1 + amp * noise1(t, i % 7) * (l.data.type == 'POINT')) * (level(l, i) if level else 1)
        for i, (o, p) in enumerate(f.F0): k = level(o, i) if level else 1.; o.scale = (k * (1 + .06 * noise1(t * 1.3, i)),) * 2 + (k * (1 + .16 * noise1(t, i + 3)) + 1e-4,); o.rotation_euler = (.10 * noise1(t * .8, i), .10 * noise1(t * .7, i + 5), 0)
    def frame(f, i): t = i / FPS; n = SH[f.name]; getattr(f, 'f_' + f.name)(t / n, t, n)
    # the sealed door: hook, tools, cobras, finale
    def door(f): import chamber; chamber.build()
    A0 = ((-6.1, 0, 1.42), (0, 0, 1.46), 43, 5.9)
    def b_A(f): f.door()
    def f_A(f, u, t, n): k = ss(u) * .5 + u * .5; f.view(lerp((-6.1, 0, 1.42), (-3.55, 0, 1.55), k), lerp((0, 0, 1.46), (0, 0, 1.62), k), 43, 5.9 - 2.5 * k, 4.); f.flick(t)
    b_Z = b_A
    def f_Z(f, u, t, n):
        K = path([(0, (-2.7, -.0, 1.50, 1.62)), (.52, (-2.05, 0, 1.58, 1.62)), (.60, (-2.5, 0, 1.56, 1.60)), (.70, (-4.0, 0, 1.50, 1.54)), (.80, (-5.2, 0, 1.45, 1.49)), (.90, (-5.9, 0, 1.427, 1.467)), (1, (-6.1, 0, 1.42, 1.46)), (1.1, (-6.1, 0, 1.42, 1.46))], u); f.view(K[:3], (0, 0, K[3]), 43, -K[0] - .2, 4.); s = t - n; a, b = 8.6, 10.2
        def lev(o, i): p = o.location; j = (0 if p.y < 0 else 1) + (i % 5) * .3; out = 1 - cl(t, a + .10 * j, a + .10 * j + .35); on = ss(cl(t, b + .28 * j, b + .28 * j + .6)); v = max(out, on); return v if (o.type == 'MESH' or o.data.type == 'POINT') else (.10 + .90 * v if p.x < -5 else max(v, .02))
        f.flick(s, .10 + .30 * cl(t, 6.6, 8.4) * (t < 8.7), lev)
    def b_T(f):
        f.door(); extra_mats(); from treasure import link
        for nme, at, rot, h in (('sledgehammer_01', (-1.46, -.10, .0), (0, 0, .8), None), ('crowbar_01', (-1.62, .42, .0), (0, 0, 2.2), None), ('cross_pein_hammer', (-1.72, -.52, .0), (0, 0, -.5), None)):
            e = kit.model(nme, (0, 0, 0)); bpy.context.view_layer.update(); O = [o for o in e.children_recursive if o.type == 'MESH']; B = np.array([o.matrix_world @ Vector(c) for o in O for c in o.bound_box]); d = B.max(0) - B.min(0); ax = int(np.argmin(d)); R0 = Matrix.Identity(4) if ax == 2 else Matrix.Rotation(math.pi / 2, 4, 'Y' if ax == 0 else 'X'); C = B.mean(0); e.matrix_world = Matrix.Translation((at[0], at[1], .012 + d[ax] / 2)) @ Matrix.Rotation(rot[2], 4, 'Z') @ R0 @ Matrix.Translation(-Vector(C)) @ e.matrix_world
        import mesh as MS; mb = MS.MB(); mb.torus((-1.95, .06, .0125), (0, 0, 1), .042, .003, M['strap'], 40, 8)
        for k, a in enumerate((.2, .7, 1.3, 2.0)): c, s = math.cos(a), math.sin(a); p = np.array([-1.95 + .045 * c, .06 + .045 * s, .012 + .003 * k]); q = p + .13 * np.array([c, s, 0]); mb.cyl(p, q, .0045, M['strap'], 10); mb.torus(p, (0, 0, 1), .014, .003, M['strap'], 20, 6); mb.box(q - np.array([.012 * c - .010 * s, .012 * s + .010 * c, 0]), (.022, .026, .005), M['strap'], a)
        mb.obj('keys')
    def f_T(f, u, t, n): f.view(lerp((-3.75, -.62, 1.02), (-3.45, -.22, .96), u), lerp((-1.35, -.02, .26), (-1.25, .02, .34), u), 46, 2.25, 3.2); f.flick(t + 3)
    def b_N(f): f.door()
    def f_N(f, u, t, n): f.view(lerp((-1.38, -.85, 1.35), (-1.12, -.10, 1.62), ss(u)), lerp((0, -.42, 1.30), (0, -.38, 1.68), ss(u)), 40, 1.20, 2.8); f.flick(t + 6, .30)
    # the temple
    def b_B(f):
        import tower; tower.mats(); tower.tower(); tower.street(); tower.board(); f.people = tower.crowd(); tower.sky((24, 40), 5.8)
    def f_B(f, u, t, n):
        k = ss(u) * .6 + u * .4; P = path([(0, (-112, -2.6, -.35)), (.45, (-104, -3.4, 5.5)), (1, (-86, -5.2, 19))], k); T = path([(0, (0, -.4, 12.4)), (1, (0, 0, 17.0))], k); f.view(P, T, 40)
        if f.people: f.people(t)
    # opened vaults
    def gold(f):
        materials(); import treasure as TR; TR.extra(); s = N('saff'); s.out(s.bsdf((.9, .28, .02), .6)); return TR
    def b_C(f): f.L, f.K = f.gold().vault()
    def f_C(f, u, t, n): a = 1.95 * ss(cl(t, .7, 3.6)); f.L[0].rotation_euler.z = -a; f.L[1].rotation_euler.z = a; k = ss(cl(u, .05, 1)); f.view(lerp((-3.9, 0, 1.45), (-1.25, 0, 1.45), k), lerp((0, 0, 1.25), (2.4, 0, .80), k), 48, 3.7 + .1 * k, 4.); f.flick(t)
    b_D = b_C
    def f_D(f, u, t, n): f.L[0].rotation_euler.z = -1.95; f.L[1].rotation_euler.z = 1.95; f.view(lerp((1.00, -.75, .78), (1.12, .55, .98), u), lerp((2.35, -.12, .42), (2.45, .22, .56), u), 40, 1.42, 2.4); f.flick(t)
    def b_I(f): f.gold().vishnu()
    def f_I(f, u, t, n): k = ss(u) * .5 + u * .5; f.view(lerp((-7.2, 2.3, 1.35), (-7.75, .5, 1.75), k), lerp((0, .75, 1.20), (0, .12, 1.30), k), lerp(41, 48, k), 7.7, 5.6); f.flick(t)
    # three doors, one behind another
    def b_E(f): import passage; f.G, f.W, f.lamp = passage.build(); f.ex = .75
    def f_E(f, u, t, n):
        g = 1.75 * ss(cl(t, 4.9, 6.9)); w = 1.85 * ss(cl(t, 8.5, 10.9)); f.G[0].rotation_euler.z = -g; f.G[1].rotation_euler.z = g; f.W[0].rotation_euler.z = -w; f.W[1].rotation_euler.z = w
        x = path([(0, -17.0), (4.6, -12.3), (6.2, -11.2), (8.6, -8.4), (10.2, -7.3), (13.0, -4.2), (16, -3.25)], t)[0]; f.view((x, .03 * math.sin(t * 1.1), 1.50 + .012 * math.sin(t * 5.2) * (t < 13)), (x + 5, 0, 1.52), 45, path([(0, 4.6), (4.9, 2.6), (7.5, 2.8), (9, 2.6), (12, 3.6), (16, 3.1)], t)[0], 4.); f.lamp.location = (x + .9, -.55 + .04 * math.sin(t * 2.6), 1.25); f.flick(t, .12)
    # paper
    def paper(f): materials(); import treasure as TR, desk; TR.extra(); return desk
    def b_P(f): f.d = f.paper(); f.p = f.d.court(os.environ.get('TMPDIR', '/tmp'))
    def f_P(f, u, t, n): f.d.land(f.p, (t - .15) / 1.0); f.view(lerp((.10, -.50, .52), (.04, -.30, .47), ss(u)), lerp((-.01, .06, .02), (.01, .0, .0), ss(u)), 42, .60, 3.2); f.flick(t)
    def b_R(f): f.d = f.paper(); f.p = f.d.book(os.environ.get('TMPDIR', '/tmp'))
    def f_R(f, u, t, n): f.d.turn(f.p[0], [ss(cl(t, 4.0 + .52 * i, 4.95 + .52 * i)) for i in range(7)]); f.view(lerp((-.18, -.52, .40), (.10, -.40, .50), ss(u)), lerp((.06, .02, .03), (.0, .02, .03), ss(u)), 44, .60, 2.8); f.flick(t)
    # sea
    def b_W(f): import sea; f.s = sea.build(); f.ex = .8
    def f_W(f, u, t, n): f.s(t); f.view(lerp((0, 0, 2.3), (1.2, .2, 2.6), u), lerp((30, 2, 3.4), (30, 3, 3.6), u), 48)
    # the dramatic scenes
    def b_S(f): import action; f.s = action.party(); f.ex = .45
    def f_S(f, u, t, n): f.view(lerp((-3.3, -.18, .62), (-2.9, .10, .80), u), lerp((-9.5, .0, 1.34), (-7.5, .02, 1.40), u), 40, lerp(5.6, 2.9, u), 4.); f.flick(t); f.s(t)
    def b_H(f): import action; f.s = action.haul(); f.ex = .25
    def f_H(f, u, t, n): f.view(lerp((-6.75, -1.16, .60), (-6.25, -1.22, .82), ss(u)), lerp((-1.6, .20, 1.22), (-1.2, .14, 1.34), u), 46, lerp(4.4, 3.4, u), 4.); f.flick(t); f.s(t)
    def b_K(f): import action; f.s = action.cobra(); f.ex = .35
    def f_K(f, u, t, n): h = f.s(t); C = lerp((-3.15, -.58, .50), (-2.72, -.30, .72), ss(u)); T = lerp((-1.75, .02, .16), h - (0, 0, .13), .35 + .65 * ss(cl(u, .05, .6))); f.view(C, T, lerp(38, 33, ss(u)), float(np.linalg.norm(h - C)) - .02, 4.5); f.flick(t, .16)
    def b_G(f): TR = f.gold(); f.L, f.K = TR.vault(); import action as AC; f.s = AC.pour(TR); f.L[0].rotation_euler.z = -1.95; f.L[1].rotation_euler.z = 1.95; light((1.2, .2, 2.5), 26., .2, (1., .74, .46))
    def f_G(f, u, t, n): f.view(lerp((.25, -.95, .92), (.62, -.80, 1.02), u), lerp((2.30, .86, 1.06), (2.32, .66, .94), u), 47, 2.0, 3.6); f.flick(t); f.s(t)
    def b_V(f):
        f.b_W(); import action as AC; f.AC = AC; f.ex = .55; f.bl = [AC.bolt((900, 120, 330), (900, 60, 4), 3, 1.5), AC.bolt((800, -90, 300), (800, -150, 4), 8, 1.3)]; f.T = [[(.85, 1.)], [(2.35, .9)]]; f.rn = AC.rain((0, 0, 2.4), (1, .06), 1800, wind=(-1.5, 3.)); f.bg = AC.storm(1.2); f.sn = light((0, 0, 90), .001, col=(.70, .80, 1.), kind='SUN', angle=.02); f.sn.rotation_euler = Vector((.92, .08, .34)).to_track_quat('Z', 'Y').to_euler(); f.L0 = []; q = [n for n in M['sea'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; q.inputs['Base Color'].default_value = (.022, .085, .100, 1); q.inputs['Roughness'].default_value = .18; b = [n for n in M['sea'].node_tree.nodes if n.type == 'BUMP'][0]; b.inputs['Strength'].default_value = .30; b.inputs['Distance'].default_value = .05
        for o, m in ((o, m) for o in bpy.data.objects for m in o.modifiers if m.type == 'OCEAN'): m.wave_scale = 3.3; m.choppiness = 1.2; m.foam_coverage = .30; m.wind_velocity = 17
    def f_V(f, u, t, n):
        f.s(t * 1.1); C = lerp((0, 0, 6.6), (1.8, .2, 7.2), u); f.view(C, lerp((30, 2, 5.6), (30, 2.6, 6.2), u), 48); F = 0.
        for (o, e), T in zip(f.bl, f.T): v = f.AC.flash(t, T); F += v; o.hide_render = bool(v < .03); e.inputs[1].default_value = 90 * v
        f.sn.data.energy = .30 + 2.0 * F; f.bg.default_value = .50 + .75 * F; f.rn(t, C)
    def b_Y(f):
        import tower, action as AC; f.AC = AC; tower.mats(); tower.tower(); tower.street(); tower.sky((24, 40), .001); f.ex = .55; f.bg = AC.storm(.4); [setattr(o.data, 'energy', 0) for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']; f.bl = [AC.bolt((60, -22, 125), (60, -9, 22), 11, .17, 6), AC.bolt((75, 34, 130), (75, 24, 18), 6, .16, 5)]; f.T = [[(.70, 1.)], [(2.45, 1.)]]; f.rn = AC.rain((-108, -2.6, 1.), (1, .02), 2600, wind=(-.6, 2.2), far=34.); f.sn = light((0, 0, 90), .001, col=(.70, .80, 1.), kind='SUN', angle=.02); f.sn.rotation_euler = Vector((-.60, -.45, .62)).to_track_quat('Z', 'Y').to_euler()
        for x, y, z, e, r in ((-13.5, 0, 6.5, 2600, .5), (-17, -4.4, 3.2, 900, .3), (-17, 4.4, 3.2, 900, .3), (-28, 0, 1.2, 500, .3)): light((x, y, z), e, r, (1., .60, .27))
        o = light((-34, 0, .5), 9000, col=(1., .66, .34), kind='SPOT', spot_size=1.5, spot_blend=1.); o.rotation_euler = Vector((-34 - 0, 0, .5 - 24)).to_track_quat('Z', 'Y').to_euler()
        for n_ in ('road', 'asphalt', 'street'):
            if n_ in M:
                for q in M[n_].node_tree.nodes:
                    if q.type == 'BSDF_PRINCIPLED': [M[n_].node_tree.links.remove(l) for l in list(q.inputs['Roughness'].links)]; q.inputs['Roughness'].default_value = .16
    def f_Y(f, u, t, n):
        C = lerp((-108, -2.6, .4), (-99, -2.8, 3.2), ss(u) * .5 + u * .5); f.view(C, lerp((0, -.3, 15.0), (0, 0, 16.5), u), 42); F = 0.
        for (o, e), T in zip(f.bl, f.T): v = f.AC.flash(t, T); F += v; o.hide_render = bool(v < .03); e.inputs[1].default_value = 110 * v
        f.sn.data.energy = 5. * F; f.bg.default_value = .10 + .55 * F; f.rn(t, C)
    def b_Q(f):
        """golden dusk: lamps lit, tower floodlit from below"""
        import tower; tower.mats(); tower.tower(); tower.street(); f.people = tower.crowd(); tower.sky((5, 62), 1.1); f.ex = .55; k = bpy.context.scene.world.node_tree; m = [n for n in k.nodes if n.type == 'MIX'][0]; m.inputs[7].default_value = (1.25, .74, .66, 1); k.nodes['Background'].inputs[1].default_value = .30
        for x, y, z, e, r in ((-13.5, 0, 6.5, 2600, .5), (-17, -4.4, 3.2, 900, .3), (-17, 4.4, 3.2, 900, .3), (-28, 0, 1.2, 500, .3)): light((x, y, z), e, r, (1., .60, .27))
        for y in (-15, 15): o = light((-30, y, 4.5), 26000, col=(1., .66, .34), kind='SPOT', spot_size=1.3, spot_blend=1.); o.rotation_euler = Vector((-30, y * .7, 4.5 - 21)).to_track_quat('Z', 'Y').to_euler()
    def f_Q(f, u, t, n):
        f.view(lerp((-96, 3.4, .6), (-88, 2.6, 6.5), ss(u) * .5 + u * .5), lerp((0, .4, 16.5), (0, 0, 15.5), u), 46); f.people(t)
def extra_mats():
    import treasure as TR; TR.extra()
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=6); ap.add_argument('--us'); ap.add_argument('--step', type=int, default=2); ap.add_argument('--part', default='0/1'); ap.add_argument('--win', help='first-last frame'); ap.add_argument('--threads', type=int, default=4); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); n = round(SH[a.shot] * FPS); p, q = (int(v) for v in a.part.split('/')); I = [round(float(u) * n) for u in a.us.split(',')] if a.us else [i for i in range(0, n + a.step, a.step) if not a.win or int(a.win.split('-')[0]) <= i <= int(a.win.split('-')[1])][p::q]; F = None
    for i in I:
        o = f'{a.out}/{a.shot}_{i:04d}.png'
        if os.path.exists(o) and not a.us: continue
        F = F or Film(a.shot); F.frame(i); t = time.time(); render(o + '.tmp.png', a.w, a.spp, a.threads, F.look, F.ex); os.replace(o + '.tmp.png', o); print(a.shot, i, round(time.time() - t, 1), flush=True)
    print('ALL', a.shot, a.part, flush=True)
