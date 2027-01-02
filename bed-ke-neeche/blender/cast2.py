"""Cast: RIYA, MUMMY, CHOR (under the bed), SAAYA (hooded second man), GUARD."""
import base, people
from people import *
from people import _rco, _BVH
def plain_shirt(key, sh, tr): return lambda ctx: (wear(ctx, "shirt", texmat(ctx["N"]+"_shirt", shirt_tex(f"bed_{key}.png", sh, tr, "#15100d"), SHIRT+"male_casualsuit01_normal.png", .85, .25, nstr=1.2)), _rco(ctx))
def drape(ctx, name, path, width, col, border, pleats=5, off=.007):
    """a length of cloth laid over the kurta. path: ('f', x, z) front, ('t', x, y) over the shoulder, ('b', x, z) back"""
    from mathutils.bvhtree import BVHTree
    o = next(p for p in ctx["parts"] if p.name.endswith("_kurta")); T = [BVHTree.FromPolygons([q.matrix_world@Vector(v) for v in coords(q.data)], [f.vertices[:] for f in q.data.polygons]) for q in (o, ctx["body"])]
    def cast(m, a, b):
        O, d = {"f": (Vector((a, -1, b)), Vector((0, 1, 0))), "b": (Vector((a, 1, b)), Vector((0, -1, 0))), "t": (Vector((a, b, ctx["neck"][2]+.035)), Vector((0, 0, -1)))}[m]; hs = [h for h in (t.ray_cast(O, d) for t in T) if h[0] is not None]
        return (lambda h: h[0]-d*.0)(min(hs, key=lambda h: h[3])) if hs else None, -d
    K = 16; rows = []
    fine = []
    for i in range(len(path)-1):
        (m, a, b), (n, c, e) = path[i][:3], path[i+1][:3]; wa, wb = [(q[3] if len(q) > 3 else width) for q in path[i:i+2]]; N_ = 9
        fine += [(m, a+(c-a)*k/N_, b+(e-b)*k/N_, wa+(wb-wa)*k/N_) for k in range(N_)] if m == n else [(m, a, b, wa)]
    fine.append((*path[-1][:3], path[-1][3] if len(path[-1]) > 3 else width)); last = None
    for i, (m, a, b, wd) in enumerate(fine):
        j0, j1 = max(0, i-1), min(len(fine)-1, i+1); q0, q1 = fine[j0], fine[j1]; dx, dz = (q1[1]-q0[1], q1[2]-q0[2]) if q0[0] == q1[0] else (0, 1); L = math.hypot(dx, dz) or 1; px, pz = (-dz/L, dx/L) if m != "t" else (-1, 0)
        if m == "b": px, pz = -1, 0
        if m != "f" and a < 0: px = 1
        row = []
        for k in range(K+1):
            w = (k/K-.5)*wd; h, n = cast(m, a+px*w, b+pz*w); h = h if h is not None else (last[k][0] if last else Vector((a, 0, b))); row.append((h, n))
        last = row; rows.append([h+n*(off+.0045*(1+math.cos(k/K*pleats*2*math.pi))) for k, (h, n) in enumerate(row)])
    if path[-1][1] == 0: rows += [[Vector((-q.x, q.y, q.z)) for q in row] for row in rows[-2::-1]]
    for _ in range(9): rows = [[(rows[max(0, i-1)][k]+rows[i][k]*2+rows[min(len(rows)-1, i+1)][k])/4 for k in range(K+1)] for i in range(len(rows))]
    for nm, r0, r1, c in (("a", 1, K-1, col), ("b", 0, 1, border), ("c", K-1, K, border)):
        w = r1-r0+1; V = [r[k] for r in rows for k in range(r0, r1+1)]; solid(f"{name}_{nm}", V, [(i*w+k, i*w+k+1, (i+1)*w+k+1, (i+1)*w+k) for i in range(len(rows)-1) for k in range(w-1)], M.cloth(f"{ctx['N']}_{name}{nm[0]}", c, "cotton", rough=.8), ctx, .0025, "spine02")
def nath(ctx):
    nt, hs = ctx["nt"], ctx["sp"]["head"]; h = _BVH[ctx["body"].name].ray_cast(Vector((.0125*hs, -1, nt[2]-.001)), Vector((0, 1, 0)))[0]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0019, location=h+Vector((0, -.0006, 0)), segments=16, ring_count=10); o = bpy.context.object; o.data.materials.append(metal(ctx["N"]+"_gold", "#d9a441")); o.name = ctx["N"]+"_nath"; bone(ctx, o)
def mangalsutra(ctx):
    pts = neck_curve(ctx, .075); tube(ctx, "mangal", pts, .0017, M.simple(ctx["N"]+"_bead", (.012, .010, .010), .25), "spine01"); mid = Vector(pts[len(pts)//2])
    for sg in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062, location=mid+Vector((sg*.007, -.003, -.005)), segments=20, ring_count=10); b = bpy.context.object; b.scale = (1, .5, 1); b.data.materials.append(metal(ctx["N"]+"_gold", "#d9a441")); b.name = ctx["N"]+"_vati"; bpy.ops.object.shade_smooth(); bone(ctx, b, "spine01")
def riya_wardrobe(ctx): kurta(ctx, "#7c3f8f", "#54286a", "#e6c07a", "#c89bd0", leg_="#d9a441", vneck=.05); n = ctx["neck"]; drape(ctx, "dup", [("b", -.085, n[2]-.44), ("b", -.082, n[2]-.10), ("b", -.078, n[2]-.055, .07), ("t", -.073, n[1]+.060, .06), ("t", -.070, n[1]+.035, .05), ("t", -.070, n[1]+.008, .05), ("f", -.068, n[2]-.040, .05), ("f", -.050, n[2]-.120, .075), ("f", 0, n[2]-.165)], .085, "#e0a33a", "#a5322d", 4, .032); bangles(ctx, "#c8324a", 4); _rco(ctx)
def riya_groom(ctx): keep = people.tears; people.tears = lambda c: None; people.ladki_groom(ctx); people.tears = keep; bindi(ctx, "#8e1220", .0024); nath(ctx)
RIYA = dict(LADKI, name="Riya", skin="#b98a66", lip="#a8554c", iris="#3d2112", wardrobe=riya_wardrobe, groom=riya_groom, face={**LADKI["face"], "head/head-round": .45, "head/head-oval": .1, "cheek/l-cheek-volume-incr": .35, "nose/nose-width2-decr": .1, "chin/chin-width-decr": .15})
def bangles(ctx, glass="#1f7a4a", n=6):
    J = ctx["J"]; cols = [metal(ctx["N"]+"_gold", "#d9a441"), M.simple(ctx["N"]+"_bg", M.srgb(glass), .2)]
    for s, B_ in (("l", "L"), ("r", "R")):
        e, h = Vector(J[f"joint-{s}-elbow"]), Vector(J[f"joint-{s}-hand"]); d = (h-e).normalized()
        for i in range(n): bpy.ops.mesh.primitive_torus_add(major_radius=.0345, minor_radius=.0022, location=h-d*(.030+i*.0065), rotation=d.to_track_quat('Z', 'Y').to_euler(), major_segments=48, minor_segments=8); o = bpy.context.object; o.data.materials.append(cols[0 if i in (0, n-1) else 1]); o.name = f"{ctx['N']}_bangle"; bpy.ops.object.shade_smooth(); bone(ctx, o, "lowerarm02."+B_)
def mummy_wardrobe(ctx): kurta(ctx, "#1f5a4c", "#8a2b2f", "#e0b45a", "#5f9a80", leg_="#d8c7a4", vneck=.045, cuffback=-.125); n, hz = ctx["neck"], ctx["hipz"]; drape(ctx, "pallu", [("f", -.13, hz+.08, .22), ("f", -.06, hz+.19, .21), ("f", .03, n[2]-.20, .16), ("f", .078, n[2]-.07, .085), ("f", .082, n[2]-.045, .075), ("t", .084, n[1]+.010, .075), ("b", .084, n[2]-.05, .085), ("b", .09, n[2]-.40, .17)], .17, "#a8242e", "#e0a93f", 6, .017); mangalsutra(ctx); bangles(ctx); _rco(ctx)
def mummy_groom(ctx): bun_hair(ctx, part=.0001, bun=.040); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], .1); brows(ctx, hm, n=520, thick=.0042, length=.0095, arch=.5, rad=.00017); bindi(ctx, "#a3121e", .0048); nath(ctx); studs(ctx, metal(ctx["N"]+"_gold", "#d9a441"))
MUMMY = dict(CLERK, name="Mummy", macro=dict(gender=0.0, age=.66, muscle=.40, weight=.52, proportions=.60, height=.46, cupsize=.45, firmness=.5), skin="#a87a58", grey=.28, wardrobe=mummy_wardrobe, groom=mummy_groom)
def chor_groom(ctx): sp = ctx["sp"]; short_hair(ctx, n=34000, part=0, length=.034, side=.009, vol=.7, back=.8, recede=.5, hl=.052, wave=.15, seed=21, stick=.3); hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], 0); brows(ctx, hm, n=720, thick=.0070, length=.0115, arch=.15, tilt=.0014); facial_hair(ctx, "beard", hm, n=11000, length=.0045, rad=.00016)
CHOR = dict(AADMI, name="Chor", macro=dict(gender=1.0, age=.46, muscle=.62, weight=.48, proportions=.70, height=.62), wrinkle=0, skin="#8f6747", wardrobe=plain_shirt("chor", "#23262b", "#1a1b1f"), groom=chor_groom)
def hood(ctx):
    v, top, cen = head_frame(ctx); N = ctx["N"]; cl = M.cloth(N+"_hood", "#1d2024", "plain", rough=.95); c = Vector((0, cen[1]-.020, cen[2]-.030)); rx, ry, rz = .120, .172, .176; A, K = 56, 18; V = []
    for j in range(K+1):
        ph = math.radians(38+142*j/K)
        for i in range(A): t = 2*math.pi*i/A; w = 1+.010*math.sin(t*5+j*.7); V.append(c+Vector((math.sin(ph)*math.cos(t)*rx*w, -math.cos(ph)*ry, math.sin(ph)*math.sin(t)*rz*w*(1.12 if math.sin(t) < 0 else 1))))
    solid("hood", V, [(j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i) for j in range(K) for i in range(A)], cl, ctx, .006)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=c+Vector((0, .002, -.004)), segments=40, ring_count=20); o = bpy.context.object; o.scale = (rx*.90, ry*.90, rz*.94); m = M.simple(N+"_void", (.0015, .0015, .002), 1.); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0; o.data.materials.append(m); o.name = N+"_void"; bpy.ops.object.shade_smooth(); bone(ctx, o)
    n = ctx["neck"]; V = [Vector((math.sin(a)*r*1.12, n[1]+.012-math.cos(a)*r, n[2]+z)) for r, z in ((.078, .055), (.092, .030), (.112, -.002), (.120, -.024)) for a in [2*math.pi*i/48 for i in range(48)]]; solid("cowl", V, [(j*48+i, j*48+(i+1) % 48, (j+1)*48+(i+1) % 48, (j+1)*48+i) for j in range(3) for i in range(48)], cl, ctx, .008, "spine01")
SAAYA = dict(AADMI, name="Saaya", stubble=0, wardrobe=plain_shirt("saaya", "#1d2024", "#121316"), groom=hood)
def guard_wardrobe(ctx):
    from lib.sets import plane_img, imgmat
    from mathutils.bvhtree import BVHTree
    N = ctx["N"]; o = wear(ctx, "shirt", texmat(N+"_shirt", shirt_tex("bed_guard.png", "#7d9cc0", "#18223a", "#120d0a"), SHIRT+"male_casualsuit01_normal.png", .8, .2, nstr=1.2)); c = coords(o.data); T = BVHTree.FromPolygons([Vector(p) for p in c], [p.vertices[:] for p in o.data.polygons]); z = ctx["neck"][2]-.145
    hit = T.ray_cast(Vector((.085, -1, z)), Vector((0, 1, 0))); n = hit[1]+Vector((0, -1.2, 0)); n.z = 0; n.normalize(); q = plane_img(N+"_sec", hit[0]+n*.014, .086, .028, imgmat(N+"_sec", base.IMG("sec"), .1, .4)); q.rotation_euler[2] = math.atan2(n.x, -n.y); [k.objects.unlink(q) for k in list(q.users_collection)]; ctx["body"].users_collection[0].objects.link(q); bone(ctx, q, "spine02"); _rco(ctx)
def guard_groom(ctx):
    sp = ctx["sp"]; M.cloth(ctx["N"]+"_cap", "#18223a", "plain", rough=.8); M.cloth(ctx["N"]+"_capband", "#8a1c22", "plain"); short_hair(ctx, n=20000, part=.03, length=.026, side=.012, vol=.3, recede=.3, hl=.052, wave=.05); hm = M.hairmat(ctx["N"]+"_brow", "#8a847c", "#b5afa6", .7); brows(ctx, hm, n=560, thick=.0066, length=.013, arch=.3); facial_hair(ctx, "moustache", hm, n=6000, length=.0130, rad=.00020); peaked_cap(ctx)
GUARD = dict(INSPECTOR, name="Guard", macro=dict(gender=1.0, age=.80, muscle=.48, weight=.56, proportions=.60, height=.56), stars=0, wrinkle=.6, grey=.7, hair="#6e6962", hair_tip="#a8a29a", skin="#7d5a3e", wardrobe=guard_wardrobe, groom=guard_groom)
def kaidi_wardrobe(ctx):
    """lock-up uniform: off-white with dark stripes; the stripes are stored on the cloth so they move with it"""
    o = wear(ctx, "shirt", M.simple(ctx["N"]+"_tmp", (.5, .5, .5), .8)); me = o.data; a = me.attributes.new("sx", 'FLOAT', 'POINT'); hz = ctx["hipz"]; cs = coords(me); a.data.foreach_set("value", [abs(c[0]) if c[2] > hz+.04 or abs(c[0]) > .24 else abs(abs(c[0])-.10) for c in cs])
    m, nt, b = M.new(ctx["N"]+"_stripe"); at = M.N(nt, 'ShaderNodeAttribute'); at.attribute_name = "sx"; w = M.N(nt, 'ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = 1/.046; f = M.N(nt, 'ShaderNodeMath'); f.operation = 'FRACT'; r = M.N(nt, 'ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color = (*M.srgb("#ddd6c2")[:3], 1); r.color_ramp.elements[1].position = .64; r.color_ramp.elements[1].color = (*M.srgb("#2a3348")[:3], 1)
    nt.links.new(at.outputs['Fac'], w.inputs[0]); nt.links.new(w.outputs[0], f.inputs[0]); nt.links.new(f.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; me.materials.clear(); me.materials.append(m); _rco(ctx)
def kaidi_groom(kind):
    def g(ctx):
        sp = ctx["sp"]; hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], sp["grey"])
        if kind == "b": short_hair(ctx, n=15000, part=0, length=.012, side=.006, vol=.2, recede=.7, hl=.052, seed=5); facial_hair(ctx, "moustache", hm, n=5200, length=.0125, rad=.00019)
        else: short_hair(ctx, n=32000, part=.02, length=.050 if kind == "a" else .040, side=.022, vol=.9, back=.9, recede=.25, hl=.052, wave=.3, seed=31 if kind == "a" else 44, stick=.4); facial_hair(ctx, "beard", hm, n=9000 if kind == "a" else 14000, length=.0035 if kind == "a" else .012, rad=.00016)
        brows(ctx, hm, n=640, thick=.0066, length=.012, arch=.3)
    return g
KA = dict(people.CONSTABLE, name="Kaidia", macro=dict(gender=1.0, age=.45, muscle=.48, weight=.38, proportions=.66, height=.60), skin="#85603f", wardrobe=kaidi_wardrobe, groom=kaidi_groom("a"))
KB = dict(people.INSPECTOR, name="Kaidib", macro=dict(gender=1.0, age=.58, muscle=.55, weight=.78, proportions=.45, height=.50), face={"head/head-round": .7, "cheek/l-cheek-volume-incr": .5, "nose/nose-scale-horiz-incr": .4, "neck/neck-scale-horiz-incr": .5}, skin="#6f4c33", wrinkle=.1, grey=0, stars=0, wardrobe=kaidi_wardrobe, groom=kaidi_groom("b"))
KC = dict(people.INSPECTOR, name="Kaidic", macro=dict(gender=1.0, age=.82, muscle=.42, weight=.40, proportions=.60, height=.56), face={"head/head-oval": .5, "nose/nose-hump-incr": .4, "cheek/l-cheek-bones-incr": .5}, skin="#936b4b", wrinkle=.6, grey=.7, hair="#6e6962", hair_tip="#a8a29a", stars=0, wardrobe=kaidi_wardrobe, groom=kaidi_groom("c"))
people.CAST.update(KAIDIA=KA, KAIDIB=KB, KAIDIC=KC, RIYA=RIYA, MUMMY=MUMMY, CHOR=CHOR, SAAYA=SAAYA, GUARD=GUARD, INSPECTOR=people.INSPECTOR, CONSTABLE=people.CONSTABLE)
