"""The dramatic scenes: torch party in the tunnel, men hauling at the iron door, coins poured out, a living cobra, the storm"""
from kit import *
import human as H
from numpy.random import RandomState as RS
TAU = 2 * math.pi; ss = lambda x: x * x * (3 - 2 * x); cl = lambda x, a=0., b=1.: min(max((x - a) / (b - a), 0.), 1.); nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def folk():
    """cast materials: white mundus, plain head cloths, brown skin"""
    import people as PP; keep = dict(M); from materials import M as M2; PP.mats(); pal = [(.74, .70, .62), (.70, .60, .42), (.62, .62, .64), (.72, .66, .55)]; tb = [(.62, .10, .03), (.72, .66, .54), (.60, .36, .08), (.30, .06, .04)]
    for i in range(4):
        for k, c in ((f'cloth{i}', pal[i]), (f'turban{i}', tb[i])):
            for n in M2[k].node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': [M2[k].node_tree.links.remove(l) for l in list(n.inputs['Base Color'].links)]; n.inputs['Base Color'].default_value = (*c, 1)
        m = M2.get(f'skin{i}')
        for n in list(m.node_tree.nodes if m else ()):
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0; n.inputs['Roughness'].default_value = .42; l = n.inputs['Base Color'].links[0].from_socket; g = m.node_tree.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1; g.inputs[7].default_value = (.66, .54, .44, 1); m.node_tree.links.new(l, g.inputs[6]); m.node_tree.links.new(g.outputs[2], n.inputs['Base Color'])
    M.update({k: v for k, v in M2.items() if k not in keep}); M.update(keep); return PP
class Man:
    """one person whose pose is computed for every frame; p(i): pose for phase i of n"""
    def __init__(s, PP, look, p, cloth, n): s.l, s.p, s.C, s.n = look, p, cloth, n; s.b = H.man(look); s.mo = None; P = s.parts(0); s.me = PP.mesh(f'm{look}', P); s.nv = len(s.me.vertices); s.o = bpy.data.objects.new('man', s.me); bpy.context.scene.collection.objects.link(s.o)
    def parts(s, i):
        b = s.b; C, F = s.C; b.pose(**s.p(i)); k = b.od.index('head'); A = b.A[k].copy(); V = H.cyc(C, i % s.n); q = V - b.hipv; q = q * (1, 1, 0); V = V + nz(q) * .016 * np.clip((b.hipv[2] + .06 - V[:, 2:]) / .12, 0, 1); P = H.dress(b, s.l, .016, (V, F))
        if s.mo is None: s.mo = [(np.linalg.inv(np.vstack([A, [0, 0, 0, 1]])), q) for q in P if q[0] == 'hairm']
        for I, q in s.mo: v = np.c_[q[1], np.ones(len(q[1]))] @ I.T @ np.vstack([A, [0, 0, 0, 1]]).T; P = [r for r in P if r[0] != 'hairm'] + [('hairm', v[:, :3].astype(np.float32), *q[2:])]
        s.g = {k: b.grip[k][1].copy() for k in ('.R', '.L')}; return P
    def set(s, i, at, rz=0., sc=1.):
        V = np.concatenate([q[1] for q in s.parts(i)]); assert len(V) == s.nv, (len(V), s.nv); s.me.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.me.update(); s.o.location = at; s.o.rotation_euler = (0, 0, rz); s.o.scale = (sc,) * 3; c, q = math.cos(rz) * sc, math.sin(rz) * sc; s.w = {k: np.array([at[0] + c * v[0] - q * v[1], at[1] + q * v[0] + c * v[1], at[2] + sc * v[2]]) for k, v in s.g.items()}
def fmat():
    s = N('torchfire'); t = s.n('SeparateXYZ', {0: s.n('TexCoord', out=0)}, 2); w = s.n('LayerWeight', {'Blend': .35}, 1); c = s.mix(s.ramp(t, .0, .30), (1., .66, .16), (1., .40, .035)); e = s.n('Emission', {0: c, 1: s.n('MapRange', {0: t, 1: 0., 2: .32, 3: 13., 4: 5.5})}); s.out(s.n('MixShader', {0: s.ramp(w, .35, 1.), 1: e, 2: s.n('BsdfTransparent')}))
class Torch:
    """oil-cloth torch with a live flame"""
    def __init__(s, e=70.):
        import mesh as MS
        mb = MS.MB(); mb.cyl((0, 0, -.30), (0, 0, .40), .015, M['toolwood'], 12, .019); mb.lathe((0, 0, .36), (0, 0, .52), [(0, .022), (.02, .034), (.07, .040), (.13, .036), (.16, .012)], M['dark'], 18); s.o = mb.obj('torch'); s.r = RS(int(e) % 97 + len(bpy.data.objects)); s.k = s.r.uniform(0, 9); z = np.linspace(0, 1, 26); a = np.linspace(0, TAU, 25); s.z, s.a = z, a; s.fl = [grid('tf', np.zeros((26, 25, 3)), np.zeros((26, 25)), 'torchfire') for _ in range(4)]; s.l = light((0, 0, 0), e, .06, (1., .56, .25)); s.e = e
        for f in s.fl: f.visible_shadow = False; f.visible_diffuse = False
    def set(s, p, t, d=(0, 0, 1), v=0.):
        s.o.location = p; s.o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); top = np.array(p) + .47 * nz(np.array(d, float))
        for j, f in enumerate(s.fl):
            ph = s.k + j * 2.1; hh = (.34, .24, .20, .16)[j] * (1 + .22 * math.sin(t * 11 + ph) + .12 * math.sin(t * 17.3 + ph * 2)); R = (.052, .040, .034, .030)[j]; o = np.array([(0, 0, 0), (.018, .012, 0), (-.016, .014, .02), (.004, -.02, .03)][j]); z = s.z[:, None]; r = R * np.sin(math.pi * np.clip(z, 0, 1)**.50)**.85 * (1 - .45 * z); wx = z**1.4 * (.045 * np.sin(z * 5 - t * 13 + ph) - v * .16); wy = z**1.4 * .040 * np.sin(z * 6 - t * 11.3 + ph * 1.7); f.data.vertices.foreach_set('co', np.stack([o[0] + r * np.cos(s.a) + wx, o[1] + r * np.sin(s.a) + wy, o[2] + np.tile(z * hh, (1, 25))], -1).astype(np.float32).ravel()); f.data.update(); f.location = top
        s.l.location = top + np.array([-.02, 0, .13]); s.l.data.energy = s.e * (1 + .14 * math.sin(t * 13 + s.k) + .10 * math.sin(t * 21.7 + s.k * 3))
# ------------------------------------------------------------- the torch party
def walk_p(i, side=1, H0=.915):
    p = H.carrier_p(i, False); z = p['hip'][2]; c = math.cos(TAU * i / H.NW); up = (.30, -.27 * side, z + .42 + .012 * math.cos(2 * TAU * i / H.NW)); fr = ((.20 if side > 0 else -.20) * c + .05, .23 * side, z - .04 + .05 * abs(c)); R, L = (up, fr) if side > 0 else (fr, up); p.update(hr=R, hl=L, tr=(-.12, 0, 1) if side > 0 else (.9, 0, .2), tl=(.9, 0, .2) if side > 0 else (-.12, 0, 1), er=(-.6, -.6, -.6) if side > 0 else (-1., -.25, 0), el=(-1., .25, 0) if side > 0 else (-.6, .6, -.6), curl=(1., .45) if side > 0 else (.45, 1.), nod=.06, lean=.07); return p
@H.cached
def walk_cloth(l, sd): return H.run_drape(H.man(l), lambda i: walk_p(i, sd), H.NW, H.dhoti_shape(.60, l), loops=2)
def party():
    """four men with torches come down the tunnel towards the camera"""
    import chamber; chamber.build(); PP = folk(); fmat(); W = []
    for k, (l, x, y, sd, tr) in enumerate(((0, -9.2, .34, 1, 1), (1, -10.0, -.52, -1, 1), (2, -11.5, .50, 1, 0), (3, -12.4, -.36, -1, 1))): W.append((Man(PP, l, lambda i, sd=sd: walk_p(i, sd), walk_cloth(l, sd), H.NW), Torch(46.) if tr else None, x, y, k * 3.4 + 1, (1.16, 1.22, 1.12, 1.19)[k], sd))
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'AREA': o.data.energy *= .25 if o.location.x > -5 else .55
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.0015, .002, .003, 1); light((-2.6, .5, 1.9), 26., .25, (1., .66, .38))
    b = light((-17, 0, 2.3), 170., col=(.45, .60, 1.), kind='AREA', size=2.0); b.rotation_euler = (0, -math.pi / 2, 0)
    def f(t):
        for m, to, x, y, p0, cy, sd in W: m.set(t / cy * H.NW + p0, (x + 1.36 * .78 * t / cy, y, .0), 0., .98); to and to.set(m.w['.R' if sd > 0 else '.L'], t, (-.12, 0, 1), .5)
    return f
# ------------------------------------------------------------- hauling at the door
NP = 16
def pull_p(i, sd=1): k = .5 - .5 * math.cos(TAU * i / NP); k = k**.7; return dict(hip=(-.36 - .11 * k, 0, .80 - .05 * k), lean=-.10 - .26 * k, twist=.10 * sd, side=.02, hr=(.16, sd * .27 - .01, 1.09), hl=(-.10, sd * .27 + .01, 1.075), tr=(1, 0, .06), tl=(1, 0, .06), fr=(.20, -.17), fl=(-.30, .19), toe=(-.10 * k, 0), nod=.10 + .16 * k, er=(-.3, -.8, -.5), el=(-.3, .8, -.5), curl=(1., 1.), knee=.25)
@H.cached
def pull_cloth(l, sd): return H.run_drape(H.man(l), lambda i: pull_p(i, sd), NP, H.dhoti_shape(.54, l), loops=1)
def haul():
    import chamber, mesh as MS; chamber.build(); PP = folk(); fmat(); s = N('rope'); q = s.pos(); w = s.n('TexWave', {'Vector': s.pos((1, .6, 1)), 'Scale': 14., 'Distortion': .4}, 1); s.out(s.bsdf(s.mix(w, (.16, .10, .05), (.48, .35, .20)), .9, nrm=s.bump(w, .9, .006))); W = []
    for k, (l, x, sd) in enumerate(((0, -2.05, 1), (1, -2.95, -1), (3, -3.85, 1))): W.append((Man(PP, l, lambda i, sd=sd: pull_p(i, -sd), pull_cloth(l, -sd), NP), x, sd, k * .35))
    rp = grid('rope', np.zeros((160, 13, 3)), np.zeros((160, 13)), 'rope'); mb = MS.MB(); [mb.torus((-.115, 0, 1.58 + z), (0, .25 * j, 1), .055, .015, M['rope'], 28, 10) for j, z in ((1, -.03), (-1, 0), (.4, .03))]; mb.obj('knot'); to = Torch(80.); st = Torch(80.)
    r = RS(5); n = 700; T0 = r.choice([.55, 1.95, 3.35], n) + r.exponential(.35, n); X0 = np.c_[-.35 - r.exponential(.35, n), r.uniform(-1.3, 1.3, n), np.full(n, 3.0) - r.uniform(0, .3, n)]; D = r.normal(size=(n, 3)) * (.05, .05, .02); sz = .0016 + .004 * r.rand(n)**4; vt = 1.1 + 160 * sz; ico = MS.MB(); ico.lathe((0, 0, -1), (0, 0, 1), [(0, .0), (.5, .85), (1, 1.), (1.5, .8), (2, 0)], M['carved'], 6, False); io = ico.obj('chip'); io.hide_render = True; O = []
    for i in range(n): o = bpy.data.objects.new('chip', io.data); o.scale = (sz[i], sz[i] * .8, sz[i]); bpy.context.scene.collection.objects.link(o); O.append(o)
    def f(t):
        for m, x, sd, d in W: m.set((t + .06 * d) / 1.4 * NP, (x, sd * .27, 0.), 0.)
        k = .5 - .5 * math.cos(TAU * t / 1.4); P = np.array([(-.10, 0, 1.56), (-1.0, 0, 1.33), (-1.89, 0, 1.09), (-2.15, 0, 1.075), (-2.8, 0, 1.085), (-3.05, 0, 1.075), (-3.7, 0, 1.085), (-3.95, 0, 1.075), (-4.3, .10, .80), (-4.45, .22, .30), (-4.55, .30, .03), (-4.9, .1, .022), (-5.3, .4, .022)]); from scipy.interpolate import PchipInterpolator as PI; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], 160); C = PI(L, P)(u); C[:, 2] -= (1 - k) * .035 * np.sin(np.clip(u / L[2], 0, 1) * math.pi); T = nz(np.gradient(C, axis=0)); A = nz(np.cross(T, (0, 1, 0.01))); B = np.cross(T, A); a = np.linspace(0, TAU, 13); rr = .0165 * (1 + .10 * np.sin(3 * (a[None] + u[:, None] * 42))); rp.data.vertices.foreach_set('co', (C[:, None] + rr[..., None] * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])).astype(np.float32).ravel()); rp.data.update()
        to.set((-1.28, 1.36, 1.55), t, (-.30, -.16, 1)); st.set((-4.6, -1.36, 1.55), t + 3, (-.10, .2, 1)); q = t - T0; fall = np.where(q < .15, 4.9 * q * q, .11 + vt * (q - .15)); Z = X0[:, 2] - np.clip(fall, 0, 9)
        for i, o in enumerate(O): o.hide_render = bool(q[i] < 0); o.location = (X0[i, 0] + D[i, 0] * max(q[i], 0), X0[i, 1] + D[i, 1] * max(q[i], 0), max(Z[i], .36 if X0[i, 0] > -.62 else .18 if X0[i, 0] > -.92 else .012))
    return f
# ------------------------------------------------------------- the living cobra
def cobra(at=(-1.75, .02, .0)):
    import chamber, mesh as MS; chamber.build(); at = np.array(at, float)
    s = N('snake'); uv = s.n('UVMap', None, 0, uv_map='uv'); sp = s.n('SeparateXYZ', {0: uv}, None); u, v = sp.outputs[0], sp.outputs[1]; ds = s.n('TexVoronoi', {'Vector': s.n('CombineXYZ', {0: s.ma('MULTIPLY', u, 34.), 1: s.ma('MULTIPLY', v, 150.)}), 'Scale': 1., 'Randomness': .12}, 0, feature='F1'); be = s.attr('belly'); hd = s.attr('head'); bn = s.ma('ABSOLUTE', s.ma('SINE', s.ma('MULTIPLY', v, 330.))); no = s.noise(s.pos(), 26., 5, .65)
    c = s.mix(no, (.030, .017, .008), (.115, .066, .026)); c = s.mix(s.ramp(ds, .25, .62), c, (.008, .005, .003)); c = s.mix(s.ma('MULTIPLY', be, .92), c, s.mix(s.ramp(bn, .0, .25), (.10, .07, .035), s.mix(s.ramp(s.n('Math', {0: s.ma('MULTIPLY', v, 9.)}, operation='FRACT'), .38, .5), (.52, .40, .20), (.16, .10, .045)))); h = s.n('MapRange', {0: be, 3: s.ma('SUBTRACT', 1., ds), 4: s.ma('POWER', bn, .4)}); s.out(s.bsdf(c, .27, nrm=s.bump(h, .8, .0014), **{'Specular IOR Level': .55, 'Coat Weight': .25, 'Coat Roughness': .2}))
    e = N('sneye'); e.out(e.bsdf((.020, .008, .003), .03, **{'Coat Weight': 1.})); g = N('tongue'); g.out(g.bsdf((.05, .008, .010), .35)); NS, NA = 620, 41; Ls = 2.35; d = np.linspace(0, Ls, NS); d = Ls * (np.linspace(0, 1, NS)**1.5); a = np.linspace(0, TAU, NA)           # d: distance from the snout
    o = grid('snake', np.zeros((NS, NA, 3)), np.zeros((NS, NA)), 'snake'); me = o.data; U = me.uv_layers.new(name='uv'); vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); uvv = np.stack([np.tile(a / TAU, NS), np.repeat(d, NA)], 1)[vi]; U.data.foreach_set('uv', uvv.astype(np.float32).ravel()); belly = np.clip((np.cos(a)[None] - .30) / .25, 0, 1) * np.ones((NS, 1)); hh = np.clip(1 - d / .07, 0, 1)[:, None] * np.ones((1, NA))
    for nme, q in (('belly', belly), ('head', hh)): me.attributes.new(nme, 'FLOAT', 'POINT').data.foreach_set('value', q.astype(np.float32).ravel())
    eye = [None, None]
    for j in range(2): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.0036); eye[j] = bpy.context.object; eye[j].data.materials.append(M['sneye']); bpy.ops.object.shade_smooth()
    tg = [grid('tng', np.zeros((16, 7, 3)), np.zeros((16, 7)), 'tongue') for _ in range(2)]
    def coil(s_):
        """resting coils; s_ counted from the tail"""
        th = np.linspace(0, 26, 4000); rad = .255 - .0062 * th; z = .021 + .0125 * np.clip(th - 8, 0, None) * .80 ; X = np.stack([rad * np.cos(th + 1.2) * .92, rad * np.sin(th + 1.2), z], 1); X = X[::-1] if False else X; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; return np.stack([np.interp(s_, L, X[:, k]) for k in range(3)], -1)
    wK = lambda op: ([0, .004, .012, .024, .036, .048, .060, .075, .105, .140, .175, .215, .26, .34, 1.2, 1.9, 2.25, Ls], [.0035, .0085, .0125, .0165, .0195, .0190, .0150, .0160 + .018 * op, .017 + .055 * op, .018 + .062 * op, .019 + .046 * op, .020 + .018 * op, .0205, .021, .0255, .017, .006, .0012])
    tK = lambda op: ([0, .004, .012, .024, .036, .048, .060, .075, .105, .140, .175, .215, .26, .34, 1.2, 1.9, 2.25, Ls], [.0030, .0062, .0085, .0105, .0122, .0125, .0125, .0125, .0140 - .003 * op, .0155 - .004 * op, .0170 - .003 * op, .0185, .0195, .0205, .0245, .0165, .006, .0012])
    from scipy.interpolate import PchipInterpolator as PI
    def f(t):
        r = ss(cl(t, .2, 2.4)); op = ss(cl(t, 1.7, 3.0)); up = .20 + .50 * r; sw = .050 * math.sin(t * 1.55 + .4) * r; fw = .06 * math.sin(t * 1.1 + 1) + .10 * ss(cl(t, 3.5, 4.0)) * (1 - ss(cl(t, 4.0, 4.7))); s0 = Ls - up; B = coil(np.array([s0 - .01, s0])); T0 = nz(B[1] - B[0]); base = B[1]; Hh = .10 + (.40) * r; top = np.array([-.10 - .10 * (1 - r) - fw, sw, base[2] + Hh]); k = np.linspace(0, 1, 260)[:, None]; p1 = base + T0 * .16; p2 = np.array([.02 - fw * .5, sw * .3 - .02, base[2] + Hh * .55]); neck = top + np.array([.070, -sw * .1, .034]); pre = neck + np.array([.028, 0, -.09 - .02 * r]); Kp = np.array([base, base + T0 * .07 + (0, 0, .008), p1 * .6 + p2 * .4 + (0, 0, -.03 * r), p2, pre, neck, top]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Kp, axis=0), axis=1)**.6)]; from scipy.interpolate import CubicSpline as CS; C = CS(L, Kp)(np.linspace(0, L[-1], 500)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; lr = l[-1]; P = np.where((d < lr)[:, None], np.stack([np.interp(lr - d, l, C[:, j]) for j in range(3)], -1), coil(np.clip(s0 - (d - lr), 0, None))); T = nz(-np.gradient(P, d, axis=0)); face = nz(np.array([-1., -.10 + .8 * sw, 0.])); kf = np.clip((lr * .80 - d) / (lr * .55), 0, 1)[:, None]; kf = kf * kf * (3 - 2 * kf); side = nz(np.cross([0, 0, 1.], face)); lat = (1 - kf) * np.cross(T, [0, 0, -1.]) + kf * side; lat = nz(lat - T * (lat * T).sum(1, keepdims=True)); b = np.cross(lat, T); q = d
        w = PI(*wK(op))(q)[:, None]; h = PI(*tK(op))(q)[:, None]; br = 1 + .02 * math.sin(t * 2.2) * np.clip((q - .3) / .3, 0, 1)[:, None]; ca, sa = np.cos(a)[None], np.sin(a)[None]; hood = (op * np.exp(-((q - .14) / .055)**2))[:, None]; cx = np.sign(sa) * np.abs(sa)**(1 - .25 * hood); off = h * br * ca + hood * .016 * np.abs(sa)**2.2 - hood * .010 * np.exp(-(sa / .30)**2) * (ca < 0); hd = np.exp(-((q - .026) / .018)**2)[:, None]; off = off - hd * .0035 * np.clip(-ca, 0, 1) * 0; G = P[:, None] + (w * br * cx)[..., None] * lat[:, None] + off[..., None] * b[:, None]; G = G + at; me.vertices.foreach_set('co', G.astype(np.float32).ravel()); me.update()
        i = int(np.argmin(np.abs(d - .021))); 
        for j, sg in enumerate((-1, 1)): eye[j].location = P[i] + at + lat[i] * sg * w[i] * .84 - b[i] * h[i] * .40
        fl = max(0., math.sin(t * 7.5)) * (math.sin(t * 1.9 + .6) > -.1); hl = .002 + .040 * fl; z = np.linspace(0, 1, 16)
        for j, sg in enumerate((-1, 1)): c = P[0] + at + b[0] * .0008 + T[0] * (z[:, None] * hl) + lat[0] * (sg * .010 * np.clip(z - .5, 0, 1) * fl)[:, None] + np.array([0, 0, 1.]) * (.012 * np.sin(z * 2.2) * math.sin(t * 38) * fl)[:, None]; x = np.linspace(0, TAU, 7); rr = .0011 * (1 - .75 * z); tg[j].data.vertices.foreach_set('co', (c[:, None] + rr[:, None, None] * (np.cos(x)[None, :, None] * lat[0] + np.sin(x)[None, :, None] * b[0])).astype(np.float32).ravel()); tg[j].data.update()
        return P[60] + at
    for q in list(bpy.data.objects):
        if q.type == 'LIGHT' and q.data.type == 'AREA' and q.location.x < -5: q.data.energy = 30.
    k = light((at[0] - .75, at[1] - .75, .62), 7., .05, (1., .62, .32)); light((at[0] + .55, at[1] + .55, .75), 9., .06, (1., .52, .22)); return f
# ------------------------------------------------------------- lightning, rain
def bolt(A, B, seed, w=.10, forks=5):
    """a forked lightning channel from A down to B"""
    r = RS(seed); s = N(f'bolt{seed}'); em = s.n('Emission', {0: (.72, .80, 1.), 1: 60.}, None); s.out(em.outputs[0]); import mesh as MS; mb = MS.MB()
    def ch(a, b, n, am):
        P = np.array([a, b], float)
        for _ in range(n): m = (P[1:] + P[:-1]) / 2; l = np.linalg.norm(P[1:] - P[:-1], axis=1, keepdims=True); m = m + r.normal(size=m.shape) * l * am; Q = np.empty((len(P) + len(m), 3)); Q[::2], Q[1::2] = P, m; P = Q
        return P
    P = ch(A, B, 7, .11); mb.tube([tuple(p) for p in P], w, M[f'bolt{seed}'], 5)
    for _ in range(forks): i = r.randint(20, 100); q = P[i] + np.array([r.normal() * .1, r.choice((-1, 1)) * r.uniform(.12, .35), -r.uniform(.15, .40)]) * np.linalg.norm(np.array(A) - B); mb.tube([tuple(p) for p in ch(P[i], q, 5, .13)], w * .45, M[f'bolt{seed}'], 4)
    o = mb.obj(f'bolt{seed}'); return o, em
def flash(t, T):
    """brightness of the strikes at times T: a sharp double pulse"""
    v = 0.
    for x, a in T: q = t - x; v += a * ((q >= 0) * math.exp(-max(q, 0) / .05) + .75 * (q >= .125) * math.exp(-max(q - .125, 0) / .09) + .10 * (q >= 0) * math.exp(-max(q, 0) / .40))
    return v
def rain(P, F, n=2200, near=1.6, far=26., vz=11., seed=2, wind=(0, 1.6), e=.55):
    """streaks between near and far in front of a camera standing at P and looking along F"""
    r = RS(seed); F = nz(np.array([F[0], F[1], 0.])); S_ = np.array([-F[1], F[0], 0.]); D = near + (far - near) * r.rand(n)**1.3; X = np.array(P) + F * D[:, None] + S_ * ((r.rand(n) - .5) * D * .95 + 0)[:, None]; H_ = 4. + D * 1.0; z0 = r.rand(n) * 2 * H_; s = N('rain'); s.out(s.n('MixShader', {0: .30, 1: s.n('BsdfTransparent'), 2: s.n('AddShader', {0: s.n('Emission', {0: (.62, .72, .90), 1: e}), 1: s.n('BsdfGlossy', {'Color': (.8, .85, .9), 'Roughness': .15})})})); me = bpy.data.meshes.new('rain'); V = np.zeros((n * 4, 3)); me.from_pydata(V.tolist(), [], (np.arange(n * 4).reshape(-1, 4)).tolist()); me.materials.append(M['rain']); o = bpy.data.objects.new('rain', me); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; bpy.context.scene.collection.objects.link(o); vel = np.array([wind[0], wind[1], -vz]); ln = .040; wd = .0011 * (1 + D * .16)
    def f(t, cam=None):
        o.location = (np.array(cam) - np.array(P)) if cam is not None else (0, 0, 0); z = np.mod(z0 - vz * t, 2 * H_) - H_; dr = (H_ - z) / vz; A = X + np.c_[wind[0] * dr, wind[1] * dr, z]; B = A + vel * ln; w = S_ * wd[:, None]; V = np.stack([A - w, A + w, B + w, B - w], 1).reshape(-1, 3); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update()
    return f

def storm(rz=0., tint=(.62, .72, .90)):
    """heavy overcast sky, drained of colour; returns its strength socket"""
    w = bpy.context.scene.world; k = w.node_tree; k.nodes.clear(); s = N('_w'); s.t = k; tc = s.n('TexCoord', out=0); z = s.n('SeparateXYZ', {0: tc}, 2); d = s.n('VectorMath', {0: s.n('Mapping', {'Vector': tc, 'Rotation': (0, 0, rz)}), 1: (2.2, 2.2, 6.)}, operation='MULTIPLY'); c = s.ramp(s.noise(d, 1.3, 7, .62), .30, .74); g = s.ma('MULTIPLY', s.ma('ADD', s.ma('MULTIPLY', s.ma('SUBTRACT', 1., s.ramp(z, -.05, .40)), .55), .38), s.ma('ADD', c, .22)); q = s.mix(1., s.n('CombineColor', {0: g, 1: g, 2: g}), tint, 'MULTIPLY'); b = s.n('Background', {0: q, 1: .1}, None); k.links.new(b.outputs[0], k.nodes.new('ShaderNodeOutputWorld').inputs[0]); return b.inputs[1]
# ------------------------------------------------------------- the pot of coins
def pour_p(i): k = i / 16.; return dict(hip=(-.05, 0, .90), lean=.16 + .03 * math.sin(TAU * k), nod=.42, hr=(.40, -.165, 1.29 + .01 * math.sin(TAU * k)), hl=(.40, .165, 1.31 + .01 * math.sin(TAU * k)), tr=(.5, .2, 1), tl=(.5, -.2, 1), fr=(-.16, -.16), fl=(.16, .15), curl=(.45, .45), er=(-.4, -.9, -.4), el=(-.4, .9, -.4))
@H.cached
def pour_cloth(l): return H.run_drape(H.man(l), pour_p, 16, H.dhoti_shape(.58, l), loops=1)
def pour(TR, at=(2.35, 1.42, 0.), n=3400):
    PP = folk(); m = Man(PP, 0, pour_p, pour_cloth(0), 16); m.set(0, at, -math.pi / 2); g = (m.w['.R'] + m.w['.L']) / 2; r = RS(4); prof = [(0, -.13), (.07, -.13), (.125, -.09), (.150, -.02), (.140, .05), (.105, .09), (.092, .11), (.118, .135), (.114, .137), (.086, .112), (.098, .088), (.130, .05), (.140, -.02), (.115, -.085), (.0, -.115)]; p = lathe('pot', prof, 'brass', (0, 0, 0), 72, 5); C = [TR.coinmesh(k) for k in range(3)]; f0 = lathe('in', [(0, .070), (.06, .078), (.100, .070)], 'coin', (0, 0, 0), 40, 3); hz = lambda x, y: .012 + .85 * max(0., 1 - math.hypot((x - 2.9) / 1.35, (y - .15) / 1.30)**1.25); O = []; piv = g + (0, -.02, .03); G9 = 9.81
    def tilt(t): return 1.05 + .62 * ss(cl(t, .1, 1.6))
    def mouth(t): a = tilt(t); return piv + np.array([0, -math.sin(a) * .135, math.cos(a) * .135]) + np.array([0, -math.cos(a) * .085, -math.sin(a) * .085])
    for i in range(n):
        t0 = -.5 + 5.2 * (i + r.rand()) / n; a = mouth(t0) + np.array([r.normal() * .036, r.normal() * .012, r.normal() * .012]); v = np.array([r.normal() * .10, -.42 + r.normal() * .10, -.15 + r.normal() * .1]); q = a.copy(); w = v.copy(); T = 0.
        while T < 1.5 and q[2] > hz(q[0], q[1]): q = q + w * .01 + (0, 0, -G9 * .5e-4); w = w + (0, 0, -G9 * .01); T += .01
        loc = np.array([q[0], q[1], hz(q[0], q[1])]); nm = lambda p: nz(np.array([(hz(p[0] - .02, p[1]) - hz(p[0] + .02, p[1])) / .04, (hz(p[0], p[1] - .02) - hz(p[0], p[1] + .02)) / .04, 1.])); nn = nm(loc); dn = np.array([nn[0], nn[1], 0]) + r.normal(size=3) * (.25, .25, 0); s_ = r.uniform(.04, .30) * min(1, np.linalg.norm(nn[:2]) * 1.6 + .15); P1 = loc + nz(dn) * s_; P1[2] = hz(P1[0], P1[1]) + r.uniform(0, .006); n2 = nm(P1)
        o = bpy.data.objects.new('fc', C[i % 3]); bpy.context.scene.collection.objects.link(o); O.append((o, t0, a, v, T, loc, P1, Vector(nz(n2 + r.normal(size=3) * .22)).to_track_quat('Z', 'Y'), Vector(nz(r.normal(size=3))), r.uniform(8, 26), r.uniform(0, 6), r.uniform(.03, .07)))
    from mathutils import Quaternion
    def f(t):
        m.set((t * 1.2) % 16 if False else 16 * ((t / 3.6) % 1.), at, -math.pi / 2); a = tilt(t)
        for q in (p, f0): q.location = piv; q.rotation_euler = (a, 0, 0)
        for o, t0, a0, v, T, loc, P1, Q, ax, sp, ph, hp in O:
            q = t - t0; o.hide_render = bool(q < 0)
            if q < 0: continue
            if q < T: o.location = a0 + v * q + np.array([0, 0, -G9 / 2 * q * q]); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion(ax, sp * q + ph)
            else: k = cl((q - T) / .38); e = 1 - (1 - k)**2; o.location = loc * (1 - e) + P1 * e + np.array([0, 0, hp * 4 * k * (1 - k)]); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion(ax, sp * T + ph).slerp(Q, ss(k))
    return f
