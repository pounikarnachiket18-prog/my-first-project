"""Drop's-eye shot: one drop dives through the reservoir, intake, pipe and open valve and lands on the turbine."""
import bpy, numpy as np, math
from mathutils import Vector
from mesh import *
from common import *
from scipy.interpolate import PchipInterpolator
T0, T1 = 46.7, 49.2
RI = PIPE_R - .06; X, Z = PIPE_X, PIPE_Z
# drop position keyed in time
_K = [(46.2, (-4.6, 7.4, 6.35)), (46.7, (-4.0, 6.2, 6.0)), (47.05, (-3.0, 4.6, 4.3)), (47.35, (-2.2, 3.0, 2.3)), (47.6, (X, 1.5, Z)), (48.42, (X, -6.6, Z)), (48.78, (X, -9.0, Z)), (49.0, (X, -11.12, Z - .03)), (49.6, (X, -11.12, Z - .03))]
_t = [k[0] for k in _K]; _g = np.arange(46.2, 49.6, 1 / 240.)
from scipy.ndimage import gaussian_filter1d
_P = gaussian_filter1d(PchipInterpolator(_t, np.array([k[1] for k in _K]))(_g), 9, axis=0, mode='nearest')
def drop(t): return np.array([np.interp(t, _g, _P[:, i]) for i in range(3)])
def ride_cam(t):
    """camera trails the drop on its own path and slows down before the wheel"""
    lag = .13 + .10 * float(ss(47.5, 47.1, t)); p = drop(t - lag); d = drop(t)
    p[1] = max(p[1], -9.35 + .35 * float(ss(49.2, 48.9, t))); inside = float(ss(2.6, 1.2, p[1])); off = lerp(np.array([-.35, .55, .42]), np.array([.0, .15, .13]), inside)
    a = d + (drop(t + .10) - d) * .8 + np.array([0, -.35, .02]); a = lerp(a, np.array([X, -11.6, 2.05]), .75 * float(ss(-7.4, -10.4, d[1])))
    return p + off, a
def inside_mat():
    s = Sh('pipein'); p = s.pos(); sx = s.n('ShaderNodeSeparateXYZ', {0: p}); y = sx.outputs[1]
    st = s.noise(s.scale(p, (3.5, .25, 3.5)), 1.4, 3, .6); c = s.mix(s.smooth(st, .35, .7), (.035, .20, .27), (.10, .40, .46))
    f = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('ADD', s.math('MULTIPLY', y, 1.0), .25)), .5)); c = s.mix(s.smooth(f, .045, .02), c, (.012, .055, .075)); c = s.mix(s.math('MULTIPLY', s.smooth(f, .085, .06), s.smooth(f, .045, .06)), c, (.35, .72, .75))
    tm = s.attr('tm', 'Fac'); w = s.noise(s.scale(p, (7, .9, 7)), 1., 2, .6); c = s.mix(s.math('MULTIPLY', s.smooth(w, .56, .72), .5), c, (.40, .82, .85))
    nb = s.bump(st, .4, .03); sh = s.n('ShaderNodeAddShader', {0: s.bsdf(c, .35, nrm=nb), 1: s.n('ShaderNodeEmission', {0: c, 1: .30}).outputs[0]}).outputs[0]
    return s.out(sh)
def drop_mat():
    """stylised clear drop: see-through heart, deep-blue body, bright rim and a crisp sky highlight"""
    s = Sh('hero'); lw = s.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; N = s.n('ShaderNodeVectorTransform', {0: s.n('ShaderNodeNewGeometry').outputs['Normal']}, vector_type='NORMAL', convert_from='WORLD', convert_to='CAMERA').outputs[0]
    dt = lambda v: s.n('ShaderNodeVectorMath', {0: N, 1: tuple(np.array(v) / np.linalg.norm(v))}, operation='DOT_PRODUCT').outputs['Value']
    up = dt((.1, -1., -.55)); hi = s.smooth(dt((-.45, .62, -.75)), .955, .975); hi2 = s.smooth(dt((.42, -.55, -.75)), .90, .99); rim = s.smooth(lw, .55, .93)
    c = s.mix(s.smooth(up, -.2, 1.), (.02, .22, .40), (.35, .88, .98)); c = s.mix(rim, c, (.80, .97, 1.)); c = s.mix(s.math('MULTIPLY', hi2, .5), c, (.8, 1, 1)); c = s.mix(hi, c, (1.7, 1.7, 1.7))
    al = s.math('ADD', .42, s.math('MULTIPLY', rim, .5)); al = s.math('MAXIMUM', al, hi)
    return s.out(s.n('ShaderNodeMixShader', {0: al, 1: s.n('ShaderNodeBsdfTransparent', {0: (.80, .97, 1, 1)}).outputs[0], 2: s.n('ShaderNodeEmission', {0: c, 1: 1.}).outputs[0]}).outputs[0], haze=False)
def shaft_mat():
    s = Sh('shaft'); a = s.n('ShaderNodeSeparateXYZ', {0: s.attr('uvw', 'Vector')}); u, v, k = a.outputs[0], a.outputs[1], a.outputs[2]
    e = s.math('MULTIPLY', s.math('MULTIPLY', s.smooth(s.math('ABSOLUTE', u), 1., 0.), s.math('SUBTRACT', 1., v)), s.math('MULTIPLY', s.math('MULTIPLY', k, .17), s.smooth(s.n('ShaderNodeCameraData').outputs['View Distance'], .9, 3.4)))
    return s.out(s.n('ShaderNodeMixShader', {0: e, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (.55, .95, 1., 1), 1: 1.}).outputs[0]}).outputs[0], haze=False)

class Ride:
    def __init__(w, W, M):
        w.W = W; M['pipein'] = inside_mat(); M['hero'] = drop_mat(); mb = MB()
        # bore from the intake to the nozzle tip, seen from inside; the gate seat is a bronze ring with the raised gate above it
        mb.lathe((X, 1.9, Z), (X, -9, Z), [(0, RI + .30), (.10, RI + .16), (.25, RI + .06), (.45, RI), (9.2, RI)], M['pipein'], 48, False)
        mb.lathe((X, -7.3, Z), (X, -9, Z), [(0, RI), (.10, RI + .05), (.42, RI + .05), (.52, RI), (.80, RI)], M['pipein'], 48, False)
        for yy in (-7.36, -7.66): mb.lathe((X, yy, Z), (X, -20, Z), [(0, RI + .01), (0, RI - .035), (.07, RI - .035), (.07, RI + .01)], M['bronze'], 48, False)
        mb.lathe((X, -8.1, Z), (X, -9.5, Z), [(0, RI), (.35, RI - .01), (.8, .30), (.86, .285)], M['pipein'], 48, False); w.bore = mb.obj('rbore')
        mb = MB(); V = []; n = 24
        for yy in (-7.50, -7.60): V += [(X + (RI + .03) * math.cos(a), yy, Z + (RI + .03) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        mb.add(V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], M['steel']); w.gate = mb.obj('rgate')
        mb = MB(); mb.lathe((X, 1.02, Z), (X, 3, Z), [(0, 1.05), (.9, 1.05), (.98, .98), (.98, RI + .28)], M['steel'], 48, False)
        for k in (-.74, -.35, .35, .74): mb.cyl((X + k, 2.02, Z - .85), (X + k, 2.02, Z + .85), .028, M['steel_dark'], 8)
        w.mouth = mb.obj('rmouth')
        # upstream block of the second lift, with the opening for the pipe
        mb = MB(); xl, xr, y0 = -13.5, 10., con_toe(1); h = RI + .10
        for a, b in ((xl, X - h), (X + h, xr)): mb.box(((a + b) / 2, (y0 + 1) / 2, 1.5), (b - a, 1 - y0, 1.), M['concrete'])
        for a, b in ((1.0, max(Z - h, 1.001)), (min(Z + h, 1.999), 2.)): mb.box((X, (y0 + 1) / 2, (a + b) / 2), (2 * h, 1 - y0, b - a), M['concrete'])
        mb.obj('rwall')
        M['shaft'] = shaft_mat(); q = np.random.RandomState(8); V = []; U = []
        for i in range(12):
            x, y = q.uniform(-6.5, 1), q.uniform(1.6, 5.4); wd = q.uniform(.12, .42); d_ = np.array([1.5, -.6, -6.5]); 
            for v in (0, 1):
                for u in (-1, 0, 1): V.append(np.array([x + u * wd * (1 + v), y + .25 * u, 6.72]) + d_ * v); U.append((u, v, q.uniform(.6, 1) if u == -1 and v == 0 else .8))
        F = [f for i in range(12) for f in ((6 * i, 6 * i + 1, 6 * i + 4, 6 * i + 3), (6 * i + 1, 6 * i + 2, 6 * i + 5, 6 * i + 4))]; w.sh = raw_mesh('shafts', V, F, M['shaft'], False, {'uvw': (U, 'FLOAT_VECTOR')}); w.sh.visible_shadow = False
        # hero drop: teardrop along +y (tail trails)
        mb = MB(); u = np.linspace(-1, 1, 17); r = np.sqrt(np.maximum(1 - u * u, 0)) * (1 - .32 * np.maximum(u, 0)) ; mb.tube([(0, k * (1.0 if k < 0 else 1.55), 0) for k in u], np.maximum(r, .003), M['hero'], 24); w.drop = mb.obj('hero')
        q = np.random.RandomState(5); w.nb = 520; w.q = q.rand(w.nb, 5); 
        import bmesh; bm = bmesh.new(); bm.from_mesh(W.wat.data)       # open the water sheet where the pipe passes through it (vertex order is kept)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(abs(v.co.x - X) < 1.15 and -6.6 < v.co.y < 2.1 for v in f.verts)], context='FACES_ONLY'); nv = len(W.wat.data.vertices); bm.to_mesh(W.wat.data); assert len(W.wat.data.vertices) == nv; bm.free()
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); w.bv = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); m = len(w.bv); bm.free()
        w.bub = raw_mesh('bub', np.zeros((w.nb * m, 3)), (F[None] + np.arange(w.nb)[:, None, None] * m).reshape(-1, 3), M['drops'], True)
        l = bpy.data.lights.new('rl', 'POINT'); l.color = (.75, .95, 1); l.shadow_soft_size = .3; w.li = bpy.data.objects.new('rl', l); W.sc.collection.objects.link(w.li)
    def update(w, t):
        W = w.W; d = drop(t); c, a = ride_cam(t); p = W.pp
        for n in ('valve', 'pipe', 'wheel', 'stem', 'saddle', 'nozzle', 'collar'): p[n].hide_render = bool(c[1] < 1.9 or n in ('valve', 'pipe'))
        W.layers[1].hide_render = True
        W.jet.hide_render = True; w.sh.hide_render = bool(c[1] < 1.); k = float(ss(49.0, 49.08, t)); op = float(ss(*VALVE_OPEN, t)); w.gate.location.z = max(.10 + op * 1.05, .1)
        v = drop(t + .02) - drop(t - .02); s = float(np.linalg.norm(v)) / .04; f = Vector(-v if s > .2 else (0, 1, 0)).normalized(); w.drop.rotation_euler = f.to_track_quat('Y', 'Z').to_euler(); st = 1 + min(s * .018, .30); R_ = .078; wob = .05 * math.sin(17 * t)
        w.drop.location = d; w.drop.scale = (R_ * (1 + wob) / st**.5, R_ * st * (1 - k), R_ * (1 - wob) / st**.5); w.drop.hide_render = bool(k > .95)
        # bubbles and companion droplets: static cloud in the water, streaming with us in the pipe, spray after the nozzle
        q = w.q; P = np.zeros((w.nb, 3)); s_ = np.zeros(w.nb); n1 = 170; n2 = 330
        u = (q[:n1, 0] * 6 - 3); P[:n1] = np.stack([-3.2 + u, 1.6 + 6.5 * q[:n1, 1], 1 + 5.4 * ((q[:n1, 2] + .06 * (t - T0)) % 1)], 1); s_[:n1] = .006 + .022 * q[:n1, 3]**3
        i = slice(n1, n2); yy = 1.5 - ((q[i, 1] * 10.2 + 7.6 * (t - 46.5)) % 10.2); an = 6.28 * q[i, 0] + .5 * yy; rr = .16 + .25 * q[i, 2]; P[i] = np.stack([X + rr * np.cos(an), yy, Z + rr * np.sin(an)], 1); s_[i] = (.004 + .011 * q[i, 3]**2) * (rr < RI - .02) * (yy > -8.3)
        i = slice(n2, None); ex = 48.70 + .30 * q[i, 1]; dt = np.maximum(t - ex, 0); vy = 9.6 + 1.2 * (q[i, 2] - .5); y0 = -9 - vy * dt; hit = y0 < -11.05; th = np.where(hit, (-11.05 - y0) / vy, 0.); an = 6.28 * q[i, 0]; rr = .10 + .16 * q[i, 3]
        P[i] = np.stack([X + rr * np.cos(an) + th * 5 * np.cos(an), np.where(hit, -11.05 + th * 2.6 * q[i, 4], y0), Z + rr * np.sin(an) + th * 4.5 * np.sin(an) - 4.9 * th * th], 1); s_[i] = (.006 + .022 * q[i, 4]**2) * (dt > 0)
        near = np.linalg.norm(P - c, axis=1); s_ = s_ * np.clip((near - .55) / .5, 0, 1); w.bub.data.vertices.foreach_set('co', (P[:, None] + w.bv[None] * s_[:, None, None]).astype(np.float32).ravel()); w.bub.data.update()
        w.li.location = d + np.array([.1, .55, .28]); w.li.data.energy = 7 * float(ss(2.2, .8, c[1]) * ss(-8.9, -8.0, c[1]))
        i_ = float(ss(3.2, .5, c[1])); o_ = float(ss(-8.4, -9.0, c[1]))
        if o_ >= 1: return set_haze(45, 900, (.50, .66, .84), 1.)
        set_haze(lerp(.8, .8, i_), lerp(lerp(13., 13., i_), 300., o_**3), tuple(lerp(np.array([.010, .20, .29]), np.array([.07, .36, .43]), i_)), 1.)
