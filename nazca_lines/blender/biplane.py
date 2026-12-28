"""The red biplane of the Nazca film: open cockpit, bare radial engine, wire-braced wings, Just KnowIt livery. +x nose, +y left wing, metres."""
import os, sys
NAZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.dirname(NAZ); sys.path.insert(0, REPO + "/amazon_anaconda/blender")
from base import *
from yellow import plate, smooth_poly, paint
TN = NAZ + "/textures/"
KEYS = [(1.60, .43, -.52, .36, 2), (1.30, .445, -.55, .385, 2.1), (.6, .435, -.58, .40, 2.3), (-.1, .42, -.58, .405, 2.5), (-1.2, .37, -.53, .41, 2.4), (-2.2, .28, -.41, .33, 2.2), (-3.4, .165, -.24, .215, 2.1), (-4.55, .045, -.05, .12, 2)]
CK = (-1.24, -.42)                                 # cockpit opening
def ribs(k, uv, n, seam=.35):
    """fabric drawn tight over the ribs."""
    x = k.node("SeparateXYZ", {0: uv}).outputs[0]; f = k.math('FRACT', k.math('MULTIPLY', x, n)); d = k.math('MULTIPLY', k.math('ABSOLUTE', k.math('SUBTRACT', f, .5)), 2.); return k.math('POWER', d, 9.)
def wingpaint(name, tex, n=15):
    k = M(name, rough=.5, Coat_Weight=.16, Coat_Roughness=.22); uv = k.coord("UV"); k.base(k.tex(tex, vec=uv, ext='EXTEND').outputs[0]); k.bump(k.math('ADD', ribs(k, uv, n), k.math('MULTIPLY', k.noise(3, 4, k.coord()), .25)), .30, .008); k.rough(k.math('ADD', k.math('MULTIPLY', k.noise(7, 5, k.coord()), .22), .38)); return k.m
def engine(C, met, blk, brs, dark):
    """nine-cylinder radial."""
    fin = M("eng_fin", (.20, .20, .205), .42, .9); fin.rough(mapr(fin, fin.noise(40, 4, fin.coord()), .3, .7, .3, .6)); B = Batch("BI_case", met, C); B.tube((1.62, 0, -.07), (2.02, 0, -.07), .20, .175, 36); B.tube((2.02, 0, -.07), (2.14, 0, -.07), .15, .075, 32); F = Batch("BI_cyl", fin.m, C); R = Batch("BI_rock", met, C); P = Batch("BI_push", brs, C); X = Batch("BI_exh", M("eng_exh", (.30, .17, .10), .45, .9).m, C)
    for i in range(9):
        a = 2 * math.pi * i / 9 + math.pi / 2; u = Vector((0, math.cos(a), math.sin(a))); w = Vector((0, -math.sin(a), math.cos(a))); o = Vector((1.84, 0, -.07)); F.tube(o + u * .17, o + u * .47, .070, None, 20)
        for q in np.linspace(.22, .46, 13): F.tube(o + u * q, o + u * (q + .008), .097 if q < .38 else .105, None, 22)
        for g in (1, -1): c = o + u * .485 + w * .052 * g; R.ball(c, .042, 14, 10, (1.5, 1, 1)); P.tube(o + Vector((.13, 0, 0)) + u * .17 + w * .03 * g, o + Vector((.075, 0, 0)) + u * .48 + w * .055 * g, .0085, None, 8)
        X.path([o + u * .43 - Vector((.06, 0, 0)), o + u * .43 - Vector((.17, 0, 0)), o + u * .38 - Vector((.21, 0, 0))], .026, 10); X.tube(o + u * .455 + Vector((.09, 0, 0)), o + u * .455 + Vector((.12, 0, 0)), .011, None, 8)
    ring = [(1.63, .385 * math.cos(a), -.07 + .385 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 49)]; X.path(ring, .036, 12); X.path([(1.63, -.24, -.38), (1.50, -.30, -.56), (1.10, -.34, -.68), (.72, -.34, -.70)], .046, 14)
    for b in (B, F, R, P, X): b.done()
def build():
    C = coll("BI"); root = empty("BI_root", C); red = M("bi_red", (.38, .008, .008), .34, Coat_Weight=.5, Coat_Roughness=.08); red.rough(mapr(red, red.noise(8, 5, red.coord()), .3, .7, .26, .46)); red = red.m; cream = M("bi_cream", (.82, .72, .50), .4, Coat_Weight=.3).m; met = M("bi_met", (.66, .66, .68), .24, 1.).m; dark = M("bi_dark", (.02, .02, .022), .5).m; blk = M("bi_rub", (.018, .018, .02), .85).m; brs = M("bi_brs", (.62, .42, .18), .3, 1.).m; navy = M("bi_navy", (.010, .016, .05), .35, Coat_Weight=.4).m
    lea = M("bi_leather", (.16, .062, .026), .5, Coat_Weight=.2); lea.bump(lea.noise(70, 5, lea.coord()), .4, .003); lea.base(lea.mix(lea.noise(9, 5, lea.coord()), (.20, .080, .034, 1), (.085, .032, .014, 1))); lea = lea.m; wood = M("bi_wood", (.22, .085, .03), .28, Coat_Weight=.8).m
    # fuselage
    sR, sL = [paint("bi_s" + q, TN + f"side_{q}.png", rough=.34, coat=.5) for q in "RL"]; xs = np.unique(np.concatenate([np.linspace(1.6, -4.55, 74), [CK[0], CK[1]]])); n = 72; SEC = interp_sections(KEYS, xs); V = loft(SEC, n); hole = lambda j, i: CK[0] < (xs[j] + xs[j + 1]) / 2 < CK[1] and min(i + .5, n - i - .5) / n * 360 < 47
    F = ring_faces(len(xs), n, hole) + [tuple(range((len(xs) - 1) * n, len(xs) * n)), tuple(range(n))[::-1]]; uf = lambda v: ((v[0] + 4.8) / 6.8, (v[2] + .7) / 1.3); o = mesh("BI_fus", V, F, [sL, sR], C, uvs=[uf(v) for v in V], sharp=40); lay = o.data.uv_layers[0].data
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); lay = o.data.uv_layers[0].data
    for p in o.data.polygons:
        if p.center.y < 0: p.material_index = 1
        else:
            for li in p.loop_indices: lay[li].uv[0] = 1 - lay[li].uv[0]
    xi = [x for x in xs if CK[0] - .02 <= x <= CK[1] + .02]; Vi = loft([(a, b * .955, c + .02, d - .006, e) for a, b, c, d, e in interp_sections(KEYS, xi)], n); m0 = len(xi); mesh("BI_tub", Vi, [f[::-1] for f in ring_faces(m0, n, lambda j, i: min(i + .5, n - i - .5) / n * 360 < 48)] + [tuple(range(n)), tuple(range((m0 - 1) * n, m0 * n))[::-1]], M("bi_tub", (.045, .05, .042), .7).m, C)
    # padded coaming round the opening
    f = lambda x: interp_sections(KEYS, [x])[0]
    def rim(x, s): _, w, zb, zt, p = f(x); t = math.radians(47); return (x, s * w * math.sin(t) ** (2 / p), (zb + zt) / 2 + (zt - zb) / 2 * math.cos(t) ** (2 / p) + .006)
    def cross(x): _, w, zb, zt, p = f(x); return [(x, w * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t)), (zb + zt) / 2 + (zt - zb) / 2 * math.cos(t) ** (2 / p) + .006) for t in np.radians(np.linspace(-47, 47, 17))]
    B = Batch("BI_rim", lea, C); r = np.linspace(CK[0], CK[1], 12); B.path([rim(x, 1) for x in r], .026, 12); B.path([rim(x, -1) for x in r], .026, 12); [B.path(cross(x), .026, 12) for x in CK]; [B.ball(rim(x, s), .028, 12, 8) for x in CK for s in (1, -1)]
    zt = f(CK[0])[3]; B.done(); hd = Batch("BI_rest", red, C); [hd.ball((CK[0] - .23 - q * .62, 0, zt - .02 - .05 * q), .15 * (1 - q) ** .55 + .012, 22, 14, (1.25, .85, 1.)) for q in np.linspace(0, .96, 16)]; hd.done(); B = Batch("BI_pad", lea, C); B.ball((CK[0] - .035, 0, zt + .060), .085, 20, 12, (.45, 1.0, .9)); B.done()
    # windscreen: three flat panes in a thin frame
    zf = f(CK[1] + .1)[3]; A_ = [(CK[1] + .10, -.30, zf - .055), (CK[1] + .27, -.13, zf - .005), (CK[1] + .27, .13, zf - .005), (CK[1] + .10, .30, zf - .055)]; T_ = [(CK[1] + .01, -.235, zf + .175), (CK[1] + .14, -.115, zf + .235), (CK[1] + .14, .115, zf + .235), (CK[1] + .01, .235, zf + .175)]; mesh("BI_screen", A_ + T_, [(i, i + 1, i + 5, i + 4) for i in range(3)], glass("bi_glass"), C, smooth=False); B = Batch("BI_sframe", met, C); B.path(A_, .008, 8); B.path(T_, .008, 8); [B.tube(a, b, .008, None, 8) for a, b in zip(A_, T_)]; B.done()
    # panel and stick
    B = Batch("BI_panel", dark, C); B.box((CK[1] + .03, 0, .19), (.03, .62, .25)); B.path([(-.55, 0, -.45), (-.53, .0, -.16), (-.53, 0, -.02)], .013, 10); B.tube((-.53, 0, -.03), (-.53, 0, .09), .019, None, 14); B.done(); fc = M("bi_dial", (.86, .85, .78), .45).m; B = Batch("BI_dial", met, C); D = Batch("BI_face", fc, C); H_ = Batch("BI_hand", dark, C)
    for i, (y, z, rr) in enumerate(((-.20, .235, .044), (-.10, .245, .044), (0, .25, .048), (.10, .245, .044), (.20, .235, .044), (-.15, .14, .036), (0, .14, .040), (.15, .14, .036))): x = CK[1] + .014; B.tube((x, y, z), (x - .012, y, z), rr + .006, None, 26); D.tube((x - .012, y, z), (x - .014, y, z), rr, None, 26); a = i * 1.3; H_.tube((x - .016, y, z), (x - .016, y + rr * .8 * math.sin(a), z + rr * .8 * math.cos(a)), .0025, None, 6)
    [b.done() for b in (B, D, H_)]; B = Batch("BI_seat", lea, C); B.box((-.96, 0, -.34), (.42, .44, .09)); B.box((-1.17, 0, -.04), (.08, .44, .56), Matrix.Rotation(-.10, 3, 'Y')); q = B.done(); b = q.modifiers.new("b", 'BEVEL'); b.width = .03; b.segments = 3
    # wings
    foil = naca(.10, .045, .4, 22)
    def panel(y0, y1, xl, ch, z, dih, m=26):
        st = [(y, xl, ch, z + (y - y0) * dih, 1.) for y in np.linspace(y0, y1 - .55, m)]
        for t in np.linspace(0, 1, 14)[1:]: k = max(math.cos(t * math.pi / 2) ** .60 if t < 1 else .10, .10); y = y1 - .55 + .55 * math.sin(t * math.pi / 2); st.append((y, xl - ch * .40 * (1 - k), ch * k, z + (y - y0) * dih, max(k, .35)))
        return st
    U = (.0, 4.65, 1.18, 1.46, 1.12, .012); L = (.36, 4.25, .52, 1.40, -.50, .045); zu = lambda y: U[4] + y * U[5]; zl = lambda y: L[4] + (y - L[0]) * L[5]
    wing("BI_uL", panel(*U), wingpaint("bi_uL", TN + "wing_upL.png"), C, 1, foil); wing("BI_uR", panel(*U), wingpaint("bi_uR", TN + "wing_upR.png"), C, -1, foil); [wing("BI_l" + q, panel(*L), wingpaint("bi_lo" + q, TN + f"wing_lo{q}.png", 13), C, g, foil) for q, g in (("L", 1), ("R", -1))]
    # struts, wires
    B = Batch("BI_strut", cream, C); W = Batch("BI_wire", met, C); ys = 3.15
    def strut(a, b, w=.045):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); f_ = Vector((1, 0, 0)); f_ = (f_ - d * f_.dot(d)).normalized(); s_ = d.cross(f_); pr = [(w * math.cos(t), w * .36 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 17)[:-1]]; B.add([a + f_ * p + s_ * q for p, q in pr] + [b + f_ * p + s_ * q for p, q in pr], [(i, (i + 1) % 16, 16 + (i + 1) % 16, 16 + i) for i in range(16)])
    for s in (1, -1):
        fu, ru, fl, rl = Vector((.90, s * ys, zu(ys) - .03)), Vector((.02, s * ys, zu(ys) - .03)), Vector((.24, s * ys, zl(ys) + .06)), Vector((-.62, s * ys, zl(ys) + .06)); strut(fu, fl); strut(ru, rl); strut(ru, fl, .034)
        c1, c2 = Vector((.90, s * .62, zu(.62) - .03)), Vector((.02, s * .62, zu(.62) - .03)); b1, b2 = Vector((.98, s * .35, .27)), Vector((.12, s * .34, .27)); strut(c1, b1, .036); strut(c2, b2, .036); strut(c2, b1, .028)
        r1, r2 = Vector((.24, s * .42, -.44)), Vector((-.62, s * .40, -.44))
        for a, b in ((fu, r1), (ru, r2), (c1, fl), (c2, rl), (fu, rl), (c1, c2 * Vector((1, -1, 1)))): [W.tube(a + Vector((e, 0, 0)), b + Vector((e, 0, 0)), .0055, None, 6) for e in (-.02, .02)]
        mid = (r1 + fu) / 2; W.tube(mid, (r2 + ru) / 2, .010, None, 8)
    # undercarriage: legs, spats
    G = Batch("BI_leg", red, C); Ty = Batch("BI_tyre", blk, C); Sp = Batch("BI_spat", red, C); Hb = Batch("BI_hub", met, C); ax = Vector((1.02, 0, -1.36))
    for s in (1, -1):
        w = ax + Vector((0, s * .98, 0)); strut((1.10, s * .34, -.45), w + Vector((.03, -s * .05, .06)), .060); strut((.42, s * .36, -.50), w + Vector((-.05, -s * .05, .05)), .042); strut(w + Vector((0, -s * .08, .02)), (.95, -s * .10, -.58), .026); Ty.wheel(w, .30, .11, 40); Hb.tube(w - Vector((0, .08, 0)), w + Vector((0, .08, 0)), .10, None, 24)
        R_ = []; m = 36                      # spat: a lofted teardrop
        for q in (1 - np.cos(np.linspace(0, np.pi, 44))) / 2: h = .285 * (q ** .5 * (1 - q) ** .85) / .5045 + .002; R_ += [w + Vector((.52 - 1.24 * q, .50 * h * math.cos(a), .13 - .03 * q + h * math.sin(a))) for a in np.linspace(0, 2 * np.pi, m, endpoint=False)]
        Sp.add(R_, [(r_ * m + i, r_ * m + (i + 1) % m, (r_ + 1) * m + (i + 1) % m, (r_ + 1) * m + i) for r_ in range(43) for i in range(m)])
    tw = Vector((-4.12, 0, -.50)); Ty.wheel(tw, .12, .07, 24); G.tube((-3.75, 0, -.18), tw + Vector((0, .055, 0)), .018, None, 10); G.tube((-3.75, 0, -.18), tw - Vector((0, .055, 0)), .018, None, 10); G.tube(tw - Vector((0, .055, 0)), tw + Vector((0, .055, 0)), .02, None, 10); [b.done() for b in (B, W, G, Ty, Sp, Hb)]
    # tail
    fm = paint("bi_fin", TN + "fin.png", coat=.45, rough=.34); out = smooth_poly([(-3.55, .20), (-3.80, .52), (-4.08, .92), (-4.36, 1.16), (-4.68, 1.18), (-4.92, .98), (-5.04, .62), (-5.02, .22), (-4.84, -.10), (-4.58, -.10), (-4.1, .10)], 80); plate(out, .035, fm, "BI_fin", C, uvf=lambda v: ((v[0] + 5.1) / 1.6, (v[2] + .15) / 1.4))
    for s in (1, -1): so = smooth_poly([(-3.55, s * .06), (-3.66, s * .60), (-3.86, s * 1.18), (-4.14, s * 1.56), (-4.46, s * 1.58), (-4.70, s * 1.24), (-4.80, s * .68), (-4.74, s * .24), (-4.45, s * .07)], 64); plate(so, .03, red, f"BI_stab{s}", C, 'xy', .12)
    B = Batch("BI_tw", met, C); [(B.tube((-4.25, 0, .95), (-4.18, s * 1.0, .13), .005, None, 6), B.tube((-4.05, 0, -.12), (-4.18, s * 1.0, .11), .005, None, 6)) for s in (1, -1)]; B.done(); B = Batch("BI_hinge", dark, C); B.tube((-4.52, 0, -.05), (-4.52, 0, 1.14), .010, None, 8); [B.tube((-4.34, s * .1, .12), (-4.34, s * 1.52, .12), .012, None, 8) for s in (1, -1)]; B.done()
    engine(C, met, blk, brs, dark)
    # propeller
    pr = empty("BI_prop", C); pr.location = (2.20, 0, -.07); pr.rotation_mode = 'XYZ'; B = Batch("BI_spin", met, C); B.ball((0, 0, 0), .10, 24, 14, (1.5, 1, 1)); B.tube((-.05, 0, 0), (.03, 0, 0), .13, None, 28); B.done().parent = pr; R_ = 1.24; d = prop_disc("BI_disc", (.0, 0, 0), 0, R_, C); d.parent = pr; vv = []; ff = []
    for s in (1, -1):
        n0 = len(vv); m = 24
        for rr in np.linspace(.06, R_, 26):
            q = rr / R_; c = .098 * math.sin(math.pi * min(1, q * .82 + .16)) ** .8 + .012; tw_ = math.radians(66 - 48 * q); th = .030 * (1 - q) + .008
            for t in np.linspace(0, 2 * np.pi, m, endpoint=False): a, b = c * math.cos(t), th * math.sin(t); vv.append((a * math.sin(tw_) + b * math.cos(tw_), s * (a * math.cos(tw_) - b * math.sin(tw_)), s * rr))
        ff += [(n0 + j * m + i, n0 + j * m + (i + 1) % m, n0 + (j + 1) * m + (i + 1) % m, n0 + (j + 1) * m + i) for j in range(25) for i in range(m)] + [tuple(n0 + 25 * m + i for i in range(m))]
    mesh("BI_blades", vv, ff, wood, C).parent = pr; parent_all(C, root); return C, root
SEAT = (-.92, 0, -.09)
