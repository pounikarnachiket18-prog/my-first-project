"""The display pilot: one-piece flying suit, white helmet with smoked visor, gloves, laced boots, parachute harness and pack.
usage: pilot.py <mh_assets_dir> 9 [preview_dir]   -> assets/gen/anim3.blend/.npz"""
import sys
_a = sys.argv[:]; sys.argv = [_a[0], _a[1], "9"]
from cast import *
import cast
sys.argv = [_a[0], "9"]; import bake, banim
N_ = "P1"
def suit_mat(zh, zn, xs, yc):
    """Sage flying suit; seams, zips, pockets and webbing are drawn in garment space so they stay put when he moves."""
    k = M("P1_flysuit", (.105, .125, .070), .82, Sheen_Weight=.18); P = rest(k); x, y, z = k.node("SeparateXYZ", {0: P}).outputs[:3]; m = k.math; ab = lambda v: m('ABSOLUTE', v); sub = lambda a, b: m('SUBTRACT', a, b); lt = lambda a, b: m('LESS_THAN', a, b); gt = lambda a, b: m('GREATER_THAN', a, b); mul = lambda *q: q[0] if len(q) == 1 else m('MULTIPLY', q[0], mul(*q[1:])); mx = lambda *q: q[0] if len(q) == 1 else m('MAXIMUM', q[0], mx(*q[1:]))
    ax = ab(x); front = lt(y, yc); band = lambda v, c, w: lt(ab(sub(v, c)), w); tor = lt(ax, .225)
    c = k.mix(mapr(k, k.noise(7, 5, P, .65), .35, .7, 0, .5), (.120, .140, .080, 1), (.072, .088, .048, 1)); c = k.mix(mapr(k, k.noise(320, 2, P), .3, .7, 0, .25), c, (.05, .06, .035, 1))
    # box outline: pockets on chest and thighs
    def pocket(cx, cz, w, h, sl=0.): u = ab(sub(ax, cx)); v = ab(sub(z, m('ADD', cz, m('MULTIPLY', sub(ax, cx), sl)))); ins = mul(lt(u, w), lt(v, h), front); inn = mul(lt(u, w - .0045), lt(v, h - .0045)); return mul(ins, sub(1., inn))
    seam = mx(mul(band(x, 0., .006), front, gt(z, zh - .02)), pocket(.098, zn - .175, .046, .055, .35), pocket(.105, zh - .30, .058, .080), mul(band(z, zh - .52, .004), lt(ax, .3)), mul(band(z, zh + .105, .004), tor))
    zipm = mul(band(x, 0., .0042), front, gt(z, zh - .02)); teeth = mul(zipm, gt(m('FRACT', m('MULTIPLY', z, 230.)), .45))
    c = k.mix(m('MULTIPLY', seam, .8), c, (.016, .018, .012, 1)); c = k.mix(teeth, c, (.75, .72, .62, 1))
    web = mx(mul(band(ax, .094, .021), gt(z, zh + .03), tor), mul(band(z, zn - .24, .018), lt(ax, .10), front), mul(band(z, zh + .085, .023), tor), mul(lt(ab(sub(z, m('ADD', zh - .075, m('MULTIPLY', sub(ax, .10), .75)))), .021), tor))
    edge = m('MULTIPLY', web, gt(m('FRACT', m('MULTIPLY', m('ADD', ax, z), 190.)), .5)); c = k.mix(web, c, k.mix(m('MULTIPLY', edge, .35), (.030, .031, .034, 1), (.10, .10, .11, 1)))
    # tricolour flash round the upper sleeve
    al = sub(ax, xs + .105); T = [(0., (.90, .24, .02, 1)), (.013, (.85, .85, .83, 1)), (.026, (.02, .27, .06, 1))]
    for o, q in T: c = k.mix(mul(band(al, o, .0065), gt(z, zh + .1)), c, q)
    k.base(c); k.rough(k.math('ADD', .80, k.math('MULTIPLY', web, -.25))); k.bump(m('ADD', m('ADD', m('MULTIPLY', web, 2.2), m('MULTIPLY', seam, -1.2)), m('ADD', m('MULTIPLY', k.noise(24, 6, P, .65), 1.6), m('MULTIPLY', k.noise(340, 2, P), .25))), .55, .006); return k.m
def web_mask(co, zh, zn):
    ax = abs(co.x); return ax < .225 and ((abs(ax - .094) < .024 and co.z > zh + .03) or (abs(co.z - zh - .085) < .026) or abs(co.z - (zh - .075 + .75 * (ax - .10))) < .024)
def build():
    person(N_, 1, "young_caucasian_male2", BR, .5, .55, .58, "male_casualsuit02", (.3, .5, (.8, .85, .7)), ("coat", (.1, .05, .03), None), None, None, "shoes03"); C = bpy.data.collections[N_]; b = bpy.data.objects[N_ + "_body"]; rig = bpy.data.objects[N_ + "_rig"]
    for q in ("P1_top", "P1_male_casualsuit02"): bpy.data.objects.remove(bpy.data.objects[q])
    for m in b.modifiers: print('MOD', m.name, m.type, getattr(m, 'vertex_group', '')); m.show_viewport = m.type != 'MASK' or 'helper' in m.name.lower() or m.vertex_group == 'body'; m.show_render = m.show_viewport
    bpy.context.view_layer.update(); R = {q.name: q.matrix_local.copy() for q in rig.data.bones}; zh = R["thigh_l"].translation.z; nk = R["neck_01"].translation; xs = R["upperarm_l"].translation.x; A_, H_ = R["upperarm_l"].translation, R["hand_l"].translation; za = R["foot_l"].translation.z; yc = R["spine_02"].translation.y - .015
    def armd(co): q = Vector((abs(co.x), co.y, co.z)); d = (H_ - A_).normalized(); return (q - A_).dot(d) / (H_ - A_).length
    def keep(co, w): return w.get("head", 0) < .12 and w.get("hand_l", 0) + w.get("hand_r", 0) < .9 and not any(n[:5] in ("index", "middl", "ring_", "pinky", "thumb") and v > .1 for n, v in w.items()) and not (abs(co.x) > xs + .1 and armd(co) > .965) and co.z > za - .02 and co.z < nk.z + .085
    dl = (H_ - A_).normalized(); cuts = [((0, nk.y, nk.z + .050), (0, .35, 1)), ((0, 0, za + .080), (0, 0, -1))]
    S = Shell(b, keep, 2, 10, cuts); kz = zh * .53
    def f(co, w, v):
        a = min(1, bw(w, ARM) * 1.3); n = float(fbm(co.x * 7 + 40 + a * 5, co.z * 5 + 40 + co.y * 4, 1., 4, 8)) - .5; s_ = armd(co); knee = math.exp(-((co.z - kz) / .09) ** 2) * math.sin(co.z * 130 + co.x * 20) * .0035 * (1 - a); el = math.exp(-((s_ - .5) / .10) ** 2) * a * math.sin(s_ * 75) * .0035; stack = math.exp(-((co.z - za - .20) / .07) ** 2) * math.sin(co.z * 150) * .005 * (1 - a); cuff = -.008 * (s_ > .90) * a
        return .021 + .026 * n + knee + el + stack + cuff + (.010 if co.z > nk.z + .005 and a < .3 else 0) - (.007 if web_mask(co, zh, nk.z) else 0)
    top = add(N_ + "_flysuit", S.push(f, .004), [suit_mat(zh, nk.z, xs, yc)], C, b, rig)
    # boots: leather shaft with laces over the ankle, black shoes below
    S = Shell(b, lambda co, w: za - .03 < co.z < za + .22 and abs(co.x) < .30, 2, 14, [((0, 0, za + .175), (0, 0, 1)), ((0, 0, za - .01), (0, 0, -1))]); k = M("P1_boot", (.018, .016, .015), .38, Coat_Weight=.25); k.bump(k.noise(38, 5, rest(k), .6), .3, .004); add(N_ + "_boot", S.push(lambda co, w, v: .013 + .003 * math.sin(co.z * 260) * (v.normal.y < -.5), .004), [k.m], C, b, rig); sh = bpy.data.objects[N_ + "_shoes03"]; sh.data.materials.clear(); sh.data.materials.append(k.m)
    # gloves: the hands themselves take a leather skin
    k = M("P1_glove", (.040, .036, .030), .55, Coat_Weight=.1); k.bump(k.noise(60, 4, k.coord(), .6), .35, .003); b.data.materials.append(k.m); gi = {g.index for g in b.vertex_groups if g.name.startswith(("hand_", "index", "middle", "ring", "pinky", "thumb"))}; hot = {v.index for v in b.data.vertices if sum(g.weight for g in v.groups if g.group in gi) > .5}; gl = len(b.data.materials) - 1
    for p in b.data.polygons: p.material_index = gl if all(v in hot for v in p.vertices) else 0
    S = Shell(b, lambda co, w: .86 < armd(co) < 1.12 and abs(co.x) > xs + .1, 2, 10); add(N_ + "_gauntlet", S.push(lambda co, w, v: .017 + (.007 if armd(co) < .95 else 0) if armd(co) < 1.02 else .003, .003), [k.m], C, b, rig)
    # skin under the suit goes
    g = b.vertex_groups["hidden_by_coat"]; kb = b.data.shape_keys; B0 = np.array([q.co for q in kb.key_blocks[0].data]); co = B0 + sum(q.value * (np.array([p.co for p in q.data]) - B0) for q in kb.key_blocks[1:]); g.add([i for i, q in enumerate(co) if za + .03 < q[2] < zh + .06 and abs(q[0]) < .33 and armd(Vector(q)) < .2 or (za + .03 < q[2] < zh - .10 and abs(q[0]) < .28)], 1., 'REPLACE')
    # head: helmet, visor, chin cup and boom microphone
    ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; hi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(q.group == hi and q.weight > .8 for q in v.groups)]; zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .13]; y0, y1 = min(v.y for v in up), max(v.y for v in up); xm = max(abs(v.x) for v in up); c = Vector((0, (y0 + y1) / 2 + .004, zt - .105)); rx, ry, rz = xm + .026, (y1 - y0) / 2 + .026, .137
    def el(th, ph, s): return c + Vector((rx * s * math.sin(ph) * math.sin(th), -ry * s * math.sin(ph) * math.cos(th), rz * s * math.cos(ph)))      # th=0 faces front
    wh = M("P1_helm", (.86, .86, .84), .16, Coat_Weight=1.); P = rest(wh); xx = wh.node("SeparateXYZ", {0: P}).outputs[0]; q = (.86, .86, .84, 1)
    for a, bb, cc in ((-.027, -.011, (.90, .24, .02, 1)), (.011, .027, (.02, .27, .06, 1))): q = wh.mix(wh.math('MULTIPLY', wh.math('GREATER_THAN', xx, a), wh.math('LESS_THAN', xx, bb)), q, cc)
    wh.base(q); n, m = 72, 44; V = []; F = []
    lim = lambda th: math.radians(76) + math.radians(56) * (1 - math.exp(-(max(0, abs(th) - .98) / .20) ** 2))                         # brow edge in front, ear cups and nape behind
    for i in range(n): th = 2 * math.pi * i / n - math.pi; V += [el(th, lim(th) * j / m, 1 + .045 * math.exp(-((j - m) / 1.6) ** 2) + (.05 * math.exp(-((abs(th) - 1.62) / .33) ** 2) * ss(.62, .9, j / m))) for j in range(m + 1)]
    F = [(i * (m + 1) + j, i * (m + 1) + j + 1, ((i + 1) % n) * (m + 1) + j + 1, ((i + 1) % n) * (m + 1) + j) for i in range(n) for j in range(m)]
    def head(nm, V, F, mat, thick=0.):
        me = bpy.data.meshes.new(nm); me.from_pydata([tuple(v) for v in V], [], F); o = add(N_ + "_" + nm, me, [mat], C, b, rig); o.vertex_groups["head"].add(range(len(V)), 1., 'REPLACE')
        if thick: q = o.modifiers.new("s", 'SOLIDIFY'); q.thickness = thick; q.offset = -1
        return o
    head("helm", V, F, wh.m, .012); vz = M("P1_visor", (.012, .014, .018), .06, Coat_Weight=1., Metallic=.35); V = [el((i / 40 - .5) * 2.35, math.radians(66 + 33 * j / 10), 1.050 + .03 * math.sin(math.pi * j / 10)) for i in range(41) for j in range(11)]; head("visor", V, [(i * 11 + j, i * 11 + j + 1, i * 11 + j + 12, i * 11 + j + 11) for i in range(40) for j in range(10)], vz.m, .004)
    dk = M("P1_dark", (.02, .02, .022), .5).m; st = M("P1_steel", (.62, .60, .56), .25, 1.).m
    def rigid(o, bone): me = o.data; mt = list(me.materials); q = add(o.name + "_r", me, mt, C, b, rig); q.vertex_groups[bone].add(range(len(me.vertices)), 1., 'REPLACE'); bpy.data.objects.remove(o); return q
    B = Batch(N_ + "_hw", dk, C); [B.ball(el(s_ * 1.25, math.radians(80), 1.075), .013, 10, 8) for s_ in (1, -1)]; chin = Vector((0, y0 + .030, min(v.z for v in hv) + .004)); B.path([el(-1.30, math.radians(118), 1.0), chin + Vector((-.045, .012, .008)), chin + Vector((0, -.004, -.004)), chin + Vector((.045, .012, .008)), el(1.30, math.radians(118), 1.0)], .008, 8); B.path([el(1.45, math.radians(105), 1.06), c + Vector((rx * .85, -ry * .75, -.095)), c + Vector((.028, -ry * 1.05, -.110))], .0035, 6); B.ball(c + Vector((.022, -ry * 1.06, -.110)), .011, 10, 8, (1.3, .9, .9)); rigid(B.done(), "head")
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromObject(top, bpy.context.evaluated_depsgraph_get()); fy = lambda x, z, s_=-1: (lambda h: h[0].y if h[0] else yc + .12 * s_)(bv.ray_cast(Vector((x, 1.2 * s_, z)), Vector((0, -s_, 0))))
    B = Batch(N_ + "_bkl", st, C)
    for x, z, w, h in ((0, nk.z - .24, .026, .020), (.094, nk.z - .33, .020, .015), (-.094, nk.z - .33, .020, .015), (0, zh + .085, .030, .024), (.094, nk.z - .10, .018, .012), (-.094, nk.z - .10, .018, .012)):
        y = fy(x, z) - .006; q = [Vector((x + a * w, y, z + e * h)) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [B.tube(q[i], q[(i + 1) % 4], .0035, None, 8) for i in range(4)]; B.tube(q[0].lerp(q[3], .5), q[1].lerp(q[2], .5), .003, None, 8)
    rigid(B.done(), "spine_02"); rd = M("P1_rip", (.62, .03, .02), .5).m; B = Batch(N_ + "_rip", rd, C); y = fy(.115, nk.z - .29) - .010; B.path([(.094, y, nk.z - .27), (.125, y - .004, nk.z - .28), (.128, y - .004, nk.z - .32), (.096, y, nk.z - .325)], .0055, 8); rigid(B.done(), "spine_02")
    pk = M("P1_pack", (.060, .068, .040), .85, Sheen_Weight=.2); pk.bump(pk.noise(30, 5, rest(pk), .6), .5, .006); B = Batch(N_ + "_pack", pk.m, C); yb = fy(0, nk.z - .22, 1); B.box((0, yb + .055, nk.z - .27), (.31, .13, .42)); B.box((0, yb + .125, nk.z - .33), (.24, .035, .22)); o = rigid(B.done(), "spine_02"); q = o.modifiers.new("b", 'BEVEL'); q.width = .030; q.segments = 4; o.modifiers.move(len(o.modifiers) - 1, 0)
    b.modifiers['coat'].show_viewport = True; [setattr(m, 'show_viewport', True) for m in b.modifiers if 'shoes' in (m.name + getattr(m, 'vertex_group', '')).lower()]
    bpy.context.view_layer.update()
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
if __name__ == "__main__":
    t0 = time.time(); build(); print("dressed", round(time.time() - t0, 1), flush=True); bpy.ops.file.pack_all(); pz = bpy.data.objects[N_ + "_rig"].data.bones["pelvis"].matrix_local.translation.z; banim.clips({N_: "chute seat fight tumble"}, "anim3"); f = dict(np.load(OUT + "anim3.npz")); f["P1_seatz"] = np.array([pz - bake.ZM]); np.savez(OUT + "anim3.npz", **f)
    if len(_a) > 3:
        bpy.data.collections[N_].hide_render = True; k = bpy.data.collections["A_P1"]; V = coll("SHOW")
        for i, r in enumerate((.35, math.pi + .4)): e = bpy.data.objects.new("e", None); V.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = k; e.location = (i * 1.15, 0, 0); e.rotation_euler.z = r
        setup_render(900, 900, 12, .5, cpu=2); sky(0, 1, 33, 203, 5.); look_cam((.57, -9, 1.3), (.57, 0, 1.12), 15); still(_a[3] + "/pilot.png"); print("done", time.time() - t0)
