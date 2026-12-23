"""Indian courtroom and Indian home. Metres; characters face -Y when seated."""
import bpy, math, os, random
from mathutils import Vector, Matrix
from . import materials as M
A = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets"))
FD = "/usr/share/fonts"
def link(o): bpy.context.scene.collection.objects.link(o); return o
def pbr(name, tex, scale=1., tint=None, rough=None, sat=1., coat=0, nstr=.6, rot=False):
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,)*3
    if rot: mp.inputs['Rotation'].default_value = (0, math.pi/2, 0) if rot is True else rot
    L.new(tc.outputs['Object'], mp.inputs[0]); v = mp.outputs[0]
    def im(sfx, non):
        p = f"{A}/textures/{tex}_{sfx}.jpg"
        if not os.path.exists(p): return None
        i = M.N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); i.projection = 'BOX'; i.projection_blend = .2
        if non: i.image.colorspace_settings.name = 'Non-Color'
        L.new(v, i.inputs[0]); return i.outputs[0]
    c = im("col", 0)
    if tint: c = M.mix(nt, c, M.srgb(tint), 1.0, 'MULTIPLY')
    L.new(c, b.inputs['Base Color']); r = im("rough", 1)
    if rough is not None: b.inputs['Roughness'].default_value = rough
    elif r: L.new(r, b.inputs['Roughness'])
    n = im("nor", 1)
    if n: k = M.N(nt, 'ShaderNodeNormalMap'); k.inputs[0].default_value = nstr; L.new(n, k.inputs[1]); L.new(k.outputs[0], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .25; return m
def emis(name, col, s): m, nt, b = M.new(name); 
def glow(name, col, s):
    m, nt, b = M.new(name)
    if nt: b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = s
    return m
def box(n, c, s, mat, bev=.004, rz=0, rx=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = n; o.data.transform(Matrix.Diagonal((*s, 1))); o.rotation_euler = (rx, 0, rz); o.data.materials.append(mat)
    if bev: b = o.modifiers.new("b", 'BEVEL'); b.width = min(bev, min(s)*.45); b.segments = 2; b.harden_normals = True; o.data.polygons.foreach_set("use_smooth", [True]*len(o.data.polygons))
    return o
def cyl(n, c, r, h, mat, r2=None, seg=40, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=h, vertices=seg, location=c, rotation=rot); o = bpy.context.object; o.name = n; o.data.materials.append(mat); b = o.modifiers.new("b", 'BEVEL'); b.width = min(.002, h*.2); b.segments = 2; o.data.polygons.foreach_set("use_smooth", [True]*len(o.data.polygons)); o.modifiers.new("w", 'WEIGHTED_NORMAL'); return o
def lathe(n, c, prof, mat, seg=48):
    V = [(r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z) for r, z in prof for i in range(seg)]; F = [(j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i) for j in range(len(prof)-1) for i in range(seg)]
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True]*len(F)); o = link(bpy.data.objects.new(n, me)); o.location = c; return o
def text(n, s, c, size, mat, rot=(math.pi/2, 0, 0), ext=.006, font=None, align='CENTER'):
    cu = bpy.data.curves.new(n, 'FONT'); cu.body = s; cu.size = size; cu.extrude = ext; cu.bevel_depth = ext*.15; cu.align_x = align; cu.align_y = 'CENTER'
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.materials.append(mat); o = link(bpy.data.objects.new(n, cu)); o.location = c; o.rotation_euler = rot; return o
def model(n, loc, rz=0, scale=1., pick=None):
    p = f"{A}/models/{n}/{n}.blend"; before = set(bpy.data.objects)
    with bpy.data.libraries.load(p) as (a, b): b.objects = list(a.objects)
    obs = [o for o in bpy.data.objects if o not in before]; e = link(bpy.data.objects.new(n, None))
    for o in obs:
        if o.type not in ('MESH', 'EMPTY') or "LOD" in o.name.upper() and "LOD0" not in o.name.upper() or pick and not pick(o): bpy.data.objects.remove(o); continue
        link(o)
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler[2] = rz; e.scale = (scale,)*3; return e
def pistol(M4):
    e = model("service_pistol", (0, 0, 0), 0, 1., lambda o: o.name.split(".")[0].endswith("_a")); e.name = "TMP_pistol"
    for o in e.children_recursive: o.name = "TMP_"+o.name
    e.rotation_mode = 'QUATERNION'; e.matrix_world = M4@Matrix.Translation((.022, 0, -.004)); return e
def area(n, loc, tgt, size, pw, col, sy=None, spec=True):
    l = bpy.data.lights.new(n, 'AREA'); l.size = size; l.energy = pw; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new(n, l)); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = spec; return o
def plane_img(n, c, w, h, mat, rot=(math.pi/2, 0, 0)):
    me = bpy.data.meshes.new(n); me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(mat); o = link(bpy.data.objects.new(n, me)); o.location = c; o.rotation_euler = rot; return o
def imgmat(name, path, emit=0., rough=.8):
    m, nt, b = M.new(name)
    if not nt: return m
    i = M.N(nt, 'ShaderNodeTexImage'); i.name = "IMG"; i.extension = 'EXTEND'; i.image = bpy.data.images.load(path, check_existing=True) if path and os.path.exists(path) else None; nt.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emit: nt.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit; nt.links.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (.01, .01, .01, 1)
    return m
BK = ["#6e1f1f", "#7a2a20", "#25402f", "#1f3350", "#8a6a3c", "#4a2618", "#5e1d28", "#a08152", "#2b2f3a"]
def bookcase(x, y, z, w, h, shelves, wood, seed=0, face=-1, d=.30):
    """law-report volumes with gilt bands; one mesh per colour"""
    rnd = random.Random(seed); t = .03
    for sx in (-1, 1): box("bc_side", (x+sx*(w/2-t/2), y, z+h/2), (t, d, h), wood)
    box("bc_back", (x, y-face*(d/2-.008), z+h/2), (w, .015, h), wood, 0); box("bc_top", (x, y+face*.01, z+h+.02), (w+.06, d+.05, .05), wood, .012); box("bc_base", (x, y+face*.01, z+.04), (w+.03, d+.03, .08), wood, .008); G = {}
    for k in range(shelves):
        z0 = z+.08+k*(h-.08)/shelves; sh = (h-.08)/shelves; box("bc_shelf", (x, y, z0+.012), (w-2*t, d-.02, .024), wood); q = x-w/2+t+.01; run = 0
        while q < x+w/2-t-.05:
            if run <= 0: run = rnd.randint(4, 11); col = rnd.randrange(len(BK)); bh = sh*rnd.uniform(.68, .86); bw = rnd.uniform(.030, .050); dd = rnd.uniform(.17, .21)
            if rnd.random() < .03: q += .05
            G.setdefault(col, []).append((q+bw/2, y+face*(d/2-dd/2-.03+rnd.uniform(-.006, .006)), z0+.024+bh/2, bw*.95, dd, bh)); q += bw+.001; run -= 1
    for col, L in G.items():
        V, F, gv, gf = [], [], [], []
        for cx, cy, cz, sx, sy, sz in L:
            i = len(V); V += [(cx+a*sx/2*(1 if b*face < 0 else .86), cy+b*sy/2, cz+c*sz/2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]+[(cx, cy+face*(sy/2+.006), cz-sz/2), (cx, cy+face*(sy/2+.006), cz+sz/2)]
            f = 2 if face > 0 else 0; g = 4; F += [(i+a, i+b, i+c, i+e) for a, b, c, e in ((0, 1, 3, 2), (4, 6, 7, 5), (1, 5, 7, 3), (0, 2, 6, 4))]+[(i+f, i+8, i+9, i+f+1), (i+8, i+f+g, i+f+g+1, i+9), (i+(2-f), i+(2-f)+1, i+(2-f)+5, i+(2-f)+4)]
            for fr in (.16, .30, .80): j = len(gv); yy = cy+face*(sy/2+.0072); zz = cz-sz/2+sz*fr; gv += [(cx-sx*.36, yy-face*.004, zz), (cx, yy, zz), (cx, yy, zz+.004), (cx-sx*.36, yy-face*.004, zz+.004), (cx+sx*.36, yy-face*.004, zz), (cx+sx*.36, yy-face*.004, zz+.004)]; gf += [(j, j+1, j+2, j+3), (j+1, j+4, j+5, j+2)]
        for nm, v, f, mt in (("books", V, F, book_mat(col)), ("gilt", gv, gf, M.simple("gilt", M.srgb("#c9a04a"), .35, .9))): me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); me.materials.append(mt); link(bpy.data.objects.new(nm, me))
def book_mat(i):
    m, nt, b = M.new(f"book{i}")
    if nt: c = M.srgb(BK[i]); n = M.noise(nt, 30, 4, M.N(nt, 'ShaderNodeTexCoord').outputs['Object']); nt.links.new(M.mix(nt, c, tuple(q*.55 for q in c), n.outputs[0]), b.inputs['Base Color']); g = M.noise(nt, 500, 2, None); nt.links.new(M.bump(nt, g.outputs[0], .2, .001), b.inputs['Normal']); b.inputs['Roughness'].default_value = .55
    return m
def scales(c, r, gold):
    """scales-of-justice medallion (deliberately not the State Emblem, whose use is restricted by law)"""
    x, y, z = c; o = cyl("medallion", c, r, .04, pbr("rosewood", "rosewood_veneer1", 1.4, "#c9a08a", .4), rot=(math.pi/2, 0, 0), seg=96)
    for q, w in ((r, .022), (r*.90, .007)): bpy.ops.mesh.primitive_torus_add(major_radius=q, minor_radius=w, location=(x, y-.022, z), rotation=(math.pi/2, 0, 0), major_segments=96, minor_segments=12); t = bpy.context.object; t.data.materials.append(gold); bpy.ops.object.shade_smooth()
    f = y-.034; box("sc_post", (x, f, z-.02*r), (.045*r, .02, 1.05*r), gold); box("sc_base", (x, f, z-.56*r), (.46*r, .025, .07*r), gold); box("sc_base2", (x, f, z-.49*r), (.26*r, .024, .06*r), gold); cyl("sc_top", (x, f, z+.55*r), .055*r, .03, gold, rot=(math.pi/2, 0, 0)); box("sc_beam", (x, f, z+.40*r), (1.14*r, .02, .045*r), gold, .01)
    for s in (-1, 1):
        px = x+s*.54*r
        for q in (-1, 1): L = math.hypot(.17*r, .52*r); box("sc_ch", (px+q*.085*r, f, z+.13*r), (.012*r, .008, L), gold, 0).rotation_euler[1] = -q*math.atan2(.17*r, .52*r)
        V = [(px+.21*r*math.cos(a), f+d, z-.14*r+.15*r*math.sin(a)) for d in (-.012, .012) for a in [math.pi+math.pi*i/16 for i in range(17)]]; me = bpy.data.meshes.new("pan"); me.from_pydata(V, [], [tuple(range(17)), tuple(range(33, 16, -1))]+[(i, i+17, i+18, i+1) for i in range(16)]+[(0, 16, 33, 17)]); me.materials.append(gold); link(bpy.data.objects.new("pan", me))
def monitor(n, x, y, z, rz, path, w=.40, h=.52):
    """portrait video-conference monitor; screen faces +Y before rotation"""
    blk = M.simple("mon_plastic", (.012, .012, .014), .42); R = Matrix.Translation((x, y, z))@Matrix.Rotation(rz, 4, 'Z'); obs = [box(n+"_body", (0, 0, h/2+.12), (w+.030, .028, h+.034), blk, .008), box(n+"_neck", (0, -.03, .10), (.07, .025, .22), blk), box(n+"_foot", (0, -.02, .008), (.25, .18, .016), blk, .006)]
    obs.append(plane_img(n+"_screen", (0, .0148, h/2+.12), w, h, imgmat(n+"_img", path, 1.15, .25), (math.pi/2, 0, math.pi))); obs.append(cyl(n+"_cam", (0, .0145, h+.1285), .004, .003, M.simple("lens", (.03, .04, .06), .1), rot=(math.pi/2, 0, 0)))
    for o in obs: bpy.context.view_layer.update(); o.matrix_world = R@o.matrix_world
    return obs
def paper(n, c, w, h, path, rz=0, rx=0): return plane_img(n, c, w, h, imgmat(n+"_m", path, 0, .85), (rx, 0, rz))
def file_stack(x, y, z, n=5, rz=0, seed=1):
    r = random.Random(seed); tape = M.simple("redtape", M.srgb("#a81f24"), .7); pp = M.simple("pages", (.72, .67, .56), .95); cz = z
    for i in range(n):
        h = r.uniform(.018, .040); cov = M.simple(f"filecov{i%3}", M.srgb(["#b08a55", "#9a7a4e", "#c0a06a"][i % 3]), .9); a = rz+r.uniform(-.12, .12); dx, dy = r.uniform(-.015, .015), r.uniform(-.015, .015)
        box("fpages", (x+dx, y+dy, cz+h/2), (.225, .315, h-.004), pp, .001, a); [box("fcov", (x+dx, y+dy, cz+q), (.24, .335, .002), cov, 0, a) for q in (.001, h-.001)]; [box("ftape", (x+dx, y+dy, cz+h/2), (.244, .010, h+.003), tape, 0, a+q) for q in (0,)]; box("ftape2", (x+dx, y+dy, cz+h/2), (.010, .339, h+.003), tape, 0, a); cz += h+.002
def desk_lamp(x, y, z, brass, on=1):
    lathe("lamp", (x, y, z), [(0, 0), (.075, 0), (.078, .012), (.03, .022), (.012, .04), (.018, .10), (.010, .16), (.010, .30)], brass); lathe("shade", (x, y, z+.27), [(.135, 0), (.085, .17)], glow("shade_glow", (1., .78, .50), 1.6*on))
    l = bpy.data.lights.new("lampl", 'POINT'); l.energy = 5*on; l.color = (1, .72, .42); l.shadow_soft_size = .05; o = link(bpy.data.objects.new("lampl", l)); o.location = (x, y, z+.32)
def chair(x, y, rz, wood, lea, hb=.86, w=.62):
    """high-backed court chair, seat top .47; faces -Y"""
    P = Matrix.Translation((x, y, 0))@Matrix.Rotation(rz, 4, 'Z'); O = [box("ch_seat", (0, 0, .43), (w-.06, .52, .09), lea, .03), box("ch_back", (0, .30, .43+hb/2), (w-.08, .09, hb), lea, .035, 0, -.10), box("ch_frame", (0, .345, .43+hb/2+.01), (w, .04, hb+.05), wood, .012, 0, -.10), box("ch_crest", (0, .40, .43+hb+.055), (w+.03, .06, .07), wood, .02, 0, -.10)]
    for s in (-1, 1): O += [box("ch_arm", (s*(w/2-.0), .02, .66), (.06, .50, .035), wood, .012), box("ch_armp", (s*(w/2-.0), -.20, .52), (.04, .04, .28), wood), box("ch_leg", (s*(w/2-.04), -.22, .20), (.05, .05, .40), wood), box("ch_leg", (s*(w/2-.04), .26, .20), (.05, .05, .40), wood)]
    for i in range(3):
        for j in range(int((hb-.16)/.14)): O.append(cyl("tuft", ((i-1)*.15, .243+(.16+j*.14)*.10, .56+j*.14), .010, .008, lea, rot=(math.pi/2, 0, 0), seg=16))
    for o in O: bpy.context.view_layer.update(); o.matrix_world = P@o.matrix_world
def world(c, s): w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (*c, 1); w.node_tree.nodes["Background"].inputs[1].default_value = s

DEVA = next((os.path.join(r, f) for r, _, fs in os.walk(FD) for f in fs if "Devanagari" in f and "Bold" in f), None)
BENCH = .78
def courtroom(img):
    teak = pbr("teak", "teak_veneer", 1.0, "#e2b48e", .42, coat=.25); teakd = pbr("teakd", "walnut_veneer", 1.2, "#cfa285", .45, coat=.2); wall = pbr("cwall", "painted_plaster_wall", .5, "#cfd6b8", .85); green = pbr("cdado", "painted_plaster_wall", .5, "#5f7a66", .7); lea = pbr("maroon", "leather_red_02", 2.2, "#b0584e", .5); brass = M.simple("brass", M.srgb("#c99a45"), .28, 1.); mat_ = pbr("deskmat", "brown_leather", 2.5, "#8a4a3c", .55); blk = M.simple("blk", (.015, .015, .017), .4); yb = 1.55
    box("floor", (0, -2, -.32), (12, 12, .04), pbr("terrazzo", "terrazzo_tiles", .5, "#d9c9b0", .30), 0); box("dais", (0, .3, -.15), (6.4, 3.4, .30), teakd, .01); box("carpet", (0, .3, .004), (5.6, 2.6, .012), pbr("carpet", "dirty_carpet", 1.2, "#8e3a34", .95), .004)
    box("wall_b", (0, yb+.1, 1.6), (12, .1, 4), wall, 0); box("dado_b", (0, yb+.045, .2), (12, .012, 1.3), green, 0); [box("wall_s", (s*4.6, -2, 1.6), (.1, 12, 4), wall, 0) for s in (-1, 1)]; [box("dado_s", (s*4.545, -2, .2), (.012, 12, 1.3), green, 0) for s in (-1, 1)]; box("wall_f", (0, -6.4, 1.6), (12, .1, 4), wall, 0); box("ceil", (0, -2, 3.62), (12, 12, .06), M.simple("ceil", M.srgb("#e9e2d2"), .95), 0)
    # judicial panel behind the bench: fluted teak, carved arch, medallion, court name
    [box("flute", (-.95+i*.0826, yb-.0, 1.18), (.055, .05, 2.36), teak, .016) for i in range(24)]; box("panelback", (0, yb+.02, 1.35), (2.06, .03, 2.9), teakd, 0)
    N = 40; ro, ri, zc = 1.24, 1.03, 2.02
    for k, (a, b, y0, y1, mt) in enumerate(((ro, ri, yb-.11, yb+.05, teak), (ri+.035, ri, yb-.13, yb-.10, brass))):
        pr = [(-1, 0)]+[(-math.cos(math.pi*i/N), math.sin(math.pi*i/N)*.86) for i in range(N+1)]+[(1, 0)]; V = []
        for j, (cx, sz) in enumerate(pr):
            zz = zc if 0 < j < len(pr)-1 else 0
            for r in (a, b):
                for y in (y0, y1): V.append((cx*r, y, zz+sz*r))
        F = [(4*j+p, 4*j+q, 4*j+4+q, 4*j+4+p) for j in range(len(pr)-1) for p, q in ((0, 1), (1, 3), (3, 2), (2, 0))]; me = bpy.data.meshes.new("arch"); me.from_pydata(V, [], F); me.materials.append(mt); link(bpy.data.objects.new("arch", me))
    scales((0, yb-.055, 2.42), .36, brass)
    sg = plane_img("court_sign", (0, yb-.040, 1.80), 1.50, .315, imgmat("sign_m", img("sign"), 0, .3)); nt = sg.data.materials[0].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = nt.nodes["IMG"]; [nt.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (*M.srgb("#d8a850"), 1); b.inputs['Metallic'].default_value = .35; b.inputs['Emission Color'].default_value = (*M.srgb('#d8a850'), 1); b.inputs['Emission Strength'].default_value = .18; nt.links.new(im.outputs[1], b.inputs['Alpha']); nt.links.new(M.bump(nt, im.outputs[1], .6, .004), b.inputs['Normal'])
    for i, x in enumerate((-2.02, 2.02)): bookcase(x, yb-.12, 0, 1.44, 2.75, 7, teak, i)
    [box("pil", (s*2.93, yb-.04, 1.65), (.22, .16, 3.5), teakd, .01) for s in (-1, 1)]; box("cornice", (0, yb-.06, 3.36), (9.2, .2, .16), teak, .03)
    # bench
    box("bench_top", (0, -.80, BENCH-.025), (4.3, .86, .05), pbr("benchtop", "teak_veneer", 1.7, "#c99a78", .40, coat=.25, rot=(0, 0, math.pi/2)), .014); box("bench_front", (0, -1.12, .25), (4.2, .05, 1.02), teakd, .006); [box("bfp", (x, -1.152, .30), (.60, .02, .70), teak, .012) for x in (-1.68, -1.01, -.34, .34, 1.01, 1.68)]; box("bench_rail", (0, -1.235, BENCH+.045), (4.34, .06, .09), teak, .018); [box("bench_side", (s*2.10, -.78, .35), (.05, .74, .78), teakd) for s in (-1, 1)]; box("skirting", (0, -1.16, -.24), (4.3, .06, .10), teak, .01)
    box("deskmat", (0, -.66, BENCH+.003), (.92, .46, .006), mat_, .003); box("deskmat2", (-1.08, -.66, BENCH+.003), (.66, .44, .006), mat_, .003)
    chair(0, .10, 0, teakd, lea, .92, .66); chair(-1.08, .10, 0, teakd, lea, .60, .54)
    monitor("MonW", .37, -.99, BENCH, .35, img("w")); monitor("MonH", .80, -.80, BENCH, .74, img("h"))
    desk_lamp(1.42, -.92, BENCH, brass); lathe("penstand", (-.60, -.98, BENCH), [(0, 0), (.032, 0), (.034, .085), (.029, .085), (.028, .01), (0, .01)], blk); [cyl("pen", (-.60+.012*math.cos(i*2), -.98+.012*math.sin(i*2), BENCH+.085), .0035, .14, M.simple(f"pen{i}", M.srgb(c), .4), rot=(.12*math.sin(i*2), .12*math.cos(i*2), 0), seg=12) for i, c in enumerate(("#1b3f9c", "#a81f24", "#111111", "#c79a45"))]
    file_stack(1.86, -.72, BENCH, 6, .1, 3); file_stack(-1.74, -.80, BENCH, 5, -.15, 8); file_stack(1.40, -.58, BENCH, 3, .3, 5)
    lathe("glass", (-.36, -.95, BENCH), [(.024, 0), (.032, .10), (.030, .10), (.0225, .006), (0, .006)], M.simple("steel", (.6, .6, .6), .2, 1.)); lathe("pweight", (-.52, -.72, BENCH), [(0, 0), (.028, 0), (.034, .012), (.030, .030), (.016, .042), (0, .045)], M.simple("glassw", M.srgb("#2f7f8f"), .05))
    # gooseneck microphones
    for x in (.05, -1.08): cyl("mic_b", (x, -.985, BENCH+.010), .038, .02, blk)
    # gallery side: public benches, wall panelling, fans, tube lights
    [box("fl_f", (-4.4+i*.30, -6.32, 1.15), (.20, .05, 2.9), teak, .014) for i in range(30)]; box("fl_r", (0, -6.28, 2.62), (9.2, .07, .10), teak, .02)
    for r in range(2):
        for x in (-2.0, 2.0): y = -3.4-r*1.3; box("pb_s", (x, y, .10), (3.0, .42, .045), teak, .012); box("pb_b", (x, y-.21, .42), (3.0, .035, .50), teak, .012, 0, .12); [box("pb_l", (x+q*1.4, y-.05, -.11), (.05, .42, .40), teakd) for q in (-1, 1)]
    box("rail", (0, -2.35, .42), (6.6, .06, .07), teak, .02); [cyl("bal", (-3.2+i*.2, -2.35, .05), .018, .72, teak, seg=16) for i in range(33)]
    for x, y in ((-2.2, -1.6), (2.2, -1.6), (0, -4.2)): model("ceiling_fan", (x, y, 3.58), 0, 1.15)
    for x in (-2.2, 2.2): model("potted_plant_02" if x < 0 else "potted_plant_04", (x*1.22, 1.0, .0), .5, 1.0 if x < 0 else 2.2)
    model("wall_clock", (3.55, yb+.04, 2.35), 0, 1.2)
    # light: tall windows on the left, warm fill
    for y in (-3.4, -.9):
        box("win", (-4.53, y, 1.9), (.04, 1.1, 1.7), glow("sky", (.80, .90, 1.), 2.2), 0); [box("wbar", (-4.50, y+q, 1.9), (.04, .03, 1.7), teakd) for q in (-.55, -.18, .18, .55)]; [box("wbar", (-4.50, y, 1.05+q), (.04, 1.13, .03), teakd) for q in (0, .55, 1.1, 1.7)]; area("winL", (-4.35, y, 1.95), (0, -.5, 1.0), 1.1, 120, (.84, .92, 1.), 1.7)
    area("key", (-1.7, -2.7, 3.1), (0, 0, 1.1), 1.0, 105, (1, .85, .66)); area("fill", (2.6, -2.4, 2.2), (0, 0, 1.0), 2.2, 32, (1, .80, .62), spec=False); area("rim", (1.5, 1.25, 3.0), (0, 0, 1.2), .7, 55, (1, .80, .56)); area("wallwash", (0, .6, 3.35), (0, 1.6, 2.0), 2.6, 36, (1, .78, .52), .3, False); world((.55, .48, .40), .22)

def home(img, door=0.):
    """one living room. Woman's table at x=+1.9, husband's at x=-1.9, both facing -Y, door centred behind them."""
    teak = pbr("teak", "teak_veneer", 1.0, "#dcb18f", .45, coat=.2); teakd = pbr("teakd", "walnut_veneer", 1.2, "#c79f86", .5, coat=.15); wall = pbr("hwall", "painted_plaster_wall", .5, "#e8cfa0", .9); brass = M.simple("brass", M.srgb("#c99a45"), .28, 1.); lea = pbr("rust", "rough_linen", 2.5, "#b5643c", .9); yb = 2.6
    box("floor", (0, 0, -.02), (9, 8, .04), pbr("hfloor", "marble_01", .5, "#e6d6bd", .25), 0); box("wall_l", (-4.2, 0, 1.5), (.1, 8, 3), wall, 0); box("wall_r", (4.2, 0, 1.5), (.1, 8, 3), wall, 0); box("wall_f", (0, -3.2, 1.5), (9, .1, 3), wall, 0); box("ceil", (0, 0, 3.02), (9, 8, .04), M.simple("ceil", M.srgb("#efe8da"), .95), 0)
    for c, s in (((-2.42, yb+.05, 1.5), (3.86, .1, 3)), ((2.42, yb+.05, 1.5), (3.86, .1, 3)), ((0, yb+.052, 2.6), (1.02, .1, .8))): box("wall_b", c, s, wall, 0)
    [box("jamb", (s*.50, yb-.01, 1.08), (.08, .16, 2.18), teakd, .01) for s in (-1, 1)]; box("lintel", (0, yb-.01, 2.20), (1.10, .16, .09), teakd, .01); [box("skirt", (s*2.42, yb-.01, .06), (3.80, .03, .12), teakd) for s in (-1, 1)]
    piv = link(bpy.data.objects.new("DoorPivot", None)); piv.location = (-.46, yb-.02, 0); D = [box("door", (0, yb, 1.07), (.92, .04, 2.12), teak, .006)]+[box("dpan", (x, yb+q*.024, z), (.32, .012, h), teakd, .008) for x in (-.21, .21) for z, h in ((.50, .66), (1.36, .86)) for q in (-1, 1)]+[cyl("knob", (.38, yb+q*.05, 1.0), .022, .05, brass, rot=(math.pi/2, 0, 0)) for q in (-1, 1)]
    # शुभ | लाभ and a small Ganpati sticker, on the outside face only: seen when the police knock
    for q in (1,):
        for k, x, z, w, h in (("shubh", .21*q, 1.56, .29, .2356), ("labh", -.21*q, 1.56, .29, .2356), ("ganpati", 0, 1.90, .19, .19)):
            dm = imgmat("door_"+k, img(k), 0, .55); nt = dm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(nt.nodes["IMG"].outputs[1], b.inputs['Alpha']); D.append(plane_img("door_"+k, (x, yb+q*(.0315 if k != "ganpati" else .0212), z), w, h, dm, (math.pi/2, 0, 0 if q < 0 else math.pi)))
    bpy.context.view_layer.update()
    for o in D: mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
    piv.rotation_euler[2] = -door
    # mango-leaf toran over the door
    lf = M.simple("leaf", M.srgb("#3f7a35"), .5); mg = M.simple("marigold", M.srgb("#ef9a1f"), .8)
    for i in range(13): x = -.54+i*.09; z = 2.15-.018*math.sin(i*1.3); o = box("toran", (x, yb-.11, z-.06), (.034, .004, .12), lf, .001); o.rotation_euler[1] = .1*math.sin(i*2.1); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.020, location=(x+.045, yb-.11, z+.0)); bpy.context.object.data.materials.append(mg)
    box("corr", (0, yb+1.4, 1.5), (3, .05, 3), pbr("cor", "white_plaster_02", .4, "#d9c6a4", .9), 0); box("corf", (0, yb+.8, -.016), (3, 1.4, .04), pbr("hfloor", "marble_01", .5), 0); area("corl", (.2, yb+.8, 2.7), (0, yb+.6, 0), .6, 26, (1, .93, .82))
    # her side: window with cotton curtains
    wx = 2.35; box("win", (wx, yb-.004, 1.62), (1.35, .02, 1.25), glow("sky", (.86, .93, 1.), 2.4), 0); [box("grill", (wx-.675+i*.169, yb-.03, 1.62), (.012, .012, 1.25), M.simple("iron", (.05, .05, .055), .5, .6)) for i in range(9)]; [box("wf", (wx, yb-.03, z), (1.45, .07, .07), teakd) for z in (.98, 1.62, 2.26)]; [box("wf", (wx+s*.70, yb-.03, 1.62), (.07, .07, 1.32), teakd) for s in (-1, 1)]; cyl("rod", (wx, yb-.13, 2.42), .012, 1.95, brass, rot=(0, math.pi/2, 0))
    cur = M.cloth("curtain", "#6f93b8", "cotton", rough=.9)
    for s in (-1, 1):
        V, F = [], []; K, H = 90, 14
        for j in range(H+1):
            for i in range(K+1): u = i/K; t = j/H; V.append((wx+s*(.42+.52*u), yb-.13+.035*math.sin(u*46+.5*math.sin(t*3))*(.6+.4*t), 2.41-1.75*t))
        F = [(j*(K+1)+i, j*(K+1)+i+1, (j+1)*(K+1)+i+1, (j+1)*(K+1)+i) for j in range(H) for i in range(K)]; me = bpy.data.meshes.new("cur"); me.from_pydata(V, [], F); me.materials.append(cur); me.polygons.foreach_set("use_smooth", [True]*len(F)); link(bpy.data.objects.new("cur", me)); a = me.attributes.new("rco", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", [q for v in V for q in v])
    # his side: bookcase, frames
    bookcase(-2.35, yb-.17, 0, 1.75, 2.25, 6, teakd, 5); model("wall_clock", (-1.05, yb-.02, 2.05), 0, 1.0)
    # tables + chairs
    for x, nm in ((1.9, "w"), (-1.9, "h")):
        box("t_top", (x, -.66, .745), (1.30, .68, .035), pbr("tabletop", "teak_veneer", 1.8, "#c79a7c", .42, coat=.2, rot=(0, 0, math.pi/2)), .010); [box("t_leg", (x+a*.58, -.66+b*.27, .365), (.055, .055, .73), teakd, .008) for a in (-1, 1) for b in (-1, 1)]; box("t_ap", (x, -.96, .68), (1.12, .025, .09), teakd); chair(x, .10, 0, teakd, lea if nm == "w" else pbr("maroon", "leather_red_02", 2.2, "#8e4a42", .5), .48 if nm == "w" else .62, .52)
        blk = M.simple("lap", (.055, .055, .06), .35, .7); z = .7635; box("lap_b", (x, -.70, z+.008), (.34, .235, .016), blk, .005); [box("key", (x-.143+i*.022, -.725+j*.021, z+.0172), (.018, .017, .003), M.simple("keys", (.012, .012, .013), .5), .001) for i in range(14) for j in range(5)]
        o = box("lap_s", (x, -.860, z+.115), (.34, .010, .225), blk, .004, 0, .22); plane_img("lap_img_"+nm, (x, -.8535, z+.116), .32, .205, imgmat("lap_"+nm, img("j"), 1.1, .25), (math.pi/2+.22, 0, math.pi)).rotation_euler = Matrix.Rotation(.22, 3, 'X').to_4x4().to_3x3()@Matrix.Rotation(math.pi, 3, 'Z')@Matrix.Rotation(math.pi/2, 3, 'X') and (Matrix.Rotation(.22, 3, 'X')@Matrix.Rotation(math.pi, 3, 'Z')@Matrix.Rotation(math.pi/2, 3, 'X')).to_euler()
    paper("order", (2.28, -.62, .7655), .21, .297, img("order"), .22); box("clip", (2.28, -.62, .764), (.235, .325, .003), pbr("clipb", "teak_veneer", 3, "#d9a066", .5), .001, .22); desk_lamp(-1.42, -.84, .7625, brass)
    lathe("cup", (1.44, -.72, .7625), [(0, 0), (.022, 0), (.030, .07), (.027, .07), (.020, .006), (0, .006)], M.simple("steel", (.6, .6, .6), .2, 1.)); model("brass_diya_lantern", (3.75, yb-.35, .0), 0, 1.0); model("potted_plant_01", (3.6, 1.2, 0), .4, 1.2); model("sofa_02", (3.55, -1.6, 0), -math.pi/2, .95); model("ceiling_fan", (0, -.2, 2.98), 0, 1.0); model("hanging_picture_frame_01", (1.05, yb-.02, 1.75), 0, 1.); plane_img("painting", (1.05, yb-.041, 1.75), .52, .765, imgmat("painting_m", img("painting"), 0, .5))
    box("rug", (0, -.2, .005), (2.2, 3.4, .012), pbr("rug", "quatrefoil_jacquard_fabric", 1.1, "#a8433a", .95), .004)
    # Just KnowIt brand mark and border woven into the carpet in cream thread
    wm = pbr("rugthread", "quatrefoil_jacquard_fabric", 1.1, "#fff0cf", .95); nt = wm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); i = M.N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(img("rug"), check_existing=True); uv = M.N(nt, 'ShaderNodeTexCoord'); nt.links.new(uv.outputs['UV'], i.inputs[0]); nt.links.new(i.outputs[1], b.inputs['Alpha'])
    nt.links.new(M.mix(nt, b.inputs['Base Color'].links[0].from_socket, (*M.srgb("#ead9b2"),), .6, 'MIX'), b.inputs['Base Color']); plane_img("rug_brand", (0, -.2, .0125), 2.2, 3.4, wm, (0, 0, 0))
    area("winL", (wx, yb-.2, 1.7), (1.9, 0, .9), 1.2, 60, (.86, .93, 1.), 1.2); area("key", (-.3, -2.8, 2.7), (0, 0, 1.0), 1.0, 85, (1, .88, .74)); area("fillr", (3.6, -2.2, 2.2), (1.9, 0, 1), 1.6, 26, (.95, .90, .85), spec=False); area("rimh", (-3.6, 1.6, 2.7), (-1.9, 0, 1.1), .7, 40, (1, .80, .56)); area("ceilb", (0, 0, 2.9), (0, 0, 0), 2.5, 34, (1, .86, .68), spec=False); world((.55, .48, .40), .20)
