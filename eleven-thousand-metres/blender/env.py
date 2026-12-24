"""Worlds: open ocean, research vessel, deck crew, cockpit, underwater ceiling, seabed, trench."""
from people import Person
from organic import *
import cv2

# ------------------------------------------------------------------ open ocean (FFT waves)
class Ocean:
    def __init__(s, size=260., n=512, wind=11., amp=1., tiles=9, seed=2):
        s.S, s.n = size, n; r = np.random.default_rng(seed); k = TAU*np.fft.fftfreq(n, size/n); kx, ky = np.meshgrid(k, k, indexing='ij'); K = np.hypot(kx, ky)+1e-9; g = 9.81; L = wind**2/g; wd = np.array([.86, .5]); c = (kx*wd[0]+ky*wd[1])/K
        P = np.exp(-1/(K*L)**2)/K**4*np.abs(c)**3*np.where(c < 0, .12, 1)*np.exp(-(K*.35)**2); P[0, 0] = 0; h = (r.normal(size=(n, n))+1j*r.normal(size=(n, n)))*np.sqrt(P/2); s.w = np.sqrt(g*K); s.kx, s.ky, s.K = kx, ky, K; z = np.real(np.fft.ifft2(h)); s.h0 = h/z.std()*.80*amp
        x = np.arange(n+1)*size/n-size/2; s.X, s.Y = np.meshgrid(x, x, indexing='ij'); s.z0 = s.height(0)
        m, t, out = mat("Sea"); foam = t.sep(t.attr("foam").outputs['Vector'])[0]; p = t.n('NewGeometry').outputs['Position']; s.T = t.n('Value'); w = t.n('TexNoise', {'Vector': p, 'W': s.T.outputs[0], 'Scale': .55, 'Detail': 7, 'Roughness': .62}, noise_dimensions='4D').outputs[0]; n2 = t.noise(p, .9, 6, .7); fm = t.m('MULTIPLY', foam, t.ramp(n2, .38, .62)); z = t.sep(p)[2]
        wt = t.pr(Base_Color=t.mix(t.ramp(z, -1.5, 2.6), (.002, .014, .024), (.008, .062, .075)), Roughness=.07, IOR=1.333, Normal=t.bump(w, .55, .35)); s.wake = t.ramp(t.noise(p, .35, 8, .72), .42, .66)
        fo = t.pr(Base_Color=(.80, .85, .87), Roughness=.8); t.set(out.inputs[0], t.n('MixShader', {0: t.m('MINIMUM', fm, .9), 1: wt, 2: fo})); s.mat = m; b = MB(); b.grid(np.stack([s.X, s.Y, 0*s.X], -1), m); s.o = b.obj("sea", recalc=False); s.o.data.attributes.new("foam", 'FLOAT_VECTOR', 'POINT'); s.t = [s.o]
        for i in range(-(tiles//2), tiles//2+1):
            for j in range(-(tiles//2), tiles//2+1):
                if i or j: q = inst(s.o); q.location = (i*size, j*size, 0); s.t.append(q)
    def height(s, t):
        e = np.exp(1j*s.w*t); h = s.h0*e; s.hn = h; return np.real(np.fft.ifft2(h))
    def pose(s, t, chop=1.25, foam=None):
        z = s.height(t); dx = np.real(np.fft.ifft2(1j*s.kx/s.K*s.hn))*chop; dy = np.real(np.fft.ifft2(1j*s.ky/s.K*s.hn))*chop; e = s.S/s.n; J = (1+np.gradient(dx, e, axis=0))*(1+np.gradient(dy, e, axis=1))-np.gradient(dx, e, axis=1)*np.gradient(dy, e, axis=0); f = np.clip((.52-J)*2.2, 0, 1); f = cv2.GaussianBlur(f, (0, 0), 1.1)
        w = lambda a: np.pad(a, ((0, 1), (0, 1)), mode='wrap'); s.z = z; V = np.stack([s.X+w(dx), s.Y+w(dy), w(z)], -1).astype(np.float32); me = s.o.data; me.vertices.foreach_set("co", V.ravel()); F = np.zeros((s.n+1, s.n+1, 3), np.float32); F[..., 0] = w(f); me.attributes["foam"].data.foreach_set("vector", F.ravel()); me.update(); s.T.outputs[0].default_value = t*.5
    def at(s, x, y): i, j = int((x+s.S/2)/s.S*s.n) % s.n, int((y+s.S/2)/s.S*s.n) % s.n; return s.z[i, j]
def sky(path, strength=1., rot=0.):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    if w.node_tree is None: w.use_nodes = True
    t = NT(w.node_tree); bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]; e = t.n('TexEnvironment'); e.image = bpy.data.images.load(path); t.set(e.inputs[0], t.n('Mapping', {'Vector': t.n('TexCoord').outputs['Generated'], 'Rotation': (0, 0, rot)}).outputs[0]); t.set(bg.inputs[0], e.outputs[0]); bg.inputs[1].default_value = strength

# ------------------------------------------------------------------ research vessel, bow +X, waterline z=0, 92 m
BUILT = []
DECK = 4.6
class Ship:
    def __init__(s, detail=True):
        hull = simple("HullBlue", (.010, .040, .095), .35, 0, bump=(.5, .15, .02), Coat_Weight=.3); red = simple("BootTop", (.24, .025, .015), .5); wh = simple("ShipWhite", (.78, .79, .78), .42, bump=(1.5, .10, .01)); grey = simple("DeckGreen", (.055, .085, .070), .75, bump=(3, .3, .01)); gl = simple("ShipGlass", (.010, .016, .022), .06, .2, Coat_Weight=1.); st = simple("ShipSteel", (.30, .31, .32), .45, .7); yl = simple("CraneYellow", (.78, .42, .02), .42); org = simple("LifeOrange", (.85, .16, .01), .4); dk = simple("ShipDark", (.03, .032, .035), .5); s.m = dict(wh=wh, st=st, yl=yl, dk=dk, grey=grey, org=org, gl=gl)
        b = MB(); X = np.array([-46, -45.5, -40, -25, 0, 20, 32, 40, 45, 48.5]); hb = np.array([7.6, 8.1, 8.6, 8.8, 8.8, 8.2, 6.2, 3.7, 1.55, .15]); wl = np.array([6.6, 7.3, 8.2, 8.7, 8.7, 7.3, 4.4, 1.9, .5, .08]); top = np.array([DECK, DECK, DECK, DECK, DECK, DECK+.1, DECK+3.0, DECK+3.4, DECK+4.0, DECK+4.5]); q = np.linspace(-46, 48.5, 110); f = lambda a: PI(X, a)(q); hb, wl, tp = f(hb), f(wl), np.where(q < 24, DECK, np.interp(q, [24, 26, 48.5], [DECK, DECK+3., DECK+4.4]))
        for sd in (-1, 1):
            zz = [-3.5, -.6, .55]; P = np.array([[(x-(4.2*(1-(z+3.5)/8) if x > 40 else 0)*(x-40)/8.5, sd*(w*.80 if z < -3 else w), z) for z in zz] for x, w in zip(q, wl)]); b.grid(P, red)
            P = np.array([[(x-(4.2*(1-(z+3.5)/8)*(x-40)/8.5 if x > 40 and z < 4.5 else 0), sd*(w+(h-w)*k**1.3), z) for k, z in zip(np.linspace(0, 1, 9), np.linspace(.55, t, 9))] for x, w, h, t in zip(q, wl, hb, tp)]); b.grid(P, hull)
            P2 = np.array([[(p[-1][0], p[-1][1], p[-1][2]), (p[-1][0], p[-1][1], p[-1][2]+1.05), (p[-1][0], p[-1][1]-sd*.18, p[-1][2]+1.05), (p[-1][0], p[-1][1]-sd*.18, p[-1][2])] for p in P[8:]]); b.grid(P2, hull)   # bulwark
            b.grid(P2[:, 1:3]+np.array([0, 0, .02]), wh)
        b.grid(np.array([[(x, -h, t), (x, h, t)] for x, h, t in zip(q, hb, tp)]), grey); b.add([(-46, -7.6, -3), (-46, 7.6, -3), (-46, 7.6, DECK), (-46, -7.6, DECK)], [(0, 1, 2, 3)], hull); b.box((24.1, 0, DECK+1.5), (.2, 15.6, 3), wh)
        def tier(x0, x1, w, z, h, win=True, step=1.55):
            b.box(((x0+x1)/2, 0, z+h/2), (x1-x0, w, h), wh); b.box(((x0+x1)/2, 0, z+h+.06), (x1-x0+.9, w+.9, .12), st)
            if win:
                for sd in (-1, 1):
                    for x in np.arange(x0+1., x1-.6, step): b.box((x, sd*(w/2+.01), z+h*.60), (.72, .06, .80), gl); b.box((x, sd*(w/2+.005), z+h*.60), (.86, .04, .94), dk)
                for y in np.arange(-w/2+.9, w/2-.5, step): b.box((x1+.01, y, z+h*.60), (.06, .8, .8), gl)
        def rail(pts, h=1.05):
            P = np.array(pts, float)
            for z in (.4, .72, h): b.tube(P+[0, 0, z], .028, wh, 5)
            for a, c in zip(P[:-1], P[1:]):
                n = max(1, int(np.linalg.norm(c-a)/1.6))
                for i in range(n+1): p = a+(c-a)*i/n; b.tube([p, p+[0, 0, h]], .028, wh, 5)
        z = DECK; tier(-1, 24, 14.6, z, 2.9); z += 3.0; tier(1, 24, 13.6, z, 2.8); z += 2.9; tier(3, 23, 12.2, z, 2.8); z += 2.9; tier(6, 22.5, 11, z, 2.7); z += 2.8; tier(9, 21, 15.6, z, .12, False); b.box((15.8, 0, z+1.45), (9.6, 12.4, 2.7), wh); s.top = z
        b.box((20.62, 0, z+1.75), (.10, 11.9, 1.25), gl); [b.box((20.69, y, z+1.75), (.06, .12, 1.3), wh) for y in np.linspace(-5.9, 5.9, 11)]
        for sd in (-1, 1): b.box((16.6, sd*6.22, z+1.75), (7.6, .08, 1.2), gl); [b.box((x, sd*6.27, z+1.75), (.12, .06, 1.25), wh) for x in np.linspace(12.8, 20.4, 6)]
        b.box((15.8, 0, z+2.9), (10.6, 13.6, .2), wh); zt = z+3.0
        for h, w in ((DECK+3.06, 7.0), (DECK+5.96, 6.4), (DECK+8.86, 5.7), (zt, 6.6)): xs = (.2, 24.) if h < zt else (10.6, 20.9); rail([(xs[0], -w, h), (xs[1], -w, h)]); rail([(xs[0], w, h), (xs[1], w, h)]); rail([(xs[0], -w, h), (xs[0], w, h)])
        # mast, radars, domes
        for a, c in (((14, -1.3), (14, -.35)), ((14, 1.3), (14, .35)), ((12.2, 0), (13.4, 0))): b.tube([(a[0], a[1], zt), (c[0], c[1], zt+11)], [.20, .11], wh, 8)
        for k in range(6): zz = zt+1.4+1.7*k; w = 1.2-.16*k; b.tube([(14, -w, zz), (14, w, zz)], .06, wh, 6); b.tube([(14, -w, zz), (14, w-.15, zz+1.6)], .045, wh, 5)
        b.tube([(13.8, -3, zt+7.2), (13.8, 3, zt+7.2)], .09, wh, 8); [b.tube([(13.8, y, zt+7.2), (13.8, y, zt+9.4)], .035, wh, 5) for y in (-3, -2.1, 2.1, 3)]; b.box((14.9, 0, zt+4.6), (1.4, .7, .15), wh); b.box((15.3, 0, zt+4.95), (.22, 3.4, .30), wh); b.box((15.1, 0, zt+8.6), (.2, 2.3, .22), wh)
        for x, y, r in ((11.6, -4.4, 1.15), (11.6, 4.4, 1.15), (18.6, 4.6, .7), (18.6, -4.6, .55)): b.ell((x, y, zt+r*1.05), r, wh, 24, 14); b.tube([(x, y, zt), (x, y, zt+.5)], r*.6, wh, 14)
        # funnels, boats, vents
        for sd in (-1, 1): b.box((3.4, sd*3.4, DECK+10.5), (3.0, 2.3, 4.6), hull); b.box((3.4, sd*3.4, DECK+12.0), (3.05, 2.35, .8), wh); [b.tube([(2.8+.7*k, sd*3.4, DECK+12.8), (2.6+.7*k, sd*3.4, DECK+13.7)], .22, dk, 10) for k in range(3)]
        for sd in (-1, 1): b.ell((7.5, sd*7.5, DECK+4.6), (3.3, 1.15, 1.05), org, 24, 14); b.box((7.5, sd*7.5, DECK+5.5), (3.2, 1.2, .7), org); b.box((8.2, sd*8.1, DECK+5.5), (1.4, .1, .3), gl); [b.tube([(x, sd*6.4, DECK+3), (x, sd*6.6, DECK+7), (x, sd*7.6, DECK+7.3)], .12, wh, 8) for x in (5.2, 9.8)]
        # foredeck
        b.lathe([(0, 0), (3.4, 0), (3.4, .22), (0, .24)], (33.5, 0, DECK+3.9), 'z', grey, 40); b.lathe([(2.6, .25), (2.9, .25)], (33.5, 0, DECK+3.9), 'z', wh, 40); [b.box((40.5, y, DECK+4.2), (1.3, .8, .9), st) for y in (-1.1, 1.1)]; b.tube([(45, 0, DECK+4), (45, 0, DECK+9)], .07, wh, 8)
        # aft working deck: crane, winch, containers, hangar door, A-frame
        b.tube([(-10, -6.2, DECK), (-10, -6.2, DECK+5.2)], [.75, .62], yl, 18); b.box((-10, -6.2, DECK+5.7), (1.7, 1.5, 1.3), yl); s.jib = [(-10.4, -6.2, DECK+6), (-17.5, -5.2, DECK+10.2), (-24.0, -3.8, DECK+9.2)]
        b.tube(s.jib[:2], [.42, .32], yl, 8); b.tube(s.jib[1:], [.30, .18], yl, 8); b.tube([(-10.6, -6.2, DECK+4.2), (-15, -5.55, DECK+8.2)], .14, st, 10); b.tube([s.jib[2], (-24, -3.8, DECK+4.5)], .03, dk, 6); b.box((-24, -3.8, DECK+4.3), (.3, .3, .5), yl)
        for x, y, c in ((-5.5, 5.6, wh), (-12, 5.6, simple("ContBlue", (.02, .10, .22), .5)), (-18.5, 5.6, wh)): 
            b.box((x, y, DECK+1.3), (6., 2.44, 2.6), c); [b.box((x+k*.42, y-1.23, DECK+1.3), (.16, .05, 2.3), c) for k in range(-6, 7)]
        for x in (-7.5, -4.0): b.lathe([(1.5, -1.2), (1.5, -1.1), (.7, -1.1), (.7, 1.1), (1.5, 1.1), (1.5, 1.2)], (x, 0, DECK+1.7), 'y', st, 32); b.lathe([(1.2, -1.05), (1.2, 1.05)], (x, 0, DECK+1.7), 'y', dk, 32); b.box((x, 0, DECK+.2), (3, 3, .4), yl)
        b.box((-1.05, 0, DECK+1.4), (.1, 5.4, 2.6), st); s.af = AX = -42.5
        for sd in (-1, 1):
            b.tube([(AX, sd*5.4, DECK), (AX-1.4, sd*5.1, DECK+5.5), (AX-2.6, sd*4.2, DECK+9.6)], [.46, .42, .36], yl, 12); b.tube([(AX+4.6, sd*5.4, DECK+.4), (AX-.9, sd*5.2, DECK+4.6)], .17, st, 12); b.tube([(AX+4.6, sd*5.4, DECK+.4), (AX+2, sd*5.3, DECK+2.4)], .25, dk, 12); b.box((AX, sd*5.4, DECK+.35), (1.5, 1.2, .7), yl)
        b.tube([(AX-2.6, -4.6, DECK+9.6), (AX-2.6, 4.6, DECK+9.6)], .42, yl, 12); b.lathe([(.55, -.25), (.62, -.2), (.45, 0), (.62, .2), (.55, .25)], (AX-2.6, 0, DECK+8.7), 'y', st, 24); b.box((AX-2.6, 0, DECK+9.1), (.5, .8, .5), dk)
        for y in np.arange(-6.5, 6.6, 1.3): b.tube([(-44.6, y, DECK+.02), (-26, y, DECK+.02)], .03, st, 5)
        for k in range(26): r = np.random.default_rng(k); b.box((r.uniform(-38, -20), r.choice([-1, 1])*r.uniform(5.9, 7.2), DECK+.35), (r.uniform(.5, 1.4), r.uniform(.4, .9), r.uniform(.4, .8)), [yl, dk, st, org][k % 4])
        for sd in (-1, 1): rail([(-44, sd*7.9, DECK), (-26, sd*8.4, DECK), (-1, sd*8.5, DECK)])
        for i, a in enumerate((-1, 1)):
            c = bpy.data.curves.new("nm", 'FONT'); c.body = "R/V  PACIFIC MERIDIAN"; c.size = 1.5; c.extrude = .01; o = bpy.data.objects.new("nm", c); bpy.context.scene.collection.objects.link(o); c.materials.append(wh); o.location = (14 if a < 0 else 33, a*8.92 if a > 0 else -8.92, 2.1); o.rotation_euler = (math.pi/2, 0, 0 if a < 0 else math.pi); s.nm = getattr(s, 'nm', [])+[o]
        s.o = b.obj("ship", angle=35); s.root = empty("ship")
        # channel livery: white along both sides of the hull, brand red on the white wall that faces the working deck
        from capsule import decal, logo_mat; bpy.context.view_layer.update(); lw, lr = logo_mat("ShipLiveryW", "justknowit_line.png"), logo_mat("ShipLiveryR", "justknowit_line.png", (.52, .002, .006))
        s.brand = dict(L=decal("ShipL", s.o, lw, (-16., 0, 3.05), 19.0, 2.90, 'L', far=30., lift=.03), R=decal("ShipR", s.o, lw, (-16., 0, 3.05), 19.0, 2.90, 'R', far=30., lift=.03))
        me = bpy.data.meshes.new("ShipA"); me.from_pydata([(.97, 4.9, DECK+3.75), (.97, -4.9, DECK+3.75), (.97, -4.9, DECK+5.248), (.97, 4.9, DECK+5.248)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="UVMap")
        for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
        me.materials.append(lr); o = bpy.data.objects.new("ShipA", me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; s.brand['S'] = o; BUILT.append(s); parent([s.o]+s.nm+list(s.brand.values()), s.root); s.hook = (AX-2.6, 0, DECK+8.6)
def worker(b, p, yaw, jacket, hat, arm=(0, 0), h=1.78, vest=None, lean=0.):
    """Deck crew figure: boots, waterproofs, life vest, hard hat. arm = lift angle of (right, left)."""
    M = {k: simple(k, *v) for k, v in dict(Boot=((.015, .015, .016), .5), Trouser=((.018, .025, .045), .8), Glove=((.35, .33, .28), .8), Face=((.42, .25, .17), .55), Hair=((.02, .015, .01), .7), Strap=((.03, .03, .03), .6), Reflect=((.75, .77, .74), .3)).items()}; o = MB(); k = h/1.78
    for s in (-1, 1): o.tube([(0, s*.10, .92), (.02, s*.115, .50), (0, s*.125, .12)], [.095, .072, .064], M['Trouser'], 12); o.ell((.045, s*.13, .055), (.15, .055, .062), M['Boot'], 14, 8); o.tube([(0, s*.125, .05), (0, s*.123, .30)], .070, M['Boot'], 12)
    T, B_, W, _ = rings([(.09, .84), (.13, 1.0), (.14, 1.22), (.12, 1.40), (.06, 1.50)], [(-.10, .84), (-.12, 1.0), (-.13, 1.22), (-.12, 1.40), (-.06, 1.50)], [.175, .185, .205, .215, .10], 24); loft(o, jacket, T, B_, W, 24); vs = vest or jacket; T2 = T[4:20]*[1.22, 1]; B2 = B_[4:20]*[1.22, 1]; loft(o, vs, T2, B2, W[4:20]*1.05, 24); [loft(o, M['Reflect'], T[i:i+2]*[1.27, 1], B_[i:i+2]*[1.27, 1], W[i:i+2]*1.075, 24) for i in (8, 13)]
    for s, a in zip((-1, 1), arm): S = np.array([0, s*.225, 1.40]); d1 = np.array([math.sin(a)*.9, s*.22, -math.cos(a)]); E = S+nrm(d1)*.29; d2 = np.array([math.sin(a+.55), -s*.10, -math.cos(a+.55)]); H = E+nrm(d2)*.27; o.tube([S, E], [.068, .055], jacket, 10); o.ell(S, .075, jacket, 12, 8); o.tube([E, H], [.055, .043], jacket, 10); o.ell(E, .055, jacket, 10, 8); o.ell(H+nrm(d2)*.05, (.05, .035, .06), M['Glove'], 10, 8)
    o.tube([(0, 0, 1.47), (.01, 0, 1.58)], .052, M['Face'], 10); o.ell((.015, 0, 1.655), (.098, .076, .118), M['Face'], 18, 12); o.ell((-.012, 0, 1.67), (.098, .080, .105), M['Hair'], 18, 12); o.ell((.108, 0, 1.645), (.016, .013, .022), M['Face'], 8, 6)
    a = np.linspace(0, math.pi/2, 8); o.lathe([(.118*math.sin(q), .118*math.cos(q)) for q in a]+[(.150, -.004), (.118, -.008)], (0, 0, 1.70), 'z', hat, 22); o.box((.10, 0, 1.70), (.12, .15, .012), hat)
    V = o.verts()*k; V[:, 0] += lean*V[:, 2]; c, s_ = math.cos(yaw), math.sin(yaw); V = np.stack([V[:, 0]*c-V[:, 1]*s_+p[0], V[:, 0]*s_+V[:, 1]*c+p[1], V[:, 2]+p[2]], 1); n0 = b.n; b.v.append(V); b.c.append(np.ones_like(V)); b.uv.append(np.zeros((len(V), 2))); mp = [b.mat(m) for m in o.mats]; b.f += [tuple(i+n0 for i in f) for f in o.f]; b.mi += [mp[i] for i in o.mi]; b.n += len(V)

# ------------------------------------------------------------------ underwater
def ceiling(surf, sun=(.25, .35, -1.), power=1., caus=1.):
    """Bright rippling underside of the surface (camera only) plus a caustic mask that sunlight passes through."""
    m, t, out = mat("Under"); p = t.n('NewGeometry').outputs['Position']; T = t.n('Value'); T.name = "TIME"; I = t.n('NewGeometry').outputs['Incoming']; q = t.sep(I); N4 = lambda k, sc, d, r, o: t.n('TexNoise', {'Vector': t.scalev(p, k), 'W': t.m('ADD', T.outputs[0], o), 'Scale': sc, 'Detail': d, 'Roughness': r}, noise_dimensions='4D').outputs['Color']
    a1, a2 = t.sep(N4((1, 1.7, 1), .42, 3, .55, 0.)), t.sep(N4((1.5, 1, 1), 1.7, 4, .6, 5.)); sx = t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', a1[0], .5), 1.5), t.m('MULTIPLY', t.m('SUBTRACT', a2[0], .5), .75)); sy = t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', a1[1], .5), 1.5), t.m('MULTIPLY', t.m('SUBTRACT', a2[1], .5), .75))      # wave slopes
    S = -np.array(sun)/np.linalg.norm(sun); ux, uy, uz = t.m('ADD', t.m('MULTIPLY', q[0], -1), sx), t.m('ADD', t.m('MULTIPLY', q[1], -1), sy), t.m('ABSOLUTE', q[2]); hor = t.m('SQRT', t.m('ADD', t.m('MULTIPLY', ux, ux), t.m('MULTIPLY', uy, uy))); win = t.ramp(t.m('DIVIDE', hor, uz), 1.35, .55, .10, 1.)                                    # each facet either looks out through Snell's window or mirrors the deep
    ds = t.m('ADD', t.m('POWER', t.m('SUBTRACT', t.m('DIVIDE', ux, uz), S[0]/S[2]), 2.), t.m('POWER', t.m('SUBTRACT', t.m('DIVIDE', uy, uz), S[1]/S[2]), 2.)); gl = t.m('ADD', t.m('MULTIPLY', t.ramp(ds, .16, .0), 7.), t.m('MULTIPLY', t.ramp(ds, 1.6, .0), .9))
    t.set(out.inputs[0], t.n('Emission', {0: t.mix(win, (.10, .52, .72), (.55, .92, 1.)), 1: t.m('MULTIPLY', t.m('ADD', t.m('MULTIPLY', win, .95), gl), 1.25*power)})); b = MB(); b.add([(-300, -300, surf), (300, -300, surf), (300, 300, surf), (-300, 300, surf)], [(0, 1, 2, 3)], m); o = b.obj("ceiling"); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    m2, t, out = mat("Caustic"); p = t.n('NewGeometry').outputs['Position']; T2 = t.n('Value'); T2.name = "TIME"; f = lambda sc, k: t.m('POWER', t.m('SUBTRACT', 1., t.m('MULTIPLY', t.m('ABSOLUTE', t.m('SUBTRACT', t.n('TexNoise', {'Vector': p, 'W': t.m('ADD', T2.outputs[0], k), 'Scale': sc, 'Detail': 1.5, 'Distortion': .6}, noise_dimensions='4D').outputs[0], .5)), 5.)), 5.); c = t.m('ADD', .45, t.m('MULTIPLY', t.m('ADD', f(.55, 0), f(.95, 7.)), .9*caus)); t.set(out.inputs[0], t.n('BsdfTransparent', {0: t.n('CombineXYZ', {0: c, 1: c, 2: c}).outputs[0]})); b = MB(); b.add([(-300, -300, surf+.1), (300, -300, surf+.1), (300, 300, surf+.1), (-300, 300, surf+.1)], [(0, 1, 2, 3)], m2); q = b.obj("caustic"); q.visible_camera = q.visible_diffuse = q.visible_glossy = False
    def f(t_): T.outputs[0].default_value = t_*.55; T2.outputs[0].default_value = t_*.5
    return f
def mud(name="Mud", a=(.30, .25, .19), b=(.16, .13, .10), scale=1.):
    m, t, out = mat(name); p = t.n('NewGeometry').outputs['Position']; n = t.noise(p, .9*scale, 7, .62); f = t.noise(p, 16*scale, 5, .65); g = t.noise(p, 90*scale, 3, .6); peb = t.n('TexVoronoi', {'Vector': p, 'Scale': 7.*scale}); pd = t.ramp(t.m('ADD', peb.outputs['Distance'], t.m('MULTIPLY', t.sep(peb.outputs['Color'])[0], .5)), .22, .10)
    c = t.mix(t.ramp(n, .32, .68), b, a); c = t.mix(t.m('MULTIPLY', t.ramp(f, .5, .75), .5), c, [k*.5 for k in b]); c = t.mix(t.m('MULTIPLY', pd, .55), c, (.035, .030, .026)); h = t.m('ADD', t.m('ADD', t.m('MULTIPLY', f, .6), t.m('MULTIPLY', g, .22)), t.m('MULTIPLY', pd, .35)); t.set(out.inputs[0], t.pr(Base_Color=c, Roughness=.92, Specular_IOR_Level=.25, Normal=t.bump(h, .75, .05/scale))); return m
def hfield(x, y, seed=0, amp=1.): p = np.stack([x, y, 0*x], -1); r = fbm(p*.045, 5, seed); return amp*((r-.5)*3.4+(fbm(p*.35, 4, seed+9)-.5)*.42+(fbm(p*1.7, 3, seed+5)-.5)*.10)
def seabed(size=120, n=420, amp=1., seed=1, m=None, slope=0., centre=(0, 0)):
    """Non-uniform grid: dense near the action, sparse at the horizon."""
    q = np.linspace(-1, 1, n); g = np.sign(q)*(np.abs(q)*.10+.90*np.abs(q)**3)*size; X, Y = np.meshgrid(g+centre[0], g+centre[1], indexing='ij'); Zz = hfield(X, Y, seed, amp)-hfield(np.zeros(1), np.zeros(1), seed, amp)[0]+slope*X; b = MB(); b.grid(np.stack([X, Y, Zz], -1), m or mud()); o = b.obj("seabed", recalc=False); z0 = hfield(np.zeros(1), np.zeros(1), seed, amp)[0]; o_h = lambda x, y: float(hfield(np.array([x]), np.array([y]), seed, amp)[0]-z0+slope*x); return o, o_h
def rocks(n, spread, hf, seed=3, r=(.05, .4), m=None, avoid=0., name="rocks"):
    m = m or simple("Rock", (.075, .068, .060), .9, bump=(7, .7, .05)); g = np.random.default_rng(seed); b = MB(); th, ph = np.linspace(0, math.pi, 9), np.linspace(0, TAU, 14, endpoint=False)
    for i in range(n):
        x, y = g.normal(0, spread, 2)
        if math.hypot(x, y) < avoid: continue
        k = r[0]+(r[1]-r[0])*g.random()**4; d = np.stack([np.sin(th)[:, None]*np.cos(ph), np.sin(th)[:, None]*np.sin(ph), np.cos(th)[:, None]*np.ones_like(ph)], -1); f = .6+.8*fbm(d*1.6+i*7.7, 3, i); b.grid(d*f[..., None]*k*np.array([1.2, 1, .65])+np.array([x, y, hf(x, y)+k*.12]), m, cv=True)
    return b.obj(name)
def rockmat(name="TrenchRock"):
    m, t, out = mat(name); g = t.n('NewGeometry'); p = g.outputs['Position']; nz = t.sep(g.outputs['Normal'])[2]; n = t.noise(p, .22, 8, .66, .4); f = t.noise(p, 2.4, 7, .68); lay = t.noise(t.scalev(p, (.05, .05, 1.1)), 1., 5, .6, .5); c = t.mix(t.ramp(n, .3, .7), (.040, .037, .035), (.13, .115, .10)); c = t.mix(t.m('MULTIPLY', t.ramp(lay, .45, .62), .5), c, (.030, .027, .025)); c = t.mix(t.m('MULTIPLY', t.ramp(t.m('ADD', nz, t.m('MULTIPLY', f, .5)), .62, .95), .85), c, (.24, .20, .155)); t.set(out.inputs[0], t.pr(Base_Color=c, Roughness=.88, Specular_IOR_Level=.3, Normal=t.bump(t.m('ADD', t.m('MULTIPLY', n, 1.5), f), .9, .5))); return m
def cliff(length, height, x0, side=1, seed=0, amp=9., m=None, nu=260, nv=330, z0=0., lean=.25, y0=0., open_=None):
    """Displaced vertical rock wall facing -side*X; ledges, buttresses and gullies."""
    y = np.linspace(-length/2, length/2, nu)+y0; z = np.linspace(0, 1, nv)*height+z0; Y, Zz = np.meshgrid(y, z, indexing='ij'); p = np.stack([Y, Zz*.55, 0*Y+seed*13.7], -1); r = 1-np.abs(2*fbm(p*.022, 5, seed)-1); r2 = 1-np.abs(2*fbm(p*.085, 4, seed+3)-1); st = Zz*.11+fbm(p*.05, 3, seed+8)*3; ledge = (st % 1); ledge = ss(0, .75, ledge)-ledge
    d = amp*(r-.6)*2.2+amp*.42*(r2-.6)*2+amp*.22*ledge*2+(fbm(p*.6, 4, seed+4)-.5)*1.1; X = x0+side*(d+lean*(Zz-z0)); 
    if open_ is not None: X = open_(X, Y, Zz)
    b = MB(); b.grid(np.stack([X, Y, Zz], -1), m or rockmat()); return b.obj("cliff", recalc=False)

# ------------------------------------------------------------------ cockpit
FONT = cv2.FONT_HERSHEY_SIMPLEX
class Screen:
    def __init__(s, name, w, h, gain=2.4): s.w, s.h = w, h; s.im = bpy.data.images.new(name, w, h, float_buffer=True); s.im.colorspace_settings.name = 'Non-Color'; m, t, out = mat(name); e = t.n('TexImage', {0: t.attr("suv").outputs['Vector']}); e.image = s.im; s.node = e; f = t.n('LayerWeight', {0: .3}).outputs['Facing']; s.v = t.n('Value'); s.v.outputs[0].default_value = gain; t.set(out.inputs[0], t.n('AddShader', {0: t.pr(Base_Color=(.004, .005, .006), Roughness=.12), 1: t.n('Emission', {0: e.outputs[0], 1: s.v.outputs[0]})})); s.m = m
    def draw(s, a): q = np.ones((s.h, s.w, 4), np.float32); q[..., :3] = (np.asarray(a, np.float32)/255.)[::-1]**2.0; old = s.im; s.im = bpy.data.images.new(old.name, s.w, s.h, float_buffer=True); s.im.colorspace_settings.name = 'Non-Color'; s.im.pixels.foreach_set(q.ravel()); s.im.update(); s.node.image = s.im; bpy.data.images.remove(old)      # a fresh image each frame: the renderer keeps old ones cached
def put(a, txt, x, y, sc, col, th=1, center=False): 
    if center: x -= cv2.getTextSize(txt, FONT, sc, th)[0][0]//2
    h, w = a.shape[:2]; q = np.zeros((h, w), np.uint8); cv2.putText(q, txt, (int(x), int(y)), FONT, sc, 255, th, cv2.LINE_AA); q = q[..., None]/255.; a[:] = a*(1-q)+np.array(col, float)*q
def sonar_img(t, n=640, blip=0., ang=52., rng=.62, lost=False, noise=1., size=1.):
    """Forward-scan sonar: rings, rotating sweep with afterglow, terrain echo, optional contact."""
    a = np.zeros((n, n, 3), np.float32); c = n/2; y, x = np.mgrid[0:n, 0:n]; dx, dy = x-c, c-y; r = np.hypot(dx, dy)/(n*.46); th = np.degrees(np.arctan2(dx, dy)) % 360; sw = (t*95) % 360; age = ((sw-th) % 360)/360; ing = r < 1; g = np.random.default_rng(int(t*30)); grn = np.array([70., 235, 190])
    a += (np.exp(-age*5.5)*ing*34)[..., None]*grn/235; ter = fbm(np.stack([np.cos(np.radians(th))*2.2, np.sin(np.radians(th))*2.2, r*7], -1), 4, 3); wall = ss(.50, .64, ter)*ss(.60, .82, r+.10*np.sin(np.radians(th*2+40)))*ing; a += ((wall*150*(.30+.9*np.exp(-age*3)))*(0. if lost else 1.))[..., None]*grn/235
    a += (g.random((n, n))**14*120*ing*noise)[..., None]*grn/235
    if blip > 0:
        ba = np.radians(ang); bx, by = c+math.sin(ba)*rng*n*.46, c-math.cos(ba)*rng*n*.46; q = np.radians(ang+90); u = (x-bx)*math.sin(q)-(y-by)*math.cos(q); v = (x-bx)*math.cos(q)+(y-by)*math.sin(q); e = np.exp(-((u/(62*size))**2+(v/(17*size))**2)**1.4)*(.75+.5*fbm(np.stack([x*.05, y*.05, 0*x+t], -1), 3)); a += (e*330*blip*(.45+.55*math.exp(-((sw-ang) % 360)/110)))[..., None]*np.array([1., .42, .16])
    for k in (.25, .5, .75, 1.): cv2.circle(a, (n//2, n//2), int(n*.46*k), (28, 105, 88), 1 if k < 1 else 2, cv2.LINE_AA)
    for k in range(12): q = math.radians(30*k); cv2.line(a, (n//2, n//2), (int(c+math.sin(q)*n*.46), int(c-math.cos(q)*n*.46)), (16, 60, 52), 1, cv2.LINE_AA)
    q = math.radians(sw); cv2.line(a, (n//2, n//2), (int(c+math.sin(q)*n*.46), int(c-math.cos(q)*n*.46)), (150, 255, 225), 2, cv2.LINE_AA)
    if lost: k = .5+.5*(int(t*4) % 2); put(a, "CONTACT LOST", c, c+8, n/640*1.15, (255*k, 90*k, 50*k), 2, True)
    elif blip > .5: cv2.rectangle(a, (int(bx-78*size), int(by-52*size)), (int(bx+78*size), int(by+52*size)), (255, 120, 50), 2, cv2.LINE_AA); put(a, "UNIDENTIFIED", bx, by-62*size, n/640*.62, (255, 140, 70), 2, True)
    put(a, "FWD SONAR", 14, 26, n/640*.55, (80, 190, 165), 1); put(a, "500 m", n-88, 26, n/640*.55, (80, 190, 165), 1); return np.clip(a, 0, 255)
def depth_img(d, w=420, h=240):
    a = np.zeros((h, w, 3), np.float32); put(a, "DEPTH", 18, 34, .7, (120, 190, 205), 1); put(a, f"{int(d):,}", 16, 118, 2.3, (235, 250, 255), 4); put(a, "m", w-52, 116, 1.1, (150, 200, 215), 2); p = d*.1008; put(a, f"PRESSURE {p:,.0f} bar", 18, 170, .72, (255, 176, 90), 1); cv2.rectangle(a, (18, 192), (w-18, 212), (60, 90, 100), 1); cv2.rectangle(a, (20, 194), (int(20+(w-40)*min(1, d/11000)), 210), (255, 150, 60), -1); return a
def sys_img(t, w=420, h=240, seed=0):
    a = np.zeros((h, w, 3), np.float32); g = np.random.default_rng(seed); put(a, ["LIFE SUPPORT", "THRUSTERS", "HULL STRAIN", "BALLAST"][seed % 4], 14, 28, .6, (120, 190, 205), 1)
    if seed % 2: 
        x = np.arange(16, w-16, 3); y = 140-42*np.sin(x*.03+t*2+seed)*np.exp(-((x-w/2)/150)**2)-10*np.sin(x*.11-t*3); cv2.polylines(a, [np.stack([x, y], 1).astype(np.int32)], False, (90, 235, 190), 2, cv2.LINE_AA); [cv2.line(a, (16, 60+k*36), (w-16, 60+k*36), (24, 48, 52), 1) for k in range(5)]
    else:
        for k in range(6): v = .45+.35*g.random()+.05*math.sin(t*1.7+k); y = 58+k*28; cv2.rectangle(a, (16, y), (w-90, y+14), (28, 50, 56), -1); cv2.rectangle(a, (16, y), (int(16+(w-106)*v), y+14), (90, 215, 235) if k != 3 else (255, 170, 70), -1); put(a, f"{v*100:.0f}", w-74, y+13, .5, (190, 220, 225), 1)
    return a
class Crew:
    """Seated operator. Assigning rotation_euler = (roll, pitch, yaw) turns the head and leans the upper body."""
    def __init__(s, p, y): s.p, s.y = p, y; s.rotation_euler = (0, 0, 0)
    rotation_euler = property(lambda s: s.r, lambda s, r: s.set(r))
    def set(s, r):
        s.r = r; y = s.y; sd = 1 if y > 0 else -1; s.p.pose((-.16+.25*r[1], y, 0), 0, dict(hip=(0, .10, 0), spine=(r[0], .10+r[1]*.6, r[2]*.25), head=(0, r[1]*.7+.05, r[2]*1.3), thl=(0, -1.45, 0), thr=(0, -1.45, 0), shl=(0, 1.1, 0), shr=(0, 1.1, 0)), dict(l=(.40, y+.17, -.46+.02*math.sin(r[2]*9)), r=(.40, y-.17, -.46-.02*math.sin(r[2]*9))), hip=-.70)
class Cockpit:
    """Inside the sphere. Same geometry as the exterior capsule: window radius .74 looking +X."""
    def __init__(s, crew=True, full=True):
        ti = simple("InTi", (.20, .205, .215), .42, .8, bump=(30, .15, .004)); dk = simple("InDark", (.022, .023, .026), .5, .2, bump=(40, .2, .003)); pad = simple("InPad", (.030, .034, .040), .85, bump=(55, .5, .004)); bolt = simple("InBolt", (.55, .54, .52), .28, 1.); x0 = math.sqrt(1.25**2-.74**2); b = MB(); s.crew = []
        b.lathe([(1.13*math.sin(t), 1.13*math.cos(t)) for t in np.linspace(.74, math.pi, 40)], (0, 0, 0), 'x', pad, 64); b.lathe([(.78, x0-.27), (.80, x0-.20), (.72, x0-.12), (.735, x0+.02), (.745, x0+.12)], (0, 0, 0), 'x', ti, 80); b.lathe([(.90, x0-.31), (.92, x0-.27), (.80, x0-.255), (.775, x0-.27), (.79, x0-.30)], (0, 0, 0), 'x', ti, 80)
        for i in range(32): a = TAU*i/32; p = np.array([x0-.30, .85*math.cos(a), .85*math.sin(a)]); b.tube([p, p-[.028, 0, 0]], .017, bolt, 6)
        for a0 in (.5, 1.1, 2.04, 2.64): b.tube([(1.06*math.cos(q)*.0+x, 1.05*math.cos(a0)*k, 1.05*math.sin(a0)*k) for q, x, k in ((0, .55, .92), (0, .1, 1.0), (0, -.5, .92))], .018, dk, 8)
        s.scr = {}
        def screen(name, c, u, v, w, h, res, gain=2.2):
            u, v = nrm(u), nrm(v); n = np.cross(u, v); S = Screen(name, *res, gain); c = np.array(c, float); P = np.array([[c-u*w/2-v*h/2, c-u*w/2+v*h/2], [c+u*w/2-v*h/2, c+u*w/2+v*h/2]]); b.grid(P+n*.006, S.m, uv=np.array([[(0, 0), (0, 1)], [(1, 0), (1, 1)]])); R = np.stack([u, v, n], 1); b.box(c-n*.016, (w+.034, h+.034, .034), dk, R); s.scr[name] = (S, c, n, v)
        tilt = lambda y: ((-.35*np.sign(y) if abs(y) > .2 else 0, -1, 0), None)
        # console below the window
        b.box((.72, 0, -.70), (.34, 1.25, .30), dk, np.array(Matrix.Rotation(.0, 3, 'Y'))); b.box((.56, 0, -.545), (.42, 1.20, .035), dk, np.array(Matrix.Rotation(-.42, 3, 'Y'))); v = np.array([.62, 0, .78]); r = np.random.default_rng(1)
        screen("Sonar", (.60, 0, -.40), (0, -1, 0), v, .34, .34, (640, 640)); screen("Depth", (.60, .33, -.43), (-.12, -1, 0), v, .25, .145, (420, 240)); screen("Sys0", (.60, -.33, -.43), (.12, -1, 0), v, .25, .145, (420, 240)); 
        if full:
            for sd in (-1, 1):
                for k, z in enumerate((.42, .20)): screen(f"Side{sd}{k}", (.42, sd*.83, z), (sd*.62, -.55, 0) if sd > 0 else (-.62, -.55, 0), (0, 0, 1), .20, .115, (420, 240), 1.5)
        led = [emis("LedC", (.10, .85, 1.), 3.), emis("LedA", (1., .42, .06), 3.), emis("LedG", (.15, 1., .35), 2.5), emis("LedR", (1., .05, .03), 3.)]; e = np.array([.92, 0, .39])
        for i in range(46): y = r.uniform(-.56, .56); q = r.uniform(-.19, -.05); p = np.array([.56, 0, -.52])+e*q+np.array([0, y, 0]); b.box(p, (.018, .014, .012), led[i % 4] if r.random() < .45 else bolt)
        for i in range(9): y = -.5+.125*i; p = np.array([.40, y, -.585]); b.tube([p, p+[-.012, 0, .030]], .010, bolt, 8)
        for sd in (-1, 1):
            for i in range(14): a = .5+.42*r.random(); p = np.array([r.uniform(.05, .5), sd*1.02*math.cos(a), 1.02*math.sin(a)*(1 if i % 3 else -.4)]); b.box(p, (.05, .03, .03), led[i % 3] if i % 2 else dk)
        s.o = b.obj("cockpit", angle=40); g = MB(); k, t, out = mat("InGlass"); fr = t.n('Fresnel', {'IOR': 1.12}).outputs[0]; t.set(out.inputs[0], t.n('MixShader', {0: t.m('MULTIPLY', fr, .35), 1: t.n('BsdfTransparent', {0: (.93, .97, .98)}), 2: t.n('BsdfGlossy', {0: (1, 1, 1), 1: .02})})); g.lathe([(.74*q, x0+.05+.30*math.sqrt(max(0, 1-(q*.985)**2))) for q in np.linspace(0, 1, 14)], (0, 0, 0), 'x', k, 64); s.glass = g.obj("inglass"); s.glass.visible_shadow = False
        s.root = empty("cockpit"); parts = [s.o, s.glass]
        if crew:
            for y, sk, hr, h in ((-.30, 'a', 'short02', 1.76), (.30, 'b', 'short04', 1.72)): p = Crew(Person(h, sk, 'coverall', top=(.020, .036, .075), leg=(.020, .036, .075), headset=True, hair=hr), y); s.crew.append(p); parts += [q[0] for q in p.p.parts]
        parent(parts, s.root); L = [light('AREA', 1.6, (.45, .85, 1.), .3, (.52, 0, -.30), (-.3, 0, .1)), light('POINT', .5, (1., .55, .25), .1, (-.35, 0, .85)), light('POINT', .35, (.4, .8, 1.), .08, (.2, .5, -.2))]; parent(L, s.root); s.L = L; s.e0 = [l.data.energy for l in L]
    def screens(s, t, depth, k=1., **son):
        s.scr["Sonar"][0].draw(sonar_img(t, **son)*k); s.scr["Depth"][0].draw(depth_img(depth)*k)
        for i, n in enumerate([n for n in s.scr if n[:2] in ("Sy", "Si")]): s.scr[n][0].draw(sys_img(t, seed=i)*k)
        for l, e in zip(s.L, s.e0): l.data.energy = e*(.12+.88*k)
    def pose(s, loc, yaw=0., pitch=0., roll=0.): s.root.location = loc; s.root.rotation_euler = (roll, pitch, yaw); return s
