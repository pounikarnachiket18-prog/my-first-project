"""Shots of the Kolkata under-river metro film. Every shot counts its own time from 0, so a new voice recording only changes lengths.
usage: shots.py NAME[,NAME] [--pct 100 --spp 12 --step 1 --frames a,b --threads n --out DIR --part i/n]"""
import argparse; from kit import *
import fx
TC = -14.5                                              # tunnel axis below the water surface (depths compressed for the picture)
R = np.random.default_rng
bed = lambda x, y=0.: -7.4+.45*np.sin(x*.16+.6)+.22*np.sin(x*.43+2)+.30*np.sin(y*.21+x*.07)

def begin(name, dur, exp=1., haze=(.46, .22, .15), start=30, dist=400, gain=.30):
    reset(); s = Shot(name, 0, int(round(dur*30))-1); _, s.look = air(haze, start, dist, gain, exp); s.meta['grade'] = lambda rgb, f: water.grade(rgb, exp, 1.20, 1.12, .16, 0., .3, seed=f); return s     # clean picture: no grain
def soil_mat(name="Soil", pocket=None, bedz=True):
    """River silt, clay and sand in wavering layers with gravel; optional glowing water pocket (centre, radii)."""
    m, t, out = new_mat(name); P = t.n('ShaderNodeNewGeometry').outputs['Position']; x = t.n('ShaderNodeSeparateXYZ', {0: P}); w = t.math('ADD', x.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', t.noise(P, .16, 5, .55), .5), 5.)); f = t.noise(P, 1.5, 4, .5)
    c = (.30, .20, .115)
    for z, col in ((-9.2, (.16, .115, .075)), (-11.2, (.33, .235, .13)), (-13.6, (.115, .10, .085)), (-16.8, (.25, .16, .085)), (-19.4, (.10, .082, .066)), (-23., (.21, .14, .08))): c = t.mix(t.ramp(w, z+.35, z-.05), c, col)
    c = t.mix(t.ramp(f, .35, .7, 0, .55), c, (.05, .035, .022)); v = t.n('ShaderNodeTexVoronoi', {'Vector': t.n('ShaderNodeVectorMath', {0: P, 1: t.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 3.}).outputs[1]}), 'Scale': 1.5}); sc_ = t.n('ShaderNodeSeparateColor', {0: v.outputs['Color']}); st = t.math('MULTIPLY', t.math('LESS_THAN', v.outputs['Distance'], t.math('MULTIPLY', t.math('POWER', sc_.outputs[1], 2.), .36)), t.math('GREATER_THAN', sc_.outputs[0], .66)); c = t.mix(st, c, t.mix(sc_.outputs[2], (.20, .165, .13), (.085, .075, .066))); lam = t.noise(t.n('ShaderNodeMapping', {'Vector': t.n('ShaderNodeCombineXYZ', {0: x.outputs[0], 1: x.outputs[1], 2: w}), 'Scale': (.10, .10, 3.2)}), 1., 5, .7); c = t.mix(t.ramp(lam, .42, .66, 0, .50), c, (.07, .055, .042)); hs = t.n('ShaderNodeHueSaturation', {'Saturation': .78, 'Value': .92, 'Color': c}); c = hs.outputs[0]
    h = t.math('ADD', f, t.math('MULTIPLY', st, .5)); b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': t.ramp(f, .3, .7, .55, .9), 'Normal': t.n('ShaderNodeBump', {'Height': h, 'Strength': .45, 'Distance': .10})}); t.set(out.inputs[0], b)
    if pocket:
        (cx, cz), (rx, rz) = pocket; dx = t.math('DIVIDE', t.math('SUBTRACT', x.outputs[0], cx), rx); dz = t.math('DIVIDE', t.math('SUBTRACT', x.outputs[2], cz), rz); d = t.math('ADD', t.math('SQRT', t.math('ADD', t.math('MULTIPLY', dx, dx), t.math('MULTIPLY', dz, dz))), t.math('MULTIPLY', t.math('SUBTRACT', t.noise(P, .5, 4), .5), .5)); k = t.ramp(d, 1., .9)
        tt = t.n('ShaderNodeValue'); tt.name = 'T'; ca = t.noise(t.n('ShaderNodeVectorMath', {0: P, 1: t.n('ShaderNodeCombineXYZ', {1: tt.outputs[0]})}), 1.1, 4, .6, 1.5); e = t.n('ShaderNodeEmission', {0: t.mix(t.ramp(ca, .45, .7), (.01, .20, .30), (.25, .85, .95)), 1: 1.1}); t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: k, 1: b, 2: e}))
    return m
def water_mat(name="River", deep=(.018, .060, .052), far=(.07, .085, .055)):
    m, t, out = new_mat(name); P = t.n('ShaderNodeNewGeometry').outputs['Position']; tt = t.n('ShaderNodeValue'); tt.name = 'T'; mv = t.n('ShaderNodeVectorMath', {0: P, 1: t.n('ShaderNodeCombineXYZ', {0: t.math('MULTIPLY', tt.outputs[0], .5), 1: t.math('MULTIPLY', tt.outputs[0], .9)})})
    a = t.n('ShaderNodeTexNoise', {'Vector': t.n('ShaderNodeMapping', {'Vector': mv, 'Scale': (.32, .13, .3)}), 'Scale': 1., 'Detail': 9, 'Roughness': .62, 'Distortion': .5}).outputs[0]; b = t.noise(mv, 1.6, 6, .6); d = t.n('ShaderNodeCameraData').outputs[2]; k = t.ramp(d, 20, 500, .8, .30)
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(t.ramp(a, .4, .7), deep, far), 'Roughness': t.ramp(d, 30, 600, .06, .22), 'IOR': 1.33, 'Normal': t.n('ShaderNodeBump', {'Height': t.math('ADD', a, t.math('MULTIPLY', b, .25)), 'Strength': k, 'Distance': .9})})); front = out.inputs[0].links[0].from_socket; t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: t.n('ShaderNodeNewGeometry').outputs['Backfacing'], 1: front, 2: t.n('ShaderNodeEmission', {0: t.mix(t.ramp(a, .42, .66), (.05, .24, .22), (.30, .62, .52)), 1: .8})})); return m
def clock(s, *mats):
    v = [n for m in mats for n in [m.node_tree.nodes.get('T')] if n]; s.ticks.append(lambda t: [setattr(n.outputs[0], 'default_value', t) for n in v])
def bob(s, o, z, x=lambda t: None, ph=0.):
    b = np.array(o.location); r0 = tuple(o.rotation_euler)
    def tick(t): q = x(t); o.location = (b[0]+(q or 0), b[1], z+.10*math.sin(1.1*t+ph)); o.rotation_euler = (r0[0]+.03*math.sin(1.3*t+ph), r0[1]+.018*math.sin(.9*t+ph), r0[2])
    s.ticks.append(tick)
def blocks(n, zone, seed, hmin=8, hmax=24, avoid=None):
    """Low-rise riverside city: the detailed houses instanced with varied size and turn, plus rain trees."""
    r = R(seed); H = [to_col(f"h{k}", [house(k, 8+k % 3, 11, 3+k % 3, lit=.25)]) for k in range(6)]; lf = worn("Leaf", (.035, .085, .02), .9, 0, .6, 2.); tk = simple("Trunk", (.06, .04, .025), .9); T = []
    for k in range(3):
        q = MB(); q.tube([(0, 0, 0), (.2, 0, 2.5), (.1, .2, 5)], [.45, .3, .2], tk, 8)
        for i in range(46): p = r.normal(0, 1, 3); p /= np.linalg.norm(p); c = np.array([0, 0, 7.4])+p*[4.6, 4.6, 2.3]*r.uniform(.45, 1); a = r.uniform(.9, 1.7); q.lathe([(.05, -.7*a), (a*.8, -.45*a), (a, 0), (a*.75, .5*a), (.05, .72*a)], c, 'z', lf, 9)
        T.append(to_col(f"t{k}", [q.obj("tree")]))
    for i in range(n):
        x, y, a = zone(r)
        if r.random() < .28: inst(T[r.integers(3)], (x, y, 1.5), (0, 0, r.random()*6), r.uniform(.8, 1.5))
        else: inst(H[r.integers(6)], (x, y, 1.5), (0, 0, a+r.normal(0, .06)), r.uniform(.85, 1.35))

def cutaway(s, bridge=True, x0=-110, x1=110):
    """The river sliced open: boats, water, mud, tunnel, train."""
    sky(-112, .42); light('SUN', 3.6, (1., .78, .56), (-10, -22, 13), (0, 0, 0), angle=.03); so, wm = soil_mat(), water_mat(); q = MB(); X = np.arange(x0, x1+.1, 1.); n = len(X); r = R1+.10
    def face(rows): V = [(x, 0, f(x)) for f in rows for x in X]; q.add(V, [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)], so, True)
    face([lambda x, k=k: bed(x)*(1-k)+(TC+r)*k for k in (0, .5, 1)]); face([lambda x, z=z: z for z in (TC-r, TC-14, TC-40)])
    A = np.linspace(-90, 90, 19)*math.pi/180; q.add([(x, r*math.cos(a), TC+r*math.sin(a)) for x in (x0, x1) for a in A], [(j, j+1, 20+j, 19+j) for j in range(18)], so); q.obj("Soil", 40)
    q = MB(); Y = np.arange(0, 41, 2.); q.add([(x, y, float(bed(x, y))) for y in Y for x in X], [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(Y)-1) for j in range(n-1)], so, True); q.obj("Bed")
    # cut face of the water: glowing depth gradient with drifting light shafts, partly clear so hulls read behind it
    m, t, out = new_mat("WaterCut"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; x = t.n('ShaderNodeSeparateXYZ', {0: P}); tt = t.n('ShaderNodeValue'); tt.name = 'T'; z = x.outputs[2]; g = t.mix(t.ramp(z, -7.5, -.1), (.012, .075, .085), (.10, .36, .31)); sl = t.math('ADD', x.outputs[0], t.math('MULTIPLY', z, .45))
    ray = t.noise(t.n('ShaderNodeCombineXYZ', {0: sl, 1: t.math('MULTIPLY', tt.outputs[0], .25)}), .55, 4, .6); mk = t.noise(P, .5, 6, .6); g = t.mix(t.math('MULTIPLY', t.ramp(ray, .5, .72), t.ramp(z, -7., 0, 0, .8)), g, (.42, .75, .60)); g = t.mix(t.ramp(mk, .45, .8, 0, .35), g, (.12, .13, .07))
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: .60, 1: t.n('ShaderNodeBsdfTransparent', {0: (.55, .85, .80)}), 2: t.n('ShaderNodeEmission', {0: g, 1: .85})})); q = MB(); top = lambda x: .10*np.sin(x*.9)+.07*np.sin(x*2.1+1); q.add([(x, -.01, f(x)) for f in (lambda x: float(bed(x)), lambda x: float(top(x))) for x in X], [(j, j+1, n+j+1, n+j) for j in range(n-1)], m); wc = q.obj("WaterCut"); wc.visible_shadow = False
    b, t, out = new_mat("WaterDeep"); t.set(out.inputs[0], t.n('ShaderNodeEmission', {0: (.02, .11, .115), 1: .9})); q = MB(); q.add([(x0, 26, -9), (x1, 26, -9), (x1, 26, -.4), (x0, 26, -.4)], [(0, 1, 2, 3)], b); q.obj("Back").visible_shadow = False
    q = MB(); Y = np.r_[np.arange(0, 6, .5), 8, 14, 40, 200, 3000]; XX = np.r_[-3000, X, 3000]; k = len(XX); q.add([(x, y, float(top(x))*max(0, 1-y/6)) for y in Y for x in XX], [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(len(Y)-1) for j in range(k-1)], wm, True); q.obj("RiverTop")
    for o in rings(x0, x1, -90, 90, le=16)+[]: o.location.z = TC
    if bridge:
        h = howrah(); [setattr(o, 'location', (60, 620, 0)) for o in h]
    N = [inst(nouka(0), (-3.5, 3.2, .1), (0, 0, .12)), inst(nouka(1), (13, 9, .1), (0, 0, -.5)), inst(nouka(2), (-19, 14, .1), (0, 0, .4)), inst(ferry(), (6, 26, .5), (0, 0, .05))]
    for i, o in enumerate(N): bob(s, o, .12 if i < 3 else .55, lambda t, v=(.35, -.3, .3, -1.6)[i]: v*t, i*1.7)
    clock(s, wm, m); tr = inst(train(4), (0, 0, TC-1.75+.18)); return tr

def s1():
    s = begin("s1", 6.55, 1.0); tr = cutaway(s); s.ticks.append(lambda t: setattr(tr.location, 'x', -38+19.*t))
    s.camera([(0, (-7, -15, 3.4)), (.9, (-5, -16, 1.6)), (2.3, (1, -19, -11.6)), (3.6, (2, -30, -9)), (5., (0, -47, -4.2)), (6.6, (0, -50, -3.6))], [(0, (-2.5, 4, .8)), (.9, (-2, 3, .0)), (2.3, (2, 0, -13.6)), (3.6, (1, 0, -10)), (5., (0, 0, -5.6)), (6.6, (0, 0, -5.4))], 33); return s
def banks(s, night=False, seed=4):
    blocks(120, lambda r: ((lambda sd, d: (sd*(262+d), r.uniform(-330, 330), -sd*math.pi/2*(1 if d < 14 else r.choice([-1, 1, 0]))))(r.choice([-1, 1]), r.choice([0, 0, 0, 14, 30, 48])+r.uniform(0, 5))), seed); g = MB(); e = concrete("Ghat", (.34, .30, .25))
    for sd in (-1, 1):
        g.box((sd*345, 0, -.6), (190, 3000, 4), e); [g.box((sd*(250-k*.9), -60, .9-k*.42), (1.0, 46, .5), e) for k in range(7)]
    g.obj("Banks")
def s2a():
    """Golden-hour river under Howrah Bridge."""
    s = begin("s2a", 3.4, .85, start=80, dist=900, gain=.25); sky(-150, .50); light('SUN', 3.2, (1., .62, .36), (-14, -9, 5.), (0, 0, 0), angle=.03); wm = water_mat(); q = MB(); q.add([(-4000, -3000, 0), (4000, -3000, 0), (4000, 6000, 0), (-4000, 6000, 0)], [(0, 1, 2, 3)], wm); q.obj("River"); howrah(); banks(s); fe = ferry(); r = R(4)
    F = [inst(fe, (-96, -190, .5), (0, 0, 1.15)), inst(fe, (60, 60, .5), (0, 0, 2.8)), inst(nouka(0), (-134, -262, .1), (0, 0, .7)), inst(nouka(2), (-112, -238, .1), (0, 0, 2.3)), inst(nouka(1), (-60, -120, .1), (0, 0, .2))]
    for i, o in enumerate(F): bob(s, o, .5 if i < 2 else .1, lambda t, v=(2., -1.5, .4, .3, .3)[i]: v*t, i)
    clock(s, wm); s.camera([(0, (-120, -300, 10)), (3.4, (-116, -276, 5.5))], [(0, (-172, 0, 44)), (3.4, (-172, 0, 42))], 23); return s
def s2b():
    """Sinking from the surface to the train."""
    s = begin("s2b", 3.25, 1.); tr = cutaway(s); s.ticks.append(lambda t: setattr(tr.location, 'x', 4+13.*t))
    s.camera([(0, (-14, -17, .6)), (3.25, (-9, -15.5, -13.4))], [(0, (4, 6, -3.6)), (3.25, (9, 0, -14.4))], 25); return s

def worker(k=0, arms='down'):
    hv = simple(f"HiVis{k%2}", [(.75, .20, .01), (.42, .62, .02)][k % 2], .8); pt = simple("Trouser", (.025, .035, .07), .9); sk = simple("Skin", (.16, .075, .04), .6); he = simple(f"Helmet{k%3}", [(.75, .55, .02), (.7, .7, .7), (.03, .12, .5)][k % 3], .3); tp = simple("Tape", (.75, .75, .72), .4); q = MB()
    for s in (-1, 1): q.tube([(s*.10, 0, .92), (s*.13, .02, .5), (s*.14, 0, .08)], [.10, .075, .06], pt, 10); q.box((s*.14, -.05, .05), (.11, .28, .10), pt)
    q.lathe([(.05, .86), (.17, .9), (.20, 1.1), (.23, 1.36), (.16, 1.5), (.06, 1.54)], (0, 0, 0), 'z', hv, 16); [q.lathe([(.212+.02*i, z), (.216+.02*i, z+.05)], (0, 0, 0), 'z', tp, 16) for i, z in enumerate((1.05, 1.24))]; q.lathe([(.02, 1.50), (.09, 1.55), (.11, 1.66), (.09, 1.76), (.01, 1.80)], (0, 0, 0), 'z', sk, 14); q.lathe([(.17, 1.70), (.135, 1.715), (.13, 1.78), (.08, 1.86), (.01, 1.88)], (0, 0, 0), 'z', he, 16)
    for s in (-1, 1):
        P = [(s*.22, 0, 1.42), (s*.42, -.05, 1.68), (s*.34, -.08, 2.0)] if arms == 'up' or (arms == 'one' and s > 0) else [(s*.23, 0, 1.42), (s*.30, .02, 1.15), (s*.27, -.12, .92)]; q.tube(P, [.075, .055, .04], hv, 8); q.lathe([(.01, -.05), (.045, 0), (.01, .06)], P[-1], 'z', sk, 8)
    return to_col(f"w{k}{arms}", [q.obj("Worker")])
def shaft(W=15, D=9, H=27, hole=None):
    """Launch shaft: ribbed concrete walls, steel struts, open to the sky."""
    c, st = concrete("Wall", (.33, .32, .30)), worn("Strut", (.42, .12, .03), .5, .3, .5, .6); q = MB(); t = simple("Dark", (.02, .02, .02), .9)
    for x in np.arange(-W, W, 3.): q.box((x+1.5, D+.6, H/2), (2.94, 1.2, H), c)
    for s in (-1, 1): [q.box((s*(W+.6), y+1.5, H/2), (1.2, 2.94, H), c) for y in np.arange(-24, D, 3.)]
    q.box((0, D+1.4, H/2), (2*W, .3, H), t); q.box((0, -8, -.3), (2*W+4, 40, .6), c)
    for z in (9.5, 17., 24.5): q.box((0, D-.4, z), (2*W, .8, 1.1), st); [q.box((s*(W-.4), -8, z), (.8, 34, 1.1), st) for s in (-1, 1)]
    r = R(3); m = worn("Drum", (.03, .12, .3), .5, .2, .5, 2)
    q.obj("Shaft", 30, bevel=.03); return st
def s3():
    s = begin("s3", 7.85, 1.25, (.5, .36, .22), 14, 90, .10); sky(-112, .8); light('SUN', 4., (1., .72, .45), (-9, -7, 20), (0, 0, 0), angle=.03); st = shaft(); cable = simple("Rope", (.03, .03, .035), .5, .6); yl = worn("Crane", (.70, .36, .02), .4, 0, .3, .5)
    A, ha = tbm(3.2, 9.5, "A", os.path.join(HERE, "blender", "rachna.png")); B, hb = tbm(3.2, 9.5, "B", os.path.join(HERE, "blender", "prerna.png"), face=(.02, .22, .42)); A.location = (5.2, -1.6, 3.75); B.location = (5.0, 3.6, 20); q = MB(); 
    for x in (-3, 3): q.box((x, 3.6, 29.5), (1.0, 40, 1.6), yl)
    q.box((0, 3.6, 28.4), (9, 2.2, 1.2), yl); cr = MB(); [cr.box((x, -1.6, .25), (.9, 5.2, .5), st) for x in (-3, 0, 3.4)]; [cr.box((x, 3.6, .25), (.9, 5.2, .5), st) for x in (-3, 0, 3.4)]; cr.obj("Cradle", bevel=.03); g = q.obj("Gantry", bevel=.03)
    q = MB(); [q.tube([(x, 3.6+y, 0), (x, 3.6+y, 26)], .05, cable, 6) for x in (-3.4, 3.4) for y in (-1.1, 1.1)]; [q.box((x, 3.6, .1), (.7, 3., .5), yl) for x in (-3.4, 3.4)]; rp = q.obj("Ropes")
    for i, (x, y, a, k) in enumerate(((-9.5, -4.5, .8, 'one'), (-8.2, -5.4, .4, 'down'), (9.6, -3.2, -1., 'up'), (-11, 2, 1.2, 'down'), (10.8, 1.5, -1.3, 'down'))): inst(worker(i, k), (x, y, 0), (0, 0, a+math.pi))
    light('AREA', 900, (1, .85, .65), (-10, -14, 14), (0, 0, 4), size=5); light('AREA', 500, (.6, .8, 1), (12, -10, 10), (2, 0, 6), size=4)
    def tick(t):
        z = lerpk([(0, 20.), (5.2, 12.2), (6.8, 11.2), (8, 11.1)], t); sw = .02*math.sin(1.4*t)*min(1, (z-3.75)/2); B.location.z = z; B.rotation_euler = (sw, 0, sw*.6); rp.location.z = z+3.2; ha.rotation_euler.x = .5*max(0, t-4.6)**1.5*.5; hb.rotation_euler.x = .3
    s.ticks.append(tick); s.camera([(0, (-7, -22, 1.8)), (4.2, (-3.5, -22, 3.4)), (7.9, (-1.5, -21, 4.6))], [(0, (0, 2, 13)), (4.2, (0, 2, 8.6)), (7.9, (0, 0, 7.6))], 24)
    s.fx.append(lambda rgb, z, cam, t: fx.splat(rgb, z, cam, *(lambda r, n: (np.stack([r.uniform(-14, 14, n), r.uniform(-14, 8, n)+.2*math.sin(t), (r.uniform(0, 26, n)-.25*t) % 26], 1), r.uniform(.006, .02, n)))(R(1), 900), (1.2, .9, .6), .35)); return s

def endcut(s):
    """The same slice seen along the tunnel: rings, trackless invert, people at work, river overhead."""
    sky(-112, .5); light('SUN', 2.2, (1., .72, .48), (-6, -20, 11), (0, 0, -4), angle=.05); so, wm = soil_mat(), water_mat(); q = MB(); r = R1+.05; X = np.linspace(-40, 40, 81); n = 81
    A = np.linspace(0, math.tau, 65)[:-1]; ring = lambda k: [(k*math.cos(a), 0, TC+k*math.sin(a)) for a in A]; q.add(ring(r)+ring(4.4), [(j, (j+1) % 64, 64+(j+1) % 64, 64+j) for j in range(64)], so, True)
    V = ring(4.4); sq = [(4.4*max(-1, min(1, 1.45*math.cos(a))), 0, TC+4.4*max(-1, min(1, 1.45*math.sin(a)))) for a in A]; q.add(V+sq, [(j, (j+1) % 64, 64+(j+1) % 64, 64+j) for j in range(64)], so)
    q.add([(x, 0, f(x)) for f in (lambda x: float(bed(x)), lambda x: TC+4.4) for x in X], [(j, j+1, n+j+1, n+j) for j in range(n-1)], so, True); q.add([(-40, 0, TC-4.4), (40, 0, TC-4.4), (40, 0, TC-40), (-40, 0, TC-40)], [(0, 1, 2, 3)], so); [q.add([(a, 0, TC-4.4), (b, 0, TC-4.4), (b, 0, TC+4.4), (a, 0, TC+4.4)], [(0, 1, 2, 3)], so) for a, b in ((-40, -4.4), (4.4, 40))]; q.obj("Soil", 40)
    m, t, out = new_mat("WaterCut"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; x = t.n('ShaderNodeSeparateXYZ', {0: P}); tt = t.n('ShaderNodeValue'); tt.name = 'T'; z = x.outputs[2]; g = t.mix(t.ramp(z, -7.5, -.1), (.010, .065, .08), (.09, .34, .30)); ray = t.noise(t.n('ShaderNodeCombineXYZ', {0: t.math('ADD', x.outputs[0], t.math('MULTIPLY', z, .45)), 1: t.math('MULTIPLY', tt.outputs[0], .25)}), .55, 4, .6); g = t.mix(t.math('MULTIPLY', t.ramp(ray, .5, .72), t.ramp(z, -7., 0, 0, .8)), g, (.42, .75, .60))
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: .7, 1: t.n('ShaderNodeBsdfTransparent', {0: (.55, .85, .80)}), 2: t.n('ShaderNodeEmission', {0: g, 1: .85})})); q = MB(); q.add([(x, -.01, f(x)) for f in (lambda x: float(bed(x)), lambda x: .1*math.sin(x*.9)) for x in X], [(j, j+1, n+j+1, n+j) for j in range(n-1)], m); q.obj("WaterCut").visible_shadow = False
    b = glow("WaterDeep", (.02, .11, .115), .9); q = MB(); q.add([(-60, 22, -13), (60, 22, -13), (60, 22, -.3), (-60, 22, -.3)], [(0, 1, 2, 3)], b); q.obj("Back").visible_shadow = False; q = MB(); q.add([(-3000, .0, .0), (3000, .0, .0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], wm); q.obj("Top"); clock(s, wm, m)
    G = link(bpy.data.objects.new("along", None)); G.rotation_euler.z = math.pi/2; G.location = (0, .02, TC)
    for o in rings(0, 63, services=False): o.parent = G
    q = MB(); pl = worn("Walk", (.30, .30, .28), .7, .2, .6); q.box((0, 31, TC-2.1), (3.4, 62, .15), pl); pi = worn("Pipe", (.55, .30, .03), .4, .1, .4); q.tube([(-1.9, .3, TC+1.2), (-1.9, 62, TC+1.2)], .32, pi, 16); q.tube([(1.75, .3, TC-1.1), (1.75, 62, TC-1.1)], .12, worn("Pipe2", (.02, .2, .4), .4), 12); q.lathe([(3.2, 62), (.01, 62)], (0, 0, TC), 'y', simple('End', (.01, .01, .01))); lm = glow("Work", (1, .74, .42), 26); [q.box((sx*1.55, y, TC+2.05), (.10, .9, .12), lm) for y in np.arange(2, 60, 4.5) for sx in (-1, 1)]; q.obj("Fit")
    W = [inst(worker(i, 'down'), (x, y, TC-2.02), (0, 0, a)) for i, (x, y, a) in enumerate(((-.55, 1.6, .5), (.65, 2.8, -.5), (.1, 6, 0), (-.8, 9.5, 2.5), (.7, 13, 3)))]
    s.ticks.append(lambda t: [setattr(o.rotation_euler, 'x', .02*math.sin(1.5*t+i)) or setattr(o.location, 'x', o.location.x) for i, o in enumerate(W)])
    N = [inst(nouka(0), (-5, 4, .1), (0, 0, .3)), inst(nouka(2), (5, 10, .1), (0, 0, -.4))]; [bob(s, o, .12, lambda t, v=v: v*t, i) for i, (o, v) in enumerate(zip(N, (.4, -.4)))]; h = howrah(); [setattr(o, 'location', (-120, 700, 0)) for o in h]
def s4():
    s = begin("s4", 5.8, 1.05); endcut(s); r = R(2)
    s.camera([(0, (2.5, -31, -2)), (2.6, (1.5, -30, -6.5)), (5.8, (.3, -12.5, -13.9))], [(0, (0, 0, -3.6)), (2.6, (0, 0, -7.4)), (5.8, (0, 0, -14.2))], 30); return s

def s5a():
    """Concrete segments closing into a ring."""
    s = begin("s5a", 3.0, 1.35, start=8, dist=60, gain=.02); w = sky(0, .02); st = concrete("Seg", (.40, .39, .37)); [o for o in rings(-28, 0, services=False)]; pi = glow("RingLamp", (1, .80, .55), 22); q = MB(); [q.box((x, s_*1.2, 2.45), (.8, .1, .08), pi) for x in np.arange(-26, 0, 4) for s_ in (-1, 1)]; q.obj("Lamps"); gk = simple("Gasket", (.01, .01, .012), .45); hy = simple("Swell", (.01, .22, .60), .35); P = []
    for k in range(8):
        q = MB(); a, b = np.radians(k*45+22.5+.4), np.radians((k+1)*45+22.5-.4); A = np.linspace(a, b, 12); n = 12; V = [(x, r_*math.cos(t), r_*math.sin(t)) for x in (.015, RING-.02) for r_ in (R0, R1) for t in A]; F = [f for j in range(n-1) for f in ((j, j+1, 2*n+j+1, 2*n+j), (n+j, 3*n+j, 3*n+j+1, n+j+1), (j, n+j, n+j+1, j+1), (2*n+j, 2*n+j+1, 3*n+j+1, 3*n+j))]+[(0, 2*n, 3*n, n), (n-1, 2*n-1, 4*n-1, 3*n-1)]; q.add(V, F, st)
        for rr, m, w_ in ((R0+.17, gk, .030), (R0+.10, hy, .022)):
            q.tube([(RING-.015, rr*math.cos(t), rr*math.sin(t)) for t in np.linspace(a+.01, b-.01, 14)], w_, m, 8)
            for t in (a, b): d = .004*(1 if t == b else -1); q.tube([(x, rr*math.cos(t+d), rr*math.sin(t+d)) for x in (.03, RING-.03)], w_, m, 8)
        o = q.obj("Seg", 30); P.append((o, (a+b)/2, .10+.24*[3, 4, 2, 5, 1, 6, 0, 7][k]))
    def tick(t):
        for o, a, t0 in P: k = 1-ss(t0, t0+.75, t); o.location = (2.6*k, -.9*k*math.cos(a), -.9*k*math.sin(a)); o.rotation_euler.x = .5*k; o.hide_render = t < t0-.02
    s.ticks.append(tick); light('AREA', 160, (1, .85, .68), (6, -3.5, 4), (0, 0, 0), size=2.5); light('AREA', 90, (.5, .75, 1), (6, 4, -2), (0, 0, 0), size=2); s.camera([(0, (8.2, -1.6, .8)), (3., (6.2, -.5, .3))], [(0, (0, 0, 0)), (3., (0, 0, 0))], 28); return s
def s5b():
    """The joint in close-up: water creeps in, the blue strip swells and shuts the gap. 1 unit = 1 cm."""
    s = begin("s5b", 5.4, 1.15, start=1e5, dist=1e6, gain=0); sky(0, .10); cm = concrete("SegMacro", (.44, .42, .39), .85, .16); q = MB(); G = 1.5; D = 16
    for sg in (-1, 1):
        x = lambda a, b: ((sg*(G/2+a)+sg*(G/2+b))/2, abs(b-a)); 
        for z0, z1, a in ((5.2, 34, 0), (2.4, 5.2, 1.7), (-2.2, 2.4, 0), (-4.4, -2.2, 1.2), (-34, -4.4, 0)): c, w = x(a, 26); q.box((c, D/2, (z0+z1)/2), (w, D, z1-z0+.001), cm)
    q.obj("Joint", 30, bevel=.10); rb_ = simple("EPDM", (.012, .012, .014), .42); q = MB()
    for sg in (-1, 1):
        c = sg*(G/2+.50); q.box((c, D/2-.3, 3.8), (2.4, D+.6, 2.7), rb_)
    q.obj("Gasket", bevel=.35); hm, t, out = new_mat("Hydro"); P_ = t.n('ShaderNodeTexCoord').outputs['Object']; t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.01, .20, .62), 'Roughness': .28, 'Coat Weight': .4, 'Normal': t.n('ShaderNodeBump', {'Height': t.noise(P_, .8, 4), 'Strength': .15, 'Distance': .1})})); q = MB(); n = 28; A = np.linspace(0, math.tau, n, endpoint=False); sup = lambda v: math.copysign(abs(v)**.55, v); q.add([(sup(math.cos(a)), y, sup(math.sin(a))) for y in (-.35, D) for a in A], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(n, 2*n))], hm, True); hy = q.obj("Hydro", 50)
    wm, t, out = new_mat("Seep"); P_ = t.n('ShaderNodeNewGeometry').outputs['Position']; tt = t.n('ShaderNodeValue'); tt.name = 'T'; mv = t.n('ShaderNodeVectorMath', {0: P_, 1: t.n('ShaderNodeCombineXYZ', {2: t.math('MULTIPLY', tt.outputs[0], 5.)})}); w = t.noise(mv, .7, 4, .6, 1.); t.set(out.inputs[0], t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.015, .22, .28), 'Roughness': .04, 'IOR': 1.33, 'Normal': t.n('ShaderNodeBump', {'Height': w, 'Strength': .5, 'Distance': .25})}), 1: t.n('ShaderNodeEmission', {0: t.mix(t.ramp(w, .4, .7), (.0, .10, .14), (.08, .50, .56)), 1: .55})})); q = MB(); q.box((0, D/2-.25, .5), (1, D+.1, 1), wm); wa = q.obj("Seep", bevel=.04); q = MB(); q.box((0, D/2-.1, 35.2), (54, D+.4, 2.6), wm); q.obj("Above", bevel=.1); clock(s, wm)
    r = R(4); dm = MB(); dr = []
    for i in range(14): q = MB(); a = r.uniform(.10, .24); q.lathe([(.01, -a), (a*.85, -a*.5), (a, 0), (a*.6, a*.8), (.01, a*1.5)], (0, 0, 0), 'z', wm, 12); dr.append((q.obj("Drop"), r.uniform(.9, 2.3), r.uniform(-.4, .4), r.uniform(-.25, .4)))
    def tick(t):
        zt = 34.; zb = lerpk([(0, 30), (.55, 5.2), (1.0, 5.0), (1.5, -.2), (2.0, -3.2)], t); zb = max(zb, -1.98) if t > 1.6 else zb; gap = G if zb > 5.05 else G*.55; wa.location = (0, 0, zb); wa.scale = (G-.05, 1, zt-zb); k = ss(1.9, 3.7, t); half = lerpk([(0, .62), (1, 1.94)], k)*(1+.02*math.sin(9*t)*math.exp(-2*max(t-3.7, 0)))
        hy.scale = (half, 1, 1.02+.42*k); hy.location = (G/2+1.2-half, 0, -3.3)
        for o, t0, x, y in dr: u = t-t0; o.hide_render = not 0 < u < .9 or t0 > 2.9; o.location = (x, .2+y, -4.9-60*u*u)
    s.ticks.append(tick); light('AREA', 26000, (1, .86, .68), (-34, -44, 34), (0, 0, 0), size=18); light('AREA', 14000, (.45, .75, 1), (40, -34, -6), (0, 0, 0), size=16)
    s.camera([(0, (7, -50, 13)), (1.6, (3.5, -34, 3.)), (3.8, (1.5, -25, -1.6)), (5.4, (1.2, -27, -1.))], [(0, (0, 0, 9)), (1.6, (0, 0, 1.)), (3.8, (0, 0, -1.4)), (5.4, (0, 0, -.6))], 36); return s

def s6():
    """Rachna breaks through on the far bank."""
    s = begin("s6", 6.3, 1.2, (.5, .36, .22), 14, 90, .12); sky(-112, .6); light('SUN', 3., (1., .74, .48), (3, -22, 20), (0, 0, 0), angle=.04); r = R(8); c = concrete("Wall", (.35, .33, .30)); st = worn("Strut", (.42, .12, .03), .5, .3, .5, .6); q = MB(); Rr = 3.55; Z = 4.1
    n = 64; A = np.linspace(0, math.tau, n+1)[:-1]; box = [(max(-9, min(9, 14*math.cos(a))), 0, max(0, min(17, Z+14*math.sin(a)))) for a in A]; ci = [(Rr*math.cos(a), 0, Z+Rr*math.sin(a)) for a in A]; q.add(ci+box, [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)], c); q.add([(p[0], y, p[2]) for y in (0, 1.4) for p in ci], [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)], c)
    for sg in (-1, 1): q.box((sg*9.6, -10, 8.5), (1.2, 22, 17), c)
    q.box((0, -10, -.3), (24, 24, .6), c); q.box((0, -.4, 10.8), (18, .8, 1.), st); q.box((0, -.4, 15.5), (18, .8, 1.), st); [q.tube([(sg*(Rr+.55), -.05, .3), (sg*(Rr+.55), -.05, 8)], .12, st, 10) for sg in (-1, 1)]; q.obj("Wall", 30); so = soil_mat("SoilPlug")
    T, hd = tbm(3.25, 9.5, "A", os.path.join(HERE, "blender", "rachna.png")); T.rotation_euler.z = -math.pi/2; tb = 1.25; PC = []; rad = [0, .9, 1.8, 2.7, Rr]
    for i in range(4):
        m = [6, 13, 21, 30][i]; ph = r.random()
        for k in range(m):
            a0, a1 = (k+ph)*math.tau/m, (k+1+ph)*math.tau/m; V = []; j0, j1 = r.uniform(-.10, .10, 2)
            for y in (.0, .85):
                for ra, a in ((rad[i], a0), (rad[i+1], a0), (rad[i+1], (a0+a1)/2), (rad[i+1], a1), (rad[i], a1)): V.append((ra*math.cos(a), y, ra*math.sin(a)))
            V = np.array(V); cc = V.mean(0); q = MB(); q.add(V-cc, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)]+[(j, (j+1) % 5, 5+(j+1) % 5, 5+j) for j in range(5)], c if r.random() < .55 else so); o = q.obj("Chunk", 30, bevel=.05); PC.append((o, cc+[0, 0, Z], tb+.10*i+r.uniform(0, .6), r.uniform(.8, 4.4), r.normal(0, 1, 3), r.uniform(.3, .7)))
    def tick(t):
        y = lerpk([(0, 1.6), (tb, .95), (2.4, -.6), (6.3, -5.6)], t); T.location = (0, y, Z); hd.rotation_euler.x = 1.5*t
        for o, c0, t0, v, w, rs in PC:
            u = max(t-t0, 0); sh = .02*r.normal() if 0 < t-t0+.8 and u == 0 else 0; vx = c0[0]*.35+w[0]*.5; z = c0[2]+.6*u-4.9*u*u; uf = u
            if z < rs*.5: uf = (.6+math.sqrt(.36+19.6*(c0[2]-rs*.5)))/9.8; z = rs*.5; e = 1-math.exp(-3*(u-uf)); o.location = (c0[0]+vx*uf+vx*.12*e, c0[1]-v*uf-v*.18*e-max(0, -(y+3.4)-2.2)*.0, z)
            else: o.location = (c0[0]+vx*u, c0[1]-v*u, z)
            o.rotation_euler = tuple(w*2.2*min(u, uf+.05))
    s.ticks.append(tick); [inst(worker(i, k), (x, y, 0), (0, 0, a)) for i, (x, y, a, k) in enumerate(((-6.6, -7.6, .9, 'up'), (-7.3, -9.0, .7, 'one'), (6.9, -8.2, -.8, 'up'), (7.6, -6.6, -1.1, 'up'), (-5.6, -10., .5, 'one')))]
    light('AREA', 1500, (1, .82, .6), (-7, -16, 9), (0, 0, 4), size=5); light('AREA', 700, (.55, .78, 1), (8, -14, 6), (0, 0, 4), size=4)
    def f(rgb, z, cam, t):
        q = R(5); n = 2600; b = tb-.15+q.random(n)**1.6*1.9; ta = t-b; a = q.random(n)*6.283; rr = Rr*np.sqrt(q.random(n)); P = np.stack([rr*np.cos(a)*(1+.35*np.maximum(ta, 0)), -.2-q.uniform(.6, 3.2, n)*(1-np.exp(-1.2*np.maximum(ta, 0))), Z+rr*np.sin(a)-.55*np.maximum(ta, 0)], 1); g = (ta > 0) & (P[:, 2] > .05); rd = q.uniform(.15, .5, n)*(1+.9*np.maximum(ta, 0)); al = .05*np.clip(ta/.12, 0, 1)*np.clip(1-ta/3.2, 0, 1); return fx.splat(rgb, z, cam, P[g], rd[g], (.55, .42, .29), al[g])
    s.fx.append(f); s.camera([(0, (-2.8, -17.5, 2.6)), (1.4, (-2.2, -16, 2.5)), (6.3, (-6.0, -15.5, 3.6))], [(0, (0, 0, 4.6)), (1.4, (0, 0, 4.6)), (6.3, (-.4, -2., 4.4))], 27); return s

def street(n=5, gap=6.2, seed=0, skip=()):
    L = []
    for sd in (0, 1):
        x = -14.
        for i in range(n):
            k = i*2+sd+seed; w = 6.4+(k*7 % 3)*.8; o = house(k, w, 9, 3+(k % 3 == 1), "H%d_" % sd); L.append((o, sd, i, w)); o.location = ((x+w/2), gap/2, 0) if sd == 0 else (0, 0, 0)
            x += w+.05
    return L
def s7a():
    """Under the old town: the cutter meets hidden water."""
    s = begin("s7a", 6.6, 1.05, start=60, dist=500, gain=.2); sky(-112, .55); light('SUN', 3.2, (1., .74, .50), (-8, -22, 12), (0, 0, 0), angle=.03); ax, az = 6.2, -11.2; so = soil_mat("SoilP", ((ax+4.2, az-.2), (5.2, 3.4))); tt = so.node_tree.nodes['T']; q = MB(); X = np.arange(-60, 61, 1.); n = len(X); Rt = 3.3
    face = lambda rows: q.add([(x, 0, z) for z in rows for x in X], [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)], so); face([-.5, -4, az+Rt]); face([az-Rt, -24, -50])
    A = np.radians(np.linspace(-90, 90, 19)); V = [(x, Rt*math.cos(a), az+Rt*math.sin(a)) for x in (-60, 60) for a in A]; q.add(V, [(j, j+1, 20+j, 19+j) for j in range(18)], so); q.obj("Soil", 40); q = MB(); q.add([(3, 0, az-Rt), (60, 0, az-Rt), (60, 0, az+Rt), (3, 0, az+Rt)], [(0, 1, 2, 3)], so); plug = q.obj("Uncut"); m = concrete("Road", (.16, .15, .14)); q = MB(); q.box((0, 40, -.25), (120, 80, .5), m); q.obj("Road")
    x = -26.
    for k in range(9): w = 6.2+(k*5 % 3)*.7; o = house(k+1, w, 9, 3+(k % 4 == 1)); o.location = (x+w/2, 1.6, 0); x += w+.05
    T, hd = tbm(3.2, 9.5, "C", None, (.68, .70, .70), (.55, .06, .04)); [setattr(o.location, 'z', az) for o in rings(-60, -9.8, -90, 90, services=False)]; q = MB(); lm = glow("Work", (1, .74, .42), 24); [q.box((x, 1.5, az+2.1), (.9, .1, .1), lm) for x in np.arange(-40, -10, 3)]; q.obj("Lamps"); hit = 3.3
    def tick(t): e = min(t, hit); xx = 1.0+1.45*e+.05*math.sin(40*t)*(hit < t < hit+1.2); T.location = (xx, 0, az); plug.location.x = xx-3+.25; hd.rotation_euler.x = 1.6*e+(.25*(1-math.exp(-3*max(t-hit, 0)))); tt.outputs[0].default_value = t*(1 if t < hit else 2.5)
    s.ticks.append(tick)
    def f(rgb, z, cam, t):
        u = t-hit
        if u <= 0: return rgb
        q = R(3); n = 9000; b = q.random(n)*3.6; ta = u-b; a = q.uniform(-1.2, 1.2, n); v = q.uniform(2, 9, n); rr = q.uniform(-1, 1, n)*3.0; e = np.maximum(ta, 0); x0 = 1+1.45*hit+.3; P = np.stack([x0-v*e*np.cos(a)*.8+q.normal(0, .15, n), -.5-q.uniform(.2, 3.4, n)*np.minimum(e*2.2, 1), az+rr+v*np.sin(a)*e*.55-4.9*e*e], 1); g = (ta > 0) & (ta < 1.6) & (P[:, 2] > az-Rt-6); rgb = fx.splat(rgb, z*0+1e3, cam, P[g], q.uniform(.02, .12, n)[g]*(1+1.5*e[g]), (.30, .66, .72), (.50*np.clip(1.4-ta, 0, 1))[g]); q = R(6); n = 1500; b = q.random(n)*3; ta = u-b; e = np.maximum(ta, 0); P = np.stack([x0-e*q.uniform(.5, 4, n), -.6-q.uniform(0, 2.6, n), az+q.uniform(-3, 3, n)-e*.6], 1); g = ta > 0; return fx.splat(rgb, z*0+1e3, cam, P[g], (.35+.7*e)[g], (.42, .60, .60), (.03*np.clip(1-ta/2.5, 0, 1))[g])
    s.fx.append(f); s.camera([(0, (-6, -40, -1)), (2.4, (0, -34, -5)), (3.4, (3.4, -20, -10.2)), (6.6, (3.0, -23, -9.6))], [(0, (-2, 0, -2.6)), (2.4, (2, 0, -6.4)), (3.4, (4.2, 0, -11)), (6.6, (3.0, 0, -9.8))], 29); return s
def s7b():
    """The empty lane sinks and two houses go down into the dust."""
    s = begin("s7b", 6.1, 1.1, (.5, .34, .2), 12, 110, .22); sky(-112, .6); light('SUN', 3., (1., .70, .44), (-7, -9, 11), (0, 0, 0), angle=.04); r = R(6); L = []; 
    for sd in (-1, 1):
        y = -6.
        for i in range(7): k = i*2+(sd > 0)+3; w = 6.2+(k*5 % 3)*.7; o = house(k, w, 9, 3+(k % 3 == 1)); o.rotation_euler.z = -sd*math.pi/2; o.location = (sd*4.1, y+w/2, 0); L.append((o, sd, y+w/2)); y += w+.06
    b = PH+"/cobblestone_floor_08/"; m, t, out = new_mat("Lane"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.5,)*3}); h = t.img(b+"Displacement.jpg", v, True).outputs[0]; at = t.n('ShaderNodeAttribute', attribute_name="hole").outputs[2]; t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(at, t.mix(.5, t.img(b+"Diffuse.jpg", v).outputs[0], (.32, .28, .24), 'MULTIPLY'), (.05, .035, .025)), 'Roughness': .8, 'Normal': t.n('ShaderNodeBump', {'Height': h, 'Strength': .8, 'Distance': .04})}))
    X, Y = np.linspace(-14, 14, 141), np.linspace(-14, 46, 301); gx, gy = np.meshgrid(X, Y); nx, ny = 141, 301; q = MB(); q.add(np.stack([gx.ravel(), gy.ravel(), 0*gx.ravel()], 1), [(i*nx+j, i*nx+j+1, (i+1)*nx+j+1, (i+1)*nx+j) for i in range(ny-1) for j in range(nx-1)], m, True); g = q.obj("Lane", 40); at_ = g.data.attributes.new("hole", 'FLOAT', 'POINT'); C = (2.4, 10.); ang = np.arctan2(gy-C[1], gx-C[0]); d = np.hypot((gx-C[0])/1.25, gy-C[1])+.55*np.sin(ang*3+1)+.3*np.sin(ang*7)+.14*np.sin(ang*17+2); base = r.normal(0, 1, gx.shape); import cv2; base = cv2.GaussianBlur(base, (0, 0), 2.); base /= base.std()
    ir = simple("Post", (.02, .04, .04), .5, .5); q = MB(); [q.tube([(sd*2.7, y, 0), (sd*2.7, y, 5.6), (sd*2.2, y, 6)], .06, ir, 8) for sd, y in ((-1, 3), (1, 19), (-1, 26))]; [q.tube([(-2.4+4.8*u, y0+(y1-y0)*u, 5.7-.9*math.sin(math.pi*u)+dz) for u in np.linspace(0, 1, 12)], .012, ir, 5) for y0, y1, dz in ((3, 19, 0), (3, 18.6, .15), (26, 19, .1), (0, 6, 1.2), (24, 30, 1.))]; q.obj("Wires")
    F = [(o, sd, y) for o, sd, y in L if sd > 0 and 4 < y < 16.5]; base0 = {o.name: np.array(o.location) for o, _, _ in F}; nb = [(o, y) for o, sd, y in L if sd < 0 and 6 < y < 16]; T0 = [2.0, 2.7, 3.2]
    def tick(t):
        k = ss(.5, 3.6, t); rad = .4+5.6*k; z = -7.5*k*np.clip((rad-d)/1.1, 0, 1)**1.2; edge = -.5*k*np.exp(-np.maximum(d-rad, 0)/2.2); z = z+edge+.05*base*np.clip((rad+3-d)/3, 0, 1)*k*3; co = np.stack([gx.ravel(), gy.ravel(), z.ravel()], 1); g.data.vertices.foreach_set("co", co.ravel().astype(np.float32)); at_.data.foreach_set("value", np.clip(-z/1.2-.25, 0, 1).ravel().astype(np.float32)); g.data.update()
        for i, (o, sd, y) in enumerate(F): u = max(t-T0[i], 0); a = min(.30*u*u, .85); q = base0[o.name]; o.location = (q[0]-.7*a, q[1]+(10-y)*.12*a, q[2]-min(3.0*u*u, 22)); o.rotation_euler = (a*.42, (-1)**i*.16*min(a*2, 1), -math.pi/2)
        for o, y in nb: o.rotation_euler = (.025*k, 0, math.pi/2); o.location.z = -.18*k
    s.ticks.append(tick)
    def f(rgb, z, cam, t):
        q = R(7); n = 5200; b = .9+q.random(n)**.8*4.; ta = t-b; e = np.maximum(ta, 0); a = q.random(n)*6.283; rr = 5.2*np.sqrt(q.random(n)); ex = 1-np.exp(-1.1*e); P = np.stack([C[0]+rr*np.cos(a)+np.cos(a)*3.6*ex-1.2*ex, C[1]+rr*np.sin(a)+np.sin(a)*3.*ex-2.6*ex, -.8+q.random(n)*2+q.uniform(.8, 6.5, n)*ex*np.clip((b-.9)/1.6, .15, 1)], 1); g = ta > 0; P[:, 0] = np.clip(P[:, 0], -4., 9); al = .020*np.clip(ta/.2, 0, 1)*np.clip(1-ta/4.2, 0, 1)*np.clip((b-.5)/1.8, .2, 1); return fx.splat(rgb, z, cam, P[g], (q.uniform(.3, .8, n)*(1+.8*e))[g], (.50, .37, .25), al[g])
    s.fx.append(f); s.camera([(0, (-1.6, -8.5, 2.0)), (2.2, (-1.8, -7.6, 2.6)), (6.1, (-2.2, -8.6, 4.4))], [(0, (.6, 10, 4.6)), (2.2, (.9, 10, 3.8)), (6.1, (1., 10, 3.6))], 23); return s

def s8a():
    """First passenger train under the river, blue light on the lining."""
    s = begin("s8a", 3.5, 1.5, (.1, .25, .4), 20, 120, .12); sky(0, .012); rings(-140, 8, lcol=(.10, .42, 1.), le=26, lights=5.6); tr = inst(train(3), (0, 0, -1.57)); L = [light('SPOT', 2600, (1, .93, .8), (0, y, 0), (5, y, -.9), spot_size=.9, spot_blend=.9, shadow_soft_size=.15) for y in (-.85, .85)]
    def tick(t): x = -95+29*t; tr.location.x = x; [setattr(l, 'location', (x+.3, y, .22)) or setattr(l, 'rotation_euler', (Vector((1, 0, -.10))).to_track_quat('-Z', 'Y').to_euler()) for l, y in zip(L, (-.85, .85))]
    s.ticks.append(tick); s.camera([(0, (6.6, -1.55, -.5)), (3.5, (6.6, -1.75, -.35))], [(0, (-20, .1, .1)), (3.5, (-20, .5, .2))], 25); return s
def s8b():
    """Inside the train: ordinary passengers, blue tunnel light streaming past."""
    s = begin("s8b", 3.95, 1.45, (.3, .4, .5), 30, 300, .03); import people; sky(0, .05); col = train(2, logo=False); inst(col, (0, 0, 0)); P = people.append(["reader", "student", "lawyer", "shopper", "dancer", "nurse"]); r = R(3); N = []; [light('AREA', 26, (1, .94, .86), (x, 0, 3.12), (x, 0, 0), size=.8) for x in (-3.5, -7, -11, -15)]
    B = {}
    for n, o in P.items(): V = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); B[n] = (V[:, 2].min(), V[:, 2].max())
    names = list(P); slots = [(-6.0, .72, -110), (-5.9, -.62, 70), (-6.9, .15, -60), (-7.9, .66, 200), (-8.5, -.55, -100), (-9.6, .5, -80), (-10.4, -.3, 60), (-11.6, .4, -90), (-12.6, -.5, -90), (-13.7, .2, -90), (-14.8, -.2, 90), (-16., .4, -90)]
    for i, (x, y, a) in enumerate(slots):
        n = names[(i*5+1) % len(names)]; lo, hi = B[n]; o = link(bpy.data.objects.new("rider", P[n].data)); k = min(1, 1.92/(hi-lo)); o.scale = (k,)*3; o.location = (x, y, 1.085-lo*k); o.rotation_euler = (0, 0, math.radians(a)); N.append((o, math.radians(a), r.random()*6))
    for o in P.values():
        for c in list(o.users_collection): c.objects.unlink(o)
    bl = glow("Streak", (.08, .40, 1.), 14); cn = concrete("Lining", (.12, .13, .14)); q = MB(); [q.box((x, sd*2.45, 2.75), (3.2, .06, .22), bl) for x in np.arange(-90, 240, 7.) for sd in (-1, 1)]; [q.box((x, sd*2.6, 2.4), (.10, .1, 3), simple("JointD", (.02, .02, .02))) for x in np.arange(-90, 240, 1.4) for sd in (-1, 1)]; st = q.obj("Streaks"); q = MB(); [q.box((60, sd*2.75, 2.2), (400, .1, 5), cn) for sd in (-1, 1)]; q.obj("LiningWall"); bw = [light('AREA', 0, (.1, .45, 1.), (x, sd*1.9, 2.8), (x, 0, 2), size=1.2) for x in (-5, -8.5, -12.5) for sd in (-1, 1)]
    def tick(t):
        st.location.x = -22*t; [setattr(l.data, 'energy', 70*max(0, math.cos(2*math.pi*(22*t+l.location.x)/7))**4) for l in bw]
        for o, a, ph in N: o.rotation_euler = (.014*math.sin(2.3*t+ph*.2), .012*math.cos(1.9*t+ph*.2), a+.03*math.sin(.8*t+ph))
        for o in P.values(): o.data.shape_keys.key_blocks['alt'].value = .5+.5*math.sin(t*1.1+len(o.name))
    s.ticks.append(tick); s.camera(lambda t: np.array([-2.75-.22*t, -.12, 2.50])+[0, .01*math.sin(7*t), .008*math.sin(9*t)], lambda t: np.array([-12, .10, 2.32]), 22); return s
def s9():
    """Blue hour on the river; room for the logo."""
    s = begin("s9", 5.2, 1.25, (.10, .12, .22), 80, 900, .3); sky(-150, .13); w = bpy.context.scene.world.node_tree; q = NT(w); bg = [n for n in w.nodes if n.type == 'BACKGROUND'][0]; old = bg.inputs[0].links[0].from_socket; q.set(bg.inputs[0], q.mix(1., old, (.50, .62, 1.05), 'MULTIPLY')); light('SUN', .25, (.5, .65, 1), (-6, -9, 9), (0, 0, 0), angle=.1); wm = water_mat(deep=(.008, .022, .03), far=(.012, .025, .035)); q = MB(); q.add([(-4000, -3000, 0), (4000, -3000, 0), (4000, 6000, 0), (-4000, 6000, 0)], [(0, 1, 2, 3)], wm); q.obj("River"); howrah(60.); banks(s, True); fe = ferry(); F = [inst(fe, (-120, -200, .5), (0, 0, .4)), inst(nouka(0), (-150, -262, .1), (0, 0, .5))]; [bob(s, o, .5 if i == 0 else .1, lambda t, v=v: v*t, i) for i, (o, v) in enumerate(zip(F, (2., .3)))]
    [light('POINT', 9000, (1, .55, .2), (x, -20, 20), (x, 0, 0), shadow_soft_size=2.) for x in (-228, -120, 0, 120, 228)]; clock(s, wm); s.camera([(0, (-120, -310, 8)), (5.2, (-118, -300, 11))], [(0, (-172, 0, 62)), (5.2, (-172, 0, 64))], 22); return s

ORDER = "s1 s2a s2b s3 s4 s5a s5b s6 s7a s7b s8a s8b s9".split()
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shots"); ap.add_argument("--pct", type=int, default=150); ap.add_argument("--spp", type=int, default=10); ap.add_argument("--step", type=int, default=1); ap.add_argument("--frames"); ap.add_argument("--threads", type=int, default=0); ap.add_argument("--force", action='store_true'); ap.add_argument("--part", default="0/1"); ap.add_argument("--out", default=os.path.join(HERE, "renders", "frames")); a = ap.parse_args(); i, n = map(int, a.part.split("/"))
    for k in a.shots.split(","):
        T0 = time.time(); S = globals()[k](); print(f"BUILD {k} {time.time()-T0:.0f}s", flush=True)
        if not a.frames: a.frames = ",".join(str(f) for f in sorted(set(range(0, S.f1+1, a.step)) | {S.f1})[i::n])
        c = bpy.context.scene.cycles; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.sample_clamp_indirect = 3
        S.run(a); a.frames = None
