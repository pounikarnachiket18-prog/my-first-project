"""HADAL-1: the one signature capsule used in every scene. Front is +X, metres, pressure sphere radius 1.25 at the origin."""
from core import *
from people import Person
R0 = 1.25; WIN = .74                      # sphere radius, window radius
LAMPS = [(1.02, -.78, 1.30), (1.10, -.30, 1.44), (1.10, .30, 1.44), (1.02, .78, 1.30), (1.22, -.62, -1.18), (1.22, .62, -1.18)]

def mats():
    m = {}
    k, t, out = mat("Titanium"); c = t.n('TexCoord').outputs['Object']; n = t.noise(c, 3.2, 6, .6); f = t.noise(t.scalev(c, (6, 60, 60)), 1., 3); s = t.noise(c, 26, 3, .7)
    col = t.mix(t.ramp(n, .35, .7), (.36, .37, .385), (.50, .505, .51)); col = t.mix(t.m('MULTIPLY', t.ramp(s, .60, .74), .35), col, (.16, .15, .14))
    t.set(out.inputs[0], t.pr(Base_Color=col, Metallic=.92, Roughness=t.ramp(n, .3, .7, .27, .46), Normal=t.bump(t.m('ADD', t.m('MULTIPLY', f, .5), s), .10, .01))); m['ti'] = k
    k, t, out = mat("Fairing"); g = t.n('TexCoord').outputs['Object']; q = t.sep(g); n = t.noise(g, 2.6, 6, .62); s = t.noise(t.scalev(g, (5, 5, 1.1)), 2, 5, .7)
    band = t.m('MULTIPLY', t.m('GREATER_THAN', q[0], -1.02), t.m('LESS_THAN', q[0], -.74)); col = t.mix(band, (.83, .185, .018), (.80, .80, .77))
    col = t.mix(t.m('MULTIPLY', t.ramp(s, .52, .80), .42), col, (.20, .13, .08)); seam = t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', t.m('FRACT', t.m('MULTIPLY', q[0], 1.45)), .5)), .010); col = t.mix(seam, col, (.03, .03, .03))
    t.set(out.inputs[0], t.pr(Base_Color=col, Roughness=t.ramp(n, .3, .7, .30, .52), Coat_Weight=.25, Coat_Roughness=.2, Normal=t.bump(t.m('SUBTRACT', t.m('MULTIPLY', n, .2), seam), .35, .008))); m['fair'] = k
    m['steel'] = simple("Steel", (.42, .43, .45), .32, 1., bump=(14, .08, .01)); m['dark'] = simple("DarkMetal", (.055, .058, .062), .42, .7, bump=(20, .1, .01)); m['black'] = simple("Rubber", (.014, .014, .015), .55)
    m['bolt'] = simple("Bolt", (.62, .60, .56), .25, 1.); m['hose'] = simple("Hose", (.02, .02, .022), .38); m['yel'] = simple("SafetyYellow", (.80, .50, .02), .4); m['white'] = simple("DecalWhite", (.85, .85, .83), .5); m['bronze'] = simple("PropBronze", (.48, .30, .12), .3, 1.)
    k, t, out = mat("Window"); fr = t.n('Fresnel', {'IOR': 1.40}).outputs[0]; lp = t.n('LightPath').outputs['Is Shadow Ray']
    a = t.n('MixShader', {0: t.m('MINIMUM', t.m('MULTIPLY', fr, 1.), .85), 1: t.n('BsdfTransparent', {0: (.90, .96, .97)}), 2: t.n('BsdfGlossy', {0: (1, 1, 1), 1: .03})}); t.set(out.inputs[0], t.n('MixShader', {0: lp, 1: a, 2: t.n('BsdfTransparent')})); m['glass'] = k
    k, t, out = mat("LampLens"); v = t.n('Value'); v.name = "POWER"; v.outputs[0].default_value = 0.; t.set(out.inputs[0], t.n('AddShader', {0: t.pr(Base_Color=(.35, .37, .4), Metallic=.6, Roughness=.12), 1: t.n('Emission', {0: (.86, .95, 1.), 1: v.outputs[0]})})); m['lens'] = k
    k, t, out = mat("CabinGlow"); v = t.n('Value'); v.name = "POWER"; v.outputs[0].default_value = 1.; g = t.n('TexCoord').outputs['Object']; q = t.sep(g)
    br = t.ramp(t.m('ABSOLUTE', t.m('SUBTRACT', t.m('FRACT', t.m('MULTIPLY', q[0], 2.4)), .5)), .02, .06, .35, 1.); br = t.n('CombineXYZ', {0: br, 1: br, 2: br}).outputs[0]
    vo = t.n('TexVoronoi', {'Vector': g, 'Scale': 13.}); pick = t.sep(vo.outputs['Color']); lit = t.m('MULTIPLY', t.ramp(vo.outputs['Distance'], .11, .07), t.m('GREATER_THAN', pick[0], .80)); c = t.mix(t.m('GREATER_THAN', pick[1], .5), (.10, .75, .95), (1., .42, .08))
    base = t.mix(1., t.mix(t.ramp(q[2], -.9, 1.), (.006, .008, .010), (.17, .095, .045)), br, 'MULTIPLY')
    t.set(out.inputs[0], t.n('Emission', {0: t.mix(t.m('MULTIPLY', lit, .8), base, c), 1: t.m('MULTIPLY', v.outputs[0], 1.3)})); m['cabin'] = k
    m['suit'] = simple("PilotSuit", (.03, .05, .10), .8); m['skin'] = simple("PilotSkin", (.32, .19, .13), .6)
    return m

def loft_fairing(b, m):
    """Buoyancy shell wrapping the top and back of the sphere."""
    xs = np.linspace(-2.25, .74, 40); a = np.linspace(-.62, math.pi+.62, 44); P = []
    for x in xs:
        f = min(1, max(0, (x+2.25)/.62)); e = (1-(1-f)**2.6)**.42; g = 1-.10*ss(.0, .74, x); w, h = 1.36*e*g+.02, 1.50*e*g+.02
        ov = .62+(math.pi/2-.62)*float(ss(-1.35, -2.0, x)) if x < -1.35 else .62; a = np.linspace(-ov, math.pi+ov, 44); c, s = np.cos(a), np.sin(a); P.append(np.stack([0*a+x, w*np.sign(c)*np.abs(c)**.72, .02+h*np.sign(s)*np.abs(s)**.78], -1))
    P = np.array(P); b.grid(P, m['fair']); I = P*np.array([1, .955, .955]); b.grid(I, m['dark'])
    b.grid(np.stack([P[-1], I[-1]]), m['fair']); b.grid(np.stack([P[:, 0], I[:, 0]]), m['fair']); b.grid(np.stack([P[:, -1], I[:, -1]]), m['fair'])

def ring_bolts(b, c, r, n, rad, m, ax=0):
    for i in range(n):
        t = TAU*i/n; p = np.array([0, r*math.cos(t), r*math.sin(t)]) if ax == 0 else np.array([r*math.cos(t), r*math.sin(t), 0]); d = np.array([.05, 0, 0]) if ax == 0 else np.array([0, 0, .05])
        q = np.array(c)+p; b.tube([q, q+d], rad, m, 6)

def thruster(b, m, c, d, r=.27):
    d = nrm(np.array(d, float)); ax = 'x' if abs(d[0]) > .5 else 'z'
    b.lathe([(r*.98, -.17), (r*1.10, -.15), (r*1.12, 0), (r*1.04, .17), (r*.94, .15), (r*.92, 0), (r*.98, -.17)], c, ax, m['dark'], 28); b.lathe([(0, -.2), (.06, -.17), (.075, 0), (.05, .16), (0, .19)], c, ax, m['steel'], 14)
    for i in range(5):
        a = TAU*i/5; u = np.array([0, math.cos(a), math.sin(a)]) if ax == 'x' else np.array([math.cos(a), math.sin(a), 0]); v = np.cross(d, u); s = np.linspace(.06, r*.88, 6)[:, None]; w = np.linspace(-1, 1, 4)
        P = np.array([[np.array(c)+u*q+v*.075*k*(.7+.8*math.sin(math.pi*min(1, q/r)))+d*.045*k*(1.3-q/r) for k in w] for q in s[:, 0]]); b.grid(P, m['bronze'])
    for i in range(3): a = TAU*i/3+.4; u = np.array([0, math.cos(a), math.sin(a)]) if ax == 'x' else np.array([math.cos(a), math.sin(a), 0]); b.tube([np.array(c)+d*.12+u*.05, np.array(c)+d*.12+u*r*.96], .013, m['steel'], 6)

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures"); BUILT = []
def logo_mat(name, file, paint=(.86, .86, .84)):
    k, t, out = mat(name); e = t.n('TexImage', {0: t.n('UVMap').outputs[0]}); e.image = bpy.data.images.load(os.path.join(TEX, file)); e.extension = 'CLIP'
    t.set(out.inputs[0], t.n('MixShader', {0: e.outputs['Alpha'], 1: t.n('BsdfTransparent'), 2: t.pr(Base_Color=paint, Roughness=.42, Coat_Weight=.2)})); return k
def decal(name, body, m, c, w, h, side, n=(40, 18), far=4., lift=.009):
    """Logo painted on the hull: a grid dropped onto the surface along one axis. side: 'L' (-y), 'R' (+y), 'S' (stern, -x)."""
    ax = 0 if side == 'S' else 1; sg = 1 if side == 'R' else -1; V = []; F = []; U = []; nu, nv = n
    for j in range(nv+1):
        for i in range(nu+1):
            u, v = i/nu, j/nv; a = (u-.5)*w*(1 if side == 'L' else -1); p = [c[0]+a, 0., c[2]+(v-.5)*h] if ax else [0., c[1]+a, c[2]+(v-.5)*h]; p[ax] = far*sg; d = [0., 0., 0.]; d[ax] = -sg
            ok, q, nr, _ = body.ray_cast(Vector(p), Vector(d)); q = list(q); q[ax] += lift*sg; V.append(q); U.append((u, v))
    for j in range(nv):
        for i in range(nu): k = j*(nu+1)+i; F.append((k, k+1, k+nu+2, k+nu+1))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); uv = me.uv_layers.new(name="UVMap")
    for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; return o

class Capsule:
    def __init__(s, lights=True, pilots=True, hatch=False):
        m = s.m = mats(); b = MB(); a0 = math.asin(WIN/R0)
        th = np.linspace(a0, math.pi, 48); b.lathe([(R0*math.sin(t), R0*math.cos(t)) for t in th], (0, 0, 0), 'x', m['ti'], 72)
        x0 = R0*math.cos(a0)
        b.lathe([(WIN*1.30, x0-.20), (WIN*1.34, x0-.06), (WIN*1.32, x0+.10), (WIN*1.24, x0+.17), (WIN*1.10, x0+.19), (WIN*1.03, x0+.16), (WIN*.985, x0+.06), (WIN*.96, x0-.10)], (0, 0, 0), 'x', m['ti'], 72)
        ring_bolts(b, (x0+.155, 0, 0), WIN*1.17, 28, .030, m['bolt'])
        b.lathe([(WIN*1.345, x0-.02), (WIN*1.375, x0), (WIN*1.345, x0+.02)], (0, 0, 0), 'x', m['yel'], 72)
        for x in (-.02, -.75): b.lathe([(math.sqrt(R0**2-x*x)+q, x+w) for q, w in ((0, -.07), (.05, -.06), (.05, .06), (0, .07))], (0, 0, 0), 'x', m['steel'], 64)
        loft_fairing(b, m)
        # skid frame
        for y in (-.92, .92):
            b.tube([(1.45, y, -1.48), (1.28, y, -1.60), (1.0, y, -1.64), (0, y, -1.64), (-1.7, y, -1.64), (-2.0, y, -1.52)], .062, m['steel'], 12)
            for x in (.75, -.35, -1.45): b.tube([(x, y, -1.62), (x*.92, y*.92, -.95), (x*.9, y*.88, -.55)], .045, m['steel'], 10); b.tube([(x-.06, y, -1.62), (x+.06, y, -1.62)], .085, m['dark'], 10)
            b.tube([(1.22, y*.68, -1.18), (.95, y*.9, -1.25), (.70, y, -1.55)], .032, m['steel'], 8)
        for x in (.9, -.35, -1.6): b.tube([(x, -.92, -1.60), (x, .92, -1.60)], .045, m['steel'], 10)
        # battery pods, ballast, hoses
        for y in (-.62, .62):
            b.lathe([(0, -1.62), (.14, -1.60), (.21, -1.50), (.21, .35), (.14, .46), (0, .48)], (-.15, y, -1.36), 'x', m['dark'], 24)
            for x in (-1.3, -.6, .1): b.lathe([(.215, x-.03), (.228, x-.03), (.228, x+.03), (.215, x+.03)], (-.15, y, -1.36), 'x', m['yel' if x == -.6 else 'steel'], 24)
            for k in range(3): z = -.52-.09*k; b.tube([(.62, y*1.9, z), (.1, y*2.02, z-.03), (-.6, y*2.0, z+.02), (-1.3, y*1.85, z+.10)], .021, m['hose'], 8)
        # light bar
        bar = [(.86, -1.08, 1.02), (.98, -.78, 1.19), (1.04, -.30, 1.32), (1.04, .30, 1.32), (.98, .78, 1.19), (.86, 1.08, 1.02)]; b.tube(bar, .036, m['steel'], 10); s.lens = MB()
        for i, (x, y, z) in enumerate(LAMPS):
            r = .135 if i < 4 else .115
            b.lathe([(0, -.24), (r*.55, -.235), (r*.8, -.16), (r*.95, -.05), (r*1.08, 0), (r*1.10, .07), (r*.98, .075), (r*.92, .03)], (x, y, z), 'x', m['dark'], 24); b.lathe([(0, .055), (r*.6, .05), (r*.93, .03)], (x, y, z), 'x', m['lens'], 24)
            for k in range(3): b.lathe([(r*.82+k*.012, -.17+k*.045), (r*1.02+k*.012, -.165+k*.045), (r*.84+k*.012, -.155+k*.045)], (x, y, z), 'x', m['steel'], 20)
            b.tube([(x-.06, y, z-.10), (x-.08, y, z-.20)], .025, m['steel'], 8)
        # thrusters
        for y in (-1.62, 1.62): thruster(b, m, (-1.45, y, -.25), (1, 0, 0), .30); b.tube([(-1.45, y*.8, -.25), (-1.45, y*.62, -.1)], .055, m['steel'], 10)
        for y in (-1.58, 1.58): thruster(b, m, (.05, y, -.25), (0, 0, 1), .22); b.tube([(.05, y*.86, -.25), (.05, y*.70, -.2)], .05, m['steel'], 10)
        # stern: recessed main propulsor with guard, louvres, grab rails, clearance lights
        b.lathe([(.60, -2.17), (.62, -2.27), (.59, -2.34), (.52, -2.35), (.47, -2.31), (.455, -2.20)], (0, 0, .10), 'x', m['ti'], 64); b.lathe([(.625, -2.20), (.65, -2.225), (.63, -2.25)], (0, 0, .10), 'x', m['yel'], 64); b.lathe([(0, -2.262), (.30, -2.262), (.47, -2.255)], (0, 0, .10), 'x', m['black'], 48)
        ring_bolts(b, (-2.375, 0, .10), .555, 20, .017, m['bolt']); sc = lambda y, z: -2.25+.62*(1-(1-min(.98, max(abs(y)/1.36, abs(z)/1.5))**(1/.42))**(1/2.6))
        for i in range(5):
            q0 = TAU*i/5+.2; r = np.linspace(.07, .43, 8); tw = np.linspace(.95, .35, 8); P = np.array([[(-2.315+.035*k*math.sin(w), q*math.cos(q0+.42*k*math.cos(w)*(.6+.5*math.sin(math.pi*min(1, q/.46)))), .10+q*math.sin(q0+.42*k*math.cos(w)*(.6+.5*math.sin(math.pi*min(1, q/.46))))) for k in np.linspace(-1, 1, 5)] for q, w in zip(r, tw)]); b.grid(P, m['bronze'])
        b.ell((-2.33, 0, .10), (.11, .095, .095), m['steel'], 20, 12)
        for r in (.20, .36): b.lathe([(r-.010, -2.395), (r, -2.405), (r+.010, -2.395), (r, -2.385), (r-.010, -2.395)], (0, 0, .10), 'x', m['steel'], 48)
        for i in range(6): q = TAU*i/6; u = np.array([0, math.cos(q), math.sin(q)]); b.tube([np.array([-2.395, 0, .10])+u*.10, np.array([-2.395, 0, .10])+u*.40, np.array([-2.345, 0, .10])+u*.53], .011, m['steel'], 6)
        for z in (-.70, -.78, -.86, -.94): b.box((sc(.40, z)+.005, 0, z), (.05, .72, .028), m['black'])
        for g in (-1, 1):
            z = np.linspace(-.45, .75, 7); b.tube([(sc(.86, 0)+.02, g*.86, -.50)]+[(sc(.86, k)-.085, g*.86, k) for k in z]+[(sc(.86, 0)+.02, g*.86, .80)], .022, m['steel'], 10)
            b.lathe([(.075, .02), (.085, -.02), (.06, -.04)], (sc(.86, 1.0)+.0, g*.80, 1.0), 'x', m['dark'], 20); b.ell((sc(.86, 1.0)-.035, g*.80, 1.0), (.03, .055, .055), emis("SternLamp%d" % (g+1), (1., .035, .015), 9.), 14, 8)
        # hatch tower, bail, sonar mast, arms
        b.lathe([(.46, 1.30), (.46, 1.66), (.52, 1.68), (.52, 1.76), (.40, 1.77), (.37, 1.70), (.37, 1.2)], (-.30, 0, 0), 'z', m['ti'], 48); ring_bolts(b, (-.30, 0, 1.725), .455, 16, .020, m['bolt'], 2)
        u_ = np.linspace(0, math.pi, 30); b.tube([(-1.15, 0, 1.40)]+[(-.345-.805*np.sign(math.cos(q))*abs(math.cos(q))**.62, 0, 1.72+.54*math.sin(q)**.62) for q in u_]+[(.46, 0, 1.36)], .058, m['steel'], 14); b.lathe([(.05, -.06), (.13, -.05), (.15, 0), (.13, .05), (.05, .06)], (-.30, 0, 2.34), 'y', m['steel'], 24)
        b.tube([(-1.72, .5, 1.2), (-1.72, .5, 1.95)], .035, m['steel'], 10); b.lathe([(0, 0), (.13, .02), (.15, .08), (.15, .20), (.10, .29), (0, .31)], (-1.72, .5, 1.95), 'z', m['black'], 24); b.tube([(-1.75, -.5, 1.2), (-1.78, -.5, 2.25)], .014, m['white'], 6)
        for y in (-.42, .42):
            sg = np.sign(y); b.lathe([(0, 0), (.10, .01), (.11, .16), (.07, .20)], (.95, y, -1.02), 'x', m['steel'], 16); P = [(1.12, y, -1.02), (1.45, y+sg*.20, -1.10), (1.70, y+sg*.06, -1.22), (1.90, y-sg*.02, -1.18)]
            b.tube(P[:2], .055, m['ti'], 12); b.tube(P[1:3], .045, m['ti'], 12); b.tube(P[2:], .038, m['dark'], 10)
            for p in P[1:3]: b.ell(p, .072, m['dark'], 14, 8)
            for q in (-1, 1): b.tube([P[3], (2.0, P[3][1]+q*.055, -1.17), (2.10, P[3][1]+q*.018, -1.19)], .015, m['steel'], 6)
        b.box((1.10, 0, -.98), (.20, .26, .13), m['dark']); b.lathe([(0, .02), (.045, .02), (.055, 0)], (1.21, 0, -.98), 'x', m['glass'], 16)
        rd = emis("TailRed", (1., .035, .015), 26.); b.ell((-1.72, .5, 2.29), (.05, .05, .06), rd, 12, 8); [b.ell((-1.80, y, -.02), (.035, .045, .045), rd, 12, 8) for y in (-1.40, 1.40)]
        s.body = b.obj("Capsule", angle=38)
        g = MB(); an = np.linspace(0, a0*.985, 14); bulge = lambda t: (WIN*.99*t, x0+.05+.30*math.sqrt(max(0, 1-(t*.985)**2))); g.lathe([bulge(t) for t in np.linspace(0, 1, 18)], (0, 0, 0), 'x', m['glass'], 64); s.glass = g.obj("CapsuleWindow")
        s.crew = []; c = MB(); c.lathe([(1.12*math.sin(t), 1.12*math.cos(t)) for t in np.linspace(a0*1.15, math.pi, 20)], (0, 0, 0), 'x', m['cabin'], 40)
        if pilots:
            for y, sk, hr in ((-.32, 'a', 'short02'), (.32, 'b', 'short04')): p = Person(1.70, sk, 'coverall', top=(.020, .036, .075), leg=(.020, .036, .075), headset=True, hair=hr); p.pose((-.02, y, 0), -.25*np.sign(y), dict(hip=(0, .10, 0), spine=(0, .08, 0), head=(0, .02, .10*np.sign(y)), thl=(0, -1.6, 0), thr=(0, -1.6, 0), shl=(0, 1.9, 0), shr=(0, 1.9, 0)), dict(l=(.56, y+.13, -.40), r=(.56, y-.13, -.40)), hip=-.64); s.crew += [q[0] for q in p.parts]
            c.box((.66, 0, -.50), (.18, .9, .16), m['dark'])
        s.cabin = c.obj("CapsuleCabin"); H = MB(); H.lathe([(0, .09), (.30, .085), (.50, .05), (.52, 0), (.50, -.03), (.36, -.05), (0, -.06)], (0, 0, 0), 'z', m['ti'], 48)
        H.lathe([(.20, .10), (.225, .12), (.20, .14), (.18, .12), (.20, .10)], (0, 0, 0), 'z', m['yel'], 32); H.tube([(-.2, 0, .12), (.2, 0, .12)], .014, m['yel'], 8); H.tube([(0, -.2, .12), (0, .2, .12)], .014, m['yel'], 8); H.tube([(0, 0, .08), (0, 0, .15)], .035, m['bolt'], 10); ring_bolts(H, (0, 0, .03), .43, 12, .018, m['bolt'], 2)
        s.hatch = H.obj("CapsuleHatch", angle=38); s.hatch.location = (-.30, 0, 1.79); s.root = empty("CapsuleRoot"); T = []
        for y, rx in ((-1.385, math.pi/2), (1.385, -math.pi/2)):
            f = bpy.data.curves.new("name", 'FONT'); f.body = "HADAL-1"; f.size = .125; f.space_character = 1.25; f.extrude = .004; f.align_x = 'CENTER'; o = bpy.data.objects.new("name", f); bpy.context.scene.collection.objects.link(o); f.materials.append(m['white']); o.location = (-.01, y, .125); o.rotation_euler = (math.pi/2, 0, 0 if y < 0 else math.pi); T.append(o)
        # channel livery: painted logo on both sides and the stern, nameplate over the light bar
        bpy.context.view_layer.update(); lg = logo_mat("LiveryStacked", "justknowit_stacked.png"); ln = logo_mat("LiveryLine", "justknowit_line.png")
        s.brand = dict(L=decal("LiveryL", s.body, lg, (-.01, 0, .60), 1.36, .577, 'L'), R=decal("LiveryR", s.body, lg, (-.01, 0, .60), 1.36, .577, 'R'), S=decal("LiveryS", s.body, lg, (0, 0, 1.03), 1.10, .462, 'S'))
        p = MB(); p.box((1.03, 0, 1.79), (.035, 1.36, .27), m['black']); [p.tube([(1.04, y, 1.32), (1.02, y, 1.70)], .022, m['steel'], 8) for y in (-.52, .52)]; [p.tube([(1.049, -.66, z), (1.049, .66, z)], .008, m['steel'], 6) for z in (1.672, 1.908)]
        o = p.obj("LiveryPlate", angle=38); o.visible_shadow = False; me = bpy.data.meshes.new("LiveryF"); me.from_pydata([(1.0525, -.60, 1.7045), (1.0525, .60, 1.7045), (1.0525, .60, 1.8755), (1.0525, -.60, 1.8755)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap")
        for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
        me.materials.append(ln); q = bpy.data.objects.new("LiveryF", me); bpy.context.scene.collection.objects.link(q); q.visible_shadow = False; s.brand["F"] = o; T += [q]+list(s.brand.values()); BUILT.append(s)
        s.parts = [s.body, s.glass, s.cabin, s.hatch]+T+s.crew; parent(s.parts, s.root); s.L = []; s.power = 0
        if lights:
            for i, p in enumerate(LAMPS):
                l = light('SPOT', 0, (.86, .95, 1.), .10, (p[0]+.12, p[1], p[2]), (p[0]+9, p[1]*1.5, p[2]-(1.9 if i < 4 else .2)), 52 if i < 4 else 62, .55); l.parent = s.root; s.L.append(l)
            f = light('POINT', 0, (1., .66, .38), .25, (.35, 0, .55)); f.parent = s.root; s.L2 = f; s.sp = light('AREA', 0, (.75, .90, 1.), 1.6, (3.4, 0, 1.0), (0, 0, .2)); s.sp.parent = s.root; s.sp.visible_glossy = s.sp.visible_transmission = False
        s.lamp_power(0.); s.cabin_power(.42)
    def lamp_power(s, k, watts=900):
        s.power = k; s.m['lens'].node_tree.nodes["POWER"].outputs[0].default_value = 11*k
        if s.L: s.sp.data.energy = 34*k*(watts/900)**.5
        for i, l in enumerate(s.L): l.data.energy = watts*k*(1 if i < 4 else .5)
    def cabin_power(s, k):
        s.m['cabin'].node_tree.nodes["POWER"].outputs[0].default_value = k
        if s.L: s.L2.data.energy = 9*k
    def pose(s, loc, yaw=0., pitch=0., roll=0.): s.root.location = loc; s.root.rotation_euler = (roll, pitch, yaw); return s
    def beams(s):
        """Beam list for the water compositor."""
        bpy.context.view_layer.update(); out = []
        for l in s.L:
            M = l.matrix_world; out.append(dict(o=list(M.translation), d=list(-(M.to_3x3()@Vector((0, 0, 1))).normalized()), a=math.degrees(l.data.spot_size/2), e=l.data.energy/900))
        return out
if __name__ == "__main__":
    import sys, time
    reset(); cp = Capsule(); cp.lamp_power(.02); world((.55, .62, .70), (.10, .11, .12), .9); light('AREA', 900, (1, .95, .9), 4, (5, -6, 6), (0, 0, 0)); light('AREA', 500, (.6, .8, 1), 3, (-5, 5, 3), (0, 0, 0))
    c = camera(38); cycles(720, 1280, 100, 24); s = bpy.context.scene; s.render.image_settings.media_type = 'IMAGE'; s.render.image_settings.file_format = 'PNG'
    for i, (a, b) in enumerate([((8.5, -5.5, 1.8), (-.2, 0, .1)), ((-7, -7, 4.0), (-.4, 0, .1)), ((9.5, .8, .6), (0, 0, .2)), ((-9.5, 1.0, 1.2), (0, 0, .2)), ((0, 9.5, 1.2), (-.4, 0, .2))]):
        look(c, a, b); s.render.filepath = f"{sys.argv[1]}/cap{i}.png"; t = time.time(); bpy.ops.render.render(write_still=True); print("T", time.time()-t)
