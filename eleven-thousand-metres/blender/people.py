"""Anatomical clothed people from MakeHuman CC0 data: base mesh, targets, skin, clothes, hair, linear-blend skinned.
Local frame +X forward, +Y left, +Z up, metres. Data lives outside the repository (see docs), MH points at it:
  MH/data  = mpfb/data from https://files.makehumancommunity.org/releases/mpfb-2.0-b2.zip
  MH/sys   = https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip"""
from core import *
import json, re, functools, gzip, glob
MH = os.environ.get("MH", os.path.join(WORK, "..", "mh")); SYS = MH+"/sys/"
BL = lambda a: np.stack([a[..., 2], a[..., 0], a[..., 1]], -1)
@functools.lru_cache(None)
def obj(p):
    v, vt, f, fu, g, cur = [], [], [], [], {}, ""
    for l in open(p):
        q = l.split()
        if not q: continue
        if q[0] == "v": v.append([float(x) for x in q[1:4]])
        elif q[0] == "vt": vt.append([float(x) for x in q[1:3]])
        elif q[0] == "g": cur = q[1] if len(q) > 1 else ""
        elif q[0] == "f": t = [x.split("/") for x in q[1:]]; g.setdefault(cur, []).append(len(f)); f.append([int(x[0])-1 for x in t]); fu.append([int(x[1])-1 if len(x) > 1 and x[1] else 0 for x in t])
    return np.array(v), np.array(vt), f, fu, g
@functools.lru_cache(None)
def target(n):
    a = np.array([[float(x) for x in l.split()] for l in gzip.open(f"{MH}/data/targets/macrodetails/{n}.target.gz", "rt") if l[0] not in "#\n"]).reshape(-1, 4); return a[:, 0].astype(int), a[:, 1:4]
JN = ["hip", "spine", "head", "ual", "fal", "fgl", "uar", "far", "fgr", "thl", "shl", "thr", "shr"]; PAR = dict(spine="hip", head="spine", ual="spine", fal="ual", fgl="fal", uar="spine", far="uar", fgr="far", thl="hip", shl="thl", thr="hip", shr="thr")
def bone(b):
    s = b[-1].lower() if b[-2:] in (".L", ".R") else ""; k = b.split(".")[0]
    if k.startswith("upperarm"): return "ua"+s
    if re.match(r"finger[2-5]", k): return "fg"+s
    if k.startswith(("lowerarm", "wrist", "finger", "metacarpal")): return "fa"+s
    if k.startswith("upperleg"): return "th"+s
    if k.startswith(("lowerleg", "foot", "toe")): return "sh"+s
    if k.startswith(("neck02", "neck03", "head", "jaw", "eye", "tongue", "oris", "oculi", "levator", "risorius", "temporalis", "orbicularis", "special")): return "head"
    if k.startswith(("root", "pelvis", "spine05", "spine04")): return "hip"
    return "spine"
@functools.lru_cache(None)
def weights():
    w = json.load(open(MH+"/data/rigs/standard/weights.default.json"))["weights"]; W = np.zeros((len(obj(MH+"/data/3dobjs/base.obj")[0]), len(JN)))
    for b, l in w.items():
        if l: a = np.array(l); W[a[:, 0].astype(int), JN.index(bone(b))] += a[:, 1]
    W[W.sum(1) < 1e-6, 0] = 1; return W/W.sum(1, keepdims=True)
@functools.lru_cache(None)
def clo(p):
    R, sc, dl, sec = [], {}, set(), 0
    for l in open(p):
        q = l.split()
        if not q or q[0][0] == "#": continue
        if q[0] == "verts": sec = 1; continue
        if q[0] == "delete_verts": sec = 2; continue
        if sec == 1 and re.match(r"^\d", q[0]): R.append([int(q[0])]*3+[1, 0, 0, 0, 0, 0] if len(q) == 1 else [float(x) for x in q[:9]]); continue
        if sec == 2:
            i = 0
            while i < len(q):
                if i+2 < len(q) and q[i+1] == "-": dl.update(range(int(q[i]), int(q[i+2])+1)); i += 3
                else: dl.add(int(q[i])); i += 1
            continue
        if q[0][1:] == "_scale": sc["xyz".index(q[0][0])] = (int(q[1]), int(q[2]), float(q[3]))
    return np.array(R, float), sc, dl
def tex(name, path=None, color=None, normal=None, rough=.6, ao=None, sss=0, tint=None, alpha=False, sat=1.):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, t, out = mat(name)
    def I(p, nc=False): x = t.n('TexImage'); x.image = bpy.data.images.load(p, check_existing=True); x.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return x
    d = dict(Roughness=rough); im = None
    if path:
        im = I(path); c = im.outputs[0]
        if sat != 1: c = t.n('HueSaturation', {'Color': c, 'Saturation': sat}).outputs[0]
        if tint: c = t.mix(1., c, tint, 'MULTIPLY')
        d['Base_Color'] = c
    else:
        n = t.noise(t.n('TexCoord').outputs['Object'], 5., 5); c = t.mix(t.ramp(n, .35, .7), tuple(x*.82 for x in color), color); d['Base_Color'] = t.mix(I(ao, True).outputs[0], tuple(x*.22 for x in color), c) if ao else c
    if alpha: d['Alpha'] = im.outputs[1]
    if normal: d['Normal'] = t.n('NormalMap', {'Color': I(normal, True).outputs[0], 'Strength': 1.2}).outputs[0]
    if sss: d['Subsurface_Weight'] = sss; d['Subsurface_Scale'] = .008
    t.set(out.inputs[0], t.pr(**d)); return m
SK = dict(a=("middleage_caucasian_male/middleage_lightskinned_male_diffuse.png", (.80, .70, .64), "caucasian"), b=("middleage_asian_male/middleage_lightskinned_male_diffuse2.png", (.66, .55, .46), "asian"), c=("middleage_african_male/middleage_darkskinned_male_diffuse.png", (.80, .76, .74), "african"), f=("middleage_asian_female/middleage_lightskinned_female_diffuse2.png", (.72, .60, .52), "asian"))
class Person:
    """suit: 'jacket' (deck crew) or 'coverall' (pilots). top / leg: colours. Pose with pose(loc, yaw, {joint: rotation}, reach)."""
    N = 0
    def __init__(s, height=1.78, skin='a', suit='jacket', top=(.62, .12, .012), leg=(.018, .026, .05), muscle=.5, old=.35, hat=None, vest=False, headset=False, hair='short02', gloves=True, sub=0):
        nm = f"p{Person.N}_"; Person.N += 1; V, VT, F, FU, G = obj(MH+"/data/3dobjs/base.obj"); V = V.copy(); sp, st, race = SK[skin]; sx = 'female' if skin == 'f' else 'male'
        for n, k in ((f"{race}-{sx}-young", 1-old), (f"{race}-{sx}-old", old), (f"universal-{sx}-young-averagemuscle-averageweight", (1-muscle)*(1-old)), (f"universal-{sx}-young-maxmuscle-averageweight", muscle*(1-old)), (f"universal-{sx}-old-averagemuscle-averageweight", old)): i, d = target(n); V[i] += d*k
        W = weights(); jt = lambda n: V[sorted({v for f in G["joint-"+n] for v in F[f]})].mean(0); body = G["body"]; bv = np.array(sorted({v for f in body for v in F[f]})); k = height/np.ptp(V[bv, 1]); z0 = V[bv, 1].min(); T = lambda a: BL(a-np.array([0, z0, 0]))*k
        J = dict(hip=T(jt("pelvis")), spine=T(jt("spine-3")), head=T(jt("neck")))
        for q in "lr": J["ua"+q] = T(jt(q+"-shoulder")); J["fa"+q] = T(jt(q+"-elbow")); J["wr"+q] = T(jt(q+"-hand")); J["fg"+q] = T(jt(q+"-finger-3-1")); J["th"+q] = T(jt(q+"-upper-leg")); J["sh"+q] = T(jt(q+"-knee")); J["an"+q] = T(jt(q+"-ankle"))
        RA = {}
        for j in JN:                                                              # rest alignment: limbs turned from the A-pose to hang straight down
            e = dict(ua="fa", fa="wr", th="sh", sh="an").get(j[:2]) if j not in ("hip", "spine", "head") else None; e = 'an' if j[:2] == 'sh' and len(j) == 3 else e
            RA[j] = np.array((Vector(J[e+j[-1]]-J[j]).normalized().rotation_difference(Vector((0, 0, -1)))).to_matrix()) if e else np.eye(3)
        for q in "lr": RA["fg"+q] = RA["fa"+q]
        ln = lambda a, b: float(np.linalg.norm(J[a]-J[b])); s.L = {q: (ln("ua"+q, "fa"+q), ln("fa"+q, "wr"+q)) for q in "lr"}; s.J = J; s.hipz = float(J["hip"][2]); s.off = dict(spine=J["spine"]-J["hip"], head=J["head"]-J["spine"])
        for q in "lr": s.off.update({"ua"+q: J["ua"+q]-J["spine"], "th"+q: J["th"+q]-J["hip"], "fa"+q: (0, 0, -s.L[q][0]), "sh"+q: (0, 0, -ln("th"+q, "sh"+q)), "fg"+q: RA["fa"+q]@(J["fg"+q]-J["fa"+q])})
        s.parts = []; dele = set()
        def reg(o, P, Wt): s.parts.append((o, np.stack([(P-J[j])@RA[j].T for j in JN], 1), Wt)); return o
        def part(P, Wt, faces, fuv, uv, mats, mi, n):
            me = bpy.data.meshes.new(nm+n); used = np.array(sorted({v for f in faces for v in f})); mp = np.full(len(P), -1); mp[used] = np.arange(len(used)); P, Wt = P[used], Wt[used]; me.from_pydata([tuple(p) for p in P], [], [[int(mp[v]) for v in f] for f in faces]); u = me.uv_layers.new(); u.data.foreach_set("uv", np.array([uv[i] for f in fuv for i in f], np.float32).ravel())
            for m in mats: me.materials.append(m)
            me.polygons.foreach_set("material_index", np.array(mi, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool)); a = me.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", P.astype(np.float32).ravel()); o = bpy.data.objects.new(nm+n, me); bpy.context.scene.collection.objects.link(o)
            if sub: d = o.modifiers.new("s", "SUBSURF"); d.levels = d.render_levels = sub
            return reg(o, P, Wt)
        def fit(d, file, obf=None):
            R, sc, dl = clo(SYS+f"{d}/{file}.mhclo"); q = np.array([abs(V[sc[a][0], a]-V[sc[a][1], a])/sc[a][2] if a in sc else 1 for a in range(3)]); I = R[:, :3].astype(int); P = (V[I]*R[:, 3:6, None]).sum(1)+R[:, 6:9]*q; Wt = np.maximum((W[I]*R[:, 3:6, None]).sum(1), 0); return T(P), Wt/np.maximum(Wt.sum(1, keepdims=True), 1e-6), dl, obj(obf or glob.glob(SYS+f"{d}/*.obj")[0])
        cn = "male_casualsuit05" if suit == 'jacket' else "male_casualsuit01"; P, Wt, dl, (ov, ot, f, fu, _) = fit("clothes/"+cn, cn); dele |= dl; par = np.arange(len(ov)); c = SYS+f"clothes/{cn}/{cn}_"
        def fd(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for x in f:
            for y in x[1:]: par[fd(x[0])] = fd(y)
        rt = np.array([fd(i) for i in range(len(ov))]); lo = {r: ov[rt == r, 1].min() for r in set(rt)}; mid = (ov[:, 1].min()+ov[:, 1].max())*.5; key = lambda c_: "%.2f_%.2f_%.2f" % tuple(c_)
        part(P, Wt, f, fu, ot, [tex("top"+cn+key(top), None, top, c+"normal.png", .72, c+"ao.png"), tex("leg"+cn+key(leg), None, leg, c+"normal.png", .8, c+"ao.png")], [int(lo[rt[x[0]]] < mid-3) for x in f], "suit"); s.suit = (P, Wt, f)
        P2, W2, dl, (_, ot, f2, fu2, _) = fit("clothes/shoes05", "shoes05"); dele |= dl; part(P2, W2, f2, fu2, ot, [simple("BootBlk", (.018, .017, .016), .55)], [0]*len(f2), "boots")
        if hair and not hat: P2, W2, dl, (_, ot, f2, fu2, _) = fit("hair/"+hair, hair); part(P2, W2, f2, fu2, ot, [tex("hair_"+hair, SYS+f"hair/{hair}/{hair}_diffuse.png", rough=.5, tint=(.22, .16, .12), alpha=True)], [0]*len(f2), "hair")
        P2, W2, dl, (_, ot, f2, fu2, _) = fit("eyes/low-poly", "low-poly"); part(P2, W2, f2, fu2, ot, [tex("eyes", SYS+"eyes/materials/brown_eye.png", rough=.12)], [0]*len(f2), "eyes")
        eb = "eyebrow001"; P2, W2, dl, (_, ot, f2, fu2, _) = fit("eyebrows/"+eb, eb); part(P2, W2, f2, fu2, ot, [tex("brow", SYS+f"eyebrows/{eb}/{eb}.png", rough=.7, tint=(.2, .15, .1), alpha=True)], [0]*len(f2), "brow")
        fc = [i for i in body if not all(v in dele for v in F[i])]; hw = W[:, [JN.index(x) for x in ("fal", "fgl", "far", "fgr")]].sum(1); part(T(V), W, [F[i] for i in fc], [FU[i] for i in fc], VT, [tex("skin_"+skin, SYS+"skins/"+sp, rough=.48, tint=st), simple("WorkGlove", (.05, .052, .055) if suit == 'jacket' else (.07, .075, .08), .75, bump=(90, .4, .002))], [int(gloves and hw[F[i]].mean() > .5) for i in fc], "body")
        H = T(V)[bv]; hd = H[W[bv, 2] > .9]; s.top = float(H[:, 2].max()); cx = float((hd[:, 0].max()+hd[:, 0].min())/2)-.012; hz = s.top; one = lambda n, j: (lambda A: (A.__setitem__((slice(None), JN.index(j)), 1), A)[1])(np.zeros((n, len(JN))))
        def acc(b, n, j='head', **kw): o = b.obj(nm+n, recalc=False, **kw); reg(o, b.verts(), one(b.n, j))
        if hat:
            b = MB(); hm = simple("Hat"+key(hat), hat, .32); dk = simple("HatStrap", (.03, .03, .032), .7); a = np.linspace(0, math.pi/2, 10); zc = hz-.085; b.lathe([(.118*math.sin(q)**.9, .125*math.cos(q)**.9) for q in a]+[(.120, -.012), (.112, -.012), (.108, 0)], (0, 0, 0), 'z', hm, 36)
            u = np.linspace(-1, 1, 15); r = np.linspace(0, 1, 4); U, Rr = np.meshgrid(u, r, indexing='ij'); ph = U*1.15; rr = .114+Rr*.052*np.cos(U*math.pi/2)**.6; b.grid(np.stack([rr*np.cos(ph), rr*np.sin(ph), -.010-.018*Rr], -1), hm)
            for y in (-.030, 0, .030): b.tube([(.118*math.cos(q)*.99, y, .125*math.sin(q)**.95+.002) for q in np.linspace(.25, 2.85, 14)], .0085 if y else .012, hm, 8)
            q = b.verts(); b.v = [q*[1.13, .93, 1.]+[cx, 0, zc]]
            b.tube([(cx+.01, .103*math.cos(q), zc-.01-.185*math.sin(q)) for q in np.linspace(0, math.pi, 18)], .005, dk, 6); acc(b, "hat", angle=50)
        if headset:
            b = MB(); dk = simple("HeadsetBlk", (.022, .022, .024), .4); b.tube([(cx, .092*math.cos(q), hz-.125+.137*math.sin(q)) for q in np.linspace(0, math.pi, 22)], .009, dk, 8)
            for q in (-1, 1): b.lathe([(0, -.016), (.036, -.014), (.040, .006), (.034, .016), (0, .018)], (cx, q*.092, hz-.135), 'y', dk, 20)
            b.tube([(cx, .10, hz-.14), (cx+.06, .095, hz-.185), (cx+.105, .05, hz-.20)], .004, dk, 6); b.ell((cx+.108, .042, hz-.20), .010, dk, 10, 6); acc(b, "headset", angle=50)
        if vest:
            tw = Wt[:, [0, 1]].sum(1); z = P[:, 2]; lo_, hi = J["hip"][2]+.02, J["head"][2]+.005; ok = (tw > .55) & (z > lo_) & (z < hi); fv = [x for x in f if all(ok[v] for v in x) and lo[rt[x[0]]] > mid-3]; m, t, out = mat(nm+"vest"); r = t.sep(t.attr("rest").outputs['Vector']); band = lambda c_, w: t.m('LESS_THAN', t.m('ABSOLUTE', t.m('SUBTRACT', r[2], c_)), w); b1 = t.m('MAXIMUM', band(lo_+.10, .024), band(lo_+.27, .024)); fr = t.m('MULTIPLY', t.m('LESS_THAN', t.m('ABSOLUTE', r[1]), .010), t.m('GREATER_THAN', r[0], 0.)); col = t.mix(fr, t.mix(b1, vest, (.72, .74, .74)), (.03, .03, .03)); t.set(out.inputs[0], t.pr(Base_Color=col, Roughness=t.ramp(b1, 0, 1, .75, .28), Normal=t.bump(t.noise(t.attr("rest").outputs['Vector'], 14, 4), .5, .02)))
            n = np.zeros_like(P)
            for x in fv: a = np.cross(P[x[1]]-P[x[0]], P[x[2]]-P[x[0]]); n[x] += a
            n = nrm(n); o = part(P+n*.014, Wt, fv, [[0]*len(x) for x in fv], [(0, 0)], [m], [0]*len(fv), "vest"); d = o.modifiers.new("t", "SOLIDIFY"); d.thickness = .010; d.offset = 1
        s.M = {}
    def pose(s, loc, yaw=0., rot={}, reach={}, hip=None, curl=.7, base=None):
        """rot: joint -> (rx, ry, rz) in radians in the parent's frame. reach: 'l'/'r' -> world point for the wrist. hip overrides hip height. base: parent matrix."""
        E = lambda r: Matrix.Rotation(r[2], 4, 'Z')@Matrix.Rotation(r[1], 4, 'Y')@Matrix.Rotation(r[0], 4, 'X'); B = (base or Matrix())@Matrix.Translation(loc)@Matrix.Rotation(yaw, 4, 'Z'); M = {}
        for j in JN:
            p = PAR.get(j); M[j] = (M[p]@Matrix.Translation(s.off[j]) if p else B@Matrix.Translation((s.J["hip"][0], 0, hip if hip is not None else s.hipz)))@E(rot.get(j, (0, 0, 0)))
            if j[:2] == 'ua' and j[-1] in reach:
                a, b = s.L[j[-1]]; o = np.array(M[j].translation); g = np.array(reach[j[-1]], float)-o; d = min(np.linalg.norm(g), (a+b)*.995); g = nrm(g); down = -np.array(M['spine'].to_3x3())[:, 2]*.9+np.array(M['spine'].to_3x3())[:, 1]*(.55 if j[-1] == 'l' else -.55)-np.array(M['spine'].to_3x3())[:, 0]*.25; n = nrm(down-g*down.dot(g)); ca = np.clip((a*a+d*d-b*b)/(2*a*d), -1, 1); el = o+g*a*ca+n*a*math.sqrt(1-ca*ca); w = o+g*d
                def aim(q0, q1, at):
                    z = -nrm(q1-q0); fw = nrm(g*0+np.array(M['spine'].to_3x3())[:, 0]+np.array([0, 0, .3])); y = nrm(np.cross(z, fw)); x = np.cross(y, z); return Matrix([[x[i], y[i], z[i], at[i]] for i in range(3)]+[[0, 0, 0, 1]])
                M[j] = aim(o, el, o); M['fa'+j[-1]] = aim(el, w, el); s._fa = 1
            if j[:2] == 'fa' and j[-1] in reach: M[j] = aim(el, w, el)
            if j[:2] == 'fg': M[j] = M[p]@Matrix.Translation(s.off[j])@Matrix.Rotation((-1 if j[-1] == 'l' else 1)*curl, 4, 'X')
        s.M = M; A = np.stack([np.array(M[j]) for j in JN])
        for o, L, W in s.parts: w = np.einsum("jab,vjb->vja", A[:, :3, :3], L)+A[None, :, :3, 3]; o.data.vertices.foreach_set("co", (w*W[..., None]).sum(1).astype(np.float32).ravel()); o.data.update()
        return s
if __name__ == "__main__":
    import sys; reset(); q = simple("g", (.3, .3, .3)); b = MB(); b.box((0, 0, -.05), (20, 20, .1), q); b.obj("f"); Y = (.62, .70, .03)
    Person(1.80, 'a', hat=(.75, .75, .73), vest=Y).pose((0, 1.2, 0), -.3, {}, dict(l=(.45, 1.35, 1.45), r=(.45, .95, 1.3))); Person(1.74, 'c', top=(.02, .035, .08), hat=(.80, .50, .02)).pose((0, .2, 0), .2, dict(ual=(.1, 0, 0), uar=(-.1, 0, 0), fal=(0, -.4, 0), far=(0, -.3, 0))); Person(1.76, 'b', 'coverall', top=(.02, .035, .08), headset=True, hair='short04').pose((0, -.8, 0), 0, dict(thl=(0, -1.5, 0), thr=(0, -1.5, 0), shl=(0, 1.4, 0), shr=(0, 1.4, 0)), dict(l=(.45, -.7, .95), r=(.45, -.95, .95)), hip=.62)
    world((.55, .62, .7), (.15, .15, .15), .7); light('AREA', 260, (1, .95, .9), 2, (4, -3, 4), (0, 0, 1)); c = camera(40); cycles(1000, 760, 100, 20); sc = bpy.context.scene; sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'PNG'; look(c, (5.2, -.4, 1.5), (0, .2, 1.05)); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
