"""Chase two-seater, twin jet, naval fighters. All fictional identities."""
from kit import *
from yellow import plate, smooth_poly, paint
XA, XB, ZA, ZB = -5.6, 3.1, -.9, 1.1

def two_sided(o, uv0):
    lay = o.data.uv_layers[0].data
    for p in o.data.polygons:
        if p.center.y < 0: p.material_index = 1
        else:
            for li in p.loop_indices: lay[li].uv[0] = 1 - lay[li].uv[0]
def fixn(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

def metal_paint(name, tex, h, metal=.75, rough=.36):
    m = paint(name, tex, h, .35, coat=0, rough=rough); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal; return m

def radial(C, name, x, r, mats, n=9):
    b = Batch(name + "_cyl", mats[0], C)
    for i in range(n):
        t = 2 * math.pi * i / n; b.tube((x, r * .28 * math.sin(t), r * .28 * math.cos(t)), (x, r * .84 * math.sin(t), r * .84 * math.cos(t)), r * .15, n=10)
        for k in range(5): q = r * (.45 + k * .09); b.tube((x, q * math.sin(t), q * math.cos(t)), (x, (q + .015) * math.sin(t), (q + .015) * math.cos(t)), r * .19, n=10)
    b.ball((x + .1, 0, 0), r * .33, 20, 10, (1, 1, 1)); b.done()
    b = Batch(name + "_eng_back", mats[1], C); b.tube((x - .28, 0, 0), (x - .27, 0, 0), r * .97, n=28); b.done()

def blades(name, C, pr, r, n, mat, w=.10):
    vv = []; ff = []
    for k in range(n):
        R = Matrix.Rotation(2 * math.pi * k / n, 3, 'X'); n0 = len(vv)
        for rr in np.linspace(.08, r, 10):
            c = w * math.sin(math.pi * min(1, rr / r * .8 + .18)) + .02; tw = math.radians(62 - 40 * rr / r)
            for a, t in ((-1, 0), (0, .2), (1, 0), (0, -.1)): vv.append(R @ Vector((c * (t * math.cos(tw) + a * math.sin(tw)), c * (a * math.cos(tw) - t * math.sin(tw)), rr)))
        ff += [(n0 + j * 4 + i, n0 + j * 4 + (i + 1) % 4, n0 + (j + 1) * 4 + (i + 1) % 4, n0 + (j + 1) * 4 + i) for j in range(9) for i in range(4)]
    o = mesh(name + "_blades", vv, ff, mat, C); o.parent = pr; return o

def chase(name="CHASE", interior=True):
    C = coll(name); root = empty(name + "_root", C)
    sR = metal_paint(name + "sR", GEN + "chase_side_R.png", GEN + "chase_side_R_h.png"); sL = metal_paint(name + "sL", GEN + "chase_side_L.png", GEN + "chase_side_L_h.png")
    wm = metal_paint(name + "w", GEN + "chase_wing.png", GEN + "chase_wing_h.png")
    sil = M(name + "_sil", (.55, .57, .60), .32, .8); g = sil.noise(40, 4, sil.coord()); sil.rough(sil.math('ADD', sil.math('MULTIPLY', g, .25), .2)); sil = sil.m
    green = M(name + "_green", (.085, .115, .045), .6); g = green.noise(7, 6, green.coord()); green.base(green.mix(g, (.045, .065, .025, 1), (.13, .165, .07, 1))); green = green.m
    dark = M(name + "_dk", (.02, .02, .022), .55).m; blk = M(name + "_black", (.03, .032, .036), .4).m; web = M(name + "_web", (.38, .29, .16), .85).m; crate = M(name + "_crate", (.10, .125, .05), .6).m
    red = M(name + "_red", (.5, .03, .02), .5).m; saf = M(name + "_saf", (.78, .13, .015), .4, .2).m; gl = glass(name + "_glass"); lea = M(name + "_lea", (.055, .02, .012), .5).m
    keys = [(2.98, .47, -.47, .47, 2), (2.9, .56, -.57, .57, 2), (2.72, .63, -.64, .64, 2), (2.1, .665, -.67, .67, 2), (2.04, .665, -.67, .67, 2), (1.98, .575, -.64, .56, 2.2), (1.3, .57, -.70, .55, 2.6), (.7, .565, -.72, .52, 3.4), (-.6, .56, -.72, .50, 3.6), (-1.9, .54, -.68, .50, 3.6), (-2.5, .48, -.60, .52, 3.0), (-3.3, .37, -.44, .46, 2.5), (-4.6, .19, -.20, .33, 2.2), (-5.45, .05, -.02, .24, 2)]
    X0, X1 = -2.35, .72
    xs = np.unique(np.concatenate([[2.98, 2.95, 2.9, 2.82, 2.72, 2.1, 2.04, 1.98], np.linspace(1.98, -5.45, 80), [X0, X1]]))[::-1]; n = 64
    SEC = interp_sections(keys, xs); V = loft(SEC, n); cut = 50
    op = lambda j, i: X0 < (xs[j] + xs[j + 1]) / 2 < X1 and min(i + .5, n - i - .5) / n * 360 < cut
    F = ring_faces(len(xs), n, op); F.append(tuple(range((len(xs) - 1) * n, len(xs) * n)))
    o = mesh(name + "_fus", V, F, [sL, sR], C, uvs=[((v[0] - XA) / (XB - XA), (v[2] - ZA) / (ZB - ZA)) for v in V], sharp=35); two_sided(o, 0); fixn(o)
    sill = lambda x, s: (x, s * np.interp(x, xs[::-1], [q[1] for q in SEC][::-1]) * .90, np.interp(x, xs[::-1], [q[3] for q in SEC][::-1]) - .085)
    if interior:
        xi = [x for x in xs if X0 - .1 < x < X1 + .1]; inn = [(a, b * .955, c + .03, d - .01, e) for a, b, c, d, e in interp_sections(keys, xi)]
        Vi = loft(inn, n); mesh(name + "_inner", Vi, [f[::-1] for f in ring_faces(len(xi), n, lambda j, i: min(i + .5, n - i - .5) / n * 360 < cut + 1)], green, C)
        b = Batch(name + "_formers", green, C)
        for x in np.arange(-2.2, .7, .32):      # frames follow the skin
            q = interp_sections(keys, [x])[0]; R1 = loft([(x, q[1] * .945, q[2] + .035, q[3] - .015, q[4])], n)
            idx = [i for i in range(n) if min(i + .5, n - i - .5) / n * 360 > cut + 3]
            for i, j in zip(idx, idx[1:]): b.tube(R1[i], R1[j], .014, n=5)
        for z in (.18, -.12, -.40):
            for s in (1, -1): b.tube((-2.2, s * .475, z), (.7, s * .515, z), .010, n=6)
        b.box((-.8, 0, -.60), (3.0, .9, .03)); b.box((-2.32, 0, -.05), (.03, .92, 1.0)); b.done()
        b = Batch(name + "_bulk", blk, C)      # frame between cockpits
        for s in (1, -1): b.box((-.70, s * .44, -.02), (.05, .10, .92), Matrix.Rotation(-.18, 3, 'Y')); b.tube((-1.9, s * .47, -.5), (-1.0, s * .47, .25), .012)
        b.box((-.78, 0, -.05), (.03, .9, .55)); b.box((.60, 0, .30), (.10, .92, .34)); b.done()
        b = Batch(name + "_rivs", sil, C)
        for x in np.arange(-2.3, .7, .075):
            for s in (1, -1): p = sill(x, s); b.ball((p[0], p[1] + s * .012, p[2] + .028), .0065, 6, 4)
        for z in np.arange(-.4, .42, .06): b.ball((-.70 - z * .18 + .0, -.385, z), .007, 6, 4); b.ball((-.675 - z * .18, -.45, z), .007, 6, 4)
        b.done()
        b = Batch(name + "_sill", sil, C, sharp=30)
        for s in (1, -1):
            pts = [sill(x, s) for x in np.linspace(X1, X0, 24)]
            for p, q in zip(pts, pts[1:]): b.box(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2 + .005), (abs(p[0] - q[0]) + .004, .085, .036))
        b.done()
        # crates, webbing, wires, seat pack
        b = Batch(name + "_crates", crate, C, False); b.box((-1.02, -.20, -.08), (.34, .30, .36), Matrix.Rotation(.05, 3, 'Z')); b.done()
        b = Batch(name + "_packs", web, C)
        b.box((-1.02, -.352, -.08), (.045, .012, .37)); b.box((-1.12, -.356, -.08), (.03, .012, .37)); b.box((-.92, -.348, -.08), (.03, .012, .37)); b.box((-1.02, -.2, .103), (.045, .31, .012)); b.box((-1.12, -.2, .103), (.03, .31, .012))
        b.box((-1.92, -.18, -.12), (.36, .30, .17)); b.box((-2.12, -.22, -.0), (.2, .36, .2)); b.box((-1.55, .02, -.30), (.42, .42, .16)); b.done()
        b = Batch(name + "_wire", red, C, True); b.path([(x, .49, -.02 + .03 * math.sin(x * 5)) for x in np.linspace(-2.2, -.8, 16)], .006, 5); b.done()
        b = Batch(name + "_gauge", dark, C)
        for i in range(3): b.tube((.54, -.25 + i * .25, .32), (.52, -.25 + i * .25, .32), .07, n=18)
        b.box((-.42, 0, .30), (.10, .34, .62), Matrix.Rotation(-.1, 3, 'Y')); b.box((-.2, 0, -.18), (.42, .4, .1)); b.done()
        b = Batch(name + "_headrest", lea, C); b.box((-.44, 0, .68), (.09, .22, .2)); b.done()
    # canopy frame over the front cockpit
    b = Batch(name + "_canopy", sil, C); hoop = lambda x, w, h, z0: [(x, w * math.cos(t) * (1 if True else 0), z0 + h * math.sin(t) ** .7) for t in np.linspace(0.0001, math.pi - .0001, 15)]
    H1 = hoop(-.60, .49, .50, .46); H2 = hoop(.02, .49, .52, .46); H3 = hoop(.50, .46, .48, .47); WS = hoop(.98, .30, .06, .52)
    for h, r in ((H1, .022), (H2, .016), (H3, .02), (WS, .012)): b.path(h, r)
    for i in (2, 5, 9, 12): b.tube(H1[i], H2[i], .014); b.tube(H2[i], H3[i], .014); b.tube(H3[i], WS[i], .012)
    b.done()
    gv = []; gf = []
    for A, B in ((H2, H3), (H3, WS)):
        for i in range(14): n0 = len(gv); gv += [A[i], A[i + 1], B[i + 1], B[i]]; gf.append((n0, n0 + 1, n0 + 2, n0 + 3))
    mesh(name + "_cglass", gv, gf, gl, C)
    # wings
    st = [(.35, 1.40, 2.45, -.55, 1), (1.6, 1.40, 2.45, -.55, 1)] + [(y, 1.40 - (y - 1.6) * .20, 2.45 - (y - 1.6) * .235, -.55 + (y - 1.6) * .095, 1 - .04 * (y - 1.6)) for y in np.linspace(1.9, 6.1, 14)]
    ly = st[-1]
    for t in np.linspace(.15, 1, 8): k = math.sqrt(max(0, 1 - t * t)) * .94 + .06; st.append((6.1 + .45 * t, ly[1] - ly[2] * .4 * (1 - k), ly[2] * k, ly[3] + .04 * t, .8 * max(k, .3)))
    foil = naca(.14, .025, .35, 18); wing(name + "_wR", st, wm, C, -1, foil); wing(name + "_wL", st, wm, C, 1, foil)
    for s in (1, -1): plate(smooth_poly([(-4.35, s * .08), (-4.55, s * .9), (-4.8, s * 1.75), (-5.15, s * 1.95), (-5.42, s * 1.7), (-5.5, s * .9), (-5.45, s * .15)], 50), .05, sil, name + f"_st{s}", C, 'xy', .16)
    plate(smooth_poly([(-4.05, .36), (-4.6, .85), (-4.95, 1.45), (-5.25, 1.56), (-5.55, 1.40), (-5.72, .85), (-5.68, .35), (-5.45, .08), (-4.9, .2)], 60), .05, sil, name + "_fin", C)
    plate(smooth_poly([(-5.30, .30), (-5.24, .85), (-5.32, 1.49), (-5.55, 1.38), (-5.735, .85), (-5.70, .35), (-5.5, .10)], 40), .054, saf, name + "_rud", C)
    mt = M(name + "_eng", (.22, .22, .23), .4, .8).m; radial(C, name, 2.72, .62, (mt, dark))
    b = Batch(name + "_misc", sil, C); b.tube((1.9, -.50, -.45), (1.2, -.62, -.52), .07, n=12); b.tube((1.0, 0, .55), (1.0, 0, 1.0), .012); b.done()
    pr = empty(name + "_prop", C); pr.location = (3.12, 0, 0); pr.rotation_mode = 'XYZ'
    b = Batch(name + "_spin", sil, C); b.ball((0, 0, 0), .14, 16, 10, (1.6, 1, 1)); h = b.done(); h.parent = pr
    d = prop_disc(name + "_disc", (0, 0, 0), 0, 1.38, C, 3, (.75, .55, .1), (.04, .04, .045), .36); d.parent = pr; blades(name, C, pr, 1.36, 3, blk)
    parent_all(C, root); return C, root

def jet(name="JET"):
    C = coll(name); root = empty(name + "_root", C); wm = metal_paint(name + "w", GEN + "jet_wing.png", GEN + "jet_wing_h.png", .35, .4)
    k = M(name + "_body", (.42, .46, .50), .4, .35); n0 = k.noise(3, 5, k.coord()); k.base(k.mix(n0, (.36, .40, .45, 1), (.52, .56, .60, 1))); body = k.m
    dark = M(name + "_dk", (.008, .008, .01), .6).m; gl = glass(name + "_glass", (.5, .6, .65), .5); saf = M(name + "_saf", (.78, .13, .015), .4).m
    keys = [(6.6, .04, -.10, .02, 2), (6.4, .22, -.33, .16, 2), (5.6, .46, -.58, .40, 2), (4.2, .62, -.72, .60, 2.1), (2.0, .68, -.74, .70, 2.1), (-1, .66, -.70, .70, 2), (-4, .42, -.36, .60, 2), (-6.4, .10, .18, .48, 2)]
    xs = np.linspace(6.6, -6.4, 60)[::-1]; V = loft(interp_sections(keys, xs), 40); F = ring_faces(60, 40) + [tuple(range(40))[::-1]]; fixn(mesh(name + "_fus", V, F, body, C))
    foil = naca(.11, .01, .4, 16); st = [(.4, 1.9, 3.5, -.12, 1), (2.2, 1.55, 2.95, -.02, 1), (5.0, .85, 1.9, .28, .9)] + [(5.0 + .65 * t, .85 - .7 * t * t, 1.9 - 1.15 * t * t, .28 + .06 * t, .8) for t in (.3, .6, .85, 1)]
    for s in (1, -1):
        wing(name + f"_w{s}", st, wm, C, s, foil)
        kn = [(2.75, .40, -.42, .42, 2), (2.68, .47, -.49, .49, 2), (2.2, .56, -.58, .58, 2), (.6, .60, -.62, .62, 2), (-1.4, .46, -.48, .48, 2), (-2.7, .27, -.28, .28, 2)]
        xn = np.linspace(2.75, -2.7, 30)[::-1]; vn = [(x, y + s * 2.25, z + .02) for x, y, z in loft(interp_sections(kn, xn), 32)]; fixn(mesh(name + f"_n{s}", vn, ring_faces(30, 32), body, C))
        b = Batch(name + f"_in{s}", dark, C); b.tube((2.5, s * 2.25, .02), (2.45, s * 2.25, .02), .47, n=28); b.tube((-2.62, s * 2.25, .02), (-2.6, s * 2.25, .02), .27, n=20); b.done()
        b = Batch(name + f"_bul{s}", body, C); b.ball((2.55, s * 2.25, .02), .17, 16, 10, (1.6, 1, 1)); b.done()
        plate(smooth_poly([(-5.2, s * .05), (-5.5, s * 1.3), (-5.85, s * 2.0), (-6.25, s * 2.0), (-6.45, s * 1.2), (-6.5, s * .1)], 40), .05, body, name + f"_st{s}", C, 'xy', 1.42)
    plate(smooth_poly([(-3.9, .55), (-4.9, 1.3), (-5.4, 2.2), (-5.9, 2.45), (-6.5, 2.25), (-6.75, 1.2), (-6.5, .4), (-5.2, .4)], 50), .07, body, name + "_fin", C)
    b = Batch(name + "_canopy", gl, C); b.ball((3.4, 0, .62), .42, 24, 12, (2.3, .85, .95)); b.done()
    b = Batch(name + "_pilot", dark, C); b.ball((3.3, 0, .78), .13); b.box((3.2, 0, .5), (.3, .4, .4)); b.done()
    b = Batch(name + "_stripe", saf, C); b.tube((5.62, 0, -.09), (5.75, 0, -.09), .475, .455, n=40, cap=False); b.done()
    parent_all(C, root); return C, root

def fighter(name="NAVY1"):
    C = coll(name); root = empty(name + "_root", C); wm = metal_paint(name + "w", GEN + "navy_wing.png", GEN + "navy_wing_h.png", .15, .45)
    k = M(name + "_body", (.07, .10, .14), .42, .1); sp = k.node("SeparateXYZ", {0: k.coord()}); f = k.math('MULTIPLY', k.math('ADD', k.math('ADD', sp.outputs[2], k.math('MULTIPLY', k.noise(3, 4, k.coord()), .25)), .25), 6., clamp=True)
    k.base(k.mix(f, (.42, .47, .50, 1), (.055, .085, .12, 1))); body = k.m
    dark = M(name + "_dk", (.015, .015, .018), .5).m; gl = glass(name + "_glass", (.55, .65, .7), .5); wht = M(name + "_wh", (.6, .6, .58), .5).m; blk = M(name + "_bl", (.02, .02, .022), .4).m; red = M(name + "_saf", (.78, .13, .015), .4).m
    keys = [(3.05, .48, -.48, .48, 2), (2.95, .58, -.58, .58, 2), (2.6, .665, -.67, .67, 2), (1.7, .69, -.70, .70, 2), (1.0, .62, -.72, .72, 2.1), (.0, .56, -.70, .74, 2.1), (-1.6, .46, -.55, .74, 2.1), (-4, .24, -.20, .52, 2), (-6.4, .05, .12, .36, 2)]
    xs = np.linspace(3.05, -6.4, 56)[::-1]; V = loft(interp_sections(keys, xs), 40); fixn(mesh(name + "_fus", V, ring_faces(56, 40), body, C))
    foil = naca(.14, .02, .35, 16); st = []
    for t in np.linspace(0, 1, 20): c = 2.75 * math.sqrt(max(0, 1 - (t * .985) ** 2.6)) + .12; st.append((.35 + 5.45 * t, 1.55 - (2.87 - c) * .32, c, -.42 + .42 * t + (-.16 * math.sin(min(1, t * 4) * math.pi)), 1 - .35 * t))
    for s in (1, -1):
        wing(name + f"_w{s}", st, wm, C, s, foil); plate(smooth_poly([(-4.9, s * .08), (-5.15, s * 1.2), (-5.5, s * 1.95), (-5.9, s * 1.9), (-6.15, s * 1.0), (-6.1, s * .1)], 40), .05, body, name + f"_st{s}", C, 'xy', .42)
        b = Batch(name + f"_guns{s}", dark, C); [b.tube((1.4, s * y, -.24), (1.95, s * y, -.24), .035) for y in (2.1, 2.35)]; b.done()
    plate(smooth_poly([(-4.6, .5), (-5.2, 1.2), (-5.6, 1.85), (-5.95, 1.95), (-6.35, 1.5), (-6.5, .7), (-6.3, .15), (-5.4, .35)], 50), .06, body, name + "_fin", C)
    b = Batch(name + "_can", gl, C); b.ball((.35, 0, .78), .40, 24, 12, (2.0, .8, .9)); b.done()
    b = Batch(name + "_pil", dark, C); b.ball((.3, 0, .93), .13); b.box((.2, 0, .7), (.3, .4, .3)); b.done()
    b = Batch(name + "_band", wht, C); b.tube((-3.05, 0, .13), (-2.65, 0, .11), .435, .47, n=40, cap=False); b.done()
    mt = M(name + "_eng", (.15, .15, .16), .4, .8).m; radial(C, name, 2.75, .6, (mt, dark))
    pr = empty(name + "_prop", C); pr.location = (3.25, 0, 0); pr.rotation_mode = 'XYZ'
    b = Batch(name + "_spin", red, C); b.ball((0, 0, 0), .26, 18, 12, (1.7, 1, 1)); h = b.done(); h.parent = pr
    d = prop_disc(name + "_disc", (0, 0, 0), 0, 1.9, C, 5, (.75, .6, .1), (.03, .03, .035), .34); d.parent = pr; blades(name, C, pr, 1.88, 5, blk, .13)
    parent_all(C, root); return C, root

if __name__ == "__main__":
    import sys, time
    reset(); s = setup_render(900, 700, 16); sky(0, 1., 45, 215); out = sys.argv[-1]
    chase(); c = look_cam((7, -9, 2.6), (-1, 0, 0), 50); still(out + "/o0.png")
    c = look_cam((-1.6, -1.75, 1.05), (-1.1, 0, .45), 70); still(out + "/o1.png")
    bpy.data.objects["CHASE_root"].location.z = 500
    jet(); look_cam((13, -7, -2.6), (0, 0, 0), 50); still(out + "/o2.png"); bpy.data.objects["JET_root"].location.z = 500
    fighter(); look_cam((9, -8, 3), (-1, 0, 0), 50); still(out + "/o3.png")
