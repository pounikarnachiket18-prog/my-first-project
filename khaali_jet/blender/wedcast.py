"""Wedding party: bride, groom, pandit ji and two dressed-up guests, built with the winter cast tools and baked in their poses.
usage: wedcast.py <mh_assets_dir> 9 [preview_dir]   -> assets/gen/crowd2.blend"""
import sys
_a = sys.argv[:]; sys.argv = [_a[0], _a[1], "9"]
from cast import *
import cast, detail
sys.argv = [_a[0], "9"]; import bake; from bake import P, stand, arms, look, spine; from actors import fwd, Rig
def m_brocade(n, c, gold=.5, sc=16., band=(), rough=.55):
    """Woven silk with gold butis in a staggered grid and solid zari borders at the given heights."""
    k = M(n, c, rough, Sheen_Weight=.35); R = rest(k); s = k.node("SeparateXYZ", {0: R}).outputs; a = k.math('MULTIPLY', k.math('ARCTAN2', s[1], s[0]), .30); u = k.math('MULTIPLY', a, sc); v = k.math('MULTIPLY', s[2], sc); row = k.math('FLOOR', v); u = k.math('ADD', u, k.math('MULTIPLY', k.math('FLOORED_MODULO', row, 2.), .5))
    x = k.math('SUBTRACT', k.math('FRACT', u), .5); y = k.math('SUBTRACT', k.math('FRACT', v), .5); r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', x, x), k.math('MULTIPLY', y, y))); th = k.math('ARCTAN2', y, x); pet = k.math('ADD', .17, k.math('MULTIPLY', k.math('COSINE', k.math('MULTIPLY', th, 6.)), .075)); g = k.math('LESS_THAN', r, pet)
    for z0, z1 in band:
        ins = k.math('MULTIPLY', k.math('GREATER_THAN', s[2], z0), k.math('LESS_THAN', s[2], z1)); zz = k.math('GREATER_THAN', k.math('FRACT', k.math('ADD', k.math('MULTIPLY', s[2], 60.), k.math('MULTIPLY', k.math('PINGPONG', k.math('ADD', k.math('MULTIPLY', a, 26.), 40.), .5), 2.))), .35); g = k.math('MAXIMUM', g, k.math('MULTIPLY', ins, zz))
    f = k.noise(240, 3, R); g = k.math('MULTIPLY', g, mapr(k, k.noise(330, 2, R), .3, .55, .45, 1.)); k.base(k.mix(g, k.mix(k.math('MULTIPLY', f, .4), (*c, 1), (*[q * .45 for q in c], 1)), (.86, .55, .16, 1))); k.link(k.math('MULTIPLY', g, .85), k.b.inputs["Metallic"]); k.rough(k.math('SUBTRACT', rough, k.math('MULTIPLY', g, .22))); k.bump(k.math('ADD', g, k.math('MULTIPLY', f, .5)), .5, .003); return k.m
GOLD = lambda: M("w_gold", (.95, .62, .18), .22, 1.).m
def info(name):
    b = bpy.data.objects[name + "_body"]; rig = bpy.data.objects[name + "_rig"]; R = {q.name: q.matrix_local.copy() for q in rig.data.bones}; ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; gi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(g.group == gi and g.weight > .8 for g in v.groups)]; zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .12]; return dict(b=b, rig=rig, R=R, C=bpy.data.collections[name], zt=zt, zc=min(v.z for v in hv), y0=min(v.y for v in up), y1=max(v.y for v in up), xm=max(abs(v.x) for v in up))
def put(I, name, V, F, mats, w):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); o = add(name, me, mats, I["C"], I["b"], I["rig"])
    if isinstance(w, str): o.vertex_groups[w].add(range(len(V)), 1., 'REPLACE')
    else:
        for i, v in enumerate(V): [o.vertex_groups[g].add([i], x, 'REPLACE') for g, x in w(Vector(v)).items() if x > 0]
    return o
def skirt(I, name, top, bot, r0, r1, mat, folds=22, amp=.02, y=None, n=176, rows=26, pw=1.2, slit=False):
    yc = I["R"]["pelvis"].translation.y - .015 if y is None else y; V = []; F = []
    for j in range(rows + 1):
        u = j / rows; rx = r0[0] + (r1[0] - r0[0]) * u ** pw; ry = r0[1] + (r1[1] - r0[1]) * u ** pw
        for i in range(n): a = 2 * math.pi * i / n; f = 1 + (amp * u ** .7 * (math.sin(folds * a + 1.5 * math.sin(3 * a)) + .5 * math.sin(folds * 1.7 * a + 2))) / rx; V.append((rx * f * math.cos(a), yc + ry * f * math.sin(a), top + (bot - top) * u + .008 * u * math.sin(5 * a)))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)]
    return put(I, name, V, F, [mat], "pelvis")
def turban(I, name, c, c2):
    """Safa: overlapping diagonal wraps, a fan crest, a tail down the back and a jewelled brooch."""
    k = M(name + "_m", c, .75, Sheen_Weight=.5); P_ = rest(k); f = k.noise(60, 4, P_); s = k.node("SeparateXYZ", {0: P_}).outputs; ln = k.math('LESS_THAN', k.math('FRACT', k.math('MULTIPLY', k.math('ADD', s[2], k.math('MULTIPLY', s[0], .6)), 26.)), .13); k.base(k.mix(ln, k.mix(k.math('MULTIPLY', f, .5), (*c, 1), (*[v * .5 for v in c], 1)), (*c2, 1))); k.bump(f, .5, .006)
    B = Batch(name + "_t", k.m, I["C"]); yc = (I["y0"] + I["y1"]) / 2; z0 = I["zt"] - (I["zt"] - I["zc"]) * .245; rx = I["xm"] + .012; ry = (I["y1"] - I["y0"]) / 2 + .012
    for i in range(9):
        t = i / 8; tl = .20 * (1 if i % 2 else -1); B.path([Vector(((rx - .055 * t ** 2.2) * math.cos(a), yc + (ry - .06 * t ** 2.2) * math.sin(a), z0 + .010 * i + .055 * t * t + tl * (.55 - .4 * t) * rx * math.cos(a) + .030 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 41)], .026 - .004 * t, 8)
    B.ball((0, yc, z0 + .105), .092, 20, 12, (1, 1.12, .72)); 
    for i in range(9): a = -.7 + i * .175; p = Vector((.03 + .02 * i * 0, yc, z0 + .135)); q = p + Vector((math.sin(a) * .11, .02 * (i % 2), math.cos(a) * .11)); B.path([p, p.lerp(q, .5), q], .014, 6)
    B.path([Vector((.03, yc + ry, z0 + .05)), Vector((.05, yc + ry + .05, z0 - .08)), Vector((.06, yc + ry + .045, z0 - .28)), Vector((.06, yc + ry + .06, z0 - .50))], .032, 8)
    o = B.done(); conv(I, o, "head"); G = Batch(name + "_br", GOLD(), I["C"]); c_ = Vector((0, yc - ry - .035, z0 + .075)); G.ball(c_, .021, 12, 8, (1, .5, 1.3)); [G.ball(c_ + Vector((.03 * math.cos(a), 0, .034 * math.sin(a))), .007, 6, 5) for a in np.linspace(0, 6.28, 11)[:-1]]; G.path([c_, c_ + Vector((.006, -.004, .07)), c_ + Vector((.022, .004, .125))], .005, 5); conv(I, G.done(), "head")
def conv(I, o, g):
    """Turns a loose batch mesh into a rigged part following one bone (or a weight function)."""
    me = o.data; m = list(me.materials); n = len(me.vertices); q = add(o.name + "_r", me, m, I["C"], I["b"], I["rig"]); q.vertex_groups[g].add(range(n), 1., 'REPLACE'); bpy.data.objects.remove(o); return q
def beads(I, name, mat, z, rx, ry, drop, r, g="spine_03", n=60, yo=0.):
    B = Batch(name, mat, I["C"]); nk = I["R"]["neck_01"].translation
    for i in range(n): a = 2 * math.pi * i / n; fr = max(0, -math.sin(a)); B.ball((rx * math.cos(a), nk.y - .012 + yo + ry * math.sin(a) - .05 * fr, nk.z + z - drop * fr ** 1.6), r, 6, 5)
    return conv(I, B.done(), g)
def bangles(I, name, mats, n=7):
    for s in "lr":
        a, b = I["R"][f"lowerarm_{s}"].translation, I["R"][f"hand_{s}"].translation; d = (b - a).normalized(); x = d.cross(Vector((0, 1, 0))).normalized(); y = d.cross(x)
        for i in range(n): B = Batch(f"{name}{s}{i}", mats[i % len(mats)], I["C"]); c = b - d * (.012 + .0105 * i); B.path([c + (x * math.cos(t) + y * math.sin(t)) * .047 for t in np.linspace(0, 6.283, 25)], .0042, 5); conv(I, B.done(), f"lowerarm_{s}")
def veil(I, name, mat):
    """Dupatta: from the hairline over the head, falling on both shoulders and down the back."""
    yc = (I["y0"] + I["y1"]) / 2; zt = I["zt"]; nk = I["R"]["neck_01"].translation; m = 46; r = 40; V = []; F = []; rx = I["xm"] + .022; ry = (I["y1"] - I["y0"]) / 2 + .03
    for j in range(r + 1):
        v = j / r
        for i in range(m + 1):
            u = i / m * 2 - 1; an = u * math.pi * (.60 - .10 * v)      # 0 = straight back
            if v < .30: t = v / .30; h = math.sin(t * math.pi / 2); w = .25 + .75 * h; x = rx * w * math.sin(an); y = yc + (-.55 * (1 - t) + .0) * ry + ry * w * math.cos(an) * (1 if math.cos(an) > 0 else .75); z = zt + .024 - (1 - math.cos(t * math.pi / 2)) * .125 - .02 * abs(u)
            else: t = (v - .30) / .70; sh = min(1, t * 3.2) ** 1.3; x = (rx + (.235 - rx) * sh + .06 * t) * math.sin(an); y = yc + (nk.y + .02 - yc) * sh + (ry + (.165 - ry) * sh + .10 * t) * math.cos(an) * (1 if math.cos(an) > 0 else .9); z = zt - .101 - .02 * abs(u) - .185 * min(1, t * 3.2) - max(0, t - .3125) * 1.05
            f = .011 * math.sin(u * 24 + 2 * math.sin(v * 5)) * min(1, v * 3); V.append((x + f * math.sin(an), y + f * math.cos(an), z))
    F = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(r) for i in range(m)]
    def w(v): t = min(1, max(0, (zt - .14 - v.z) / .14)); return {"head": 1 - t, "spine_03": t}
    return put(I, name, V, F, [mat], w)
def garland(I, name, C, pts, r=.034):
    ms = [M("gar_red", (.50, .012, .02), .7, Sheen_Weight=.3).m, M("gar_mar", (.95, .42, .01), .8).m, M("gar_wht", (.88, .86, .78), .7).m]; Bs = [Batch(name + str(i), m, C) for i, m in enumerate(ms)]; g = np.random.default_rng(2); P_ = [Vector(p) for p in pts]; L = 0; nx = 1e-4; st = (sum((b - a).length for a, b in zip(P_, P_[1:])) - 2e-3) / 63; ix = 0
    for a, b in zip(P_, P_[1:]):
        d = (b - a).length; 
        while nx < L + d and ix < 64: p = a.lerp(b, (nx - L) / d); k = ix % 8; ix += 1; B = Bs[0 if k < 5 else 2 if k == 6 else 1]; [detail.flower(B, p + Vector(g.normal(0, .009, 3)), r * g.uniform(.95, 1.25), g) for _ in range(4)]; nx += st
        L += d
    return [b.done() for b in Bs]
# ------------------------------------------------------------------ poses
def give(D, r, up=0): stand(D); D.update(spine(3)); look(D, up); arms(D, "l", 78, 10, 104, -9, 100, -6); arms(D, "r", 78, 10, 104, -9, 100, -6)
@P
def varmala(D, r): give(D, r, -2)
@P
def frozen(D, r): give(D, r, 38); D.update(spine(-10)); arms(D, "l", 62, 14, 92, -9, 88, -4); arms(D, "r", 62, 14, 92, -9, 88, -4)
@P
def flinch(D, r): stand(D, -3); D.update(spine(-9, 4)); look(D, 25); arms(D, "l", 70, 34, 142, -18, 150, 0); arms(D, "r", 52, 30, 120, -14, 126, 0)
@P
def namaste(D, r): stand(D); D.update(spine(2)); look(D, 0); arms(D, "l", 30, 16, 128, -44, 150, -26); arms(D, "r", 30, 16, 128, -44, 150, -26)
def couple(GR, BD, S_M, cream, mar):
    person(GR, 1, "young_caucasian_male2", (.66, .47, .35), .46, .5, .58, S_M, (.2, 2.4, (1, .92, .78)), ("coat", cream, None), None, "short01", "shoes03")
    person(BD, 0, "young_caucasian_female2", (.74, .55, .43), .40, .46, .47, "female_casualsuit01", (.3, .3, (1, .3, .3)), ("coat", mar, None), None, "braid01", "shoes02")
    I = info(GR); hz = I["R"]["thigh_l"].translation.z; gz = I["zt"]; br = m_brocade("grm_br", cream, sc=15., band=((hz + .28 - .75, hz + .28 - .69),)); bpy.data.objects[GR + "_top"].data.materials[0] = br; skirt(I, GR + "_sk", hz + .02, hz - .48, (.205, .155), (.265, .215), br, 7, .010); turban(I, GR + "_saf", (.50, .012, .05), (.90, .58, .18)); [beads(I, GR + f"_p{i}", M("w_pearl", (.92, .88, .80), .2).m, .012 - .01 * i, .098 + .012 * i, .098 + .010 * i, .11 + .07 * i, .0085, n=74 + 14 * i, yo=.012) for i in range(3)]
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); hits = [BVHTree.FromObject(bpy.data.objects[GR + q], dg) for q in ("_top", "_sk")]
    def drape(v):                                       # lay the stole on the chest and coat instead of in the air
        ys = [h[0].y for h in (b.ray_cast(Vector((v[0], -1.2, v[2])), Vector((0, 1, 0))) for b in hits) if h[0] is not None]; return (v[0], min(ys) - .020 + .004 * math.sin(v[0] * 90), v[2]) if ys else v
    st = m_brocade("grm_stole", (.42, .012, .03), sc=22.); nk = I["R"]["neck_01"].translation
    for s in (1, -1):
        V = []; 
        for j in range(25):
            u = j / 24
            for q in range(5): e = (q / 4 - .5) * .125; V.append((s * (.118 + e + .02 * u), (nk.y + .105 - .27 * min(1, u * 4)) - .055 * math.sin(min(1, u * 1.5) * math.pi) * (u > .2) + .006 * math.sin(e * 90), nk.z + .02 + .030 * math.sin(min(1, u * 4) * math.pi) - max(0, u - .22) * 1.05))
        V = [drape(v) if i >= 6 * 5 else v for i, v in enumerate(V)]
        put(I, GR + f"_st{s}", V, [(j * 5 + q, j * 5 + q + 1, j * 5 + q + 6, j * 5 + q + 5) for j in range(24) for q in range(4)], [st], lambda v, a=nk.z - .30, b_=hz + .02: (lambda t: {"spine_03": max(0, 1 - 2 * t), "spine_01": 1 - abs(2 * t - 1), "pelvis": max(0, 2 * t - 1)})(min(1, max(0, (a - v.z) / (a - b_)))))
    I = info(BD); hz = I["R"]["thigh_l"].translation.z; b1 = m_brocade("brd_top", mar, sc=24.); bpy.data.objects[BD + "_top"].data.materials[0] = b1; skirt(I, BD + "_leh", hz + .11, .012, (.185, .145), (.60, .56), m_brocade("brd_leh", mar, sc=12., band=((.03, .16), (.20, .23), (.46, .48))), 26, .026, pw=.85); veil(I, BD + "_veil", m_brocade("brd_veil", (.36, .012, .02), sc=17., rough=.6)); go = GOLD(); red = M("w_bang", (.55, .01, .02), .2, Coat_Weight=.6).m
    beads(I, BD + "_n1", go, .035, .072, .070, .03, .0085, n=64); beads(I, BD + "_n2", go, .010, .092, .088, .13, .0095, n=80); beads(I, BD + "_n3", M("w_emer", (.01, .22, .09), .1, Coat_Weight=1.).m, .020, .084, .080, .075, .008, n=40); bangles(I, BD + "_bg", [go, red, red])
    yc = (I["y0"] + I["y1"]) / 2; T_ = Batch(BD + "_tik", go, I["C"]); HH = I["zt"] - I["zc"]; T_.ball((0, I["y0"] - .010, I["zt"] - .30 * HH), .013, 10, 8, (1, .5, 1.2)); [T_.ball((0, I["y0"] - .006 + i * .010, I["zt"] - .30 * HH + .017 + i * .0135), .0042, 5, 4) for i in range(6)]; conv(I, T_.done(), "head")
if __name__ == "__main__":
    t0 = time.time(); S_M = "male_elegantsuit01"; cream = (.62, .50, .33); mar = (.23, .008, .018)
    for GR, BD, face in (("GRM", "BRD", "shock"), ("GRS", "BRS", "smile")):
        cast.FACE[0] = face; couple(GR, BD, S_M, cream, mar)
    cast.FACE[0] = "shock"
    person("PND", 1, "old_caucasian_male", BR, .82, .66, .44, S_M, (.1, 2.0, (1, .97, .9)), ("coat", (.62, .58, .50), None), None, "short04", "shoes03", (.42, .41, .40))
    person("GM1", 1, "middleage_caucasian_male", BR, .60, .6, .52, S_M, (.5, .6, (.8, .8, 1)), ("coat", (.030, .045, .095), None), None, "short03", "shoes03")
    person("GF1", 0, "middleage_caucasian_female", FA, .55, .55, .44, "female_casualsuit01", (.3, .3, (.4, .8, .8)), ("shawl", (.42, .10, .20), (.80, .50, .14)), None, "ponytail01", "shoes02")
    red = go = GOLD()
    bpy.data.objects["PND_top"].data.materials[0] = m_brocade("pnd_top", (.66, .60, .48), sc=.01, rough=.9); I = info("PND"); hz = I["R"]["thigh_l"].translation.z; wh = m_brocade("pnd_dh", (.66, .60, .48), sc=.01, band=((.05, .09),), rough=.9); skirt(I, "PND_dh", hz + .02, .06, (.205, .160), (.235, .205), wh, 13, .022); beads(I, "PND_rud", M("w_rud", (.16, .045, .02), .6).m, .01, .105, .100, .22, .011, n=62, yo=.01); ang = m_wool("pnd_ang", (.80, .20, .015), (.60, .06, .01)); nk = I["R"]["neck_01"].translation; V = []
    for j in range(37):
        u = j / 36
        for q in range(6): e = (q / 5 - .5) * .20; t = u * 1.0; V.append((.13 + e * .8 + .015 * math.sin(e * 60) if u < .5 else .13 + e * .8, nk.y + .13 - .30 * min(1, max(0, (u - .40) * 6)) + .01 * math.sin(e * 70), nk.z + .03 - abs(u - .48) * 1.45 + .02 * math.sin(e * 50)))
    put(I, "PND_ang", V, [(j * 6 + q, j * 6 + q + 1, j * 6 + q + 7, j * 6 + q + 6) for j in range(36) for q in range(5)], [ang], "spine_03"); T_ = Batch("PND_til", M("w_til", (.75, .10, .01), .8).m, I["C"]); HH = I["zt"] - I["zc"]; T_.ball((0, I["y0"] - .001, I["zt"] - .36 * HH), .008, 8, 6, (.7, .5, 2.4)); conv(I, T_.done(), "head")
    bpy.data.objects["GM1_top"].data.materials[0] = m_brocade("gm1_top", (.030, .045, .095), sc=19.); I = info("GM1"); hz = I["R"]["thigh_l"].translation.z; skirt(I, "GM1_sk", hz + .02, hz - .30, (.21, .165), (.24, .20), bpy.data.objects["GM1_top"].data.materials[0], 6, .008); turban(I, "GM1_saf", (.80, .10, .28), (.95, .70, .20))
    I = info("GF1"); hz = I["R"]["thigh_l"].translation.z; skirt(I, "GF1_leh", hz + .05, .015, (.20, .16), (.47, .43), m_brocade("gf1_leh", (.012, .16, .17), sc=13., band=((.03, .13),)), 24, .022, pw=.9); beads(I, "GF1_n", go, .02, .085, .080, .09, .008, n=60, yo=0)
    print("dressed", round(time.time() - t0, 1), flush=True); bpy.context.view_layer.update(); C = coll("TMPB"); out = []
    USE = dict(GRM="frozen", BRD="frozen flinch", GRS="varmala", BRS="varmala", PND="namaste shock point", GM1="clap film shock duck", GF1="clap mouth shock")
    def held(nm, p, r, D):
        if p not in ("varmala", "frozen", "varm", "give"): return []
        Pm, _ = r.solve(D); h = {s: Pm[f"hand_{s}"].translation + D[f"hand_{s}"].normalized() * .085 for s in "lr"}; a, b = h["l"], h["r"]; pts = [a.lerp(b, t) + Vector((0, -.16 * math.sin(math.pi * t), -.62 * (1 - (2 * t - 1) ** 2) ** .62)) for t in np.linspace(0, 1, 40)] + [b.lerp(a, t) + Vector((0, .05 * math.sin(math.pi * t), -.10 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 14)]; return garland(I, f"gl_{nm}{p}", bpy.data.collections[nm], pts)
    for nm, ps in USE.items():
        for p in ps.split():
            tmp = []
            if p in ("varmala", "frozen"):                       # each holds an open garland between the hands
                r = Rig(nm); D = {}; bake.POSES[p](D, r); tmp = held(nm, p, r, D)
            out.append(bake.bake(nm, p, C, None)); [bpy.data.objects.remove(o) for o in tmp]
    bpy.ops.file.pack_all(); bpy.data.libraries.write(OUT + "crowd2.blend", set(out), fake_user=True, compress=False); print("baked", len(out), round(time.time() - t0, 1), flush=True)
    import banim; banim.clips(dict(GRM="varm", BRD="varm", GRS="give", BRS="give", PND="pray", GM1="clap gaspc", GF1="clap gaspm"), "anim2", held)
    if len(_a) > 3:
        for nm in USE: bpy.data.collections[nm].hide_render = True
        V = coll("SHOW")
        for i, c in enumerate([c for c in out if any(q in c.name for q in ("varmala", "frozen", "flinch", "namaste", "GM1_clap", "GF1_mouth"))]): e = bpy.data.objects.new("e", None); V.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = (i * 1.15, 0, 0); e.rotation_euler.z = .5
        setup_render(1500, 480, 12, .5, cpu=2); sky(0, 1, 33, 203, 5.); look_cam((4.0, -11, 1.4), (4.0, 0, .92), 13); still(_a[3] + "/wed.png")
