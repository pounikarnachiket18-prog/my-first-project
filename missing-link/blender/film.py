"""Animated Missing Link: everything on screen is a function of the state returned by mlshots.state(shot, t)."""
import numpy as np, math
from valley import *
from valley import Valley
import valley, machines as K
from mlshots import RAIN as S_RAIN
PADZ, PITZ, FTOP = 17., 10., 18.                      # ground at the pylons, pit floor, footing top
SEG = 9.75; E0 = 3.75; NS = 15                        # deck segment length (~9 m), half pier table, segments per arm
en = lambda n: E0 + SEG * n
PYL = [(sx * PX, yc) for sx in (-1, 1) for yc in YC]
_h = valley.height
def height(x, y):
    h = _h(x, y); k = ss(40, 23, np.abs(np.abs(x) - PX)) * ss(66, 44, np.abs(y)); return lerp(h, PADZ, k)
valley.height = height
# leg centreline offset and section against height
LZ = [PITZ, 116, 128, 165, 199]; LY = [4.6, 14.3, 14.3, 1.9, 1.7]; LX = [8.6, 7, 6.6, 5.6, 5]; LW = [5.6, 3.6, 3.4, 3.4, 3.2]
RZ = np.array([PITZ, 40, 70, 95, 116, 122, 128, 140, 152, 165, 176, 188, 199.])

def ring(cx, cy, z, a, b, c=.45):
    a /= 2; b /= 2; return [(cx + x, cy + y, z) for x, y in ((-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c))]
def pyl_verts(zl):
    V = []
    for s in (-1, 1):
        for z in RZ: z = min(z, zl); V += ring(0, s * np.interp(z, LZ, LY), z, np.interp(z, LZ, LX), np.interp(z, LZ, LW))
    for z in RZ[-4:]: z = min(max(z, 160.), max(zl, 160.)); V += ring(0, 0, z if zl > 160 else min(zl, 160.), 4.6 if zl > 160 else .1, 3.9 if zl > 160 else .1, .01)
    return np.array(V, np.float32)
def pyl_faces():
    F = []; o = 0
    for n in (len(RZ), len(RZ), 4):
        for i in range(n - 1): F += [(o + i * 8 + j, o + i * 8 + (j + 1) % 8, o + i * 8 + 8 + (j + 1) % 8, o + i * 8 + 8 + j) for j in range(8)]
        k = o + (n - 1) * 8; F += [(k, k + 1, k + 2, k + 3), (k, k + 3, k + 4, k + 7), (k + 4, k + 5, k + 6, k + 7)]; o += n * 8
    return F

def vis(o, on):
    if o.hide_render == bool(on): o.hide_render = not on
def setco(o, V):
    o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def base(o): V = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); return V.reshape(-1, 3)
def dup(o, loc=(0, 0, 0), rz=0., name=None):
    c = bpy.data.objects.new(name or o.name, o.data); bpy.context.scene.collection.objects.link(c); c.location = loc; c.rotation_euler = (0, 0, rz); return c

class Film(Valley):
    def __init__(w, trees=30000): w.stage = None; w.cache = {}; super().__init__(trees)
    def mats(w): super().mats(); K.paints()
    # ------------------------------------------------------- terrain with foundation pits
    def terrain(w):
        super().terrain(); o = bpy.data.objects['hill']; V = base(o); me = o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me)
        kill = [f for f in bm.faces if abs(abs(f.calc_center_median().x) - PX) < 15 and abs(f.calc_center_median().y) < 34]; bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
        for s in (-1, 1):
            xs = np.concatenate([np.linspace(-25, -13, 7), np.linspace(-12.2, 12.2, 26), np.linspace(13, 25, 7)]); ys = np.concatenate([np.linspace(-46, -32, 8), np.linspace(-31, 31, 63), np.linspace(32, 46, 8)]); X, Y = np.meshgrid(xs, ys)
            d = np.maximum(np.abs(X) - 13, np.abs(Y) - 32); r = ss(24, 21, np.abs(X)) * ss(45, 41, np.abs(Y)); Z = PADZ + .10 * r - .6 * (1 - r) + .10 * fbm(X / 3 + s, Y / 3, 3, 8) * r - (PADZ - PITZ + .1) * ss(0, -1.7, d + .3 * fbm(X / 2, Y / 2, 2, 3))
            raw_mesh('pit', np.stack([X.ravel() + s * PX, Y.ravel(), Z.ravel()], 1), grid_faces(len(ys), len(xs)), M['earth'], True)
        w.fill = [bpy.data.objects.new('f', None) for _ in range(0)]
        for s in (-1, 1): mb = MB(); mb.box((s * PX, 0, PADZ - .45), (27, 65, 1.2), M['earth']); w.fill.append(mb.obj('backfill'))
    # ------------------------------------------------------- bridge kit
    def bridge(w):
        w.pyl = []; F = pyl_faces()
        for x, yc in PYL: o = raw_mesh('pyl', pyl_verts(TOP), F, M['pcon'], False); o.location = (x, yc, 0); w.pyl.append(o)
        q = MB(); q.box((0, 0, DECK - 6.6), (6.2, 28.6, 4.2), M['pcon']); q = q.obj('beam'); c = MB(); c.box((0, 0, TOP + .5), (6, 7.4, 1.4), M['pcon']); c = c.obj('cap'); w.beam = [q] + [dup(q) for _ in range(3)]; w.cap = [c] + [dup(c) for _ in range(3)]
        for k, (x, yc) in enumerate(PYL): w.beam[k].location = w.cap[k].location = (x, yc, 0)
        # footings and rebar
        f = MB(); f.box((0, 0, .5), (21, 25, 1), M['pcon']); f = f.obj('footing'); r = MB()
        for x in np.linspace(-9.9, 9.9, 15): [r.box((x, y, 4.0), (.11, .11, 7.6), M['rebar']) for y in np.linspace(-11.9, 11.9, 17)]
        for z in np.linspace(.6, 7.5, 6): [r.box((0, y, z), (20.2, .11, .11), M['rebar']) for y in np.linspace(-11.9, 11.9, 17)]; [r.box((x, 0, z), (.11, 24.2, .11), M['rebar']) for x in np.linspace(-9.9, 9.9, 15)]
        for s in (-1, 1): [r.box((a, s * 5. + b, 6.), (.16, .16, 11), M['rebar']) for a in np.linspace(-3.9, 3.9, 9) for b in (-2.3, 2.3)]; [r.box((a, s * 5. + b, 6.), (.16, .16, 11), M['rebar']) for a in (-3.9, 3.9) for b in np.linspace(-1.5, 1.5, 4)]
        r = r.obj('rebar'); w.foot = [f] + [dup(f) for _ in range(3)]; w.reb = [r]; w.reb0 = base(r); [w.reb.append(dup(r)) for _ in range(3)]
        for k, (x, yc) in enumerate(PYL): w.foot[k].location = (x, yc, PITZ); w.reb[k].location = (x, yc, PITZ)
        # climbing formwork, two per pylon: origin at the top of the concrete, section 1 x 1 scaled to the leg
        w.form = [w.formwork() if k == 0 else None for k in range(8)]; [w.form.__setitem__(k, dup(w.form[0])) for k in range(1, 8)]
        # deck segment (origin at its start, underside at z 0) and pier table
        w.seg = []; m = w.segmesh(SEG); t = w.segmesh(2 * E0)
        for x, yc in PYL:
            tb = dup(t, (x - E0, yc, DECK - 3.6)); w.seg.append((tb, [[dup(m, (x + d * en(n) - (SEG if d < 0 else 0), yc, DECK - 3.6)) for n in range(NS)] for d in (-1, 1)]))
        m.hide_render = t.hide_render = True; w.close = []
        for yc in YC:
            for x0, x1 in ((-2.55, 2.55), (-304, -302.4), (302.4, 304)): o = w.segmesh(x1 - x0); o.location = (x0, yc, DECK - 3.6); w.close.append(o)
            for s in (-1, 1):
                o = w.segmesh(45); o.location = (304 if s > 0 else -349, yc, DECK - 3.6); mb = MB()
                for px, wd in ((246, 9), (308, 9)): z = float(valley.height(s * px, yc)) - 14; mb.box((s * px, yc, (z + DECK - 5.6) / 2), (4.2, wd, DECK - 5.6 - z), M['pcon']); mb.box((s * px, yc, DECK - 4.65), (5, 13, 2.1), M['pcon'])
                mb.obj('pier', .1)
        # stays
        u = MB(); u.cyl((0, 0, 0), (0, 0, 1), 1., M['stay'], 6, caps=False); u = u.obj('stay1'); u.hide_render = True; w.st = []
        for x, yc in PYL:
            for d in (-1, 1):
                for i in range(NS):
                    for s in (-1, 1):
                        a = Vector((x + d * (11 + SEG * i), yc + s * (DW / 2 - 1.2), DECK + .2)); b = Vector((x + d * 1.6, yc + s * 1.5, TOP - 32 + 30 * i / (NS - 1))); o = dup(u); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); o.location = a; w.st.append((o, i, (b - a).length, a, b, x, yc, d))
        # travellers and cranes
        t = w.trav(); w.tr = [(dup(t, rz=0 if d > 0 else math.pi), x, yc, d) for x, yc in PYL for d in (-1, 1)]; t.hide_render = True
        w.cr = []
        for x, yc in PYL: w.cr.append(w.tcrane(x + math.copysign(19, x), math.copysign(34.5, yc)))
        w.finish()
    def segmesh(w, L):
        h = DW / 2; P = [(-h, 0), (-h, -.7), (-h + 4.5, -1.5), (-h + 7.5, -3.6), (h - 7.5, -3.6), (h - 4.5, -1.5), (h, -.7), (h, 0)]; V = [(x, a, b + 3.6) for x in (0, L) for a, b in P]; mb = MB(); mb.add(V, [(j, 8 + j, 8 + (j + 1) % 8, (j + 1) % 8) for j in range(8)] + [tuple(range(8)), tuple(range(15, 7, -1))], M['pcon']); return mb.obj('seg')
    def formwork(w):
        mb = MB(); Y, D, P = M['m_yel'], M['m_dark'], M['ply']
        for s in (-1, 1): mb.box((s * .535, 0, -1.7), (.05, 1.12, 5.), P); mb.box((0, s * .55, -1.7), (1.12, .07, 5.), P)
        for z in (.55, -3.9, -7.6):
            for s in (-1, 1): mb.box((s * .67, 0, z), (.24, 1.72, .14), D); mb.box((0, s * .72, z), (1.56, .32, .14), D); [(mb.box((s * .785, 0, z + a), (.015, 1.74, .09), Y), mb.box((0, s * .875, z + a), (1.58, .02, .09), Y)) for a in (.6, 1.15)]
            for x in (-.785, -.26, .26, .785): [mb.box((x, y, z + .6), (.016, .02, 1.2), Y) for y in (-.875, .875)]
        for x in (-.72, .72): [mb.box((x, y, -3.4), (.025, .035, 9.6), Y) for y in (-.8, .8)]
        for s in (-1, 1): [mb.box((x, s * .60, -1.7), (.035, .05, 5.2), Y) for x in np.linspace(-.5, .5, 6)]
        return mb.obj('form')
    def trav(w):
        n = len(bpy.data.objects); w.traveller(0, 0, 1); o = bpy.data.objects['traveller']; h = DW / 2 + 2.45
        return o
    def tcrane(w, x, y):
        C, D = M['m_yel'], M['steel_dark']; mb = MB(); z0, z1 = PADZ, TOP + 16; r = 1.1; mb.box((x, y, z0 + .6), (6, 6, 1.6), M['pcon']); n = 48
        for a in (-r, r):
            for b in (-r, r): mb.add([(x + a + i * .14, y + b + j * .14, z) for z in np.linspace(z0, z1, n + 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for k in range(n) for j in range(4)], C)
        for i in range(n):
            z = z0 + i * (z1 - z0) / n; h = (z1 - z0) / n; k = 1 if i % 2 else -1
            for f in (-r, r): mb.cyl((x - r * k, y + f, z), (x + r * k, y + f, z + h), .08, C, 4, caps=False); mb.cyl((x + f, y - r * k, z), (x + f, y + r * k, z + h), .08, C, 4, caps=False)
        m = mb.obj('mast'); j = MB(); L = 50.
        for b in (-.8, .8): j.box(((L - 14) / 2, b, 1), (L + 14, .22, .22), C)
        j.box((L / 2, 0, 2.6), (L, .22, .22), C)
        for i in range(25): a = i * 2.; j.cyl((a, -.8, 1), (a + 1, 0, 2.6), .07, C, 4, caps=False); j.cyl((a + 1, 0, 2.6), (a + 2, .8, 1), .07, C, 4, caps=False)
        j.box((-12, 0, -.6), (4, 2, 3), M['pcon']); j.box((2, -1.9, -.4), (2, 1.7, 2.2), M['white']); j.cyl((0, 0, 0), (0, 0, 9), .3, C, 8); j.cyl((0, 0, 9), (36, 0, 2.6), .07, D, 5); j.cyl((0, 0, 9), (-12, 0, 1), .07, D, 5)
        j = j.obj('jib'); j.location = (x, y, z1)
        c = MB(); c.cyl((0, 0, 0), (0, 0, -1), .06, D, 5); c = c.obj('rope'); b = MB(); b.lathe((0, 0, -2.2), (0, 0, .2), [(0, .45), (.6, 1.05), (2.2, 1.05)], M['m_or'], 14); b.cyl((0, 0, 0), (0, 0, .9), .05, D, 5); b = b.obj('skip'); return dict(m=m, m0=base(m), j=j, r=c, b=b, p=(x, y))
    def finish(w):
        """barriers, asphalt strips and lane marks: revealed left to right by clipping x"""
        w.bar, w.asp, w.mk = [], [], []; X0, X1, h = -349., 349., DW / 2
        for yc in YC:
            mb = MB()
            for s in (-1, 1):
                mb.box((0, yc + s * (h - 2.45), DECK + .5), (698, .42, 1.), M['pcon']); mb.box((0, yc + s * (h - .25), DECK + 1.25), (698, .12, .12), M['rail']); mb.box((0, yc + s * (h - .25), DECK + .75), (698, .08, .08), M['rail'])
                for x in np.arange(X0 + 1, X1, 3.2): mb.box((x, yc + s * (h - .25), DECK + .65), (.12, .12, 1.3), M['rail'])
            w.bar.append(mb.obj('barrier')); A = []
            for q in (-6.53, 0, 6.53): mb = MB(); mb.box((0, yc + q, DECK + .05), (698, 6.54, .11), M['asphalt']); o = mb.obj('asph'); A.append((o, base(o)))
            w.asp.append(A); mb = MB(); [mb.box((0, yc + s * (h - 3.0), DECK + .115), (698, .22, .03), M['mark']) for s in (-1, 1)]
            for l in (-4.8, 0, 4.8): [mb.box((x + 1.5, yc + l, DECK + .115), (3.2, .18, .03), M['mark']) for x in np.arange(X0 + 2, X1 - 3, 10.)]
            o = mb.obj('marks'); w.mk.append((o, base(o)))
    # ------------------------------------------------------- moving extras, built on demand
    def extras(w, shot):
        w.shot = shot; w.up = []; q = np.random.RandomState(3); pk = {}
        hats = ['m_yel', 'm_white', 'm_red', 'm_blue']; W_ = [K.worker(p, hats[p]) for p in range(4)]
        def man(p, x, y, z, a, bob=0.): o = dup(W_[p], (x, y, z), a); w.up.append(lambda t, S, o=o, a=a, f=q.uniform(0, 6): setattr(o, 'rotation_euler', (0, .05 * math.sin(2.2 * t + f) if bob else 0, a + .12 * math.sin(.9 * t + f)))); return o
        for o in W_: o.location = (0, 0, -800)
        w.man = man
        if shot in 'ABCPQRS' or shot == 'O':
            pk = K.pack(); J = [K.box_truck('m_red', brand=False), K.box_truck('m_blue', 9.6, brand=False), K.tipper('m_or'), K.box_truck('m_red')]; [setattr(o, 'location', (0, 0, -800)) for o in list(pk.values()) + J]
        if shot in 'ABCPQRS':
            light = [pk['sedan'], pk['terra'], pk['cubara'], pk['sedan'], pk['terra'], pk['liga']]; heavy = [J[0], pk['citybus'], J[2], J[1], J[2]]; w.tf = []
            for yc in YC:
                dr = 1 if yc > 0 else -1
                for li, l in enumerate((7.2, 2.4, -2.4, -7.2)):     # left lane first: India drives on the left
                    v = (17, 20.5, 24, 27)[li]; x = -520 + q.uniform(0, 30)
                    while x < 500:
                        src = heavy[q.randint(len(heavy))] if (li == 0 or (li == 1 and q.rand() < .3)) else light[q.randint(len(light))]
                        w.tf.append([dup(src, rz=0 if dr > 0 else math.pi), x, yc + dr * l, dr * v, dr]); x += q.uniform(34, 78)
            if shot == 'Q':     # keep the camera's own lane clear and give it a Just KnowIt truck to follow
                w.tf = [r for r in w.tf if not (r[2] == YC[1] + 2.4)]; w.tf.append([dup(J[3]), 0, YC[1] + 2.4, 0, 1]); w.lead = w.tf[-1]
            if shot == 'A': w.tf = [r for r in w.tf if not (r[2] == YC[1] + 2.4 or r[2] == YC[1] - 2.4)] 
            def tr(t, S):
                for r in w.tf: x = (r[1] + r[3] * t + 520) % 1040 - 520; r[0].location = (x, r[2], DECK + .11); vis(r[0], S.get('traffic', 1) > .5)
                if shot == 'Q': r = w.lead; r[0].location = (S['lead'], r[2], DECK + .11)
            w.up.append(tr)
        if shot == 'D':
            s = -PX; ex = []
            for x, y, a, ph in ((s - 9, -41.5, 1.45, 0), (s + 10, 41.5, -1.7, .45), (s + 21, -14, 3.0, .7)): E = K.excavator(); E['base'].location = (x, y, PADZ + .1); E['base'].rotation_euler = (0, 0, a); ex.append((E, ph))
            w.up.append(lambda t, S: [K.dig(E, .30 * t + ph) for E, ph in ex]); T = K.tipper(); T.location = (s - 21, -36, PADZ + .1); T.rotation_euler = (0, 0, 1.2); dup(T, (s + 22, 30, PADZ + .1), -1.4)
            for x, y, a in ((s - 21.3, 10, 0.), (s - 21.3, -12, 0.)):
                o, dr = K.mixer(); o.location = (x + 1., y, PADZ + .1); o.rotation_euler = (0, 0, math.pi + a); w.up.append(lambda t, S, dr=dr: setattr(dr, 'rotation_euler', (2.4 * t, math.radians(11), 0)))
                c = MB(); c.tube([(x + 5.2, y, PADZ + 1.9), (x + 8., y, PADZ + 1.4), (x + 12.5, y * .85, PADZ - .6)], .22, M['m_dark'], 8); c.obj('chute')
            for i in range(26):
                yc = YC[i % 2]; x, y = s + q.uniform(-9, 9), yc + q.uniform(-11, 11); o = man([1, 0, 1, 2][i % 4], x, y, 0, q.uniform(0, 6.28), 1); w.up.append(lambda t, S, o=o, x=x, y=y: setattr(o, 'location', (x, y, PITZ + 8 * max(S['foot'], .001) if S['foot'] > .97 or S['foot'] < .02 else PITZ + 8.1)))
            for x, y, p, a in ((s - 16, -27, 3, .3), (s - 17, 30, 0, -.4), (s + 16.5, -30, 0, 2.6), (s + 17, 6, 3, 3.0), (s - 15.5, 1, 0, 0), (s + 16, 33, 2, 2.)): man(p, x, y, PADZ + .1, a)
            w.hoarding(s - 27, 0, PADZ, 30)
        if shot == 'E':
            for k in (0, 1):                   # pylon 0 (x -, y -): men riding both forms
                for a, b, p in ((-.67, -.5, 0), (-.67, .35, 1), (.2, -.72, 1), (-.3, -.72, 0), (.67, .1, 2), (.5, .72, 0), (-.4, .72, 1)):
                    o = man(p, 0, 0, 0, math.atan2(-b, -a), 1); w.up.append(lambda t, S, o=o, k=k, a=a, b=b: setattr(o, 'location', w.fpos(0, k, S['pz'], a, b)))
        if shot in 'HIJL':
            for x, yc in PYL[:2] if shot == 'H' else PYL:
                for d in ((1,) if shot == 'H' else (-1, 1)):
                    for a, b, p in ((-6, -9.4, 0), (-3, 9.2, 3), (-10, 2.5, 2), (-4.5, -2.5, 1), (-3.4, 2., 1), (-12, -8, 0), (4, -DW / 2 - 1.6, 0), (7.5, -DW / 2 - 1.6, 1), (5, DW / 2 + 1.6, 0)):
                        o = man(p, 0, 0, 0, q.uniform(0, 6.28), 1); w.up.append(lambda t, S, o=o, x=x, yc=yc, d=d, a=a, b=b: setattr(o, 'location', (x + d * (w.tpos(S['stage']) + a), yc + b, DECK if abs(b) < 12.4 else DECK - 2.1)))
        if shot == 'K':
            G = MB(); G.cyl((0, 0, -.5), (0, 0, .5), 1., M['glow'], 8); G = G.obj('glow'); G.location = (0, 0, -900); P = []
            for o, i, L, a, b, x, yc, d in w.st:
                if (x, yc) == PYL[0] and i < 9: g = dup(G); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); P.append((g, a, b, i * .09))
            Q_ = []
            for s in (-1, 1): Q_ += [(dup(G), s, k) for k in range(12)]
            def gl(t, S):
                u = S['glow']                  # 0-1 cables, 1-2 legs
                for g, a, b, dl in P: k = (u * 1.9 - dl) % 1.; on = 0 < u * 1.9 - dl and S['gon'] > .02; g.location = a.lerp(b, k); r = .34 * S['gon'] * min(1, 6 * k, 6 * (1 - k)); g.scale = (r, r, 9 * min(1, 6 * k, 6 * (1 - k)) + .01); vis(g, on)
                for g, s, k in Q_:
                    v = (S['leg'] + k / 12); on = S['leg'] > 0 and v % 1 < S['legf']; v = v % 1; z = lerp(190, 19, v); yy = np.interp(z, LZ, LY); y2 = np.interp(z - 1, LZ, LY); D = Vector((0, s * (y2 - yy), -1)); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = D.to_track_quat('Z', 'Y'); g.location = (PYL[0][0] + np.interp(z, LZ, LX) / 2 + .05, PYL[0][1] + s * yy, z); g.scale = (.5, .5, 7.); vis(g, on)
            w.up.append(gl); T = K.box_truck(brand=False); w.up.append(lambda t, S: setattr(T, 'location', (S['truck'], YC[0] - 5, DECK + .02)))
        if shot in 'M':
            for yc in YC:
                mb = MB(); mb.box((0, yc, DECK - 4.05), (9, 20, .5), M['m_yel']); mb.box((0, yc, DECK - 3.7), (6.4, 14, .16), M['m_dark']); [mb.box((x, yc, DECK - 4.45), (.4, 22, .5), M['m_yel']) for x in (-3.9, 0, 3.9)]; [mb.cyl((x, yc + y, DECK - 4.4), (x, yc + y, DECK + .5), .09, M['m_dark'], 6) for x in (-3.9, 3.9) for y in (-7, 7)]; [mb.box((x, yc, DECK + .5), (.35, 16, .4), M['m_yel']) for x in (-3.9, 3.9)]; mb.obj('closeform')
            for sx in (-1, 1):
                for yc in YC: [man(p, sx * x, yc + y, DECK, a, 1) for x, y, p, a in ((4.2, -8, 0, 1.57 + sx * 1.57), (5., -3, 3, 1.57 + sx * 1.57), (3.6, 1.5, 1, 1.57 + sx * 1.57), (6, 6, 0, 1.57 + sx * 1.57), (9, 9.5, 2, 0), (12, -9.5, 2, 3))]
        if shot == 'N':
            pv = [K.paver()]; pv += [dup(pv[0]) for _ in range(2)]; ro = [K.roller()]; ro += [dup(ro[0]) for _ in range(2)]; tp = [K.tipper()]; tp += [dup(tp[0]) for _ in range(2)]; ms = [K.worker(p, h) for p, h in ((2, 'm_yel'), (0, 'm_white'), (2, 'm_red'), (1, 'm_yel'), (2, 'm_blue'), (3, 'm_white'))]
            def pave(t, S):
                X = S['pave']
                for k in range(3):
                    y = YC[0] - 6.53 + 6.53 * k; x = X - 9 * k; pv[k].location = (x + 2.9, y, DECK); tp[k].location = (x + 11.2, y, DECK); ro[k].location = (x - 15 - 5 * k + 3.5 * math.sin(1.1 * t + k), y, DECK + .11)
                for k, o in enumerate(ms): o.location = (X - 5 - 6 * k, YC[0] - 9.6 + (k % 3) * 6.5 if k % 3 else YC[0] - 9.5, DECK + .11)
            w.up.append(pave)
        if shot == 'O':
            A = [J[0], J[1], J[2]]; ro = [(dup(A[(i + 2 * j) % 3], rz=0), i, j) for i in range(11) for j in range(4)]
            w.up.append(lambda t, S: [setattr(o, 'location', (S['test'] - 13.5 * i, YC[0] + (j - 1.5) * 4.8, DECK + .11)) for o, i, j in ro])
        mist = shot in 'P'
        if shot in S_RAIN: w.monsoon(); w.falls()
        if mist: w.mist()
    def monsoon(w):
        """sunlit monsoon shower: bright white clouds with blue gaps, warm sun, fresh haze and wet surfaces"""
        t = w.sc.world.node_tree; N = t.nodes.new; L = t.links.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); L(tc.outputs['Generated'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.3; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .58; L(mp.outputs[0], n.inputs['Vector'])
        r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .40; e[0].color = (.20, .44, .80, 1); e[1].position = .60; e[1].color = (.92, .96, 1., 1); k_ = e.new(.50); k_.color = (.62, .78, .95, 1); L(n.outputs[0], r.inputs[0]); L(r.outputs[0], w.bg.inputs[0]); w.bg.inputs[1].default_value = 1.
        w.sun.data.energy = 5.2; w.sun.data.angle = math.radians(5); w.sun.data.color = (1., .95, .85); w.amb.inputs[0].default_value = (.66, .76, .86, 1); w.amb.inputs[1].default_value = 1.85; set_haze(260, 3000, (.68, .82, .96), 1.05)
        for k, ro in (('asphalt', .16), ('pcon', .34), ('mark', .2)):
            for q in M[k].node_tree.nodes:
                if q.type == 'BSDF_PRINCIPLED': q.inputs['Roughness'].default_value = ro
    def falls(w):
        """rain water streaming down the basalt benches of the Sahyadri: ribbons that follow the slope, with a flowing texture"""
        s = Sh('fallm'); al, ac, wh = s.attr('wa'), s.attr('wc'), s.attr('ws'); T = s.n('ShaderNodeSeparateColor', {0: s.n('ShaderNodeObjectInfo').outputs['Color']}).outputs[0]
        def co(ka, kc, v): return s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', ac, kc), 1: s.math('SUBTRACT', s.math('MULTIPLY', al, ka), s.math('MULTIPLY', T, v)), 2: s.math('MULTIPLY', al, .004)}).outputs[0]
        n = s.math('ADD', s.math('MULTIPLY', s.noise(co(.10, 2.6, .9), 1., 4, .62), .6), s.math('MULTIPLY', s.noise(co(.28, 5.5, 2.5), 1., 3, .6), .4)); e = s.smooth(s.math('ADD', s.math('ABSOLUTE', ac), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), 1.5)), 1.0, .55)
        a = s.math('MULTIPLY', e, s.math('ADD', .45, s.math('MULTIPLY', wh, .55))); f = s.smooth(n, .36, .58); c = s.mix(f, (.42, .50, .52), (.93, .96, .97))
        m = s.n('ShaderNodeMixShader', {0: a, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.bsdf(c, .35, emit=(.86, .93, .97), es=.22)}).outputs[0]; M['fall'] = s.out(m)
        q = np.random.RandomState(11); w.fo = []; P = []; g = lambda x, y, e=7.: np.array([float(height(x + e, y) - height(x - e, y)), float(height(x, y + e) - height(x, y - e))]) / (2 * e)
        for sx in (-1, 1):
            for y0, wd in ((84, 5.), (128, 8.), (178, 4.5), (236, 9.), (318, 7.), (430, 10.), (-88, 5.), (-140, 8.), (-215, 6.), (-300, 9.)):
                x, y = sx * (470 + q.uniform(-25, 25)), y0 + q.uniform(-10, 10); d = np.array([-sx, 0.]); path = []
                for _ in range(400):
                    z = float(height(x, y)); path.append((x, y, z))
                    if z < 1.5: break
                    k = -g(x, y); k = k / (np.hypot(*k) + 1e-6); d = .72 * d + .28 * (.55 * k + .45 * np.array([-sx, 0.])); d /= np.hypot(*d); st = 1.6; x += d[0] * st; y += d[1] * st
                    y = max(y, 66.) if y0 > 0 else min(y, -66.)
                p = np.array(path)
                for i in range(3): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
                t = np.gradient(p, axis=0); hs = np.hypot(t[:, 0], t[:, 1]); sl = np.abs(t[:, 2]) / hs; wa = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; W_ = wd * (.75 + .35 * fbm(wa / 22, wa * 0 + y0, 2, 7)) * np.interp(wa, [0, 60], [.35, 1.]) * (1 + .0012 * wa)
                nx, ny = -t[:, 1] / hs, t[:, 0] / hs; C = np.linspace(-1, 1, 7); X = p[:, 0:1] + nx[:, None] * W_[:, None] * .5 * C; Y = p[:, 1:2] + ny[:, None] * W_[:, None] * .5 * C; Z = np.maximum(height(X, Y), p[:, 2:3]) + (1.3 + .5 * (1 - C**2)) 
                o_ = 1.6 * np.minimum(sl, 1.6)[:, None] / 1.6; X = X + (t[:, 0] / hs)[:, None] * o_; Y = Y + (t[:, 1] / hs)[:, None] * o_          # stand clear of the cliff face
                n0 = X.shape[0]; o = raw_mesh('fall', np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), grid_faces(n0, 7), M['fall'], True, {'wa': (np.repeat(wa + y0 * 3, 7).astype(np.float32), 'FLOAT'), 'wc': (np.tile(C, n0).astype(np.float32), 'FLOAT'), 'ws': (np.repeat(ss(.5, 1.3, sl), 7).astype(np.float32), 'FLOAT')}); w.fo.append(o); P.append(np.c_[p[:, :2], W_])
        P = np.concatenate(P)
        for o in [o for o in bpy.data.objects if o.name.startswith('fo') and o.name[2:3].isdigit()]:          # no trees standing in the water
            V = base(o)
            for i in range(0, len(V), 500): v = V[i:i + 500]; b = (np.hypot(v[:, None, 0] - P[None, :, 0], v[:, None, 1] - P[None, :, 1]) - P[None, :, 2] * .5).min(1) < 4.5; v[b, 2] = -900
            setco(o, V)
        w.up.append(lambda t, S: [setattr(o, 'color', (t, 0, 0, 1)) for o in w.fo])
    def hoarding(w, x, y, z, L):
        mb = MB(); mb.box((x, y, z + 2.3), (.15, L, 4.2), M['m_white'])
        for a in np.linspace(-L / 2, L / 2, 9): mb.box((x - .2, y + a, z + 2.2), (.2, .2, 4.6), M['m_dark'])
        mb.obj('hoarding'); [K.logo((x + .1, y + a, z + 2.4), (0, 1, 0), (0, 0, 1), 7.4) for a in (0,)]
    def mist(w):
        """soft cloud banks drifting through the gorge below the deck"""
        s = Sh('mistm'); u = s.n('ShaderNodeSeparateXYZ', {0: s.objco()}); tm = s.n('ShaderNodeObjectInfo').outputs['Color']; p = s.n('ShaderNodeVectorMath', {0: s.scale(s.pos(), (.010, .018, .02)), 1: tm}, operation='ADD').outputs[0]; r = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', u.outputs[0], u.outputs[0]), s.math('MULTIPLY', u.outputs[1], u.outputs[1])))
        a = s.math('MULTIPLY', s.smooth(r, 1., .35), s.smooth(s.noise(p, 1., 3, .6), .40, .72)); a = s.math('MULTIPLY', a, .55); m = s.n('ShaderNodeMixShader', {0: a, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (.86, .91, .96, 1), 1: .95}).outputs[0]}).outputs[0]; M['mist'] = s.out(m, haze=False)
        w.ms = []
        for i, (x, y, z, a, b) in enumerate(((0, 60, 64, 210, 300), (-30, 260, 78, 260, 280), (30, 420, 92, 300, 300), (0, 150, 52, 190, 260))): o = raw_mesh(f'mist{i}', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], M['mist'], False); o.location = (x, y, z); o.scale = (a, b, 1); o.visible_shadow = False; o.visible_diffuse = False; w.ms.append(o)
        w.up.append(lambda t, S: [setattr(o, 'color', (.05 * t + i, .02 * t, 0, 1)) for i, o in enumerate(w.ms)])
    # ------------------------------------------------------- per frame state
    def tpos(w, s): n = int(min(math.floor(s + 1e-6), NS - 1)); p = s - n; return lerp(en(max(n - 1, 0)), en(n), float(ss(0, .30, p)))
    def fpos(w, k, leg, pz, a, b):
        x, yc = PYL[k]; s = -1 if leg == 0 else 1; z = pz; return (x + a * np.interp(z, LZ, LX), yc + s * np.interp(z, LZ, LY) + b * np.interp(z, LZ, LW) * 1.0, w.fz(pz) + .62)
    def fz(w, pz): return pz + .3
    def update(w, t, S):
        c = w.cache; pz, st, fo = S.get('pz', TOP), S.get('stage', 15.), S.get('foot', 1.); ch = lambda k, v: c.get(k) != v and not c.update({k: v})
        if ch('pz', pz):
            V = pyl_verts(max(pz, PITZ + .05))
            for o in w.pyl: setco(o, V); vis(o, pz > FTOP + .1)
            for o in w.beam: vis(o, pz > 123)
            for o in w.cap: vis(o, pz >= TOP - .01)
            on = FTOP + 1.5 < pz < TOP - .05
            for k, f in enumerate(w.form):
                x, yc = PYL[k // 2]; s = -1 if k % 2 == 0 else 1; top = pz > 158; vis(f, on and not (top and s > 0)); f.location = (x, yc + (0 if top else s * np.interp(pz, LZ, LY)), w.fz(pz)); f.scale = (np.interp(pz, LZ, LX), (2 * np.interp(pz, LZ, LY) + 3.4) if top else np.interp(pz, LZ, LW), 1)
        cz = S.get('cz', min(max(pz + 22, 62), TOP + 16)); con = S.get('cranes', 1 if st < 15 else 0)
        for i, k in enumerate(w.cr):
            if ch(f'cz{i}', cz): V = k['m0'].copy(); V[:, 2] = np.minimum(V[:, 2], cz); setco(k['m'], V)
            sd = 1 if k['p'][0] > 0 else -1; a = S.get('jib', 0.) * (1 if i % 2 else -1) + (math.pi if sd > 0 else 0) + (.9 if i % 2 else -.9) * -sd * .6; rr = 24 + 8 * math.sin(.35 * t + i); lz = cz - S.get('hook', 18. + 7 * math.sin(.5 * t + 2 * i)); p = (k['p'][0] + rr * math.cos(a), k['p'][1] + rr * math.sin(a))
            k['j'].location = (*k['p'], cz); k['j'].rotation_euler = (0, 0, a); k['r'].location = (*p, cz + 1); k['r'].scale = (1, 1, cz + 1 - lz - .8); k['b'].location = (*p, lz); [vis(k[n], con) for n in 'mjrb']
        if ch('foot', fo):
            for o in w.foot: o.scale = (1, 1, max(8 * fo, .01)); vis(o, fo > .002)
            for o in w.fill: vis(o, fo >= 1)
        rb = S.get('rebar', 0.)
        if ch('rb', rb): V = w.reb0.copy(); V[:, 2] = np.minimum(V[:, 2], 11.6 * rb); setco(w.reb[0], V); [vis(o, .01 < rb) for o in w.reb]
        if ch('stage', st):
            n = int(math.floor(st + 1e-6)); p = st - n; f = float(ss(.32, .72, p)); g = float(ss(.74, .985, p))
            for tb, arms in w.seg:
                vis(tb, st > 0)
                for A in arms:
                    for i, o in enumerate(A): k = 1. if i < n else (f if i == n else 0.); vis(o, k > .01); o.scale = (1, 1, max(k, .01))
            for o, i, L, *_ in w.st: k = 1. if i < n else (g if i == n else 0.); vis(o, k > .01); o.scale = (.15, .15, L * max(k, .001))
            for o, x, yc, d in w.tr: vis(o, 1 <= st < NS and S.get('trav', 1)); o.location = (x + d * w.tpos(st), yc, 0)
        cl = S.get('close', 1. if st >= 15 else 0.)
        if ch('close', cl): [(vis(o, cl > .01), setattr(o, 'scale', (1, 1, max(cl, .01)))) for o in w.close]
        fin = S.get('fin', 1 if st >= 15 else 0)
        if ch('fin', fin): [vis(o, fin) for o in w.bar]
        ax = S.get('pave', 400. if fin else -400.)
        if ch('ax', ax):
            for j, A in enumerate(w.asp):
                for k, (o, B) in enumerate(A): V = B.copy(); lim = ax - 9 * k if j == 0 else 400 if fin else -400; V[:, 0] = np.minimum(V[:, 0], lim); setco(o, V); vis(o, lim > -348)
            for j, (o, B) in enumerate(w.mk): V = B.copy(); lim = ax - 38 if j == 0 and ax < 399 else 400 if fin else -400; V[:, 0] = np.minimum(V[:, 0], lim); setco(o, V); vis(o, lim > -348)
        for f in w.up: f(t, S)
