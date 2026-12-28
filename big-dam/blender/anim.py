# Motion for every shot. Run by scene.py inside its own namespace; UPD functions get the shot's time in seconds.
from mathutils import Matrix
D = DUR[K]; ez = lambda a_, b_, t: float(ss(a_, b_, t)); Tm = Matrix.Translation
CO, CTG = Vector(S['cam'][0]), Vector(S['cam'][1])
if K == '4_river_turns': CTG.x += 14
PUSH = {'1_stones': (.10, 0, 0), '2_washaway': (.12, 3, 0), '3a_portal': (.16, 0, -3), '3_tunnel': (.22, 0, 0), '4a_closing': (.10, 5, 0), '4_river_turns': (.08, -10, 0), '5_dry_bed': (.14, 16, -4), '6_rising': (.05, 12, 14), '7_pressure': (.05, 0, 0), '8a_gate': (.10, 0, 0), '8_lake': (.05, 18, 12), '9a_turbine': (.12, 2, 0), '9_city': (.08, 0, 10)}[K]
def cam(t):
    k = t / D; k = .6 * k + .4 * ez(0, 1, k); v = CTG - CO; rt = v.cross(Vector((0, 0, 1))).normalized(); look(CO + v * (PUSH[0] * k) + rt * (PUSH[1] * (k - .5)) + Vector((0, 0, PUSH[2] * k)), CTG)
UPD.append(cam)

# ---- water runs in every shot: sign and speed per shot (4 and 8a are mapped along the turn into the tunnel)
FL = {'1_stones': .50, '2_washaway': .5, '4a_closing': .45, '4_river_turns': -.62, '8a_gate': -.5, '5_dry_bed': .10, '6_rising': .10, '8_lake': .06, '9_city': .30}.get(K, .2)
UPD.append(lambda t: (drive('FLOW', FL * t), drive('BOIL', .25 * t), drive('RUSH', 3.6 * t)))

def newpts(o, P, Sc=None):
    me = o.data; me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    if Sc is not None: me.attributes['scl'].data.foreach_set('vector', np.repeat(np.asarray(Sc, np.float32)[:, None], 3, 1).ravel())
    me.update()
def emitter(n, start, vel, life, size, g=9.8, on=lambda t: 1., seed=0, floor=-1.):
    """a steady stream of drops: each one is reborn at its own phase, so any frame can be rendered alone"""
    q = RS(900 + seed); ph = q.rand(n); lf = q.uniform(*life, n); sz = size[0] + size[1] * q.rand(n)**4; o = instancer(f'em{seed}', drops, start, q.uniform(0, 6, (n, 3)), sz)
    def u(t): ag = ((t / lf + ph) % 1) * lf; P = start + vel * ag[:, None]; P[:, 2] -= .5 * g * ag**2; k = on(t); newpts(o, P, sz * (P[:, 2] > floor) * (q0 < k) * np.minimum(ag * 8, 1))
    q0 = q.rand(n); UPD.append(u)

# ---- props that were placed by the scene
def movers(t):
    for i, p in enumerate(PL):
        k = p['kind']; L = p['loc']; ph = i * 2.399
        if k == 'egret':
            d = Vector((math.cos(p['rz']), math.sin(p['rz']), 0)) * 9. * p['s'] * (t - D * .5) + Vector((0, 0, .5 * p['s'] * math.sin(t * 1.3 + ph))); fl = .45 + .85 * math.sin(t * 13 / max(p['s'], 1)**.35 + ph)
            for o, b in zip(p['obs'], p['base']): o.matrix_world = Tm(d) @ b @ Matrix.Diagonal((1, 1, fl, 1))
        elif k == 'exc_t':
            for o, b in zip(p['obs'], p['base']):
                if o.name.split('.')[0] == 'exc': o.matrix_world = Tm(L) @ Matrix.Rotation(.75 * math.sin(t * .95 + ph), 4, 'Z') @ Tm(-Vector(L)) @ b
        elif k == 'crane':
            for o, b in zip(p['obs'], p['base']): o.matrix_world = Tm(L) @ Matrix.Rotation(.10 * t * (1 if i % 2 else -1), 4, 'Z') @ Tm(-Vector(L)) @ b
        elif k == 'worker' and not p.get('ride'):
            for o, b in zip(p['obs'], p['base']): o.matrix_world = Tm(Vector(L) + Vector((0, 0, .03 * abs(math.sin(t * 5 + ph))))) @ Matrix.Rotation(.35 * math.sin(t * 1.4 + ph), 4, 'Z') @ Tm(-Vector(L)) @ b
        elif k == 'boat':
            v = -4.5 if K == '1_stones' else -1.5; d = Vector((0, v * t, .14 * math.sin(t * 2.1 + ph) + p.get('dz', 0)))
            for o, b in zip(p['obs'], p['base']): o.matrix_world = Tm(Vector(L) + d) @ Matrix.Rotation(.05 * math.sin(t * 1.7 + ph), 4, 'X') @ Tm(-Vector(L)) @ b
        elif k == 'truck' and p.get('v', 1):
            v = p.get('v', 5.) * t; x_, y_ = L[0] + math.cos(p['rz']) * v, L[1] + math.sin(p['rz']) * v; z_ = 0.
            if p.get('ground', K == '5_dry_bed' and L[1] > -120 or K == '6_rising' and L[1] > -120): z_ = float(HC(x_, y_) - HC(L[0], L[1]))
            for o, b in zip(p['obs'], p['base']): o.matrix_world = Tm((x_ - L[0], y_ - L[1], z_)) @ b
_g = {}
def HC(x_, y_):      # bilinear look-up on the terrain grid already built
    j = np.clip(np.searchsorted(xs, x_) - 1, 0, len(xs) - 2); i = np.clip(np.searchsorted(ys, y_) - 1, 0, len(ys) - 2); u = (x_ - xs[j]) / (xs[j + 1] - xs[j]); w = (y_ - ys[i]) / (ys[i + 1] - ys[i]); return (Z[i, j] * (1 - u) + Z[i, j + 1] * u) * (1 - w) + (Z[i + 1, j] * (1 - u) + Z[i + 1, j + 1] * u) * w
UPD.append(movers)
for p in PL:
    if p['kind'] == 'truck':
        if K == '5_dry_bed' and p['loc'][1] > -120: p['v'] = 2.6
        if K == '3_tunnel': p['v'] = -2.2
        if K == '4_river_turns' and abs(p['loc'][1] - 63.2) < .3: p['v'] = 0
        if K == '6_rising' and p['loc'][1] > -120: p['v'] = 2.4

# ---------------------------------------------------------------- 1: three stones vanish in a giant river
if K == '1_stones':
    gx_, gy_ = np.linspace(-36, 34, 169), np.linspace(-60, 34, 225); PX, PY = np.meshgrid(gx_, gy_); px, py = PX.ravel(), PY.ravel(); tzp = H(px, py); base = .35 * ss(-7, 0, rd(px, py)) + .5 * ss(.35, .75, fbm(px / 14, py / 45, 3, 7)); edge = ss(0, 5, np.minimum(np.minimum(px + 36, 34 - px), np.minimum(py + 60, 34 - py))); wd3 = np.stack([base, np.clip(-tzp / 9, 0, 1), np.full(len(px), .5)], 1)
    pond = raw_mesh('pond', np.stack([px, py, 0 * px], 1), grid_faces(len(gy_), len(gx_)), M['bwater'], True, {'fa': (np.stack([px * .16, py * .055, 0 * px], 1), 'FLOAT_VECTOR'), 'wd': (wd3, 'FLOAT_COLOR'), 'mud': (0 * px, 'FLOAT'), 'arr': (0 * px, 'FLOAT')})
    HIT = [(.75, 3.2, -4, 2.6), (1.75, -6.5, -14, 2.9), (2.75, -1.2, -24, 2.7)]; st_ = []; q = RS(4); par = []
    for i, (th_, x_, y_, r_) in enumerate(HIT):
        o = rocks.river_boulder(i); o.scale = (r_, r_ * .88, r_ * .84); st_.append(o); n = 7000; an = q.uniform(0, 6.283, n); up = q.rand(n)**1.5; sp_ = 1.6 + 4.2 * q.rand(n); lobes = .7 + .5 * np.sin(an * 5 + i) * np.sin(an * 3 + 2 * i); V0 = np.stack([np.cos(an) * sp_, np.sin(an) * sp_ - 1.5, (3 + 15 * up) * lobes], 1); P0_ = np.stack([x_ + np.cos(an) * r_ * .9, y_ + np.sin(an) * r_ * .9, 0 * an], 1); sz = .018 + .085 * q.rand(n)**4; de = q.uniform(0, .16, n); par.append((instancer(f'sp{i}', drops, P0_, q.uniform(0, 6, (n, 3)), 0 * sz), P0_, V0, sz, de))
    wk_ = []      # spray thrown up round each stone while the river rolls it along
    for i in range(3): n = 1500; an = q.uniform(0, 6.283, n); wk_.append((instancer(f'wk{i}', drops, np.zeros((n, 3)), q.uniform(0, 6, (n, 3)), np.zeros(n)), np.stack([np.cos(an) * 1.02, np.sin(an) * .95, 0 * an], 1), np.stack([np.cos(an) * 1.6 + q.normal(0, .5, n), np.sin(an) * 1.6 - 5.5, 1.5 + 5. * q.rand(n)**2], 1), q.rand(n), .015 + .07 * q.rand(n)**4))
    def swept(i, a_):      # where the current has carried stone i, a_ seconds after it hit the water
        th_, x_, y_, r_ = HIT[i]; run = 10.5 * (a_ - .55 * (1 - math.exp(-a_ / .55))); lift = ez(.25, .9, a_); z_ = -1.5 * r_ * ez(0, .16, a_) * (1 - lift) + lift * r_ * (-.40 + .34 * math.sin(3.4 * a_ + i * 1.7)); return x_ + (3.4, -1.0, -.4)[i] * ez(0, 34, run), y_ - run, z_
    def stones(t):
        z = 0 * px; fo = base.copy()
        for i, (th_, x_, y_, r_) in enumerate(HIT):
            a_ = t - th_; h_ = -.5 * 22 * (a_ * a_) * (1 if a_ > 0 else -1); vz = 17.
            st_[i].location = (x_, y_, -vz * a_ - 6 * a_ * abs(a_)) if a_ < 0 else swept(i, a_); st_[i].rotation_euler = (1.6 * t + i + 2.3 * max(a_, 0), .9 * t, i)
            ps, P0_, V0, sz, de = par[i]; ag = np.maximum(a_ - de, 0); P = P0_ + V0 * ag[:, None]; P[:, 2] -= 5.6 * ag**2 * 1.3; newpts(ps, P, sz * (ag > 0) * (P[:, 2] > -.1))
            if a_ > 0:
                cy_ = y_ - 10.8 * a_; r = np.hypot(px - x_, py - y_ + 2.5 * a_); c_ = r_ + 6.5 * a_; z += 1.0 * math.exp(-a_ / 1.1) * np.cos((r - c_) * 1.15) * np.exp(-((r - c_) / 3.6)**2) - 1.4 * math.exp(-(a_ / .22)**2) * np.exp(-(r / r_)**2)
                rf = np.hypot(px - x_, py - cy_); R_ = r_ + 3.2 * a_**.7; fo = np.maximum(fo, (math.exp(-a_ / 2.2) * 1.2) * np.clip(np.exp(-((rf - R_) / 1.3)**2) + .85 * (rf < R_) * math.exp(-a_ / .9), 0, 1))
        for i, (th_, x_, y_, r_) in enumerate(HIT):
            a_ = t - th_; o_, S0, V1, ph_, sz_ = wk_[i]; k_ = ez(.35, .9, a_)
            if a_ > 0:
                sx_, sy_, sz0 = swept(i, a_); dx_, dy_ = px - sx_, py - sy_; r = np.hypot(dx_, dy_ * 1.05); fo = np.maximum(fo, k_ * np.clip(1.15 * np.exp(-((r - r_ * 1.12) / .8)**2) + .95 * np.exp(-(dx_ / (r_ * .75 + .16 * np.maximum(-dy_, 0)))**2) * (dy_ < 0) * np.exp(np.minimum(dy_, 0) / 9.), 0, 1))
                z += k_ * (.75 * np.exp(-((dy_ - r_ * 1.2) / 1.3)**2 - (dx_ / (r_ * 1.1))**2) - .45 * np.exp(-((dy_ + r_ * 1.5) / 1.8)**2 - (dx_ / r_)**2)); ag = ((t / .7 + ph_) % 1) * .7; P = S0 * r_ + V1 * ag[:, None] + np.array([sx_, sy_, .1]); P[:, 2] -= 4.9 * ag**2; newpts(o_, P, sz_ * k_ * (P[:, 2] > -.05))
            else: newpts(o_, S0, 0 * sz_)
        wd3[:, 0] = np.clip(fo, 0, 1); me = pond.data; me.vertices.foreach_set('co', np.stack([px, py, z * edge], 1).astype(np.float32).ravel()); me.attributes['wd'].data.foreach_set('color', np.c_[wd3, np.ones(len(px))].astype(np.float32).ravel()); me.update()
    UPD.append(stones)

# ---------------------------------------------------------------- 2: concrete dissolves before it can set
if K == '2_washaway':
    def wash(t): drive('POUR', 13 * t); drive('REV', .25 + 1.15 * t); g_ = .55 + .45 * ez(0, .8, t) - .5 * ez(2., D, t); b_ = 1 + .03 * math.sin(t * 9); MOUND.scale = (4.6 * g_ * b_, 4.2 * g_, 2.9 * g_ / b_); MOUND.location = (0, 3 - .5 * ez(2, D, t), -.6 - .5 * ez(2, D, t))
    UPD.append(wash); n = 7000; an = RS(3).uniform(0, 6.283, n); q = RS(8); emitter(n, np.stack([4.8 * np.cos(an), 3 + 4.4 * np.sin(an), 0 * an + .1], 1), np.stack([np.cos(an) * 2.4, np.sin(an) * 2 - 2, 2 + 4.5 * q.rand(n)**2], 1), (.4, .95), (.015, .085), seed=2, floor=0)

# ---------------------------------------------------------------- 3a: the mouth of the tunnel
if K == '3a_portal':
    rz_ = math.atan2(-U[1], -U[0])
    for a_, c_ in ((-4, -5), (-27, -5), (-50, -5)): p = W3(a_, c_, TF + .9); kit.place(T_l, p, rz_); PL[-1]['v'] = 4.5
    for a_, c_ in ((-44, 7), (-20, 7)): kit.place(T_e, W3(a_, c_, TF + .9), rz_ + math.pi); PL[-1]['v'] = 4.5
    kit.place(E1, W3(-24, 17, TF + .9), 1.); kit.place(E2, W3(-46, -17, TF + .9), 2.4); q = RS(6)
    for i in range(18): kit.place(wk[i % 3], W3(q.uniform(-50, -4), q.choice([-1, 1]) * q.uniform(11, 22), TF + .9), q.uniform(0, 6))
    for s_ in (-1, 1): l = bpy.data.lights.new('l', 'POINT'); l.energy = 9000; l.color = (1, .68, .36); o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = W3(22, s_ * 9, 9)
if K == '3_tunnel':
    n = 700; q = RS(5); emitter(n, np.array([W3(a_, c_, 4 + 3 * z_) for a_, c_, z_ in zip(q.uniform(28, 95, n), q.uniform(-13, 13, n), q.rand(n))]), np.tile([.25, .1, .1], (n, 1)), (3, 6), (.006, .012), g=0, seed=3, floor=-20)

# ---------------------------------------------------------------- 4a: trucks close the river from both banks
if K == '4a_closing':
    gx_, gy_ = np.arange(-94, 100, 1.1), np.arange(26, 94, 1.0); PX, PY = np.meshgrid(gx_, gy_); px, py = PX.ravel(), PY.ravel(); q = RS(2); top = 16 - np.maximum(np.abs(py - UC) - 7, 0) / 1.65 + .9 * fbm(px / 5, py / 5, 3, 97) * ss(5, 10, np.abs(py - UC)); jag = 2.2 * fbm(px / 7, py / 7, 3, 31); gc = np.tile([.1, .09, .05], (len(px), 1))
    G = lambda t: 34 * (1 - ez(-.3, 2.75, t)) - 7 * ez(2.0, 2.9, t)
    def bank_z(x_, tp, j_, t): return np.minimum(tp, 16 - np.maximum(G(t) + 9 + j_ - np.abs(x_ - 4), 0) / 1.15)
    dyke = raw_mesh('dyke', np.stack([px, py, top], 1), grid_faces(len(gy_), len(gx_)), M['bterrain'], True, {'mask': (np.stack([0 * px, .35 + 0 * px, ss(12, 6, np.abs(py - UC)) * .9 + .1], 1), 'FLOAT_COLOR'), 'gcol': (gc, 'FLOAT_COLOR'), 'wet': (0 * px, 'FLOAT')})
    n = 15000; bx, by = q.uniform(-92, 98, n), q.uniform(29, 91, n); keep = np.abs(by - UC) > 8; bx, by = bx[keep], by[keep]; bt_ = 16 - np.maximum(np.abs(by - UC) - 7, 0) / 1.65; bj = 2.2 * fbm(bx / 7, by / 7, 3, 31); bs = .4 + 1.3 * q.rand(len(bx))**2.5; bi = [(i, np.arange(len(bx)) % 3 == i) for i in range(3)]; bo = [instancer(f'dk{i}', bank[i], np.stack([bx[m], by[m], bt_[m]], 1), q.uniform(0, 6, (m.sum(), 3)), bs[m]) for i, m in bi]
    fn = 900; fph, fy, fs_, fv = q.rand(fn), q.uniform(54, 66, fn), .3 + 1.0 * q.rand(fn)**2, q.uniform(1, 4, fn); fsd = q.choice([-1, 1], fn); falls_ = instancer('dump', bank[0], np.zeros((fn, 3)), q.uniform(0, 6, (fn, 3)), fs_)
    TK = []
    for s_ in (-1, 1):
        for j_, y_ in enumerate((55.5, 60, 64.5)): kit.place(T_t if j_ != 1 else T_l, (4 + s_ * 40, y_, 16.1), 0 if s_ > 0 else math.pi); PL[-1]['v'] = 0; TK.append((PL[-1], s_, 5.5 + 2.5 * (j_ % 2)))
        for j_ in range(3): kit.place(T_l, (4 + s_ * 70, 60 + 3 * (j_ % 2), 16.1), 0 if s_ < 0 else math.pi); PL[-1]['v'] = 0; TK.append((PL[-1], s_, 24 + 15 * j_))
    def close(t):
        dyke.data.vertices.foreach_set('co', np.stack([px, py, bank_z(px, top, jag, t)], 1).astype(np.float32).ravel()); dyke.data.update()
        for (i, m), o in zip(bi, bo): newpts(o, np.stack([bx[m], by[m], bank_z(bx[m], bt_[m], bj[m], t)], 1))
        ag = ((t / 1.25 + fph) % 1) * 1.25; ed_ = np.maximum(G(t) + 9, 0); X_ = 4 + fsd * (ed_ - fv * ag); newpts(falls_, np.stack([X_, fy, 17.5 - .5 * 14 * ag**2], 1), fs_ * (G(t) > -6))
        for p, s_, off in TK:
            d = Vector((4 + s_ * (max(G(t) + 9, 0) + off + 4) - p['loc'][0], 0, 0))
            for o, b in zip(p['obs'], p['base']): o.matrix_world = Tm(d) @ b
        RIV['riverU'].location.z = 2.6 * ez(.5, D, t); RIV['riverD'].location.z = -1.6 * ez(.5, D, t); drive('FOAMK', 1 - .75 * ez(2.3, 3.1, t))
    UPD.append(close); n = 6000; q = RS(12); sd = q.choice([-1, 1], n); emitter(n, np.stack([4 + q.uniform(-18, 18, n), q.uniform(44, 62, n), 0 * sd + 1], 1), np.stack([q.normal(0, 1.5, n), -5 - 4 * q.rand(n), 2 + 6 * q.rand(n)**2], 1), (.5, 1.2), (.03, .2), seed=4, on=lambda t: 1 - ez(1.6, 2.6, t), floor=.5)

# ---------------------------------------------------------------- 4: the whole river turns into the mountain
if K in ('4_river_turns', '8a_gate'):
    n = 14000; q = RS(7); ex = q.rand(n)**.6; a_ = -4 - 46 * (1 - ex); c_ = q.uniform(-21, 21, n) * (1 - .35 * ex); lf = np.array([W3(aa, cc, 1.6) for aa, cc in zip(a_, c_)])
    shut = (lambda t: 1 - ez(.6, 1.5, t)) if K == '8a_gate' else (lambda t: ez(.7, 2.1, t)); emitter(n, lf, np.stack([U[0] * 9 + q.normal(0, 1, n), U[1] * 9 + q.normal(0, 1, n), 1.5 + 5 * q.rand(n)**2 * ex], 1), (.35, .9), (.035, .17), seed=7, on=shut, floor=0)
if K == '4_river_turns': UPD.append(lambda t: drive('REV', .15 + 1.25 * t))
if K == '8a_gate':
    mb = MB(); Hh = 34.; b_ = TF - 1; rot = math.atan2(N[1], N[0]); c0 = W3(-2.6, 0, b_ + Hh / 2); mb.box(c0, (2 * TR + 5, 1.6, Hh), M['gate_red'], rz=rot)
    for z_ in np.arange(2, Hh, 4.): mb.box(W3(-3.7, 0, b_ + z_), (2 * TR + 4, .9, .7), M['gate_red'], rz=rot)
    for k_ in (-12, -4, 4, 12): mb.box(W3(-3.6, k_, b_ + Hh / 2), (.7, .8, Hh), M['gate_red'], rz=rot)
    g1 = mb.obj('tgate', .05); mb = MB()
    for s_ in (-1, 1): mb.box(W3(-3.0, s_ * (TR + 3.6), 30), (2, 3, 76), M['bigcon'], rz=rot); mb.cyl(W3(-3, s_ * 10, 66), W3(-3, s_ * 10, 26), .22, M['steel_dark'], 6)
    mb.box(W3(-3.0, 0, 68), (2 * TR + 11, 4, 3), M['crane_y'], rz=rot); mb.obj('gframe')
    def shutg(t):
        z_ = 30 * (1 - ez(.1, 1.35, t)) + .35 * math.sin((t - 1.35) * 38) * math.exp(-(t - 1.35) * 9) * (t > 1.35)
        g1.location.z = z_
        drive('FOAMK', 1 - .85 * ez(.9, 1.9, t))
    UPD.append(shutg)

# ---------------------------------------------------------------- 5: pumps empty the last pools
if K == '5_dry_bed':
    n = 3600; q = RS(9); hx = np.repeat([-52, -49, -46, 40, 43, 46], n // 6).astype(float); emitter(n, np.stack([hx + .5 * math.sin(-163 / 9) + q.normal(0, .3, n), -164 + q.normal(0, .3, n), np.maximum(H(hx, 0 * hx - 164), -7) + .9 + q.normal(0, .3, n)], 1), np.stack([q.normal(0, .5, n), -9 + q.normal(0, .7, n), 2 + q.normal(0, .5, n)], 1), (.6, 1.1), (.10, .22), seed=5, floor=-1)

# ---------------------------------------------------------------- 6: block on block
if K == '6_rising':
    BL = []; q = RS(5)
    for i, h1 in enumerate(HS):
        x0 = -E + 15 * i if i < 12 else -SP + 18 * (i - 12) if i < 17 else SP + 15 * (i - 17); w_ = 18 if 12 <= i < 17 else 15; o = slab(x0 + .1, x0 + w_ - .1, wallP(30.)); fr = MB(); fr.box((x0 + w_ / 2, -.1, .8), (w_ - .4, .2, 2.4), M['wood'])
        for k in range(28): fr.cyl((x0 + 1 + (k % 14) * 1.0, 2 + (k // 14) * 5, -.2), (x0 + 1 + (k % 14) * 1.0, 2 + (k // 14) * 5, 2.), .05, M['steel_dark'], 4)
        bk = MB(); bk.box((x0 + w_ / 2, 10.1, .8), (w_ - .4, .2, 2.4), M['wood']); ws = []
        for k in range(3): kit.place(wk[(i + k) % 3], (x0 + 3 + 4 * k + q.rand(), 0, 0), q.uniform(0, 6), s=1.08); PL[-1]['ride'] = 1; ws.append((PL[-1], q.uniform(.3, .8)))
        BL.append((o, x0 + .1, x0 + w_ - .1, fr.obj('forms'), bk.obj('forms'), ws, 46. if i == 8 else h1 * .42, min(h1 + 26., 90), q.uniform(0, 1)))
    kit.logo((-97.5, YD(38) - .8, 38), 14.5, (1, 0, 0), (0, .615, .788))
    def rise(t):
        for o, x0, x1, f1_, f2_, ws, h0, h1, ph in BL:
            u = (h0 + (h1 - h0) * ez(-.4, D + .3, t)) / 3 + ph; h = 3 * (math.floor(u) + ez(.35, 1, u % 1)); P = [(10, -14), (YD(-14), -14), (YD(h), h), (10, h)]; o.data.vertices.foreach_set('co', np.array([(x, y_, z_) for x in (x0, x1) for y_, z_ in P], np.float32).ravel()); o.data.update(); f1_.location = (0, YD(h), h); f2_.location = (0, 0, h)
            for p, k in ws:
                for ob, b in zip(p['obs'], p['base']): ob.matrix_world = Tm((0, lerp(YD(h), 10, k), h)) @ b
    UPD.append(rise)

# ---------------------------------------------------------------- 7: pressure grows with depth
if K == '7_pressure':
    n7 = len(bpy.data.objects['secw'].data.vertices)
    def press(t):
        for i, o in enumerate(ACT): g_ = ez(.25 + .32 * i, .8 + .32 * i, t); k = max(g_ * (1 + .05 * math.sin(t * 6 - i)), .001); o.matrix_world = Tm((0, 11, 0)) @ Matrix.Diagonal((1, k, 1, 1)) @ Tm((0, -11, 0)); o.hide_render = g_ < .02
        me = bpy.data.objects['secw'].data; me.attributes['tm'].data.foreach_set('value', np.full(n7, t, np.float32)); me.update()
    UPD.append(press)

# ---------------------------------------------------------------- 8: the valley becomes a lake
if K == '8_lake':
    def fill_(t):
        z_ = -68 * (1 - ez(-.6, D - .5, t)); RIV['riverU'].location.z = z_
        for p in PL:
            if p['kind'] == 'boat': p['dz'] = z_
    UPD.insert(0, fill_)

# ---------------------------------------------------------------- 9a: the turbine
if K == '9a_turbine':
    for o in bpy.data.objects:
        if o.name.startswith('hero'): o.location.z = -900
    B = Vector((0, 0, -502)); mb = MB(); mb.box((0, 0, -508.6), (70, 70, 1), M['bigcon']); mb.box((0, 22, -490), (70, 1, 40), M['bigcon']); mb.box((-26, 0, -490), (1, 70, 40), M['bigcon']); mb.box((0, 0, -472), (70, 70, 1), M['bigcon'])
    mb.torus((0, 0, -502.6), (0, 0, 1), 8.6, 2.1, M['paint_blue'], 64, 20); mb.torus((0, 0, -500.4), (0, 0, 1), 7.3, .35, M['crane_y'], 64, 10)
    for k in range(24): a_ = k * math.tau / 24; mb.cyl((7.3 * math.cos(a_), 7.3 * math.sin(a_), -500.2), (7.3 * math.cos(a_), 7.3 * math.sin(a_), -499.7), .22, M['steel_dark'], 6)
    mb.lathe((0, 0, -484), (0, 0, -476), [(0, 4.2), (.6, 6.2), (6.6, 6.2), (7.4, 5), (8, .1)], M['crane_y'], 48); mb.obj('hall'); rn_ = MB(); rn_.cyl((0, 0, -503), (0, 0, -483), .75, M['bright'], 24); rn_.lathe((0, 0, -505), (0, 0, -500.2), [(0, .3), (1.6, 1.4), (3.6, 2.6), (4.8, 2.7)], M['steel'], 40)
    for k in range(4): a_ = k * math.tau / 4; rn_.box((.8 * math.cos(a_), .8 * math.sin(a_), -495), (.5, .5, 1.2), M['paint_red'], rz=a_)
    for k in range(15):
        V = []; 
        for u in np.linspace(0, 1, 9):
            for w_ in (0, 1): a_ = k * math.tau / 15 + .85 * u + .28 * w_; r_ = lerp(2.2, 6.1, u); V.append((r_ * math.cos(a_), r_ * math.sin(a_), -500.6 - 2.4 * w_ + .5 * u))
        rn_.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], M['bright'], True)
    runner = rn_.obj('runner', 0); th = np.linspace(0, math.tau, 120); rr = np.linspace(2.4, 6.9, 24); TH, RR = np.meshgrid(th, rr, indexing='ij'); raw_mesh('swirl', np.stack([RR * np.cos(TH), RR * np.sin(TH), -503.3 + .26 * RR + .12 * np.sin(TH * 9 + RR * 3)], -1).reshape(-1, 3), grid_faces(120, 24), M['rush'], True, {'st': (np.stack([RR / 3, -TH * 5.0, np.full(TH.shape, .35)], -1).reshape(-1, 3), 'FLOAT_VECTOR')})
    kit.logo((-19.5, 21.4, -499), 8, (1, 0, 0))
    for p, e_, c_, sz_ in (((10, -14, -476), 9000, (1, .85, .65), 7), ((-16, -8, -480), 5000, (.55, .75, 1), 6), ((4, -4, -492), 2500, (.5, .85, 1), 3)): l = bpy.data.lights.new('a', 'AREA'); l.energy = e_; l.color = c_; l.size = sz_; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (B - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    q = RS(3); n = 2600; an = q.uniform(0, 6.283, n); emitter(n, np.stack([6.6 * np.cos(an), 6.6 * np.sin(an), 0 * an - 500.3], 1), np.stack([-np.sin(an) * 5 - np.cos(an) * 2, np.cos(an) * 5 - np.sin(an) * 2, .5 + 4 * q.rand(n)**2], 1), (.3, .8), (.012, .05), seed=9, floor=-502)
    UPD.append(lambda t: setattr(runner, 'rotation_euler', (0, 0, 7.5 * t)))

# ---------------------------------------------------------------- 9: five doors open together, then the city lights up
if K == '9_city':
    SB = []
    for o in SHEETS: V = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); SB.append(V.reshape(-1, 30, 3))
    spots = [o.data for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SPOT']; e0 = spots[0].energy; T1 = .55
    def city(t):
        for g_ in GATES: g_.location.z = 9.5 * ez(.25, 1.5, t)
        a_ = max(t - T1, 0); fr = 14 * a_ + 26 * a_ * a_
        for o, V in zip(SHEETS, SB):
            k = min(int(fr / .8), len(V) - 1); o.hide_render = k < 2; W_ = V.copy(); W_[k:] = V[k]; o.data.vertices.foreach_set('co', W_.ravel()); o.data.update()
        drive('FOAMK', .05 + .95 * ez(T1 + 1.7, T1 + 3., t)); drive('LIT', 130 + 1250 * ez(1.9, 4.3, t)**1.2)
        for l in spots: l.energy = e0 * (.10 + .90 * ez(1.2, 2.4, t))
    UPD.append(city); n = 13000; q = RS(6); emitter(n, np.stack([q.uniform(-45, 45, n), q.normal(-128, 8, n), 0 * q.rand(n)], 1), np.stack([q.normal(0, 2, n), -5 + q.normal(0, 4, n), 5 + 15 * q.rand(n)**1.5], 1), (1.2, 2.6), (.08, .36), seed=6, on=lambda t: ez(T1 + 1.6, T1 + 2.6, t), floor=0)
