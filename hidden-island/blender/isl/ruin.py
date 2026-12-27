"""What the storm does to the ship and to everything on her: a topmast that goes over the side, canvas in rags, gaps in the bulwark, cargo loose on the deck.
fell() and wreck() change the one ship model, so every picture after the wave shows the same damage."""
from isl.company import *; from isl.storm import Droplets, Burst; from isl.gash import *
FX = S.MASTS[2][0]; FH = S.MASTS[2][1]
ZC = lambda: D(FX)-.5+FH*.30      # where the foremast breaks
def basis(o): return o.matrix_basis.copy()
def vis(o, hide):
    o.hide_render = hide
    for c in o.children:
        if c.name.startswith('inkshell'): c.hide_render = hide
def trim_mesh(o, test):
    """Delete the vertices for which test(co in ship space) is true. Returns how many went."""
    M = basis(o); bm = bmesh.new(); bm.from_mesh(o.data); k = [v for v in bm.verts if test(M@v.co)]; n = len(k)
    if n: o.data = o.data.copy(); bmesh.ops.delete(bm, geom=k, context='VERTS'); bm.to_mesh(o.data)
    bm.free(); return n
def tongue(p, d, L, w, m, parent, up=(0, 0, 1)):
    """One splinter: a flat tapering tongue of raw wood from p along d."""
    d = Vector(d).normalized(); sd = d.cross(Vector(up)); sd = sd.normalized() if sd.length > 1e-3 else Vector((1, 0, 0)); p = Vector(p); V = [p-sd*w, p+sd*w, p+d*L*.55+sd*w*.7, p+d*L, p+d*L*.6-sd*w*.55]
    o = mesh('splint', [v[:] for v in V], [(0, 1, 2, 3, 4)], m, parent=parent); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .05; s.offset = 0; return ink(o, .012) or o
def fell(E):
    """Take the foremast apart at ZC. Returns the pivot that carries everything above the break: rotate it about x and the mast goes over the starboard side."""
    G_ = E.root; z = ZC(); top = empty('topmast', (FX-.06, 0, z), G_); raw = mat('graw', '#dcae6c', .45, .8, scale=9, rnd=.35); r = random.Random(4); zone = lambda c: 5.2 < c.x < 17 and c.z > z
    for o in [o for o in list(G_.children) if o.type == 'MESH' and o.data.vertices and o is not top]:
        M = basis(o); P = [M@Vector(q) for q in o.bound_box]; xa, xb = min(p.x for p in P), max(p.x for p in P); za, zb = min(p.z for p in P), max(p.z for p in P); ya, yb = min(p.y for p in P), max(p.y for p in P)
        if zb < z or xb < 5.2 or xa > 17: continue
        if za > z and xa > 5.2 and xb < 17.5: o.parent = top; o.location -= top.location; continue
        if 9.5 < xa and xb < 11.5 and yb-ya < 1.6 and za < z:      # the mast itself: cut clean, then splintered
            q = o.copy(); q.data = o.data.copy(); G_.users_collection[0].objects.link(q)
            for ob, side in ((o, True), (q, False)):
                if ob is o: o.data = o.data.copy()
                bm = bmesh.new(); bm.from_mesh(ob.data); I = M.inverted(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=I@Vector((FX, 0, z)), plane_no=(I.to_3x3()@Vector((0, 0, 1))).normalized(), clear_outer=side, clear_inner=not side); bm.to_mesh(ob.data); bm.free()
            q.parent = top; q.location = o.location-top.location; continue
        if xa < 5.2 or xb > 17 or za < z:      # rope and ratline sheets shared by all three masts
            c = o.copy(); c.data = o.data.copy(); G_.users_collection[0].objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (zone(M@v.co) and (M@v.co).z > D(FX)-.5+FH*.535)], context='VERTS'); bm.to_mesh(c.data); n = len(bm.faces); bm.free()
            if n: c.parent = top; c.location = o.location-top.location
            else: bpy.data.objects.remove(c)
            trim_mesh(o, lambda p: (3. < p.x < 32 and p.z > z) or (13.5 < p.x and p.z > z-1.) or (7.4 < p.x < 12. and abs(p.y) > .45 and p.z > S.rail(p.x)-.12))
    for k in range(13):
        a = 2*math.pi*k/13; e = Vector((math.cos(a), math.sin(a), 0)); tongue(Vector((FX-.06, 0, z-.05))+e*.24, e*.10+Vector((0, 0, 1)), r.uniform(.25, .95), .07, raw, G_, e); tongue(e*.22+Vector((0, 0, .05)), e*.05-Vector((0, 0, 1)), r.uniform(.12, .5), .06, raw, top, e)
    return top
def tatter(E, which=(0, 1, 3, 4), k=.10, seed=2):
    """Sails after a storm: holes, long rips from the foot, streaming edges."""
    for n, i in enumerate(which):
        o = E.K['sails'][i]; o.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); C = np.array([v.co[:] for v in bm.verts]); y0, y1, z0, z1 = C[:, 1].min(), C[:, 1].max(), C[:, 2].min(), C[:, 2].max(); kill = []
        for f in bm.faces:
            c = f.calc_center_median(); u = (c.y-y0)/(y1-y0); v = (c.z-z0)/(z1-z0); q = noise.noise(Vector((u*4.2, v*1.7, seed+n*7.3)))+.5*noise.noise(Vector((u*13, v*3.5, seed+n))); rip = .30*max(0, 1-v*1.25)*(1+math.sin(u*31+n*2))*.5
            if q+rip+.22*(1-v)**2 > k+.24 and v < .93: kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
BITES = ((-4.2, -1, 1.5, .95), (4.3, -1, 1.2, .75), (-1.0, 1, 1.0, .7), (8.4, 1, 1.5, .85), (-15.5, -1, 1.3, .7))
def bite(E, L=BITES, seed=5):
    """Gaps knocked out of the bulwark: (x, side, half length, depth)."""
    G_ = E.root; r = random.Random(seed); raw = mat('graw', '#dcae6c', .45, .8, scale=9, rnd=.35); ok = mat('gplank', '#8a5230', .45, .7, scale=6, rnd=.3); inb = lambda p, m=0.: any(p.y*s > .5 and abs(p.x-x) < w and p.z > S.rail(x)-dp*(1-.55*((p.x-x)/w)**2)-m for x, s, w, dp in L)
    for o in list(G_.children):
        if o.type == 'MESH' and (o.name.startswith('hull') or (o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'trimred' and o.dimensions.x > 10 and o.dimensions.y < 9)): trim_mesh(o, lambda p: inb(p, .02))
    for x, s, w, dp in L:
        for i in range(int(w*16)):
            a = x+w*r.uniform(-1.12, 1.12); e = min(1, abs(a-x)/w); z = S.rail(x)-dp*(1-.55*e*e)-.10; X_, y_ = S.hp(a, z); d = Vector((.9*(1 if a < x else -1)*e**2+r.uniform(-.25, .25), s*r.uniform(-.1, .45), 1-.6*e)); tongue((X_, s*(y_-.10), z), d, r.uniform(.25, .75), .10, (raw, ok, raw)[i % 3], G_, (0, 1, 0))
def litter_deck(E, n=54, seed=3, keep=lambda x, y: True, x0=-20, x1=18):
    """Broken wood and cordage where it was thrown."""
    r = random.Random(seed); M_ = S.mats(); raw = mat('graw', '#dcae6c', .45, .8, scale=9, rnd=.35); ok = mat('gplank', '#8a5230', .45, .7, scale=6, rnd=.3); sl = mat('ragsail', '#e6dabc', .3, .9)
    for i in range(n):
        x = r.uniform(x0, x1); w = max(.3, S.half(x)*.88-.4); y = r.uniform(-w, w)
        if not keep(x, y) or 12.8 < x < 14.2 or -9.4 < x < -7.6: continue
        L = r.uniform(.35, 1.7); ink(box((L, r.uniform(.10, .24), .05), (x, y, D(x)+.05+.02*(i % 4)+.35*(hatch(x, y) > .1)), (raw, ok, ok, M_['trim'])[i % 4], .008, (R(r.uniform(-4, 4)), R(r.uniform(-3, 3)), r.uniform(0, 6.3)), E.root), .012)
    for i in range(7):
        x = r.uniform(x0+1, x1-2); y = r.uniform(-2.6, 2.6)*min(1, S.half(x)/4.5)
        if not keep(x, y) or 12.6 < x < 14.4 or -9.6 < x < -7.4: continue
        P = [(x, y)]; a = r.uniform(0, 6.3)
        for _ in range(26): a += r.uniform(-.7, .7); P.append((P[-1][0]+.17*math.cos(a), max(-3, min(3, P[-1][1]+.17*math.sin(a)))))
        tube([(u, v, D(u)+.05) for u, v in P if abs(D(u)-D(x)) < .6], .035, M_['ropel'], 6, E.root)
ANG = 139.      # the topmast at rest: hanging from the stump, across the starboard rail, its head in the sea
def wreck(E, hole=True, deck=True, keep=lambda x, y: True):
    """The ship as the wave left her. Call before the picture starts, instead of gash()."""
    top = fell(E); top.rotation_euler = (R(ANG), R(4), R(-7)); tatter(E); [tatter(E, (i,), .02, 9) for i in (6, 7)]; bite(E)
    if deck: litter_deck(E, keep=keep)
    if hole: gash(E)
    return top
class Before:
    """Two states of one ship. b = Before(E); change her; b.done(); then b.show(True) = damaged, b.show(False) = whole."""
    def __init__(s, E):
        s.E = E; s.had = {o: (o.data.copy() if o.type == 'MESH' and len(o.data.vertices) > 200 else o.data, o.hide_render) for o in E.root.children_recursive}; s.nx = len(E.sea.extra)
    def done(s):
        E = s.E; s.new = [o for o in E.root.children_recursive if o not in s.had]; s.new = [(o, o.hide_render) for o in s.new]; s.old = []
        for o, (d, h) in s.had.items():
            if o.type != 'MESH': continue
            if len(o.data.vertices) != len(d.vertices): q = o.copy(); q.data = d; q.name = 'whole'; E.root.users_collection[0].objects.link(q); s.old.append((q, h)); s.new.append((o, o.hide_render))
            elif o.hide_render != h: s.old.append((o, h))
        for i in range(s.nx, len(E.sea.extra)): fn = E.sea.extra[i]; E.sea.extra[i] = (lambda fn: lambda X, Y, Z, F: fn(X, Y, Z, F) if s.on else (Z, F))(fn)
        s.on = None; s.show(False); return s
    def show(s, on):
        if on == s.on: return
        s.on = on; [vis(o, h or not on) for o, h in s.new]; [vis(o, h or on) for o, h in s.old]
class Chips:
    """Planks and splinters thrown out of a blow; they tumble and fall. Everything in the space of `parent`."""
    def __init__(s, parent, c, size, v, t0, n=40, seed=1, big=1., g=9.81/BIG, spread=(1., 1., 1.)):
        r = random.Random(seed); raw = mat('graw', '#dcae6c', .45, .8, scale=9, rnd=.35); ok = mat('gplank', '#8a5230', .45, .7, scale=6, rnd=.3); s.t0 = t0; s.g = g; s.L = []
        for i in range(n):
            L = big*r.uniform(.12, 1.)*(1 if i % 4 else 1.9); o = ink(box((L, big*r.uniform(.07, .20), big*.045), (0, 0, 0), (raw, ok)[i % 2], .006, parent=parent), .012); k = r.uniform(.35, 1.15)
            s.L.append((o, Vector([a+b*r.uniform(-1, 1) for a, b in zip(c, size)]), Vector([a*k+q*r.gauss(0, 1) for a, q in zip(v, spread)]), Vector([r.uniform(-7, 7) for _ in range(3)]), Vector([r.uniform(0, 6) for _ in range(3)]), r.uniform(0, .10)))
    def at(s, t):
        for o, p, v, w, a, dl in s.L:
            u = t-s.t0-dl; vis(o, u <= 0)
            if u > 0: o.location = p+v*u+Vector((0, 0, -s.g*.5*u*u)); o.rotation_euler = a+w*u
class RollVoy:
    """A roll written by hand, and what it does to feet: the same sliding law as the simulated voyage."""
    def __init__(s, roll, T=8., t0=-4., grip=.62):
        s.roll = roll; s.dt = 1/120; s.t0 = t0; q = v = 0.; A = []
        for i in range(int((T-t0)/s.dt)+2):
            g = -9.81*math.sin(R(roll(t0+i*s.dt))); g = 0 if abs(g) < 1.0 and abs(v) < .12 else g*grip; v += (g-1.5*v-1.1*q)*s.dt; q += v*s.dt; A.append(q)
        s.A = A
    def at(s, t): z = np.zeros(8); z[3] = s.roll(t); z[7] = (s.roll(t+.02)-s.roll(t-.02))/.04; return z
    def slide(s, t): u = max(0, min(len(s.A)-1.01, (t-s.t0)/s.dt)); i = int(u); return s.A[i]+(s.A[i+1]-s.A[i])*(u-i)
class Cargo:
    """Everything that was lashed down and is not any more. L = [(kind, x, y, variation)]; each piece slides or rolls across the deck by its own weight and friction, and hits the bulwark."""
    MU = dict(cannon=.05, barrel=.03, crate=.17, sack=.24, fruit=.015, cheese=.03, bucket=.05); HALF = dict(cannon=1.05, barrel=.40, crate=.40, sack=.36, fruit=.09, cheese=.2, bucket=.18)
    def __init__(s, ship, L, roll, T=8., t0=-1.2, seed=1):
        M_ = S.mats(); s.sh = ship; s.t0 = t0; s.dt = 1/120; s.I = []; r = random.Random(seed); col = ('#d8762a', '#b93a2c', '#c9a43a')
        for i, (k, x, y, q) in enumerate(L):
            g = empty('loose', (x, y, D(x)), ship.root); R_ = 0
            if k == 'cannon': S.cannon(M_, g, (0, 0, 0), 90*(1 if q > 0 else -1))
            elif k == 'barrel':
                g2 = empty('roll', (0, 0, .34), g); R_ = .34; b = lathe([(.02, -.42), (.27, -.42), (.34, -.2), (.36, 0), (.34, .2), (.27, .42), (.02, .42)], M_['spar'], 18, g2); b.rotation_euler = (0, R(90), 0); ink(b, .015)
                for z in (-.22, .22): h = lathe([(.352, z-.035), (.366, z), (.352, z+.035)], M_['iron'], 18, g2); h.rotation_euler = (0, R(90), 0)
            elif k == 'crate':
                a = .62+.16*(i % 3); ink(box((a, a, a*.86), (0, 0, a*.43), M_['deck'], .03, (0, 0, 0), g, True), .015); [ink(box((a*1.03, .09, a*.88), (0, sy*a*.40, a*.43), M_['spar'], .01, parent=g), .01) for sy in (-1, 1)]
            elif k == 'sack': ink(sphere(.34, (0, 0, .22), mat('sackcl', '#cdb484', .35, .9, scale=7), 18, (1.15, .85, .72), g), .014); ink(tube([(.30, 0, .30), (.46, 0, .40)], [.10, .13], mat('sackcl', '#cdb484'), 9, g), .01)
            elif k == 'fruit': g2 = empty('roll', (0, 0, .085), g); R_ = .085; ink(sphere(.085, (0, 0, 0), mat(f'fruit{i % 3}', col[i % 3], .25, .4), 12, parent=g2), .007); box((.02, .02, .05), (0, 0, .09), M_['spar'], parent=g2)
            elif k == 'cheese': g2 = empty('roll', (0, 0, .20), g); R_ = .20; b = lathe([(.001, -.09), (.19, -.09), (.20, -.05), (.20, .05), (.19, .09), (.001, .09)], mat('cheese', '#e3b23c', .3, .6), 20, g2); b.rotation_euler = (0, R(90), 0); ink(b, .01)
            elif k == 'bucket': g2 = empty('roll', (0, 0, .17), g); R_ = .17; b = lathe([(.001, -.16), (.13, -.16), (.18, .16), (.16, .16), (.12, -.13), (.001, -.13)], M_['spar'], 16, g2); b.rotation_euler = (0, R(90), 0); ink(b, .01)
            if k in ('crate', 'sack'): g.rotation_euler[2] = r.uniform(-.5, .5)
            lim = S.half(x)*.93-.32-s.HALF[k]; mu = s.MU[k]; Y = y; v = 0.; A = []; hits = []
            for n in range(int((T-t0)/s.dt)+2):
                a = R(roll(t0+n*s.dt)); f = -9.81/BIG*math.sin(a)*(.8 if k == 'cannon' else .9); fr = mu*9.81/BIG
                if abs(v) < .02 and abs(f) < fr*1.4: v = 0.
                else: v += (f-math.copysign(min(fr, abs(f)+9), v if abs(v) > .02 else f))*s.dt
                Y += v*s.dt
                if abs(Y) > lim: hits.append((t0+n*s.dt, v)) if abs(v) > .6 else 0; Y = math.copysign(lim, Y); v *= -.28
                A.append(Y)
            s.I.append((g, k, x, y, R_, A, r.uniform(-.10, .10), g.rotation_euler[2], hits, i, r.uniform(-.5, .5)))
    def y(s, i, t): A = s.I[i][5]; u = max(0, min(len(A)-1.01, (t-s.t0)/s.dt)); j = int(u); return A[j]+(A[j+1]-A[j])*(u-j)
    def at(s, t):
        for n, (g, k, x, y0, R_, A, dx, yaw, hits, i, sp) in enumerate(s.I):
            y = s.y(n, t); X_ = x+dx*(y-y0); hop = sum(.10*math.exp(-(t-a)*6)*abs(math.sin((t-a)*13)) for a, v in hits if t > a); g.location = (X_, y, D(X_)+hop*(k != 'cannon')+.02); g.rotation_euler[2] = yaw+(sp*(y-y0) if k in ('crate', 'sack') else 0)+.05*math.sin(y*2+i)
            if R_: g.children[0].rotation_euler[0] = -(y-y0)/R_
            if k == 'cannon': g.rotation_euler[0] = R(3*sum(math.exp(-(t-a)*5)*math.sin((t-a)*20) for a, v in hits if t > a))
def grab(p, pt):
    """Ship point -> the hand or foot position that touches it, in the body's own metres."""
    M = Matrix.Translation(p.root.location)@p.root.rotation_euler.to_matrix().to_4x4()@Matrix.Scale(p.scale, 4); return M.inverted()@Vector(pt)
