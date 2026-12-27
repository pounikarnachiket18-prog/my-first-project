"""Original procedural spring flora. All meshes generated here; bark is CC0 scan."""
import bpy, numpy as np, math, random
from mathutils import Vector, Matrix, Quaternion
from . import materials as M
_c = {}
def _mesh(name, V, F, mats, mi=None, smooth=True, attrs=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = [tuple(f) for f in F] if not isinstance(F, np.ndarray) else F
    me.from_pydata(V.tolist() if len(V) < 5e4 else V, [], F.tolist() if isinstance(F, np.ndarray) else F)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
    for k, a in (attrs or {}).items():
        t = 'FLOAT' if np.ndim(a) == 1 else 'FLOAT_VECTOR'; at = me.attributes.new(k, t, 'POINT'); at.data.foreach_set("value" if t == 'FLOAT' else "vector", np.asarray(a, np.float32).ravel())
    me.update(); return me

def leafmat(name, c1, c2, trans=.45, rough=.5, tint=.22, big=0):
    """two-sided foliage: principled + translucent, hue varied per leaf ('lv') and per instance"""
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; lv = M.attr(nt, "lv").outputs['Fac']; c = M.mix(nt, M.srgb(c1), M.srgb(c2), lv)
    oi = M.N(nt, 'ShaderNodeObjectInfo'); hsv = M.N(nt, 'ShaderNodeHueSaturation'); L.new(c, hsv.inputs['Color'])
    mr = M.N(nt, 'ShaderNodeMapRange'); L.new(oi.outputs['Random'], mr.inputs[0]); mr.inputs[3].default_value = 1-tint; mr.inputs[4].default_value = 1+tint; L.new(mr.outputs[0], hsv.inputs['Value'])
    mh = M.N(nt, 'ShaderNodeMapRange'); L.new(oi.outputs['Random'], mh.inputs[0]); mh.inputs[3].default_value = .488; mh.inputs[4].default_value = .512; L.new(mh.outputs[0], hsv.inputs['Hue'])
    c = hsv.outputs[0]
    L.new(c, b.inputs['Base Color']); M.val(b, Roughness=rough); b.inputs['Specular IOR Level'].default_value = .3
    t = M.N(nt, 'ShaderNodeBsdfTranslucent'); L.new(c, t.inputs[0]); mx = M.N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = trans; L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2])
    o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); L.new(mx.outputs[0], o.inputs[0]); return m

def barkmat(name, tex, tint=(1, 1, 1), moss=.35, scale=.5):
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); uv = M.scaled(nt, tc.outputs['Object'], scale)
    c = M.mix(nt, M.image(nt, tex+"_col.jpg", uv), tint, 1., 'MULTIPLY'); g = M.N(nt, 'ShaderNodeRGBToBW'); L.new(M.image(nt, tex+"_col.jpg", uv), g.inputs[0])
    n = M.noise(nt, .9, 4, tc.outputs['Object']); ge = M.N(nt, 'ShaderNodeNewGeometry')
    c = M.mix(nt, c, M.srgb("#5d7a34"), M.ramp(nt, n.outputs[0], [(.52, (0,)*3), (.70, (moss,)*3)]))
    L.new(c, b.inputs['Base Color']); L.new(M.bump(nt, g.outputs[0], .7, .03), b.inputs['Normal']); b.inputs['Roughness'].default_value = .9; return m

# -------------------------------------------------------------- trees
class Tree:
    def __init__(s, seed): s.r = random.Random(seed); s.V = []; s.F = []; s.tips = []
    def tube(s, pts, rad, n):
        base = len(s.V); prev = None
        for i, (p, r) in enumerate(zip(pts, rad)):
            d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
            if prev is None: a = d.orthogonal().normalized()
            else: a = (prev-d*prev.dot(d)).normalized()
            prev = a; b = d.cross(a)
            for k in range(n):
                t = 2*math.pi*k/n; rr = r
                s.V.append(p+(a*math.cos(t)+b*math.sin(t))*rr)
        for i in range(len(pts)-1):
            for k in range(n): s.F.append((base+i*n+k, base+i*n+(k+1) % n, base+(i+1)*n+(k+1) % n, base+(i+1)*n+k))
    def limb(s, p, d, L, r, lvl, sp):
        q = s.r; seg = max(4, int(7-lvl)); pts = [p.copy()]; rad = [r]; dd = d.copy(); wob = sp["gnarl"][min(lvl, 3)]
        for i in range(seg):
            j = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1)))*wob
            dd = (dd+j+Vector((0, 0, sp["trop"][min(lvl, 3)]*(1 if lvl else .3)))).normalized(); p = p+dd*(L/seg); pts.append(p.copy())
            rad.append(r*(1-(i+1)/seg*sp["taper"][min(lvl, 3)]))
        if lvl == 0: rad[0] *= 1.55; pts.insert(1, pts[0].lerp(pts[1], .28)); rad.insert(1, r*1.08)
        s.tube(pts, rad, max(3, 10-lvl*2) if lvl else 14)
        if lvl >= sp["levels"]-1: s.tips += [(pts[i], (pts[i]-pts[i-1]).normalized(), lvl) for i in range(2, len(pts))]
        if lvl >= sp["levels"]:
            s.tips += [(pts[i], (pts[i]-pts[i-1]).normalized(), lvl) for i in range(1, len(pts))]; return
        nb = sp["n"][lvl]; st = sp["start"][lvl]; ph = q.random()*6.28
        for b in range(nb):
            t = st+(1-st)*((b+q.random()*.7)/nb); t = min(t, .99); x = t*(len(pts)-1); i = min(int(x), len(pts)-2); bp = pts[i].lerp(pts[i+1], x-i); br = rad[i]+(rad[i+1]-rad[i])*(x-i)
            ax = (pts[i+1]-pts[i]).normalized(); ph += 2.4+q.uniform(-.5, .5); o = ax.orthogonal().normalized(); o.rotate(Quaternion(ax, ph))
            an = math.radians(q.gauss(sp["ang"][lvl], 8)); nd = (ax*math.cos(an)+o*math.sin(an)).normalized()
            s.limb(bp, nd, L*sp["ratio"][lvl]*q.uniform(.75, 1.15)*(1.15-.45*t if lvl == 0 else 1), min(br*.72, r*.55), lvl+1, sp)
        # leader continues
        s.limb(pts[-1], dd, L*sp["ratio"][lvl]*.8, rad[-1]*.95, lvl+1, sp)

LEAF = {  # outline (x half-width, y along) for one side
 "oak": [(0, 0), (.22, .28), (.13, .38), (.33, .62), (.18, .72), (0, 1)],
 "oval": [(0, 0), (.20, .25), (.24, .5), (.15, .8), (0, 1)], "slim": [(0, 0), (.07, .3), (.07, .6), (0, 1)],
 "maple": [(0, 0), (.38, .12), (.24, .36), (.55, .55), (.22, .62), (0, 1)], "petal": [(0, 0), (.42, .55), (0, 1)]}
def blossom_geo():
    """five notched petals around a centre, cupped, facing along +Y (away from the twig)"""
    V, F = [], []
    for i in range(5):
        a = i*2*math.pi/5; u, w = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = len(V)
        for r, k in ((.03, 0), (.24, .15), (.43, .21), (.50, .09), (.455, 0), (.50, -.09), (.43, -.21), (.24, -.15)): q = u*r+w*k; V.append((q[0], .55*r*r+.02*(i % 2), q[1]))
        F.append(list(range(o, o+8)))
    return np.array(V, float), F
def leaf_geo(kind):
    if kind == "blossom": return blossom_geo()
    o = LEAF[kind]; n = len(o); V = [(0, y, 0) for _, y in o]+[(x, y, -abs(x)*.35) for x, y in o[1:-1]]+[(-x, y, -abs(x)*.35) for x, y in o[1:-1]]; F = []
    def R(i): return 0 if i == 0 else (n-1 if i == n-1 else n+i-1)
    def Lf(i): return 0 if i == 0 else (n-1 if i == n-1 else n+(n-2)+i-1)
    for i in range(n-1):
        for S, fl in ((R, 0), (Lf, 1)):
            f = [i, S(i), S(i+1), i+1]; f = list(dict.fromkeys(f)); 
            if len(f) > 2: F.append(f[::-1] if fl else f)
    V = np.array(V, float); V[:,2] -= .12*V[:,1]**2; return V, F
def leaves(tips, kind, per, size, spread, seed, droop=.3, up=.5, cap=None):
    """scatter leaves around twig tips -> V,F,lv"""
    rng = np.random.default_rng(seed); lvV, lF = leaf_geo(kind); P = np.array([t[0][:] for t in tips]); D = np.array([t[1][:] for t in tips])
    if cap and len(P)*per > cap: k = rng.choice(len(P), cap//per, replace=False); P, D = P[k], D[k]
    P = np.repeat(P, per, 0); D = np.repeat(D, per, 0); N = len(P); g = rng.normal(size=(N, 3)); g /= np.linalg.norm(g, axis=1)[:,None]
    pos = P+g*spread*rng.random((N, 1))**.5; y = g*.8+D*.6; y[:,2] -= droop; y /= np.linalg.norm(y, axis=1)[:,None]
    nz = rng.normal(size=(N, 3))*.55; nz[:,2] += up*2; x = np.cross(y, nz); x /= np.linalg.norm(x, axis=1)[:,None]+1e-9; z = np.cross(x, y)
    s = size*rng.uniform(.7, 1.25, N)[:,None,None]; V = pos[:,None]+s*(lvV[None,:,0:1]*x[:,None]+lvV[None,:,1:2]*y[:,None]+lvV[None,:,2:3]*z[:,None])
    m = len(lvV); F = [tuple(i*m+k for k in f) for i in range(N) for f in lF]; lv = np.repeat(rng.random(N), m)
    if kind == "blossom": lv = np.clip((lv.reshape(N, m)*.55+.45)*np.tile([.05, .55, 1, 1, 1, 1, 1, .55], 5), 0, 1).reshape(-1)      # deeper pink at the heart of each flower
    return V.reshape(-1, 3), F, lv
SPEC = {
 "oak": dict(levels=3, n=(9, 6, 5), start=(.42, .25, .2), ang=(66, 50, 48), ratio=(1.02, .56, .52), gnarl=(.07, .20, .24, .25), trop=(.05, .10, .06, .0), taper=(.45, .6, .7, .85), H=(3.7, .40), bark=("jolcham_oak_bark_01", (1, .95, .88)), leaf=("oak", 8, .23, .62), col=("#4c7a22", "#a9bf4a")),
 "woodoak": dict(levels=3, n=(8, 5, 5), start=(.66, .25, .2), ang=(58, 50, 48), ratio=(.52, .58, .52), gnarl=(.05, .20, .24, .25), trop=(.03, .10, .06, .0), taper=(.45, .6, .7, .85), H=(8.5, .30), bark=("jolcham_oak_bark_01", (1.5, 1.35, 1.15)), leaf=("oak", 6, .24, .7), col=("#5f8f26", "#c4d653")),
 "cherry": dict(levels=3, n=(7, 6, 5), start=(.42, .25, .2), ang=(56, 48, 45), ratio=(.95, .60, .55), gnarl=(.09, .16, .20, .22), trop=(.05, .08, .03, .0), taper=(.45, .6, .7, .85), H=(2.4, .19), bark=("sakura_bark", (.9, .8, .78)), leaf=("petal", 16, .11, .30), col=("#f3b9c6", "#fff0f1")),
 "blossom": dict(levels=3, n=(7, 6, 5), start=(.42, .25, .2), ang=(56, 48, 45), ratio=(.95, .60, .55), gnarl=(.09, .16, .20, .22), trop=(.05, .08, .03, .0), taper=(.45, .6, .7, .85), H=(2.4, .19), bark=("sakura_bark", (.9, .8, .78)), leaf=("blossom", 26, .078, .32), col=("#ee95ab", "#fff0f2")),      # cherry for close-ups: whole five-petalled flowers
 "willow": dict(levels=2, n=(9, 7), start=(.5, .3), ang=(56, 50), ratio=(.95, .62), gnarl=(.08, .14, .16), trop=(.05, .10, .03), taper=(.45, .6, .8), H=(3.9, .36), bark=("bark_willow", (1, 1, .95)), leaf=None, col=("#8fa83e", "#cfd77a")),
 "maple": dict(levels=3, n=(7, 5, 5), start=(.25, .2, .2), ang=(58, 50, 45), ratio=(.75, .6, .5), gnarl=(.12, .2, .22, .25), trop=(.03, -.02, -.05, 0), taper=(.45, .6, .7, .85), H=(1.5, .10), bark=("bark_brown_02", (.9, .85, .8)), leaf=("maple", 6, .10, .22), col=("#a8321f", "#e08a4a")),
    "whip": dict(levels=2, n=(5, 2), start=(.48, .3), ang=(42, 45), ratio=(.36, .5), gnarl=(.05, .12, .2), trop=(.05, .08, .02), taper=(.6, .7, .8), H=(.78, .0095), bark=("jolcham_oak_bark_01", (1, .95, .9)), leaf=("oak", 2, .058, .045), col=("#6f9a32", "#c3cf62")),
 "sapling": dict(levels=2, n=(5, 4), start=(.35, .2), ang=(45, 45), ratio=(.5, .5), gnarl=(.05, .12, .2), trop=(.05, .08, .02), taper=(.6, .7, .8), H=(.7, .012), bark=("jolcham_oak_bark_01", (1, .95, .9)), leaf=("oak", 3, .085, .06), col=("#6f9a32", "#c3cf62"))}
def tree(kind, seed, leafcap=30000, scale=1.0, lsize=1.0):
    key = (kind, seed, leafcap, lsize)
    if key in _c: return _c[key]
    sp = SPEC[kind]; t = Tree(seed); t.limb(Vector((0, 0, -.15)), Vector((t.r.gauss(0, .05), t.r.gauss(0, .05), 1)).normalized(), sp["H"][0]*t.r.uniform(.9, 1.1), sp["H"][1], 0, sp)
    V = np.array([v[:] for v in t.V]); F = list(t.F); mi = [0]*len(F); lv = np.zeros(len(V))
    bk = barkmat("bark_"+kind, sp["bark"][0], sp["bark"][1], moss=.6 if "oak" in kind else .25); lm = leafmat("leaf_"+kind, *sp["col"], trans=.42)
    if kind == "willow":
        rng = np.random.default_rng(seed); LV, LF, LL = [], [], []; base, bf = leaf_geo("slim"); nn = 0; tips = [t.tips[i] for i in rng.choice(len(t.tips), min(620, len(t.tips)), replace=False)]
        for p, d, _ in tips:
            L = rng.uniform(.9, 3.9); L = min(L, max(.5, p.z-.35)); p0 = np.array(p); h = np.array([d.x, d.y, 0])*.5; k = int(L/.055); u = np.linspace(0, 1, k)
            pts = p0+h*np.sqrt(u)[:,None]*.9+np.array([0, 0, -1.])*(u[:,None]*L-.12*np.sin(u*3.14)[:,None])
            a = np.arange(k)*2.4+rng.random()*6; dr = np.stack([np.cos(a)*.6, np.sin(a)*.6, -np.ones(k)*.9], 1); dr /= np.linalg.norm(dr, axis=1)[:,None]; sd = np.cross(dr, [0, 0, 1.]); sd /= np.linalg.norm(sd, axis=1)[:,None]
            VV = pts[:,None]+.15*lsize*(base[None,:,0:1]*1.5*sd[:,None]+base[None,:,1:2]*dr[:,None]); LV.append(VV.reshape(-1, 3)); LF += [tuple(nn+i*len(base)+j for j in f) for i in range(k) for f in bf]; nn += k*len(base); LL.append(np.repeat(rng.random(k), len(base)))
        LV = np.vstack(LV); LL = np.concatenate(LL)
    else:
        kd, per, sz, sprd = sp["leaf"]; LV, LF, LL = leaves(t.tips, kd, per, sz*lsize, sprd, seed, cap=leafcap)
    o = len(V); V = np.vstack([V, LV]); F += [tuple(o+i for i in f) for f in LF]; mi += [1]*len(LF); lv = np.concatenate([lv, LL])
    me = _mesh(f"{kind}_{seed}", V, F, [bk, lm], mi, attrs={"lv": lv}); _c[key] = me; return me

# -------------------------------------------------------------- small plants
def _merge(parts):
    V, F, mi, lv, n = [], [], [], [], 0
    for v, f, m, l in parts:
        v = np.asarray(v, float); V.append(v); F += [tuple(n+i for i in q) for q in f]; mi += [m]*len(f); lv.append(np.full(len(v), l) if np.ndim(l) == 0 else l); n += len(v)
    return np.vstack(V), F, mi, np.concatenate(lv)
def blade(L, w, bend, az, p=(0, 0, 0), segs=4, lean=.15):
    t = np.linspace(0, 1, segs+1); d = np.array([math.cos(az), math.sin(az), 0]); s = np.array([-math.sin(az), math.cos(az), 0]); c = np.array(p)+np.outer(L*(lean*t+bend*t**2), d)+np.outer(L*(t-.35*bend*t**2), [0, 0, 1]); ww = w*(1-t**2.2)
    V = np.vstack([c-s*ww[:,None], c+s*ww[:,None]]); n = segs+1; return V, [(i, n+i, n+i+1, i+1) for i in range(segs)]
def stem(p0, p1, r, bend=(0, 0), n=5, k=5):
    t = np.linspace(0, 1, n); c = np.outer(1-t, p0)+np.outer(t, p1); c[:,0] += bend[0]*np.sin(t*math.pi); c[:,1] += bend[1]*np.sin(t*math.pi); V = []; 
    for q in c: V += [(q[0]+r*math.cos(6.283*i/k), q[1]+r*math.sin(6.283*i/k), q[2]) for i in range(k)]
    return np.array(V), [(a*k+i, a*k+(i+1) % k, (a+1)*k+(i+1) % k, (a+1)*k+i) for a in range(n-1) for i in range(k)]
def _orient(V, d, p):
    q = Vector((0, 0, 1)).rotation_difference(Vector(d)); R = np.array(q.to_matrix()); return V@R.T+np.array(p)
def daffodil(seed, hi=True):
    """nodding trumpet flower: 6 pointed tepals, frilled corona, strap leaves"""
    k = ("daf", seed, hi)
    if k in _c: return _c[k]
    r = random.Random(seed); H = r.uniform(.30, .42); az = r.uniform(-.7, .7)-math.pi/2; pts = []
    top = np.array([math.cos(az)*.02, math.sin(az)*.02, H]); v, f = stem((0, 0, 0), top, .0038, (r.uniform(-.02, .02), r.uniform(-.02, .02))); pts.append((v, f, 0, .3))
    fd = np.array([math.cos(az), math.sin(az), r.uniform(-.15, .35)]); fd /= np.linalg.norm(fd); fc = top+fd*.022
    v, f = stem(top, fc, .0045, n=3); pts.append((v, f, 0, .4))
    nr, nv = (5, 5) if hi else (3, 3)
    for i in range(6):          # tepals: broad with a point, slight twist
        a = i*math.pi/3+(.1 if i % 2 else 0); L = .046*r.uniform(.93, 1.06); W = .0175; g = []; F = []
        for a1 in range(nr):
            t = a1/(nr-1); w = W*math.sin(min(1, .12+t*1.02)*math.pi)**.75*(1 if t < .97 else .1)
            for b1 in range(nv): u = b1/(nv-1)*2-1; g.append((u*w, .005+L*t, .010*t*t*(-1 if i % 2 else 1)*.5+.006*(1-u*u)*t-.004*math.sin(t*6+i)*u))
        g = np.array(g); R = np.array(Matrix.Rotation(a, 3, 'Z')); g = g@R.T; F = [(x*nv+y, x*nv+y+1, (x+1)*nv+y+1, (x+1)*nv+y) for x in range(nr-1) for y in range(nv-1)]; pts.append((_orient(g, fd, fc), F, 1, r.uniform(0, .6)))
    kk = 24 if hi else 10; prof = [(.009, 0), (.0115, .010), (.0125, .020), (.0165, .030), (.0195, .032)]; V = []; lv = []
    for j, (rr, z) in enumerate(prof):
        for i in range(kk): q = 6.283*i/kk; fr = 1+(.10*math.sin(q*8+seed) if j >= 3 else 0); V.append((rr*fr*math.cos(q), rr*fr*math.sin(q), z+(.002*math.sin(q*8) if j == 4 else 0))); lv.append(j/4)
    F = [(a*kk+i, a*kk+(i+1) % kk, (a+1)*kk+(i+1) % kk, (a+1)*kk+i) for a in range(len(prof)-1) for i in range(kk)]; pts.append((_orient(np.array(V), fd, fc), F, 2, np.array(lv)))
    v, f = stem((0, 0, .002), (0, 0, .026), .0022, n=2); pts.append((_orient(v, fd, fc), f, 2, 0.))
    for i in range(r.randint(3, 5)): v, f = blade(H*r.uniform(.75, 1.02), .0062, r.uniform(.05, .35), r.random()*6.28, (r.uniform(-.012, .012), r.uniform(-.012, .012), 0), 4 if hi else 2, .08); pts.append((v, f, 0, r.random()))
    V, F, mi, lv = _merge(pts); pal = [("#ffd21f", "#fff07a", "#f79a12", "#ffbf1f"), ("#ffd93b", "#ffee8a", "#ffc61c", "#ffe15a"), ("#fff4cf", "#fffbe9", "#f7a21e", "#ffcf47")][seed % 3]
    me = _mesh(f"daffodil_{seed}{'' if hi else '_lo'}", V, F, [leafmat("daf_green", "#3f7a3a", "#7fa650", .35), leafmat(f"daf_petal{seed%3}", pal[0], pal[1], .5, .45, .08), leafmat(f"daf_cup{seed%3}", pal[3], pal[2], .45, .45, .08)], mi, attrs={"lv": lv}); _c[k] = me; return me
def bluebell(seed):
    k = ("blue", seed)
    if k in _c: return _c[k]
    r = random.Random(seed); pts = []
    for st in range(r.randint(1, 3)):
        o = np.array([r.uniform(-.05, .05), r.uniform(-.05, .05), 0]); H = r.uniform(.24, .36); az = r.random()*6.28; T = np.linspace(0, 1, 7); d = np.array([math.cos(az), math.sin(az), 0]); c = o+np.outer(H*(T-.18*T**4), [0, 0, 1])+np.outer(.09*T**3, d); V = []
        for q in c: V += [(q[0]+.0026*math.cos(6.283*i/4), q[1]+.0026*math.sin(6.283*i/4), q[2]) for i in range(4)]
        pts.append((np.array(V), [(a*4+i, a*4+(i+1) % 4, (a+1)*4+(i+1) % 4, (a+1)*4+i) for a in range(6) for i in range(4)], 0, .2))
        for b in range(9):
            t = .52+.47*b/8; p = np.array([np.interp(t, T, c[:,j]) for j in range(3)]); a = az+r.gauss(0, .7); q = p+np.array([math.cos(a)*.014, math.sin(a)*.014, -.004]); s = 1.15-.45*(b/8); V = []
            for rr, z in ((.0035, 0), (.0062, -.008), (.0060, -.015), (.0105, -.021)): V += [(rr*s*math.cos(6.283*i/6), rr*s*math.sin(6.283*i/6), z*s) for i in range(6)]
            pts.append((np.array(V)+q, [(x*6+i, x*6+(i+1) % 6, (x+1)*6+(i+1) % 6, (x+1)*6+i) for x in range(3) for i in range(6)], 1, r.random()))
    for i in range(5): v, f = blade(r.uniform(.18, .28), .006, r.uniform(.3, .9), r.random()*6.28, segs=3); pts.append((v, f, 0, r.random()))
    V, F, mi, lv = _merge(pts); me = _mesh(f"bluebell_{seed}", V, F, [leafmat("bb_green", "#33682f", "#6b9a45", .35), leafmat("bb_flower", "#4a49b8", "#8a7fe0", .4, .5, .12)], mi, attrs={"lv": lv}); _c[k] = me; return me
def grass(seed, H=.16, n=26, R=.09, mat=None, w=.0026):
    k = ("grass", seed, H, n)
    if k in _c: return _c[k]
    r = random.Random(seed); pts = []
    for i in range(n): a = r.random()*6.28; q = R*r.random()**.5; v, f = blade(H*r.uniform(.5, 1.2), w*r.uniform(.7, 1.3), r.uniform(.1, .9), r.random()*6.28, (q*math.cos(a), q*math.sin(a), 0), 3); pts.append((v, f, 0, r.random()))
    V, F, mi, lv = _merge(pts); me = _mesh(f"grass_{seed}_{H}", V, F, [mat or leafmat("grass", "#4c8226", "#a7bf4c", .45, .45, .18)], mi, attrs={"lv": lv}); _c[k] = me; return me
def daisy(seed, col=("#ffffff", "#f6eef2"), H=.12, name="daisy"):
    k = (name, seed)
    if k in _c: return _c[k]
    r = random.Random(seed); pts = []
    for s in range(r.randint(2, 4)):
        o = np.array([r.uniform(-.07, .07), r.uniform(-.07, .07), 0]); h = H*r.uniform(.7, 1.2); top = o+[r.uniform(-.02, .02), r.uniform(-.02, .02), h]; v, f = stem(o, top, .0016, n=3, k=4); pts.append((v, f, 0, .5)); fd = np.array([r.uniform(-.3, .3), r.uniform(-.6, .1), 1.]); fd /= np.linalg.norm(fd)
        for i in range(12): a = 6.283*i/12; b = a+.17; c = a-.17; v = np.array([(0, 0, 0), (.017*math.cos(c), .017*math.sin(c), .002), (.0205*math.cos(a), .0205*math.sin(a), .001), (.017*math.cos(b), .017*math.sin(b), .002)]); pts.append((_orient(v, fd, top), [(0, 1, 2, 3)], 1, r.random()))
        v, f = stem((0, 0, 0), (0, 0, .005), .0055, n=2, k=7); pts.append((_orient(v, fd, top), f+[tuple(range(7, 14))], 2, .5))
    for i in range(6): v, f = blade(.05, .005, .9, r.random()*6.28, segs=2); pts.append((v, f, 0, r.random()))
    V, F, mi, lv = _merge(pts); me = _mesh(f"{name}_{seed}", V, F, [leafmat("ds_green", "#4c7f30", "#86a94d", .35), leafmat(name+"_p", *col, .4, .5, .05), leafmat(name+"_c", "#f2b41c", "#ffd44a", .1, .7, .05)], mi, attrs={"lv": lv}); _c[k] = me; return me
def shrub(seed, kind="hedge", R=.55, n=2600):
    """leafy mound: hedge / rose / lavender / hydrangea"""
    k = ("shrub", seed, kind, R)
    if k in _c: return _c[k]
    rng = np.random.default_rng(seed); g = rng.normal(size=(n, 3)); g /= np.linalg.norm(g, axis=1)[:,None]; g[:,2] = np.abs(g[:,2]); nz = 1+.16*np.sin(g[:,0]*5+seed)*np.cos(g[:,1]*4+seed*2)+.10*np.sin(g[:,2]*9)
    P = g*R*nz[:,None]*rng.uniform(.80, 1.02, (n, 1)); P[:,2] = P[:,2]*1.05+.02; tips = [(Vector(p), Vector(q), 0) for p, q in zip(P, g)]
    col = dict(hedge=("#33601f", "#7d9f3b"), rose=("#2f5a26", "#6f9440"), hydrangea=("#3a6b2a", "#7ba04a"), lavender=("#6d8062", "#a3ad86"))[kind]
    V, F, lv = leaves(tips, "oval", 1, .085 if kind != "hydrangea" else .13, .04, seed, droop=.1); mats = [leafmat("shrub_"+kind, *col, .35)]; mi = [0]*len(F); 
    if kind in ("rose", "hydrangea"):
        m = 60 if kind == "rose" else 26; idx = rng.choice(n, m, replace=False); pts = []; r = random.Random(seed)
        for i in idx:
            p, d = P[i]*1.05, g[i]; fd = d+np.array([0, -.2, .25]); fd /= np.linalg.norm(fd)
            if kind == "rose":
                for ring, (cnt, L, tilt) in enumerate(((3, .020, 1.3), (5, .032, .85), (6, .044, .40))):
                    for q in range(cnt):
                        a = 6.283*q/cnt+ring*.5; W = L*.62; g0 = np.array([(-W*.35, 0, 0), (W*.35, 0, 0), (W, L*.7, .006), (W*.5, L, .002), (-W*.5, L, .002), (-W, L*.7, .006)]); T = np.array(Matrix.Rotation(a, 3, 'Z')@Matrix.Rotation(tilt, 3, 'X')); pts.append((_orient(g0@T.T, fd, p), [(0, 1, 2, 3, 4, 5)], 1, r.random()*.5+ring*.2))
            else:
                for q in range(70):
                    a = r.random()*6.28; c = r.uniform(-.15, 1); s = math.sqrt(1-c*c); dd = np.array([s*math.cos(a), s*math.sin(a), c]); w = .017; g0 = np.array([(w, 0, 0), (0, w, 0), (-w, 0, 0), (0, -w, 0)]); pts.append((_orient(_orient(g0, dd, dd*.075), fd, p), [(0, 1, 2, 3)], 1, r.random()))
        v2, f2, m2, l2 = _merge(pts); o = len(V); V = np.vstack([V, v2]); F += [tuple(o+i for i in f) for f in f2]; mi += m2; lv = np.concatenate([lv, l2])
        pc = [("#e8879a", "#ffd9dc"), ("#f3d9b8", "#fff4e2"), ("#c9476a", "#f09aac")][seed % 3] if kind == "rose" else [("#7f97d8", "#c5cdf2"), ("#d59ac4", "#f3d6e8"), ("#e9ecdf", "#ffffff")][seed % 3]
        mats.append(leafmat(f"{kind}_p{seed%3}", *pc, .4, .5, .06))
    if kind == "lavender":
        r = random.Random(seed); pts = []
        for i in range(120):
            a = r.random()*6.28; q = r.random()**.5*R*.55; b = np.array([q*math.cos(a), q*math.sin(a), R*.45]); t = b*[1.7, 1.7, 0]+[0, 0, R*r.uniform(1.0, 1.45)]; v, f = stem(b, t, .002, n=2, k=3); pts.append((v, f, 0, .5)); d = (t-b)/np.linalg.norm(t-b); v, f = stem(t, t+d*.075, .0085, n=4, k=5); pts.append((v, f, 1, r.random()))
        v2, f2, m2, l2 = _merge(pts); o = len(V); V = np.vstack([V, v2]); F += [tuple(o+i for i in f) for f in f2]; mi += m2; lv = np.concatenate([lv, l2]); mats.append(leafmat("lavender_p", "#7a62b8", "#b49be0", .3, .6, .08))
    me = _mesh(f"{kind}_{seed}", V, F, mats, mi, attrs={"lv": lv}); _c[k] = me; return me

# -------------------------------------------------------------- scattering with wind
STATIC = False    # aerials: no wind nodes, so the instance tree is built once and reused every frame
def _windgroup(amp, freq):
    n = f"Scatter_{amp}_{freq}"; g = bpy.data.node_groups.get(n)
    if g: return g
    g = bpy.data.node_groups.new(n, 'GeometryNodeTree'); I = g.interface; I.new_socket("G", in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket("C", in_out='INPUT', socket_type='NodeSocketCollection'); I.new_socket("G", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    A = lambda t, **k: M.N(g, t, **k); L = g.links.new; i = A('NodeGroupInput'); o = A('NodeGroupOutput'); ci = A('GeometryNodeCollectionInfo'); L(i.outputs[1], ci.inputs[0]); ci.inputs[1].default_value = True; ci.inputs[2].default_value = True
    ins = A('GeometryNodeInstanceOnPoints'); L(i.outputs[0], ins.inputs[0]); L(ci.outputs[0], ins.inputs[2]); ins.inputs[3].default_value = True
    def na(nm, t):
        a = A('GeometryNodeInputNamedAttribute', data_type=t); a.inputs[0].default_value = nm; return a.outputs[0]
    L(na("idx", 'INT'), ins.inputs[4]); L(na("scl", 'FLOAT_VECTOR'), ins.inputs[6])
    # travelling gust: slow envelope * quick flutter
    tm = A('GeometryNodeInputSceneTime'); pos = A('GeometryNodeInputPosition'); mul = A('ShaderNodeMath', operation='MULTIPLY'); L(tm.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = .55*freq
    c = A('ShaderNodeCombineXYZ'); L(mul.outputs[0], c.inputs[0]); off = A('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); L(pos.outputs[0], off.inputs[0]); off.inputs[1].default_value = (.55, .55, .55); neg = A('ShaderNodeVectorMath', operation='SCALE'); L(c.outputs[0], neg.inputs[0]); neg.inputs[3].default_value = -1; L(neg.outputs[0], off.inputs[2])
    nz = A('ShaderNodeTexNoise', noise_dimensions='4D'); L(off.outputs[0], nz.inputs['Vector']); w = A('ShaderNodeMath', operation='MULTIPLY'); L(tm.outputs[0], w.inputs[0]); w.inputs[1].default_value = .35*freq; L(w.outputs[0], nz.inputs['W']); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 2
    s = A('ShaderNodeVectorMath', operation='SUBTRACT'); L(nz.outputs[1], s.inputs[0]); s.inputs[1].default_value = (.5, .42, .5); sc = A('ShaderNodeVectorMath', operation='MULTIPLY'); L(s.outputs[0], sc.inputs[0]); sc.inputs[1].default_value = (amp*2, amp*2, 0)
    ro = A('FunctionNodeRotateEuler', rotation_type='EULER') if False else None
    r1 = A('FunctionNodeEulerToRotation'); L(na("rot", 'FLOAT_VECTOR'), r1.inputs[0]); r2 = A('FunctionNodeEulerToRotation'); L(sc.outputs[0], r2.inputs[0]); rr = A('FunctionNodeRotateRotation', rotation_space='GLOBAL'); L(r1.outputs[0], rr.inputs[0]); L(r2.outputs[0], rr.inputs[1]); L((r1 if STATIC else rr).outputs[0], ins.inputs[5]); L(ins.outputs[0], o.inputs[0]); [g.nodes.remove(x) for x in (tm, mul, c, neg, off, nz, w, s, sc, r2, rr) if STATIC]; return g
def scatter(name, meshes, P, scale, seed=0, amp=.10, freq=1.0, tilt=.08, yaw=None, col=None):
    """instance meshes at points P (N,3) with travelling-gust wind. scale: scalar range or (N,) array"""
    P = np.asarray(P, float); N = len(P); rng = np.random.default_rng(seed); src = bpy.data.collections.new(name+"_src")
    for i, me in enumerate(meshes): src.objects.link(bpy.data.objects.new(f"{name}_{i:02d}", me))
    s = rng.uniform(*scale, N) if isinstance(scale, tuple) else np.asarray(scale); me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], [])
    a = me.attributes.new("scl", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", (s[:,None]*np.stack([np.ones(N), np.ones(N), rng.uniform(.9, 1.1, N)], 1)).astype(np.float32).ravel())
    y = rng.uniform(-math.pi, math.pi, N) if yaw is None else yaw+rng.normal(size=N)*.5
    a = me.attributes.new("rot", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", np.stack([rng.normal(size=N)*tilt, rng.normal(size=N)*tilt, y], 1).astype(np.float32).ravel())
    a = me.attributes.new("idx", 'INT', 'POINT'); a.data.foreach_set("value", rng.integers(0, len(meshes), N).astype(np.int32))
    if (STATIC or amp == 0) and N < 9000:   # still plants as linked objects: the renderer keeps them in memory between frames (10x less overhead)
        R = np.zeros(N*3); me.attributes["rot"].data.foreach_get("vector", R); R = R.reshape(-1, 3); C = np.zeros(N*3); me.attributes["scl"].data.foreach_get("vector", C); C = C.reshape(-1, 3); I = np.zeros(N, np.int32); me.attributes["idx"].data.foreach_get("value", I)
        grp = bpy.data.collections.new(name); (col or bpy.context.scene.collection).children.link(grp); ems = [q.data for q in sorted(src.objects, key=lambda q: q.name)]
        for i in range(N): q = bpy.data.objects.new(name, ems[I[i]]); q.location = P[i]; q.rotation_euler = R[i]; q.scale = C[i]; grp.objects.link(q)
        return grp
    o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o); m = o.modifiers.new("Scatter", 'NODES'); m.node_group = _windgroup(amp, freq)
    ident = [x.identifier for x in m.node_group.interface.items_tree if x.in_out == 'INPUT'][1]
    try: m[ident] = src
    except Exception: setattr(getattr(m.properties.inputs, ident), "value", src)
    return o
