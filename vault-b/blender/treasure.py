"""Vaults that were opened: a stone cell with a double door, heaps of gold coins, brass, chests, gems; and the reclining Vishnu in gold.
x: into the cell (door plane x = 0), y sideways, z up. The figures are generic temple images, not copies of the real idol."""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(D + p) for p in ('/../../kailasa/blender', '/../../village-dam/blender')]
from kit import *
import temple as TP, human as H, mesh as MS
from scipy.ndimage import gaussian_filter as gf
MB = MS.MB; RS = np.random.RandomState
def extra():
    s = N('coin'); q = s.pos(); o = s.n('ObjectInfo', out=None).outputs['Random']; a = s.attr('w'); c = s.mix(o, (1.0, .60, .17), (.88, .47, .10)); c = s.mix(s.ma('MULTIPLY', s.ramp(a, .1, -.5), .75), c, (.22, .09, .015)); s.out(s.bsdf(c, s.ma('ADD', .17, s.ma('MULTIPLY', o, .14)), 1., s.bump(s.noise(q, 260, 3), .15, .0006)))
    s = N('gold2'); q = s.pos(); ao = s.n('AmbientOcclusion', {'Distance': .10}, 1, samples=4); w = s.attr('w'); c = s.mix(s.ramp(ao, .9, .25), (1.0, .62, .19), (.20, .075, .012)); c = s.mix(s.ma('MULTIPLY', s.ramp(w, .0, -.6), .8), c, (.16, .06, .01)); s.out(s.bsdf(c, s.ma('ADD', .17, s.ma('MULTIPLY', s.noise(q, 9., 4), .16)), 1., s.bump(s.noise(q, 55., 4, .6), .10, .003)))
    for n, c in (('ruby', (.65, .004, .02)), ('emerald', (.005, .42, .11)), ('sapphire', (.01, .05, .62)), ('diamond', (.95, .96, 1.))): s = N(n); s.out(s.bsdf(c, .02, 0., **{'IOR': 2.0, 'Transmission Weight': .35 if n != 'diamond' else .55, 'Coat Weight': 1., 'Coat Roughness': .02, 'Emission Color': c, 'Emission Strength': .05}))
    s = N('pearl'); s.out(s.bsdf((.86, .80, .72), .20, .15, **{'Coat Weight': .6})); s = N('silk'); q = s.pos(); s.out(s.bsdf((.16, .003, .008), .55, nrm=s.bump(s.noise(q, 40, 3), .2, .003), **{'Sheen Weight': .15}))
    s = N('oldwood'); p = s.pos(1.1); f = PH + '/wooden_gate/'; t = s.img(f + 'Diffuse.jpg', p); w = s.attr('w'); c = s.mix(1., t, (.62, .44, .32), 'MULTIPLY'); c = s.mix(s.ma('MULTIPLY', s.ramp(w, 0, -.6), .85), c, (.012, .007, .004)); c = s.mix(s.ma('MULTIPLY', s.ramp(w, .2, .9), .4), c, (.34, .20, .10)); s.out(s.bsdf(c, .52, nrm=s.bump(s.img(f + 'Displacement.jpg', p, False), .55, .004)))
def link(o): bpy.context.scene.collection.objects.link(o); return o
def inst(me, at, rot=(0, 0, 0), sc=1.): o = bpy.data.objects.new('i', me); o.location = at; o.rotation_euler = rot; o.scale = (sc,) * 3; return link(o)
def coinmesh(k):
    """struck gold coin, 28 mm; three designs so the heap reads as coins of several countries"""
    r0 = .014 * (1, 1.18, .86)[k]; R = np.array([0, .12, .24, .36, .48, .60, .72, .80, .86, .92, .97, 1., 1., .97, 0]); t = np.linspace(0, 2 * np.pi, 41); z = np.r_[np.full(8, .0011), .0011, .0016, .0016, .0012, -.0012, -.0016, -.0016]; P = []; W = []
    for i, (r, h) in enumerate(zip(R, z)):
        g = 0 * t; m = i < 8
        if m: g = {0: .0006 * np.cos(4 * t) * np.sin(r * 9), 1: .0006 * np.abs(np.cos(3 * t + r * 5)) * (r < .75), 2: .0007 * (np.cos(8 * t) > 0) * (r > .2) * (r < .7)}[k]
        P.append(np.stack([r0 * r * np.cos(t), r0 * r * np.sin(t), h + g], 1)); W.append(np.clip(g / .0005, -1, 1) - .4 * (i in (8,)))
    o = grid(f'coin{k}', np.array(P), np.array(W), 'coin'); me = o.data; bpy.data.objects.remove(o); return me
def heap(c, rx, ry, h, n, C, seed=0, sz=1.45):
    """mound of coins: a dark gold core with coins lying on it"""
    r = RS(seed); nx = 90; x = np.linspace(-1, 1, nx); X, Y = np.meshgrid(x, x); q = np.hypot(X, Y); bump_ = gf(r.normal(size=X.shape), 7); bump_ /= np.abs(bump_).max(); Z = h * np.clip(1 - q**1.25, 0, 1)**1.0 * (1 + .22 * bump_) - .004; grid('core', np.stack([c[0] + X * rx, c[1] + Y * ry, c[2] + Z - .006], -1), 0 * X - 1, 'coin')
    from scipy.interpolate import RectBivariateSpline as RB; f = RB(x, x, Z); a = r.uniform(0, 2 * np.pi, n); d = np.sqrt(r.uniform(0, 1.12, n)); u, v = d * np.cos(a), d * np.sin(a); z = np.maximum(f.ev(v, u), 0); gx, gy = f.ev(v, u, dy=1) / rx, f.ev(v, u, dx=1) / ry; k = r.randint(0, 3, n); lay = r.uniform(0, .007, n)
    for i in range(n):
        s_ = .0 if z[i] < .003 else 1.; nr = Vector((-gx[i] * s_ + r.normal() * .22 * s_, -gy[i] * s_ + r.normal() * .22 * s_, 1)).normalized(); o = bpy.data.objects.new('c', C[k[i]]); o.rotation_euler = nr.to_track_quat('Z', 'Y').to_euler(); o.location = (c[0] + u[i] * rx, c[1] + v[i] * ry, c[2] + z[i] + .002 + lay[i] * s_); o.scale = (sz,) * 3; link(o)
def gems(P, r, sz=.011):
    G = []
    for m in ('ruby', 'emerald', 'sapphire', 'diamond'):
        mb = MB(); n = 8; a = np.arange(n) * 2 * np.pi / n; V = [(.55 * math.cos(t), .55 * math.sin(t), .38) for t in a] + [(math.cos(t + .39), math.sin(t + .39), .08) for t in a] + [(0, 0, -.75)]; mb.add(V, [tuple(range(n))] + [(i, n + i, (i + 1) % n) for i in range(n)][:0] + [((i + 1) % n, i, n + i) for i in range(n)] + [((i + 1) % n, n + i, n + (i + 1) % n) for i in range(n)] + [(n + (i + 1) % n, n + i, 2 * n) for i in range(n)], M[m]); o = mb.obj('g' + m); G.append(o.data); bpy.data.objects.remove(o)
    for p in P: inst(G[r.randint(4)], p, (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6)), sz * r.uniform(.7, 1.6))
def necklace(P, r=.006, mat='pearl'):
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; mb = MB(); [mb.lathe(c - np.array([0, 0, r]), c + np.array([0, 0, r]), [(r * (1 - math.cos(a)), r * math.sin(a) + 1e-5) for a in np.linspace(0, math.pi, 8)], M[mat], 12, False) for c in np.stack([np.interp(np.arange(0, L[-1], 2 * r), L, P[:, i]) for i in range(3)], 1)]; return mb.obj('neck')
def gold(P, name='idol', mat='gold2'): V, F = H.flat(P); return MS.raw_mesh(name, V, F, M[mat], True)
def crown(at, s=1.):
    """tall temple crown set with stones"""
    lathe('crown', [(a * s, b * s) for a, b in [(.10, 0), (.112, .01), (.112, .035), (.100, .045), (.106, .06), (.112, .085), (.100, .11), (.092, .12), (.098, .14), (.094, .165), (.078, .185), (.072, .195), (.076, .21), (.066, .235), (.050, .25), (.046, .26), (.050, .275), (.036, .30), (.022, .31), (.026, .33), (.016, .355), (.002, .375)]], 'gold2', at, 96, 5, lambda t, z: .004 * s * np.abs(np.sin(8 * t)) * (z > .05 * s)); r = RS(1); P = [(at[0] + .113 * s * math.cos(a), at[1] + .113 * s * math.sin(a), at[2] + .022 * s) for a in np.arange(12) * math.pi / 6] + [(at[0] + .111 * s * math.cos(a), at[1] + .111 * s * math.sin(a), at[2] + .085 * s) for a in np.arange(8) * math.pi / 4]; gems(P, r, .010 * s)
def cell(seed=2, w=4.6, d=5.0, h=3.0, DW=1.7, DH=2.3):
    """walls of the cell and its doorway seen from outside; returns the hinges of the two leaves"""
    X, Z, F = (0, 1, 0), (0, 0, 1), (-1, 0, 0); relief('cb', RL.blocks(w, h, .010, .42, .95, seed), 'granite', (d, 0, 0), X, Z, F)
    for s in (-1, 1): relief('cs', RL.blocks(d, h, .010, .42, 1., seed + 3 + s), 'granite', (d / 2, s * w / 2, 0), (1, 0, 0), Z, (0, -s, 0)); relief('fw', RL.blocks(1.9, 3.6, .008, .42, .9, seed + 8 + s), 'granite', (-.12, s * (DW / 2 + .28 + .95), 0), X, Z, F, .1); relief('fj', RL.jamb(.28, DH + .02), 'carved', (-.16, s * (DW / 2 + .14), 0), X, Z, F, .3); R = RL.Relief(.5, DH, .02); relief('rv', R, 'carved', (.1, s * DW / 2, 0), (1, 0, 0), Z, (0, -s, 0))
    relief('fl', RL.lintel(DW + .56, .42), 'carved', (-.18, 0, DH), X, Z, F, .4); relief('ft', RL.blocks(6, 1.2, .010, .42, 1.1, seed + 11), 'granite', (-.12, 0, DH + .42), X, Z, F, .1); relief('cf', RL.blocks(7, d + 4.2, .010, .8, 1.1, seed + 12, .004), 'floor', (d, 0, 0), X, (-1, 0, 0), Z); relief('cc', RL.blocks(w, d, .012, .6, 3.4, seed + 13, .01), 'granite', (d, 0, h), X, (-1, 0, 0), (0, 0, -1)); R = RL.Relief(DW, .5, .02); relief('lu', R, 'carved', (.35, 0, DH), X, (-1, 0, 0), (0, 0, -1))
def plankleaf(w, h, side, seed=0):
    """heavy wooden leaf: planks, iron straps, dome studs, ring"""
    R = RL.Relief(w, h, .0022); X, Y = R.X, R.Y; pw = w / 5; u = (X + w / 2) / pw; f = np.minimum(u % 1, 1 - u % 1) * pw; k = np.clip(u.astype(int), 0, 4); t = RS(seed).uniform(-.002, .002, 5)[k]; R.H = .010 + t - .008 * np.exp(-(f / .004)**2); e = np.minimum(X + w / 2, w / 2 - X); wood = relief(f'plank{side}', R, 'oldwood', (0, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), .035); O = [wood]
    for y in (.22, .76, 1.30, 1.84, h - .16): S_ = RL.Relief(w - .02, .11, .0022); S_.top(.010, S_.edge() > .002); S_.fillet(S_.edge() - .010, .006, .005, .010); S_.beads([(x, .055) for x in np.linspace(-w / 2 + .06, w / 2 - .06, 7)], .024, .024, .008); O.append(relief('strap', S_, 'strap', (-.012, 0, y - .055), (0, 1, 0), (0, 0, 1), (-1, 0, 0), .01))
    mb = MB(); yy = side * (w / 2 - .10); mb.torus((-.045, yy, 1.05), (1, 0, .25), .062, .009, M['strap'], 36, 10); mb.lathe((-.01, yy, 1.112), (-.06, yy, 1.112), [(0, .045), (.02, .04), (.035, .02), (.05, .012)], M['strap'], 20); O.append(mb.obj('ring')); return hinge(O, -side * w / 2)
def hinge(O, y):
    e = link(bpy.data.objects.new('hinge', None)); e.location = (0, y, 0)
    for o in O: o.parent = e; o.matrix_parent_inverse = Matrix.Translation((0, -y, 0))
    return e
def fill(C, seed=0, rich=1.):
    """treasure on the floor of the cell"""
    r = RS(seed); heap((2.9, .15, 0), 1.35, 1.30, .85, 13000, C, seed + 1); heap((1.9, -1.35, 0), .75, .70, .36, 3600, C, seed + 2); heap((2.0, 1.45, 0), .70, .60, .30, 3000, C, seed + 3)
    for i in range(420): a = r.uniform(0, 6.28); o = bpy.data.objects.new('c', C[i % 3]); o.location = (1.0 + r.uniform(-.55, 1.2), r.uniform(-1.6, 1.6), .003); o.rotation_euler = (r.normal() * .02, r.normal() * .02, a); link(o)
    for n, at, hh, rz in (('brass_pot_01', (1.55, -.72, .0), .46, .3), ('brass_vase_01', (3.7, -1.55, 0), 1.15, 0), ('brass_vase_03', (3.6, 1.65, 0), 1.05, 1), ('brass_pot_02', (1.75, .78, .0), .40, 2), ('brass_goblets', (1.18, -1.05, .0), .22, 1.), ('treasure_chest', (3.0, -1.25, .10), .62, 2.4), ('treasure_chest', (3.05, 1.40, .08), .66, -2.2 + math.pi)): model(n, at, rz=rz, h=hh)
    crown((2.35, .10, .52), 1.05); q = lambda t: (2.05 + .22 * math.cos(t), -.30 + .30 * math.sin(t), .0); hz = lambda x, y: .85 * max(0, 1 - math.hypot((x - 2.9) / 1.35, (y - .15) / 1.30)**1.25)
    for x0, y0, a, b, m in ((2.25, -.42, .16, .22, 'pearl'), (2.15, .58, .14, .20, 'gold2'), (2.55, .55, .12, .2, 'pearl')): necklace([(x0 + a * math.cos(t), y0 + b * math.sin(t), hz(x0 + a * math.cos(t), y0 + b * math.sin(t)) + .018) for t in np.linspace(0, 6.1, 60)], .0085, m)
    P = [(x, y, hz(x, y) + .016) for x, y in zip(r.uniform(1.75, 2.9, 90), r.uniform(-.85, 1.05, 90))]; gems(P, r, .013)
    for i, x, y, z, hh, rz in ((0, 3.75, .82, .55, .95, .25), (1, 3.75, -.62, .55, 1.0, -.2)):
        o = gold(H.deity(i), f'dei{i}'); o.scale = (hh / 2.05,) * 3; o.location = (x, y, z + .10); o.rotation_euler = (0, 0, math.pi + rz); lathe('ped', [(0, 0), (.34, 0), (.36, .04), (.30, .08), (.27, .16), (.33, .24), (.35, .28), (.30, .32), (.29, z + .06), (.33, z + .08), (.33, z + .10), (0, z + .10)], 'gold2', (x, y, 0), 48, 4, lambda t, z_: .012 * np.abs(np.cos(8 * t)) * (z_ > .05) * (z_ < .3))
        R = RL.nasi(1.05, 1.25, .006, .10); q = np.hypot(R.X / .40, (R.Y - .52) / .56); R.H = np.where(q < .92, -1, R.H); o = relief('aura', R, 'gold2', (0, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), 0, True); o.matrix_world = Matrix.Translation((x + .14, y, z + .06)) @ Matrix.Rotation(rz, 4, 'Z')
    for n, at, hh, rz in (('horse_statue_01', (2.35, -.62, hz(2.35, -.62) - .02), .34, 2.6), ('carved_wooden_elephant', (2.30, .66, hz(2.30, .66) - .02), .26, -1.)):
        e = model(n, at, rz=rz, h=hh)
        for o in e.children_recursive:
            if o.type == 'MESH': [setattr(q, 'material', M['gold2']) for q in o.material_slots]
    [necklace([(1.1 + .02 * i, .3 + .4 * k, .01) for i in range(0)] or [(1.25 + .12 * math.cos(t), .35 + .16 * math.sin(t), .012) for t in np.linspace(0, 5.6, 50)], .0085, 'pearl') for k in range(1)]
def world(c=(.02, .022, .03)): w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*c, 1)
def vault():
    """returns hinges and lights"""
    C = [coinmesh(k) for k in range(3)]; cell(); fill(C, 4); L = [plankleaf(.848, 2.28, s, 3 + s) for s in (-1, 1)]; L[0].location.y, L[1].location.y = .85, -.85
    L[0].location.y = .85; K = [light((2.0, 0, 2.6), 95., .30, (1., .72, .42)), light((4.3, -1.3, 1.6), 40., .15), light((4.3, 1.4, 1.6), 40., .15), light((1.0, .0, 1.9), 26., .12, (1., .80, .58))]
    vilakku((.9, -1.95, 0), 1.0, 20.); vilakku((.9, 1.95, 0), 1.0, 20.); light((-2.6, -1.5, 2.3), 210., .35, (1., .74, .48)); light((-2.8, 1.6, 1.6), 110., .5, (1., .80, .60)); vilakku((-1.0, -1.30, 0), 1.1, 40.); vilakku((-1.0, 1.30, 0), 1.1, 40.); world(); return L, K
# ------------------------------------------------------------------ reclining Vishnu on the serpent
def vishnu():
    s = H.man(0); s.pose(hip=(0, 0, .93), side=.0, hr=(.02, -.60, .98), hl=(.10, .27, .92), fr=(.0, -.075), fl=(.03, .10), curl=(.35, .35), look=.28); P = H.stone(s); o = gold(P, 'vishnu'); sc = 1.55; o.scale = (sc,) * 3
    # lies on his back, head to the viewer's left (+y), turned a little towards the viewer
    o.matrix_world = Matrix.Translation((.10, -1.60, 1.02)) @ Matrix.Rotation(math.radians(3.5), 4, 'X') @ Matrix.Rotation(math.radians(-26), 4, 'Y') @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Scale(sc, 4)
    drape(o)
    # three coils of the serpent as his couch
    T = np.linspace(0, 6 * np.pi, 760); k = T / (2 * np.pi); Lx, Ly = .50, 1.72; se = lambda v, p: np.sign(v) * np.abs(v)**p; x = .22 + (Lx - .03 * k) * se(np.cos(T), .75); y = -.05 + (Ly - .05 * k) * se(np.sin(T), .55); z = .20 + .245 * k; body(np.stack([x, y, z], 1), np.interp(k, [0, .25, 3], [.05, .16, .165]))
    # five hoods over the head
    for j, a in enumerate((-.56, -.28, 0, .28, .56)):
        R = RL.Relief(1.0, 2.1, .006); R.H[:] = -1; RL.cobra(R, 0, -.40, 1.72, 1, 0.); R.H = np.where((R.H > .02) & (R.Y > .10), R.H, -1); o = relief('hood', R, 'gold2', (0, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), 0, True); o.data.materials[0] = M['gold2']; m = Matrix.Translation((.55 - .05 * abs(a), 1.38 + .22 * -a, .80)) @ Matrix.Rotation(a + .06, 4, 'X') @ Matrix.Rotation(-.12, 4, 'Y'); o.matrix_world = m; b = bpy.data.objects.new('hb', o.data); link(b); b.matrix_world = m @ Matrix.Translation((.015, 0, 0)) @ Matrix.Diagonal((-.25, 1, 1, 1))
    # plinth, lamps, backdrop, flowers
    X, Z, F = (0, 1, 0), (0, 0, 1), (-1, 0, 0); R = RL.lintel(6.2, .34); relief('pl', R, 'carved', (-.62, 0, -.30), X, Z, F, .1); relief('pt', RL.blocks(6.2, 2.3, .010, .9, 1.6, 5, .003), 'floor', (1.68, 0, .04), X, (-1, 0, 0), Z); R = RL.blocks(6.2, 1.1, .010, .55, 1.2, 7, .003); relief('pf', R, 'floor', (-.62, 0, -.30), X, (-1, 0, 0), Z)
    relief('bk', RL.blocks(7, 4.6, .010, .43, 1.05, 9), 'granite', (1.6, 0, -.3), X, Z, F); [relief('bj', RL.jamb(.40, 4.2, .004), 'carved', (1.45, s * 2.55, -.3), X, Z, F, .3) for s in (-1, 1)]; relief('bl', RL.lintel(5.5, .55, .004), 'carved', (1.40, 0, 3.4), X, Z, F, .3); relief('fl2', RL.blocks(9, 9.5, .010, .8, 1.1, 8, .004), 'floor', (-.62, 0, -.95), X, (-1, 0, 0), Z); relief('cl2', RL.blocks(9, 9.5, .012, .62, 3.4, 12, .01), 'granite', (1.6, 0, 4.15), X, (-1, 0, 0), (0, 0, -1)); [relief('sw', RL.blocks(9, 5.2, .012, .43, 1.1, 14 + s), 'granite', (-2.9, s * 3.1, -.95), (1, 0, 0), Z, (0, -s, 0)) for s in (-1, 1)]; R = RL.lintel(6.2, .65, .003); relief('pl2', R, 'carved', (-1.72, 0, -.95), X, Z, F, .4)
    fl = MB(); r = RS(6); [fl.lathe((x, y, .05), (x + r.normal() * .01, y, .075), [(0, .004), (.008, .022), (.016, .026), (.022, .016)], M[('ruby', 'pearl', 'saff')[r.randint(3)]], 9, False) for x, y in zip(r.uniform(-.56, -.36, 150), r.uniform(-2.2, 2.2, 150))]; fl.obj('flowers')
    for y in (-1.75, 1.75): vilakku((-2.05, y, -.95), 1.45, 60.)
    for y in (-1.15, 0, 1.15):                                  # hanging lamps on chains
        lathe('hang', [(0, 0), (.05, .01), (.13, .05), (.16, .09), (.15, .095), (.11, .07), (.02, .06), (.018, .16), (.03, .18), (.01, .21)], 'brass', (-.7, y, 2.62), 48, 4); mb = MB(); [mb.torus((-.7, y, 2.85 + .042 * k), (1, 0, 0) if k % 2 else (0, 1, 0), .017, .004, M['brass'], 12, 6) for k in range(34)]; mb.obj('chain')
        for a in np.arange(4) * math.pi / 2 + .78: flame((-.7 + .13 * math.cos(a), y + .13 * math.sin(a), 2.715), .9)
        light((-.7, y, 2.80), 16., .05)
    # garland of marigold and jasmine
    gl = MB(); [gl.lathe((x_, y_, z_ - .022), (x_, y_, z_ + .022), [(0, .008), (.012, .026), (.030, .026), (.044, .008)], M['saff' if k % 5 else 'pearl'], 9, False) for k, (x_, y_, z_) in enumerate([(-.665, -2.6 + 5.2 * u, .03 - .20 * abs(math.sin(math.pi * u * 5))) for u in np.linspace(0, 1, 150)])]; gl.obj('garland')
    light((-2.2, 1.2, 2.8), 120., .40, (1., .76, .48)); light((-1.8, -1.6, 1.9), 60., .3, (1., .70, .40)); light((.9, 0, 2.6), 45., .25, (1., .6, .3)); light((1.2, 1.7, .8), 16., .2); world()
def drape(o):
    """silk laid over the legs: a height field dropped on the figure, with folds and a gold border"""
    from mathutils.bvhtree import BVHTree as BT; bpy.context.view_layer.update(); me = o.data; V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); Mx = np.array(o.matrix_world); V = V.reshape(-1, 3) @ Mx[:3, :3].T + Mx[:3, 3]; bt = BT.FromPolygons([tuple(v) for v in V], [tuple(p.vertices) for p in me.polygons]); y = np.linspace(-1.36, .02, 190); x = np.linspace(-.42, .72, 160); Z = np.zeros((len(y), len(x)))
    for j, b in enumerate(y):
        for i, a in enumerate(x): h = bt.ray_cast(Vector((a, b, 3)), Vector((0, 0, -1)))[0]; Z[j, i] = h.z if h else -1
    Z = np.maximum(Z, .955); from scipy.ndimage import maximum_filter as mf; Z = gf(mf(Z, 9), 3.2) + .016; X, Y = np.meshgrid(x, y); f = np.sin(Y * 46 + 2.2 * np.sin(X * 7) + 5 * X); Z += .008 * (1 - np.abs(f))**1. + .004 * np.sin(Y * 90 + X * 14); e = np.clip((X - x[0]) / .10, 0, 1); Z = np.where(X < x[0] + .10, Z - .30 * (1 - e)**1.6, Z); X = X - 0 * e; P = np.stack([X, Y, Z], -1); w = np.minimum(np.minimum(Y - y[0], y[-1] - Y), (X - x[0]) * 1.4); grid('silk', P, 0 * X, 'silk'); k = w < .055; P2 = P + [0, 0, .003]; k = (k[:-1, :-1] & k[1:, 1:]); grid('zari', P2, .3 * np.sin(Y * 140) * np.sin(X * 140), 'gold2', k)
def body(P, r):
    n = 20; t = np.linspace(0, 2 * np.pi, n * 3 + 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; U = np.cross(T, [0, 0, 1.]); U /= np.linalg.norm(U, axis=1)[:, None]; B = np.cross(U, T); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], int(L[-1] / .010)); ip = lambda A: np.stack([np.interp(u, L, A[:, i]) for i in range(3)], 1); p, U, B = ip(P), ip(U), ip(B); rr = np.interp(u, L, r); a = t[None] * 24 / (2 * np.pi); b = u[:, None] / .042; A1, B1 = (a + b) * .5, (a - b) * .5; c = np.maximum(np.abs(A1 - np.round(A1)), np.abs(B1 - np.round(B1))) * 2; h = (1 - c**3); R = rr[:, None] * .92 + .010 * h
    return grid('serpent', p[:, None] + U[:, None] * (R * np.cos(t))[..., None] + B[:, None] * (R * np.sin(t))[..., None], (h - .6) * 1.6, 'gold2')
if __name__ == '__main__':
    import time; t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); materials(); extra(); s = N('saff'); s.out(s.bsdf((.9, .28, .02), .6)); w = sys.argv[1]
    if w == 'v': L, K = vault(); a = 1.9; L[0].rotation_euler.z = -a; L[1].rotation_euler.z = a; camera((-1.7, 0, 1.55), (2.4, 0, .75), 50, 3.6, 4.)
    elif w == 'c': L, K = vault(); a = 1.9; L[0].rotation_euler.z = -a; L[1].rotation_euler.z = a; camera((.75, -.55, .95), (2.4, .1, .45), 42, 1.7, 2.8)
    else: vishnu(); camera((-7.9, .9, 1.7), (0, .12, 1.30), 48, 7.8, 5.6)
    print('built', time.time() - t, flush=True); render(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), 2); print('done', time.time() - t)
