"""Ground cover seen from close by: scanned plants, big paddle and heart leaves, roots, fallen trunks and leaf litter."""
from snake import *
def ph(name, C, h=None, sat=1., val=1., maxf=None):
    """Poly Haven model -> list of single-mesh objects standing on z = 0; h rescales the tallest to h metres."""
    p = f"{A}models/{name}/{name}.blend"
    with bpy.data.libraries.load(p) as (a, b): b.objects = a.objects
    L = [o for o in b.objects if o and o.type == 'MESH' and 'LOD' not in o.name.upper().replace('LOD0', '')]; out = []
    for o in L:
        m = o.matrix_world.copy(); me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); M_ = np.array(m); co = co @ M_[:3, :3].T; c = (co.min(0) + co.max(0)) / 2; co[:, 0] -= c[0]; co[:, 1] -= c[1]; co[:, 2] -= co[:, 2].min(); me.vertices.foreach_set("co", co.ravel()); me.update(); q = bpy.data.objects.new("ph_" + o.name, me); C.objects.link(q); q.hide_render = True; q["h"] = float(co[:, 2].max()); q["w"] = float(np.ptp(co[:, 0])); out.append(q)
    H = max(q["h"] for q in out)
    if h: [q.data.transform(Matrix.Scale(h / H, 4)) for q in out]
    for q in out:
        for mt in q.data.materials:
            if not mt or mt.get("done"): continue
            mt["done"] = 1; b = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b and b.inputs['Base Color'].links and (sat != 1 or val != 1): s = b.inputs['Base Color'].links[0].from_socket; n = mt.node_tree.nodes.new("ShaderNodeHueSaturation"); n.inputs['Saturation'].default_value = sat; n.inputs['Value'].default_value = val; mt.node_tree.links.new(s, n.inputs['Color']); mt.node_tree.links.new(n.outputs[0], b.inputs['Base Color'])
    return out
def bigleaf(name, seed, n, L, W, up, mat, C, heart=False, stem=.5):
    """a clump of paddle leaves (heliconia, banana) or heart leaves (philodendron) with raised midrib and torn edges."""
    r = np.random.default_rng(seed); V = []; F = []; at = dict(lv=[], dp=[], fl=[]); o = 0; a_, b_ = 15, 9
    for i in range(n):
        az = i * 2.399 + r.normal(0, .2); e0 = np.interp(i / max(1, n - 1), [0, 1], [1.45, up]); l = L * r.uniform(.75, 1.1); w = W * r.uniform(.8, 1.1); st = stem * L * r.uniform(.7, 1.2); s = np.linspace(0, 1, a_); an = e0 - (.9 + .5 * r.random()) * s ** 1.5; ax = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-math.sin(az), math.cos(az), 0]); base = ax * .06 * L + np.array([0, 0, 0.]) + (ax * math.cos(e0) + np.array([0, 0, math.sin(e0)])) * st; dx = np.r_[0, np.cumsum(np.cos(an))[:-1]] * l / a_; dz = np.r_[0, np.cumsum(np.sin(an))[:-1]] * l / a_; mid = base + ax * dx[:, None] + np.array([0, 0, 1.]) * dz[:, None]; pr = (np.sin(np.pi * np.clip(s * .97 + .03, 0, 1) ** (.45 if heart else .72)) ** (.7 if heart else .55)); tw = r.normal(0, .35); q = np.linspace(-1, 1, b_)
        G = mid[:, None] + (sd * math.cos(tw))[None, None] * (q[None] * (w / 2 * pr)[:, None])[..., None]; G[..., 2] += (np.abs(q)[None] * .26 - .05 * np.sin(s * 38)[:, None] * np.abs(q)[None]) * (w / 2 * pr)[:, None] + math.sin(tw) * q[None] * (w / 2 * pr)[:, None]; V.append(G.reshape(-1, 3)); F.append(grid(np.arange(a_), np.arange(b_)) + o); o += a_ * b_; lv = r.uniform(.25, .85); at['lv'].append(np.full(a_ * b_, lv) + np.tile((np.abs(q) < .1) * .3, a_)); at['dp'].append(np.full(a_ * b_, .75)); at['fl'].append(np.zeros(a_ * b_)); v, f = limb([ax * .05 * L * .3, (base + ax * .03) * .55, base], [.022 * L, .017 * L, .011 * L], 6); V.append(v); F.append(f + o); o += len(v); [at[k].append(np.full(len(v), x)) for k, x in (('lv', .7), ('dp', .6), ('fl', 0.))]
    ob = fmesh(name, np.concatenate(V), np.concatenate(F), mat, C, {k: np.concatenate(v) for k, v in at.items()}); ob.hide_render = True; return ob
def library(C):
    m = mats(); g = leafmat('paddle', (.020, .060, .010), (.045, .120, .018), (.110, .210, .035), tr=.36, gloss=.30); d = leafmat('heart', (.012, .042, .010), (.026, .078, .016), (.060, .130, .025), tr=.22, gloss=.24); P = {}
    P['paddle'] = [bigleaf(f"pd{i}", 60 + i, n, L, W, up, g, C) for i, (n, L, W, up) in enumerate(((9, 1.9, .50, .5), (7, 2.6, .62, .7), (11, 1.4, .40, .35)))]; P['heart'] = [bigleaf(f"ht{i}", 70 + i, n, L, W, .15, d, C, True, .9) for i, (n, L, W) in enumerate(((12, .62, .50), (15, .48, .36)))]
    P['fern'] = ph("fern_02", C, .85, 1.1, .8); P['small'] = ph("calathea_orbifolia_01", C, .7, 1, .8) + ph("anthurium_botany_01", C, .8, 1, .8) + ph("shrub_03", C, 1.1, 1.1, .75) + ph("shrub_04", C, 1.0, 1.1, .75) + ph("nettle_plant", C, .8, 1.1, .75); P['weed'] = ph("weed_plant_02", C, .35, 1.1, .8); P['grass'] = [o for o in ph("grass_medium_02", C, .55, 1.15, .62) if "geo" not in o.name]; P['root'] = ph("root_cluster_01", C, 1.1, .9, .5); P['log'] = ph("dead_tree_trunk_02", C, None, .8, .55)
    return P
def bodydist(x, y, an, ahead=30.):
    """metres from the track the snake lies on (the stretch its body covers during the film)."""
    from scipy.spatial import cKDTree; q = (an.tr.s < 34 + LEN + 3) & (an.tr.s > ahead); return cKDTree(an.tr.P[q][::4]).query(np.stack([x, y], 1))[0]
def bank(C, seen, an, y0=-90, y1=95, seed=3, dense=1., hide=0.):
    """Undergrowth on the snake's bank. It thins out over the mud but reaches the animal; hide > 0 lets leaves close over the body."""
    P = library(C); lib = []; ix = {}
    for k, L in P.items(): ix[k] = np.arange(len(lib), len(lib) + len(L)); lib += L
    r = np.random.default_rng(seed); pts = []
    def lay(kinds, n, f, s0, s1, gap, sink=.03, tilt=.12):
        x = r.uniform(-4, 62, n); y = r.uniform(y0, y1, n); X = np.array([rx(q) + hw(q) * math.sqrt(1 + float(slope(q)) ** 2) for q in y]) + x; ok = r.random(n) < f(x, y); X, y, x = X[ok], y[ok], x[ok]; ok = bodydist(X, y, an) > gap; X, y = X[ok], y[ok]; Q = np.stack([X, y, height(X, y) - sink], 1); v = seen(Q, 0, 330); Q = Q[v]; m = len(Q); c = np.concatenate([ix[k] for k in kinds]); pts.append((Q, r.choice(c, m), r.uniform(0, 6.28, m), r.uniform(s0, s1, m), r.normal(0, tilt, (m, 2))))
    cl = lambda x, y, s, a, b: ss(a, b, fbm(x + 50, y + 200, s, 3, 77)); h_ = 1 - hide
    lay(['paddle'], int(2600 * dense), lambda x, y: ss(3, 13, x) * cl(x, y, .10, .42, .56) * .9, .7, 1.5, 1.7 * h_); lay(['heart'], int(3600 * dense), lambda x, y: ss(1, 9, x) * cl(x + 90, y, .13, .42, .55), .7, 1.5, 1.45 * h_); lay(['fern'], int(4200 * dense), lambda x, y: ss(1, 8, x) * cl(x, y + 90, .14, .40, .54), .8, 1.7, 1.4 * h_); lay(['small'], int(4200 * dense), lambda x, y: ss(1.2, 7, x) * cl(x + 30, y + 30, .15, .42, .56), .7, 1.4, 1.4 * h_); lay(['weed'], int(6000 * dense), lambda x, y: ss(.4, 4, x) * cl(x, y, .2, .40, .56) * .9, .7, 1.8, 1.25 * h_); lay(['grass'], int(5200 * dense), lambda x, y: ss(-.6, 1.5, x) * ss(20, 7, x) * cl(x + 70, y + 10, .11, .46, .56), .6, 1.4, 1.3 * h_); lay(['root'], 60, lambda x, y: ss(3, 14, x), .8, 1.7, 2.4, .25, .1); lay(['log'], 26, lambda x, y: ss(-3, 4, x) * .8, .8, 1.4, 4.2, .25, .05)
    Q, i, a, s, t = [np.concatenate([p[j] for p in pts]) for j in range(5)]; scatter("bank", Q, i, a, s, lib, C, r.random(len(Q)), t); print("bank plants", len(Q), flush=True)
def litter(C, seen, n=2000):
    """fallen leaves, twigs and small floating plants drifting in the slack water beside the bank."""
    lf = []
    for j, c in enumerate(((.10, .055, .015), (.055, .080, .014), (.13, .085, .022), (.030, .065, .012))): a = np.linspace(0, 6.28, 9)[:-1]; V = [(0, 0, .012)] + [(.17 * math.cos(q), .075 * math.sin(q), .006 + .02 * math.cos(q) ** 2) for q in a]; k = M(f"litter{j}", c, .6); o = fmesh(f"litter{j}", V, [[0, 1 + i, 1 + (i + 1) % 8] for i in range(8)], k.m, C); o.location = (0, 0, -80); lf.append(o)
    r = np.random.default_rng(8); y = r.uniform(-75, 60, n); off = r.exponential(6.5, n); x = np.array([rx(q) + hw(q) * math.sqrt(1 + float(slope(q)) ** 2) for q in y]) - off + 1.5; ok = (fbm(x, y * .35, .16, 3, 91) > .47); P = np.stack([x, y, 0 * x + .01], 1)[ok]; P = P[seen(P, 0, 160)]; m = len(P)
    if m: scatter("litter", P, r.integers(0, 4, m), r.uniform(0, 6.28, m), r.uniform(.3, .95, m), lf, C, r.random(m), r.normal(0, .04, (m, 2)))
def site(C, seen, an, near=130, mid=420, far=5200, reg=(-1500, 2400, -900, 3500), sp=2.6, gap=7.5, dense=1., hide=0., close=.8, only=None):
    """Everything round the snake: land, water, forest, undergrowth."""
    xs = axis(12, 55, 6500, close, 110); ys = axis(0, 80, 8000, close, 110); terrain(C, xs, ys); water(C, None, near=(axis(-10, 34, 6500, .55, 160), axis(-12, 50, 8000, .55, 160), lambda x, y: np.minimum(np.abs(bodydist(x, y, an)), 90.))); litter(C, seen); inside = lambda x, y, g: (np.abs(y) < 110) & (np.abs(x - 25) < 90)
    def cl(g):
        def f(x, y): r = np.zeros(len(x), bool); q = inside(x, y, g); r[q] = bodydist(x[q], y[q], an) < g; return r
        return f
    forest(C, seen, reg, clear=cl(gap), near_d=near, mid_d=mid, far_max=far); under(C, seen, (-900, 900, max(reg[2], -900), 2400), clear=cl(4.2), sp=sp); bank(C, seen, an, dense=dense, hide=hide)
