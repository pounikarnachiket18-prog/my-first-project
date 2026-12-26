"""Missing Link set in metres. x = along the road (Mumbai side -, Pune side +), y = along the valley, z = up (valley floor 0).
Reuses the material / tree / light toolkit of ../../village-dam/blender."""
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'village-dam', 'blender')); os.environ.setdefault('DAM_FLOW', '/nonexistent')
import bpy
from mathutils import Vector
from common import ss, lerp, fbm
from mesh import *
from materials import build_materials, M
import world as dam, props
LOGO = os.path.join(HERE, '..', '..', 'village-dam', 'assets', 'justknowit_badge_wide.png')
DECK, HALF, PX, YC, TOP = 125., 325., 152.5, (-17., 17.), 199.      # deck level, half length (650 m), pylon position (305 m main span), carriageway centres, pylon top
DW = 25.                                                            # deck width
NC = 15                                                             # stays per side and plane: 4 pylons x 2 planes x 2 sides x 15 = 240

def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); r = ss(70, 190, np.abs(y))            # r: free of the road corridor
    d = np.abs(x - 34 * np.sin(y / 210) * r) + 30 * fbm(x / 130, y / 130, 3, 5) * r
    h = np.interp(d, [0, 11, 24, 80, 165, 225, 290, 331, 350, 420, 560, 900], [-3, -1.2, 2, 9, 17, 58, 108, 121, 166, 214, 252, 262])
    k = ss(14, 60, d); h = h + k * (15 * fbm(x / 75, y / 75, 4, 21) * (.35 + .65 * r) + 5 * fbm(x / 20, y / 20, 4, 31))
    h = h + ss(330, 520, d) * (44 * fbm(x / 230, y / 230, 4, 61) + 55 * ss(.1, .5, fbm(x / 420 + 2, y / 420, 3, 63)))
    q = (h + 5 * fbm(x / 90, y / 90, 2, 91)) / 27.; f = q - np.floor(q); h = lerp(h, h + 27. * (ss(.45, .9, f) - f) * .75, ss(40, 80, h) * (.35 + .65 * r))      # Sahyadri basalt benches
    c = ss(62, 38, np.abs(y)) * ss(338, 326, np.abs(x)) * ss(225, 250, np.abs(x)); h = lerp(h, np.minimum(h, DECK - 7), c)                       # shelf in front of the portals
    c = ss(58, 40, np.abs(y)) * ss(334, 346, np.abs(x)) * ss(420, 360, np.abs(x)); return lerp(h, np.maximum(h, DECK + 26), c)                   # cover over the tunnel mouths

class Valley:
    def __init__(w, trees=30000, stage=None):
        w.stage = stage      # None: finished; n: every pylon has cast n deck segments each way
        bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene; w.cut = None; w.village = False
        build_materials(); w.mats(); dam.World.lights_env(w); w.light(); w.terrain(); w.river(); w.bridge(); w.portals(); w.forest(trees)
    def light(w, el=44, az=-40):
        el, az = math.radians(el), math.radians(az); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); w.sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        w.sun.data.energy = 4.4; w.sun.data.color = (1., .92, .80); w.wmix.inputs[0].default_value = 0; w.bg.inputs[1].default_value = 1; w.amb.inputs[0].default_value = (.50, .66, .95, 1); w.amb.inputs[1].default_value = 1.05
        set_haze(250, 3400, (.52, .67, .84), 1.)
    def mats(w):
        def simple(name, col, rough=.6, metal=0., emit=None, es=0., nz=.0, sc=1.):
            s = Sh(name); c = col
            if nz: c = s.mix(s.math('MULTIPLY', s.smooth(s.noise(s.pos(), sc, 5, .65), .42, .72), nz), col, tuple(v * .5 for v in col))
            M[name] = s.out(s.bsdf(c, rough, metal, emit=emit, es=es))
        simple('asphalt', (.050, .051, .054), .85, nz=.5, sc=.6); simple('mark', (.80, .80, .76), .6); simple('stay', (.80, .78, .70), .45); simple('rail', (.45, .47, .49), .4, .8); simple('tunnel_wall', (.42, .42, .40), .6); simple('lamp', (.9, .9, .85), .4, emit=(1., .80, .52), es=9.)
        s = Sh('pcon'); p = s.pos(); st = s.noise(s.scale(p, (.5, .5, .035)), 1.2, 4, .6); c = s.mix(s.math('MULTIPLY', s.smooth(st, .48, .74), .40), (.60, .585, .54), (.33, .32, .30))
        z = s.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]; j = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('DIVIDE', z, 4.5)), .5)); c = s.mix(s.math('MULTIPLY', s.smooth(j, .035, .01), .45), c, (.22, .215, .20)); M['pcon'] = s.out(s.bsdf(c, .8))
        s = Sh('hill'); p = s.pos(); n = s.noise(p, .35, 4, .65); r = s.tint(s.img('aerial_rocks_02', s.scale(p, (.028, .028, .036)), box=True), (1.15, 1.02, .92), .75); r2 = s.tint(s.img('cliff_side', s.scale(p, (.05, .05, .05)), box=True), (.95, .86, .80), .75); r = s.mix(s.smooth(n, .4, .6), r, r2)
        g = s.n('ShaderNodeVectorMath', {0: s.img('aerial_grass_rock', s.scale(p, .035)), 1: (1.05, 1.35, .60)}, operation='MULTIPLY').outputs[0]; g = s.mix(1., g, s.attr('gcol', 'Color'), 'MULTIPLY')
        c = s.mix(s.smooth(s.math('ADD', s.attr('rock'), s.math('MULTIPLY', s.math('SUBTRACT', n, .5), .9)), .38, .62), g, s.mix(1., r, s.attr('rcol', 'Color'), 'MULTIPLY')); M['hill'] = s.out(s.bsdf(c, .92, nrm=s.bump(n, .9, 1.2), spec=.2), simple=(.09, .11, .05))
        s = Sh('stream'); p = s.pos(); b = s.bump(s.noise(s.scale(p, (1, .4, 1)), .8, 4, .65), .5, .4); f = s.smooth(s.noise(s.scale(p, (.35, .09, 1)), 1., 5, .7), .56, .70); M['stream'] = s.out(s.bsdf(s.mix(s.math('MULTIPLY', f, .75), (.015, .13, .14), (.70, .82, .84)), .16, nrm=b, spec=.5))
    def terrain(w):
        xs = dam.spaced(-1500, 1500, 2.4, -400, 400, 1.05, 22.); ys = dam.spaced(-700, 2300, 2.4, -90, 90, 1.02, 16.); X, Y = np.meshgrid(xs, ys); Z = height(X, Y); gy, gx = np.gradient(Z, ys, xs); sl = np.hypot(gx, gy)
        q = lambda f, o, s: np.clip(.5 + .5 * fbm(X * f, Y * f, o, s), 0, 1); rock = np.clip(ss(.75, 1.5, sl) + .4 * (q(.02, 3, 9) - .5) + .9 * ss(34, 16, np.abs(X - 34 * np.sin(Y / 210) * ss(70, 190, np.abs(Y)))) * (Z < 6), 0, 1)
        gc = lerp(np.array([.55, .95, .45]), np.array([1.25, 1.25, .62]), ss(.3, .7, q(.03, 4, 12))[..., None]); sb = np.clip(.5 + .5 * fbm(X * .006 + Z * .01, Z * .16, 4, 205), 0, 1)[..., None]; rc = lerp(np.array([1.15, 1.05, .98]), np.array([.55, .49, .46]), ss(.4, .62, sb))
        F = grid_faces(len(ys), len(xs)); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); f = V[F]; bad = (f[..., 2].min(1) < DECK + 14) & (np.abs(f[..., 0]).max(1) > 327) & (np.abs(f[..., 0]).max(1) < 520) & (np.abs(f[..., 1]).max(1) < 31.5); F = F[~bad]
        raw_mesh('hill', V, F, M['hill'], True, {'rock': (rock.ravel(), 'FLOAT'), 'gcol': (gc.reshape(-1, 3), 'FLOAT_COLOR'), 'rcol': (rc.reshape(-1, 3), 'FLOAT_COLOR')})
    def river(w): raw_mesh('stream', [(-60, -700, -.9), (60, -700, -.9), (60, 2300, -.9), (-60, 2300, -.9)], [(0, 1, 2, 3)], M['stream'], False)
    # ---------------------------------------------------------- bridge
    def deck(w, x0, x1, yc, name='deck', road=True):
        mb = MB(); h = DW / 2; prof = [(-h, 0), (-h, -.7), (-h + 4.5, -1.5), (-h + 7.5, -3.6), (h - 7.5, -3.6), (h - 4.5, -1.5), (h, -.7), (h, 0)]; n = len(prof)
        xs = np.linspace(x0, x1, max(2, int(abs(x1 - x0) / 9.7) + 1)); V = [(x, yc + a, DECK + b) for x in xs for a, b in prof]; F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(xs) - 1) for j in range(n)]
        mb.add(V, F, M['pcon']); mb.add(V[:n], [tuple(range(n))], M['pcon']); mb.add(V[-n:], [tuple(range(n))[::-1]], M['pcon']); L = x1 - x0; c = (x0 + x1) / 2
        if not road: return mb.obj(name)      # raw concrete while it is being cast
        mb.box((c, yc, DECK + .06), (L, DW - 5.4, .1), M['asphalt'])
        for s in (-1, 1):
            mb.box((c, yc + s * (h - 2.45), DECK + .5), (L, .42, 1.), M['pcon']); mb.box((c, yc + s * (h - .25), DECK + 1.25), (L, .12, .12), M['rail']); mb.box((c, yc + s * (h - .25), DECK + .75), (L, .08, .08), M['rail']); mb.box((c, yc + s * (h - 3.0), DECK + .13), (L, .22, .03), M['mark'])
            for x in np.arange(x0 + 1, x1, 3.2): mb.box((x, yc + s * (h - .25), DECK + .65), (.12, .12, 1.3), M['rail'])
        for l in (-4.8, 0, 4.8):
            for x in np.arange(x0 + 2, x1 - 3, 10.): mb.box((x + 1.5, yc + l, DECK + .13), (3.2, .18, .03), M['mark'])
        return mb.obj(name)
    def leg(w, mb, P, sx, sy, mat):
        """tapering rectangular leg through points P with sizes sx, sy"""
        V = [(p[0] + a * sx[i] / 2, p[1] + b * sy[i] / 2, p[2]) for i, p in enumerate(P) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k = len(P) - 1
        mb.add(V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(k) for j in range(4)] + [(3, 2, 1, 0), tuple(k * 4 + j for j in range(4))], mat)
    def pylon(w, x, yc):
        mb = MB(); z0 = float(height(x, yc)) - 4; o = DW / 2 + 1.8; mb.box((x, yc, z0 + 3.5), (21, 25, 7), M['pcon'])
        for s in (-1, 1): w.leg(mb, [(x, yc + s * 5., z0 + 5), (x, yc + s * o, DECK - 9), (x, yc + s * o, DECK + 3), (x, yc + s * 1.9, TOP - 34), (x, yc + s * 1.7, TOP)], [8.5, 7, 6.6, 5.6, 5], [5.5, 3.6, 3.4, 3.4, 3.2], M['pcon'])
        mb.box((x, yc, DECK - 6.6), (6.2, 2 * o, 4.2), M['pcon']); mb.box((x, yc, TOP - 17), (4.6, 3.6, 34), M['pcon']); mb.box((x, yc, TOP + .5), (6, 7.4, 1.4), M['pcon']); return mb.obj('pylon', .12)
    def stays(w, x, yc, n=NC):
        mb = MB()
        for s in (-1, 1):
            for d in (-1, 1):
                for i in range(n): a = 11 + 9.75 * i; mb.cyl((x + d * a, yc + s * (DW / 2 - 1.2), DECK + .2), (x + d * 1.6, yc + s * 1.5, TOP - 32 + 30 * i / (NC - 1)), .15, M['stay'], 6, caps=False)
        return mb.obj('stays')
    def bridge(w):
        for yc in YC:
            if w.stage is None: w.deck(-HALF - 24, HALF + 24, yc)
            for s in (-1, 1):
                x = s * PX; w.pylon(x, yc); z = float(height(s * 246, yc)); mb = MB(); mb.box((s * 246, yc, (z - 5 + DECK - 3.4) / 2), (4.2, 9, DECK - 3.4 - z + 5), M['pcon']); mb.box((s * 246, yc, DECK - 4.6), (5, 13, 2.2), M['pcon']); mb.obj('pier', .1)
                if w.stage is None: w.stays(x, yc); continue
                e = 13.5 + 9.75 * (w.stage - 1); w.deck(x - e, x + e, yc, road=False); w.stays(x, yc, w.stage); w.crane(x + 9, yc + (28 if yc > 0 else -28))
                for d in (-1, 1): w.traveller(x + d * e, yc, d)
    def traveller(w, x, yc, d):
        """cantilever form traveller: two trusses clamped on the finished deck, holding the mould for the next 9 m segment"""
        mb = MB(); Y, D = M['paint_yellow'], M['steel_dark']; X = lambda a: x + d * a; t = lambda p, q, r=.32: mb.cyl(p, q, r, Y, 8)
        for q in (-6.5, 6.5):
            y = yc + q; A, B, C, E, T = (X(-13), y, DECK + 1.2), (X(-1.5), y, DECK + 1.2), (X(10.5), y, DECK + 1.9), (X(-1.5), y, DECK + 8.5), (X(-13), y, DECK + 1.2)
            mb.box((X(-7), y, DECK + .4), (15, .9, .6), D)
            for p, r in ((A, B), (B, C), (A, E), (E, C), (B, E)): t(p, r, .42)
            t((X(-7), y, DECK + 1.2), (X(-7), y, DECK + 4.9), .25); t((X(4.5), y, DECK + 1.5), (X(4.5), y, DECK + 5.2), .25)
        for a, z in ((-1.5, 8.5), (10.5, 1.9), (-13, 1.2)): t((X(a), yc - 6.5, DECK + z), (X(a), yc + 6.5, DECK + z), .35)
        mb.box((X(10.2), yc, DECK + 2.5), (1., DW + 3, 1.), Y); mb.box((X(4.9), yc, DECK - 5.), (11, DW - 6, .8), Y); mb.box((X(4.9), yc, DECK - 4.4), (9.7, DW - 9, .3), D)
        for q in (-1, 1):
            mb.box((X(4.9), yc + q * (DW / 2 + .5), DECK - .8), (9.8, .35, 2.6), D); mb.box((X(4.9), yc + q * (DW / 2 + 1.5), DECK - 2.2), (11, 1.7, .2), Y)
            for a in (.3, 10.2): mb.cyl((X(a), yc + q * 9, DECK - 5), (X(a), yc + q * 9, DECK + 2.6), .12, D, 6)
            for a in np.arange(-.4, 10.6, 1.8): mb.cyl((X(a), yc + q * (DW / 2 + 2.3), DECK - 2.2), (X(a), yc + q * (DW / 2 + 2.3), DECK - .9), .05, Y, 5)
            mb.cyl((X(-.4), yc + q * (DW / 2 + 2.3), DECK - .9), (X(10.4), yc + q * (DW / 2 + 2.3), DECK - .9), .05, Y, 5)
        mb.obj('traveller')
    def crane(w, x, y):
        """tower crane standing beside the pylon"""
        mb = MB(); C = M['paint_red']; z0 = float(height(x, y)) - 2; z1 = TOP + 14; r = 1.1; n = int((z1 - z0) / 4); mb.box((x, y, z0 + 1), (7, 7, 3), M['pcon'])
        for a in (-r, r):
            for b in (-r, r): mb.box((x + a, y + b, (z0 + z1) / 2), (.26, .26, z1 - z0), C)
        for i in range(n):
            z = z0 + i * (z1 - z0) / n; h = (z1 - z0) / n; k = 1 if i % 2 else -1
            for f in (-r, r): mb.cyl((x - r * k, y + f, z), (x + r * k, y + f, z + h), .09, C, 5); mb.cyl((x + f, y - r * k, z), (x + f, y + r * k, z + h), .09, C, 5)
        s = -1 if x > 0 else 1; L = 52.
        for b in (-.8, .8): mb.box((x + s * (L - 14) / 2, y + b, z1 + 1), (L + 14, .22, .22), C)
        mb.box((x + s * L / 2, y, z1 + 2.6), (L, .22, .22), C)
        for i in range(26): a = i * 2.; mb.cyl((x + s * a, y - .8, z1 + 1), (x + s * (a + 1), y, z1 + 2.6), .07, C, 5); mb.cyl((x + s * (a + 1), y, z1 + 2.6), (x + s * (a + 2), y + .8, z1 + 1), .07, C, 5)
        mb.box((x - s * 12, y, z1 - .6), (4, 2, 3), M['pcon']); mb.box((x + s * 2, y - 1.9, z1 - .6), (2, 1.7, 2.2), M['white']); mb.cyl((x, y, z1), (x, y, z1 + 9), .3, C, 8); mb.cyl((x, y, z1 + 9), (x + s * 36, y, z1 + 2.6), .07, M['steel_dark'], 5); mb.cyl((x, y, z1 + 9), (x - s * 12, y, z1 + 1), .07, M['steel_dark'], 5)
        mb.cyl((x + s * 30, y, z1 + 1), (x + s * 30, y, DECK + 26), .06, M['steel_dark'], 5); mb.box((x + s * 30, y, DECK + 25), (.7, .7, 1.4), M['paint_yellow']); mb.obj('crane')
    # --------------------------------------------------- tunnel portals
    def portals(w):
        R0, R1, n = 11.6, 12.9, 30; arch = lambda r, e=0.: [(-r, -.3 - e)] + [(r * math.cos(a), 1.6 + r * .82 * math.sin(a)) for a in np.linspace(math.pi, 0, n)] + [(r, -.3 - e)]; H, WD = 27., 34.6
        for s in (-1, 1):
            f, b = s * (HALF - 3), s * (HALF + 27); mb = MB(); X = lambda x, P, yc: [(x, yc + p, DECK + q) for p, q in P]
            for yc in YC:
                A, B = arch(R0), arch(R1); k = len(A); m = 60
                # headwall around the opening
                O = [(-WD / 2 if yc < 0 else -17., -9)] + [(np.clip(p * 3, -WD / 2 if yc < 0 else -17., WD / 2 if yc > 0 else 17.), H - 3 if q > 1.6 + 1e-6 else q) for p, q in A[1:-1]] + [(WD / 2 if yc > 0 else 17., -9)]
                mb.add(X(f, A, yc) + X(f, O, yc), [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], M['pcon'])
                # projecting ring and lined bore
                g = f - s * 1.6; mb.add(X(g, A, yc) + X(g, B, yc) + X(f, B, yc), [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(k + i, k + i + 1, 2 * k + i + 1, 2 * k + i) for i in range(k - 1)], M['concrete'])
                e = s * (HALF + 210); xs = [g, f + s * 30, e]; mb.add([v for x in xs for v in X(x, A, yc)], [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(2) for i in range(k - 1)], M['tunnel_wall'], True); mb.add(X(e, A, yc), [tuple(range(k))], M['bore'])
                mb.box((s * (HALF + 105), yc, DECK - .1), (260, 23, .3), M['asphalt'])
                for x in np.arange(6, 205, 9.):
                    for q in (-1, 1): mb.box((s * (HALF + x), yc + q * 6.2, DECK + 9.2), (3.4, .5, .16), M['lamp'])
            mb.box(((f + b) / 2, 0, DECK + H - 2), (abs(b - f), 2 * 17 + WD, 2.2), M['pcon']); mb.box((f - s * .5, 0, DECK + H - 1.2), (2.4, 2 * 17 + WD + 1.6, 3.2), M['concrete'])
            for q in (-1, 1): mb.box(((f + b) / 2 + s * .4, q * (17 + WD / 2 + .1), DECK + H / 2 - 8), (abs(b - f), 1.4, H + 12), M['pcon'])
            mb.box((f + s * 2.1, 0, DECK - 5.95), (4, 2 * 17 + WD, 11.1), M['pcon']); mb.obj('portal'); [w.board(f - s * .35, DECK + H - 7.0, -s, 14.5, yc) for yc in YC]
    def board(w, x, z, face, wd, y=0.):
        """JUST KNOW IT board above the tunnel gate, facing along x"""
        h = wd * 480 / 1032; mb = MB(); mb.box((x - face * .25, y, z), (.5, wd + .7, h + .7), M['steel_dark']); mb.obj('board'); X = x + face * .03; a = -face * wd / 2
        o = raw_mesh('logo', [(X, y - a * -1 if 0 else y + a * 1, z - h / 2), (X, y - a, z - h / 2), (X, y - a, z + h / 2), (X, y + a, z + h / 2)], [(0, 1, 2, 3)], None, False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [1, 0, 0, 0, 0, 1, 1, 1] if 0 else [0, 0, 1, 0, 1, 1, 0, 1])
        s = Sh('logo'); t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); t.image = image(LOGO); o.data.materials.append(s.out(s.bsdf(t.outputs[0], .45, emit=t.outputs[0], es=.25)))
    # ---------------------------------------------------------- forest
    def forest(w, n):
        T = [props.tree(f'tree{i}', i + 1, H, W, M[m], M['bark'], k, lo, ls) for i, (H, W, m, k, lo, ls) in enumerate(((8., 7., 'leaf', 1500, 12, .56), (9.5, 6., 'leaf2', 1400, 11, .54), (7., 7.6, 'leaf2', 1500, 13, .56), (11., 6.6, 'leaf', 1600, 13, .58)))]
        for o in T: o.location = (0, 0, -900)
        q = np.random.RandomState(4); m = int(n * 4.5); y = -420 + 1500 * q.rand(m)**1.35; x = q.uniform(-560, 560, m); z = height(x, y); e = 2.; sl = np.hypot(height(x + e, y) - height(x - e, y), height(x, y + e) - height(x, y - e)) / (2 * e)
        ok = (z > 4) & (sl < 1.25) & (fbm(x / 60, y / 60, 4, 77) * 1.1 + .62 > q.rand(m)); ok &= ~((np.abs(y) < 41) & (np.abs(x) > 226) & (np.abs(x) < 362)); ok &= ~((np.abs(np.abs(x) - PX) < 29) & (np.abs(y) < 52)) & ~((np.abs(np.abs(x) - 246) < 9) & (np.abs(y) < 32))
        i = np.flatnonzero(ok)[:n]; k = q.randint(0, 4, len(i)); s = q.uniform(.75, 1.7, len(i)); print('trees', len(i))
        for j, o in enumerate(T): a = i[k == j]; instancer(f'fo{j}', o, np.stack([x[a], y[a], z[a] - .4], 1), np.stack([0 * a, 0 * a, q.uniform(0, 6.28, len(a))], 1), s[k == j])
