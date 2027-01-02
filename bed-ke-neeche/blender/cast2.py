"""Cast: RIYA, MUMMY, CHOR (under the bed), SAAYA (hooded second man), GUARD."""
import base, people
from people import *
from people import _rco, _BVH
def plain_shirt(key, sh, tr): return lambda ctx: (wear(ctx, "shirt", texmat(ctx["N"]+"_shirt", shirt_tex(f"bed_{key}.png", sh, tr, "#15100d"), SHIRT+"male_casualsuit01_normal.png", .85, .25, nstr=1.2)), _rco(ctx))
def riya_wardrobe(ctx): kurta(ctx, "#7c3f8f", "#54286a", "#e6c07a", "#c89bd0", leg_="#e4dac8", vneck=.05); _rco(ctx)
def riya_groom(ctx): keep = people.tears; people.tears = lambda c: None; people.ladki_groom(ctx); people.tears = keep
RIYA = dict(LADKI, name="Riya", skin="#b98a66", lip="#a8554c", iris="#3d2112", wardrobe=riya_wardrobe, groom=riya_groom, face={**LADKI["face"], "head/head-round": .45, "head/head-oval": .1, "cheek/l-cheek-volume-incr": .35, "nose/nose-width2-decr": .1, "chin/chin-width-decr": .15})
def bangles(ctx):
    J = ctx["J"]; cols = [metal(ctx["N"]+"_gold", "#d9a441"), M.simple(ctx["N"]+"_bg", M.srgb("#1f7a4a"), .2)]
    for s, B_ in (("l", "L"), ("r", "R")):
        e, h = Vector(J[f"joint-{s}-elbow"]), Vector(J[f"joint-{s}-hand"]); d = (h-e).normalized()
        for i in range(6): bpy.ops.mesh.primitive_torus_add(major_radius=.0345, minor_radius=.0022, location=h-d*(.030+i*.0065), rotation=d.to_track_quat('Z', 'Y').to_euler(), major_segments=48, minor_segments=8); o = bpy.context.object; o.data.materials.append(cols[0 if i in (0, 5) else 1]); o.name = f"{ctx['N']}_bangle"; bpy.ops.object.shade_smooth(); bone(ctx, o, "lowerarm02."+B_)
def mummy_wardrobe(ctx): kurta(ctx, "#8a2b2f", "#5f1a22", "#e0b45a", "#c9805f", leg_="#d8c7a4", vneck=.045, cuffback=-.125); bangles(ctx); _rco(ctx)
def mummy_groom(ctx): bun_hair(ctx, part=.0001, bun=.040); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], .1); brows(ctx, hm, n=520, thick=.0042, length=.0095, arch=.5, rad=.00017); bindi(ctx, "#a3121e", .0042); studs(ctx, metal(ctx["N"]+"_gold", "#d9a441"))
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
people.CAST.update(RIYA=RIYA, MUMMY=MUMMY, CHOR=CHOR, SAAYA=SAAYA, GUARD=GUARD)
