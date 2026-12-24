"""Winter cast: MakeHuman bodies dressed in garments grown from their own body surface (quilted jackets, shawls, ribbed caps, topis).
usage: cast.py <mh_assets_dir> <part 0|1>   writes assets/gen/cast<part>.blend"""
from base import *
import bmesh, glob, time, addon_utils
from world import fbm
MH = sys.argv[1] + "/"; PART = int(sys.argv[2])
reset(); addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
import bl_ext.user_default.mpfb as _mp
UNITS = os.path.dirname(_mp.__file__) + '/data/targets/expression/units/caucasian/'
BOTH = lambda n, w: {n.replace('#', q): w for q in ('left', 'right')}
FACES = dict(shock={'mouth-open': .62, 'mouth-depression': .25, **BOTH('eye-#-opened-up', .95), **BOTH('eyebrows-#-up', .95), **BOTH('eyebrows-#-inner-up', .55)}, awe={'mouth-open': .30, **BOTH('eye-#-opened-up', .45), **BOTH('eyebrows-#-up', .6)}, smile={'mouth-corner-puller': .75, 'mouth-part-later': .22, 'mouth-elevation': .15, **BOTH('eye-#-slit', .25)})
FACE = ['shock']
def cavity(k, uv, tex, nrm, sat=.8, val=.8, tint=(1, 1, 1)):
    d = k.tex(tex, vec=uv).outputs[0]; h = k.node("HueSaturation", {"Saturation": sat, "Value": val, "Color": d}).outputs[0]; k.base(k.mix(1., h, (*tint, 1), 'MULTIPLY'))
    n = k.node("NormalMap", {"Color": k.tex(nrm, True, uv).outputs[0]}).outputs[0] if nrm else None; k.bump(k.noise(420, 2, uv), .15, .002, n)
def m_cloth(n, folder, sat, val, tint): k = M(n, rough=.88, Sheen_Weight=.2); b = MH + f"clothes/{folder}/{folder}"; cavity(k, k.coord("UV"), b + "_diffuse.png", b + "_normal.png" if os.path.exists(b + "_normal.png") else None, sat, val, tint); return k.m
def m_skin(n, tex, tint):
    k = M(n, rough=.52, Subsurface_Weight=.12, Subsurface_Scale=.012); uv = k.coord("UV"); d = k.tex(tex, vec=uv).outputs[0]; c = k.mix(1., d, (*tint, 1), 'MULTIPLY')
    red = mapr(k, k.noise(9, 3, k.coord()), .45, .75, 0, .25); k.base(k.mix(red, c, (.42, .12, .07, 1))); k.bump(k.noise(420, 3, k.coord()), .12, .001); return k.m
def m_puffer(n, c, shine):       # nylon: soft gloss, fine creases near the stitch lines
    k = M(n, c, shine, Sheen_Weight=.05, Coat_Weight=.08); P = rest(k); w = k.noise(22, 6, P, .65); k.base(k.mix(mapr(k, w, .35, .75, 0, .5), (*c, 1), (*[v * .55 for v in c], 1))); k.bump(w, .55, .012); return k.m
def rest(k): return k.node("Attribute", attribute_name="rest").outputs[1]       # garment space, so cloth never swims when the body moves
def m_wool(n, c, plaid=None, coat=0., knit=False):
    k = M(n, c, .97, Sheen_Weight=.35, Sheen_Roughness=.5); P = rest(k); q = (*c, 1); s = k.node("SeparateXYZ", {0: P}).outputs; z = s[2]; a = k.math('ARCTAN2', s[1], s[0])
    if plaid:
        for co, fr, wd, cc in ((z, 7., .20, plaid), (a, 3.5, .18, plaid), (z, 14., .06, (.52, .46, .36)), (a, 7., .05, (.52, .46, .36))): q = k.mix(k.math('MULTIPLY', k.math('LESS_THAN', k.math('FRACT', k.math('MULTIPLY', co, fr)), wd), .55), q, (*cc, 1))
    f = k.noise(260, 3, P); fl = k.noise(26, 5, P, .7); q = k.mix(mapr(k, fl, .35, .7, 0, .45), q, k.mix(1., q, (.55, .52, .50, 1), 'MULTIPLY')); h = f
    if coat:                                      # herringbone cloth, stitched yoke, centre-back seam and side seams
        hb = k.math('SINE', k.math('MULTIPLY', k.math('ADD', z, k.math('MULTIPLY', k.math('PINGPONG', k.math('ADD', s[0], 2.), .012), 1.)), 900.)); q = k.mix(mapr(k, hb, -.2, .6, 0, .30), q, k.mix(1., q, (1.75, 1.7, 1.6, 1), 'MULTIPLY'))
        ln = lambda v, w: k.math('LESS_THAN', k.math('ABSOLUTE', v), w); seam = k.math('MAXIMUM', k.math('MULTIPLY', ln(s[0], .0035), k.math('LESS_THAN', z, coat - .13)), k.math('MAXIMUM', ln(k.math('SUBTRACT', z, coat - .13), .0035), ln(k.math('SUBTRACT', z, coat - .50), .0035))); q = k.mix(k.math('MULTIPLY', seam, .75), q, (.012, .010, .009, 1)); h = k.math('SUBTRACT', h, k.math('MULTIPLY', seam, 3.))
    if knit: rb = k.math('SINE', k.math('MULTIPLY', a, 44.)); ro = k.math('SINE', k.math('MULTIPLY', z, 700.)); h = k.math('ADD', k.math('MULTIPLY', rb, 1.2), k.math('MULTIPLY', ro, .35)); q = k.mix(mapr(k, rb, -.9, .1, .45, 0), q, (*[v * .35 for v in c], 1))
    k.base(k.mix(k.math('MULTIPLY', f, .35), q, k.mix(1., q, (.45, .45, .45, 1), 'MULTIPLY'))); k.bump(h, .7, .004); return k.m
def m_flat(n, c, r=.6, **kw): return M(n, c, r, **kw).m
def add(name, me, mats, C, src, rig):
    o = bpy.data.objects.new(name, me); C.objects.link(o); me.materials.clear(); [me.materials.append(m) for m in mats]
    for g in src.vertex_groups:
        if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
    at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array([v.co for v in me.vertices], np.float32).ravel())
    m = o.modifiers.new("a", 'ARMATURE'); m.object = rig; o.parent = rig
    for p in me.polygons: p.use_smooth = True
    return o
class Shell:
    """A patch of the body skin, subdivided and relaxed, ready to be pushed out into a garment."""
    def __init__(s, b, keep, sub=2, relax=10, cuts=()):
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(b.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); s.b = b; bm = bmesh.new(); bm.from_mesh(me); L = bm.verts.layers.deform.active; nm = {g.index: g.name for g in b.vertex_groups}
        s.nm = nm; bm.verts.ensure_lookup_table(); W = lambda v: {nm[i]: w for i, w in v[L].items() if i in nm}
        bad = [v for v in bm.verts if not keep(v.co, W(v))]; bmesh.ops.delete(bm, geom=bad, context='VERTS')
        for _ in range(sub): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.0)
        for co_, no_ in cuts: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co_, plane_no=no_, clear_outer=True)
        inner = [v for v in bm.verts if not v.is_boundary]
        for _ in range(relax): bmesh.ops.smooth_vert(bm, verts=inner, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bnd = [v for v in bm.verts if v.is_boundary]
        for _ in range(12): bmesh.ops.smooth_vert(bm, verts=bnd, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update(); s.bm = bm; s.W = W
    def push(s, f, thick=.008):
        d = [(v, v.normal.copy() * f(v.co, s.W(v), v)) for v in s.bm.verts]
        for v, q in d: v.co += q
        for _ in range(1): bmesh.ops.smooth_vert(s.bm, verts=[v for v in s.bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        s.bm.normal_update(); g = [e for e in s.bm.edges if e.is_boundary]; r = bmesh.ops.extrude_edge_only(s.bm, edges=g); nv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
        for v in nv: v.co -= Vector((v.co.x * .10, v.co.y * .10, 0)) * .6 if False else v.normal * thick * 3
        me = bpy.data.meshes.new("g"); s.bm.to_mesh(me); s.bm.free(); return me
TORSO = ("spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "pelvis"); ARM = ("upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r")
def bw(w, names): return sum(w.get(n, 0) for n in names)
def person(name, male, skintex, tint, age, weight, height, suit, suitk, top, cap, hair, shoes, haircol=(.012, .009, .008)):
    t0 = time.time(); d = dict(gender=1. if male else 0., age=age, muscle=.5, weight=weight, proportions=.55, height=height, cupsize=.4, firmness=.5, race=dict(asian=.35, caucasian=.55, african=.10))
    b = HumanService.create_human(macro_detail_dict=d); rig = HumanService.add_builtin_rig(b, "game_engine"); rig.name = name + "_rig"; b.name = name + "_body"; [TargetService.load_target(b, UNITS + t_ + ".target.gz", weight=w_, name="xp_" + t_) for t_, w_ in FACES[FACE[0]].items()]; bpy.context.view_layer.update(); C = coll(name); R = {q.name: q.matrix_local.copy() for q in rig.data.bones}; objs = []
    zhip = R["thigh_l"].translation.z; hx = lambda s: R[f"upperarm_{s}"].translation; hd = R["hand_l"].translation; hr = R["hand_r"].translation; nk = R["neck_01"].translation
    arm = {s: (R[f"upperarm_{s}"].translation, R[f"lowerarm_{s}"].translation, R[f"hand_{s}"].translation) for s in "lr"}
    def alongarm(co):
        A, B, H = arm["l" if co.x > 0 else "r"]; return (co - A).dot((H - A).normalized())
    kind, col, extra = top
    def keep(co, w): return (bw(w, TORSO) + bw(w, ARM) + w.get("thigh_l", 0) + w.get("thigh_r", 0) + .7 * w.get("neck_01", 0) > .5) and co.z > zhip - .11 and co.z < nk.z + .10 and w.get("head", 0) < .1 and w.get("hand_l", 0) + w.get("hand_r", 0) < .9
    hem = zhip - (.045 if kind == "puffer" else .075); wr = [(arm[q][0] + (arm[q][2] - arm[q][0]) * (.97 if kind != "shawl" else .86), (arm[q][2] - arm[q][0]).normalized()) for q in "lr"]
    S = Shell(b, keep, 2, 14 if kind != "shawl" else 34, [((0, 0, hem), (0, 0, -1)), ((0, nk.y, nk.z + .045), (0, .35, 1)), *wr])
    def puff(co, w, v):
        a = min(1, bw(w, ARM) * 1.3); s_ = alongarm(co); qa = abs(math.sin(math.pi * s_ / .072)) ** .55; qt = abs(math.sin(math.pi * (co.z - zhip) / .078)) ** .55; q = qa * a + qt * (1 - a); cr = (float(fbm(co.x * 9 + 50, co.z * 9 + co.y * 7 + 50, 1., 3, 5)) - .5)
        hem = min(1, abs(co.z - (zhip - .05)) / .05) if a < .3 else 1; col_ = 1 if co.z > nk.z - .01 and a < .3 else 0; return .020 + .017 * q * hem + .012 * cr + .010 * col_ + .012 * (1 - a) * (co.y < 0)
    def coat(co, w, v):
        a = min(1, bw(w, ARM) * 1.3); s_ = alongarm(co); f = float(fbm(co.x * 5 + 40 + s_ * a * 9, co.z * 5 + 40 + co.y * 3, 1., 4, 8)) - .5; el = math.exp(-((s_ - (arm["l"][1] - arm["l"][0]).length) / .07) ** 2) * a * math.sin(s_ * 170) * .004; return .034 + .036 * f + el + (.016 if co.z > nk.z + .005 and a < .3 else 0) + .012 * (1 - a) * max(0, (nk.z - co.z) * 1.2)
    def shawl(co, w, v): an = math.atan2(co.y, co.x); f = float(fbm(co.x * 6 + 30, co.z * 2.2 + 30, 1., 3, 12)) - .5; dn = max(0, nk.z - co.z); return .036 + .055 * min(1, dn * 2.2) + .012 * math.sin(an * 15 + co.z * 9) * min(1, dn * 4) + .03 * f
    fn = dict(puffer=puff, coat=coat, shawl=shawl)[kind]; me = S.push(fn); mt_ = m_puffer(name + "_top", col, .42) if kind == "puffer" else m_wool(name + "_top", col, extra if kind == "shawl" else None, coat=nk.z if kind == "coat" else 0.); o = add(name + "_top", me, [mt_], C, b, rig); objs.append(o)
    # neck wrap (muffler) from the neck skin
    if kind != "shawl" and extra:
        S = Shell(b, lambda co, w: co.z > nk.z - .045 and co.z < nk.z + .105 and w.get("head", 0) < .75 and abs(co.x) < .10 and bw(w, ARM) < .2, 2, 16); me = S.push(lambda co, w, v: .034 + .012 * math.sin(co.z * 150 + 3 * math.atan2(co.y, co.x)) + .016 * (float(fbm(co.x * 14 + 30, co.z * 16 + 30 + co.y * 9, 1., 3, 3)) - .5)); objs.append(add(name + "_muf", me, [m_wool(name + "_muf", extra, (.6, .55, .45))], C, b, rig))
    hv = [v.co for v in b.data.vertices if v.index < 13380 and any(b.vertex_groups[g.group].name == "head" and g.weight > .8 for g in v.groups)]; dg = bpy.context.evaluated_depsgraph_get(); ev = b.evaluated_get(dg).data; gi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(g.group == gi and g.weight > .8 for g in v.groups)]
    zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .12]; y0, y1 = min(v.y for v in up), max(v.y for v in up); xm = max(abs(v.x) for v in up); ym = (y0 + y1) / 2
    HH = zt - min(v.z for v in hv); line = lambda y: zt - HH * (.285 + .27 * np.clip((y - y0) / (y1 - y0), 0, 1))
    if cap and cap[0] == "beanie":
        S = Shell(b, lambda co, w: w.get("head", 0) > .5 and co.z > line(co.y) - .02, 2, 22, [((0, y0, float(line(y0))), (0, float(line(y1) - line(y0)) / (y1 - y0), -1))]); lo = lambda co: float(co.z - line(co.y)); me = S.push(lambda co, w, v: .019 + (.009 if lo(co) < .042 else 0) + 0 + .022 * max(0, 1 - (zt - co.z) / .035)); objs.append(add(name + "_cap", me, [m_wool(name + "_cap", cap[1], knit=True)], C, b, rig))
    elif cap and cap[0] == "topi":     # the flat Himachali cap: grey wool body, bright woven front band
        n = 48; V = []; F = []; rows = [(-.004, 1.09), (.0, 1.11), (.055, 1.12), (.058, 1.10), (.082, 1.06), (.090, .98), (.092, .5), (.092, .02)]; rx = xm; ry = (y1 - y0) / 2
        for h, s_ in rows:
            for i in range(n): a = 2 * math.pi * i / n; x = rx * s_ * math.cos(a); y = ym + ry * s_ * math.sin(a); l_ = float(line(y)); V.append((x, y, l_ + .004 + h * (zt + .016 - l_) / .092))
        for r in range(len(rows) - 1): F += [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for i in range(n)]
        me = bpy.data.meshes.new("topi"); me.from_pydata(V, [], F); k = M(name + "_band", cap[1], .8, Sheen_Weight=.4); P = k.coord(); s_ = k.node("SeparateXYZ", {0: P}).outputs; w = k.math('FRACT', k.math('MULTIPLY', k.math('ADD', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('FRACT', k.math('MULTIPLY', s_[0], 38.)), .5)), k.math('MULTIPLY', s_[2], 36.)), 1.)); k.base(k.mix(k.math('LESS_THAN', w, .28), (*cap[1], 1), (.85, .62, .12, 1))); k.bump(k.noise(300, 2, P), .5, .002)
        o = add(name + "_cap", me, [m_wool(name + "_capw", (.30, .28, .26)), k.m], C, b, rig); o.vertex_groups["head"].add(range(len(V)), 1., 'REPLACE'); objs.append(o)
        for p in me.polygons: p.material_index = 1 if p.center.y < ym + .02 and p.index < 3 * n else 0
    # clothes, hair and face parts
    for t, n in (("clothes", suit), ("clothes", shoes), ("hair", hair), ("eyes", "high-poly"), ("eyebrows", "eyebrow001" if male else "eyebrow006"), ("eyelashes", "eyelashes01"), ("teeth", "teeth_base"), ("tongue", "tongue01")):
        if not n: continue
        f = glob.glob(MH + f"{t}/{n}/*.mhclo"); 
        if not f: print("missing", t, n); continue
        o = HumanService.add_mhclo_asset(f[0], b, asset_type=dict(clothes="Clothes", hair="Hair", eyes="Eyes", eyebrows="Eyebrows", eyelashes="Eyelashes", teeth="Teeth", tongue="Tongue")[t], subdiv_levels=0); o.name = f"{name}_{n}"; objs.append(o); o.data.materials.clear(); im = sorted(glob.glob(MH + f"{t}/{n}/*.png")); df = [q for q in im if "diff" in q.lower()] or [q for q in im if "norm" not in q.lower() and "bump" not in q.lower()]
        if t == "clothes" and n == suit: o.data.materials.append(m_cloth(name + "_suit", n, *suitk))
        elif t == "clothes": o.data.materials.append(m_flat(name + "_shoe", (.035, .025, .02), .5))
        elif t in ("teeth", "tongue"): o.data.materials.append(m_flat(name + "_" + t, (.62, .57, .48) if t == "teeth" else (.35, .08, .07), .3))
        elif t == "eyes": k = M(name + "_eye", rough=.08, Coat_Weight=1.); q = [z_ for z_ in glob.glob(MH + "eyes/**/*.png", recursive=True) if "brown" in z_.lower()]; k.base(k.tex((q or df)[0], vec=k.coord("UV")).outputs[0]) if (q or df) else None; o.data.materials.append(k.m)
        else:
            k = M(name + "_" + t, haircol, .5); 
            if df: tx = k.tex(df[0], vec=k.coord("UV")); k.link(tx.outputs[1], k.b.inputs["Alpha"]); k.base(k.mix(.90 if max(haircol) < .1 else .6, tx.outputs[0], (*haircol, 1)))
            o.data.materials.append(k.m)
    sk = [f for f in glob.glob(MH + f"skins/{skintex}/*.png") if "norm" not in f and "spec" not in f][0]; b.data.materials.clear(); b.data.materials.append(m_skin(name + "_skin", sk, tint)); objs.append(b)
    # whatever the outer garment hides is removed, so nothing can poke through it
    hid = lambda co, lim=.92: (co.z > zhip + .03 and co.z < nk.z - .015 and abs(co.x) < abs(hx("l").x) + .02) or (abs(co.x) >= abs(hx("l").x) and co.z > zhip and 0 < alongarm(co) < lim * (arm["l"][2] - arm["l"][0]).length)
    su = next((o for o in objs if o.name == f"{name}_{suit}"), None)
    if su:
        e = su.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; cs = [v.co.copy() for v in e.vertices]; bm = bmesh.new(); bm.from_mesh(su.data); bm.verts.ensure_lookup_table(); same = len(cs) == len(bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if hid(cs[v.index] if same else v.co, 1.6) or (cs[v.index] if same else v.co).z > nk.z - .02], context='VERTS'); bm.to_mesh(su.data); bm.free()
    g = b.vertex_groups.new(name="hidden_by_coat"); kb = b.data.shape_keys; co = np.array([v.co for v in b.data.vertices])
    if kb: co = np.array([k_.co for k_ in kb.key_blocks[0].data]) + sum(q.value * (np.array([k_.co for k_ in q.data]) - np.array([k_.co for k_ in kb.key_blocks[0].data])) for q in kb.key_blocks[1:])
    g.add([i for i in range(len(co)) if hid(Vector(co[i]))], 1., 'REPLACE'); mm = b.modifiers.new("coat", 'MASK'); mm.vertex_group = "hidden_by_coat"; mm.invert_vertex_group = True
    for o in [rig] + objs + [q for q in bpy.data.objects if q.parent in (b, rig)]:
        if name not in o.name: o.name = name + "_" + o.name
        for cc in list(o.users_collection): cc.objects.unlink(o)
        C.objects.link(o)
    print(name, round(time.time() - t0, 1), "top z", round(zt, 2), flush=True)
BR = (.60, .42, .31); FA = (.72, .53, .41); DK = (.46, .31, .22)
CAST = [("M1", 1, "young_caucasian_male", BR, .42, .5, .55, "male_casualsuit03", (.7, .7, (1, 1, 1)), ("puffer", (.030, .040, .032), (.10, .10, .11)), ("beanie", (.10, .10, .105)), None, "shoes03"),
        ("F1", 0, "young_caucasian_female", FA, .42, .5, .45, "female_casualsuit01", (.6, .55, (.7, .75, .9)), ("shawl", (.17, .035, .035), (.03, .05, .10)), ("beanie", (.22, .022, .030)), "braid01", "shoes02"),
        ("M2", 1, "middleage_caucasian_male", BR, .66, .62, .48, "male_elegantsuit01", (.5, .7, (1, .95, .9)), ("coat", (.115, .090, .068), (.24, .20, .15)), ("topi", (.26, .018, .03)), "short03", "shoes03"),
        ("M3", 1, "old_caucasian_male", BR, .9, .45, .42, "male_casualsuit05", (.5, .6, (1, .95, .85)), ("shawl", (.22, .19, .155), (.12, .07, .04)), ("topi", (.015, .13, .07)), "short04", "shoes03"),
        ("F2", 0, "middleage_caucasian_female", BR, .62, .6, .42, "female_casualsuit01", (.6, .55, (.8, .7, .7)), ("puffer", (.15, .025, .045), (.30, .24, .16)), None, "ponytail01", "shoes02"),
        ("M4", 1, "young_asian_male", FA, .36, .42, .58, "male_casualsuit01", (.6, .6, (1, 1, 1)), ("puffer", (.028, .060, .130), None), None, "short02", "shoes03"),
        ("F3", 0, "young_asian_female", FA, .36, .45, .48, "female_casualsuit01", (.6, .6, (.6, .65, .8)), ("puffer", (.42, .30, .075), (.32, .30, .28)), ("beanie", (.50, .45, .37)), "long01", "shoes02"),
        ("F4", 0, "old_caucasian_female", BR, .9, .55, .36, "female_casualsuit01", (.5, .5, (.8, .7, .65)), ("shawl", (.05, .085, .10), (.30, .20, .10)), None, "bob01", "shoes02", (.30, .29, .28)),
        ("M5", 1, "middleage_asian_male", DK, .6, .55, .52, "male_casualsuit04", (.6, .65, (1, 1, 1)), ("coat", (.050, .055, .065), (.22, .05, .04)), ("beanie", (.055, .075, .115)), None, "shoes03"),
        ("C1", 1, "young_caucasian_male", BR, .19, .45, .5, "male_casualsuit02", (.7, .7, (1, 1, 1)), ("puffer", (.25, .035, .025), (.08, .12, .20)), ("beanie", (.10, .14, .22)), "short01", "shoes03"),
        ("C2", 0, "young_caucasian_female2", BR, .19, .45, .5, "female_casualsuit01", (.6, .6, (.6, .65, .8)), ("puffer", (.055, .13, .20), (.45, .36, .24)), ("beanie", (.45, .10, .14)), "ponytail01", "shoes02"),
        ("P1", 1, "young_caucasian_male2", BR, .5, .5, .55, "male_casualsuit02", (.3, .5, (.8, .85, .7)), ("coat", (.095, .050, .026), (.62, .58, .50)), None, "short02", "shoes03")]
if __name__ == "__main__":
    for c in CAST[PART::2]: person(*c)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT + f"cast{PART}.blend", compress=False)
