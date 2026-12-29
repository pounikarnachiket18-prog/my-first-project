"""The cast. Every design here is original to this film."""
import numpy as np, math, bpy, bmesh
from mathutils import Vector, Matrix
from . import materials as M
from .characters import *
from .characters import _arm, _lap, _normals, _trim, _dup, _BVH

UP = np.array([0, 0, 1.]); 
def _rco(ctx):
    for o in ctx["parts"]:
        if o.type == 'MESH' and not o.data.attributes.get("rco"):
            c = coords(o.data); a = o.data.attributes.new("rco", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", c.astype(np.float32).ravel())

def head_frame(ctx):
    """landmarks for grooming"""
    C, J = ctx["C"], ctx["J"]; b = ctx["body"]; v = coords(b.data)
    head = v[v[:,2] > ctx["neck"][2]+.04]
    top = head[:,2].max(); cen = np.array([0, (head[:,1].min()+head[:,1].max())/2+.012, ctx["eyeL"][2]+.35*(top-ctx["eyeL"][2])])
    return v, top, cen

def brows(ctx, mat, n=420, length=.017, thick=.0062, lift=.0, arch=.35, width=1.0, rad=.00042, tilt=0):
    v, top, cen = head_frame(ctx); e = ctx["eyeL"]; hs = ctx["sp"]["head"]
    w = np.zeros(len(v)); cx = e[0]*1.06; hw = .0215*hs*width
    x = np.abs(v[:,0]); u = (x-cx)/hw
    zc = e[2]+.0235*hs+lift+thick*(arch*2*(u-u**3*.6)-.35*u*u)+tilt*u
    w = np.exp(-((v[:,2]-zc)/(thick*(.62-.28*np.clip(u, -1, 1))))**2)*(np.abs(u) < 1.0)*(v[:,1] < cen[1]-.05)
    # finer sampling: sample candidates then reject with the analytic mask
    P, Nn, uv = sample(ctx["body"], (np.abs(v[:,2]-e[2]-.0235*hs) < .02*hs)*(v[:,1] < cen[1]-.05)*(x < cx+hw*1.2)*(x > cx-hw*1.2)*1., n*14, 5)
    x = np.abs(P[:,0]); u = (x-cx)/hw; zc = e[2]+.0235*hs+lift+thick*(arch*2*(u-u**3*.6)-.35*u*u)+tilt*u
    k = np.exp(-((P[:,2]-zc)/(thick*(.62-.28*np.clip(u, -1, 1))))**2)*(np.abs(u) < 1); r = np.random.default_rng(3).random(len(P)) < k
    P, Nn, uv = P[r][:2*n], Nn[r][:2*n], uv[r][:2*n]
    def flow(p, n_, t):
        s = np.sign(p[0]); uu = (abs(p[0])-cx)/hw
        return np.array([s*1.0, .15, .55-.75*uu])+n_*.15
    return hair(ctx["body"], ctx["rig"], ctx["N"]+"_brows", P, Nn, uv, flow, lambda p: length, 160, rad, mat, steps=5, clump=.3, lift=.0012, seed=4, jitter=.1)

# ================================================================= ARTHUR
def arthur_hide(C, J, armw):
    z = C[:,2]; hand = armw > .5
    wr = np.linalg.norm(np.abs(C)*[1, 0, 1]-np.abs(J["joint-l-hand"])*[1, 0, 1], axis=1)
    low = z < J["joint-neck"][2]-.035
    hand_zone = np.zeros(len(C), bool)
    for s in "lr":
        a, b = J[f"joint-{s}-elbow"], J[f"joint-{s}-hand"]; d = (b-a)/np.linalg.norm(b-a)
        hand_zone |= ((C-b)@d > -.13) & (np.linalg.norm(C-b, axis=1) < .3) & hand
    return low & ~hand_zone

def arthur_wardrobe(ctx):
    J, C, N, armw, hipz, neck = ctx["J"], ctx["C"], ctx["N"], ctx["armw"], ctx["hipz"], ctx["neck"]
    z = C[:,2]; sp = ctx["sp"]; wr = J["joint-l-hand"]; el = J["joint-l-elbow"]; ax = (wr-el)/np.linalg.norm(wr-el)
    past = np.zeros(len(C), bool)
    for s in "lr":
        a, b = J[f"joint-{s}-elbow"], J[f"joint-{s}-hand"]; d = (b-a)/np.linalg.norm(b-a); past |= ((C-b)@d > -.002) & (armw > .5)
    knit = M.cloth(N+"_jumper", sp["c_jumper"], "knit", scale=.95, sheen=.4); rib = M.cloth(N+"_jumper_rib", sp["c_jumper"], "rib", scale=1.0, sheen=.4)
    def nk(c): return (0, 0, 1) if c.z > neck[2]-.12 and abs(c.x) < .03 else None
    def hem(c): return (0, 0, -1) if c.z < hipz+.08 and abs(c.x) < .03 else None
    def cuff(c):
        if abs(c.x) < .2: return None
        d = Vector(ax); d.x *= math.copysign(1, c.x); return d
    nzc = neck[2]
    def jshape(c):
        c = c.copy(); w = smoothstep(hipz+.32, hipz+.02, c[:,2])*(np.abs(c[:,0]) < .3)
        # drop straight from chest, relaxed fit
        c[:,0] *= 1+.07*w; c[:,1] = c[:,1]*(1+.10*w)+.012*w*(c[:,1] > 0); return c
    jmp = garment(ctx, "jumper", (z > hipz-.03) & (z < neck[2]+.005) & ~past, .013, [knit, rib], smooth=6, fold=.008, foldfreq=(7, 7, 16), seed=1, thick=.006,
            shape=jshape, trims=[(nk, [(.002, .012), (.004, .022), (.010, .010), (.007, -.008), (.004, -.022)], 1), (hem, [(-.001, .012), (0, .022), (0, .014)], 1), (cuff, [(-.013, .006), (-.002, .018), (0, .018)], 1)])
    # quilted gilet, open front
    q = M.cloth(N+"_gilet", sp["c_gilet"], "quilt", rough=.62, sheen=.1); lin = M.cloth(N+"_gilet_trim", sp["c_gilet2"], "cord", scale=1.2)
    if sp.get("logo", 1): M.stitched_logo(q, .146, neck[2]-.165, .082)
    front = C[:,1] < neck[1]
    sel = (z > hipz-.01) & (z < neck[2]+.005) & (armw < .62) & ~((np.abs(C[:,0]) < np.interp(z, [hipz, neck[2]-.06, neck[2]], [.042, .042, .062])) & front)
    def gshape(c):
        c = jshape(c); f = c[:,1] < neck[1]; w = smoothstep(neck[2]-.10, hipz, c[:,2]); c[:,0] += np.sign(c[:,0])*f*.018*w*np.exp(-(np.abs(c[:,0])/.12)**2); return c
    if sp.get("gilet", 1): gl = garment(ctx, "gilet", sel, .031, [q, lin], smooth=8, fold=.006, foldfreq=(6, 6, 12), seed=2, thick=.014, shape=gshape, edges=26)
    # corduroy trousers
    tr = M.cloth(N+"_trousers", sp["c_trousers"], "tweed", col2="#3a2c22", scale=.8)
    kn, an, hp = ctx["knee"], ctx["ank"], J["joint-l-upper-leg"]
    def tshape(c):
        c = c.copy()
        for s in (1, -1):
            m = (c[:,0]*s > .0); t = c[m]; zz = t[:,2]
            cx = np.interp(zz, [an[2], kn[2], hp[2]], [an[0], kn[0], hp[0]])*s; cy = np.interp(zz, [an[2], kn[2], hp[2]], [an[1]+.004, kn[1], hp[1]])
            d = np.stack([t[:,0]-cx, t[:,1]-cy], 1); r = np.linalg.norm(d, axis=1)+1e-6
            w = smoothstep(hp[2]-.02, hp[2]-.22, zz); tgt = np.interp(zz, [an[2], kn[2], hp[2]-.1], [.086, .079, .093])
            r2 = r*(1-w)+np.maximum(r, r*.35+tgt*.65)*w
            t[:,0] = cx+d[:,0]/r*r2; t[:,1] = cy+d[:,1]/r*r2; c[m] = t
        return c
    fm = lambda c: .35+.5*np.exp(-((c[:,2]-kn[2])/.07)**2)+1.6*np.exp(-((c[:,2]-an[2]-.06)/.06)**2)
    garment(ctx, "trousers", (z < hipz+.09) & (z > an[2]+.015) & (armw < .1), .010, [tr, tr], smooth=5, fold=.010, foldfreq=(6, 6, 24), seed=3, thick=.005, shape=tshape, foldmask=fm, trims=[(lambda c: (0, 0, -1) if c.z < .3 else None, [(.0, .012), (-.001, .010)], 1)])
    boots(ctx, M.leather(N+"_boot", sp["c_boot"]), M.simple(N+"_sole", (.06, .045, .035), .8), height=.128, puff=.008)
    _rco(ctx)

def arthur_groom(ctx):
    sp = ctx["sp"]; v, top, cen = head_frame(ctx); b = ctx["body"]; e = ctx["eyeL"]; m = ctx["mouth"]; hs = sp["head"]; nt = ctx["nt"]
    hm = M.hairmat(ctx["N"]+"_hair", sp["hair"], sp["hair_tip"], sp["grey"]); bm = M.hairmat(ctx["N"]+"_beard", sp["beard"], sp["beard_tip"], sp["grey"]*.9)
    x, y, z = v.T; yf = v[:,1].min()
    ear = ctx["C"][gmask(ctx["base"], "ears")]; ey = ear[:,1].mean(); ez = ear[:,2].mean()
    # hairline: swept back with temples
    a = np.abs(x)/(.075*hs)
    fy = cen[1]-.088*hs+.026*hs*np.exp(-((a-.70)/.20)**2)
    hl = np.where(y < ey-.012, 0, 0.)
    scal = ((z > e[2]+.046*hs) & (y > fy)) | ((y > ey+.004) & (z > ez-.030*hs)) | ((np.abs(x) > .055*hs) & (y > ey-.026*hs) & (z > e[2]+.004) & (y < ey+.01))
    earm = np.zeros(len(v), bool)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(ear)); [kd.insert(p, i) for i, p in enumerate(ear)]; kd.balance(); earm = np.array([kd.find(p)[2] < .001 for p in v])
    w = (scal & ~earm & (z > ctx["neck"][2]+.035)).astype(float)
    P, Nn, uv = sample(b, w, 15000, 1)
    def flow(p, n, t):
        s = np.sign(p[0]) or 1; f = np.clip((cen[1]-p[1])/(.08*hs), -1, 1); h = np.clip((p[2]-e[2])/(.10*hs), 0, 1)
        side = p[0]/(.07*hs)
        d = np.array([.42*side*h+.22*h, .95*np.clip(.55+f, .10, 1), -.95*np.clip(-f+.15, 0, 1)-.55*(1-h)])
        d[0] += math.sin(p[1]*62+p[0]*30)*.20
        return d+n*(.55*h*max(f, 0)*(1-t))
    ln = lambda p: (.030+.062*smoothstep(e[2]+.01, top-.01, np.array([p[2]]))[0])*hs*sp.get("hair_len", 1)
    hair(b, ctx["rig"], ctx["N"]+"_hair", P, Nn, uv, flow, ln, 520, .00036*sp.get("hair_thick", 1), hm, steps=11, clump=.72, lift=.007, seed=1, jitter=.12, hug=.8)
    if sp.get("beard_len", 1) == 0: brows(ctx, hm, n=380, thick=.0062, length=.014, arch=.3); return
    # beard: jaw, chin, moustache
    jaw = (z < m[2]+.032*hs) & (z > m[2]-.060*hs) & (y < ey-.004)
    line = m[2]+.012*hs+.030*hs*smoothstep(.030*hs, .062*hs, np.abs(x))+.03*hs*smoothstep(ey-.045*hs, ey-.012, y)
    lipd = np.sqrt((x/(.0265*hs))**2+((z-m[2])/(.0100*hs))**2); chinw = ((z < line) & (lipd > 1)).astype(float)*jaw
    under = (z < m[2]-.045*hs); chinw *= np.where(under, .5, 1)
    st = ((z > m[2]+.006*hs) & (z < nt[2]-.006*hs) & (np.abs(x) < .030*hs) & (y < cen[1]-.05)).astype(float)
    bw = np.clip(chinw*(.8 if sp.get('mous') else 1)+st*1.3*sp.get('mous', 1), 0, 3)*(z > ctx["neck"][2]+.02); lips = np.array([a.value for a in b.data.attributes["lipmask"].data]); bw *= (lips < .3)
    P, Nn, uv = sample(b, bw, 13000, 2)
    # crisp edges
    lipd = np.sqrt((P[:,0]/(.0255*hs))**2+((P[:,2]-m[2])/(.0085*hs))**2); ok = lipd > 1; P, Nn, uv = P[ok], Nn[ok], uv[ok]
    def bflow(p, n, t):
        s = np.sign(p[0]) or 1
        if p[2] > m[2]+.004*hs and abs(p[0]) < .034*hs: return np.array([s*1.0, -.10, -.62])+n*.22
        return np.array([-p[0]*3.0, -.16, -1.0])+n*(.42*(1-t))
    bl = lambda p: ((.0135*(sp.get('mous', 1)**1.0)/(sp.get('beard_len', 1) if sp.get('mous') else 1) if (p[2] > m[2]+.004*hs and abs(p[0]) < .034*hs) else .016+.014*math.exp(-(p[0]/(.03*hs))**2)*(p[2] < m[2])))*hs*sp.get("beard_len", 1)
    hair(b, ctx["rig"], ctx["N"]+"_beard", P, Nn, uv, bflow, bl, 700, .00030, bm, steps=7, clump=.34, lift=.003, seed=2, jitter=.16)
    brows(ctx, M.hairmat(ctx["N"]+"_brow", sp.get("brow", sp["hair"]), sp.get("brow", sp["hair_tip"]), sp["grey"]*.4), n=430, thick=.0068, length=.016, arch=.25)

ARTHUR = dict(name="Arthur", macro=dict(gender=1.0, age=.80, muscle=.50, weight=.42, proportions=.72, height=.62),
    face={"head/head-rectangular": .35, "head/head-scale-vert-incr": .15, "nose/nose-scale-vert-incr": .35, "nose/nose-hump-incr": .30, "nose/nose-point-width-incr": .35, "nose/nose-scale-depth-incr": .25,
          "cheek/l-cheek-bones-incr": .45, "cheek/l-cheek-volume-decr": .15, "chin/chin-width-incr": .25, "ears/l-ear-scale-incr": .35, "ears/l-ear-wing-incr": .30, "eyes/l-eye-corner2-down": .15, "eyes/l-eye-height2-incr": .3,
          "mouth/mouth-laugh-lines-out": .30, "mouth/mouth-scale-horiz-incr": .25, "eyebrows/eyebrows-trans-up": .15, "forehead/forehead-scale-vert-incr": .10, "mouth/mouth-angles-up": .25, "eyes/l-eye-bag-decr": .5},
    head=1.30, eye=1.26, skin="#d9a27c", blush="#c4614b", blush_amt=.55, lip="#b0685a", lip_amt=.55, iris="#3a626b", lash_col=(.10, .06, .04), lashes="12", scalp="#6b5138",
    hair="#2e2017", hair_tip="#4a3424", beard="#33231a", beard_tip="#523a29", grey=.16,
    c_jumper="#d8c9a8", c_gilet="#24394a", c_gilet2="#8a5a34", c_trousers="#6a5240", c_boot="#7a4a28", hide=arthur_hide, wardrobe=arthur_wardrobe, groom=arthur_groom)
ARTHUR_OLD = {**ARTHUR, "name": "ArthurOld", "macro": {**ARTHUR["macro"], "age": 1.0, "weight": .38, "muscle": .38}, "face": {**ARTHUR["face"], "head/head-age-incr": .8, "eyes/l-eye-bag-incr": .3, "eyes/l-eye-height2-incr": .55, "eyes/l-eye-height1-incr": .3, "eyes/l-eye-height3-incr": .3, "eyes/l-eye-bag-decr": 0.0, "mouth/mouth-laugh-lines-out": .7, "neck/neck-double-incr": .15},
    "brow": "#8d8273", "wrinkle": 1.0, "hair": "#c9c4b8", "hair_tip": "#efebe0", "beard": "#cbc6ba", "beard_tip": "#f2efe6", "grey": .75, "scalp": "#d2a184", "hair_len": 1.08, "beard_len": 1.25, "blush_amt": .65, "skin": "#d6a07c"}

# ================================================================= CLARA
def clara_hide(C, J, armw):
    z = C[:,2]; hand = armw > .5; low = z < J["joint-neck"][2]-.075; hz = np.zeros(len(C), bool)
    for s in "lr":
        a, b = J[f"joint-{s}-elbow"], J[f"joint-{s}-hand"]; d = (b-a)/np.linalg.norm(b-a); hz |= ((C-b)@d > -.09) & (np.linalg.norm(C-b, axis=1) < .32) & hand
    shin = (z < J["joint-l-knee"][2]) & (z > .10)
    return low & ~hz & ~shin

def clara_wardrobe(ctx):
    J, C, N, armw, hipz, neck = ctx["J"], ctx["C"], ctx["N"], ctx["armw"], ctx["hipz"], ctx["neck"]
    z = C[:,2]; sp = ctx["sp"]; kn, an = ctx["knee"], ctx["ank"]
    past = np.zeros(len(C), bool); el = J["joint-l-elbow"]; wr = J["joint-l-hand"]; ax = (wr-el)/np.linalg.norm(wr-el)
    for s in "lr":
        a, b = J[f"joint-{s}-elbow"], J[f"joint-{s}-hand"]; d = (b-a)/np.linalg.norm(b-a); past |= ((C-b)@d > -.055) & (armw > .5)
    dr = M.cloth(N+"_dress", sp["c_dress"], "sprig", col2=sp["c_dress2"], rough=.8, sheen=.15); band = M.cloth(N+"_band", sp["c_dress"], "plain")
    waist = hipz+.115; torso = (armw < .2) & (z > .3) & (z < waist+.05)
    # body envelope as ellipses per height, never narrowing on the way down: the skirt hangs from the widest point above it
    zs = np.linspace(waist, kn[2]-.13, 24); cy0 = None; env = []
    base = C[:len(ctx["tights"])][ctx["tights"][:len(C)] & torso]
    for zz in zs:
        q = base[np.abs(base[:,2]-zz) < .022]
        env.append((np.abs(q[:,0]).max(), q[:,1].min(), q[:,1].max()) if len(q) > 6 else env[-1])
    env = np.array(env); env[:,0] = np.maximum.accumulate(env[:,0]); env[:,1] = np.minimum.accumulate(env[:,1]); env[:,2] = np.maximum.accumulate(env[:,2]); cyw = (env[0,1]+env[0,2])/2
    for _ in range(3): env[1:-1] = env[1:-1]*.5+(env[2:]+env[:-2])*.25
    garment(ctx, "bodice", (z > waist-.03) & (z < neck[2]+.012-.055*np.exp(-(C[:,0]/.06)**2)*(C[:,1] < neck[1])) & (armw < .45), .007, [dr, band], edges=20, smooth=4, fold=.003, foldfreq=(12, 12, 8), seed=5, thick=.004)
    def ring(c, off):
        th = np.arctan2(c[:,0], -(c[:,1]-cyw)); ax_, bf, bb = env[0,0]+off, cyw-env[0,1]+off, env[0,2]-cyw+off; by = np.where(np.cos(th) > 0, bf, bb)
        r = 1/np.sqrt((np.sin(th)/ax_)**2+(np.cos(th)/by)**2); return th, r
    # sash: a clean band closing the bodice/skirt join, weighted to the hips and lower spine
    A_ = 96; prof = [(-.030, .021), (-.026, .027), (-.010, .0295), (.008, .029), (.022, .024), (.026, .017)]; th0 = np.linspace(-math.pi, math.pi, A_, endpoint=False); V = []
    for dz, off in prof:
        _, r = ring(np.stack([np.sin(th0), cyw-np.cos(th0), th0*0], 1), off); V += [(math.sin(a)*q, cyw-math.cos(a)*q, waist+dz+.0015*math.sin(a*5+dz*90)) for a, q in zip(th0, r)]
    F = [(k*A_+i, k*A_+(i+1) % A_, (k+1)*A_+(i+1) % A_, (k+1)*A_+i) for k in range(len(prof)-1) for i in range(A_)]
    me = bpy.data.meshes.new(N+"_sash"); me.from_pydata(V, [], F); sash = bpy.data.objects.new(N+"_sash", me); ctx["body"].users_collection[0].objects.link(sash)
    me.materials.append(M.cloth(N+"_ribbon", sp["c_ribbon"], "plain", rough=.5)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    g = sash.vertex_groups.new(name="spine05" if "spine05" in ctx["rig"].data.bones else "root"); g.add(range(len(V)), 1., 'REPLACE'); _arm(sash, ctx["rig"])
    q = sash.modifiers.new("t", 'SOLIDIFY'); q.thickness = .003; ctx["parts"].append(sash)
    # full skirt from the skirt guide, re-shaped into soft pleats
    sk = C[ctx["skirt"]]; zt, zb = sk[:,2].max(), sk[:,2].min()
    def sshape(c):
        c = c.copy(); t = np.clip((c[:,2].max()-c[:,2])/(c[:,2].max()-c[:,2].min()), 0, 1); th = np.arctan2(c[:,0], -(c[:,1]-cyw)); u = np.linspace(0, 1, 24)
        fl = .016+.105*t**1.05; ax_ = np.interp(t, u, env[:,0])+fl; bf = cyw-np.interp(t, u, env[:,1])+fl; bb = np.interp(t, u, env[:,2])-cyw+fl*.9
        by = np.where(np.cos(th) > 0, bf, bb); r = 1/np.sqrt((np.sin(th)/ax_)**2+(np.cos(th)/by)**2)
        pl = 1+(.045*np.sin(th*17+2*np.sin(th*3))+.025*np.sin(th*7+1))*np.clip(t*1.4, 0, 1)**.8
        c[:,0] = np.sin(th)*r*pl; c[:,1] = cyw-np.cos(th)*r*pl; c[:,2] = waist-(waist-(kn[2]-.13))*t; return c
    skirt = garment(ctx, "skirt", z > -1, .006, [dr, dr], smooth=2, fold=.004, foldfreq=(8, 8, 3), seed=6, thick=.004, shape=sshape, src=ctx["skirt"], sub=2)
    # smooth, continuous skirt weights: hips at the waist, easing into both thighs lower down (no step at the seat)
    c = coords(skirt.data); wl = .75*smoothstep(waist-.04, waist-.45, c[:,2]); left = smoothstep(-.12, .12, c[:,0])
    hipw = "spine05" if "spine05" in ctx["rig"].data.bones else "root"; skirt.vertex_groups.clear()
    for nm, ww in ((hipw, 1-wl), ("upperleg01.L", wl*left), ("upperleg01.R", wl*(1-left))):
        g = skirt.vertex_groups.new(name=nm); [g.add([i], float(q), 'REPLACE') for i, q in enumerate(ww) if q > 1e-3]
    # cardigan
    kn_m = M.cloth(N+"_cardigan", sp["c_cardi"], "knit", scale=1.15, sheen=.45, soft=.8); rb = M.cloth(N+"_cardi_rib", sp["c_cardi"], "rib", scale=1.1, sheen=.45)
    front = C[:,1] < neck[1]; opening = np.interp(z, [waist, neck[2]-.1, neck[2]], [.052, .046, .058])
    sel = (z > waist+.022) & (z < neck[2]+.004) & ~past & ~((np.abs(C[:,0]) < opening) & front)
    def cuff(c):
        if abs(c.x) < .2: return None
        d = Vector(ax); d.x *= math.copysign(1, c.x); return d
    def edge(c): return (0, 0, -1) if abs(c.x) < .1 else None
    garment(ctx, "cardigan", sel, .015, [kn_m, rb], smooth=5, fold=.006, foldfreq=(8, 8, 18), seed=7, thick=.006, edges=22, trims=[(cuff, [(-.004, .006), (0, .016), (0, .012)], 1)])
    boots(ctx, M.leather(N+"_boot", sp["c_boot"]), M.simple(N+"_sole", (.10, .07, .05), .8), height=.155, puff=.007)
    _rco(ctx)

def straw_hat(ctx, ribbon):
    v, top, cen = head_frame(ctx); hs = ctx["sp"]["head"]; N = ctx["N"]
    m, nt, b = M.new(N+"_straw")
    if nt:
        L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); g = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(M.attr(nt, "rco").outputs['Vector'], g.inputs[0])
        w = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(g.outputs[0], w.inputs[0]); w.inputs[1].default_value = 1100; s = M.N(nt, 'ShaderNodeMath', operation='SINE'); L.new(w.outputs[0], s.inputs[0])
        w2 = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(g.outputs[1], w2.inputs[0]); w2.inputs[1].default_value = 700; s2 = M.N(nt, 'ShaderNodeMath', operation='SINE'); L.new(w2.outputs[0], s2.inputs[0])
        h = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(s.outputs[0], h.inputs[0]); L.new(s2.outputs[0], h.inputs[1]); L.new(s.outputs[0], h.inputs[2])
        L.new(M.ramp(nt, h.outputs[0], [(0, M.srgb("#a8803f")), (.6, M.srgb("#e3c583")), (1, M.srgb("#f1dca4"))]), b.inputs['Base Color']); L.new(M.bump(nt, h.outputs[0], .5, .002), b.inputs['Normal']); b.inputs['Roughness'].default_value = .7
    A = 72; prof = [(.0, .078), (.040, .076), (.066, .066), (.082, .044), (.088, .010), (.091, -.006), (.110, -.010), (.140, -.013), (.170, -.012), (.190, -.006), (.193, -.004)]
    prof = [(r*hs*.98, z*hs) for r, z in prof]
    V, F, R = [], [], []
    for r, zz in prof:
        for i in range(A):
            th = 2*math.pi*i/A; wob = (.010*math.sin(th*2+.6)+.007*math.sin(th*3+2))*max(0, (r/hs-.10)/.09)
            V.append((r*math.sin(th)*.97, r*math.cos(th)*1.08, zz+wob*hs)); R.append((r*.9, th*.088*hs, 0))
    n = A
    F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(1, len(prof)-1) for i in range(n)]+[tuple(range(n, 2*n))]
    def mk(nm, V, F, mat, R):
        me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); o = bpy.data.objects.new(nm, me); ctx["body"].users_collection[0].objects.link(o); me.materials.append(mat)
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); a = me.attributes.new("rco", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", np.array(R, np.float32).ravel()); return o
    hat = mk(N+"_hat", V, F, m, R); s = hat.modifiers.new("t", 'SOLIDIFY'); s.thickness = .004; s = hat.modifiers.new("s", 'SUBSURF'); s.levels = 0; s.render_levels = 1
    RV, RF = [], []
    for zz, r in ((-.001, .0925), (.004, .0935), (.022, .0915), (.027, .0895)):
        for i in range(A): th = 2*math.pi*i/A; RV.append((r*hs*math.sin(th)*.97*.985, r*hs*math.cos(th)*1.08*.985, zz*hs))
    RF = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(3) for i in range(n)]; rb = mk(N+"_ribbon", RV, RF, ribbon, RV); s = rb.modifiers.new("t", 'SOLIDIFY'); s.thickness = .0015
    T = Matrix.Translation((0, cen[1]+.012*hs, top-.043*hs))@Matrix.Rotation(math.radians(-13), 4, 'X')@Matrix.Rotation(math.radians(4), 4, 'Y')
    for o in (hat, rb):
        o.parent = ctx["rig"]; o.parent_type = 'BONE'; o.parent_bone = "head"; bpy.context.view_layer.update(); o.matrix_world = T; ctx["parts"].append(o)

def clara_groom(ctx):
    sp = ctx["sp"]; v, top, cen = head_frame(ctx); b = ctx["body"]; e = ctx["eyeL"]; m = ctx["mouth"]; hs = sp["head"]; x, y, z = v.T
    hm = M.hairmat(ctx["N"]+"_hair", sp["hair"], sp["hair_tip"], sp["grey"])
    ear = ctx["C"][gmask(ctx["base"], "ears")]; ey = ear[:,1].mean(); ez = ear[:,2].mean()
    scal = ((z > e[2]+.052*hs) & (y > cen[1]-.073*hs)) | ((y > ey-.006) & (z > ez-.022*hs)) | ((np.abs(x) > .052*hs) & (y > ey-.034*hs) & (z > e[2]+.006))
    from mathutils.kdtree import KDTree
    kd = KDTree(len(ear)); [kd.insert(p, i) for i, p in enumerate(ear)]; kd.balance(); earm = np.array([kd.find(p)[2] < .001 for p in v])
    w = (scal & ~earm & (z < top-.056*hs)).astype(float); P, Nn, uv = sample(b, w, 21000, 1)
    part = .022*hs; zend = m[2]-.034*hs
    def flow(p, n, t):
        s = 1 if p[0] > part else -1
        h = np.clip((p[2]-e[2])/(.09*hs), 0, 1); back = np.clip((p[1]-cen[1])/(.08*hs), -1, 1); low = np.clip((m[2]+.012*hs-p[2])/(.05*hs), 0, 1)
        d = np.array([s*.75*h+.07*math.sin(p[2]*55+p[1]*25), .30*back*h+(.10 if back < 0 else 0), -1.0])
        d[0] -= np.sign(p[0])*.75*low; d[1] -= .35*low*back
        return d
    ln = lambda p: np.clip((p[2]-zend)*1.05+.050*hs*np.clip((p[2]-e[2])/(.09*hs), 0, 1), .045, .30)
    hair(b, ctx["rig"], ctx["N"]+"_hair", P, Nn, uv, flow, ln, 620, .00036, hm, steps=18, clump=.66, lift=.0042, seed=3, jitter=.05, hug=.92)
    if sp.get("crown"):    # only for shots where the hat comes off; kept as its own object so it can be hidden under the hat
        w = (scal & ~earm & (z > top-.066*hs)).astype(float); P, Nn, uv = sample(b, w, 11000, 5)
        def cflow(p, n, t): s = 1 if p[0] > part else -1; return np.array([s*(1.0+.05*math.sin(p[1]*60)), .45*np.clip((p[1]-cen[1])/(.08*hs), -1, 1), -.55])
        o = hair(b, ctx["rig"], ctx["N"]+"_crown", P, Nn, uv, cflow, lambda p: .125*hs, 420, .00038, hm, steps=12, clump=.6, lift=.0032, seed=8, jitter=.04, hug=.95); ctx["parts"].append(o)
    brows(ctx, hm, n=230, thick=.0042, length=.012, arch=.55, lift=.002, rad=.00034)
    if sp.get("hat", 1): straw_hat(ctx, M.cloth(ctx["N"]+"_ribbon", sp["c_ribbon"], "plain", rough=.5))

CLARA = dict(name="Clara", macro=dict(gender=0.0, age=.70, muscle=.42, weight=.50, proportions=.70, height=.52, cupsize=.42, firmness=.6),
    face={"head/head-oval": .5, "cheek/l-cheek-bones-incr": .5, "cheek/l-cheek-volume-incr": .45, "nose/nose-point-up": .35, "nose/nose-scale-vert-decr": .25, "nose/nose-width2-decr": .2, "eyes/l-eye-corner2-up": .2,
          "mouth/mouth-scale-horiz-incr": .45, "mouth/mouth-angles-up": .45, "mouth/mouth-lowerlip-volume-incr": .3, "chin/chin-width-decr": .2, "chin/chin-height-decr": .15, "mouth/mouth-dimples-in": .5, "eyes/l-eye-bag-decr": .6, "head/head-age-decr": .35, "torso/torso-scale-horiz-decr": .45, "arms/l-upperarm-fat-decr": .4, "arms/l-upperarm-shoulder-muscle-decr": .5},
    head=1.31, eye=1.32, skin="#e3b08c", blush="#d9705c", blush_amt=.55, lip="#bf5f57", lip_amt=.75, iris="#6d4a24", freckle=.8, lash_col=(.03, .018, .012), scalp="#3a2519",
    hair="#20130d", hair_tip="#3a2216", grey=.03, c_dress="#efe4cd", c_dress2="#6f8f63", c_cardi="#d0694f", c_boot="#8a5733", c_ribbon="#5f8a6a", hide=clara_hide, wardrobe=clara_wardrobe, groom=clara_groom)

# ================================================================= friends and passers-by (recognisable at a glance by build, hair and colour)
_F = {k: v for k, v in ARTHUR["face"].items() if not k.startswith(("nose/nose-hump", "head/head-rect"))}
BEN = {**ARTHUR, "name": "Ben", "macro": dict(gender=1.0, age=.72, muscle=.62, weight=.70, proportions=.55, height=.44), "face": {**_F, "head/head-round": .6, "nose/nose-scale-horiz-incr": .5, "cheek/l-cheek-volume-incr": .5, "chin/chin-width-incr": .5}, "skin": "#dba084", "blush_amt": .8, "iris": "#5b4a2c",
    "hair": "#7a4424", "hair_tip": "#a8683a", "grey": .10, "hair_len": .72, "beard_len": 0, "scalp": "#a06a48", "c_jumper": "#a4532c", "gilet": 0, "logo": 0, "c_trousers": "#4c5560", "c_boot": "#4a3526"}
_G = {k: v for k, v in CLARA["face"].items()}
MAEVE = {**CLARA, "name": "Maeve", "macro": dict(gender=0.0, age=.92, muscle=.45, weight=.40, proportions=.62, height=.74, cupsize=.38, firmness=.5), "face": {**_G, "head/head-age-decr": 0., "nose/nose-scale-vert-incr": .3, "head/head-oval": .7}, "skin": "#dba98c", "freckle": .3, "iris": "#4c6a52",
    "hair": "#b9b6ae", "hair_tip": "#e4e1d8", "grey": .7, "scalp": "#cfa287", "hat": 0, "crown": 1, "c_jumper": "#e2d3b2", "c_gilet": "#5d6b3c", "c_gilet2": "#8a5a34", "logo": 0, "c_trousers": "#5a4638", "c_boot": "#5e3d27", "hide": arthur_hide, "wardrobe": arthur_wardrobe}
IMOGEN = {**CLARA, "name": "Imogen", "macro": dict(gender=0.0, age=.62, muscle=.5, weight=.44, proportions=.68, height=.56, cupsize=.40, firmness=.6), "face": {**_G, "head/head-round": .3, "cheek/l-cheek-bones-incr": .7}, "skin": "#9a6747", "blush": "#8c3f34", "lip": "#8a463f", "freckle": 0., "iris": "#3a2413",
    "hair": "#17100c", "hair_tip": "#2c1d14", "grey": .0, "scalp": "#2a1a12", "hat": 0, "crown": 1, "c_jumper": "#c9793a", "c_gilet": "#e3d6b8", "c_gilet2": "#8a5a34", "logo": 0, "c_trousers": "#3f4a57", "c_boot": "#5e3d27", "hide": arthur_hide, "wardrobe": arthur_wardrobe}
WALKER = {**CLARA, "name": "Walker", "macro": dict(gender=0.0, age=.60, muscle=.5, weight=.48, proportions=.62, height=.50, cupsize=.40, firmness=.6), "face": {**_G}, "hair": "#8a5a2e", "hair_tip": "#c08a4c", "scalp": "#8a6244", "hat": 0, "crown": 1, "c_jumper": "#7a8f9c", "gilet": 0, "c_gilet": "#b8862f", "c_gilet2": "#8a5a34", "logo": 0, "c_trousers": "#3e4652", "c_boot": "#5a5f3c", "hide": arthur_hide, "wardrobe": arthur_wardrobe}
