"""The two leads of "Tere Bagair". Original designs: faces are sculpted from CC0 MakeHuman topology, clothes and hair are built here.

ISHAAN - ivory kurta, indigo waistcoat, wavy side-swept hair, trimmed stubble.
MEHER  - crimson floor-length anarkali with gold work, long open wavy hair, dupatta. She is the only red in the film's first act.
"""
from .groom import *
from .groom import _rco, _BVH
from .characters import _loops
SHIRT = "male_casualsuit01/"
BASE = dict(rough=.47, lash_col=(.015, .01, .008), lashes="12", hands=1.0, tone=.80)
def kurta(ctx, col, trim, gold, motif=None, leg_="#18264f", vneck=.075, cuffback=-.10, hem="knee", flare=0., shoe="#6b4a33", ease=0.):
    J, C, N, armw, neck, hipz = ctx["J"], ctx["C"], ctx["N"], ctx["armw"], ctx["neck"], ctx["hipz"]; z = C[:,2]; past = np.zeros(len(C), bool); el, wr = J["joint-l-elbow"], J["joint-l-hand"]; ax = (wr-el)/np.linalg.norm(wr-el); front = C[:,1] < neck[1]
    for q in "lr": a, b = J[f"joint-{q}-elbow"], J[f"joint-{q}-hand"]; d = (b-a)/np.linalg.norm(b-a); past |= ((C-b)@d > cuffback) & (armw > .5)
    ck = M.cloth(N+"_kurta", col, "cotton", col2=motif, rough=.86, sheen=.12); tm = M.cloth(N+"_trim", trim, "sprig", col2=gold, scale=.22, rough=.55, sheen=.2)
    line = neck[2]-.004-vneck*np.clip(1-np.abs(C[:,0])/.072, 0, 1)*front; sel = (z > hipz-.06) & (z < line) & ~past
    def cuff(c):
        if abs(c.x) < .2: return None
        d = Vector(ax); d.x *= math.copysign(1, c.x); return d
    def shape(c):
        c = c.copy(); w = smoothstep(hipz+.12, hipz-.06, c[:,2])*(np.abs(c[:,0]) < .3); c[:,0] *= 1+.05*w; return c
    k = garment(ctx, "kurta", sel, lambda c: np.where(np.abs(c[:,0]) > .19, .0045, .0075+.004*smoothstep(neck[2]-.3, hipz, c[:,2])), [ck, tm], smooth=5, fold=.013, foldfreq=(8, 8, 13), seed=5, foldmask=lambda c: np.where(np.abs(c[:,0]) > .19, .45, .55), thick=.003, shape=shape, edges=26, trims=[(cuff, [(.001, .002), (.0015, .010), (.0, .012), (-.001, .003)], 1)])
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
    boots(ctx, M.leather(N+"_shoe", shoe), M.simple(N+"_sole", (.08, .05, .03), .8), height=.075, puff=.004)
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
def studs(ctx, mat, drop=True):
    ear = ctx["C"][gmask(ctx["base"], "ears")]
    for sg in (1, -1):
        q = ear[ear[:,0]*sg > 0]; lo = q[q[:,2] < q[:,2].min()+.012]; p = Vector((np.abs(lo[:,0]).max()*sg, lo[:,1].mean(), q[:,2].min()+.006)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0036, location=p, segments=18, ring_count=10); b = bpy.context.object; b.data.materials.append(mat); b.name = ctx["N"]+"_stud"; bone(ctx, b)
        if drop: bpy.ops.mesh.primitive_cone_add(radius1=.0058, radius2=.0012, depth=.009, location=p+Vector((sg*.001, 0, -.010)), vertices=24); b = bpy.context.object; b.data.materials.append(mat); b.name = ctx["N"]+"_jhumka"; bpy.ops.object.shade_smooth(); bone(ctx, b)
def bindi(ctx, col="#8e1220", r=.0030):
    v, top, cen = head_frame(ctx); e, hs = ctx["eyeL"], ctx["sp"]["head"]; h = _BVH[ctx["body"].name].ray_cast(Vector((0, -1, e[2]+.026*hs)), Vector((0, 1, 0))); bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=h[0]+Vector((0, -.0002, 0)), segments=24, ring_count=12); b = bpy.context.object; b.scale = (1, .22, 1); b.data.materials.append(M.simple(ctx["N"]+"_bindi", M.srgb(col), .45)); b.name = ctx["N"]+"_bindi"; bpy.ops.object.shade_smooth(); bone(ctx, b)

# ---------------------------------------------------------------- shared tailoring
def fullbvh(ctx):
    """collision surface of the whole body, including skin hidden under clothes"""
    from mathutils.bvhtree import BVHTree
    b = ctx["base"]; k = gmask(b, "body"); return BVHTree.FromPolygons([Vector(p) for p in ctx["C"]], [p.vertices[:] for p in b.data.polygons if all(k[i] for i in p.vertices)])
def buttons(ctx, on, xs, zs, r, mat, bn="spine02", lift=.002):
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([Vector(p) for p in coords(on.data)], [p.vertices[:] for p in on.data.polygons])
    for i, z in enumerate(zs):
        h = T.ray_cast(Vector((xs, -1, z)), Vector((0, 1, 0)))
        if h[0] is None: continue
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=h[0]+Vector((0, -lift, 0)), segments=16, ring_count=8); b = bpy.context.object; b.scale = (1, .45, 1); b.data.materials.append(mat); b.name = f"{ctx['N']}_btn{i}"; bpy.ops.object.shade_smooth(); bone(ctx, b, bn)

# ---------------------------------------------------------------- ISHAAN
def shirt_tex(dst, shirt, trouser, shoe):
    def f(a, u, v):
        S = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32); l = (a@np.array([.3, .59, .11], np.float32))[..., None]; tr = (u > .355) & (u < .715); sh = ((u < .31) & (v < .31)) | ((u > .71) & (u < .885) & (v < .2))
        base = S(shirt)*np.clip((l/.27)**.55, .55, 1.12); out = np.where(tr[..., None], S(trouser)*np.clip((l/.33)**.25, .72, 1.12), base); return np.where(sh[..., None], S(shoe)*np.clip(l*2.4, .4, 1.5), out)
    return retex(SHIRT+"male_casualsuit01_diffuse.png", dst, f)
def ishaan_wardrobe(ctx):
    N, J = ctx["N"], ctx["J"]; wear(ctx, "shirt", texmat(N+"_shirt", shirt_tex("ishaan_shirt.png", "#ece2cc", "#1d2540", "#4a2a18"), SHIRT+"male_casualsuit01_normal.png", .82, .3, nstr=1.3))
    w, e = J["joint-l-hand"], J["joint-l-elbow"]; d = Vector(w-e).normalized(); a = d.orthogonal().normalized(); c = d.cross(a); lea = M.leather(N+"_strap", "#5a3520"); st = metal(N+"_steel", "#c9b48a", .2)      # watch: his only accessory
    for i, k in enumerate((-.004, 0, .004)): tube(ctx, f"strap{i}", [Vector(w)-d*(.012+k)+(a*math.cos(t)*.036+c*math.sin(t)*.030) for t in np.linspace(0, 2*math.pi, 40, endpoint=False)], .0026, lea, "lowerarm02.L", True)
    _rco(ctx)
def ishaan_groom(ctx):
    sp = ctx["sp"]; short_hair(ctx, n=46000, part=.026, length=.072, side=.012, vol=1.15, back=1.05, sweep=.95, recede=.15, hl=.049, wave=.30, seed=11, stick=.18)
    hm = M.hairmat(ctx["N"]+"_brow", sp["hair"], sp["hair"], 0); brows(ctx, hm, n=520, thick=.0052, length=.0105, arch=.38, tilt=.0006); facial_hair(ctx, "beard", hm, n=15000, length=.0016, rad=.00011)
ISHAAN = dict(BASE, name="Ishaan", macro=dict(gender=1.0, age=.47, muscle=.60, weight=.44, proportions=.86, height=.60),
    face={"head/head-oval": .45, "chin/chin-width-incr": .08, "chin/chin-prominent-incr": .18, "chin/chin-bones-incr": .25, "cheek/l-cheek-bones-incr": .35, "nose/nose-scale-vert-incr": .10, "nose/nose-width1-decr": .30, "nose/nose-width2-decr": .22, "nose/nose-point-width-decr": .25, "eyebrows/eyebrows-trans-down": .20,
          "eyebrows/eyebrows-angle-down": .10, "eyes/l-eye-height2-incr": .22, "eyes/l-eye-corner2-up": .10, "mouth/mouth-lowerlip-volume-incr": .20, "mouth/mouth-upperlip-volume-incr": .10, "eyes/l-eye-bag-decr": .6, "head/head-age-decr": .3},
    head=1.09, eye=1.15, skin="#ac7f5e", blush="#9c4a36", blush_amt=.26, lip="#96584a", lip_amt=.45, iris="#4a2a16", scalp="#241712", skinmap=SK+"young_caucasian_male/young_lightskinned_male_diffuse.png",
    stubble=.42, hair="#0a0706", hair_tip="#140c09", grey=0, assets={"shirt": "clothes/male_casualsuit01/male_casualsuit01.mhclo", "shoes": "clothes/shoes04/shoes04.mhclo"}, hide=hide_under(-.125, -.004), wardrobe=ishaan_wardrobe, groom=ishaan_groom)

# ---------------------------------------------------------------- MEHER
def meher_wardrobe(ctx):
    from . import drape
    J, C, N, armw, neck, hipz = ctx["J"], ctx["C"], ctx["N"], ctx["armw"], ctx["neck"], ctx["hipz"]
    kurta(ctx, "#96122a", "#5f0a1a", "#e0b45a", "#c9923f", leg_="#6f0f20", vneck=.070, cuffback=-.10, shoe="#b98a45")
    drop = next(o for o in ctx["parts"] if o.name.endswith("_panel")); ctx["parts"].remove(drop); bpy.data.objects.remove(drop)     # knee panel is replaced by the anarkali skirt
    drape.make_skirt(ctx); drape.make_dupatta(ctx)
    g = metal(N+"_gold", "#e0b04e", .22); pts = neck_curve(ctx, .050); tube(ctx, "chain", pts, .0010, g, "spine01"); mid = Vector(pts[len(pts)//2]); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062, location=mid+Vector((0, -.003, -.006)), segments=20, ring_count=12); b = bpy.context.object; b.scale = (.8, .5, 1.2); b.data.materials.append(M.simple(N+"_garnet", (.35, .008, .02), .08)); b.name = N+"_pendant"; bpy.ops.object.shade_smooth(); bone(ctx, b, "spine01")
    for S, q in (("L", "l"), ("R", "r")):      # bangles
        w, e = J[f"joint-{q}-hand"], J[f"joint-{q}-elbow"]; d = Vector(w-e).normalized(); a = d.orthogonal().normalized(); c = d.cross(a)
        for i in range(5): tube(ctx, f"bangle{S}{i}", [Vector(w)-d*(.030+.0062*i)+(a*math.cos(t)+c*math.sin(t))*.0315 for t in np.linspace(0, 2*math.pi, 36, endpoint=False)], .0017, g if i % 2 == 0 else M.simple(N+"_glass", (.45, .01, .04), .06), "lowerarm02."+S, True)
    _rco(ctx)

def long_hair(ctx, n=60000, length=.50, seed=5, rad=.00021, wave=.011, steps=28):
    """centre-parted open hair: hugs the skull, falls behind the shoulders, one side brought forward"""
    sp = ctx["sp"]; N = ctx["N"]; v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hs = sp["head"]; x, y, z = v.T; ey, ez, earm = earinfo(ctx, v); neck = ctx["neck"]
    mat = M.hairmat(N+"_hair", sp["hair"], sp["hair_tip"], 0, .28); a = np.abs(x)/(.072*hs); fz = e[2]+.055*hs-.030*hs*np.clip(a-.55, 0, 1)
    w = (((z > fz) & (y < ey+.01) & (np.abs(x) < .062*hs) | (z > fz) & (y > ey-.05*hs) | (np.abs(x) > .050*hs) & (y > ey-.034*hs) & (z > e[2]+.004) | (y > ey+.004) & (z > ez-.034*hs)) & ~earm & (z > neck[2]+.03)).astype(float)
    paint(ctx, 'scalpmask', w); P, Nn, uv = sample(ctx["body"], w, n, seed); rng = np.random.default_rng(seed); bvh = fullbvh(ctx)
    gi = rng.choice(n, 2000, replace=False); G = np.zeros((len(gi), steps, 3)); sh = ctx["J"]["joint-l-shoulder"]
    for q, i in enumerate(gi):
        p = Vector(P[i]); nn = Vector(Nn[i]); s = 1 if p.x > 0 else -1; fr = float(np.clip((cen[1]-p.y)/(.07*hs), 0, 1)); L = length*(1+rng.normal()*.05)*(1-.10*fr); st = L/(steps-1); d = nn.copy()
        fwd = s < 0 and rng.random() < .50+.4*fr; jt = Vector(rng.normal(size=3))*.05; ph = rng.random()*.9+p.x*18; bx = .004+.082*rng.random()
        for k in range(steps):
            G[q, k] = p; t = k/(steps-1); on = p.z > ez+.004
            if on:      # on the skull: away from the parting, back over the ear, then down
                f = Vector((s*(.55+.5*fr), .85*(.35+fr), -.55-.9*(1-float(np.clip((p.z-e[2])/(.09*hs), 0, 1))))); f -= nn*f.dot(nn)*.95
            else:
                yt = (neck[1]-.105 if fwd else neck[1]+.075+.02*fr); xt = s*(.095 if fwd else bx); f = Vector(((xt-p.x)*4.5, (yt-p.y)*(5.5 if p.z > sh[2]-.03 else 1.5), -1))
            f = f.normalized()+jt; d = (d*.5+f*.5).normalized(); p = p+d*st; lo, no, _, dist = bvh.find_nearest(p)
            if lo is not None:
                h = (.0045+.010*math.sin(min(1, t*5)*math.pi/2)*(1+rng.random()*.35)) if p.z > neck[2]+.04 else .026+.010*rng.random(); sd = (p-lo).dot(no)
                if dist < .16 and sd < h: p = lo+no*h
                elif on and sd > h*1.6: p = p-no*((sd-h*1.6)*.7)
                nn = no
        tt = np.linspace(0, 1, steps); am = wave*np.clip((tt-.16)/.35, 0, 1)*(1+.5*tt); ang = tt*L*46+ph*2.2; G[q, :, 0] += am*np.sin(ang)*.9; G[q, :, 1] += am*np.cos(ang)*.8*(1 if not fwd else .5)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(gi)); [kd.insert(P[i], a_) for a_, i in enumerate(gi)]; kd.balance(); near = np.array([kd.find(Vector(r))[1] for r in P]); t = np.linspace(0, 1, steps); off = P-G[near, 0]
    pts = G[near]; pts = pts+off[:, None]*(1-.45*t**.7)[None, :, None]; pts += rng.normal(size=(n, 1, 3))*(.0022*t+.0045*t**3)[None, :, None]; sh_ = rng.uniform(.86, 1.0, n); idx = sh_[:, None]*t[None]*(steps-1); i0 = np.clip(idx.astype(int), 0, steps-2); fr_ = (idx-i0)[..., None]; r_ = np.arange(n)[:, None]; pts = pts[r_, i0]*(1-fr_)+pts[r_, i0+1]*fr_
    cu = bpy.data.hair_curves.new(N+"_hair"); cu.add_curves([steps]*n); cu.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel()); ra = cu.attributes.get("radius") or cu.attributes.new("radius", 'FLOAT', 'POINT'); ra.data.foreach_set("value", np.tile(rad*(1-.7*t**2.2), n).astype(np.float32))
    ua = cu.attributes.new("surface_uv_coordinate", 'FLOAT2', 'CURVE'); ua.data.foreach_set("vector", uv.astype(np.float32).ravel()); o = bpy.data.objects.new(N+"_hair", cu); ctx["body"].users_collection[0].objects.link(o); cu.materials.append(mat); cu.surface = ctx["body"]; cu.surface_uv_map = ctx["body"].data.uv_layers[0].name; o.parent = ctx["body"]
    from . import drape; drape.wind_modifier(o); ctx["hairpts"] = pts; return o
def meher_groom(ctx):
    long_hair(ctx); hm = M.hairmat(ctx["N"]+"_brow", ctx["sp"]["hair"], ctx["sp"]["hair"], 0); brows(ctx, hm, n=620, thick=.0036, length=.0078, arch=.62, rad=.00017, lift=.0015); g = metal(ctx["N"]+"_gold", "#e0b04e"); bindi(ctx, "#a3122b", .0024); studs(ctx, g)
MEHER = dict(BASE, name="Meher", macro=dict(gender=0.0, age=.46, muscle=.34, weight=.38, proportions=.90, height=.50, cupsize=.42, firmness=.6),
    face={"head/head-oval": .60, "cheek/l-cheek-bones-incr": .30, "cheek/l-cheek-volume-incr": .12, "nose/nose-width2-decr": .40, "nose/nose-width1-decr": .25, "nose/nose-point-width-decr": .40, "nose/nose-scale-vert-decr": .10, "eyes/l-eye-corner2-up": .30, "eyes/l-eye-height2-incr": .35, "eyes/l-eye-bag-decr": .8,
          "mouth/mouth-scale-horiz-decr": .22, "mouth/mouth-upperlip-volume-decr": .45, "mouth/mouth-upperlip-height-decr": .40, "mouth/mouth-lowerlip-height-decr": .20, "mouth/mouth-cupidsbow-incr": .35, "chin/chin-width-decr": .35, "head/head-age-decr": .4, "neck/neck-scale-horiz-decr": .30, "neck/neck-scale-vert-incr": .15},
    head=1.10, eye=1.21, skin="#c1916c", blush="#b8503f", blush_amt=.36, lip="#98363a", lip_amt=.66, iris="#5a3418", scalp="#1d120e", skinmap=SK+"young_caucasian_female/young_lightskinned_female_diffuse.png", hair="#0d0706", hair_tip="#2c160e", grey=0,
    hide=lambda C, J, armw: hide_under(-.095, -.13)(C, J, armw), wardrobe=meher_wardrobe, groom=meher_groom)
