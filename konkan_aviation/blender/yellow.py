"""Hero aircraft: small high-wing vintage monoplane in Just KnowIt livery."""
from kit import *

def plate(outline, t, mat, name, col, plane='xz', at=0., inner=.86, uvf=None):
    """Thin lens-section surface from a 2D outline (fin, tailplane)."""
    o = np.array(outline, float); c = o.mean(0); n = len(o); inn = c + (o - c) * inner; V = []
    def P(p, h): return (p[0], at + h, p[1]) if plane == 'xz' else (p[0], p[1], at + h)
    mid = c + (o - c) * (inner + (1 - inner) * .72)
    for ring, h in ((inn, t), (mid, t * .62), (o, 0), (mid, -t * .62), (inn, -t)): V += [P(p, h) for p in ring]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range(4 * n, 5 * n))]
    ob = mesh(name, V, F, mat, col, uvs=[uvf(v) for v in V] if uvf else None, sharp=50)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob

def smooth_poly(pts, n=64):
    from scipy.interpolate import splprep, splev
    p = np.array(pts + [pts[0]], float); tck, _ = splprep(p.T, s=0, per=True, k=3); return np.array(splev(np.linspace(0, 1, n, endpoint=False), tck)).T

def paint(name, tex, h=None, bump=.25, alpha=None, coat=.35, rough=.38, tintc=None):
    k = M(name, rough=rough, Coat_Weight=coat, Coat_Roughness=.12)
    uv = k.coord("UV"); t = k.tex(tex, vec=uv, ext='EXTEND')
    c = t.outputs[0]
    if tintc: c = k.mix(1., c, tintc, 'COLOR')
    k.base(c); n = k.noise(9, 5, k.coord()); k.rough(k.math('ADD', k.math('MULTIPLY', n, .22), rough - .11))
    if h: k.bump(k.tex(h, True, uv, ext='EXTEND').outputs[0], bump, .012)
    if alpha is not None: k.link(alpha(k, uv), k.b.inputs["Alpha"])
    return k.m

def build(name="YELLOW", tintc=None, detail=True):
    C = coll(name); root = empty(name + "_root", C); S = root["parts"] = name
    sideR = paint(name + "_sR", GEN + "yel_side_R.png", GEN + "yel_side_R_h.png", .5, tintc=tintc); sideL = paint(name + "_sL", GEN + "yel_side_L.png", GEN + "yel_side_L_h.png", .5, tintc=tintc)
    def dmg_alpha(k, uv):   # damage switch: value node keyed 0/1 by choreography
        v = k.node("Value"); v.name = "DAMAGE"; v.outputs[0].default_value = 0.
        a = k.tex(GEN + "yel_wing_R_dmg_a.png", True, uv, ext='EXTEND').outputs[0]
        cc = k.mix(v.outputs[0], k.b.inputs["Base Color"].links[0].from_socket, k.tex(GEN + "yel_wing_R_dmg.png", vec=uv, ext='EXTEND').outputs[0]); k.base(cc)
        return k.math('SUBTRACT', 1., k.math('MULTIPLY', v.outputs[0], k.math('SUBTRACT', 1., a)))
    wR = paint(name + "_wR", GEN + "yel_wing_R.png", GEN + "yel_wing_h.png", .4, dmg_alpha if not tintc else None, tintc=tintc, rough=.45, coat=.2)
    wL = paint(name + "_wL", GEN + "yel_wing_L.png", GEN + "yel_wing_h.png", .4, tintc=tintc, rough=.45, coat=.2)
    yc = (.85, .36, .012) if not tintc else tintc[:3]
    yel = M(name + "_plain", yc, .4, Coat_Weight=.3); g = yel.noise(5, 6, yel.coord()); yel.base(yel.mix(yel.math('MULTIPLY', g, .35), (*yc, 1), (yc[0] * .72, yc[1] * .62, yc[2], 1))); yel = yel.m
    tan = M(name + "_tan", (.36, .20, .10), .7).m; dark = M(name + "_dark", (.025, .025, .028), .5).m; blk = M(name + "_rubber", (.018, .018, .02), .85).m
    met = M(name + "_metal", (.62, .63, .65), .28, 1.).m; brs = M(name + "_brass", (.7, .48, .2), .3, 1.).m; gl = glass(name + "_glass")
    # --- fuselage
    keys = [(1.98, .17, -.33, .02, 2.1), (1.93, .27, -.42, .09, 2.1), (1.8, .345, -.50, .145, 2.2), (1.5, .385, -.56, .18, 2.3), (1.0, .42, -.63, .20, 2.6), (.5, .435, -.67, .15, 3.2), (-.2, .435, -.68, .13, 3.4), (-1.1, .41, -.64, .15, 3.2), (-1.9, .335, -.53, .20, 2.7), (-3.0, .215, -.36, .17, 2.4), (-4.0, .11, -.20, .125, 2.2), (-4.62, .03, -.08, .09, 2)]
    xs = np.unique(np.concatenate([np.linspace(1.98, 1.8, 7), np.linspace(1.8, -4.62, 70), [.80, -1.72]]))[::-1]; n = 56
    SEC = interp_sections(keys, xs); V = loft(SEC, n)
    op = lambda j, i: (-1.75 < (xs[j] + xs[j + 1]) / 2 < .80) and min(i + .5, n - i - .5) / n * 360 < 48
    F = ring_faces(len(xs), n, op); F.append(tuple(range(n))[::-1])
    uR = lambda v: ((v[0] + 4.8) / 6.8, (v[2] + 1) / 2)
    o = mesh(name + "_fus", V, F, [sideL, sideR], C, uvs=[uR(v) for v in V], sharp=45)
    lay = o.data.uv_layers[0].data
    for p in o.data.polygons:      # left side gets the un-mirrored left texture
        if p.center.y < 0: p.material_index = 1
        else:
            for li in p.loop_indices: lay[li].uv[0] = 1 - lay[li].uv[0]
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if sum(p.normal.z * (p.center.z + .2) for p in o.data.polygons) < 0: o.data.flip_normals()
    if detail:
        xi = [x for x in xs if -1.76 < x < .84]; inn = [(a, b * .965, c + .02, d - .005, e) for a, b, c, d, e in interp_sections(keys, xi)]
        Vi = loft(inn, n); mesh(name + "_inner", Vi, [f[::-1] for f in ring_faces(len(xi), n, lambda j, i: min(i + .5, n - i - .5) / n * 360 < 49)], tan, C)
        b = Batch(name + "_cabin", tan, C)
        for x in (-.18, -.95):
            for y in (-.2, .2):
                b.box((x, y, -.33), (.42, .34, .12)); b.box((x - .22, y, -.02), (.09, .34, .58), Matrix.Rotation(-.14, 3, 'Y'))
        b.box((-1.45, 0, -.12), (.4, .6, .3)); b.done()
        b = Batch(name + "_dash", dark, C); b.box((.70, 0, .06), (.05, .78, .24)); b.box((.78, 0, .20), (.22, .76, .03))
        for y in (-.2, .2): b.tube((.38, y, -.6), (.33, y, -.02), .014); b.ball((.33, y, 0), .025)
        b.done()
        b = Batch(name + "_dials", met, C)
        for y in np.linspace(-.28, .28, 5): b.tube((.675, y, .08), (.665, y, .08), .045, n=16)
        b.done()
    # sill coaming
    b = Batch(name + "_frame", yel, C); r = .013
    zs = lambda x: float(np.interp(x, [-1.75, -1.1, -.2, .5, .8], [.10, .06, .035, .055, .09]))
    ys = lambda x: float(np.interp(x, [-1.75, -1.1, -.2, .5, .8], [.30, .365, .39, .39, .37]))
    for s in (1, -1):
        sill = [(x, s * ys(x), zs(x)) for x in np.linspace(.80, -1.75, 14)]; b.path(sill, .017)
        A = (.80, s * .37, .10); T0 = (.40, s * .33, .775); T1 = (-.98, s * .33, .755); R = (-1.75, s * .27, .11)
        b.path([A, T0, T1, R], .016); b.tube((.05, s * ys(.05), zs(.05)), (.02, s * .33, .77), r); b.tube((-.98, s * ys(-.98), zs(-.98)), T1, r)
        b.tube((.05, s * ys(.05), zs(.05)), T0, r * .9); b.tube((-.45, s * ys(-.45), zs(-.45)), (-.47, s * .33, .765), r)
    for x, z, y in ((.40, .775, .33), (.02, .77, .33), (-.47, .765, .33), (-.98, .755, .33), (-1.36, .435, .30), (-1.75, .11, .27)): b.tube((x, -y, z), (x, y, z), r)
    b.tube((.40, 0, .775), (.86, 0, .19), r * .8); b.tube((-.98, 0, .755), (-1.75, 0, .13), r * .8)
    b.done()
    gv = []; gf = []
    def q(*p): n0 = len(gv); gv.extend(p); gf.append(tuple(range(n0, n0 + len(p))))
    for s in (1, -1):
        q((.80, s * .37, .10), (.05, s * ys(.05), zs(.05)), (.02, s * .33, .77), (.40, s * .33, .775))
        q((.05, s * ys(.05), zs(.05)), (-.98, s * ys(-.98), zs(-.98)), (-.98, s * .33, .755), (.02, s * .33, .77))
        q((-.98, s * ys(-.98), zs(-.98)), (-1.75, s * .27, .11), (-.98, s * .33, .755))
        q((.40, s * .33, .775), (.80, s * .37, .10), (.86, 0, .19), (.40, 0, .775))
        q((-.98, s * .33, .755), (-1.75, s * .27, .11), (-1.75, 0, .13), (-.98, 0, .755))
    q((.40, -.33, .775), (.40, .33, .775), (-.98, .33, .755), (-.98, -.33, .755)); mesh(name + "_glass", gv, gf, gl, C, smooth=False)
    # --- wings: stations y, x_le, chord, z, thick
    st = [(y, .56, 1.55, .80 + (y - .34) * .028, 1.) for y in np.linspace(.36, 4.75, 24)]
    for t in np.linspace(0, 1, 13)[1:]:
        y = 4.75 + .80 * math.sin(t * math.pi / 2); k = math.cos(t * math.pi / 2) ** .62 if t < 1 else .10
        k = max(k, .10); st.append((y, .56 - 1.55 * .42 * (1 - k), 1.55 * k, .80 + (y - .34) * .028, max(k, .35)))
    foil = naca(.125, .035, .4, 20)
    WR = wing(name + "_wingR", st, wR, C, -1, foil); WL = wing(name + "_wingL", st, wL, C, 1, foil)
    b = Batch(name + "_struts", yel, C)
    for s in (1, -1):
        for x in (.18, -.62): b.tube((.10, s * .43, -.56), (x, s * 2.75, .83), .03, n=10)
        for x in (.18, -.62): b.tube((x * .55 - .02, s * 1.72, .18), (x, s * 1.95, .80), .013)
        b.tube((.18, s * .33, .77), (.18, s * .38, .83), .02); b.tube((-.62, s * .33, .77), (-.62, s * .38, .83), .02)
        # gear legs
        b.tube((.62, s * .34, -.58), (.86, s * .93, -1.22), .034, .028); b.tube((-.02, s * .36, -.62), (.84, s * .90, -1.20), .024)
        b.tube((.62, s * .02, -.78), (.86, s * .80, -1.18), .017)
        b.box((.86, s * .97, -1.22), (.09, .05, .09))
    b.tube((.62, 0, -.58), (.62, 0, -.80), .02); b.tube((-4.1, 0, -.18), (-4.36, 0, -.36), .018); b.done()
    b = Batch(name + "_tyres", blk, C)
    for s in (1, -1): b.wheel((.86, s * 1.06, -1.22), .27, .17)
    b.wheel((-4.38, 0, -.40), .10, .06, 18); b.done()
    b = Batch(name + "_hubs", met, C)
    for s in (1, -1): b.tube((.86, s * 1.00, -1.22), (.86, s * 1.125, -1.22), .152, .12, n=20); b.tube((.86, s * 1.1, -1.22), (.86, s * 1.15, -1.22), .04, n=10)
    b.tube((-4.38, -.028, -.40), (-4.38, .028, -.40), .05, n=12)
    b.tube((.40, -2.9, .66), (.70, -2.9, .66), .012); b.tube((.05, -2.9, .85), (.40, -2.9, .66), .009)   # pitot
    b.tube((1.45, .22, -.55), (1.15, .26, -.76), .035, n=10); b.tube((1.45, -.22, -.55), (1.15, -.26, -.76), .035, n=10)
    b.tube((-.3, 0, .95), (-.42, 0, 1.18), .006); b.done()
    b = Batch(name + "_intake", dark, C); b.ball((1.955, .17, -.13), .07, 12, 8, (.4, 1.2, .8)); b.ball((1.955, -.17, -.13), .07, 12, 8, (.4, 1.2, .8)); b.box((1.86, 0, -.40), (.1, .22, .09)); b.done()
    # --- tail
    fr = paint(name + "_fR", GEN + "yel_fin_R.png", coat=.3, tintc=tintc); fl = paint(name + "_fL", GEN + "yel_fin_L.png", coat=.3, tintc=tintc)
    out = smooth_poly([(-3.82, .11), (-4.02, .42), (-4.22, .80), (-4.42, 1.05), (-4.70, 1.10), (-4.93, .90), (-5.03, .55), (-5.02, .18), (-4.86, -.10), (-4.60, -.09), (-4.2, .06)], 72)
    fn = plate(out, .035, [fr, fl], name + "_fin", C, uvf=lambda v: ((v[0] + 5.2) / 1.4, (v[2] + .1) / 1.4))
    lay = fn.data.uv_layers[0].data
    for p in fn.data.polygons:
        if p.center.y > 0:
            p.material_index = 1
            for li in p.loop_indices: lay[li].uv[0] = 1 - lay[li].uv[0]
    for s in (1, -1):
        so = smooth_poly([(-3.72, s * .05), (-3.80, s * .55), (-3.98, s * 1.10), (-4.24, s * 1.50), (-4.52, s * 1.52), (-4.72, s * 1.20), (-4.80, s * .65), (-4.74, s * .22), (-4.45, s * .06)], 60)
        plate(so, .03, yel, name + f"_stab{s}", C, 'xy', .085)
    b = Batch(name + "_wires", met, C)
    for s in (1, -1): b.tube((-4.35, 0, .85), (-4.30, s * .95, .10), .005, n=5); b.tube((-4.2, 0, -.15), (-4.30, s * .95, .07), .005, n=5); b.tube((-4.28, s * .03, .1), (-4.28, s * 1.42, .115), .004, n=4)
    b.done()
    # --- propeller: thin blade geometry (nearly hidden by smear) and blurred disc
    pr = empty(name + "_prop", C); pr.location = (2.06, 0, -.155); pr.rotation_mode = 'XYZ'
    b = Batch(name + "_spin", met, C); b.ball((0, 0, 0), .085, 16, 10, (1.5, 1, 1)); h = b.done(); h.parent = pr
    d = prop_disc(name + "_disc", (0, 0, 0), 0, .98, C); d.parent = pr
    wood = M(name + "_wood", (.23, .09, .035), .35, Coat_Weight=.5).m; vv = []; ff = []
    for s in (1, -1):
        n0 = len(vv); R_ = np.linspace(.05, .97, 12)
        for rr in R_:
            c = .075 * math.sin(math.pi * min(1, (rr / .97) * .85 + .15)) + .02; tw = math.radians(62 - 45 * rr)
            for (a, t) in ((-1, 0), (0, .25), (1, 0), (0, -.12)): vv.append((c * (t * math.cos(tw) + a * math.sin(tw)) * 1., s * c * (a * math.cos(tw) - t * math.sin(tw)), s * rr))
        ff += [(n0 + j * 4 + i, n0 + j * 4 + (i + 1) % 4, n0 + (j + 1) * 4 + (i + 1) % 4, n0 + (j + 1) * 4 + i) for j in range(11) for i in range(4)]
    bl = mesh(name + "_blades", vv, ff, wood, C); bl.parent = pr
    parent_all(C, root); return C, root

if __name__ == "__main__":
    import sys, time
    reset(); C, r = build(); s = setup_render(900, 700, 24); sky(0, 1., 45, 215)
    bpy.data.objects["YELLOW_blades"].hide_render = True
    out = sys.argv[-1]
    for i, (p, t, f) in enumerate([((6, -7.5, 2.4), (-.8, 0, 0), 42), ((-7.5, -6, 2.6), (-1., 0, 0), 44), ((1.5, -8, -3.0), (-1, 0, .1), 50), ((3.2, -2.6, 1.), (.4, 0, .1), 50)]):
        c = look_cam(p, t, f); t0 = time.time(); still(f"{out}/y{i}.png"); print(time.time() - t0)
