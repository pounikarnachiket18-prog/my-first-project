"""Flight crew in uniform and 1982 passengers. MakeHuman bodies, seated motion clips baked to vertices.
usage: crew.py <mh_assets_dir> <names,comma> <outname> [preview.png]   -> assets/gen/<outname>.blend/.npz"""
import sys, os, math
_a = sys.argv[:]; TOP_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, TOP_ + "/khaali_jet/blender"); sys.path.insert(1, TOP_ + "/konkan_aviation/blender"); sys.argv = [_a[0], _a[1], "9"]
from cast import *
import cast
sys.argv = [_a[0], "9"]; import bake, banim
from banim import S_, look, arms, spine, fwd
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/assets/gen/"; os.makedirs(GEN, exist_ok=True); banim.OUT = GEN
XP = ['mouth-open', 'mouth-depression', 'mouth-corner-puller', 'mouth-part-later', 'mouth-elevation', 'mouth-retraction'] + [f'{a}-{s}-{b}' for s in ('left', 'right') for a, b in (('eye', 'opened-up'), ('eye', 'closure'), ('eye', 'slit'), ('eyebrows', 'up'), ('eyebrows', 'inner-up'), ('eyebrows', 'down'))]
B2 = lambda **k: {q.replace('_', f'-{s}-', 1).replace('_', '-'): v for s in ('left', 'right') for q, v in k.items()}
FACE_ = dict(calm={**B2(eyebrows_down=.12)}, worry={'mouth-open': .16, 'mouth-depression': .55, **B2(eye_opened_up=.45, eyebrows_up=.25, **{'eyebrows_inner_up': .95})}, fear={'mouth-open': .42, 'mouth-depression': .4, 'mouth-retraction': .25, **B2(eye_opened_up=.9, eyebrows_up=.7, eyebrows_inner_up=.8)}, pray={'mouth-depression': .35, **B2(eye_closure=.92, eyebrows_inner_up=.8)}, joy={'mouth-corner-puller': .95, 'mouth-open': .34, 'mouth-part-later': .35, 'mouth-elevation': .25, **B2(eye_slit=.35, eyebrows_up=.35)}, firm={'mouth-elevation': .1, **B2(eyebrows_down=.35, eye_opened_up=.1)})
def person2(name, male, skintex, tint, age, weight, height, suit, suitk, hair, shoes, haircol=(.012, .009, .008), cap=False):
    d = dict(gender=1. if male else 0., age=age, muscle=.5, weight=weight, proportions=.6, height=height, cupsize=.4, firmness=.5, race=dict(asian=.35, caucasian=.55, african=.10)); b = HumanService.create_human(macro_detail_dict=d); rig = HumanService.add_builtin_rig(b, "game_engine"); rig.name = name + "_rig"; b.name = name + "_body"
    for t in XP:
        if os.path.exists(UNITS + t + ".target.gz"): TargetService.load_target(b, UNITS + t + ".target.gz", weight=0., name="xp_" + t)
        else: print("no unit", t)
    bpy.context.view_layer.update(); C = coll(name); objs = [b]
    for t, n in (("clothes", suit), ("clothes", shoes), ("hair", hair), ("eyes", "high-poly"), ("eyebrows", "eyebrow001" if male else "eyebrow006"), ("eyelashes", "eyelashes01"), ("teeth", "teeth_base"), ("tongue", "tongue01")):
        if not n: continue
        f = glob.glob(MH + f"{t}/{n}/*.mhclo")
        if not f: print("missing", t, n); continue
        o = HumanService.add_mhclo_asset(f[0], b, asset_type=dict(clothes="Clothes", hair="Hair", eyes="Eyes", eyebrows="Eyebrows", eyelashes="Eyelashes", teeth="Teeth", tongue="Tongue")[t], subdiv_levels=0); o.name = f"{name}_{n}"; objs.append(o); o.data.materials.clear(); im = sorted(glob.glob(MH + f"{t}/{n}/*.png")); df = [q for q in im if "diff" in q.lower()] or [q for q in im if "norm" not in q.lower() and "bump" not in q.lower() and "_ao" not in q.lower()]
        if n == suit: o.data.materials.append(m_cloth(name + "_suit", n, *suitk))
        elif t == "clothes": o.data.materials.append(m_flat(name + "_shoe", (.02, .018, .017), .35))
        elif t in ("teeth", "tongue"): o.data.materials.append(m_flat(name + "_" + t, (.62, .57, .48) if t == "teeth" else (.35, .08, .07), .3))
        elif t == "eyes": k = M(name + "_eye", rough=.08, Coat_Weight=1.); q = [z_ for z_ in glob.glob(MH + "eyes/**/*.png", recursive=True) if "brown" in z_.lower()]; tx = k.tex((q or df)[0], vec=k.coord("UV")); k.base(tx.outputs[0]); k.link(k.math("GREATER_THAN", tx.outputs[1], .9), k.b.inputs["Alpha"]); o.data.materials.append(k.m)
        else:
            k = M(name + "_" + t, haircol, .5)
            if df: tx = k.tex(df[0], vec=k.coord("UV")); k.link(tx.outputs[1], k.b.inputs["Alpha"]); k.base(k.mix(.88, tx.outputs[0], (*haircol, 1)))
            o.data.materials.append(k.m)
    sk = [f for f in glob.glob(MH + f"skins/{skintex}/*.png") if "norm" not in f and "spec" not in f][0]; b.data.materials.clear(); b.data.materials.append(m_skin(name + "_skin", sk, tint))
    for o in [rig] + objs + [q for q in bpy.data.objects if q.parent in (b, rig)]:
        if name not in o.name: o.name = name + "_" + o.name
        for cc in list(o.users_collection): cc.objects.unlink(o)
        C.objects.link(o)
    if cap: uniform(name, b, rig, C, cap)
    print(name, "built", flush=True)
def uniform(name, b, rig, C, rings):
    """Peaked cap with gold badge, shoulder boards, sleeve rings and wings on the breast."""
    ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; gi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(g.group == gi and g.weight > .8 for g in v.groups)]; R = {q.name: q.matrix_local.copy() for q in rig.data.bones}; zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .12]; y0, y1 = min(v.y for v in up), max(v.y for v in up); xm = max(abs(v.x) for v in up); yc = (y0 + y1) / 2; rx, ry = xm + .010, (y1 - y0) / 2 + .010
    navy = M(name + "_capm", (.010, .013, .028), .85, Sheen_Weight=.3).m; blk = M(name + "_peak", (.008, .008, .009), .12, Coat_Weight=1.).m; gold = M(name + "_gold", (.95, .60, .15), .34, .55).m; wht = M(name + "_whitecap", (.80, .80, .78), .8).m
    def rigid(V, F, mat, bone, nm):
        me = bpy.data.meshes.new(nm); me.from_pydata([tuple(v) for v in V], [], F); o = add(name + "_" + nm, me, [mat], C, b, rig); o.vertex_groups[bone].add(range(len(V)), 1., 'REPLACE'); return o
    n = 56; zl = lambda y: zt - .078 - .030 * (y - y0) / (y1 - y0)             # sits level just above the ears, a little lower behind
    def ring(rows, mat, nm): V = [(rx * s * math.cos(a), yc + ry * s * math.sin(a) + dy, zl(yc + ry * math.sin(a)) + h) for h, s, dy in rows for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; return rigid(V, [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(n)], mat, "head", nm)
    ring([(0, 1.0, 0), (0, 1.03, 0), (.040, 1.04, 0), (.042, 1.0, 0)], blk, "band"); ring([(.041, 1.03, 0), (.058, 1.12, -.002), (.076, 1.26, -.006), (.084, 1.29, -.008), (.092, 1.24, -.008), (.099, .9, -.004), (.101, .5, 0), (.102, .02, 0)], navy, "crown")
    V = [(rx * (1.03 + .42 * v * math.cos(u) ** 1. * 0 + .0) * math.sin(u) * (1 + .05 * v), yc - ry * 1.03 * math.cos(u) - .062 * v * math.cos(u) ** .8, zl(y0) + .004 - .030 * v - .012 * (1 - math.cos(u))) for u in np.linspace(-1.15, 1.15, 25) for v in np.linspace(0, 1, 7)]; o = rigid(V, [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(24) for j in range(6)], blk, "head", "visor"); q = o.modifiers.new("s", 'SOLIDIFY'); q.thickness = .003
    def loose(mk, mat, bone, nm): B = Batch(name + "_" + nm, mat, C); mk(B); o = B.done(); me = o.data; V = [v.co.copy() for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return rigid(V, F, mat, bone, nm)
    yb = yc - ry * 1.05; zb = zl(y0) + .050
    def badge(B): B.ball((0, yb - .012, zb), .013, 14, 8, (1, .4, 1.15)); [B.path([(s * .012, yb - .010, zb - .003), (s * .030, yb - .006, zb + .004), (s * .046, yb + .004, zb + .001)], .0045, 6) for s in (1, -1)]; B.path([(rx * 1.045 * math.sin(u), yc - ry * 1.045 * math.cos(u), zl(y0) + .010) for u in np.linspace(-1.2, 1.2, 25)], .0032, 6)
    loose(badge, gold, "head", "badge")
    # sleeve rings hug the cuff
    from mathutils.bvhtree import BVHTree
    su = next(o for o in C.objects if "elegantsuit" in o.name); bv = BVHTree.FromObject(su, bpy.context.evaluated_depsgraph_get())
    for s in "lr":
        a, h = R[f"lowerarm_{s}"].translation, R[f"hand_{s}"].translation; d = (h - a).normalized(); x = d.cross(Vector((0, 1, 0))).normalized(); y = d.cross(x)
        def sl(B):
            for i in range(rings):
                c = h - d * (.055 + .017 * i); P = []
                for t in np.linspace(0, 6.283, 33): u = x * math.cos(t) + y * math.sin(t); q = bv.ray_cast(c + u * .16, -u, .16); P.append((q[0] if q[0] else c + u * .042) + u * .0015)
                B.path(P, .0042, 6)
        loose(sl, gold, f"lowerarm_{s}", "ring_" + s)
    ch = R["spine_03"].translation; g = 1; hit = bv.ray_cast(Vector((.095, -1., ch.z + .07)), Vector((0, 1, 0)))
    if hit[0]: p = hit[0] + Vector((0, -.003, 0)); loose(lambda B: (B.ball(p, .009, 10, 6, (1, .4, 1)), [B.path([p, p + Vector((s * .020, .002, .004)), p + Vector((s * .036, .006, .001))], .0035, 5) for s in (1, -1)]), gold, "spine_03", "wings")
# ---- seated motion: legs always the same, so the seat fits everyone
def legs(D, sp=0.):
    for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(86, 7 + sp, g); D[f"calf_{s}"] = fwd(4, 3, g); D[f"foot_{s}"] = fwd(80, 6, g)
def turn(D, a, up=0.): r = math.radians(a); v = fwd(180 + up); D["head"] = v; D["_yaw"] = a
def seated(lean=0., side=0., up=0.): D = spine(lean, side); legs(D); look(D, up); return D
def c_fly(p): D = seated(-3, 1.2 * S_(p), 0 + 1.5 * S_(p)); [arms(D, s, 34 + 2.5 * S_(p) * g, 6, 76 + 2 * S_(p + .2), -8, 80, -14) for s, g in (("l", 1), ("r", -1))]; return D
def c_tense(p): D = seated(5 + 1.5 * S_(2 * p), 2.5 * S_(p), 6 + 3 * S_(p + .3)); [arms(D, s, 40 + 4 * S_(2 * p + .2 * g) * g, 7, 80 + 3 * S_(p), -9, 84, -14) for s, g in (("l", 1), ("r", -1))]; return D
def c_mic(p): D = seated(-1, 1.6 * S_(p), 2 + 2 * S_(p + .1)); arms(D, "l", 32, 6, 74, -8, 78, -12); arms(D, "r", 34 + 1.5 * S_(p), 20, 150 + 1.5 * S_(p), -36, 165, -20); return D
def c_peek(p): D = seated(4, 9 + 1.5 * S_(p), 6 + 2 * S_(p)); [arms(D, s, 40 + 2 * S_(p + .3), 7, 80, -9, 84, -14) for s in "lr"]; return D
def p_calm(p): D = seated(-9, .8 * S_(p), 3 + S_(p)); [arms(D, s, 8, 10, 62, -12, 58, -22) for s in "lr"]; return D
def p_grip(p): D = seated(-13 + 1.5 * S_(2 * p), 2.5 * S_(p), -3 + 3 * S_(p + .2)); [arms(D, s, 2 + S_(2 * p), 17, 80, 2, 74, 0) for s in "lr"]; return D
def p_cough(p): a = max(0, S_(2 * p)); D = seated(3 + 9 * a, 2 * S_(p), -10 - 8 * a); arms(D, "r", 44, 12, 146, -34, 152, -44); arms(D, "l", 6, 14, 78, -8, 72, -10); return D
def p_pray(p): D = seated(4 + 1.5 * S_(p), S_(p), -13 + 2 * S_(p)); [arms(D, s, 30, 13, 132, -42, 154, -22) for s in "lr"]; return D
def p_look(p): D = seated(-4, 7 * S_(p), 5 + 4 * S_(p + .25)); arms(D, "l", 4, 16, 80, 0, 74, 0); arms(D, "r", 30, 14, 128, -28, 140, -34); return D
def p_cheer(p): a = S_(2 * p); D = seated(-3 + 3 * a, 4 * S_(p), 9 + 3 * a); arms(D, "l", 138 + 9 * a, 20, 166 + 6 * a, 2); arms(D, "r", 128 - 9 * a, 26, 160 - 5 * a, 4); return D
def p_clap(p): o = 10 * (1 - math.cos(4 * math.pi * p)); D = seated(-1 + 2 * S_(p), 3 * S_(p), 6 + 3 * S_(p)); [arms(D, s, 40, 14 + o * .8, 112, -34 + o * 1.2, 122, -18 + o) for s in "lr"]; return D
def hug(sd):                                          # leans over to the neighbour, near arm round the shoulders
    def f(p):
        a = 2 * S_(p); D = seated(3, (17 + a) * sd, -4 + a); n, w = ("l", "r") if sd > 0 else ("r", "l"); g = 1 if n == "l" else -1; arms(D, n, 58 + a, 62, 84, 40, 84, 20); D[f"lowerarm_{n}"] = Vector((.62 * g, -.35, .42)).normalized(); D[f"hand_{n}"] = Vector((.5 * g, .55, .1)).normalized(); arms(D, w, 56 + a, -22, 88, -58, 88, -64); return D
    return f
def tag(f): return lambda p: (lambda D: (D.pop("_yaw", 0), D.__setitem__("_p", p), D)[2])(f(p))
CLIPS = dict(fly=(c_fly, 8, "calm"), tense=(c_tense, 10, "firm"), mic=(c_mic, 16, "talk"), peek=(c_peek, 8, "firm"), calm=(p_calm, 6, "calm"), grip=(p_grip, 10, "fear"), cough=(p_cough, 10, "worry"), pray=(p_pray, 8, "pray"), look=(p_look, 10, "worry"), cheer=(p_cheer, 12, "joy"), clap=(p_clap, 12, "joy"), hugl=(hug(1), 8, "joy"), hugr=(hug(-1), 8, "joy"))
for q, (f, n, fc) in CLIPS.items(): banim.CL[q] = (tag(f), n, 1)
def extra(nm, c, r, D):
    p = D.pop("_p", 0.); fc = CLIPS[c][2]; w = dict(FACE_["calm" if fc == "talk" else fc])
    if fc == "talk": m = abs(S_(3 * p)) * (.55 + .45 * S_(p + .1)); w.update({'mouth-open': .04 + .34 * max(0, m), 'mouth-corner-puller': .15, **B2(eyebrows_up=.12 + .12 * S_(p))})
    kb = bpy.data.objects[nm + "_body"].data.shape_keys.key_blocks
    for k in kb:
        if k.name.startswith("xp_"): k.value = w.get(k.name[3:], 0.)
    bpy.context.view_layer.update(); return []
W3 = (1, 1, 1); IN = (.66, .47, .35)
WHO = dict(CP=("middleage_caucasian_male", (.72, .53, .41), 1, .62, .55, .60, "male_elegantsuit01", (.35, .75, (.36, .46, .95)), "short02", "shoes03", (.10, .095, .09), 4),
           CO=("young_caucasian_male2", BR, 1, .46, .48, .56, "male_elegantsuit01", (.35, .75, (.36, .46, .95)), "short01", "shoes03", (.012, .009, .008), 3),
           PA=("old_caucasian_female", BR, 0, .88, .55, .36, "female_elegantsuit01", (.8, 1.1, (.55, .85, .75)), "ponytail01", "shoes02", (.32, .31, .30), 0),
           PB=("old_caucasian_male", BR, 1, .88, .5, .45, "male_elegantsuit01", (.4, 1.9, (.75, .58, .42)), "short02", "shoes03", (.34, .33, .32), 0),
           PC=("young_caucasian_female", FA, 0, .42, .47, .46, "female_elegantsuit01", (1.2, 1.2, (1., .55, .55)), "long01", "shoes02", (.012, .009, .008), 0),
           PD=("young_caucasian_male", BR, 1, .44, .5, .55, "male_casualsuit03", (.9, 1.1, (.7, .9, 1.)), "short01", "shoes03", (.012, .009, .008), 0),
           PE=("middleage_asian_male", IN, 1, .62, .6, .5, "male_casualsuit05", (.8, 1.2, (1., .85, .65)), "short03", "shoes03", (.02, .016, .014), 0),
           PF=("middleage_caucasian_female", BR, 0, .62, .6, .42, "female_elegantsuit01", (1.3, 1.5, (.9, .75, .35)), "ponytail01", "shoes02", (.015, .011, .01), 0),
           PG=("young_asian_female", FA, 0, .38, .45, .47, "female_elegantsuit01", (.9, 1.6, (.55, .75, 1.)), "braid01", "shoes02", (.012, .009, .008), 0),
           PH=("young_caucasian_male", BR, 1, .19, .45, .5, "male_casualsuit03", (1.2, 1.4, (1., .8, .5)), "short01", "shoes03", (.012, .009, .008), 0),
           PI=("middleage_caucasian_male", IN, 1, .60, .58, .5, "male_casualsuit01", (.7, 1.3, (.95, 1., .8)), "short01", "shoes03", (.03, .027, .025), 0))
PAX = "calm grip cough pray look cheer clap hugl hugr"
if __name__ == "__main__":
    t0 = time.time(); names = _a[2].split(",")
    for n in names: s, ti, ma, ag, we, he, su, sk_, ha, sh, hc, cp = WHO[n]; person2(n, ma, s, ti, ag, we, he, su, sk_, ha, sh, hc, cp)
    print("dressed", round(time.time() - t0, 1), flush=True); bpy.ops.file.pack_all(); pz = {n: bpy.data.objects[n + "_rig"].data.bones["pelvis"].matrix_local.translation.z for n in names}; Z_ = {}; ob = bake.bake
    def bk(nm, *k): r = ob(nm, *k); Z_.setdefault(nm, bake.ZM); return r
    bake.bake = bk; banim.clips({n: "fly tense mic peek" if n == "CP" else "fly tense peek" if n == "CO" else PAX for n in names}, _a[3], extra); f = dict(np.load(GEN + _a[3] + ".npz")); f.update({n + "_seatz": np.array([pz[n] - Z_[n]]) for n in names}); np.savez(GEN + _a[3] + ".npz", **f); print("baked", round(time.time() - t0, 1), flush=True)
    if len(_a) > 4:
        for c in bpy.data.collections:
            if c.name in names or c.name == "CASTSRC": c.hide_render = True
        V = coll("SHOW"); it = [(n, c) for n in names for c in (("fly", "mic") if n == "CP" else ("tense",) if n == "CO" else ("grip", "joy" if 0 else "cheer"))]
        for i, (n, c) in enumerate(it): me = bpy.data.objects["A_" + n].data.copy(); q = f[f"{n}_{c}"]; me.vertices.foreach_set("co", q[len(q) // 4]); o = bpy.data.objects.new("s", me); V.objects.link(o); o.location = (i * .95, 0, 0); o.rotation_euler.z = .4
        setup_render(max(500, 230 * len(it)), 520, 14, .3, cpu=2); sky(0, 1, 40, 200, 3.); w = len(it) * .95; look_cam((w / 2 - .47, -9, 1.2), (w / 2 - .47, 0, .72), 9.5); still(_a[4]); print("done", time.time() - t0)
