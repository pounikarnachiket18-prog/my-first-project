"""Motion for every clip; runs inside scene.py. Each function in UPD gets the clip's own time in seconds and sets the whole scene for it."""
from timeline import DUR; from fridge import DOORS, hinge; from mathutils import noise as mn
D = DUR[a.shot]; V3 = Vector; base = {}
def ss(x, a, b): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def mix(a, b, k): return a + (b - a) * k
def named(*n): return [o for o in bpy.data.objects if o.name.split('.')[0] in n and not o.hide_render]
def hold(o): return base.setdefault(o.name, o.matrix_world.copy())
def shift(L, v):
    for o in L: o.matrix_world = Matrix.Translation(v) @ hold(o)
def turn(P, c, an): d = P - c; return c + Matrix.Rotation(an, 3, 'Z') @ d
def cam(P, T, z=(1., .9), orb=(0, 0), up=(0, 0), lens=None, focus=None, shake=None, hand=.004):
    """push from z[0] to z[1] times the distance while orbiting orb degrees"""
    P, T = V3(P), V3(T)
    def f(t):
        k = t / D; k = k * .75 + .25 * ss(k, 0, 1); q = turn(T + (P - T) * mix(*z, k), T, math.radians(mix(*orb, k))) + V3((0, 0, mix(*up, k))); g = T.copy(); s = shake(t) if shake else 0.
        n = lambda i, r: mn.noise(V3((t * r, i * 7.3, 1.7))); q += V3((n(1, .7), n(2, .7), n(3, .7))) * hand; g += V3((n(4, .6), 0, n(5, .6))) * hand * 1.2 + V3((n(6, 13), 0, n(7, 13))) * s
        co.location = q; co.rotation_euler = (g - q).to_track_quat('-Z', 'Y').to_euler(); c.dof.focus_distance = (V3(focus or S[4]) - q).length
        if lens: c.lens = lens
    UPD.append(f)
def air(rate): UPD.append(lambda t: drive('AIR', t * rate))
def drift(name, v, life=1.6, spread=.0):
    """motes that are born, drift along v (metres a second) and fade"""
    o = bpy.data.objects[name]; me = o.data; n = len(me.vertices); B = np.zeros(n * 3); me.vertices.foreach_get('co', B); B = B.reshape(-1, 3); Z = np.zeros(n * 3); me.attributes['scl'].data.foreach_get('vector', Z); Z = Z.reshape(-1, 3); q = RS(n); ph = q.rand(n); W = np.array(v, float) + q.normal(size=(n, 3)) * spread
    def f(t): u = (t / life + ph) % 1; me.vertices.foreach_set('co', (B + W * ((u - .5) * life)[:, None]).astype(np.float32).ravel()); me.attributes['scl'].data.foreach_set('vector', (Z * np.sin(np.pi * u)[:, None] * 1.25).astype(np.float32).ravel()); me.update()
    UPD.append(f)
def lamps(sel=None):
    L = [(o, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT' and (not sel or sel(o))]
    def f(k):
        for o, e in L: o.data.energy = e * k
    return f
def blink(t, at): return max([0.] + [1 - min(1, abs(t - x) / .09) for x in at])
def loose(o):
    """vertices of a merged mesh as an array, and a way to put them back"""
    me = o.data; n = len(me.vertices); B = np.zeros(n * 3); me.vertices.foreach_get('co', B); return B.reshape(-1, 3), lambda V: (me.vertices.foreach_set('co', V.astype(np.float32).ravel()), me.update())
hot = lambda o: o.data.color[0] > .9 and o.data.color[1] < .4
try: h = Henry.last
except (NameError, AttributeError):
    h = getattr(__import__('henry_act').Henry, 'last', None)
import henry_act; from henry_act import an
if K == '0_push':
    B_ = VAR == 'b'; T1, T2, T3 = (.35, 1.1, 1.75) if not B_ else (.4, 1.3, 2.05); FR = [o for o in bpy.data.objects if 'fr' in o]; X = .152; top = [o for o in FR if hold(o).translation.z > 1.67 and o.type == 'MESH' and o.name.split('.')[0] not in ('cloth', 'logo', 'top')]
    def f(t):
        s = X * (.38 * ss(t, .15, T1 + .45) + .62 * ss(t, T2, T3) ** 1.6); shift(FR, V3((0, s, 0))); e = (1 - ss(t, T3, T3 + .5)); br = e * (math.sin(t * 9) * .35 + .5 * ss(t, T1, T2) * (1 - ss(t, T2, T3))); w = math.exp(-max(0, t - T3) * 5) * (t > T3)
        for o in top: o.matrix_world = Matrix.Translation(V3((0, 0, .012 * abs(math.sin((t - T3) * 24)) * w))) @ o.matrix_world
        henry_act.push(h, -.655 / henry_act.SC, s=s / henry_act.SC, step=.20 * ss(t, T1 + .25, T2 + .15), lift=.05 * math.sin(math.pi * ss(t, T1 + .25, T2 + .15)), br=br, pitch=-18 + 8 * br, yaw=-30 - (24 if B_ else 0) * ss(t, T3 + .3, T3 + .8))
        k = 1 - ss(t, T3 + .15, T3 + .5); bl = blink(t, (T3 + .08, .2)); h.face(eyebrows_BOTH_down=.95 * k, eye_BOTH_slit=.55 * k * (1 - bl), eye_BOTH_closure=bl, mouth_retraction=.75 * k, mouth_part_later=.35 * k, nose_BOTH_elevation=.6 * k, mouth_corner_puller=.8 * (1 - k), eyebrows_BOTH_up=.4 * (1 - k))
    UPD.append(f); sh = lambda t: .035 * math.exp(-max(0, t - T3) * 6) * (t > T3)
    if B_: cam((1.50, -.62, 1.66), (.02, -1.02, 1.40), (1.02, .92), (0, -7), lens=28, focus=(0, -1.38, 1.55), shake=sh)
    else: cam(S[0], S[1], (1.03, .88), (0, 5), shake=sh)
elif K == '3_ice':
    GRIP = story.GRIP
    z = 1.30; u = V3((.30, .10, 1)).normalized(); tip = V3((0, .035, z - .03)); KN = named('blade', 'grip'); at = tip + u * .225 + u.cross(V3((.25, -1, 0))) * .006; out = V3((0, -.040, 0)) if VAR == 'b' else V3(); iv = h.mw.inverted().to_3x3(); ch, put = loose(named('chips')[0]); ch = ch.reshape(130, -1, 3); cc = ch.mean(1); loc = ch - cc[:, None]; q_ = RS(6)
    HIT = {'': (.32, .95, 1.58, 2.21, 2.84), 'b': (.45, 1.15, 2.55), 'c': (-.4,)}[VAR]; DEEP = VAR == 'b'
    def depth(t):
        if VAR == 'c': return .02 + .42 * ss(t, .35, 1.25)
        d = .085
        for i, x in enumerate(HIT):
            up = .13 if DEEP and i == 2 else .085; lo = -.112 if DEEP and i == 2 else 0.
            if t < x: prev = HIT[i - 1] if i else None; r = up if prev is None else mix(0, up, ss(t, prev + .10, x - .16)); return mix(r, lo, ss(t, x - .13, x) ** 2 if t > x - .13 else 0)
            d = lo
        return mix(d, .085, ss(t, HIT[-1] + .1, HIT[-1] + .45)) if not DEEP else d
    ice = [(o, *loose(o)) for o in named('ice', 'icef')]; H1 = V3((-.012, -.012, z - .135))
    if DEEP: ribbon([[H1, H1 + V3((q.uniform(-.03, .03), -.03, .05)), H1 + V3((q.uniform(-.12, .12), -.10, .16)), H1 + V3((q.uniform(-.26, .26), -.20, q.uniform(.22, .42)))] for _ in range(30)], 'gas', .045, 21)
    if VAR == 'c':
        s_ = Sh('drip'); M['drip'] = s_.out(s_.n('ShaderNodeBsdfGlass', {'Color': (.8, .92, 1, 1), 'Roughness': .02, 'IOR': 1.33}).outputs[0], haze=False); mb = MB(); [mb.lathe((0, 0, -.004), (0, 0, .008), [(0, .0006), (.003, .0034), (.006, .0032), (.012, .0003)], M['drip'], 10)]; dr = mb.obj('dripsrc'); dr.hide_render = True; DR = instancer('drips', dr, np.zeros((26, 3)), np.zeros((26, 3)), np.ones(26)); dx = q_.uniform(-.16, .16, 26); dp = q_.rand(26)
    def f(t):
        d = u * depth(t) + out; shift(KN, d); P = h.P; an.stand(P, lean=16 + 5 * (1 - min(1, depth(t) / .085))); an.rest_arm(P, 'L'); g_ = at + d; an.grab(P, 'R', h.r(g_), h.r(g_ + V3((-.06, .09, .03))), it=6, **GRIP(iv)); an.head_look(P, pitch=18, yaw=-6, eyes=(-4, 8)); h.done()
        past = [x for x in HIT if x <= t]; age = t - past[-1] if past else 0.; k = len(past); r = RS(40 + k); v = np.stack([r.normal(size=130) * .42, -np.abs(r.normal(size=130)) * .30, .35 + np.abs(r.normal(size=130)) * .75], 1); p = np.array(tip + out + V3((0, 0, .035))) + v * age; p[:, 2] -= 3.6 * age * age; p[:, 2] = np.where(p[:, 1] > .0, np.maximum(p[:, 2], z + .004), p[:, 2]); an_ = age * 9; R = np.array([[math.cos(an_), 0, math.sin(an_)], [0, 1, 0], [-math.sin(an_), 0, math.cos(an_)]]); put(((loc @ R) * (1.15 if past and VAR != 'c' else 0) + p[:, None]).reshape(-1, 3))
        if DEEP: drive('AMT_gas', .50 * ss(t, HIT[2], HIT[2] + .3)); [setattr(o, 'hide_render', t < HIT[2]) for o in bpy.data.objects if o.name.startswith('air')]; drive('AIR', max(0, t - HIT[2]) * 1.5 + .001)
        if VAR == 'c':
            m = 1 - .72 * ss(t, 1.0, 3.9)
            for o, B, pt in ice: W = B.copy(); W[:, 2] = z - .105 + (B[:, 2] - z + .105) * m; pt(W)
            a_ = (t * 1.1 + dp) % 1; Q = np.stack([dx, np.full(26, -.006) - .01 * a_, z - .105 + .10 * m - .02 - .30 * a_ ** 2], 1); DR.data.vertices.foreach_set('co', Q.astype(np.float32).ravel()); DR.data.attributes['scl'].data.foreach_set('vector', np.repeat((ss(t, 1., 1.5) * np.ones(26))[:, None], 3, 1).astype(np.float32).ravel()); DR.data.update()
    UPD.append(f); sh = lambda t: max([0.] + [(.030 if DEEP and i == 2 else .010) * math.exp(-(t - x) * 9) for i, x in enumerate(HIT) if t >= x])
    if DEEP: cam((.10, -.68, 1.36), (.0, .01, 1.285), (1.06, .86), (-4, 5), shake=sh, hand=.002)
    elif VAR == 'c': cam((-.20, -.62, 1.40), (.0, .02, 1.28), (.94, .84), (-3, 7), hand=.002)
    else: cam(S[0], S[1], (1.05, .90), (0, 8), shake=sh, hand=.002)
elif K == '4_blast':
    AIRS = [o for o in bpy.data.objects if o.name.startswith('air')]
    TB = .42 if VAR == '' else .16; Oi = O.inverted(); PT = [(o, (O @ hinge(an_)).inverted() @ o.matrix_world.copy(), an_) for L, an_ in DOORS for o in L]; fire = lamps(lambda o: hot(o)); c0 = V3((0, YB - .40, .95)); FL = [(o, o.matrix_world.copy()) for o in g_fly] if (g_fly := globals().get('FLY')) else []; dt = next(o for o in bpy.data.objects if o.name.startswith('dotsember')); me = dt.data; n = len(me.vertices); E0 = np.zeros(n * 3); me.vertices.foreach_get('co', E0); E0 = E0.reshape(-1, 3); Z0 = np.zeros(n * 3); me.attributes['scl'].data.foreach_get('vector', Z0); Z0 = Z0.reshape(-1, 3); ps = RS(3).uniform(0, 6, n); c1 = np.array(c0)
    def f(t):
        g = max(0, t - TB); k = 1 - math.exp(-g * 9) * math.cos(g * 14) if g else 0.; on = min(1, g * 12)
        for o, m, an_ in PT: o.matrix_world = O @ hinge(an_ * k) @ m
        drive('AMT_heat', .95 * min(1, g * 7)); [setattr(o, 'hide_render', g <= 0) for o in AIRS]; drive('AIR', g * 1.15 + .001); fire(.0001 + on * (1.9 * math.exp(-g * 7) + .82 + .16 * mn.noise(V3((t * 9, 0, 0))) + .10 * math.sin(t * 31)))
        for i, (o, m) in enumerate(FL):
            v = m.translation - c0; r = 1.45 * (1 - math.exp(-g * 3.2)); p = c0 + v * r + V3((0, 0, 1.0 * g - 1.9 * g * g)); p.z = max(p.z, .06); o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(g * (5 + i), 4, V3((1, .4 * i - 1, .5))) @ Matrix.Translation(-m.translation) @ m; o.scale = o.scale * (1 if g else .001)
        r = 1.25 * (1 - np.exp(-g * 4.2)); Q = c1 + (E0 - c1) * r; Q[:, 2] += .22 * g - .16 * g * g; Q[:, 0] += .04 * np.sin(g * 5 + ps); me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.attributes['scl'].data.foreach_set('vector', (Z0 * (on * (.65 + .5 * np.sin(g * 11 + ps * 3)) * math.exp(-g * .35))[:, None]).astype(np.float32).ravel()); me.update()
    UPD.append(f); sh = lambda t: .13 * math.exp(-max(0, t - TB) * 3.2) * (t >= TB)
    if VAR == 'b': cam((-.42, -2.35, .72), (.04, -.6, 1.10), (.80, 1.12), (-3, 4), lens=25, shake=sh)
    else: cam(S[0], S[1], (.90, 1.04), (0, -5), shake=sh)
elif K == '5_story':
    B_ = VAR == 'b'
    def f(t):
        P = h.P; sw = math.sin(t * 1.3); an.stand(P, lean=2, turn=2 * sw, sway=.008 * sw, breath=math.sin(t * 2.2))
        if not B_:      # namaste
            k = ss(t, .05, .55); nod = math.sin(math.pi * ss(t, .55, 1.35)); y_ = P.head('spine01').y
            for S_ in 'LR': sg = 1 if S_ == 'L' else -1; w0 = V3((sg * .27, -.12, 1.02)); w1 = V3((sg * .066, -.30, 1.22)); an.hand(P, S_, w0.lerp(w1, k), pole=(sg, .2, -.55), point=V3((sg * .3, -.7, -.3)).lerp(V3((-sg * .10, -.22, 1)), k), normal=V3((-sg, 0, .01)), curl=mix(18, 1, k), thumb=0, shrug=4)
            an.head_look(P, pitch=-2 + 13 * nod, yaw=-4, roll=2, eyes=(0, 9 * nod)); h.done(); bl = min(1, max(blink(t, (.12,)), .8 * nod)); h.face(eye_BOTH_closure=bl, mouth_corner_puller=.95, eyebrows_BOTH_up=.35)
        else:           # a shrug, then his eyes go to the fridge
            a_ = ss(t, .1, .6); w = ss(t, 2.7, 3.3); m = math.sin(t * 4.2) * .012; hs = 7 * math.sin((t - .5) * 7) * ss(t, .5, .8) * (1 - ss(t, 1.8, 2.3))
            an.hand(P, 'R', V3((-.24, -.20, 1.02)).lerp(V3((-.30, -.36, 1.20 + m)), a_).lerp(V3((-.13, -.34, 1.33)), w), pole=(-1, .3, -.8), point=V3((-.75, -.5, .35)).lerp(V3((.35, -.15, 1)), w), normal=V3((.1, -.45, .9)).lerp(V3((.2, 1, .1)), w), curl=mix(12, 30, w), thumb=-4, shrug=6 + 4 * a_)
            an.hand(P, 'L', V3((.24, -.20, 1.02)).lerp(V3((.22, -.36, 1.17 - m)), a_).lerp(V3((.26, -.16, 1.0)), w), pole=(1, .3, -.8), point=V3((.1, -.85, .45)), normal=V3((-.4, -.2, .9)), curl=16, thumb=0, shrug=5 + 4 * a_)
            an.head_look(P, pitch=0 + 3 * w, yaw=-4 + hs - 30 * w, roll=4 * (1 - w), eyes=(-10 * w, 0)); h.done(); bl = blink(t, (.4, 2.0, 2.75, 4.6)); h.face(eyebrows_BOTH_up=.8, eyebrows_BOTH_inner_up=.7 * w, mouth_corner_puller=.45 * (1 - w), mouth_open=.12 + .30 * ss(t, 3.0, 3.4), eye_BOTH_opened_up=(.2 + .5 * w) * (1 - bl), eye_BOTH_closure=bl)
    UPD.append(f)
    if B_: cam(S[0], S[1], (.92, .72), (0, 5))
    else: cam((.55, -3.05, 1.45), (.60, -.8, 1.28), (.86, .74), (3, -2))
elif K == '2_inside': air(.55); drift('dotsember2', (0, .10, .16), 1.3); cam(S[0], S[1], (1.04, .80), (-3, 5))
elif K == '2_cutaway':
    air(.42); drift('dotsember6', (0, 0, .42), 1.4, .03); UPD.append(lambda t: (drive('HEAT', mix(.25, 1.15, ss(t, 0, 2.6)) + .05 * math.sin(t * 6)), drive('AMT_heat', mix(.12, .62, ss(t, .6, 3.2))))); cam(S[0], S[1], (1.06, .80), (6, -6))
elif K == '4_compressor':
    V0, put = loose(named('motor')[0]); c_ = V3((-.05, -.13, .06)); b_ = np.array(V3((1., -.18, 0)).normalized()); k_ = np.array(c_ + V3((-.030, .012, .150))); al = (V0 - k_) @ b_; rad = np.linalg.norm(V0 - k_ - al[:, None] * b_, axis=1); pis = (al > .005) & (al < .06) & (rad < .0172) & (np.abs(V0[:, 2] - k_[2]) < .0172); rot = (np.linalg.norm(V0[:, :2] - np.array(c_)[:2], axis=1) < .028) & ~pis; dj = bpy.data.objects['dotsember4']; J0, jp = loose(dj); jl = (J0 - k_) @ b_; J = J0 - jl[:, None] * b_
    wk = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('motor', 'cyl', 'comp')]
    def f(t):
        ph = t * math.tau * mix(2.6, 4.6, t / D); x = .009 * math.sin(ph); W = V0.copy(); W[pis] += b_ * x; put(W); jp(J + (.079 - (.079 - jl) * (.079 - .053 - x) / .026)[:, None] * b_); j = V3((mn.noise(V3((t * 15, 0, 0))), mn.noise(V3((t * 15, 5, 0))), 0)) * .0016 * (1 + t / D); shift(wk, j); drive('HEAT', .7 + .4 * t / D)
    UPD.append(f); drift('dotsember5', (0, 0, .09), 1.2, .02); cam(S[0], S[1], (1.05, .84), (-4, 6), hand=.0012, shake=lambda t: .0025)
elif K == '7_meter':
    dig = sorted([o for o in bpy.data.objects if o.type == 'FONT' and o.data.body != 'kWh'], key=lambda o: o.location.x); mt = named('meter')[0]; V0, put = loose(mt); ri = [i for i, m in enumerate(mt.data.materials) if m == M['red']][0]; vi = np.array(sorted({v for p in mt.data.polygons if p.material_index == ri for v in p.vertices})); cx = V0[vi].mean(0); cc = np.array([.68, -.115, cx[2]]); bl_ = [(o, *loose(o)) for o in named('bill', 'ink')]
    def f(t):
        v = 8942 + 46 * (t / D) ** 1.5; s = f'{int(v):05d}'
        for o, ch in zip(dig, s): o.data.body = ch
        W = V0.copy(); r = .5 * t + .9 * t * t; an_ = r * math.tau; x, y_ = (V0[vi, 0] - .68), V0[vi, 1] + .115; W[vi, 0] = .68 + x * math.cos(an_) - y_ * math.sin(an_); W[vi, 1] = -.115 + x * math.sin(an_) + y_ * math.cos(an_); put(W); m = mix(.35, 1, ss(t, 0, D))
        for o, B, pt in bl_: W = B.copy(); W[:, 2] = 1.43 - (1.43 - B[:, 2]) * m; pt(W)
    UPD.append(f); air(.6); cam(S[0], S[1], (1.05, .84), (-4, 4), hand=.002)
elif K == '10_freezer':
    tip = V3((-.02, YB - .40, ZF + .19)); u = V3((-.30, -.62, .72)).normalized(); KN = named('blade', 'grip'); f_ = V3((1, .1, .45)); f_ = (f_ - u * f_.dot(u)).normalized(); at = tip + u * .225 + u.cross(f_) * .006; iv = h.mw.inverted().to_3x3(); HIT = (2.35, 2.95, 3.55, 4.15, 4.75)
    def dep(t):
        if t < 1.9: return .13
        nx = min([x for x in HIT if x >= t] or [t + .3]); pv = max([x for x in HIT if x < t] or [1.9]); return mix(mix(0 if pv > 1.9 else .13, .10, ss(t, pv + .08, nx - .17)), 0, ss(t, nx - .13, nx) ** 2 if t > nx - .13 else 0)
    def f(t):
        r = ss(t, .5, 1.5); d = u * dep(t) + V3((-.10, -.10, -.42)) * (1 - r); shift(KN, d); P = h.P; an.stand(P, lean=5 + 5 * r - 12 * dep(t)); g_ = at + d; an.grab(P, 'R', h.r(g_), h.r(g_ + V3((.05, -.09, .02))), it=6, pole=(-1, .3, -.6), point=iv @ V3((-.35, .85, .15)), normal=iv @ V3((-.8, -.4, -.3)), curl=66, thumb=38, shrug=7)
        an.hand(P, 'L', h.r((-.36, YB - .69, 1.42)), pole=(1, .4, -.8), point=iv @ V3((.1, .4, 1)), normal=iv @ V3((1, .3, 0)), curl=30, thumb=16); an.head_look(P, pitch=8 - 3 * (1 - r), yaw=8 + 16 * (1 - r), eyes=(2, 6)); h.done(); bl = blink(t, (.6, 1.8)); h.face(eyebrows_BOTH_down=.7 * r, eyebrows_BOTH_up=.6 * (1 - r), mouth_compression=.6 * r, eye_BOTH_slit=.3 * r * (1 - bl), eye_BOTH_closure=bl)
    UPD.append(f); cam(S[0], S[1], (1.10, .90), (4, -4), shake=lambda t: max([0.] + [.006 * math.exp(-(t - x) * 9) for x in HIT if t >= x]))
elif K == '12_leak': air(.50); drift('dotsgasin3', (0, -.16, -.12), .7, .05); UPD.append(lambda t: drive('AMT_gas', mix(.05, .42, ss(t, 0, 2.6)))); cam(S[0], S[1], (1.05, .82), (-4, 5), up=(.06, -.04))
elif K == '9_spark':
    c_ = np.array((.205, YB - .40, 1.085)); T1 = .62; kn_ = named('knob')[0]; hold(kn_); sp = lamps(lambda o: o.data.type == 'POINT' and o.data.color[2] > .95); rest = lamps(lambda o: not (o.data.type == 'POINT' and o.data.color[2] > .95))
    def f(t):
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('arcs')]; g = t - T1; an_ = -.7 * ss(t, T1 - .18, T1); kn_.matrix_world = Matrix.Translation(V3(c_)) @ Matrix.Rotation(an_, 4, 'X') @ Matrix.Translation(-V3(c_)) @ hold(kn_); q_ = RS(100 + int(t * 24) // 2); on = 0
        if g >= 0:
            on = float(q_.rand() > .22) * (1 if g > .1 else 1.6); mb = MB()
            for _ in range(int(q_.randint(3, 7) * (on > 0)) + 1):
                d_ = q_.normal(size=3); d_[0] = -abs(d_[0]); d_[1] = -abs(d_[1]) * .5; d_ /= np.linalg.norm(d_); P_ = c_ + [-.03, -.01, 0] + d_ * np.linspace(0, .12 * q_.uniform(.45, 1.) * min(1.2, .6 + g), 9)[:, None] + np.r_[np.zeros((1, 3)), q_.normal(size=(8, 3)) * .009]; [mb.cyl(P_[i], P_[i + 1], .00055, M['arc'], 6) for i in range(8)]
            mb.obj('arcs')
        sp(on * .6); rest(.42); drive('AMT_gas', .50); drive('AIR', t * .3)
    UPD.append(f); cam((-.10, -1.10, 1.13), (.135, -.4, 1.065), (1.0, .66), (0, 4), hand=.002, shake=lambda t: .004 * (t > T1))
elif K == '8_hand':
    iv = h.mw.inverted().to_3x3(); g0 = -(.032 + G) / 2 - .003
    def f(t):
        P = h.P; k = ss(t, .25, 1.25); w = math.sin((t - 1.4) * 9) * ss(t, 1.4, 1.6) * (1 - ss(t, 2.3, 2.6)); lk = ss(t, 2.1, 2.5); an.stand(P, lean=5 - 2 * (1 - k), breath=math.sin(t * 2)); an.rest_arm(P, 'L')
        an.hand(P, 'R', h.r((.235, g0 - .10 * (1 - k), H + .13 + .20 * (1 - k) + .006 * w)), pole=iv @ V3((.35, -.35, 1)), point=iv @ V3((-.35, .02, -1)).lerp(V3((-1, -.1, .2)), .8 * (1 - ss(t, .15, .8))), normal=iv @ V3((-1, 0, .1)), curl=1 + 9 * max(0, w), thumb=-6, shrug=14)
        an.head_look(P, pitch=-6 - 5 * lk + 5 * math.sin(math.pi * ss(t, 2.6, 3.2)), yaw=8 + 4 * lk, eyes=(0 - 4 * lk, 16 - 14 * lk)); h.done(); bl = blink(t, (1.35, 2.2)); h.face(mouth_corner_puller=.4 + .6 * lk, eyebrows_BOTH_up=.3 + .5 * lk, eye_BOTH_closure=bl)
    UPD.append(f); cam(S[0], S[1], (1.08, .94), (0, 4), hand=.002)
elif K == '8_gap': air(.55); drift('dotsember8', (0, -.02, .55), 1.3, .04); drift('dotsfrost9', (-.40, .10, .12), 1.2, .04); cam(S[0], S[1], (1.04, .86), (-3, 5))
elif K == '15_window':
    X0, X1 = -2.5, -.8; xm = (X0 + X1) / 2; hw = (X1 - X0) / 2 - .03; iv = h.mw.inverted().to_3x3()
    def f(t):
        k = ss(t, .75, 2.0); a_ = mix(.10, 1.0, k); lk = ss(t, 2.3, 2.9)
        for o, xh, s_, m in story.SASH: o.matrix_world = Matrix.Translation((xh, -.04, 0)) @ Matrix.Scale(s_, 4, (1, 0, 0)) @ Matrix.Rotation(-a_, 4, 'Z') @ m
        ex = hw * math.cos(a_); ey = -.04 - hw * math.sin(a_) + .02; P = h.P; an.stand(P, lean=5 + 13 * (1 - k), breath=math.sin(t * 2.4) * (1 + 2 * lk)); r = ss(t, .15, .7)
        for S_, x in (('R', X1 - .03 - ex - .05 + .10 * (1 - k)), ('L', X0 + .03 + ex + .05 - .10 * (1 - k))): sg = 1 if S_ == 'L' else -1; p_ = V3((x, ey - .02, 1.55)); an.hand(P, S_, h.r(V3((xm - sg * .24, -1.05, 1.15)).lerp(p_, r)), pole=(sg, .3, -.6), point=iv @ V3((sg * .15, .35, 1)), normal=iv @ V3((-sg, .4, 0)), curl=26, thumb=18)
        an.head_look(P, pitch=-4 - 6 * lk, yaw=-22 * lk - 4, eyes=(-5 * lk, 0)); h.done(); h.face(mouth_corner_puller=.8 * lk, eyebrows_BOTH_up=.3, eye_BOTH_closure=.9 * math.sin(math.pi * ss(t, 2.9, 4.0))); drive('AMT_cool', .34 * ss(t, 1.2, 2.2)); drive('AIR', t * .55)
    UPD.append(f); cam(S[0], S[1], (1.05, .86), (4, -4))
elif K == '10_bill':
    P = h.P; W0 = h.mw @ P.M('head'); A0m = h.mw @ P.M('upperarm01.L'); mwi = h.mw.inverted(); DP_ = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o.name.startswith('drop')]; cu = [o for o in named('cuff')]; [hold(o) for o in cu]; ph = RS(2).rand(len(DP_)); BPn = next(n for n in M_bp.node_tree.nodes if n.type == 'BSDF_PRINCIPLED') if (M_bp := next((m for m in bpy.data.materials if m.name == 'bp'), None)) else None; e0 = BPn.inputs['Emission Strength'].default_value if BPn else 0
    def f(t):
        w = math.sin(t * 2.6) * (1 - ss(t, 4.8, 5.4)); sk = 6 * math.sin(t * 5.2) * ss(t, 2.2, 2.6) * (1 - ss(t, 4.4, 4.9)); nod = 5 * ss(t, .2, .9) - 9 * ss(t, 5.0, 5.5); henry_act.worry(h, wipe=w, shake=sk, br=1.1 * math.sin(t * 5.5), nod=nod); M1 = h.mw @ P.M('head') @ W0.inverted(); A1 = h.mw @ P.M('upperarm01.L') @ A0m.inverted(); bl = blink(t, (.5, 1.9, 3.6, 5.1)); o_ = ss(t, 5.0, 5.4)
        h.face(eyebrows_BOTH_inner_up=1., eyebrows_BOTH_down=.25, eye_BOTH_opened_up=(.35 + .4 * o_) * (1 - bl), eye_BOTH_closure=bl, mouth_depression=.9, mouth_open=.14 + .10 * math.sin(t * 5.5) + .15 * o_, mouth_retraction=.4)
        for (o, m), p in zip(DP_, ph):
            u_ = (t * (.10 + .16 * p) + p) % 1; run = p > .55; o.matrix_world = M1 @ m @ Matrix.Translation((0, (-9.5 * (u_ - .3)) if run else 0, 0)) @ Matrix.Scale(math.sin(math.pi * u_) ** .5 * 1.1 if run else 1., 4)
        for o in cu: o.matrix_world = A1 @ hold(o)
        if BPn: BPn.inputs['Emission Strength'].default_value = e0 * (1.15 if (t * 2.3) % 1 < .5 else .45)
    UPD.append(f); air(.5); cam(S[0], S[1], (1.08, .84), (-3, 4))
