"""Models for the Kolkata under-river metro film: train, tunnel rings, digging machine, Howrah Bridge, boats, old houses."""
import sys, os, math
OE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "oceanic-express", "blender")
for p in ("film", "lib"): sys.path.insert(0, os.path.join(OE, p))
from sets import *
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LOGO = os.path.join(OE, "assets_brand", "justknowit_white_horizontal.png")
R0, R1, RING = 2.80, 3.08, 1.4                        # tunnel inside radius, outside radius, ring width (m)

def worn(name, col, rough=.5, metal=0., dirt=.4, scale=1.2, dark=(.05, .04, .03), bump=.15):
    """Paint, steel or plaster with grime that gathers unevenly."""
    m, t, out = new_mat(name); P = t.n('ShaderNodeTexCoord').outputs['Object']; g = t.noise(P, scale, 7, .65); s = t.noise(t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (3, 3, .25)}), scale, 5, .6)
    k = t.math('MULTIPLY', t.ramp(t.math('ADD', t.math('MULTIPLY', g, .6), t.math('MULTIPLY', s, .4)), .46, .72), dirt)
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(k, col, dark), 'Roughness': t.math('ADD', rough, t.math('MULTIPLY', k, .3)), 'Metallic': metal, 'Normal': t.n('ShaderNodeBump', {'Height': g, 'Strength': bump, 'Distance': .02})})); return m
def glow(name, col, e):
    m, t, out = new_mat(name); x = t.n('ShaderNodeEmission', {0: col, 1: e}); t.set(out.inputs[0], x); return m
def picture(name, path, w, h, emit=0., rough=.4):
    """Flat sign with an image; transparent where the image is."""
    m, t, out = new_mat(name); im = t.img(path, t.n('ShaderNodeUVMap').outputs[0], extension='CLIP'); b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': im.outputs[0], 'Roughness': rough, 'Emission Color': im.outputs[0], 'Emission Strength': emit})
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: im.outputs[1], 1: t.n('ShaderNodeBsdfTransparent'), 2: b}))
    me = bpy.data.meshes.new(name); me.from_pydata([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]; me.materials.append(m); return link(bpy.data.objects.new(name, me))
def to_col(name, objs):
    c = bpy.data.collections.new(name)
    for o in objs:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    return c
def concrete(name="Concrete", col=(.42, .41, .39), rough=.8, scale=1.):
    m, t, out = new_mat(name); P = t.n('ShaderNodeTexCoord').outputs['Object']; a, b = t.noise(P, 1.1*scale, 8, .65), t.noise(P, 14*scale, 6, .7); pits = t.ramp(t.noise(P, 30*scale, 3, .5), .28, .36)
    c = t.mix(t.ramp(a, .35, .7), col, tuple(k*.62 for k in col)); c = t.mix(t.math('SUBTRACT', 1., pits), c, tuple(k*.4 for k in col)); h = t.math('ADD', t.math('MULTIPLY', b, .4), pits)
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Normal': t.n('ShaderNodeBump', {'Height': h, 'Strength': .3, 'Distance': .012})})); return m

# ------------------------------------------------------------------ metro train
def train(cars=3, L=20.6, lit=1., logo=True):
    """Runs along x, front at +x; rail level z=0, floor 1.1 m. Returns a collection."""
    st = worn("Steel", (.60, .62, .63), .26, .85, .15, .6); wh = worn("White", (.74, .76, .76), .25, 0, .12, .6); bl = simple("Blue", (.012, .085, .30), .22); rd = simple("Band", (.50, .012, .02), .25); dk = simple("Under", (.03, .03, .035), .6, .3); gl, t, out = new_mat("Pane")
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: t.ramp(t.n('ShaderNodeLayerWeight', {0: .35}).outputs[1], 0, 1, .08, .7), 1: t.n('ShaderNodeBsdfTransparent', {0: (.66, .78, .80)}), 2: t.n('ShaderNodeBsdfGlossy', {0: (.9, .95, 1), 1: .05})}))
    rub = simple("Rubber", (.012, .012, .014), .6); inn = simple("Inner", (.62, .62, .58), .5); seat = simple("Seat", (.02, .22, .30), .4); lamp = glow("CabinLight", (1, .93, .82), 7*lit); head = glow("Head", (1, .95, .85), 40*lit); tail = glow("Dest", (1, .45, .06), 5); objs = []
    W, H, Z = 1.44, 3.72, 1.02
    def section(k=1., dz=0.):                                  # half-tumblehome body outline (y, z)
        P = [(-1.36, Z), (-W, Z+.25), (-W, 2.45), (-1.38, 3.05), (-1.18, 3.42), (-.75, 3.64), (0, H), (.75, 3.64), (1.18, 3.42), (1.38, 3.05), (W, 2.45), (W, Z+.25), (1.36, Z)]; return [(y*k, Z+(z-Z)*(1-dz)) for y, z in P]
    for c in range(cars):
        x1 = -c*(L+.7); x0 = x1-L; q = MB(); front = c == 0; back = c == cars-1; doors = [x0+L*(i+.5)/4 for i in range(4)]; xe = x1-(1.5 if front else 0)
        # side skins with real openings
        for s in (-1, 1):
            y = s*W; cuts = sorted([(d-.68, d+.68, 'd') for d in doors]+[(a+.95, a+L/4-.95, 'w') for a in doors[:-1]]); u = x0
            for a, b, k in cuts+[(xe, xe, 'e')]:
                q.box(((u+a)/2, y, (Z+3.05)/2+.02), (a-u, .06, 3.05-Z), wh)
                if k == 'w': q.box(((a+b)/2, y, (Z+1.95)/2), (b-a, .06, 1.95-Z), wh); q.box(((a+b)/2, y, 2.98), (b-a, .06, .16), wh); q.box(((a+b)/2, y+s*.012, 2.42), (b-a+.10, .03, 1.0), gl); [q.box((a+(b-a)*f, y+s*.02, 2.42), (.05, .04, .98), rub) for f in (0, .5, 1)]; [q.box(((a+b)/2, y+s*.02, z), (b-a+.05, .04, .05), rub) for z in (1.94, 2.91)]
                if k == 'd':
                    q.box(((a+b)/2, y, 3.0), (b-a, .07, .12), st)
                    for sg in (-1, 1): cx = (a+b)/2+sg*.335; q.box((cx, y-s*.02, 1.42), (.64, .04, .78), st); q.box((cx, y-s*.02, 2.85), (.64, .04, .2), st); q.box((cx, y-s*.02, 2.28), (.44, .03, 1.0), gl); [q.box((cx+e*.27, y-s*.02, 2.28), (.10, .04, 1.0), st) for e in (-1, 1)]
                    q.box(((a+b)/2, y, 1.98), (.018, .05, 1.94), rub)
                u = b
            for z, h, m in ((1.20, .34, bl), (1.44, .07, rd), (3.13, .12, bl)):
                e = 0
                for a, b in zip([x0]+[d+.68 for d in doors], [d-.68 for d in doors]+[xe]): q.box(((a+b)/2, y+s*(.036 if z < 3 else -.02), z), (b-a, .012, h), m)
        # roof, floor, ends
        S = section(); top = S[3:10]; q.add([(x, y, z) for x in (x0, xe) for y, z in top], [(i, i+1, i+8, i+7) for i in range(6)], st, True); q.box(((x0+xe)/2, 0, Z), (xe-x0, 2.74, .12), dk); q.box(((x0+xe)/2, 0, 3.2), (xe-x0, 2.5, .05), inn)
        for x in np.arange(x0+1, xe-.4, 1.7): [q.box((x, s*.62, 3.165), (1.3, .16, .02), lamp) for s in (-1, 1)]
        for s in (-1, 1):
            for a in doors[:-1]: q.box((a+L/8, s*1.12, 1.52), (2.9, .46, .08), seat); q.box((a+L/8, s*1.36, 1.85), (2.9, .06, .5), seat); q.box((a+L/8, s*1.12, 1.30), (2.9, .1, .36), inn)
            q.tube([(x0+.4, s*.55, 2.92), (xe-.3, s*.55, 2.92)], .017, st, 8); [q.tube([(x, s*.55, 2.92), (x, s*.55, 1.08)], .016, st, 8) for x in np.arange(x0+1.6, xe-.4, 2.55)]
        q.box((x0+.05, 0, 2.05), (.08, 2.8, 2.0), wh)
        if not front: q.box((x1-.05, 0, 2.05), (.08, 2.8, 2.0), wh)
        if c: q.box((x1+.35, 0, 2.1), (.75, 2.0, 2.1), rub)
        # nose: smooth loft with a wraparound black screen
        if front:
            n = 9; V = []; pr = S
            for i in range(n): u = i/(n-1); k = 1-.20*u**2.6; x = xe+1.5*math.sin(u*math.pi/2)**.8; V += [(x-.55*max(0, (z-1.9)/1.8)**1.6*u, y*k, z-.10*u*max(0, z-3)) for y, z in pr]
            m = len(pr); F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; q.add(V, F, wh, True); E = V[-m:]; mid = lambda z: E[0][0]-.55*max(0, (z-1.9)/1.8)**1.6
            q.add(E, [tuple(range(m))], wh); f = lambda y, z, d=.02: (mid(z)+d-.06*abs(y)**2, y, z)
            def panel(pts, mat, d): q.add([f(y, z, d) for y, z in pts], [tuple(range(len(pts)))], mat)
            g2 = simple("Screen", (.006, .008, .010), .04)
            for a, b in ((-1.02, -.35), (-.35, .35), (.35, 1.02)): panel([(a, 1.98), (b, 1.98), (b*.93, 2.98), (a*.93, 2.98)], g2, .07); 
            panel([(-1.12, 1.12), (1.12, 1.12), (1.12, 1.62), (-1.12, 1.62)], bl, .06); panel([(-1.12, 1.64), (1.12, 1.64), (1.12, 1.72), (-1.12, 1.72)], rd, .06); panel([(-.62, 3.06), (.62, 3.06), (.58, 3.28), (-.58, 3.28)], g2, .08); panel([(-.42, 3.11), (.42, 3.11), (.40, 3.22), (-.40, 3.22)], tail, .09)
            for s in (-1, 1): panel([(s*.66, 1.76), (s*1.06, 1.76), (s*1.06, 1.90), (s*.66, 1.90)], head, .08); 
            q.box((mid(1)+.12, 0, .78), (.5, .32, .28), dk); q.box((xe+.7, 0, .72), (1.4, 2.3, .5), dk)
        # bogies and gear
        for b in (x0+3.1, x1-3.4):
            for s in (-1, 1):
                q.box((b, s*.98, .58), (3.0, .14, .30), dk); [q.lathe([(.05, -.07), (.40, -.07), (.43, -.05), (.43, .06), (.05, .06)], (b+e*1.1, s*.7175, .43), 'y', st, 28) for e in (-1, 1)]
        for x in (x0+7, x0+10, x0+13): q.box((x, 0, .66), (2.2, 2.4, .5), dk)
        for x in (x0+4.5, x1-6): q.box((x, 0, H+.12), (3.2, 1.7, .32), st)
        objs.append(q.obj(f"car{c}", 40))
        if logo:
            for s in (-1, 1):
                for a in (doors[1],): 
                    b = MB(); b.box((a+L/8, s*(W+.045), 1.55), (3.25, .02, .66), simple("SignRed", (.53, 0, .006), .3)); objs.append(b.obj("SignBoard")); o = picture("Logo", LOGO, 2.95, 2.95*131/919, .25); o.location = (a+L/8, s*(W+.06), 1.55); o.rotation_euler = (0, 0, 0 if s < 0 else math.pi); objs.append(o)
    return to_col("train", objs)

# ------------------------------------------------------------------ tunnel
def rings(x0, x1, a0=0., a1=360., name="Rings", mat=None, services=True, lights=4.2, lcol=(.45, .75, 1.), le=14, r0=R0, r1=R1):
    """Segmental lining along x between angles a0..a1 (degrees from +y, over the top); z=0 is the tunnel axis. Joints are real gaps."""
    m = mat or concrete(); q = MB(); n = int(round((x1-x0)/RING)); jt = simple("Joint", (.03, .03, .03), .9); r = np.random.default_rng(1)
    for i in range(n):
        off = 22.5*(i % 2)
        for k in range(8):
            a, b = off+k*45+.35, off+(k+1)*45-.35; a, b = (a, b) if a1-a0 >= 360 else (max(a, a0), min(b, a1))
            for a_, b_ in ((a, b), (a-360, b-360)):
                if a1-a0 < 360: a_, b_ = max(a_, a0), min(b_, a1)
                elif a_ < 0: continue
                if b_-a_ < 1: continue
                A = np.radians(np.linspace(a_, b_, max(2, int((b_-a_)/5)+1))); p = len(A); X = (x0+i*RING+.014, x0+(i+1)*RING-.014); V = [(x, R*math.cos(t), R*math.sin(t)) for x in X for R in (r0, r1) for t in A]
                F = [f for j in range(p-1) for f in ((j, j+1, 2*p+j+1, 2*p+j), (p+j, 3*p+j, 3*p+j+1, p+j+1), (j, p+j, p+j+1, j+1), (2*p+j, 2*p+j+1, 3*p+j+1, 3*p+j))]+[(0, 2*p, 3*p, p), (p-1, 2*p-1, 4*p-1, 3*p-1)]; q.add(V, F, m)
                for f in (.3, .7):                             # bolt pockets
                    t = A[0]+(A[-1]-A[0])*f; c = (x0+i*RING+.16, (r0-.001)*math.cos(t), (r0-.001)*math.sin(t)); Rm = np.array([[1, 0, 0], [0, -math.sin(t), math.cos(t)], [0, math.cos(t), math.sin(t)]]); q.box(c, (.16, .10, .012), jt, Rm)
    A = np.radians(np.linspace(a0, a1, 73)); V = [(x, (r1-.04)*math.cos(t), (r1-.04)*math.sin(t)) for x in (x0, x1) for t in A]; q.add(V, [(j, j+1, 74+j, 73+j) for j in range(72)], jt); o = [q.obj(name, 30)]
    if services:
        q = MB(); st = worn("RailSteel", (.38, .36, .34), .3, .9, .3); bed = concrete("Trackbed", (.30, .29, .28)); cab = simple("Cable", (.012, .012, .014), .5); tray = worn("Tray", (.4, .42, .42), .4, .7, .3); lm = glow("TunnelLight", lcol, le); full = a1-a0 >= 360; cx = (x0+x1)/2; LL = x1-x0; zb = -1.75
        w = math.sqrt(r0**2-zb**2)-.02; ylo = -w if full else 0; q.box((cx, (w+ylo)/2, zb-.2), (LL, w-ylo, .4), bed); q.box((cx, 0, zb-.45), (LL, 2.4 if full else .8, .5), bed)
        for s in (-1, 1): q.box((cx, s*.7175, zb+.10), (LL, .07, .15), st); q.box((cx, s*.7175, zb+.03), (LL, .15, .03), st)
        for x in np.arange(x0+.35, x1, .7): [q.box((x, s*.7175, zb+.01), (.2, .42, .05), bed) for s in (-1, 1)]
        for s in ((-1, 1) if full else (1,)):
            for z in (-.2, .05, .30): y = s*math.sqrt(r0**2-z*z)-s*.10; q.tube([(x0, y, z), (x1, y, z)], .035, cab, 6); [q.box((x, y+s*.02, z-.05), (.05, .2, .02), tray) for x in np.arange(x0+.7, x1, 1.4)]
            z = 1.35; y = s*(math.sqrt(r0**2-z*z)-.08)
            for x in np.arange(x0+lights/2, x1, lights): q.box((x, y, z), (1.2, .07, .10), lm)
            y = s*(math.sqrt(r0**2-1.1**2)-.32); q.box((cx, y, -1.12), (LL, .60, .06), tray); q.tube([(x0, y-s*.28, -.1), (x1, y-s*.28, -.1)], .02, tray, 6)
        o.append(q.obj("Services"))
    return o

def tbm(R=3.25, L=9.5, name="रचना", img=None, col=(.72, .74, .74), face=(.86, .30, .02)):
    """Earth-pressure shield, cutter face at +x, axis at z=0. Returns (root, rotating head)."""
    sh = worn(name+"Shield", col, .35, .2, .35, .5); fc = worn(name+"Face", face, .4, .3, .45, .8); hd = worn(name+"Hard", (.30, .30, .31), .3, .95, .3); bk = simple(name+"Black", (.012, .012, .013), .8); q = MB()
    q.lathe([(R*.90, -L), (R, -L), (R, -L*.5), (R+.015, -L*.5), (R+.015, -.5), (R, -.45), (R*.93, -.45), (.4, -.45)], (0, 0, 0), 'x', sh, 72); q.lathe([(R*.90, -L), (R*.90, -.6), (0.1, -.6)], (0, 0, 0), 'x', bk, 48)
    for x in (-L*.5, -L*.75): q.lathe([(R+.002, x-.03), (R+.03, x), (R+.002, x+.03)], (0, 0, 0), 'x', sh, 72)
    for k in range(24): a = k*math.tau/24; q.tube([(-L-.7, R*.80*math.cos(a), R*.80*math.sin(a)), (-L+.6, R*.80*math.cos(a), R*.80*math.sin(a))], .085, hd, 10)
    root = link(bpy.data.objects.new("tbm", None)); body = q.obj("Shield", 30); body.parent = root; q = MB(); q.lathe([(R*.985, -.42), (R*.985, .05), (R*.95, .16), (R*.86, .16), (R*.86, -.05), (R*.985, -.42)], (0, 0, 0), 'x', fc, 72); q.lathe([(R*.9, -.30), (0.01, -.30)], (0, 0, 0), 'x', bk, 48); q.lathe([(.82, -.3), (.82, .22), (.62, .36), (.01, .40)], (0, 0, 0), 'x', fc, 36)
    rot = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    for k in range(8):
        a = k*math.tau/8; M = rot(a); w = .62 if k % 2 == 0 else .40; p = lambda x, y, z: M@np.array([x, y, z]); q.box(p(-.02, 0, R*.54), (.34, w, R*.80), fc, M)
        for j, z in enumerate(np.linspace(1.05, R*.90, 6 if k % 2 == 0 else 4)):
            if k % 2 == 0: c = p(.20, 0, z); V = MB(); q.box(c, (.16, .30, .26), hd, M); n = 20; T = np.linspace(0, math.tau, n, endpoint=False); ring = [p(.20+.21*math.cos(t), e, z+.21*math.sin(t)) for e in (-.035, .035) for t in T]; q.add(ring, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(n, 2*n))], hd, True)
            for s in (-1, 1): q.box(p(.18, s*(w/2+.02), z+.12), (.26, .13, .22), hd, M)
    for r_ in (R*.62,): 
        for k in range(8): a = (k+.5)*math.tau/8; M = rot(a); q.box(M@np.array([-.06, 0, r_]), (.24, 1.0, .34), fc, M)
    head = q.obj("Cutter", 30, bevel=.012); head.parent = root
    if img:
        for s in (-1, 1):                                   # name painted on the curved flank
            w, h = 4.6, 1.75; n = 16; A = np.linspace(-h/2/R, h/2/R, n); me = bpy.data.meshes.new("name"); V = [(x, s*(R+.03)*math.cos(a), (R+.03)*math.sin(a)) for a in A for x in ((-w/2, w/2) if s < 0 else (w/2, -w/2))]; me.from_pydata(V, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)]); uv = me.uv_layers.new()
            for i in range(n-1):
                for j, c in enumerate([(0, i), (1, i), (1, i+1), (0, i+1)]): uv.data[i*4+j].uv = (c[0], c[1]/(n-1))
            me.materials.append(picture_mat(img)); o = link(bpy.data.objects.new("Name", me)); o.location.x = -4.6; o.parent = root
    return root, head
def picture_mat(path, emit=0.):
    m, t, out = new_mat("Pic"); im = t.img(path, t.n('ShaderNodeUVMap').outputs[0], extension='CLIP'); t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: im.outputs[1], 1: t.n('ShaderNodeBsdfTransparent'), 2: t.n('ShaderNodeBsdfPrincipled', {'Base Color': im.outputs[0], 'Roughness': .4, 'Emission Color': im.outputs[0], 'Emission Strength': emit})})); return m

# ------------------------------------------------------------------ Howrah Bridge
def howrah(lights=0.):
    """Balanced cantilever: towers 82 m high, 457 m apart, deck hung from the lower chord. Runs along x."""
    st = worn("BridgeSteel", (.30, .315, .33), .55, .4, .35, .05, (.13, .08, .05)); rd = simple("Deck", (.05, .05, .055), .8); q = MB(); T, E, zb = 228.5, 328., 24.
    def top(x):
        x = abs(x)
        if x > T: u = (x-T)/(E-T); return 82-(82-31)*u**.80
        u = (T-x)/T; return 82-(82-43)*min(1, u/.75)**.72 if u < .75 else 43-1.5*(u-.75)
    def beam(a, b, w): a, b = np.array(a, float), np.array(b, float); d = b-a; l = np.linalg.norm(d); d /= l; s = np.array([0, 1., 0]) if abs(d[1]) < .9 else np.array([0, 0, 1.]); u = np.cross(s, d); u /= np.linalg.norm(u); v = np.cross(d, u); q.box((a+b)/2, (w, w, l), st, np.stack([u, v, d], 1))
    N = 34; X = np.concatenate([np.linspace(-E, -T, 7)[:-1], np.linspace(-T, T, 29), np.linspace(T, E, 7)[1:]])
    for y in (-11.5, 11.5):
        for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
            za, zc = top(a), top(b); beam((a, y, za), (b, y, zc), 1.5); beam((a, y, zb), (b, y, zb), 1.4); m = (a+b)/2; left = (a < -T) or (0 > a >= -T and False); up = (b <= -T) or (0 <= a < T)
            # K-bracing, leaning towards the nearest tower
            ma, mb = (za+zb)/2, (zc+zb)/2; tw = min((-T, T), key=lambda k: abs(k-m)); (p, r_) = ((a, za), (b, zc)) if abs(a-tw) > abs(b-tw) else ((b, zc), (a, za)); beam((p[0], y, zb), (r_[0], y, (r_[1]+zb)/2), .8); beam((p[0], y, p[1]), (r_[0], y, (r_[1]+zb)/2), .8)
        for x in X: beam((x, y, zb), (x, y, top(x)), 2.4 if abs(abs(x)-T) < 1 else .75); beam((x, y, zb), (x, y, 15.), .30)
    for x in X: 
        for z in (zb, top(x)): beam((x, -11.5, z), (x, 11.5, z), .7)
        if top(x) > 40: beam((x, -11.5, zb+7), (x, 11.5, top(x)), .5); beam((x, 11.5, zb+7), (x, -11.5, top(x)), .5)
    for s in (-1, 1):
        for y in (-11.5, 11.5): q.box((s*T, y, 10), (7, 6, 28), concrete("Pier", (.36, .33, .29)))
        q.box((s*T, 0, 1), (18, 36, 9), concrete("Pier2", (.36, .33, .29))); q.box((s*(E+3), 0, 13), (12, 30, 28), concrete("Pier3", (.36, .33, .29)))
    q.box((0, 0, 14.6), (2*E+300, 30, 1.1), rd); [q.box((0, y, 15.8), (2*E+300, .25, 1.2), st) for y in (-15, 15)]
    o = [q.obj("Howrah")]
    if lights:
        g = MB(); m = glow("BridgeLamp", (1, .62, .25), lights)
        for x in X:
            for y in (-12.6, 12.6): g.box((x, y, top(x)-1), (.6, .5, .6), m); g.box((x, y, zb), (.7, .5, .5), m)
        o.append(g.obj("BridgeLamps"))
    return o

# ------------------------------------------------------------------ boats
def hull(q, L, W, D, m, sheer=.9, n=25, full=1.6, mi=None):
    V = []; k = 9
    for i in range(n):
        u = 2*i/(n-1)-1; w = W/2*(1-abs(u)**(2*full))**.75+.02; zt = sheer*abs(u)**2.6; zk = -D*(1-abs(u)**3)
        for j in range(k): a = math.pi*(j/(k-1)-.5); V.append((u*L/2, w*math.sin(a), zt+(zk-zt)*max(0, math.cos(a))**.55))
    q.add(V, [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(k-1)], m, True); q.add([(V[i*k+j][0], V[i*k+j][1]*.95, V[i*k][2]-.22) for i in range(n) for j in (0, k-1)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)], mi or m)
def nouka(seed=0):
    r = np.random.default_rng(seed); wd = worn(f"BoatWood{seed}", [(.11, .055, .028), (.05, .07, .075), (.16, .08, .03)][seed % 3], .6, 0, .5, 1.5); mt = worn(f"Mat{seed}", (.42, .29, .13), .9, 0, .4, 3.); bm = worn(f"Bamboo{seed}", (.40, .28, .12), .6, 0, .3, 4); q = MB(); hull(q, 9.5, 2.1, .65, wd, 1.15); n = 13; A = np.linspace(-.12, math.pi+.12, n); V = [(x, 1.0*math.cos(a), .25+1.25*math.sin(a)) for x in np.linspace(-2.4, 1.2, 7) for a in A]; q.add(V, [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(6) for j in range(n-1)], mt, True)
    for x in np.linspace(-2.4, 1.2, 5): q.tube([(x, 1.03*math.cos(a), .25+1.28*math.sin(a)) for a in A], .035, bm, 6)
    q.tube([(-4.2, .3, .9), (-5.6, 1.4, -.9)], .045, bm, 6); q.tube([(3.2, 0, 0), (3.2, 0, 3.6)], .04, bm, 6)
    # boatman: simple seated figure under a cloth
    sk = simple("Skin", (.14, .065, .035), .6); cl = simple(f"Cloth{seed}", [(.7, .68, .62), (.55, .10, .06), (.08, .22, .38)][seed % 3], .9); q.lathe([(.05, 0), (.26, .05), (.24, .35), (.20, .7), (.12, .86), (.05, .9)], (-3.5, 0, .55), 'z', cl, 14); q.lathe([(.01, -.13), (.09, -.09), (.115, 0), (.09, .09), (.01, .13)], (-3.5, 0, 1.58), 'z', sk, 14); q.tube([(-3.45, -.18, 1.3), (-3.9, .2, 1.05), (-4.2, .3, .95)], .045, sk, 8)
    return to_col(f"nouka{seed}", [q.obj("Nouka")])
def ferry():
    wh = worn("FerryWhite", (.70, .70, .66), .45, 0, .4, .7); bl = worn("FerryBlue", (.02, .12, .26), .5, 0, .4, .7); rf = worn("FerryRoof", (.05, .30, .27), .6, 0, .4, .7); dk = simple("FerryDark", (.02, .02, .025), .3); ty = simple("Tyre", (.015, .015, .015), .9); q = MB(); hull(q, 23, 5.4, 1.1, bl, 1.1, full=2.6, mi=dk); q.box((-1, 0, .55), (17, 5.0, .5), wh)
    for x in np.linspace(-9, 7, 9): [q.box((x, s*2.35, 1.7), (.12, .12, 2.0), wh) for s in (-1, 1)]
    q.box((-1, 0, 2.75), (17.6, 5.3, .16), rf); q.box((5.6, 0, 3.7), (2.6, 2.6, 1.7), wh); q.box((5.75, 0, 3.95), (2.45, 2.66, .7), dk); q.box((5.5, 0, 4.62), (3.2, 3.1, .12), rf); [q.box((-1, s*2.42, 1.15), (16.5, .06, .06), wh) for s in (-1, 1)]; r = np.random.default_rng(3)
    for i in range(46): x, y = r.uniform(-8.5, 4.5), r.uniform(-1.9, 1.9); c = simple(f"Pax{i%7}", [(.5, .1, .06), (.6, .55, .45), (.05, .16, .3), (.55, .32, .05), (.12, .25, .1), (.3, .05, .2), (.65, .65, .6)][i % 7], .9) if i < 7 else bpy.data.materials[f"Pax{i%7}"]; q.lathe([(.12, 0), (.19, .5), (.21, .85), (.06, .95)], (x, y, .8), 'z', c, 8); q.lathe([(.01, -.12), (.10, 0), (.01, .13)], (x, y, 1.86), 'z', dk, 8)
    for x in np.linspace(-9, 8, 8): [q.lathe([(.18, -.1), (.34, -.12), (.34, .12), (.18, .1)], (x, s*2.75, .15), 'y', ty, 14) for s in (-1, 1)]
    return to_col("ferry", [q.obj("Ferry")])

# ------------------------------------------------------------------ old Kolkata houses
PLASTER = [(.52, .30, .10), (.46, .16, .10), (.55, .47, .32), (.18, .32, .30), (.50, .36, .26), (.40, .42, .36)]
def house(i, w=7., d=9., floors=3, name="House", lit=.15):
    """Plaster town-house with green louvred shutters, balcony and parapet; front faces -y, origin at the front-bottom centre."""
    r = np.random.default_rng(i); c = PLASTER[i % 6]; m, t, out = new_mat(f"Plaster{i}"); P = t.n('ShaderNodeTexCoord').outputs['Object']; a, b = t.noise(P, .55, 8, .68), t.noise(t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (2.2, 2.2, .16)}), 1., 6, .6)
    bk = t.n('ShaderNodeTexBrick', {'Vector': t.n('ShaderNodeMapping', {'Vector': P, 'Rotation': (math.pi/2, 0, 0)}), 'Color1': (.28, .09, .05, 1), 'Color2': (.20, .07, .045, 1), 'Mortar': (.20, .17, .14, 1), 'Scale': 4.}).outputs[0]
    k = t.mix(t.ramp(b, .48, .72, 0, .75), c, tuple(q*.22 for q in c)); k = t.mix(t.ramp(a, .60, .63), k, bk); t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': k, 'Roughness': .88, 'Normal': t.n('ShaderNodeBump', {'Height': t.math('SUBTRACT', a, t.math('MULTIPLY', t.ramp(a, .60, .63), .3)), 'Strength': .5, 'Distance': .05})}))
    tr = worn(f"Trim{i}", tuple(min(.7, q*1.5+.1) for q in c), .8, 0, .5, 1.); sh = worn(f"Shutter{i}", [(.02, .13, .08), (.03, .16, .18), (.16, .06, .025)][i % 3], .6, 0, .5, 2.); dk = simple("Inside", (.01, .009, .008), .9); wm = glow("Lamp", (1, .55, .2), 2.2); ir = simple("BalconyIron", (.02, .025, .025), .5, .5); H = 3.4; q = MB(); q.box((0, d/2, H*floors/2), (w, d, H*floors), m); n = max(2, int(w/2.2))
    for f in range(floors):
        z = f*H
        for j in range(n):
            x = -w/2+w*(j+.5)/n; ww, hh = 1.05, 2.0 if f else 2.35; zc = z+(1.65 if f else 1.2); on = r.random() < lit; q.box((x, -.005, zc), (ww, .06, hh), wm if on else dk); q.box((x, -.06, zc+hh/2+.12), (ww+.4, .22, .16), tr); q.box((x, -.05, zc-hh/2-.05), (ww+.3, .18, .10), tr)
            op = r.uniform(.1, 1.4) if f else .05
            for s in (-1, 1):
                a = op if r.random() < .7 else 2.4; hx = x+s*ww/2; dx, dy = -s*math.cos(a), -math.sin(a); R = np.array([[dx, -dy, 0], [dy, dx, 0], [0, 0, 1.]]); cc = (hx+dx*.26, -.06+dy*.26, zc); q.box(cc, (.50, .045, hh), sh, R); [q.box((cc[0], cc[1], zc-hh/2+e), (.42, .075, .03), sh, R) for e in np.arange(.15, hh-.1, .16)]
        q.box((0, -.08, z+H-.12), (w+.12, .28, .18), tr)
        if f and r.random() < .75:                          # balcony with thin iron rails
            q.box((0, -.55, z+.02), (w*.86, 1.1, .14), tr); [q.box((x, -1.05, z+.55), (.025, .025, .95), ir) for x in np.arange(-w*.42, w*.42, .16)]; q.box((0, -1.05, z+1.05), (w*.86, .05, .05), ir); [q.box((x, -.5, z-.2), (.10, .9, .30), tr) for x in (-w*.36, 0, w*.36)]
    q.box((0, d/2, H*floors+.35), (w+.1, d+.1, .7), m); q.box((0, -.04, H*floors+.72), (w+.3, .4, .12), tr); q.lathe([(.55, 0), (.6, .1), (.6, 1.1), (.2, 1.35)], (r.uniform(-w/3, w/3), d*.4, H*floors+.4), 'z', simple("Tank", (.015, .015, .017), .5), 20)
    return q.obj(f"{name}{i}", 30)
