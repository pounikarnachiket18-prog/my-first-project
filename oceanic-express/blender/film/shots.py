"""Every scene of the film, on the reference timeline (30 fps frame numbers).  python3 shots.py NAME --pct 38 --spp 8 --step 2 --out DIR"""
from sets import *
import argparse
R = np.random.default_rng

def splash_scene(name, f0, f1, cam, pushes, lens=25, waves=1.05):
    """Barge at dusk; pushes = [(car index, push start time)]."""
    reset(); s = Shot(name, f0, f1); g, look = air((.42, .27, .22), 30, 260, .40); s.meta['grade'] = g; s.look = look; sky(-60, .55); light('SUN', 2.6, (1, .66, .42), (-14, -10, 5.5), (0, 0, 0), angle=.05); o, oc, N = ocean(wave=waves); barge()
    A = [stash(tram.build(f"car{k}", number=n, age=.35, **STRIP)[0]) for k, n in enumerate(("1907", "1912", "2041"))]; X = np.arange(-27, 28, 3.45); cars = [inst(A[i % 3], (x, 0, 2.3-.60), (0, 0, -math.pi/2)) for i, x in enumerate(X)]; P = dict(pushes); hit = {i: a+2.2+.42 for i, a in P.items()}
    def tick(t):
        oc.time = t*1.15+4; heave = .06*math.sin(t*1.1); live = [i for i in P if t > hit[i]-.1]
        for i, a in P.items(): y, z, th = tip(t-a); cars[i].location = (X[i], y, z+heave); cars[i].rotation_euler = (0, th, -math.pi/2)
        k = max(live, key=lambda i: hit[i]) if live else None
        if k is not None: N['FOAMC'].inputs[0].default_value = X[k]; N['FOAMC'].inputs[1].default_value = -14.5; N['FOAMR'].outputs[0].default_value = .5+9*(1-math.exp(-1.1*max(t-hit[k], 0)))
    s.ticks.append(tick)
    def sp(rgb, z, cam, t):
        for i, h in hit.items():
            for j, (dt, y, up, n) in enumerate(((0, -14.2, 9.5, 60000), (.42, -13., 13.5, 80000))):
                if 0 < t-h-dt < 3.2: P_, r, a = fx.spray(t-h-dt, (X[i], y, .1), n, i*7+j, up, 5.4, (0, -1.6), life=3.1); q = R(i*9+j).random(len(P_)); sh = np.clip(.30+.055*P_[:, 2]+.42*q, .2, 1)[:, None]; rgb = fx.splat(rgb, z, cam, P_, r, sh*np.array([.86, .78, .80]), a)
        return rgb
    s.fx.append(sp); s.camera(*cam, lens); return s, X
def s00a():
    """Opening: a New York avenue in the trolley years, trams both ways, the elevated railway crossing overhead."""
    import newyork; reset(); s = Shot("s00a", 0, 51); g, s.look = air((.62, .56, .46), 30, 330, .62, 1.15); s.meta['grade'] = g; s.ticks.append(newyork.avenue())
    s.camera([(0, (3.6, -15.5, 7.4)), (1.73, (3.0, -11.5, 4.6))], [(0, (-1.0, 22, 4.6)), (1.73, (-.8, 22, 6.2))], 25); return s
def s00b():
    """Trams crossing the Brooklyn Bridge."""
    import newyork; reset(); s = Shot("s00b", 52, 95); g, s.look = air((.60, .58, .52), 60, 900, .62, 1.0); s.meta['grade'] = g; s.ticks.append(newyork.bridge())
    s.camera([(1.73, (-10.5, -9, 5.6)), (3.2, (-9.6, -5, 4.0))], [(1.73, (-1.5, 60, 15)), (3.2, (-1.2, 60, 18))], 23); return s
def s01a(): return splash_scene("s01a", 96, 151, ([(3.2, (7.5, -25, 1.9)), (5.0, (5.6, -20.5, 2.4))], [(3.2, (-1.2, -9, 3.4)), (5.0, (-.7, -12, 3.6))]), [(8, .85), (5, -.4), (9, 1.85)], 24)[0]
def s05(): return splash_scene("s05", 881, 1036, ([(29.4, (-27, -40, 31)), (30.7, (-17, -33, 14)), (31.9, (-9.5, -24, 3.0)), (34.5, (-7.0, -22.5, 2.5))], [(29.4, (0, 0, 0)), (30.7, (1, -3, 1.5)), (31.9, (.6, -9, 3.2)), (34.5, (.2, -12, 3.6))]), [(8, 29.75), (10, 30.6), (7, 31.6)], 25)[0]

def s01b():
    """Cars drift down and settle one on another: a housing block, lit from within once the fish arrive."""
    reset(); s = Shot("s01b", 148, 351); s.sea = Sea(2.0, 26, 17, 1.1); H = 3.42; pads = [(0, 0, 4.6, 1.3, 0, -.02)]; land = [5.25, 6.3, 7.3, 8.2, 9.05]; seafloor(pads, 200, 0, 14, cam=(0, -17), size=80)
    col = stash(tram.build("house", 'classic', "214", age=.35, **STRIP)[0]); m, t, out = new_mat("Homely"); P = t.n('ShaderNodeTexCoord').outputs['Object']; em = t.n('ShaderNodeSeparateColor', {0: t.n('ShaderNodeObjectInfo').outputs['Color']}).outputs[0]
    t.set(out.inputs[0], t.n('ShaderNodeEmission', {0: t.mix(t.noise(P, .9, 3), (1, .30, .045), (1, .50, .14)), 1: t.math('MULTIPLY', em, t.ramp(t.n('ShaderNodeSeparateXYZ', {0: P}).outputs[2], .8, 2.9, 1.0, 2.1))})); q = MB(); q.box((0, .35, 1.85), (6.9, .02, 1.95), m); g0 = q.obj("glow"); gm = g0.data; bpy.data.objects.remove(g0)
    r = R(4); cars = []
    for i, T in enumerate(land):
        e = inst(col, (0, 0, 60)); g = link(bpy.data.objects.new("glow", gm)); g.parent = e; g.hide_render = True; cars.append((e, g, T, (.18*r.normal(), .10*r.normal(), -.52+i*H), .05*r.normal(), r.choice([-1, 1])*r.uniform(.55, .95), r.uniform(-.5, .5), r.uniform(-4, 4)))
    def fall(t, T, end, yaw, tilt, roll, dx, v=3.3):
        k = max(T-t, 0); z = end[2]+v*k+1.2*(1-math.exp(-k)); w = 1-math.exp(-(k*.95)**2); b = .05*math.exp(-3*(t-T))*abs(math.sin(9*(t-T))) if t > T else 0
        return (end[0]+dx*w*(k/(k+1.2))*1.6, end[1]+1.1*w*math.sin(k*.8), z+b), (roll*w*math.sin(k*.9+1), tilt*w*math.cos(k*.55), yaw+w*.55*math.sin(k*.5))
    def dive(t): u = t-1.25; e = max(u-1.5, 0); return np.array([.9-.35*u+2.3*e*e, -9.2+.9*u, 13.2-2.3*u])       # passes the lens, then sails out of frame above the sand
    near = inst(stash(tram.build("near", number="1907", age=.3, **STRIP)[0]), (0, 0, 60)); far = [(inst(col, (0, 0, 60)), (x, y, -.5), T, r.uniform(-1, 1), r.uniform(-.8, .8)) for x, y, T in ((-11, 15, 3.4), (10, 19, 4.3), (-4, 27, 2.2), (15, 31, 5.0), (-17, 34, 3.0), (5, 38, 6.4), (-9.5, 6.5, 8.6), (11.5, 9, 10.2), (20, 22, 7.7))]
    def tick(t):
        for e, g, T, end, yaw, tilt, roll, dx in cars:
            e.location, e.rotation_euler = fall(t, T, end, yaw, tilt, roll, dx); k = ss(9.6, 10.15, t-.13*land.index(T)); g.hide_render = k <= 0; g.color = (k*(.94+.06*math.sin(t*3+T)), 0, 0, 1)
        for e, end, T, yaw, tilt in far: e.location, e.rotation_euler = fall(t, T, end, yaw, tilt, .4, 2)
        u = t-1.25; near.location = dive(t); near.rotation_euler = (-.25+.10*u, 1.02-.05*u, -.35+.12*u)   # first car dives past the lens
    s.ticks.append(tick); r = R(9)
    for i in range(46):                                     # sea bass and scup move in, one window each
        lv = r.integers(5); x = r.uniform(-2.9, 2.9); y = r.uniform(-.75, .05) if i < 34 else r.uniform(-2.6, -1.7); end = np.array([x, y, -.52+lv*H+r.uniform(1.55, 2.35)]); a = r.uniform(8.9, 10.7); st = end+np.array([r.choice([-1, 1])*r.uniform(6, 9), -r.uniform(2, 5), r.uniform(-1, 2)]); d = r.choice([-1, 1]); f = r.random(3)*6.28
        def path(t, end=end, st=st, a=a, d=d, f=f):
            k = ss(a-1.6, a+.5, t); mid = np.array([end[0]*.6, -2.6, end[2]]); p = (1-k)**2*st+2*k*(1-k)*mid+k*k*end; return p+np.array([d*.28*math.sin(.8*t+f[0]), .05*math.sin(t+f[1]), .06*math.sin(1.3*t+f[2])])
        s.fish.append(Fish('seabass' if i % 3 else 'cunner', path, r.uniform(.85, 1.25)*(1 if i % 3 else 1.5), i))
    def f(rgb, z, cam, t):
        fog = s.sea.fog
        for i, (e, g, T, end, *_ ) in enumerate(cars): P_, rr, a = fx.silt(t-T+.1, (end[0], end[1], end[2]+.5), 4.4, 0, 2600 if i == 0 else 700, i, h=1.5 if i == 0 else .5); rgb = fx.splat(rgb, z, cam, P_, rr, (.36, .33, .23), a*(1 if i == 0 else .5), fog)
        for i, (e, end, T, *_ ) in enumerate(far): P_, rr, a = fx.silt(t-T+.1, (end[0], end[1], .1), 4.4, 0, 900, 20+i); rgb = fx.splat(rgb, z, cam, P_, rr*1.4, (.36, .33, .23), a, fog)
        src = dive; P_, rr = fx.bubbles(t, src, 1500, 1, .2, 3.6, 1.9); rgb = fx.splat(rgb, z, cam, P_, rr, (.75, .95, .92), .30, fog); rgb = fx.rings(rgb, z, cam, P_[:520], rr[:520], 1.5)
        for i, c in enumerate(cars): P_, rr = fx.bubbles(t, lambda q, c=c: np.array(fall(q, *c[2:8])[0])+[0, 0, 2], 420, 30+i, max(1.2, c[2]-4), c[2]+1.0, 2.2); rgb = fx.splat(rgb, z, cam, P_, rr, (.75, .95, .92), .35, fog)
        b = max(0, 1-(t-4.93)/.4); rgb = rgb*(1-.75*b)+b*.75*np.array([.55, .85, .85]); return rgb
    s.fx.append(f); s.camera([(1.27, (0, -18, 9.6)), (3.4, (0, -17.5, 7.0)), (5.2, (-1.6, -17, 6.0)), (8.5, (-1.0, -17.5, 8.0)), (11.7, (1.2, -16.0, 8.4))], [(1.27, (0, 0, 13.2)), (3.4, (0, 0, 8.6)), (5.2, (0, 0, 6.2)), (8.5, (0, 0, 8.7)), (11.7, (0, 0, 8.8))], 26); return s

def s02():
    """Open sand to the horizon. One fish, then a shark."""
    reset(); s = Shot("s02", 351, 539); s.sea = Sea(1.7, 14, 16); seafloor((), 60, 0, 0, cam=(0, -7), size=90)
    p = lambda t: np.array([-1.3+.30*(t-11.7)+.25*math.sin(.8*t)+(3.2*ss(16.0, 17.6, t)), -2.6+.4*math.sin(.5*t), 1.15+.12*math.sin(.9*t)-.45*ss(16.2, 17.2, t)]); s.fish.append(Fish('seabass', p, 1.35, 1))
    s.fish.append(Fish('shark', cruise((-8.5, 5.0, 2.3), (6.2, .6, 1.9), 13.9, 18.2, .1, 2), 1.5, 2)); s.camera([(11.7, (0, -7.2, 1.1)), (15, (.35, -6.6, 1.0)), (18, (.7, -6.9, 1.15))], [(11.7, (-.6, 0, 1.75)), (15, (0, 0, 1.7)), (18, (.7, 0, 1.75))], 26, 5.6, 4.4); return s

def s03():
    reset(); s = Shot("s03", 540, 688); g, s.look = air(); s.meta['grade'] = g; L, spot = yard()
    def tick(t):
        for k, v, d in L: k.default_value = v*(1-ss(21.75+d, 21.95+d, t)) if t > 21.7 else v
        spot.data.energy = 90*(1-ss(21.75, 21.95, t))
    s.ticks.append(tick); s.camera([(18, (-3.2, -8.4, 1.1)), (19.3, (-2.6, -8.6, 1.7)), (21.2, (0, -13.5, 13.5)), (23, (.6, -14.5, 15.5))], [(18, (-.3, 0, 2.35)), (19.3, (-.1, 1, 2.6)), (21.2, (0, 24, 1.5)), (23, (0, 27, 2.0))], 27); return s

def s04():
    """Workshop: seats, doors, glass and running gear come out, then the shell is washed down."""
    reset(); s = Shot("s04", 689, 880); g, s.look = air((.26, .22, .18), 4, 40, .30, 1.25); s.meta['grade'] = g; r = R(5)
    m, t, out = new_mat("ShopFloor"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; wet = t.ramp(t.noise(P, .45, 6, .6), .42, .6); v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.3,)*3}); b = PH+"/gravel_floor_02/"
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(t.noise(P, 1.2, 8, .7), (.055, .050, .044), (.16, .145, .125)), 'Roughness': t.math('ADD', .12, t.math('MULTIPLY', t.math('SUBTRACT', 1., wet), .6)), 'Normal': t.n('ShaderNodeBump', {'Height': t.noise(P, 9, 8, .7), 'Strength': .25, 'Distance': .02})}))
    bm, t, out = new_mat("ShopBrick"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; s3 = t.n('ShaderNodeSeparateXYZ', {0: P}); uv = t.n('ShaderNodeCombineXYZ', {0: t.math('ADD', s3.outputs[0], s3.outputs[1]), 1: s3.outputs[2]}); bk = t.n('ShaderNodeTexBrick', {'Vector': uv, 'Color1': (.17, .085, .055, 1), 'Color2': (.10, .055, .040, 1), 'Mortar': (.12, .11, .10, 1), 'Scale': 3.4, 'Mortar Size': .014})
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(t.ramp(t.noise(P, .5, 7, .7), .4, .7), bk.outputs[0], (.05, .040, .035)), 'Roughness': .9, 'Normal': t.n('ShaderNodeBump', {'Height': bk.outputs[1], 'Strength': .5, 'Distance': -.01})}))
    pn, t, out = new_mat("SunlitPanes"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; t.set(out.inputs[0], t.n('ShaderNodeEmission', {0: (1, .68, .38), 1: t.ramp(t.noise(P, 1.3, 5), .3, .7, 1.2, 2.6)})); ir = tram.aged("ShopIron", (.03, .035, .035), .55, .5); yl = tram.aged("StandYellow", (.55, .33, .02), .5); q = MB(); q.box((0, 0, -.1), (60, 40, .2), m); X0 = 15; YB = 8.5
    wx = np.arange(-13.5, 14, 3.4); edges = [-X0]+[e for x in wx for e in (x-1.05, x+1.05)]+[X0]
    for a, b_ in zip(edges[::2], edges[1::2]): q.box(((a+b_)/2, YB, 5.5), (b_-a, .5, 11), bm)
    for x in wx:
        q.box((x, YB, 1.1), (2.1, .5, 2.2), bm); q.box((x, YB, 9.6), (2.1, .5, 2.8), bm); q.box((x, YB+.3, 5.2), (2.1, .02, 6), pn)
        for k in range(1, 4): q.box((x-1.05+k*.525, YB+.15, 5.2), (.045, .07, 6), ir)
        for k in range(1, 8): q.box((x, YB+.15, 2.2+k*.75), (2.1, .07, .045), ir)
    q.box((X0, 0, 5.5), (.4, 20, 11), bm); q.box((-X0, 0, 5.5), (.4, 20, 11), bm); q.box((0, 0, 11.2), (32, 22, .3), ir)
    for x in np.arange(-13, 14, 5.2): q.tube([(x, YB-.4, 0), (x, YB-.4, 9)], .16, ir, 12); q.box((x, 0, 9.4), (.16, 18, .5), ir); [q.tube([(x, y, 9.5), (x, y+1.5, 10.9), (x, y+3, 9.5)], .05, ir, 6) for y in np.arange(-9, 8, 3)]
    for sd in (-1, 1): q.box((0, sd*.7175, .012), (30, .066, .026), ir)
    for x, y, z in ((-7.6, 6.6, .9), (6.9, 6.9, .7), (8.4, 6.2, .5)): q.box((x, y, z), (1.3, .9, z*2), simple(f"crate{x}", (.16, .09, .04), .8)); q.lathe([(0, 0), (.3, 0), (.3, .85), (.28, .88), (0, .88)], (x+1.2, y+.2, 0), 'z', simple(f"drum{x}", (.02, .10, .11), .45, .3), 24)
    q.obj("Workshop"); sky(0, .05, dusk=False); light('SUN', 11, (1, .74, .50), (-5, 16, 11.5), (0, 0, 0), angle=.02); light('AREA', 1500, (1, .86, .70), (-4, -9, 8.5), (0, 0, 1.5), size=6); light('AREA', 900, (.55, .75, 1), (8, -6, 7), (0, 0, 1), size=5)
    bm_, t, out = new_mat("SunShaft"); uv = t.n('ShaderNodeTexCoord').outputs['Generated']; q3 = t.n('ShaderNodeSeparateXYZ', {0: uv}); em = t.n('ShaderNodeEmission', {0: (1, .72, .44), 1: t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(q3.outputs[2], .0, .9), t.math('SINE', t.math('MULTIPLY', q3.outputs[0], 3.14159))), .16)}); t.set(out.inputs[0], t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfTransparent'), 1: em}))
    for x in wx:
        for dx in (-.55, 0, .55): c_ = MB(); c_.add([(x+dx-.3, 8.1, 7.6), (x+dx+.3, 8.1, 7.6), (x+dx+3.6, -3.2, .05), (x+dx+2.6, -3.2, .05)], [(0, 1, 2, 3)], bm_); co = c_.obj("shaft"); co.visible_shadow = co.visible_diffuse = co.visible_glossy = False
    for x in (-3.2, 1.2): light('SPOT', 700, (1, .78, .50), (x, -1.0, 8.8), (x, -.4, 0), spot_size=1.0, spot_blend=.6, shadow_soft_size=.25)
    col, root, M, B = tram.build("strip", 'classic', "1907", age=.30, lit=0, split=True, polefit=False); parts = M['parts']; sts = MB()
    for x in (-2.6, 2.6):
        for y in (-.85, .85): sts.box((x, y, .30), (.14, .14, .60), yl); [sts.tube([(x, y, .45), (x+a, y+b_, .02)], .03, yl, 8) for a in (-.26, .26) for b_ in (-.26, .26)]
    st = sts.obj("Stands"); seats = [p for p in parts if p[0] == 'seat']; near = lambda k: [p for p in parts if p[0] == k]; T = {'seat': 23.95, 'door': 24.85, 'glass': 25.70}; anim = []
    for kind in ('seat', 'door', 'glass'):
        L = near(kind); L.sort(key=lambda p: (p[2].location[1] > 0, p[2].location[0]))
        for i, (k, c, o) in enumerate(L):
            p0 = np.array(o.location); side = -1 if p0[1] <= .1 or kind == 'seat' else 1; j = i/max(1, len(L)-1); a = T[kind]+.50*j; e = np.array([p0[0]*1.15+r.uniform(-1.4, .6), side*r.uniform(2.6, 5.6), {'seat': .02, 'door': .06, 'glass': .03}[kind]]); rot = r.normal(0, 1, 3)
            z0 = -.86 if kind == 'seat' else 0; anim.append((o, p0, e+[0, 0, z0+(.1 if kind == 'seat' else 0)], a, rot, kind, side))
    und = next(o for o in col.objects if o.name.startswith("undercarriage"))
    def tick(t):
        for o, p0, e, a, rot, kind, side in anim:
            u = t-a; D = .85 if kind != 'seat' else 1.0; k = min(max(u/D, 0), 1); o.hide_render = kind == 'glass' and u > D+.02; h = 1.1 if kind == 'seat' else .55; p = p0+(e-p0)*k; p[2] = p0[2]+(e[2]-p0[2])*k*k+h*4*k*(1-k)*.5 if k < 1 else e[2]
            if kind == 'seat': p[1] = p0[1]+(e[1]-p0[1])*k**1.3; o.location = p; o.rotation_euler = (rot[0]*k*1.2 if k < 1 else 0, rot[1]*.9*k if k < 1 else 0, rot[2]*k)
            else: flat = side*math.pi/2*(k**1.4); o.location = p; o.rotation_euler = (flat, rot[1]*.12*math.sin(math.pi*k), rot[2]*.35*k)
        und.location.x = -11.5*ss(26.6, 27.55, t); und.location.z = 0
    s.ticks.append(tick)
    def f(rgb, z, cam, t):
        if 25.7 < t < 27.8:                                  # panes break where they land
            for i, (o, p0, e, a, rot, kind, side) in enumerate(anim):
                u = t-a-.85
                if kind == 'glass' and 0 < u < 1.1: q = R(i); n = 160; v = q.normal(0, 1, (n, 3))*[1.3, 1.3, 1.6]; v[:, 2] = abs(v[:, 2]); P_ = e+v*u-[0, 0, 4.9*u*u]; P_[:, 2] = np.maximum(P_[:, 2], .015); rgb = fx.splat(rgb, z, cam, P_, q.uniform(.008, .022, n), (.85, .78, .66), .7*(1-u/1.1))
        if t > 27.55:                                        # wash-down from both sides
            q = R(3); n = 15000; w = q.random(n); src = q.integers(0, 3, n); b_ = 27.55+q.random(n)*1.75; u = t-b_; g = (u > 0) & (u < 1.1); O = np.array([(-4.6, -4.2, 1.2), (.4, -5.0, 1.1), (4.8, -4.2, 1.2)])[src]; V = np.array([(3.3, 4.6, 6.0), (.3, 5.2, 6.2), (-3.4, 4.6, 6.0)])[src]+q.normal(0, .42, (n, 3)); hit = .74; k = np.minimum(u, hit)[:, None]; P_ = O+V*k-[0, 0, 4.9]*k*k; e = np.maximum(u-hit, 0)[:, None]; P_ = P_+e*q.normal(0, 1, (n, 3))*[1.6, .7, .8]-[0, 0, 4.0]*e*e+[0, -.5, 0]*e; mist = (u > hit) & (w < .22)
            rgb = fx.splat(rgb, z, cam, P_[g], np.where(mist, .10+.3*np.maximum(u-hit, 0), .012+.012*w)[g], (.85, .80, .74), np.where(mist, .10, .50)[g]*np.clip((1.1-u[g])/.3, 0, 1))
        return rgb
    s.fx.append(f); s.camera([(22.95, (-6.6, -9.3, 2.0)), (26, (-5.0, -10.4, 2.3)), (29.4, (-3.4, -10.8, 2.0))], [(22.95, (-.4, 0, 2.05)), (26, (-.1, 0, 2.0)), (29.4, (0, 0, 2.0))], 27); return s

BLD = (4.0, 6.5)
def s06():
    """One car sinks beside an eight-storey building: the depth made visible."""
    reset(); s = Shot("s06", 1035, 1262); s.sea = Sea(2.9, 31, 19, 1.15, 1.05); ang = math.radians(-14); T = 38.1; C = (-4.2, 1.0); pads = [(*C, 6.5, 1.3, ang, -.02)]; seafloor(pads, 160, 0, 8, cam=(0, -26), size=120)
    b, op = building(); b.location = (*BLD, -.1); b.rotation_euler = (0, 0, .30); A = stash(tram.build("sink", number="1907", age=.35, **STRIP)[0]); e = inst(A, (0, 0, 0)); far = [(inst(A, (x, y, -.5), (.03, 0, a)), x, y) for x, y, a in ((-13, 24, .4), (15, 30, 1.1), (-4, 42, -.3))]
    def pos(t):
        k = max(T-t, 0); w = 1-math.exp(-(k*.75)**2); return np.array([C[0]-1.6*w*math.sin(k*.7), C[1]-.8*w, -.52+6.4*k]), np.array([.35*w*math.sin(k+.4), .62*w+.30*w*math.sin(k*.9), ang+.5*w*math.sin(k*.5)])
    def tick(t):
        p, q = pos(t); e.location = p+[0, 0, .07*math.exp(-3*(t-T))*abs(math.sin(8*(t-T))) if t > T else 0]; e.rotation_euler = q
        for k in op: k.default_value = 1-ss(40.6, 41.7, t)
        b.visible_shadow = t < 41.0
    s.ticks.append(tick)
    for i in range(5): s.fish.append(Fish('scup', cruise((-9+i, -9+.6*i, 3+.5*i), (7+i, -7, 5), 34, 43, .4, i), 1.3, i))
    def f(rgb, z, cam, t):
        P_, r, a = fx.silt(t-T+.12, (*C, .1), 6.6, ang, 5200, 1, 6.5, 2.4, 1.8); rgb = fx.splat(rgb, z, cam, P_, r*1.5, (.33, .29, .19), a*.30, s.sea.fog); P_, r = fx.bubbles(t, lambda q: pos(q)[0]+[0, 0, 2], 2600, 2, 33.6, 39.2, 2.6, 2.2); rgb = fx.splat(rgb, z, cam, P_, r*.8, (.75, .95, .92), .5, s.sea.fog); return rgb
    s.fx.append(f); s.camera([(34.5, (-1.3, -28.0, 13.5)), (38, (-.8, -28.5, 11.4)), (42, (-.9, -26.5, 10.0))], [(34.5, (.2, 0, 13.4)), (38, (.2, 0, 12.0)), (42, (.2, 0, 11.4))], 25)
    s.meta['points'] = dict(base=(BLD[0]+5.9, BLD[1]-4.4, .1), top=(BLD[0]+5.9, BLD[1]-4.4, 24.4)); return s

ANG = math.radians(-63); CX, CY = 1.25-6.5*math.cos(ANG), -1.5-6.5*math.sin(ANG); WL = local(CX, CY, -.52, ANG)
def reef_car(name, seed=2, mussels=4200, sponges=230, tufts=420, num="1907"):
    """A stripped car carrying years of growth, as one reusable collection at the origin."""
    col, root, M, B = tram.build(name, number=num, age=.55, algae=.5, **STRIP); bpy.context.view_layer.update(); growth.colonise(list(col.objects), seed, mussels, sponges, tufts, zmin=.7, col=col); return col
def s07():
    """Growth takes hold, spreads, and fills with life; the camera goes to a doorway and back out as tuna arrive."""
    reset(); s = Shot("s07", 1226, 1576); s.sea = Sea(1.55, 13, 16); pads = [(CX, CY, 6.5, 1.3, ANG, -.02)]; _, A, _, rock = seafloor(pads, 320, 26, 12, cam=(-.75, -8.6), clear=[(-.6, -6., 1.3)])
    col, root, M, B = tram.build("sunk", number="1907", age=.50, algae=.45, **STRIP); root.location = (CX, CY, -.52); root.rotation_euler = (.045, .015, ANG); bpy.context.view_layer.update(); growth.colonise(list(col.objects), 2, 7000, 560, 760, zmin=.05); G = growth.colonise.made; r = R(3)
    for x, y, k in ((-2.2, -4.6, .8), (1.7, -5.2, .45), (2.7, -3.0, .9)): rock(x, y, k)
    P0 = np.array([g.location for g in G]); S0 = np.array([g.scale for g in G]); hub = WL(5.2, -1.2, 2.9); d = np.linalg.norm(P0-hub, axis=1); B0 = 41.7+4.0*np.clip(d/12, 0, 1)**.8+r.uniform(0, .9, len(G)); done = np.zeros(len(G), int)-1
    def tick(t):
        k = np.clip((t-B0)/.9, 0, 1); k = 1+1.7*(k-1)**3+.7*(k-1)**2; k = np.clip(k, 0, 1.06)*(k > 0); st = np.where(t <= B0, 0, np.where(t >= B0+.9, 2, 1))
        for i in np.where((st == 1) | (st != done))[0]: G[i].hide_render = bool(st[i] == 0); G[i].scale = S0[i]*max(k[i], 1e-3)
        done[:] = st
    s.ticks.append(tick); av = hull(CX, CY, ANG); c, sn = math.cos(ANG), math.sin(ANG)
    def late(f, a, b, off): return lambda t: f(t)+np.array(off)*(1-ss(a, b, t))
    for i in range(56):                                     # residents inside and at the doorways
        u, v, z = r.uniform(-5, 5.6), r.uniform(-.55, .55), r.uniform(1.25, 2.4); am, w, ph = r.uniform(.3, 1.0), r.uniform(.3, .6), r.random()*6.28; f = lambda t, u=u, v=v, z=z, am=am, w=w, ph=ph: WL(u+am*math.sin(w*t+ph), v+.12*math.sin(1.3*w*t+ph*2), z+.08*math.sin(t+ph)); q = r.uniform(43.8, 47); s.fish.append(Fish('seabass' if i % 5 else 'cunner', late(f, q, q+2.5, (-14, -6, 2)) if 0 else f, r.uniform(.8, 1.15), i)); s.fish[-1].birth = q
    for i in range(18):                                     # the bass that have made the doorway home
        u, v, z = 4.72+r.uniform(-1.15, 1.0), r.uniform(-.75, .95), 1.15+1.25*(i+.5)/18; ph = r.random()*6.28; q = r.uniform(44.5, 46.5); s.fish.append(Fish('seabass', lambda t, u=u, v=v, z=z, ph=ph: WL(u+.16*math.sin(.6*t+ph), v+.05*math.sin(.8*t+ph), z+.05*math.sin(1.1*t+ph)), r.uniform(.85, 1.15), 400+i, face=ANG+(math.pi if i % 2 else 0)+r.uniform(-.45, .45))); s.fish[-1].birth = q
    s.fish += school('scup', 70, lambda t: (-1.4+.45*(t-46), .5, 4.9-.2*math.sin(t*.4)), (2.4, 1.8, .55), 1, avoid=av); s.fish += school('cunner', 34, lambda t: (.6-.25*(t-46), -1.2, 4.0), (1.7, 1.2, .5), 2, (1., 1.6), avoid=av)
    for i in range(16): s.fish.append(Fish('cunner', (lambda t, a=r.uniform(-5, 5), z=r.uniform(.8, 2.6), p=r.random()*6, o=r.uniform(1.75, 2.3): WL(a+.8*math.sin(.4*t+p), -o+.15*math.sin(.9*t+p), z+.1*math.sin(t+p))), r.uniform(.9, 1.4), 200+i))
    for i in range(6): o = np.array([-1.3*i+r.normal(0, .3), .45*r.normal(), .40*r.normal()]); s.fish.append(Fish("tuna", cruise(np.array([-9.5, -1.6, 3.9])+o, np.array([8.5, -3.6, 3.7])+o, 50.2, 53.0, .15, i), r.uniform(.8, .98), 300+i))
    wake = [q for q in s.fish if hasattr(q, 'birth')]; oth = [q for q in s.fish if not hasattr(q, 'birth')]
    def appear(t):
        for q in wake: q.o.hide_render = False; k = ss(q.birth, q.birth+.8, t); p = np.array(q.o.location); q.o.location = p+(1-k)*np.array([sn, -c, .15])*-0+(1-k)*(WL(-9.5, 0, 1.8)-WL(0, 0, 1.8))*1.; q.o.hide_render = bool(k <= 0)
        for i, q in enumerate(oth): 
            if q.path and i < 104: q.o.location = np.array(q.o.location)+np.array([-13, 5, 1.])*(1-ss(43.+.02*i, 46.5+.01*i, t))
    s.ticks.append(appear); door = WL(4.72, 0, 1.75)
    s.camera([(40.8, (-3.2, -9.6, 2.6)), (44, (-2.0, -9.2, 2.2)), (47.6, (-1.4, -8.6, 1.9)), (49.3, WL(4.45, -4.1, 1.95)), (50.4, WL(4.5, -3.7, 1.95)), (52.6, (-3.0, -10.4, 2.4))], [(40.8, (.6, 0, 2.2)), (44, (.5, 0, 2.2)), (47.6, (.6, -.6, 2.1)), (49.3, door+[0, 0, .12]), (50.4, door+[0, 0, .12]), (52.6, (.4, 0, 2.6))], 25); return s

def shatter(col, xs=1.15):
    """Cuts a finished car into sheet-metal panels: [(object, centre, kind)]."""
    out = []; dg = bpy.context.evaluated_depsgraph_get(); C = bpy.data.collections.new("panels"); bpy.context.scene.collection.children.link(C)
    for o in [o for o in col.objects if o.type in ('MESH', 'FONT')]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = len(me.vertices); V = np.empty(n*3); me.vertices.foreach_get("co", V); M = np.array(o.matrix_world); V = V.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; F = [tuple(p.vertices) for p in me.polygons]; mi = [p.material_index for p in me.polygons]; sm = [p.use_smooth for p in me.polygons]; par = np.arange(n)
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        big = o.name.startswith(('wall', 'body', 'shell')) or len(F) < 4000 and o.type == 'MESH' and np.ptp(V[:, 0]) > 8 and 'fit' not in o.name and 'interior' not in o.name; G = {}
        if not big:
            for f in F:
                a = find(f[0])
                for b in f[1:]: par[find(b)] = a
            root = np.array([find(i) for i in range(n)]); ce = {k: V[root == k] for k in np.unique(root)}; ce = {k: (v.mean(0), np.ptp(v[:, 0])) for k, v in ce.items()}
        for i, f in enumerate(F):
            c = V[list(f)].mean(0); 
            if not big and ce[root[f[0]]][1] < 2: c = ce[root[f[0]]][0]
            kind = 'floor' if c[2] < .84 else 'roof' if c[2] > 3.05 else 'near' if c[1] < 0 else 'far'
            if abs(c[0]) > 5.5 and kind in ('near', 'far'): kind = 'endL' if c[0] < 0 else 'endR'
            G.setdefault((kind, 0 if kind in ('floor', 'endL', 'endR') else int(np.floor((c[0]+7)/(xs*(2 if kind == 'roof' else 1.7))))), []).append(i)
        for key, I in G.items(): out.append((key, V, [F[i] for i in I], [mi[i] for i in I], [sm[i] for i in I], list(me.materials)))
    P = {}
    for key, V, F, mi, sm, mats in out:
        q = P.setdefault(key, MB()); u = np.unique(np.concatenate([np.array(f) for f in F])); mp = dict(zip(u, range(len(u))))
        for k in set(mi):
            for sf in (False, True):
                L = [f for f, a, b in zip(F, mi, sm) if a == k and b == sf]
                if L: u = np.unique(np.concatenate([np.array(f) for f in L])); mp = dict(zip(u, range(len(u)))); q.add(V[u], [tuple(mp[x] for x in f) for f in L], mats[k] if mats else None, sf)
    res = []
    for key, q in P.items():
        o = q.obj("panel", col=C); V = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); c = V.mean(0)
        if key[0] in ('near', 'far', 'endL', 'endR'): c[2] = V[:, 2].min()                  # hinge at the sill
        o.data.vertices.foreach_set("co", (V-c).ravel()); o.data.update(); o.location = c; res.append((o, c, key))
    return res

def s08():
    """The stainless experiment settles bright, then comes apart; the camera finds the old car still alive."""
    reset(); s = Shot("s08", 1577, 1869); s.sea = Sea(1.75, 13.5, 16); A8 = math.radians(47); C8 = np.array([-2.6, 4.0]); T = 54.6; OLD = (9.6, 1.2, math.radians(-52)); pads = [(*C8, 6.5, 1.3, A8, -.02), (OLD[0], OLD[1], 6.5, 1.3, OLD[2], -.02)]
    seafloor(pads, 300, 16, 10, cam=(0, -11), size=90, clear=[(2, -8, 2)]); col, root, M, B = tram.build("steel", number="4400", age=0, style='steel', **STRIP); bpy.context.view_layer.update(); pan = shatter(col)
    for o in list(col.objects): o.hide_render = True
    piv = link(bpy.data.objects.new("steelcar", None)); r = R(6); MT = []
    for o, c, key in pan: o.parent = piv; MT.append((56.95+r.uniform(0, .7)+(.25 if key[0] != 'roof' else 0), r.normal(0, 1, 3)))
    rust = [m for m in bpy.data.materials if m.name.startswith("steel_Stainless")]; bs = [next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED') for m in rust]
    reef = stash(reef_car("old", 4, 5200, 620, 700)); inst(reef, (OLD[0], OLD[1], -.52), (.04, 0, OLD[2])); [inst(reef, (x, y, -.5), (.03, 0, a)) for x, y, a in ((-9, 17, .3), (5, 21, -.5), (19, 15, .9))]
    def tick(t):
        k = max(T-t, 0); w = 1-math.exp(-(k*1.1)**2); piv.location = (C8[0], C8[1], -.52+2.7*k); piv.rotation_euler = (.25*w, .36*w, A8+.35*w)
        for b in bs: b.inputs['Roughness'].default_value = .24+.30*ss(56, 58.5, t)
        for (o, c, key), (a, n) in zip(pan, MT):
            u = max(t-a, 0); K = key[0]; k = min(1, (u/.95)**2)*(1 if abs(n[2]) > .55 else .42+.3*abs(n[2])); set_ = ss(.9, 1.4, u)*.04*math.sin(u*9)*math.exp(-2*u); L = np.array(o.location)
            if K == 'floor': continue
            if K == 'roof': d = min(1.65*u*u+.25*u, c[2]-1.0-.12*abs(n[0])); f = d/(c[2]-1.0); o.location = (c[0]+.35*n[1]*f, c[1]+.8*n[0]*f, c[2]-d); o.rotation_euler = (.30*n[0]*f, .22*n[1]*f, .12*n[2]*f)
            elif K in ('near', 'far'): sg = 1 if K == 'near' else -1; o.rotation_euler = (sg*(1.42+.10*n[0])*k+set_, 0, .10*n[2]*k); o.location = (c[0]+.12*n[1]*k, c[1]-sg*.25*k, c[2]-.25*k)
            else: sg = -1 if K == 'endL' else 1; o.rotation_euler = (0, sg*(1.25+.1*n[0])*k, .1*n[1]*k); o.location = (c[0]+sg*.2*k, c[1], c[2]-.2*k)
    s.ticks.append(tick); av = hull(*OLD); W = local(OLD[0], OLD[1], -.52, OLD[2])
    s.fish += school('scup', 60, lambda t: (8.6-.3*(t-60), -.6, 4.7), (1.9, 1.7, .5), 1, avoid=av); s.fish += school('cunner', 44, lambda t: (9.2+.2*(t-60), -2.6, 3.9), (1.7, 1.4, .6), 2, (1., 1.7), avoid=av); r = R(2)
    for i in range(34): s.fish.append(Fish('seabass' if i % 4 else 'cunner', (lambda t, u=r.uniform(-5, 5.6), v=r.uniform(-.5, .5), z=r.uniform(1.3, 2.4), p=r.random()*6, a=r.uniform(.3, .9): W(u+a*math.sin(.45*t+p), v, z+.08*math.sin(t+p))), r.uniform(.9, 1.2), i))
    s.fish += school('scup', 9, lambda t: (-9+1.1*(t-52), 6, 4.4), (1.2, .8, .3), 5)
    def f(rgb, z, cam, t):
        P_, rr, a = fx.silt(t-T+.1, (*C8, .1), 6.6, A8, 3600, 1, 4.5); rgb = fx.splat(rgb, z, cam, P_, rr, (.33, .29, .19), a*.45, s.sea.fog); P_, rr, a = fx.silt(t-57.8, (*C8, .1), 6.6, A8, 4200, 2, 4., 1.5, 3.2); rgb = fx.splat(rgb, z, cam, P_, rr, (.38, .35, .25), a*.28, s.sea.fog)
        P_, rr = fx.bubbles(t, lambda q: np.array([*C8, 2.5+2.7*max(T-q, 0)]), 700, 3, 52.4, 55.4, 2.4); rgb = fx.splat(rgb, z, cam, P_, rr, (.75, .95, .92), .5, s.sea.fog)
        g = math.exp(-((t-55.35)/.16)**2); return fx.splat(rgb, z*0+1e3, cam, np.array([[C8[0]-3.2*math.cos(A8)+1.3*math.sin(A8), C8[1]-3.2*math.sin(A8)-1.3*math.cos(A8), 2.75]]*3), np.array([.10, .35, 1.0]), (1.6, 1.9, 1.8), np.array([3., .5, .10])*g) if g > .02 else rgb
    s.fx.append(f); s.camera([(52.5, (1.0, -12.5, 3.6)), (56.5, (.2, -11.6, 3.5)), (58.7, (.5, -11.0, 3.3)), (60.2, (5.2, -9.4, 2.1)), (62.4, (6.0, -8.2, 1.9))], [(52.5, (-2.0, 0, 3.3)), (56.5, (-2.2, 0, 2.2)), (58.7, (-1.9, 0, 1.9)), (60.2, (8.0, 0, 2.3)), (62.4, (8.9, 0, 2.4))], 25); return s

def cabin(flood):
    col, root, M, B = tram.build("cabin", number="1907", age=.15 if not flood else .55, algae=0 if not flood else .45, lit=1. if not flood else 0., glass=not flood, doors=not flood, seats=False, trucks=False, polefit=False); return col, M, B
def newspaper():
    """Unreadable but believable newsprint: masthead rule, headline bars, photo blocks, columns."""
    from PIL import Image, ImageDraw
    p = os.path.join(CACHE, "newsprint.png"); r = R(1); W, H = 1024, 660; im = Image.new('RGB', (W, H), (206, 198, 178)); d = ImageDraw.Draw(im); ink = (62, 58, 54)
    for pg in (0, 512):
        d.rectangle((pg+30, 26, pg+482, 62), fill=ink); d.line((pg+30, 74, pg+482, 74), fill=ink, width=3); x = pg+30
        while x < pg+440: w = int(r.uniform(40, 95)); d.rectangle((x, 90, min(x+w, pg+482), 116), fill=ink); x += w+14
        ph = (pg+30+(232 if pg else 0), 134, pg+250+(232 if pg else 0), 300); d.rectangle(ph, fill=(120, 114, 104)); d.ellipse((ph[0]+60, 160, ph[0]+150, 290), fill=(84, 80, 74))
        for c in range(4):
            x0 = pg+30+c*116; y = 134 if (c < 2) == bool(pg) else 314
            while y < H-26:
                if r.random() > .06: d.line((x0, y, x0+int(r.uniform(70, 102)) if r.random() < .12 else x0+102, y), fill=(112, 106, 98), width=3)
                y += 8
    im.save(p); return p
CAM10 = ([(62.3, (-4.75, .10, 2.52)), (66, (-4.35, -.05, 2.50)), (68.8, (-3.9, .05, 2.42))], [(62.3, (2, -.05, 2.30)), (66, (2, .10, 2.28)), (68.8, (2, .02, 2.25))])
def s10a():
    """Rush hour."""
    reset(); import people; s = Shot("s10a", 1870, 2026); g, s.look = air((.4, .3, .2), 30, 300, .1, 1.05); s.meta['grade'] = g; cabin(False); P = people.append(); r = R(12); names = list(P); N = []; bg = sky(0, .06)
    for x in np.linspace(-3.6, 3.6, 4): light('AREA', 34, (1, .87, .70), (x, 0, 3.22), (x, 0, 0), size=.7)
    light('AREA', 14, (1, .85, .66), (-5.0, 0, 3.0), (-2, 0, 2.0), size=.8); tops = {}
    for n, o in P.items(): V = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); tops[n] = (V[V[:, 2].argmax()], V[:, 2].max(), V[:, 2].min())
    pose = {c[0]: p for c, p in zip(people.CAST, people.POSE)}
    slots = [(-2.95, -.72, 'reader', -80), (-2.75, .74, 'boss', -118), (-2.35, .08, 'clerk', -62)]; xs = np.arange(-1.85, 5.6, .56); q = [n for n in names if n not in ('reader', 'boss', 'clerk')]
    for i, x in enumerate(xs):
        for y in (-.74, 0., .74): slots.append((x+r.uniform(-.14, .14), y+r.uniform(-.08, .08), (q if i < 4 else names)[(len(slots)*5+i) % (len(q) if i < 4 else len(names))], r.choice([-90, -90, 90, -40, -140, 30])+r.uniform(-22, 22)))
    for i, (x, y, n, a) in enumerate(slots):
        b = P[n]; o = link(bpy.data.objects.new("rider", b.data)); tp, hi, lo = tops[n]; up = pose[n] in 'RL'; k = min(1.0, 1.93/(hi-lo)) if up else min(1., 1.80/(hi-lo)); k *= r.uniform(.97, 1.0); a = math.radians(a); o.scale = (k,)*3
        if up: ry = math.copysign(.62, y if abs(y) > .2 else r.normal()); ty = (tp[0]*math.sin(a)+tp[1]*math.cos(a))*k; y = np.clip(ry-ty, -.80, .80)
        o.location = (x, y, .87-lo*k); o.rotation_euler = (0, 0, a); N.append((o, a, r.random()*6.28, r.uniform(.6, 1.2)))
        if n in ('reader', 'teacher') and i < 14:                          # open newspaper
            m = bpy.data.materials.get("Newsprint")
            if not m: m, t, out = new_mat("Newsprint"); t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.img(newspaper(), t.n('ShaderNodeTexCoord').outputs['Generated'], extension='EXTEND', projection='BOX').outputs[0], 'Roughness': .9}))
            pq = MB(); w = np.linspace(-1, 1, 15); V = [(.27*u, -.02-.07*abs(u)+.02*math.sin(u*5), z) for z in (-.17, .17) for u in w]; pq.add(V, [(j, j+1, j+16, j+15) for j in range(14)], m, True); po = pq.obj("paper"); po.parent = o; po.location = (0, -.40, (hi-lo)*.70+lo); po.rotation_euler = (-.32, 0, 0)
    for o in P.values(): bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None
    m, t, out = new_mat("Street"); t.set(out.inputs[0], t.n('ShaderNodeEmission', {0: (1, .62, .30), 1: 5.})); cu = MB(); [cu.box((x, sd*r.uniform(4, 9), r.uniform(1.6, 3.6)), (r.uniform(.3, 1.4), .05, r.uniform(.3, 1.0)), m) for x in np.arange(0, 240, 2.1) for sd in (-1, 1)]; st = cu.obj("StreetLights")
    def tick(t):
        jolt = .5*math.sin(t*2.1)+.3*math.sin(t*3.7+1); st.location.x = -70-9*(t-62)
        for o, a, ph, k in N: o.rotation_euler = (.016*k*math.sin(t*2.1+ph*.25), .014*k*math.cos(t*1.7+ph*.25), a+.03*math.sin(t*.8+ph))
        for b in P.values(): b.data.shape_keys.key_blocks['alt'].value = .5+.5*math.sin(t*1.1+len(b.name))
    s.ticks.append(tick); s.camera(lambda t: keys(CAM10[0], t)+np.array([0, .012*math.sin(t*7), .010*math.sin(t*9)]), CAM10[1], 21, 5.6, 2.4); return s
def s10b():
    """The same car, the same crowding, another population."""
    reset(); s = Shot("s10b", 1990, 2061); s.sea = Sea(1.6, 11, 24, 1.5, .8); rb.AMP[0] = .1; rb.bed((), 60, sand=True); col, M, B = cabin(True); bpy.context.view_layer.update(); growth.colonise(list(col.objects), 5, 2600, 420, 500, zmin=.9); r = R(8); K = 0
    for g in growth.colonise.made:
        if np.linalg.norm(np.array(g.location)-[-4.2, 0, 2.45]) < .85: g.hide_render = True
    for x in (-3, 1.5): light('AREA', 170, (.45, 1, .92), (x, 0, 3.15), (x, 0, 0), size=1.2)
    light('AREA', 50, (.75, 1, .95), (-5.2, 0, 2.9), (-2, 0, 2), size=1.); pts = []
    while len(pts) < 250 and K < 16000:
        K += 1; p = np.array([-3.0+8.6*r.random()**1.5, r.uniform(-.88, .88), r.uniform(1.15, 2.85)])
        if np.linalg.norm(p-[-4.0, 0, 2.45]) > 1.45 and all(np.linalg.norm((p-q)*[.8, 1.5, 1.9]) > .29 for q in pts): pts.append(p)
    for i, p in enumerate(pts):
        d = r.choice([-1, 1]); f = lambda t, p=p, d=d, a=r.random()*6, w=r.uniform(.5, .9): p+np.array([d*.16*(t-68)+.10*math.sin(w*t+a), .05*math.sin(w*1.4*t+a), .045*math.sin(t+a*2)]); k = i % 5; s.fish.append(Fish('seabass' if k < 3 else 'cunner', f, r.uniform(.85, 1.2)*(1 if k < 3 else 1.55), i, face=(0 if d > 0 else math.pi)+math.copysign(r.uniform(.65, 1.35), r.normal())))
    s.fx.append(lambda rgb, z, cam, t: fx.rings(rgb, z, cam, *fx.bubbles(t, lambda q: np.array([-1.8, 0, 1.0]), 70, 4, 65.6, 68.4, 1.0), 1.6)); s.camera(*CAM10, 21, 5.6, 2.2); return s

def heart(a):
    """Heart outline in metres, point at the bottom, evenly walked by a in 0..1."""
    q = np.linspace(0, 2*np.pi, 400); x, y = 16*np.sin(q)**3, 13*np.cos(q)-5*np.cos(2*q)-2*np.cos(3*q)-np.cos(4*q); d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; d /= d[-1]; return np.array([np.interp(a % 1, d, x), np.interp(a % 1, d, y)])/17
def s11():
    reset(); s = Shot("s11", 2062, 2135); s.sea = Sea(2.3, 21, 19, 1.1, 1.15); OLD = (1.0, 1.0, math.radians(12)); pads = [(OLD[0], OLD[1], 6.5, 1.3, OLD[2], -.02)]; seafloor(pads, 260, 20, 16, cam=(0, -14), size=110, area=20)
    reef = stash(reef_car("home", 4, 5200, 620, 700)); inst(reef, (OLD[0], OLD[1], -.52), (.04, 0, OLD[2])); [inst(reef, (x, y, -.5), (.03, 0, a)) for x, y, a in ((-11, 13, .5), (10, 16, -.4), (-3, 25, .1), (17, 28, 1.), (-18, 30, -.7))]; r = R(5); H = np.array([0, -.6, 9.7]); n = 290
    for i in range(n):
        lane = r.normal(0, .075); a0 = i/n; d = 1 if a0 < .5 else -1; t0 = 68.75+.5*r.random(); st = np.array([r.uniform(-7, 7), r.uniform(-4, 4), r.uniform(4.2, 8)]); v = np.array([r.choice([-1, 1])*r.uniform(.4, .9), .2*r.normal(), .1*r.normal()]); off = r.normal(0, .20, 1)[0]; f = r.random(2)*6.28
        def path(t, a0=a0, lane=lane, d=d, t0=t0, st=st, v=v, off=off, f=f):
            k = ss(t0, t0+1.25, t); h = heart(a0+.028*(t-70))*(3.7+lane*2.2); e = H+np.array([h[0], off+.05*math.sin(t+f[0]), h[1]+.04*math.sin(1.3*t+f[1])]); q = st+v*(t-69); sw = math.sin(math.pi*k)*1.1; return q*(1-k)+e*k+np.array([0, -sw, .4*sw])
        s.fish.append(Fish('cunner' if i % 9 else 'seabass', path, r.uniform(2.0, 2.7) if i % 9 else 1.3, i))
    s.fish += school('scup', 26, lambda t: (-2+.8*(t-70), 1.5, 4.4), (3, 1.2, .3), 3, avoid=hull(*OLD)); s.camera([(68.7, (-.8, -10.5, 5.6)), (69.7, (-.4, -13.8, 6.9)), (71.2, (0, -16.6, 7.8))], [(68.7, (.2, 0, 7.2)), (69.7, (0, 0, 7.4)), (71.2, (0, 0, 7.1))], 25); return s

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shots"); ap.add_argument("--pct", type=int, default=38); ap.add_argument("--spp", type=int, default=8); ap.add_argument("--step", type=int, default=2); ap.add_argument("--frames"); ap.add_argument("--threads", type=int, default=0); ap.add_argument("--force", action='store_true'); ap.add_argument("--save"); ap.add_argument("--out", default=os.path.join(ROOT, "renders", "frames", "preview")); a = ap.parse_args()
    for n in a.shots.split(","):
        T0 = time.time(); S = globals()[n](); print(f"BUILD {n} {time.time()-T0:.0f}s objects {len(bpy.data.objects)}", flush=True)
        if a.save: S.set(S.f0); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{a.save}/{n}.blend", compress=True)
        else: S.run(a)
