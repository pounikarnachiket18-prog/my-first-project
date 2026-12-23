"""The cast. Every design is original to this film; faces are sculpted from CC0 base topology."""
from .groom import *
from .groom import _rco, _BVH
lum = lambda a: a@np.array([.3, .59, .11], np.float32)
def S(h): return np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32)
SUIT = "toigo_male_suit_3/"; SHIRT = "male_casualsuit01/"
def suit_tex(dst, coat, shirt="#eceae4", tie=None):
    def f(a, u, v):
        l = lum(a)[..., None]; white = l > .55; red = ((a[..., 0]-a[..., 2]) > .25)[..., None]; out = S(coat)*(.75+l*2.2)
        out = np.where(white, S(shirt)*(.85+.15*l), out); return np.where(red | ((u > .845) & (v < .27))[..., None], S(tie or shirt)*(.92), out*np.where((u > .82) & (v > .42) & (v < .48) & (l[..., 0] > .5), .03, 1)[..., None])
    return retex(SUIT+"NewSuit3.png", dst, f)
def shirt_tex(dst, shirt, trouser, shoe):
    def f(a, u, v):
        l = lum(a)[..., None]; tr = (u > .355) & (u < .715); sh = ((u < .31) & (v < .31)) | ((u > .71) & (u < .885) & (v < .2))
        base = S(shirt)*np.clip((l/.27)**1.25, .3, 1.7); out = np.where(tr[..., None], S(trouser)*np.clip((l/.33)**.45, .5, 1.35), base); return np.where(sh[..., None], S(shoe)*np.clip(l*2.4, .4, 1.5), out)
    return retex(SHIRT+"male_casualsuit01_diffuse.png", dst, f)

# ---------------------------------------------------------------- JUDGE
def judge_wardrobe(ctx):
    J, C, N, armw, neck, hipz = ctx["J"], ctx["C"], ctx["N"], ctx["armw"], ctx["neck"], ctx["hipz"]; z = C[:,2]
    s = wear(ctx, "suit", texmat(N+"_suit", suit_tex("judge_suit.png", "#15151a"), SUIT+"NewSuit3-norm.png", .78, .25))
    bm = bmesh.new(); bm.from_mesh(s.data); uv = bm.loops.layers.uv.active; tie = [f for f in bm.faces if (lambda q: q.x > .84 and q.y > .73)(sum((l[uv].uv for l in f.loops), Vector((0, 0)))/len(f.loops))]; bmesh.ops.delete(bm, geom=tie, context='FACES'); bm.to_mesh(s.data); bm.free()
    # advocate-style white neck bands
    c = coords(s.data); y0 = c[(np.abs(c[:,0]) < .02) & (np.abs(c[:,2]-(neck[2]-.055)) < .015), 1].min(); band = M.simple(N+"_band", (.86, .85, .81), .75, sheen=.2); zt = neck[2]-.030
    for sg in (1, -1):
        V, F = [], []
        for i in range(9):
            t = i/8; w = .0085+.0075*t; cx = sg*(.0045+.013*t); zz = zt-.135*t; yy = min(y0, c[(np.abs(c[:,0]) < .03) & (np.abs(c[:,2]-zz) < .02), 1].min())-.005
            V += [(cx-w, yy, zz), (cx, yy-.0022, zz), (cx+w, yy, zz)]
            if i: a = 3*(i-1); F += [(a, a+1, a+4, a+3), (a+1, a+2, a+5, a+4)]
        solid(f"band{sg}", V, F, band, ctx, .0016, "spine01")
    # open black gown over the coat
    gm = M.cloth(N+"_gown", "#0e0e12", "cotton", rough=.80, sheen=.25); front = C[:,1] < neck[1]; past = np.zeros(len(C), bool)
    for q in "lr": a, b = J[f"joint-{q}-elbow"], J[f"joint-{q}-hand"]; d = (b-a)/np.linalg.norm(b-a); past |= ((C-b)@d > -.045) & (armw > .5)
    op = np.interp(z, [hipz-.1, neck[2]-.12, neck[2]], [.095, .075, .066]); sel = (z > hipz-.06) & (z < neck[2]-.004) & ~past & ~((np.abs(C[:,0]) < op) & front)
    def shape(c):
        c = c.copy(); w = smoothstep(neck[2]-.12, hipz, c[:,2])*(np.abs(c[:,0]) < .34); c[:,0] *= 1+.10*w; c[:,1] += .03*w*np.sign(c[:,1]-neck[1])*.8
        for sg, q in ((1, "l"), (-1, "r")):
            a, b = J[f"joint-{q}-elbow"], J[f"joint-{q}-hand"]; d = (b-a)/np.linalg.norm(b-a); t = np.clip(((c-a)@d)/np.linalg.norm(b-a), 0, 1.2); m = (c[:,0]*sg > .24) & (t > 0); ax = a+d*((c-a)@d)[:,None]; k = .90+.42*t; c[m] = (ax+(c-ax)*k[:,None])[m]
        return c
    garment(ctx, "gown", sel, lambda c: .024-.009*smoothstep(neck[2]-.16, neck[2]-.05, c[:,2]), [gm, gm], smooth=8, fold=.020, foldfreq=(11, 11, 6), seed=2, thick=.004, shape=shape, edges=24, sub=1)
    _rco(ctx)
def spectacles(ctx, col="#2a2320"):
    e, nt, hs, N = ctx["eyeL"], ctx["nt"], ctx["sp"]["head"], ctx["N"]; v, top, cen = head_frame(ctx); ey, ez, _ = earinfo(ctx, v); fm = M.simple(N+"_frame", M.srgb(col), .3, .7); y0 = v[(np.abs(v[:,0]-e[0]) < .02) & (np.abs(v[:,2]-e[2]) < .018), 1].min()-.009; w, h = .0225*hs, .0165*hs
    gl, nt_, b = M.new(N+"_lens")
    if nt_: M.val(b, Roughness=.0, Alpha=.035); b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    hx = np.abs(v[(np.abs(v[:,1]-(ey-.02)) < .012) & (np.abs(v[:,2]-e[2]) < .01), 0]).max()
    for sg in (1, -1):
        cx = sg*e[0]*1.07; R = []
        for i in range(40): t = 2*math.pi*i/40; ct, st = math.cos(t), math.sin(t); q = (abs(ct)**3.2+abs(st)**3.2)**(-1/3.2); X = cx+w*q*ct; R.append((X, y0+.30*max(0, abs(X)-.03)**1.0*.45, e[2]-.0025*hs+h*q*st))
        tube(ctx, f"rim{sg}", R, .00085, fm, cyc=True); solid(f"lens{sg}", R, [tuple(range(40))], gl, ctx)
        X = max(R, key=lambda p: p[0]*sg); tube(ctx, f"temple{sg}", [X, (sg*(hx+.004), X[1]+.012, X[2]+.003), (sg*(hx+.003), ey-.012, e[2]+.004), (sg*(hx+.001), ey+.012, ez+.012)], .0009, fm)
    i0 = e[0]*1.07-w; tube(ctx, "bridge", [(i0, y0, e[2]+.002), (0, y0-.004, e[2]+.0045), (-i0, y0, e[2]+.002)], .0009, fm)
def judge_groom(ctx):
    sp = ctx["sp"]; short_hair(ctx, n=30000, part=.034, length=.066, side=.017, vol=.9, back=.75, recede=.9, hl=.056, wave=.10)
    bm = M.hairmat(ctx["N"]+"_brow", sp["brow"], sp["brow"], .22); brows(ctx, bm, n=560, thick=.0066, length=.0125, arch=.42, tilt=.0008); facial_hair(ctx, "moustache", M.hairmat(ctx["N"]+"_tache", sp["hair"], sp["hair_tip"], .40), n=5200, length=.0080, rad=.00019); spectacles(ctx)
BASE = dict(rough=.47, lash_col=(.015, .01, .008), lashes="12", hands=1.0, tone=.80)
JUDGE = dict(BASE, name="Judge", macro=dict(gender=1.0, age=.76, muscle=.52, weight=.55, proportions=.66, height=.56),
    face={"head/head-rectangular": .55, "head/head-scale-vert-incr": .15, "chin/chin-width-incr": .40, "chin/chin-prominent-incr": .25, "chin/chin-bones-incr": .45, "cheek/l-cheek-bones-incr": .55, "cheek/l-cheek-volume-decr": .35, "nose/nose-hump-incr": .45, "nose/nose-scale-vert-incr": .25, "nose/nose-point-down": .20, "nose/nose-scale-depth-incr": .25, "nose/nose-width3-incr": .15,
          "eyebrows/eyebrows-trans-down": .25, "eyebrows/eyebrows-angle-down": .20, "forehead/forehead-scale-vert-incr": .25, "mouth/mouth-laugh-lines-in": .45, "eyes/l-eye-bag-incr": .25, "eyes/l-eye-eyefold-down": .25, "ears/l-ear-scale-incr": .2, "neck/neck-scale-horiz-incr": .2},
    head=1.09, eye=1.08, skin="#a87c5e", blush="#8e4632", blush_amt=.28, lip="#8a5042", lip_amt=.45, iris="#5e3a20", scalp="#5b4334", wrinkle=.55, skinmap=SK+"middleage_caucasian_male/middleage_lightskinned_male_diffuse.png",
    hair="#141211", hair_tip="#2a2725", brow="#1a1513", grey=.42, assets={"suit": "clothes/toigo_male_suit_3/toigo_male_suit_3.mhclo", "shoes": "clothes/shoes04/shoes04.mhclo"}, hide=hide_under(-.05, .0), wardrobe=judge_wardrobe, groom=judge_groom)

# ---------------------------------------------------------------- HUSBAND
def husband_wardrobe(ctx):
    N = ctx["N"]; wear(ctx, "shirt", texmat(N+"_shirt", shirt_tex("husband_shirt.png", "#34373d", "#23252b", "#2a1a12"), SHIRT+"male_casualsuit01_normal.png", .72, .25, nstr=1.2)); _rco(ctx)
def husband_groom(ctx):
    sp = ctx["sp"]; short_hair(ctx, n=40000, part=0, length=.070, side=.013, vol=1.25, back=.85, recede=.30, hl=.049, wave=.22, seed=6, stick=.12)
    hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], 0); brows(ctx, hm, n=560, thick=.0062, length=.0115, arch=.30, tilt=.0014); facial_hair(ctx, "beard", hm, n=17000, length=.0042, rad=.00016); earphones(ctx)
HUSBAND = dict(BASE, name="Husband", macro=dict(gender=1.0, age=.52, muscle=.66, weight=.46, proportions=.80, height=.60),
    face={"head/head-square": .35, "head/head-invertedtriangular": .25, "chin/chin-width-incr": .15, "chin/chin-prominent-incr": .25, "chin/chin-bones-incr": .40, "cheek/l-cheek-bones-incr": .55, "cheek/l-cheek-inner-decr": .35, "nose/nose-scale-vert-incr": .20, "nose/nose-hump-incr": .20, "nose/nose-width1-decr": .25, "nose/nose-point-width-decr": .15, "eyebrows/eyebrows-trans-down": .45, "eyebrows/eyebrows-angle-down": .45, "eyes/l-eye-height2-decr": .15,
          "mouth/mouth-lowerlip-volume-incr": .15, "eyes/l-eye-bag-decr": .3},
    head=1.09, eye=1.09, skin="#a27657", blush="#8e4632", blush_amt=.22, lip="#8a4f42", lip_amt=.45, iris="#53301a", scalp="#2c1e17", skinmap=SK+"young_caucasian_male/young_lightskinned_male_diffuse.png",
    stubble=.62, hair="#070505", hair_tip="#0d0908", grey=0, assets={"shirt": "clothes/male_casualsuit01/male_casualsuit01.mhclo", "shoes": "clothes/shoes04/shoes04.mhclo"}, hide=hide_under(-.125, -.004), wardrobe=husband_wardrobe, groom=husband_groom)

# ---------------------------------------------------------------- WOMAN + CLERK (kurta)
def kurta(ctx, col, trim, gold, motif=None, leg_="#18264f", vneck=.075, cuffback=-.10):
    J, C, N, armw, neck, hipz = ctx["J"], ctx["C"], ctx["N"], ctx["armw"], ctx["neck"], ctx["hipz"]; z = C[:,2]; past = np.zeros(len(C), bool); el, wr = J["joint-l-elbow"], J["joint-l-hand"]; ax = (wr-el)/np.linalg.norm(wr-el); front = C[:,1] < neck[1]
    for q in "lr": a, b = J[f"joint-{q}-elbow"], J[f"joint-{q}-hand"]; d = (b-a)/np.linalg.norm(b-a); past |= ((C-b)@d > cuffback) & (armw > .5)
    ck = M.cloth(N+"_kurta", col, "cotton", col2=motif, rough=.86, sheen=.12); tm = M.cloth(N+"_trim", trim, "sprig", col2=gold, scale=.22, rough=.55, sheen=.2)
    line = neck[2]-.004-vneck*np.clip(1-np.abs(C[:,0])/.072, 0, 1)*front; sel = (z > hipz-.06) & (z < line) & ~past
    def cuff(c):
        if abs(c.x) < .2: return None
        d = Vector(ax); d.x *= math.copysign(1, c.x); return d
    def shape(c):
        c = c.copy(); w = smoothstep(hipz+.12, hipz-.06, c[:,2])*(np.abs(c[:,0]) < .3); c[:,0] *= 1+.05*w; return c
    k = garment(ctx, "kurta", sel, lambda c: .0085+.006*smoothstep(neck[2]-.3, hipz, c[:,2]), [ck, tm], smooth=5, fold=.013, foldfreq=(8, 8, 13), seed=5, thick=.003, shape=shape, edges=26, trims=[(cuff, [(.001, .002), (.0015, .010), (.0, .012), (-.001, .003)], 1)])
    # embroidered neckline: a flat ribbon following the open neck edge
    bm = bmesh.new(); bm.from_mesh(k.data); from .characters import _loops
    best = max(_loops(bm), key=lambda lp: sum(v.co.z for e in lp for v in e.verts)/len(lp)); adj = {}
    for e in best: a, b = e.verts; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    st = next(iter(adj)); ring = [st]; prev = None; cur = st
    while True:
        nx = [q for q in adj[cur] if q is not prev]
        if not nx or nx[0] is st: break
        prev, cur = cur, nx[0]; ring.append(cur)
        if len(ring) > 2000: break
    R = np.array([v.co[:] for v in ring]); bm.free()
    for _ in range(12): R = R*.4+(np.roll(R, 1, 0)+np.roll(R, -1, 0))*.3
    from mathutils.bvhtree import BVHTree
    kc = coords(k.data); T = BVHTree.FromPolygons([Vector(p) for p in kc], [p.vertices[:] for p in k.data.polygons]); cen = R.mean(0); rows = []
    for j in range(5):
        row = []
        for p in R:
            out = p-cen; out[1] *= .25; out[2] = out[2]*1.0-.03; out /= np.linalg.norm(out); q = Vector(p+out*(j/4*.017-.001)); lo, no, _, _ = T.find_nearest(q); nrm = Vector((lo-Vector((0, neck[1], lo.z)))).normalized(); no = no if no.dot(nrm) > 0 else -no; row.append(lo+no*(.0042 if 0 < j < 4 else .0022))
        rows.append(row)
    n = len(R); o = solid("neckline", [p for r in rows for p in r], [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(4) for i in range(n)], tm, ctx, .0008, "spine01")
    # kurta skirt panel to the knee, weighted hips -> thighs so it follows a seated pose
    sk = C[ctx["skirt"]]; zt = hipz+.02; zb = ctx["knee"][2]+.05; bw = kc[np.abs(kc[:,2]-(hipz-.02)) < .025]; bw = bw[np.abs(bw[:,0]) < .3]; ax_ = np.abs(bw[:,0]).max()+.003; cyw = (bw[:,1].min()+bw[:,1].max())/2; by = (bw[:,1].max()-bw[:,1].min())/2+.003
    lw = C[(armw < .1) & (np.abs(C[:,0]) < .3)]; hs_ = np.linspace(zt, zb, 30); env = []; ex = ey_f = ey_b = 0
    for h in hs_:   # widest body contour so far on the way down: the skirt hangs from the hips, never cuts into them
        r_ = lw[np.abs(lw[:,2]-h) < .02]; ex = max(ex, np.abs(r_[:,0]).max()); ey_f = max(ey_f, cyw-r_[:,1].min()); ey_b = max(ey_b, r_[:,1].max()-cyw); env.append((ex, ey_f, ey_b))
    env = np.array(env)
    def sshape(c):
        c = c.copy(); t = np.clip((c[:,2].max()-c[:,2])/(c[:,2].max()-c[:,2].min()), 0, 1); th = np.arctan2(c[:,0], -(c[:,1]-cyw)); E = [np.interp(t, np.linspace(0, 1, 30), env[:,i]) for i in range(3)]; add = .010+.010*smoothstep(.12, .35, t)+.030*t
        A_, B_ = E[0]+add, np.where(np.cos(th) > 0, E[1], E[2])+add; r = ((np.abs(np.sin(th))/A_)**2.7+(np.abs(np.cos(th))/B_)**2.7)**(-1/2.7)*(1+.022*np.sin(th*9)*t); return np.stack([np.sin(th)*r, cyw-np.cos(th)*r, zt-(zt-zb)*t], 1)
    sko = garment(ctx, "panel", z > -1, .004, [ck, ck], smooth=2, fold=.005, foldfreq=(9, 9, 4), seed=6, thick=.003, shape=sshape, src=ctx["skirt"], sub=1); q = coords(sko.data); wl = smoothstep(zt-.0, zt-.13, q[:,2]); lf = smoothstep(-.09, .09, q[:,0]); sko.vertex_groups.clear()
    for nm, ww in (("spine05", 1-wl), ("upperleg01.L", wl*lf), ("upperleg01.R", wl*(1-lf))): g = sko.vertex_groups.new(name=nm); [g.add([i], float(a), 'REPLACE') for i, a in enumerate(ww) if a > 1e-3]
    # churidar
    leg = M.cloth(N+"_leg", leg_, "plain", rough=.8); garment(ctx, "churidar", (z < hipz+.05) & (z > .06) & (armw < .1), .006, [leg, leg], smooth=3, fold=.005, foldfreq=(12, 12, 40), seed=9, thick=.003)
    boots(ctx, M.leather(N+"_shoe", "#6b4a33"), M.simple(N+"_sole", (.08, .05, .03), .8), height=.075, puff=.004)
def neck_curve(ctx, drop, rad=.052, n=40, lift=.0):
    """necklace path resting on whatever the character is wearing"""
    neck = ctx["neck"]; pts = []
    from mathutils.bvhtree import BVHTree
    T = []; dg = None
    for o in [ctx["body"]]+[p for p in ctx["parts"] if p.name.endswith("_kurta") or p.name.endswith("_neckline")]:
        T.append(BVHTree.FromPolygons([o.matrix_world@Vector(v) for v in coords(o.data)], [p.vertices[:] for p in o.data.polygons]))
    for i in range(n):
        t = i/(n-1); a = math.pi*(t-.5)*1.15; x = math.sin(a)*rad*1.12; z_ = neck[2]+.022-(drop+.022)*(math.cos(a)**1.25 if abs(a) < math.pi/2 else 0); y = neck[1]-.30; best = None
        for tr in T:
            h = tr.ray_cast(Vector((x, y, z_)), Vector((0, 1, 0)))
            if h[0] is not None and (best is None or h[0].y < best): best = h[0].y
        pts.append((x, (best if best is not None else neck[1])-.0022+.016*max(0, abs(t-.5)*2-.86)/.14, z_))
    return pts
def earphones(ctx, side=(1, -1)):
    N, J = ctx["N"], ctx["neck"]; ear = ctx["C"][gmask(ctx["base"], "ears")]; wm = M.simple(N+"_wire", (.82, .82, .80), .35); neck = ctx["neck"]; body = coords(ctx["body"].data); out = []
    tops = [p for p in ctx["parts"] if p.type == 'MESH' and p.name.split("_")[-1] in ("kurta", "shirt")]; zc = neck[2]-.20; ch = min(coords(o.data)[(np.abs(coords(o.data)[:,0]) < .03) & (np.abs(coords(o.data)[:,2]-zc) < .03), 1].min() for o in tops); nk = min(coords(o.data)[(np.abs(coords(o.data)[:,0]) < .09) & (np.abs(coords(o.data)[:,0]) > .04) & (np.abs(coords(o.data)[:,2]-(neck[2]-.10)) < .03), 1].min() for o in tops)
    for sg in side:
        q = ear[ear[:,0]*sg > 0]; c = q.mean(0); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068, location=(c[0]+sg*.001, q[:,1].min()+.011, c[2]-.006), segments=20, ring_count=12); b = bpy.context.object; b.name = f"{N}_bud{sg}"; b.scale = (.9, .9, 1); b.data.materials.append(wm); bpy.ops.object.shade_smooth(); bone(ctx, b); p = b.location if False else Vector((c[0]+sg*.001, q[:,1].min()+.011, c[2]-.006))
        tube(ctx, f"stem{sg}", [p, p+Vector((sg*.001, -.004, -.010)), p+Vector((sg*.001, -.006, -.020))], .0023, wm)
        w = [p+Vector((sg*.001, -.006, -.020)), p+Vector((sg*.004, -.018, -.055)), Vector((sg*.070, (p.y+nk)/2-.012, neck[2]-.010)), Vector((sg*.066, nk-.010, neck[2]-.085)), Vector((sg*.034, ch-.012, zc+.03)), Vector((0, ch-.008, zc-.03))]; tube(ctx, f"wire{sg}", w, .0011, wm, "spine01")
    tube(ctx, "wireend", [Vector((0, ch-.008, zc-.03)), Vector((.002, ch-.010, zc-.09)), Vector((-.004, ch-.012, zc-.17))], .0013, wm, "spine01")
def woman_wardrobe(ctx):
    kurta(ctx, "#1f4fae", "#173a86", "#d9a441", "#6f97dd"); N = ctx["N"]; g = metal(N+"_gold", "#d9a441"); bl = M.simple(N+"_bead", (.012, .010, .010), .25)
    pts = neck_curve(ctx, .062); tube(ctx, "mangal", pts, .0011, bl, "spine01"); mid = Vector(pts[len(pts)//2]); 
    for sg in (1, -1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0048, location=mid+Vector((sg*.0052, -.002, -.004)), segments=20, ring_count=10); b = bpy.context.object; b.scale = (1, .5, 1); b.data.materials.append(g); b.name = N+"_vati"; bpy.ops.object.shade_smooth(); bone(ctx, b, "spine01")
    _rco(ctx)
def studs(ctx, mat, drop=True):
    ear = ctx["C"][gmask(ctx["base"], "ears")]
    for sg in (1, -1):
        q = ear[ear[:,0]*sg > 0]; lo = q[q[:,2] < q[:,2].min()+.012]; p = Vector((np.abs(lo[:,0]).max()*sg, lo[:,1].mean(), q[:,2].min()+.006)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0036, location=p, segments=18, ring_count=10); b = bpy.context.object; b.data.materials.append(mat); b.name = ctx["N"]+"_stud"; bone(ctx, b)
        if drop: bpy.ops.mesh.primitive_cone_add(radius1=.0058, radius2=.0012, depth=.009, location=p+Vector((sg*.001, 0, -.010)), vertices=24); b = bpy.context.object; b.data.materials.append(mat); b.name = ctx["N"]+"_jhumka"; bpy.ops.object.shade_smooth(); bone(ctx, b)
def bindi(ctx, col="#8e1220", r=.0030):
    v, top, cen = head_frame(ctx); e, hs = ctx["eyeL"], ctx["sp"]["head"]; h = _BVH[ctx["body"].name].ray_cast(Vector((0, -1, e[2]+.026*hs)), Vector((0, 1, 0))); bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=h[0]+Vector((0, -.0002, 0)), segments=24, ring_count=12); b = bpy.context.object; b.scale = (1, .22, 1); b.data.materials.append(M.simple(ctx["N"]+"_bindi", M.srgb(col), .45)); b.name = ctx["N"]+"_bindi"; bpy.ops.object.shade_smooth(); bone(ctx, b)
def woman_groom(ctx):
    bun_hair(ctx); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], 0); brows(ctx, hm, n=800, thick=.0040, length=.0080, arch=.75, rad=.00019, lift=.001); bindi(ctx); studs(ctx, metal(ctx["N"]+"_gold", "#d9a441")); earphones(ctx)
FEM = {"head/head-oval": .55, "cheek/l-cheek-bones-incr": .45, "nose/nose-width2-decr": .30, "nose/nose-point-width-decr": .30, "nose/nose-scale-vert-incr": .10, "eyes/l-eye-corner2-up": .25, "eyes/l-eye-height2-incr": .30, "eyes/l-eye-bag-decr": .6, "mouth/mouth-lowerlip-volume-incr": .05, "mouth/mouth-cupidsbow-incr": .30, "chin/chin-width-decr": .25, "head/head-age-decr": .3, "neck/neck-scale-horiz-decr": .25, "neck/neck-scale-vert-incr": .15}
WOMAN = dict(BASE, name="Woman", macro=dict(gender=0.0, age=.52, muscle=.45, weight=.47, proportions=.82, height=.50, cupsize=.42, firmness=.6), face=FEM, head=1.10, eye=1.15, skin="#bd8f6d", blush="#b0523f", blush_amt=.32, lip="#a3483f", lip_amt=.72, iris="#53301a", scalp="#2a1a14",
    skinmap=SK+"young_caucasian_female/young_lightskinned_female_diffuse.png", hair="#0e0807", hair_tip="#22130e", grey=0, hide=lambda C, J, armw: hide_under(-.095, -.13)(C, J, armw), wardrobe=woman_wardrobe, groom=woman_groom)
def clerk_wardrobe(ctx): kurta(ctx, "#6d2230", "#5a1a26", "#c9a45c", "#a35a58", leg_="#d8cbb0", vneck=.05); _rco(ctx)
def clerk_groom(ctx):
    bun_hair(ctx, part=0.0001, bun=.034); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], 0); brows(ctx, hm, n=420, thick=.0045, length=.010, arch=.45, rad=.00016); bindi(ctx, "#5a1018", .0024); studs(ctx, metal(ctx["N"]+"_gold", "#d9a441"), False)
CLERK = dict(WOMAN, name="Clerk", macro=dict(gender=0.0, age=.62, muscle=.42, weight=.56, proportions=.62, height=.46, cupsize=.45, firmness=.5), face={**FEM, "head/head-oval": .1, "head/head-round": .45, "nose/nose-width2-decr": 0, "nose/nose-scale-vert-incr": .3, "mouth/mouth-scale-horiz-incr": .2, "cheek/l-cheek-volume-incr": .3}, eye=1.10, skin="#a3785a", lip="#8f4a40", grey=.10, wardrobe=clerk_wardrobe, groom=clerk_groom, skinmap=SK+"middleage_caucasian_female/middleage_lightskinned_female_diffuse.png")

# ---------------------------------------------------------------- POLICE
def police_wardrobe(ctx):
    N, J, neck, sp, hipz = ctx["N"], ctx["J"], ctx["neck"], ctx["sp"], ctx["hipz"]; o = wear(ctx, "shirt", texmat(N+"_khaki", shirt_tex("police_khaki.png", "#a3855a", "#947850", "#3a2013"), SHIRT+"male_casualsuit01_normal.png", .8, .2, nstr=1.2)); c = coords(o.data); g = metal(N+"_brass", "#c79a45", .3); red = M.simple(N+"_red", M.srgb("#8f1c22"), .6); lea = M.leather(N+"_belt", "#4a2a18"); kh = M.simple(N+"_strap", M.srgb("#8a6f47"), .8)
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([Vector(p) for p in c], [p.vertices[:] for p in o.data.polygons]); sh = J["joint-l-shoulder"]
    # shoulder straps with rank stars
    for sg in (1, -1):
        V, F, cs = [], [], []
        for i in range(7):
            x = sg*(neck[0]+.075+(abs(sh[0])-.075-.004)*i/6)
            for dy in (-.021, 0, .021): h = T.ray_cast(Vector((x, sh[1]+.002+dy*(1-.15*i/6), neck[2]+.3)), Vector((0, 0, -1))); V.append(h[0]+h[1]*(.005 if dy else .007)); 
            cs.append(V[-2])
            if i: a = 3*(i-1); F += [(a, a+1, a+4, a+3), (a+1, a+2, a+5, a+4)]
        solid(f"strap{sg}", V, F, kh, ctx, .003, "clavicle.L" if sg > 0 else "clavicle.R")
        for j in range(sp.get("stars", 0)):
            p = cs[2+j*1] if sp["stars"] > 1 else cs[3]; ring = []
            for k in range(10): r = .0085 if k % 2 == 0 else .0040; t = math.pi*k/5; ring.append((p.x+r*math.cos(t), p.y+r*math.sin(t), p.z+.0055))
            solid(f"star{sg}{j}", ring+[(p.x, p.y, p.z+.009)], [(k, (k+1) % 10, 10) for k in range(10)], g, ctx, None, "clavicle.L" if sg > 0 else "clavicle.R", smooth=False)
    def plate(nm, x, z_, w, h, mat, d=.003):
        hit = T.ray_cast(Vector((x, -1, z_)), Vector((0, 1, 0))); p, n = hit[0], hit[1]; n = (n+Vector((0, -1.2, 0))); n.z = 0; n.normalize(); t = Vector((-n.y, n.x, 0)); u = Vector((0, 0, 1)); q = p+n*.004; V = [q+t*a*w+u*b*h+n*e for e in (0, d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; solid(nm, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, ctx, None, "spine02", .0006, False)
    zc = neck[2]-.135; plate("name", -.085, zc, .029, .0065, M.simple(N+"_plate", (.01, .01, .012), .3)); plate("ribbon1", .085, zc, .024, .0045, red); plate("ribbon2", .085, zc+.0105, .024, .0045, M.simple(N+"_navy", M.srgb("#1f2d5c"), .6))
    # lanyard
    a = T.ray_cast(Vector((.095, sh[1]-.02, neck[2]+.3)), Vector((0, 0, -1)))[0]; b_ = T.ray_cast(Vector((.095, -1, zc+.03)), Vector((0, 1, 0)))[0]; tube(ctx, "lanyard", [a+Vector((.02, 0, .004)), a+Vector((.012, -.045, -.012)), b_+Vector((.022, -.004, .035)), b_+Vector((.010, -.006, -.002)), b_+Vector((0, -.006, .0))], .0026, red, "spine01")
    # belt
    zb = hipz+.075; q = c[np.abs(c[:,2]-zb) < .02]; cx, cy = 0, (q[:,1].min()+q[:,1].max())/2; V, F = [], []; K = 72; q = q[np.abs(q[:,0]) < .25]
    prev = None
    for i in range(K):
        t = 2*math.pi*i/K; d = Vector((math.sin(t), -math.cos(t), 0)); h = T.ray_cast(Vector((cx, cy, zb))+d*.6, -d); r = (.6-h[3]) if h[0] is not None and h[3] < .55 else (prev or .16); prev = r; V += [Vector((cx, cy, zb))+d*(r+.006)+Vector((0, 0, zz)) for zz in (-.021, .021)]
    F = [(2*i, 2*((i+1) % K), 2*((i+1) % K)+1, 2*i+1) for i in range(K)]; solid("belt", V, F, lea, ctx, .004, "spine05"); p = V[0]; solid("buckle", [(sx*.027, p.y-e, zb+sz*.022) for e in (.005, .009) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], g, ctx, None, "spine05", .002, False)
    _rco(ctx)
def peaked_cap(ctx):
    v, top, cen = head_frame(ctx); hs, N, e = ctx["sp"]["head"], ctx["N"], ctx["eyeL"]; kh = M.cloth(N+"_cap", "#9a7d52", "plain", rough=.8); band = M.cloth(N+"_capband", ctx["sp"].get("capband", "#1f2a4f"), "plain"); blk = M.simple(N+"_peak", (.012, .012, .014), .18); g = metal(N+"_brass", "#c79a45", .3)
    z0 = e[2]+.058*hs; q = v[(v[:,2] > z0-.006) & (v[:,2] < z0+.02)]; rx = np.abs(q[:,0]).max()+.0075; y0, y1 = q[:,1].min()-.0065, q[:,1].max()+.009; cy = (y0+y1)/2; ry = (y1-y0)/2; A = 72; T = Matrix.Translation((0, cy, z0))@Matrix.Rotation(math.radians(5), 4, 'X')
    def rings(prof):
        V = []
        for kx, zz, fr in prof:
            for i in range(A): t = 2*math.pi*i/A; V.append(T@Vector((math.sin(t)*rx*kx, -math.cos(t)*(ry*kx), zz*hs+fr*hs*math.cos(t))))
        return V, [(j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i) for j in range(len(prof)-1) for i in range(A)]
    V, F = rings([(1.0, 0, 0), (1.012, .002, 0), (1.012, .030, 0), (1.0, .032, 0)]); solid("capband", V, F, band, ctx, .002)
    V, F = rings([(1.0, .030, 0), (1.09, .044, .004), (1.20, .058, .010), (1.215, .064, .012), (1.17, .069, .013), (.85, .072, .012), (.4, .073, .010), (.02, .073, .010)]); solid("captop", V, F, kh, ctx, .002)
    V, F = [], []; K = 28
    for j in range(7):
        s = j/6
        for i in range(K+1): t = (i/K-.5)*2.15; r = 1.008+.33*s*math.cos(t*.72)**1.1; V.append(T@Vector((math.sin(t)*rx*r, -math.cos(t)*ry*r, (.004-.030*s**1.25-.006*s*(1-math.cos(t)))*hs)))
    F = [(j*(K+1)+i, j*(K+1)+i+1, (j+1)*(K+1)+i+1, (j+1)*(K+1)+i) for j in range(6) for i in range(K)]; solid("peak", V, F, blk, ctx, .0022)
    tube(ctx, "capstrap", [T@Vector((math.sin(t)*rx*1.02, -math.cos(t)*ry*1.02-.002, .006*hs)) for t in np.linspace(-1.15, 1.15, 24)], .0032, lea_(N))
    c = T@Vector((0, -ry*1.03-.004, .024*hs)); ring = []
    for k in range(16): r = .0125 if k % 2 == 0 else .0088; t = math.pi*k/8; ring.append((c.x+r*math.cos(t), c.y-.001, c.z+r*math.sin(t)))
    solid("capbadge", ring+[(c.x, c.y-.007, c.z)], [(k, (k+1) % 16, 16) for k in range(16)], g, ctx, None, smooth=False)
def lea_(N): return M.leather(N+"_belt", "#4a2a18")
def police_groom(ctx):
    sp = ctx["sp"]; short_hair(ctx, n=20000, part=.03, length=.030, side=.012, vol=.4, recede=.3, hl=.052, wave=.05); hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], .05); brows(ctx, hm, n=560, thick=.0066, length=.012, arch=.35)
    if sp.get("tache", 1): facial_hair(ctx, "moustache", hm, n=4200, length=.0100, rad=.00019)
    peaked_cap(ctx)
INSPECTOR = dict(BASE, name="Inspector", macro=dict(gender=1.0, age=.66, muscle=.66, weight=.56, proportions=.70, height=.66), face={"head/head-square": .45, "chin/chin-width-incr": .35, "chin/chin-bones-incr": .35, "cheek/l-cheek-bones-incr": .35, "cheek/l-cheek-volume-incr": .15, "nose/nose-scale-horiz-incr": .25, "nose/nose-width3-incr": .30, "nose/nose-volume-incr": .20, "eyebrows/eyebrows-trans-down": .30, "mouth/mouth-lowerlip-volume-incr": .30, "eyes/l-eye-bag-incr": .1, "neck/neck-scale-horiz-incr": .4},
    head=1.08, eye=1.07, skin="#87603f", blush="#6e3526", blush_amt=.22, lip="#6e3c33", lip_amt=.4, iris="#2c180c", scalp="#1e1511", wrinkle=.3, skinmap=SK+"middleage_caucasian_male/middleage_lightskinned_male_diffuse.png", hair="#0d0908", hair_tip="#1a1210", grey=.06, stars=3,
    assets={"shirt": "clothes/male_casualsuit01/male_casualsuit01.mhclo", "shoes": "clothes/shoes04/shoes04.mhclo"}, hide=hide_under(-.125, -.004), wardrobe=police_wardrobe, groom=police_groom)
CONSTABLE = dict(INSPECTOR, name="Constable", macro=dict(gender=1.0, age=.50, muscle=.58, weight=.44, proportions=.78, height=.62), face={"head/head-oval": .45, "chin/chin-width-decr": .15, "cheek/l-cheek-bones-incr": .45, "nose/nose-hump-incr": .30, "nose/nose-width2-decr": .2, "mouth/mouth-lowerlip-volume-incr": .2, "eyebrows/eyebrows-angle-up": .1}, skin="#976a4c", wrinkle=0, stars=0, tache=0, grey=0, skinmap=SK+"young_caucasian_male/young_lightskinned_male_diffuse.png")

# ---------------------------------------------------------------- CHILDREN (thought bubble only)
def girl_wardrobe(ctx): kurta(ctx, "#d98a2b", "#a3401f", "#e9c46a", "#f4d58a", leg_="#8c2f39", vneck=.04); _rco(ctx)
def girl_groom(ctx): bun_hair(ctx, part=.0001, bun=.026); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], 0); brows(ctx, hm, n=300, thick=.0032, length=.007, arch=.4, rad=.00015)
def boy_wardrobe(ctx): wear(ctx, "shirt", texmat(ctx["N"]+"_shirt", shirt_tex("boy_shirt.png", "#5d9a6b", "#3a4a66", "#2a1a12"), SHIRT+"male_casualsuit01_normal.png", .8, .2, nstr=1.)); _rco(ctx)
def boy_groom(ctx): short_hair(ctx, n=26000, part=.03, length=.048, side=.016, vol=.6, recede=.1, hl=.046, wave=.1, seed=9); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], 0); brows(ctx, hm, n=300, thick=.0036, length=.008, arch=.3, rad=.00015)
KID = {"cheek/l-cheek-volume-incr": .35, "eyes/l-eye-height2-incr": .2, "head/head-round": .3}
GIRL = dict(WOMAN, name="Girl", macro=dict(gender=0.0, age=.17, muscle=.4, weight=.5, proportions=.6, height=.5, cupsize=.3, firmness=.5), face=KID, head=1.10, lip_amt=.25, wardrobe=girl_wardrobe, groom=girl_groom)
BOY = dict(HUSBAND, name="Boy", macro=dict(gender=1.0, age=.13, muscle=.4, weight=.5, proportions=.6, height=.5), face=KID, head=1.10, lip_amt=.2, stubble=0, wardrobe=boy_wardrobe, groom=boy_groom)
