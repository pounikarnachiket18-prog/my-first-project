"""Character factory (carried over from this repo's indian-courtroom film): original designs sculpted from the CC0 MakeHuman base mesh.

build(spec) -> dict(rig, body, parts[], joints)
Faces -Y, Z up, metres. Everything is driven by one armature + facial shape keys.
"""
import bpy, bmesh, numpy as np, math, os
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from . import materials as M

MPFB = "bl_ext.user_default.mpfb"
EXPR = ["eye-left-closure","eye-right-closure","eye-left-slit","eye-right-slit","eye-left-opened-up","eye-right-opened-up",
        "eyebrows-left-down","eyebrows-right-down","eyebrows-left-inner-up","eyebrows-right-inner-up","eyebrows-left-up","eyebrows-right-up",
        "mouth-corner-puller","mouth-depression","mouth-open","mouth-part-later","mouth-compression","mouth-retraction","mouth-elevation",
        "nose-left-elevation","nose-right-elevation","mouth-protusion","mouth-pursing","mouth-eversion","mouth-upward-retraction","eyebrows-left-extern-up","eyebrows-right-extern-up","nose-compression"]

def _svc():
    import addon_utils, importlib
    addon_utils.enable(MPFB, default_set=True) if not hasattr(bpy.types.Scene, "MPFB_ready") else None
    H = importlib.import_module(MPFB+".services.humanservice").HumanService
    T = importlib.import_module(MPFB+".services.targetservice").TargetService
    return H, T

def tpath(rel):
    base = bpy.utils.user_resource('EXTENSIONS', path='user_default')
    return os.path.join(base, "mpfb/data/targets", rel + ".target.gz")

def coords(me):
    a = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def set_coords(me, a):
    me.vertices.foreach_set("co", a.ravel()); me.update()

def gmask(ob, name):
    gi = ob.vertex_groups[name].index
    return np.array([any(g.group == gi for g in v.groups) for v in ob.data.vertices])

def gweights(ob, names):
    ids = {ob.vertex_groups[n].index for n in names if n in ob.vertex_groups}
    return np.array([sum(g.weight for g in v.groups if g.group in ids) for v in ob.data.vertices])

def smoothstep(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def _stylise(ob, sp, J):
    c = coords(ob.data)
    # larger, more readable eyes (smooth local swell incl. eyeball + lash helpers)
    for s in "lr":
        e = J[f"joint-{s}-eye"]; r = .024
        d = c-e; w = np.exp(-(d[:,0]**2+d[:,2]**2)/(2*(r*.95)**2))*smoothstep(-.07, -.0, -d[:,1]+.0-.02+.02)
        k = 1+(sp["eye"]-1)*w
        c = e+d*np.stack([k, 1+(k-1)*.6, k*1.0], 1)
    # head enlarged about the top of the neck, blended down the neck
    piv = J["joint-neck"].copy()
    zc = J["joint-head"][2]
    w = smoothstep(piv[2]-.01, zc+.015, c[:,2])
    arms = np.abs(c[:,0]) > .16
    w[arms] = 0
    k = 1+(sp["head"]-1)*w
    c = piv+(c-piv)*k[:,None]
    for s in "lr":   # slightly generous hands
        a, b = J[f"joint-{s}-elbow"], J[f"joint-{s}-hand"]; d = (b-a)/np.linalg.norm(b-a); q = c-b
        w = smoothstep(-.01, .05, q@d)*(np.linalg.norm(q, axis=1) < .32); c = b+q*(1+(sp.get("hands", 1.08)-1)*w)[:,None]
    set_coords(ob.data, c)

def joints(ob):
    c = coords(ob.data); out = {}
    for g in ob.vertex_groups:
        if g.name.startswith("joint-"):
            out[g.name] = c[gmask(ob, g.name)].mean(0)
    return out

def _keep(ob, keep):
    """delete all verts where keep is False (shape keys/weights survive)"""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def _dup(ob, name):
    o = ob.copy(); o.data = ob.data.copy(); o.name = name; o.data.name = name
    ob.users_collection[0].objects.link(o); return o

def _nokeys(o):
    if o.data.shape_keys: o.shape_key_clear()

def _arm(o, rig):
    for m in [m for m in o.modifiers if m.type == 'ARMATURE']: o.modifiers.remove(m)
    m = o.modifiers.new("Rig", 'ARMATURE'); m.object = rig; o.parent = rig

def _lap(me, c, it, lam=.5, fix=None):
    E = np.array([e.vertices[:] for e in me.edges]); n = len(c)
    deg = np.bincount(E.ravel(), minlength=n).astype(float); deg[deg == 0] = 1
    for _ in range(it):
        s = np.zeros_like(c)
        np.add.at(s, E[:,0], c[E[:,1]]); np.add.at(s, E[:,1], c[E[:,0]])
        d = s/deg[:,None]-c
        if fix is not None: d[fix] = 0
        c = c+lam*d
    return c

def _normals(me):
    a = np.empty(len(me.vertices)*3); me.vertices.foreach_get("normal", a); return a.reshape(-1, 3)

def _subdiv(o, n=1):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True, smooth=.0)
    bm.to_mesh(o.data); bm.free()

def _loops(bm):
    be = [e for e in bm.edges if e.is_boundary]; seen = set(); out = []
    for e in be:
        if e in seen: continue
        st = [e]; comp = []; seen.add(e)
        while st:
            x = st.pop(); comp.append(x)
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in seen: seen.add(y); st.append(y)
        out.append(comp)
    return out

def _trim(o, where, steps, mat_index=0):
    """extrude boundary loops whose centroid satisfies where(c) through [(radial, axial, dz)] steps"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for lp in _loops(bm):
        vs = {v for e in lp for v in e.verts}
        cen = sum((v.co for v in vs), Vector())/len(vs)
        d = where(cen)
        if d is None: continue
        d = Vector(d); edges = lp
        if abs(d.z) > .9:
            for v in vs: v.co.z = cen.z
        else:
            for v in vs: v.co -= d*(v.co-cen).dot(d)
        for rad, ax in steps:
            r = bmesh.ops.extrude_edge_only(bm, edges=edges)
            nv = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
            edges = [g for g in r["geom"] if isinstance(g, bmesh.types.BMEdge)]
            for f in r["geom"]:
                if isinstance(f, bmesh.types.BMFace): f.material_index = mat_index; f.smooth = True
            cc = sum((v.co for v in nv), Vector())/len(nv)
            for v in nv:
                q = v.co-cc; q -= d*q.dot(d)
                if q.length > 1e-6: v.co += q.normalized()*rad
                v.co += d*ax
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(o.data); bm.free()

def smooth_edges(o, it=14):
    """relax open garment borders so cut lines read as sewn edges"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    nb = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bm.verts if v.is_boundary}
    ring = {w for v in nb for e in v.link_edges for w in [e.other_vert(v)] if not w.is_boundary}
    for _ in range(it):
        new = {v: v.co.lerp((n[0].co+n[1].co)/2, .6) for v, n in nb.items() if len(n) == 2}
        for v, c in new.items(): v.co = c
        new = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector())/len(v.link_edges), .35) for v in ring}
        for v, c in new.items(): v.co = c
    bm.to_mesh(o.data); bm.free()

def folds(c, n, amp, seed, freq=(9, 9, 22), limb=None):
    out = c.copy()
    for i, p in enumerate(c):
        q = Vector((p[0]*freq[0]+seed, p[1]*freq[1], p[2]*freq[2]))
        w = noise.noise(q+Vector((noise.noise(q*.4)*2,)*3))
        a = amp*(limb[i] if limb is not None else 1)
        out[i] = p+n[i]*a*w
    return out

# ------------------------------------------------------------------ hair
def hair(body, rig, name, roots, nrm, uvs, flow, length, n_guides, radius, mat, steps=9, clump=.75, lift=.006, seed=0, jitter=.12, tip=.15, hug=0, stick=0):
    """roots/nrm/uvs: sampled surface points. flow(p,n,t)->dir. length(p)->m"""
    rng = np.random.default_rng(seed); N = len(roots)
    dg = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    bvh = body["_bvh"] if False else _BVH[body.name]
    gi = rng.choice(N, min(n_guides, N), replace=False)
    G = np.zeros((len(gi), steps, 3))
    for a, i in enumerate(gi):
        p = Vector(roots[i]); L = length(roots[i])*(1+rng.normal()*.10); st = L/(steps-1)
        n = Vector(nrm[i]); jt = Vector(rng.normal(size=3))*jitter
        d = n.copy()
        for k in range(steps):
            G[a, k] = p
            t = k/(steps-1)
            f = Vector(flow(np.array(p), np.array(n), t))+jt
            dn = f.dot(n)
            if hug and dn: f -= n*dn*hug
            f.normalize()
            d = (d*.45+f*.55 if k else (n*.55+f*.45)).normalized()
            p = p+d*st
            loc, nn, _, dist = bvh.find_nearest(p)
            h = lift*(1+3*math.sin(min(t*1.4, 1)*math.pi/2))
            if loc is not None:
                sd = (p-loc).dot(nn)
                if sd < h and dist < .1: p = loc+nn*h
                elif stick and dist < .08: p = p-nn*((sd-h)*stick*(1-.35*t))
            n = nn if nn is not None else n
    from mathutils.kdtree import KDTree
    kd = KDTree(len(gi))
    for a, i in enumerate(gi): kd.insert(roots[i], a)
    kd.balance()
    near = np.array([kd.find(Vector(r))[1] for r in roots])
    t = np.linspace(0, 1, steps)
    off = roots-G[near, 0]
    sh = rng.uniform(.86, 1.06, N)
    pts = G[near]
    pts = pts[:, :1]+(pts-pts[:, :1])*sh[:, None, None]
    pts = pts+off[:, None]*(1-clump*t**.8)[None, :, None]
    pts += rng.normal(size=(N, 1, 3))*.0016*t[None, :, None]
    cu = bpy.data.hair_curves.new(name); cu.add_curves([steps]*N)
    cu.attributes["position"].data.foreach_set("vector", pts.astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", 'FLOAT', 'POINT')
    rr = radius*(1-(1-tip)*t**1.6)
    ra.data.foreach_set("value", np.tile(rr, N).astype(np.float32))
    ua = cu.attributes.new("surface_uv_coordinate", 'FLOAT2', 'CURVE'); ua.data.foreach_set("vector", uvs.astype(np.float32).ravel())
    o = bpy.data.objects.new(name, cu); body.users_collection[0].objects.link(o)
    cu.materials.append(mat); cu.surface = body; cu.surface_uv_map = body.data.uv_layers[0].name
    o.parent = body
    ng = bpy.data.node_groups.get("DeformHair")
    if not ng:
        ng = bpy.data.node_groups.new("DeformHair", 'GeometryNodeTree')
        ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
        a = ng.nodes.new("NodeGroupInput"); b = ng.nodes.new("GeometryNodeDeformCurvesOnSurface"); c = ng.nodes.new("NodeGroupOutput")
        ng.links.new(a.outputs[0], b.inputs[0]); ng.links.new(b.outputs[0], c.inputs[0])
    o.modifiers.new("Deform", 'NODES').node_group = ng
    return o
_BVH = {}
ASSETS = bpy.utils.user_resource("EXTENSIONS")+"/.user/user_default/mpfb/data"

def sample(body, weight, n, seed):
    """area*weight sampling of body triangles -> pos, normal, uv"""
    me = body.data; me.calc_loop_triangles(); rng = np.random.default_rng(seed)
    T = np.array([t.vertices[:] for t in me.loop_triangles]); L = np.array([t.loops[:] for t in me.loop_triangles])
    c = coords(me); no = _normals(me); uv = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    A = np.linalg.norm(np.cross(c[T[:,1]]-c[T[:,0]], c[T[:,2]]-c[T[:,0]]), axis=1)
    w = A*weight[T].mean(1); w[weight[T].min(1) <= 0] *= .15
    i = rng.choice(len(T), n, p=w/w.sum())
    r1 = np.sqrt(rng.random(n)); r2 = rng.random(n)
    b = np.stack([1-r1, r1*(1-r2), r1*r2], 1)
    P = (c[T[i]]*b[:,:,None]).sum(1); Nn = (no[T[i]]*b[:,:,None]).sum(1); Nn /= np.linalg.norm(Nn, axis=1)[:,None]
    return P, Nn, (uv[L[i]]*b[:,:,None]).sum(1)

# ------------------------------------------------------------------ build
def build(sp):
    H, T = _svc()
    col = bpy.data.collections.new("CHR_"+sp["name"]); bpy.context.scene.collection.children.link(col)
    lc = bpy.context.view_layer.layer_collection.children[col.name]; bpy.context.view_layer.active_layer_collection = lc
    mac = T.get_default_macro_info_dict(); mac.update(sp["macro"]); mac["race"] = sp.get("race", dict(asian=.22, caucasian=.63, african=.15))
    base = H.create_human(mask_helpers=False, macro_detail_dict=mac)
    for rel, v in sp["face"].items():
        rels = [rel] if "/l-" not in rel else [rel, rel.replace("/l-", "/r-")]
        for r in rels: T.load_target(base, tpath(r), weight=v, name="d_"+r.replace("/", "_"))
    T.bake_targets(base)
    _stylise(base, sp, joints(base))
    c = coords(base.data); c[:,2] -= c[gmask(base, "body"), 2].min(); set_coords(base.data, c)
    J = joints(base)
    rig = H.add_builtin_rig(base, "default"); rig.name = sp["name"]+"_rig"
    J = {k: v for k, v in joints(base).items()}
    worn = {}
    for key, rel in sp.get("assets", {}).items():
        o = H.add_mhclo_asset(os.path.join(ASSETS, rel), base, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN", import_weights=False)
        o.name = sp["name"]+"_"+key; worn[key] = o
        for m in list(o.modifiers):
            if m.type != 'ARMATURE': o.modifiers.remove(m)
    for e in EXPR:
        T.load_target(base, tpath("expression/units/caucasian/"+e), weight=0, name=e)
    for m in list(base.modifiers): base.modifiers.remove(m)
    parts = []
    N = sp["name"]
    C0 = coords(base.data); hipz = J["joint-pelvis"][2]; neck = J["joint-neck"]; wrist = J["joint-l-hand"]; ank = J["joint-l-ankle"]; knee = J["joint-l-knee"]
    eyeL = J["joint-l-eye"]; mouth = C0[gmask(base, "lips")].mean(0)
    tights = gmask(base, "helper-tights"); skirtm = gmask(base, "helper-skirt")
    armw = gweights(base, [b.name for b in rig.data.bones if any(k in b.name for k in ("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))])
    C = coords(base.data)

    # ---- body (skin, teeth, tongue, lashes)
    body = _dup(base, N+"_body")
    masks = {k: gmask(base, k) for k in ("body", "helper-upper-teeth", "helper-lower-teeth", "helper-tongue", "helper-l-eyelashes-1", "helper-r-eyelashes-1", "helper-l-eyelashes-2", "helper-r-eyelashes-2", "scalp", "lips", "ears", "fingernails")}
    hid = sp["hide"](C, J, armw)          # skin hidden by clothing
    keep = (masks["body"] & ~hid)
    for k in masks:
        if "teeth" in k or "tongue" in k or ("lash" in k and k[-1] in sp.get("lashes", "12")): keep |= masks[k]
    for k in list(masks):     # lower lashes read as heavy eyeliner at this scale: drop them
        if "lash" in k and C[masks[k], 2].mean() < eyeL[2]: keep &= ~masks[k]
    lab = np.zeros(len(C), int)
    lab[masks["helper-upper-teeth"] | masks["helper-lower-teeth"]] = 1; lab[masks["helper-tongue"]] = 2
    for k in masks:
        if "lash" in k: lab[masks[k]] = 3
    scalp = gweights(base, ["scalp"]); lipw = gweights(base, ["lips"]); earw = gweights(base, ["ears"]); nailw = gweights(base, ["fingernails"])
    # blush map
    def spot(p, r): return np.exp(-((C-p)**2).sum(1)/(2*r*r))
    nose = C[masks["body"] & (np.abs(C[:,0]) < .006) & (C[:,2] < eyeL[2]-.015) & (C[:,2] > mouth[2]+.012)]
    nt = nose[nose[:,1].argmin()]
    hs = sp["head"]
    ck = np.array([eyeL[0]*1.28, nt[1]+.035*hs, (nt[2]*1.0+eyeL[2]*0)-.004])
    bl = .75*spot(ck, .017*hs)+.75*spot(ck*[-1, 1, 1], .017*hs)+.65*spot(nt, .010*hs)+.45*earw
    # knuckles
    for s in "lr":
        for f in range(1, 6): bl = bl+.35*spot(J[f"joint-{s}-finger-{f}-1"], .010)+.25*spot(J[f"joint-{s}-finger-{f}-3"], .008)
    fh = (C[:,2]-eyeL[2])/hs; wr = smoothstep(.036, .046, fh)*smoothstep(.080, .066, fh)*smoothstep(.056*hs, .030*hs, np.abs(C[:,0]))*(C[:,1] < J["joint-head"][1])
    cr = sum(np.exp(-((C-(eyeL*[s, 1, 1]+np.array([s*.026, .006, -.002])*hs))**2).sum(1)/(2*(.0085*hs)**2)) for s in (1, -1))
    for nm, a in (("wrinkle", wr), ("crow", cr), ("blush", bl), ("lipmask", lipw), ("nails", nailw), ("scalpmask", scalp)):
        at = body.data.attributes.new(nm, 'FLOAT', 'POINT'); at.data.foreach_set("value", np.clip(a, 0, 1).astype(np.float32))
    body.data.materials.clear()
    for m in (M.skin(N, sp), M.simple(N+"_teeth", (.80, .76, .68), .25), M.simple(N+"_tongue", (.45, .12, .11), .4), M.simple(N+"_lash", sp["lash_col"], .7)): body.data.materials.append(m)
    pv = np.array([lab[p.vertices[0]] for p in body.data.polygons]); body.data.polygons.foreach_set("material_index", pv); body.data.polygons.foreach_set("use_smooth", np.ones(len(pv), bool))
    _keep(body, keep)
    vx = coords(body.data)
    tris = body.data; _BVH[body.name] = BVHTree.FromPolygons([Vector(v) for v in vx], [p.vertices[:] for p in tris.polygons if p.material_index == 0])
    body.add_rest_position_attribute = True
    parts.append(body)

    # ---- eyes
    for s, S in (("l", "L"), ("r", "R")):
        g = C[gmask(base, f"helper-{s}-eye")]; cen = (g.max(0)+g.min(0))/2; r = (g[:,0].max()-g[:,0].min())/2
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=cen); e = bpy.context.object
        e.name = f"{N}_eye_{S}"; e.scale = (r, r, r); e.data.materials.append(M.eye(N, sp["iris"])); bpy.ops.object.shade_smooth()
        mw = Matrix.Translation(Vector(cen))@Matrix.Diagonal((r, r, r, 1))
        e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = "eye."+S; bpy.context.view_layer.update(); e.matrix_world = mw
        parts.append(e)

    ctx = dict(base=base, rig=rig, C=C, J=J, armw=armw, tights=tights, skirt=skirtm, body=body, hipz=hipz, neck=neck, sp=sp, parts=parts, N=N, nt=nt, eyeL=eyeL, mouth=mouth, ank=ank, knee=knee, wrist=wrist, worn=worn)
    sp["wardrobe"](ctx)
    sp["groom"](ctx)
    m = body.modifiers.new("Rig", 'ARMATURE'); m.object = rig; body.parent = rig
    ss = body.modifiers.new("Sub", 'SUBSURF'); ss.levels = 0; ss.render_levels = 1
    bpy.data.objects.remove(base)
    rig.hide_render = True
    return dict(rig=rig, body=body, parts=parts, J=J, spec=sp, col=col)

# ------------------------------------------------------------------ garments
def garment(ctx, name, sel, offset, mats, smooth=4, fold=.004, foldfreq=(9, 9, 22), shape=None, trims=(), thick=.004, seed=0, src=None, sub=1, foldmask=None, edges=0):
    o = _dup(ctx["base"], ctx["N"]+"_"+name); _nokeys(o); o.data.materials.clear()
    for m in mats: o.data.materials.append(m)
    keep = (ctx["tights"] if src is None else src) & sel
    # keep only faces fully selected
    o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), int))
    _keep(o, keep)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for _ in range(sub): _subdiv(o)
    c = _lap(o.data, coords(o.data), smooth); set_coords(o.data, c)
    n = _normals(o.data)
    off = offset(c) if callable(offset) else offset
    c = c+n*(off[:,None] if hasattr(off, "__len__") else off)
    if shape: c = shape(c)
    set_coords(o.data, c)
    if edges: smooth_edges(o, edges)
    c = coords(o.data); n = _normals(o.data)
    c = folds(c, n, fold, seed*7.3, foldfreq, foldmask(c) if foldmask else None); set_coords(o.data, c)
    for w, steps, mi in trims: _trim(o, w, steps, mi)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool)); o.data.update()
    _arm(o, ctx["rig"])
    sd = o.modifiers.new("Thick", 'SOLIDIFY'); sd.thickness = thick; sd.offset = 0
    ss = o.modifiers.new("Sub", 'SUBSURF'); ss.levels = 0; ss.render_levels = 1
    ctx["parts"].append(o); return o

def boots(ctx, mat, sole, height=.17, puff=.010):
    J = ctx["J"]; C = ctx["C"]; z = C[:,2]
    ax = ctx["ank"]
    def shape(c):
        c = c.copy(); top = smoothstep(.09, height, c[:,2])
        for s in (1, -1):
            m = c[:,0]*s > 0; a = np.array([ax[0]*s, ax[1]+.0])
            d = c[m][:,:2]-a; c[m, 0] = a[0]+d[:,0]*(1+.10*top[m]); c[m, 1] = a[1]+d[:,1]*(1+.06*top[m])
        c[:,2] = np.maximum(c[:,2], .022)
        # fuller toe box
        toe = smoothstep(-.02, -.12, c[:,1]-ax[1]); c[:,2] += .012*toe*smoothstep(.02, .06, c[:,2])
        return c
    o = garment(ctx, "boots", z < height, puff, [mat, mat], smooth=10, fold=.003, foldfreq=(14, 14, 40), shape=shape, thick=.005,
                trims=[(lambda c: (0, 0, 1), [(.004, .004), (.003, .012), (-.002, .006)], 1)], foldmask=lambda c: smoothstep(.05, .10, c[:,2]))
    # soles
    from mathutils.geometry import convex_hull_2d
    c = coords(o.data)
    for s, S in ((1, "L"), (-1, "R")):
        p = c[(c[:,0]*s > 0) & (c[:,2] < .05)][:, :2]
        h = [p[i] for i in convex_hull_2d([Vector(q) for q in p])]; h = np.array(h); cen = h.mean(0)
        # resample
        per = np.vstack([h, h[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(per, axis=0), axis=1))]
        u = np.linspace(0, L[-1], 48, endpoint=False); q = np.stack([np.interp(u, L, per[:,k]) for k in (0, 1)], 1)
        for _ in range(4): q = q*.5+(np.roll(q, 1, 0)+np.roll(q, -1, 0))*.25
        # waist of the sole
        ty = (q[:,1]-cen[1]); q[:,0] = cen[0]+(q[:,0]-cen[0])*(1-.16*np.exp(-((ty-.03)/.03)**2))
        rings = [(0, .97), (.004, 1.03), (.022, 1.045), (.027, 1.0)]
        V = [(cen[0]+(a-cen[0])*k, cen[1]+(b-cen[1])*k, zz) for zz, k in rings for a, b in q]
        n = len(q); F = [(r*n+i, r*n+(i+1) % n, (r+1)*n+(i+1) % n, (r+1)*n+i) for r in range(3) for i in range(n)]+[tuple(range(n))[::-1], tuple(3*n+i for i in range(n))]
        me = bpy.data.meshes.new("sole"); me.from_pydata(V, [], F); so = bpy.data.objects.new(ctx["N"]+"_sole_"+S, me); ctx["body"].users_collection[0].objects.link(so)
        me.materials.append(sole); a, b = so.vertex_groups.new(name="foot."+S), so.vertex_groups.new(name="toe1-1."+S)
        by = J[f"joint-{S.lower()}-toe-1-1"][1]
        for i, v in enumerate(V):
            w = float(smoothstep(by+.02, by-.03, np.array([v[1]]))[0]); a.add([i], 1-w, 'REPLACE'); b.add([i], w, 'REPLACE')
        _arm(so, ctx["rig"]); ctx["parts"].append(so)
    return o
