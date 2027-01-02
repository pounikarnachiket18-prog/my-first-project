"""Cast of RAAT 12:10. Original faces, own uniform (blue shirt, red cap, PIZZA 24 badge)."""
import base
from lib.cast import *
from lib.cast import _rco, _BVH
NAVY, RED, WHITE = "#12377c", "#a30f1c", "#f2efe8"
def uniform_wardrobe(ctx):
    N = ctx["N"]; o = wear(ctx, "shirt", texmat(N+"_uni", shirt_tex("raat_uniform.png", NAVY, "#20242c", "#15110e"), SHIRT+"male_casualsuit01_normal.png", .8, .2, nstr=1.1))
    from mathutils.bvhtree import BVHTree
    c = coords(o.data); T = BVHTree.FromPolygons([Vector(p) for p in c], [p.vertices[:] for p in o.data.polygons]); zc = ctx["neck"][2]-.145
    def plate(nm, x, z_, w, h, mat, d=.0025):
        hit = T.ray_cast(Vector((x, -1, z_)), Vector((0, 1, 0))); p, n = hit[0], hit[1]+Vector((0, -1.2, 0)); n.z = 0; n.normalize(); t = Vector((-n.y, n.x, 0)); u = Vector((0, 0, 1)); q = p+n*.004
        solid(nm, [q+t*a*w+u*b*h+n*e for e in (0, d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, ctx, None, "spine02", .0006, False)
    if ctx["sp"].get("badge"):      # only the stolen uniform carries Rohan's name badge
        from lib.sets import plane_img, imgmat
        plate("badge_w", .085, zc, .037, .0182, M.simple(N+"_bw", M.srgb(WHITE), .4), .0125); hit = T.ray_cast(Vector((.085, -1, zc)), Vector((0, 1, 0))); n = hit[1]+Vector((0, -1.2, 0)); n.z = 0; n.normalize()
        o = plane_img(N+"_badge", hit[0]+n*.0172, .072, .0348, imgmat(N+"_badge", base.IMG("badge"), .12, .4)); o.rotation_euler[2] = math.atan2(n.x, -n.y); [q.objects.unlink(o) for q in list(o.users_collection)]; ctx["body"].users_collection[0].objects.link(o); bone(ctx, o, "spine02")
    _rco(ctx)
def baseball_cap(ctx):
    v, top, cen = head_frame(ctx); hs, N, e = ctx["sp"]["head"], ctx["N"], ctx["eyeL"]; red = M.cloth(N+"_cap", RED, "plain", rough=.8); blue = M.cloth(N+"_brim", NAVY, "plain", rough=.75); wh = M.simple(N+"_capw", M.srgb(WHITE), .6)
    z0 = e[2]+.057*hs; q = v[(v[:,2] > z0-.004) & (v[:,2] < z0+.018)]; rx = np.abs(q[:,0]).max()+.010; y0, y1 = q[:,1].min()-.008, q[:,1].max()+.011; cy, ry = (y0+y1)/2, (y1-y0)/2; H = top-z0+.016; A = 72; T = Matrix.Translation((0, cy, z0))@Matrix.Rotation(math.radians(-3), 4, 'X')
    pr = [(1.0, -.004)]+[(math.cos(a)**.62, H*math.sin(a)) for a in np.linspace(.02, math.pi/2-.03, 16)]+[(.01, H)]
    V = [T@Vector((math.sin(2*math.pi*i/A)*rx*k, -math.cos(2*math.pi*i/A)*ry*k, z+.006*math.cos(2*math.pi*i/A)*(1-z/H))) for k, z in pr for i in range(A)]
    solid("cap", V, [(j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i) for j in range(len(pr)-1) for i in range(A)], red, ctx, .002)
    for s in range(6):      # panel seams
        t = 2*math.pi*(s+.5)/6; tube(ctx, f"seam{s}", [T@Vector((math.sin(t)*rx*(k+.004), -math.cos(t)*ry*(k+.004), z+.0022)) for k, z in pr[1:]], .0007, red)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.007, location=T@Vector((0, 0, H+.003)), segments=20, ring_count=10); b = bpy.context.object; b.scale = (1, 1, .5); b.data.materials.append(blue); b.name = N+"_button"; bone(ctx, b)
    V = []; K = 30
    for j in range(9):
        s = j/8
        for i in range(K+1): t = (i/K-.5)*2.0; r = 1.0+.62*s*max(0, math.cos(t*.80))**.75; V.append(T@Vector((math.sin(t)*rx*(1+(r-1)*.55), -math.cos(t)*ry*r, (.006-.014*s-.022*s*(math.sin(t)**2))*hs)))
    solid("brim", V, [(j*(K+1)+i, j*(K+1)+i+1, (j+1)*(K+1)+i+1, (j+1)*(K+1)+i) for j in range(8) for i in range(K)], blue, ctx, .0028)
    # front patch: white tile with a red pizza slice
    def on(x, z): a = math.asin(max(-1, min(1, z/H))); k = math.cos(a)**.62; t = math.asin(max(-1, min(1, x/(rx*k)))); return T@Vector((x, -math.cos(t)*ry*k-.0035, z))
    G = 10; w, h, zc = .024*hs, .017*hs, .036*hs; V = [on(-w+2*w*i/G, zc-h+2*h*j/G) for j in range(G+1) for i in range(G+1)]; solid("patch", V, [(j*(G+1)+i, j*(G+1)+i+1, (j+1)*(G+1)+i+1, (j+1)*(G+1)+i) for j in range(G) for i in range(G)], wh, ctx, .0012)
    f = Vector((0, -.0022, 0)); tri = [on(-.013*hs, zc+.009*hs)+f, on(.013*hs, zc+.009*hs)+f, on(0, zc-.013*hs)+f]; solid("slice", tri, [(0, 2, 1)], M.simple(N+"_sl", M.srgb("#e9a21c"), .5), ctx, .0012, smooth=False)
    for x, z in ((-.005, .005), (.005, .004), (0, -.003)): p = on(x*hs, zc+z*hs)+f*1.9; bpy.ops.mesh.primitive_cylinder_add(radius=.0026*hs, depth=.0012, location=p, rotation=(math.pi/2, 0, 0)); b = bpy.context.object; b.data.materials.append(M.simple(N+"_pep", M.srgb(RED), .5)); b.name = N+"_pep"; bone(ctx, b)
def rider_groom(ctx, tache=False):
    sp = ctx["sp"]; short_hair(ctx, n=20000, part=.02, length=.026, side=.013, vol=.3, recede=.1, hl=.052, wave=.05); hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], 0); brows(ctx, hm, n=520, thick=.0056, length=.0105, arch=.40)
    if tache: facial_hair(ctx, "moustache", hm, n=3600, length=.0085, rad=.00018)
    baseball_cap(ctx)
RIDER = dict(HUSBAND, name="Rider", macro=dict(gender=1.0, age=.40, muscle=.50, weight=.44, proportions=.78, height=.56), head=1.10, eye=1.15, stubble=.12, skin="#a9795a", lip="#93574a", iris="#4a2816",
    face={"head/head-oval": .50, "cheek/l-cheek-volume-incr": .15, "nose/nose-width2-decr": .2, "nose/nose-scale-vert-incr": .10, "nose/nose-point-width-decr": .2, "eyes/l-eye-height2-incr": .25, "eyes/l-eye-bag-decr": .6, "chin/chin-width-decr": .15, "mouth/mouth-lowerlip-volume-incr": .15, "eyebrows/eyebrows-trans-up": .1}, wardrobe=uniform_wardrobe, groom=rider_groom)
OFFICER = dict(CONSTABLE, name="Officer", wardrobe=uniform_wardrobe, groom=lambda c: rider_groom(c, True))
def aadmi_wardrobe(ctx): N = ctx["N"]; wear(ctx, "shirt", texmat(N+"_shirt", shirt_tex("raat_aadmi.png", "#4a1f22", "#1d1b1c", "#120d0a"), SHIRT+"male_casualsuit01_normal.png", .75, .25, nstr=1.3)); _rco(ctx)
def aadmi_groom(ctx):
    sp = ctx["sp"]; short_hair(ctx, n=36000, part=0, length=.040, side=.010, vol=.9, back=1.0, recede=.75, hl=.054, wave=.10, seed=12, stick=.3); hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], .05); brows(ctx, hm, n=720, thick=.0078, length=.0125, arch=.18, tilt=.0018); facial_hair(ctx, "moustache", hm, n=6500, length=.0120, rad=.00020)
AADMI = dict(HUSBAND, name="Aadmi", macro=dict(gender=1.0, age=.62, muscle=.70, weight=.60, proportions=.62, height=.66), head=1.08, eye=1.04, skin="#87603f", stubble=.75, wrinkle=.25, lip="#6e3c33", iris="#2a180d",
    face={"head/head-square": .55, "chin/chin-width-incr": .40, "chin/chin-bones-incr": .35, "cheek/l-cheek-bones-incr": .40, "nose/nose-scale-horiz-incr": .30, "nose/nose-width3-incr": .30, "nose/nose-hump-incr": .30, "eyebrows/eyebrows-trans-down": .55, "eyebrows/eyebrows-angle-down": .35, "eyes/l-eye-height2-decr": .25, "neck/neck-scale-horiz-incr": .5}, wardrobe=aadmi_wardrobe, groom=aadmi_groom)
def nakli_groom(ctx):
    sp = ctx["sp"]; rider_groom(ctx); facial_hair(ctx, "moustache", M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], 0), n=5200, length=.0100, rad=.00019)
NAKLI = dict(AADMI, name="Nakli", badge=1, wardrobe=uniform_wardrobe, groom=nakli_groom)
def ladki_wardrobe(ctx): kurta(ctx, "#b8687a", "#8d3f55", "#ecd2c4", "#e2b3b8", leg_="#5d5470", vneck=.055); _rco(ctx)
def strands(ctx, name, P, r, mat):
    """free hair: P (k, steps, 3)"""
    k, S = P.shape[:2]; cu = bpy.data.hair_curves.new(name); cu.add_curves([S]*k); cu.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); ra = cu.attributes.get("radius") or cu.attributes.new("radius", 'FLOAT', 'POINT'); ra.data.foreach_set("value", np.tile(r*np.linspace(1.1, .45, S), k).astype(np.float32)); cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); ctx["body"].users_collection[0].objects.link(o); bone(ctx, o)
def tears(ctx):
    """wet streaks under both eyes"""
    e, hs = ctx["eyeL"], ctx["sp"]["head"]; m = M.simple(ctx["N"]+"_tear", (.95, .97, 1.), .05); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = .30; b.inputs["Specular IOR Level"].default_value = 1.; b.inputs["Coat Weight"].default_value = 1.; m.surface_render_method = "BLENDED"; bv = _BVH[ctx["body"].name]
    for sg, L, x0 in ((1, .046, 1.02), (-1, .034, 1.10)):
        pts = []
        for i in range(12): t = i/11; h = bv.ray_cast(Vector((sg*(e[0]*x0+.004*math.sin(t*2.4)*hs), -1, e[2]-(.0165+L*t)*hs)), Vector((0, 1, 0))); pts.append(h[0]+h[1]*.0001)
        tube(ctx, f"tear{sg}", pts, .0010, m); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0019, location=pts[-1], segments=16, ring_count=10); d = bpy.context.object; d.scale = (1, .7, 1.4); d.data.materials.append(m); d.name = ctx["N"]+"_drop"; bpy.ops.object.shade_smooth(); bone(ctx, d)
def ladki_groom(ctx):
    tears(ctx)
    bun_hair(ctx, part=.020, bun=.020, seed=11); sp, N = ctx["sp"], ctx["N"]; hs = sp["head"]; v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hm = M.hairmat(N+"_brow", sp["hair"], sp["hair"], 0); mat = M.hairmat(N+"_hair", sp["hair"], sp["hair_tip"], 0); brows(ctx, hm, n=640, thick=.0036, length=.0078, arch=.62, rad=.00018, lift=.001); studs(ctx, metal(N+"_sil", "#cfcac0"), False)
    rng = np.random.default_rng(4); S = 22; t = np.linspace(0, 1, S)
    # loose locks that fell out of the tie, framing the face
    for sg, off, L, k in ((1, 0, .165, 420), (-1, .004, .150, 380), (1, .010, .115, 200), (-1, .013, .10, 180)):
        hit = _BVH[ctx["body"].name].ray_cast(Vector((sg*.058*hs, -1, e[2]+(.047-off)*hs)), Vector((0, 1, 0)))[0]; r0 = np.array(hit); a = rng.normal(size=(k, 1, 3))*np.array([.0022, .0030, .0022]); wave = .0045*np.sin(t*7+off*200)
        c = np.stack([r0[0]+sg*(.010*np.sin(t*2.6)+.013*t+wave), r0[1]+.030*t-.004*np.sin(t*3), r0[2]-L*t**1.12], -1); strands(ctx, f"{N}_lock{sg}{k}", c[None]+a*(.35+1.5*t[None, :, None]*(1-.55*t[None, :, None]))+rng.normal(size=(k, 1, 3))*.0006, .00021, mat)
    # low ponytail
    x, y, z = v.T; bk = v[(np.abs(x) < .01) & (z < e[2]-.005*hs) & (z > e[2]-.035*hs), 1].max(); k = 9000; S = 26; t = np.linspace(0, 1, S); c = np.stack([.020*np.sin(t*2.2), bk+.040*hs+.050*np.sin(t*2.0)-.020*t, e[2]-.035*hs-.31*t], -1); th = rng.random(k)*6.283; rr = np.sqrt(rng.random(k)); w = .024*np.sin(np.pi*np.clip(t*.80+.16, 0, 1))
    strands(ctx, N+"_pony", c[None]+np.stack([np.cos(th)*rr, np.sin(th)*rr*.8, 0*th], -1)[:, None]*w[None, :, None]+.003*np.sin(t*9+th[:, None])[..., None]*np.array([1, .4, 0]), .00022, mat)
LADKI = dict(WOMAN, name="Ladki", macro=dict(gender=0.0, age=.40, muscle=.42, weight=.43, proportions=.80, height=.50, cupsize=.36, firmness=.6), head=1.11, eye=1.20, skin="#c69a78", blush="#bd5f4c", blush_amt=.40, lip="#b05c52", lip_amt=.55, iris="#5a3118", hair="#120a08", hair_tip="#2c1a12",
    face={**FEM, "head/head-oval": .35, "head/head-round": .2, "cheek/l-cheek-bones-incr": .25, "cheek/l-cheek-volume-incr": .15, "nose/nose-scale-vert-incr": 0, "nose/nose-point-up": .15, "eyes/l-eye-height2-incr": .45, "chin/chin-width-decr": .35}, wardrobe=ladki_wardrobe, groom=ladki_groom)
CAST = dict(RIDER=RIDER, OFFICER=OFFICER, AADMI=AADMI, NAKLI=NAKLI, LADKI=LADKI)
