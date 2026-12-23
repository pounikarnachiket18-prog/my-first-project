"""Hand props and the cottage kitchen."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from . import materials as M, sets as S
def mesh(name, V_, F_, mats, mi=None, smooth=True, bev=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_], [], F_); [me.materials.append(m) for m in (mats if isinstance(mats, (list, tuple)) else [mats])]
    if mi is not None: me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", np.full(len(F_), smooth)); o = S.obj(name, me)
    if bev: b = o.modifiers.new("b", 'BEVEL'); b.width = bev; b.segments = 2
    return o
def lathe(V_, F_, prof, n=32, c=(0, 0, 0)):
    o = len(V_)
    for r, z in prof: V_ += [(c[0]+r*math.cos(6.2832*i/n), c[1]+r*math.sin(6.2832*i/n), c[2]+z) for i in range(n)]
    F_ += [(o+a*n+i, o+a*n+(i+1) % n, o+(a+1)*n+(i+1) % n, o+(a+1)*n+i) for a in range(len(prof)-1) for i in range(n)]
def tube(V_, F_, pts, r, n=8):
    pts = [Vector(p) for p in pts]; o = len(V_)
    for k, p in enumerate(pts):
        d = (pts[min(k+1, len(pts)-1)]-pts[max(k-1, 0)]).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); V_ += [tuple(p+(u*math.cos(6.2832*i/n)+w*math.sin(6.2832*i/n))*(r[k] if hasattr(r, '__len__') else r)) for i in range(n)]
    F_ += [(o+k*n+i, o+k*n+(i+1) % n, o+(k+1)*n+(i+1) % n, o+(k+1)*n+i) for k in range(len(pts)-1) for i in range(n)]
def mug(name="Mug", col="#efe4cd", band="#6f8f63", tea=True):
    """stoneware mug, origin at the base centre, handle along -X"""
    V_, F_ = [], []; lathe(V_, F_, [(.001, .004), (.034, .0), (.040, .006), (.0425, .030), (.0420, .065), (.0425, .092), (.0415, .095), (.0385, .092), (.0380, .040), (.034, .010), (.001, .008)]); k = len(F_)
    tube(V_, F_, [(-.040-.032*math.sin(t), 0, .050+.028*math.cos(t)) for t in np.linspace(0, math.pi, 10)], .0062); h = len(F_)
    lathe(V_, F_, [(.0385, .080), (.001, .080)] if tea else [(.001, .009), (.001, .0091)])
    m, nt, b = M.new("glaze"+col)
    if nt:
        g = M.N(nt, 'ShaderNodeTexCoord'); s = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Object'], s.inputs[0]); r = M.ramp(nt, s.outputs[2], [(.0, (0,)*3), (.055, (0,)*3), (.056, (1,)*3), (.078, (1,)*3), (.079, (0,)*3)]); n = M.noise(nt, 40, 3, g.outputs['Object']); c = M.mix(nt, M.srgb(col), M.srgb("#d8c49c"), M.ramp(nt, n.outputs[0], [(.5, (0,)*3), (.7, (.5,)*3)])); nt.links.new(M.mix(nt, c, M.srgb(band), r), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .28
    return mesh(name, V_, F_, [m, M.simple("tea", (.10, .032, .008), .08)], [0]*h+[1]*(len(F_)-h))
def round_table(loc=(0, 0, 0), r=.36, h=.72):
    V_, F_ = [], []; lathe(V_, F_, [(.001, h-.022), (r-.01, h-.022), (r, h-.012), (r-.004, h), (.001, h)], 48); lathe(V_, F_, [(.03, .05), (.028, h-.03)], 16)
    for a in (0.5, 2.6, 4.7): tube(V_, F_, [(math.cos(a)*q*.30, math.sin(a)*q*.30, .22-.22*q**1.4+.012) for q in np.linspace(.05, 1, 8)], .015)
    o = mesh("GardenTable", V_, F_, plaster("painted_iron", "#7f9a8c")); o.location = loc; return o
def wood(name="oldpine", a="#6b4a2c", b_="#a77b4c", sc=(1.6, 22, 22)):
    m, nt, b = M.new(name)
    if nt: L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = sc; n = M.noise(nt, 1.6, 6, mp.outputs[0]); L.new(M.ramp(nt, n.outputs[0], [(.3, M.srgb(a)), (.7, M.srgb(b_))]), b.inputs['Base Color']); L.new(M.bump(nt, n.outputs[0], .35, .003), b.inputs['Normal']); b.inputs['Roughness'].default_value = .55
    return m
def plaster(name, col):
    m, nt, b = M.new(name)
    if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); n = M.noise(nt, 2.2, 6, tc.outputs['Object']); n2 = M.noise(nt, 26, 5, tc.outputs['Object']); nt.links.new(M.mix(nt, M.srgb(col), M.mix(nt, M.srgb(col), (.30, .27, .22), .35), M.ramp(nt, n.outputs[0], [(.45, (0,)*3), (.8, (.6,)*3)])), b.inputs['Base Color']); nt.links.new(M.bump(nt, n2.outputs[0], .35, .004), b.inputs['Normal']); b.inputs['Roughness'].default_value = .9
    return m
def kitchen():
    """Rose Cottage kitchen, seen through its doorway. Room x -1.9..1.9, y -1.7..2.0, doorway at y=-1.7. Window in the left wall."""
    w, d0, d1, h = 1.9, -1.7, 2.0, 2.45; W, WF, P, PF, B, BF = [], [], [], [], [], []
    wl = plaster("limewash", "#ded3bd"); pine = wood(); dark = wood("oldbeam", "#2c1d12", "#54381f"); sage = M.simple("sagepaint", M.srgb("#8f917c"), .5)
    S.box(W, WF, (0, d1+.1, h/2), (2*w+.4, .2, h)); S.box(W, WF, (w+.1, (d0+d1)/2, h/2), (.2, d1-d0, h)); S.box(W, WF, (0, (d0+d1)/2, h+.05), (2*w+.4, d1-d0+.4, .1))
    y0, y1, z0, z1 = -.25, 1.15, .98, 1.98      # window opening
    S.box(W, WF, (-w-.12, (d0+y0)/2, h/2), (.24, y0-d0, h)); S.box(W, WF, (-w-.12, (y1+d1)/2, h/2), (.24, d1-y1, h)); S.box(W, WF, (-w-.12, (y0+y1)/2, z0/2), (.24, y1-y0, z0)); S.box(W, WF, (-w-.12, (y0+y1)/2, (z1+h)/2), (.24, y1-y0, h-z1))
    mesh("KitchenWalls", W, WF, wl, smooth=False); W, WF = [], []
    for s in (-1, 1): S.box(W, WF, (s*(w/2+.36), d0-.12, 1.04), (w-.62, .24, 2.08))
    S.box(W, WF, (0, d0-.12, 2.64), (2*w, .24, 1.12)); mesh("HallWall", W, WF, plaster("hallwall", "#3b3228"), smooth=False)
    for s in (-1, 1): S.box(B, BF, (s*.72, d0-.16, 1.05), (.11, .34, 2.1))
    S.box(B, BF, (0, d0-.16, 2.14), (1.55, .34, .13))
    for y in (-.9, .15, 1.2): S.box(B, BF, (0, y, h-.07), (2*w, .16, .17))
    mesh("Beams", B, BF, dark, smooth=False, bev=.01)
    for y in (y0, (y0+y1)/2, y1): S.box(P, PF, (-w-.16, y, (z0+z1)/2), (.05, .055, z1-z0))
    for z in (z0, (z0+z1)/2, z1): S.box(P, PF, (-w-.16, (y0+y1)/2, z), (.05, y1-y0, .05))
    S.box(P, PF, (-w+.02, (y0+y1)/2, z0-.02), (.34, y1-y0+.16, .045)); mesh("Window", P, PF, M.simple("whitepaint", (.72, .70, .64), .45), smooth=False, bev=.004)
    fl = mesh("Flags", [(-w, d0-2.6, 0), (w, d0-2.6, 0), (w, d1, 0), (-w, d1, 0)], [(0, 1, 2, 3)], S.tex("flags", "stone_pathway", .55, (.95, .86, .74), .6), smooth=False)
    T, TF = [], []; ty = .10      # scrubbed table
    for i in range(6): S.box(T, TF, (0, ty-.35+.14*i, .755), (1.45, .134, .04))
    for sx in (-1, 1):
        for sy in (-1, 1): S.box(T, TF, (sx*.63, ty+sy*.33, .37), (.075, .075, .74))
        S.box(T, TF, (sx*.63, ty, .68), (.03, .62, .10))
    for sy in (-1, 1): S.box(T, TF, (0, ty+sy*.33, .68), (1.22, .03, .10))
    mesh("KitchenTable", T, TF, pine, smooth=False, bev=.006)
    D, DF = [], []; dx, dy = .55, d1-.20      # dresser with plates on the back wall
    S.box(D, DF, (dx, dy, .44), (1.5, .42, .88)); S.box(D, DF, (dx, dy-.02, .90), (1.58, .48, .04)); S.box(D, DF, (dx, d1-.03, 1.5), (1.5, .04, 1.2))
    for z in (1.22, 1.56, 1.90): S.box(D, DF, (dx, d1-.13, z), (1.5, .20, .025))
    for s in (-1, 1): S.box(D, DF, (dx+s*.75, d1-.13, 1.42), (.03, .22, 1.04))
    for k in range(3): S.box(D, DF, (dx-.5+.5*k, dy-.215, .38), (.44, .02, .58)); S.box(D, DF, (dx-.5+.5*k, dy-.215, .77), (.44, .02, .14))
    mesh("Dresser", D, DF, sage, smooth=False, bev=.006); C, CF = [], []; rng = np.random.default_rng(2)
    for z in (1.24, 1.58):
        for k in range(6):
            x = dx-.62+.25*k; o = len(C); lathe(C, CF, [(.001, .0), (.055, .002), (.095, .012), (.098, .016), (.055, .007), (.001, .005)], 28)
            R = Matrix.Rotation(math.radians(78+rng.normal()*2), 3, 'X')
            for i in range(o, len(C)): q = R@Vector(C[i]); C[i] = (q.x+x, q.y+d1-.075, q.z+z+.098)
    mesh("Plates", C, CF, M.simple("creamware", M.srgb("#e8dcc2"), .25)); J, JF = [], []
    for x, s in ((dx-.55, 1.), (dx-.30, .8), (dx+.55, 1.1)): lathe(J, JF, [(.001, 0), (.05*s, 0), (.062*s, .05*s), (.055*s, .13*s), (.035*s, .16*s), (.040*s, .18*s), (.001, .18*s)], 24, (x, dy-.05, .92))
    mesh("Jugs", J, JF, M.simple("stoneware", M.srgb("#8a7a5f"), .4))
    K, KF = [], []; S.box(K, KF, (-1.05, d1-.02, 1.68), (.62, .035, .09))
    for k in range(3): tube(K, KF, [(-1.27+.22*k, d1-.03, 1.68), (-1.27+.22*k, d1-.11, 1.70)], .011)
    mesh("Pegs", K, KF, pine, smooth=False)
def stencil(name, base=("#9a7a50", "#c9a878"), ink=(.035, .03, .028), w=.34):
    """pale planed board with the Just KnowIt mark stencilled on its -Y face"""
    import os
    m = wood(name, *base, sc=(3, 24, 24)); nt = m.node_tree
    if m.get("logo"): return m
    m["logo"] = 1; L = nt.links; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tc = M.N(nt, 'ShaderNodeTexCoord'); s = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0]); c = M.N(nt, 'ShaderNodeCombineXYZ'); h = w*342/791
    for k, (src, d) in enumerate(((s.outputs[0], w), (s.outputs[2], h))): a = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L.new(src, a.inputs[0]); a.inputs[1].default_value = 1/d; a.inputs[2].default_value = .5; L.new(a.outputs[0], c.inputs[k])
    i = M.N(nt, 'ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(S.A+"/brand/justknowit-white.png"), check_existing=True); i.extension = 'CLIP'; L.new(c.outputs[0], i.inputs[0]); f = M.N(nt, 'ShaderNodeMath', operation='LESS_THAN'); L.new(s.outputs[1], f.inputs[0]); f.inputs[1].default_value = 0
    g = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(f.outputs[0], g.inputs[0]); L.new(i.outputs['Alpha'], g.inputs[1]); n = M.noise(nt, 60, 3, tc.outputs['Object']); q = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(g.outputs[0], q.inputs[0]); L.new(M.ramp(nt, n.outputs[0], [(.30, (.45,)*3), (.5, (1,)*3)]), q.inputs[1])
    old = b.inputs['Base Color'].links[0].from_socket; L.new(M.mix(nt, old, ink, q.outputs[0]), b.inputs['Base Color']); return m
def crate(loc, rot=0, w=.62, d=.40, h=.30, plants=9, seed=0):
    """nursery crate of young oaks; the front board carries the mark"""
    from . import vegetation as V
    par = S.link(bpy.data.objects.new("Crate", None)); pine = wood("cratepine", "#9a7a50", "#c9a878", (3, 24, 24)); V_, F_ = [], []
    for z in (.05, .155, .26): S.box(V_, F_, (0, d/2, z), (w, .014, .088)); [S.box(V_, F_, (s*w/2, 0, z), (.014, d, .088)) for s in (-1, 1)]
    S.box(V_, F_, (0, 0, .012), (w, d, .014)); [S.box(V_, F_, (sx*(w/2-.02), sy*(d/2-.02), h/2), (.035, .035, h)) for sx in (-1, 1) for sy in (-1, 1)]
    a = mesh("CrateBody", V_, F_, pine, smooth=False, bev=.003); a.parent = par; V_, F_ = [], []; S.box(V_, F_, (0, 0, 0), (w, .016, .215)); b = mesh("CrateFront", V_, F_, stencil("cratefront"), smooth=False, bev=.003); b.parent = par; b.location = (0, -d/2, .165)
    r = np.random.default_rng(seed)
    for i in range(plants): o = sapling(i % 4); o.parent = par; o.location = (-w/2+.09+(w-.18)*(i % 5)/4+r.normal()*.01, -.08+.17*(i//5), .06); o.rotation_euler = (r.normal()*.10, r.normal()*.10, r.uniform(0, 6)); o.scale = (r.uniform(.75, .95),)*3
    par.location = loc; par.rotation_euler[2] = rot; return par
def sapling(seed=0, ball=True):
    """young oak whip, roots wrapped in hessian; origin at the collar"""
    from . import vegetation as V
    o = S.obj("Sapling", V.tree("whip", 70+seed, 90)); 
    if ball:
        V_, F_ = [], []; lathe(V_, F_, [(.001, -.13), (.035, -.125), (.052, -.09), (.048, -.045), (.024, -.012), (.018, .004), (.026, .022)], 18); m, nt, b = M.new("hessian")
        if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); n = M.noise(nt, 220, 2, tc.outputs['Object']); nt.links.new(M.ramp(nt, n.outputs[0], [(.3, M.srgb("#6e5434")), (.7, M.srgb("#b99a68"))]), b.inputs['Base Color']); nt.links.new(M.bump(nt, n.outputs[0], .6, .003), b.inputs['Normal']); b.inputs['Roughness'].default_value = .95
        q = mesh("Hessian", V_, F_, m); q.parent = o
    return o
def spade():
    """planting spade, origin at the blade tip, shaft up +Z"""
    V_, F_ = [], []; tube(V_, F_, [(0, 0, .26), (0, .004, .6), (0, 0, .98)], .0165, 12); tube(V_, F_, [(-.055, 0, 1.02), (.055, 0, 1.02)], .014, 12); tube(V_, F_, [(0, 0, .96), (-.03, 0, 1.0), (-.052, 0, 1.02)], .010); tube(V_, F_, [(0, 0, .96), (.03, 0, 1.0), (.052, 0, 1.02)], .010); k = len(F_)
    n = 7; o = len(V_)
    for i in range(n):
        for j in range(n): x = (j/(n-1)*2-1); z = i/(n-1); V_.append((x*.082*(1 if z > .25 else .80+.8*z), .014*x*x-.006, z*.27))
    F_ += [(o+i*n+j, o+i*n+j+1, o+(i+1)*n+j+1, o+(i+1)*n+j) for i in range(n-1) for j in range(n-1)]; ob = mesh("Spade", V_, F_, [wood("ash", "#8a6a42", "#b8945f", (20, 20, 2)), M.simple("steel", (.32, .31, .30), .35, .9)], [0]*k+[1]*(len(F_)-k)); s = ob.modifiers.new("s", 'SOLIDIFY'); s.thickness = .003; return ob
def soil(x0, y0, x1, y1, n=260, amp=.035, holes=()):
    """worked bare ground with shallow furrows and clods"""
    from mathutils import noise
    xs, ys = np.linspace(x0, x1, n), np.linspace(y0, y1, n); X, Y = np.meshgrid(xs, ys); f = lambda x, y: amp*(.55*math.sin(x*5.2+.6*noise.noise(Vector((x*.4, y*.4, 0))))+1.3*noise.noise(Vector((x*3, y*3, 1)))+.7*noise.noise(Vector((x*9, y*9, 2))))
    H = np.array([f(a, b) for a, b in zip(X.ravel(), Y.ravel())]); 
    for (hx, hy, r_, up) in holes: d = np.hypot(X.ravel()-hx, Y.ravel()-hy); H = H*np.clip(d/r_, .25, 1)+up*np.exp(-(d/r_)**2*2.2)
    e = np.minimum.reduce([X.ravel()-x0, x1-X.ravel(), Y.ravel()-y0, y1-Y.ravel()]); H = H*np.clip(e, 0, 1)+.03-.05*(1-np.clip(e*1.5, 0, 1)); G_ = np.asarray(S.height(X.ravel(), Y.ravel()), float); H = np.where(e > .6, np.maximum(H, G_+.014), H); m, nt, b = M.new("soil")
    if nt: g = M.N(nt, 'ShaderNodeNewGeometry'); im = M.image(nt, "brown_mud_leaves_01_col.jpg", M.scaled(nt, g.outputs[0], .8)); n1 = M.noise(nt, 14, 6, g.outputs[0]); c = M.mix(nt, M.mix(nt, M.srgb("#4a3220"), M.srgb("#8a6644"), n1.outputs[0]), im, .35); nt.links.new(c, b.inputs['Base Color']); nt.links.new(M.bump(nt, n1.outputs[0], .8, .02), b.inputs['Normal']); b.inputs['Roughness'].default_value = .95
    i = np.arange(n*n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4); return mesh("Soil", np.stack([X.ravel(), Y.ravel(), H], 1).tolist(), F.tolist(), m)
def staked(seed):
    """planted whip with its stake, one mesh, for rows"""
    from . import vegetation as V
    t = V.tree("whip", 70+seed, 90); a = bpy.data.objects.new("tmp", t); V_, F_ = [], []; S.box(V_, F_, (.05, .02, .42), (.035, .035, .95)); me = bpy.data.meshes.new(f"staked{seed}"); nv = len(t.vertices); co = np.zeros(nv*3); t.vertices.foreach_get("co", co); P = [tuple(q) for q in co.reshape(-1, 3)]+V_; F = [tuple(p.vertices) for p in t.polygons]+[tuple(i+nv for i in f) for f in F_]; mi = [p.material_index for p in t.polygons]+[2]*len(F_)
    me.from_pydata(P, [], F); [me.materials.append(m) for m in t.materials]; me.materials.append(wood("stake", "#a88a5c", "#d6bb88", (20, 20, 2))); me.polygons.foreach_set("material_index", mi); at = me.attributes.new("lv", 'FLOAT', 'POINT'); src = t.attributes.get("lv"); lv = np.zeros(nv, np.float32); src and src.data.foreach_get("value", lv); at.data.foreach_set("value", np.concatenate([lv, np.zeros(len(V_), np.float32)])); bpy.data.objects.remove(a); return me
def trowel():
    """origin at the grip centre, blade along -Z"""
    V_, F_ = [], []; lathe(V_, F_, [(.001, .055), (.013, .052), (.015, .0), (.012, -.05), (.001, -.055)], 12); k = len(F_); tube(V_, F_, [(0, 0, -.05), (0, .012, -.085), (0, .004, -.115)], .0045); o = len(V_); n = 7
    for i in range(n):
        for j in range(n): x = j/(n-1)*2-1; u = i/(n-1); w = .034*(1-u**2.6)+.002; V_.append((x*w, .016*x*x-.004+.004, -.11-.14*u))
    F_ += [(o+i*n+j, o+i*n+j+1, o+(i+1)*n+j+1, o+(i+1)*n+j) for i in range(n-1) for j in range(n-1)]; ob = mesh("Trowel", V_, F_, [wood("ash", "#8a6a42", "#b8945f", (20, 20, 2)), M.simple("steel", (.32, .31, .30), .35, .9)], [0]*k+[1]*(len(F_)-k)); s = ob.modifiers.new("s", 'SOLIDIFY'); s.thickness = .002; return ob
def bulb():
    V_, F_ = [], []; lathe(V_, F_, [(.001, -.026), (.014, -.022), (.023, -.006), (.021, .010), (.010, .026), (.005, .040), (.001, .046)], 16); m, nt, b = M.new("bulbskin")
    if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (90, 90, 8); n = M.noise(nt, 1, 3, mp.outputs[0]); nt.links.new(M.ramp(nt, n.outputs[0], [(.3, M.srgb("#7a4a22")), (.7, M.srgb("#c58a4a"))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45
    return mesh("Bulb", V_, F_, m)
def trug(loc, rot=0):
    """shallow garden basket with bulbs"""
    par = S.link(bpy.data.objects.new("Trug", None)); V_, F_ = [], []; w, d = .40, .24
    for k in range(5): a = (k-2)*.42; S.box(V_, F_, (0, math.sin(a)*d/2*1.25, .10-math.cos(a)*.085), (w, .062, .008), Matrix.Rotation(a, 3, 'X'))
    tube(V_, F_, [(0, math.sin(a)*.155, .06+math.cos(a)*.20) for a in np.linspace(-1.75, 1.75, 14)], .009); a = mesh("TrugBody", V_, F_, wood("trugwood", "#9a7446", "#cfa873", (4, 20, 20)), smooth=False, bev=.002); a.parent = par; r = np.random.default_rng(3)
    for i in range(16): o = bulb(); o.parent = par; o.location = (r.uniform(-.15, .15), r.uniform(-.06, .06), .055+.022*(i % 3)); o.rotation_euler = tuple(r.uniform(-1.4, 1.4, 3))
    par.location = loc; par.rotation_euler[2] = rot; return par
def board(name, w, h, d, lw, base=("#cfc4a8", "#efe7d2"), point=False):
    """painted board with the Just KnowIt mark on its -Y face, optional finger point at +X"""
    V_ = [(-w/2, -d/2, -h/2), (w/2, -d/2, -h/2), (w/2+(h*.45 if point else 0), -d/2, 0), (w/2, -d/2, h/2), (-w/2, -d/2, h/2)]; V_ += [(x, d/2, z) for x, _, z in V_]; F_ = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)]+[(i, i+5, (i+1) % 5+5, (i+1) % 5) for i in range(5)]
    return mesh(name, V_, F_, stencil(name+"_m", base, (.05, .055, .05), lw), smooth=False, bev=.004)
def fingerpost(loc):
    par = S.link(bpy.data.objects.new("Fingerpost", None)); V_, F_ = [], []; S.box(V_, F_, (0, 0, 1.12), (.10, .10, 2.24)); S.box(V_, F_, (0, 0, 2.28), (.15, .15, .05)); a = mesh("Post", V_, F_, S.tex("limewood", "weathered_brown_planks", .6, (1.5, 1.45, 1.35), .8) if __import__("os").path.exists(S.A+"/textures/weathered_brown_planks_col.jpg") else wood("limewood", "#8f8672", "#c9bfa8", (20, 20, 2)), smooth=False, bev=.008); a.parent = par
    b = board("Finger", .74, .21, .035, .42, point=True); b.parent = par; b.location = (.40, -.07, 2.02); b.rotation_euler[2] = -.06; c = mesh("Finger2", *(lambda A_, B_: (S.box(A_, B_, (0, 0, 0), (.60, .035, .16)), (A_, B_))[1])([], []), wood("fingerpaint", "#cfc4a8", "#efe7d2", (3, 24, 24)), smooth=False, bev=.004); c.parent = par; c.location = (-.33, -.02, 1.76); c.rotation_euler[2] = .35; par.location = loc; return par
# ---------------------------------------------------------------- a liver-and-white spaniel
def fur(name, col, col2, sc=38):
    m, nt, b = M.new(name)
    if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (.35, 1, 1); n = M.noise(nt, sc, 5, mp.outputs[0]); p = M.noise(nt, 4.2, 2, tc.outputs['Object']); nt.links.new(M.mix(nt, M.mix(nt, M.srgb(col), M.srgb(col2), M.ramp(nt, p.outputs[0], [(.50, (0,)*3), (.53, (1,)*3)])), (.25, .2, .16), M.ramp(nt, n.outputs[0], [(.35, (.35,)*3), (.6, (0,)*3)])), b.inputs['Base Color']); nt.links.new(M.bump(nt, n.outputs[0], .9, .012), b.inputs['Normal']); b.inputs['Roughness'].default_value = .8
    return m
def blobs(name, L, mat, res=.012):
    """smooth body from metaballs: (x,y,z,rx,ry,rz)"""
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = res; mb.threshold = .12; o = S.link(bpy.data.objects.new(name+"_mb", mb))
    for x, y, z, a, b, c in L: e = mb.elements.new(type='ELLIPSOID'); e.co = (x, y, z); e.radius = 1.55; k = 1.; e.size_x, e.size_y, e.size_z = a*k, b*k, c*k
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); want = np.array([[x-a, y-b, z-c, x+a, y+b, z+c] for x, y, z, a, b, c in L]); lo, hi = want[:,:3].min(0), want[:,3:].max(0); co = (co-co.min(0))/(co.max(0)-co.min(0))*(hi-lo)+lo; me.vertices.foreach_set("co", co.ravel()); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); return S.obj(name, me)
class Dog:
    """walks along +X; four two-part legs, ears and tail with a little follow-through"""
    def __init__(s):
        lv, wh = "#6a3a20", "#efe6d6"; coat = fur("coat", lv, wh); leg = fur("legfur", wh, wh); ear = fur("earfur", "#5a2f19", "#5a2f19")
        s.body = blobs("DogBody", [(-.17, 0, .37, .12, .095, .105), (0, 0, .365, .15, .10, .11), (.15, 0, .38, .12, .10, .125), (.23, 0, .44, .07, .065, .09)], coat)
        s.head = blobs("DogHead", [(0, 0, 0, .075, .066, .066), (.085, 0, -.025, .055, .036, .034), (-.05, 0, -.04, .05, .05, .06)], fur("headfur", lv, lv)); blz = blobs("Blaze", [(.075, 0, .012, .062, .014, .030)], leg); blz.parent = s.head; s.ears = []
        for y in (-1, 1): e = blobs("Ear", [(0, 0, -.045, .034, .013, .062), (0, 0, -.085, .038, .014, .040)], ear); e.parent = s.head; e.location = (-.018, y*.066, .020); s.ears.append((e, y))
        V_, F_ = [], []; lathe(V_, F_, [(.001, -.012), (.013, -.006), (.014, .004), (.001, .012)], 12); nz = mesh("Nose", V_, F_, M.simple("nose", (.012, .010, .010), .25)); nz.parent = s.head; nz.location = (.140, 0, -.012)
        for y in (-1, 1): V_, F_ = [], []; lathe(V_, F_, [(.0105*math.cos(a), .0105*math.sin(a)) for a in np.linspace(-1.57, 1.57, 8)], 12); e = mesh("Eye", V_, F_, M.simple("dogeye", (.03, .014, .006), .06)); e.parent = s.head; e.location = (.052, y*.044, .022)
        s.legs = []
        for x, y, ph in ((.17, -.062, 0), (.17, .062, .5), (-.19, -.062, .75), (-.19, .062, .25)):
            u = blobs("LegU", [(0, 0, -.05, .042 if x < 0 else .036, .032, .085)], coat if x < 0 else leg); l = blobs("LegL", [(0, 0, -.07, .020, .019, .092), (.016, 0, -.155, .032, .022, .017)], leg); l.parent = u; l.location = (0, 0, -.115); s.legs.append((u, l, x, y, ph))
        s.tail = blobs("Tail", [(-.05, 0, .01, .07, .018, .018), (-.11, 0, .02, .05, .024, .026)], coat); V_, F_ = [], []; tube(V_, F_, [(.0, .068*math.cos(a), .084*math.sin(a)) for a in np.linspace(0, 6.283, 25)], .008); s.col = mesh("Collar", V_, F_, M.simple("collar", M.srgb("#4f7a5c"), .5))
    def pose(s, f, p, t, look=0, lift=0):
        w = t*2.1; bob = .008*math.sin(w*4*math.pi); K = lambda o, l, r: (setattr(o, "location", l), setattr(o, "rotation_euler", r), o.keyframe_insert("location", frame=f), o.keyframe_insert("rotation_euler", frame=f)); B = Vector(p)+Vector((0, 0, bob)); K(s.body, B, (0, .02*math.sin(w*4*math.pi+1), .03*math.sin(w*2*math.pi)))
        h = B+Vector((.315, 0, .56)); K(s.head, h, (0, math.radians(8-lift), math.radians(look))); K(s.col, B+Vector((.25, 0, .475)), (0, .75, 0))
        for e, y in s.ears: e.rotation_euler = (y*(-.10-.10*max(0, math.sin(w*4*math.pi+.8))), .10*math.sin(w*4*math.pi+.4), 0); e.keyframe_insert("rotation_euler", frame=f)
        for u, l, x, y, ph in s.legs: a = 2*math.pi*(w+ph); sw = .40*math.sin(a); kn = .55*max(0, math.cos(a)); K(u, B+Vector((x, y, .325)), (0, -sw, 0)); l.rotation_euler = (0, kn, 0); l.keyframe_insert("rotation_euler", frame=f)
        K(s.tail, B+Vector((-.275, 0, .40)), (.0, .45, .45*math.sin(t*15))); return B+Vector((.235, 0, .555))
_lead = {}
def lead(f, a, b):
    """slack lead redrawn with hooks on a curve"""
    if "o" not in _lead or _lead["o"].name not in bpy.data.objects: cu = bpy.data.curves.new("Lead", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .005; sp = cu.splines.new('POLY'); sp.points.add(9); cu.materials.append(M.simple("collar", M.srgb("#4f7a5c"), .5)); _lead["o"] = S.link(bpy.data.objects.new("Lead", cu))
    for i, p in enumerate(_lead["o"].data.splines[0].points): u = i/9; q = Vector(a).lerp(Vector(b), u); q.z -= .16*4*u*(1-u); p.co = (*q, 1); p.keyframe_insert("co", frame=f)
# ---------------------------------------------------------------- 1960s-style estate car, own design, no maker's marks
def estate():
    """nose toward +X, origin between the axles on the ground"""
    par = S.link(bpy.data.objects.new("Estate", None)); paint = M.simple("carpaint", M.srgb("#7d9c86"), .22); gl = M.simple("carglass", (.035, .045, .05), .05); chrome = M.simple("chrome", (.75, .75, .74), .12, 1.); tyre = M.simple("tyre", (.02, .02, .02), .8); ashw = wood("carash", "#a8763c", "#d2a765", (3, 20, 20))
    st = [(-1.86, .60, .42, .86), (-1.80, .72, .36, .92), (-1.2, .75, .30, .95), (-.2, .76, .28, .96), (.55, .76, .28, .97), (1.15, .72, .30, .93), (1.62, .66, .34, .87), (1.84, .56, .42, .76)]; n = 24; V_, F_ = [], []
    def loft(st, pw=4.2):
        o = len(V_)
        for x, w, z0, z1 in st:
            for i in range(n): a = 6.2832*i/n; c, s = math.cos(a), math.sin(a); V_.append((x, w*np.sign(c)*abs(c)**(2/pw), (z0+z1)/2+(z1-z0)/2*np.sign(s)*abs(s)**(2/pw)))
        F_.extend([(o+k*n+i, o+k*n+(i+1) % n, o+(k+1)*n+(i+1) % n, o+(k+1)*n+i) for k in range(len(st)-1) for i in range(n)]); F_.extend([tuple(o+i for i in range(n))[::-1], tuple(o+(len(st)-1)*n+i for i in range(n))])
    loft(st); body = mesh("CarBody", V_, F_, paint); body.modifiers.new("s", 'SUBSURF').render_levels = 2; body.parent = par
    V_, F_ = [], []; loft([(-1.72, .60, .88, 1.38), (-1.62, .64, .88, 1.45), (-.6, .66, .88, 1.49), (.15, .64, .88, 1.47), (.42, .60, .88, 1.36), (.80, .62, .88, .98)], 5); cab = mesh("Cabin", V_, F_, gl); cab.modifiers.new("s", 'SUBSURF').render_levels = 2; cab.parent = par
    V_, F_ = [], []; loft([(-1.74, .56, 1.42, 1.485), (-1.6, .62, 1.43, 1.52), (-.6, .64, 1.45, 1.545), (.12, .62, 1.44, 1.53), (.36, .54, 1.40, 1.47)], 3); r = mesh("Roof", V_, F_, paint); r.modifiers.new("s", 'SUBSURF').render_levels = 2; r.parent = par
    V_, F_ = [], []
    for sy in (-1, 1):       # ash frame round the load bay, pillars, doors
        for x in (-1.70, -1.18, -.62): S.box(V_, F_, (x, sy*.625, 1.17), (.055, .05, .52))
        S.box(V_, F_, (-1.16, sy*.755, .93), (1.16, .035, .055)); S.box(V_, F_, (-1.16, sy*.622, 1.42), (1.10, .05, .05)); S.box(V_, F_, (-1.70, sy*.735, .68), (.055, .05, .46)); S.box(V_, F_, (-.62, sy*.755, .68), (.05, .035, .50))
    w = mesh("AshFrame", V_, F_, ashw, smooth=False, bev=.006); w.parent = par; V_, F_ = [], []
    for sy in (-1, 1): S.box(V_, F_, (-.02, sy*.622, 1.17), (.045, .04, .56)); S.box(V_, F_, (.50, sy*.545, 1.16), (.05, .04, .56), Matrix.Rotation(-.62, 3, 'Y'))
    w = mesh("Pillars", V_, F_, paint, smooth=False, bev=.006); w.parent = par; V_, F_ = [], []
    for x in (1.83, -1.90): S.box(V_, F_, (x, 0, .50), (.055, 1.30, .085)); [S.box(V_, F_, (x-.09*np.sign(x), y, .50), (.18, .04, .04)) for y in (-.4, .4)]
    for sy in (-1, 1): S.box(V_, F_, (-.35, sy*.772, .82), (.12, .02, .02)); S.box(V_, F_, (-.25, sy*.765, .895), (1.9, .012, .014))
    for k in range(7): S.box(V_, F_, (1.835, 0, .56+.035*k), (.05, .62-.03*abs(k-3), .010))
    w = mesh("Brightwork", V_, F_, chrome, smooth=False, bev=.008); w.parent = par
    for sy in (-1, 1):
        for x, mt, nm in ((1.74, M.simple("lamp", (.55, .55, .50), .06), "Lamp"), (-1.86, M.simple("tail", (.45, .02, .01), .15), "Tail")): V_, F_ = [], []; s = 1 if x > 0 else -1; lathe(V_, F_, [(.001, .035), (.045, .025), (.066, .0), (.066, -.10)] if x > 0 else [(.001, .02), (.035, .01), (.04, -.04)], 20); q = mesh(nm, V_, F_, mt); q.parent = par; q.rotation_euler[1] = s*math.pi/2; q.location = (x+.04*s, sy*.52 if x > 0 else sy*.56, .73)
        V_, F_ = [], []; lathe(V_, F_, [(.064, -.08), (.088, -.06), (.088, .004), (.064, .012)], 24); q = mesh("Rim", V_, F_, chrome); q.parent = par; q.rotation_euler[1] = math.pi/2; q.location = (1.78, sy*.52, .73)
    W = []
    for x in (1.12, -1.10):
        for sy in (-1, 1): V_, F_ = [], []; lathe(V_, F_, [(.001, -.05), (.20, -.05), (.21, -.075), (.29, -.075), (.31, -.05), (.31, .05), (.29, .075), (.21, .075), (.20, .05), (.12, .055), (.10, .085), (.001, .09)], 32); q = mesh("Wheel", V_, F_, [tyre, chrome], [1 if k in (0, 1, 8, 9, 10) else 0 for k in range(11) for _ in range(32)]); q.data.transform(Matrix.Rotation(-math.pi/2*sy, 4, 'X')); q.parent = par; q.location = (x, sy*.705, .31); W.append(q.name)
    for x in (1.12, -1.10):
        for sy in (-1, 1): V_, F_ = [], []; tube(V_, F_, [(x+.37*math.cos(a), sy*.745, .33+.37*math.sin(a)) for a in np.linspace(-.1, 3.24, 18)], .022); q = mesh("Arch", V_, F_, paint); q.parent = par; V_, F_ = [], []; lathe(V_, F_, [(.001, 0), (.365, 0)], 28); q = mesh("Well", V_, F_, tyre); q.parent = par; q.rotation_euler[0] = math.pi/2*sy; q.location = (x, sy*.764, .33); q.scale = (1, 1, 1)
    par["wheels"] = W; return par
# ---------------------------------------------------------------- old England: tractor, telephone kiosk, church, lamp post
def _wheel(par, at, r, w, tyre, rim, lug=0):
    V_, F_ = [], []; lathe(V_, F_, [(.001, -w*.2), (r*.60, -w*.25), (r*.64, -w*.5), (r*.92, -w*.5), (r, -w*.3), (r, w*.3), (r*.92, w*.5), (r*.64, w*.5), (r*.60, w*.25), (r*.2, w*.3), (.001, w*.45)], 36); mi = [1 if k in (0, 1, 7, 8, 9) else 0 for k in range(10) for _ in range(36)]
    for i in range(lug):
        for s in (-1, 1): a = 6.2832*(i+.25*s)/lug; o = len(F_); S.box(V_, F_, (r*1.01*math.cos(a), r*1.01*math.sin(a), s*w*.22), (.05, .05, w*.52), Matrix.Rotation(a, 3, 'Z')@Matrix.Rotation(s*.6, 3, 'X')); mi += [0]*(len(F_)-o)
    q = mesh("Wheel", V_, F_, [tyre, rim], mi); q.data.transform(Matrix.Rotation(-math.pi/2*(1 if at[1] > 0 else -1), 4, 'X')); q.parent = par; q.location = at; return q
def tractor(col="#a8402c"):
    """small post-war farm tractor, invented design; nose toward +X"""
    par = S.link(bpy.data.objects.new("Tractor", None)); red = M.simple("tractorred", M.srgb(col), .42); grey = M.simple("tractorgrey", (.13, .13, .125), .6); tyre = M.simple("tyre", (.02, .02, .02), .8); lamp = M.simple("tlamp", (.75, .73, .66), .1)
    V_, F_ = [], []; prof = lambda x, w, z0, z1: [(x, -w, z0), (x, -w, z1-.10), (x, -w*.55, z1), (x, w*.55, z1), (x, w, z1-.10), (x, w, z0)]; st = [prof(*q) for q in ((-.10, .23, .72, 1.24), (.5, .22, .72, 1.22), (1.20, .20, .70, 1.17), (1.36, .19, .66, 1.12))]
    for q in st: V_ += q
    F_ += [(6*k+i, 6*k+(i+1) % 6, 6*k+6+(i+1) % 6, 6*k+6+i) for k in range(3) for i in range(6)]+[tuple(range(6))[::-1], tuple(range(18, 24))]; q = mesh("Bonnet", V_, F_, red, smooth=False, bev=.03); q.parent = par
    V_, F_ = [], []
    for s in (-1, 1): 
        for k in range(9): a = -.25+k*.32; S.box(V_, F_, (-.82+.72*math.cos(a), s*.62, .64+.72*math.sin(a)), (.05, .34, .25), Matrix.Rotation(-a, 3, 'Y'))     # mudguards
    q = mesh("Guards", V_, F_, red, smooth=False, bev=.01); q.parent = par; V_, F_ = [], []
    S.box(V_, F_, (-.45, 0, .66), (1.5, .34, .34)); S.box(V_, F_, (.75, 0, .62), (1.1, .22, .26)); S.box(V_, F_, (1.18, 0, .44), (.10, 1.10, .09)); S.box(V_, F_, (-.82, 0, .64), (.16, 1.2, .16)); S.box(V_, F_, (-.86, 0, 1.06), (.40, .44, .05)); S.box(V_, F_, (-1.05, 0, 1.20), (.05, .42, .26)); S.box(V_, F_, (1.365, 0, .90), (.02, .28, .36))
    tube(V_, F_, [(.62, .10, 1.2), (.62, .10, 1.86)], .032); tube(V_, F_, [(.62, .10, 1.86), (.56, .10, 1.93)], .034); tube(V_, F_, [(-.10, 0, 1.18), (-.38, 0, 1.44)], .016); tube(V_, F_, [(-.42+.10*math.cos(a), .20*math.sin(a), 1.46+.10*math.cos(a)) for a in np.linspace(0, 6.2832, 20)], .015); q = mesh("Works", V_, F_, grey, smooth=False); q.parent = par
    for s in (-1, 1): V_, F_ = [], []; lathe(V_, F_, [(.001, .03), (.05, .02), (.075, 0), (.05, -.10), (.001, -.12)], 18); q = mesh("TLamp", V_, F_, lamp); q.parent = par; q.rotation_euler[1] = math.pi/2; q.location = (1.22, s*.29, 1.0)
    for s in (-1, 1): _wheel(par, (-.82, s*.62, .64), .64, .28, tyre, red, 16); _wheel(par, (1.18, s*.56, .34), .34, .14, tyre, red)
    return par
def kiosk(loc, rot=0):
    """a red village telephone box, plain: no crown, no royal cipher"""
    par = S.link(bpy.data.objects.new("Kiosk", None)); par.location = loc; par.rotation_euler[2] = rot; red = M.simple("kioskred", (.42, .018, .014), .32); gl = M.simple("kioskglass", (.10, .13, .13), .06); cream = M.simple("kiosksign", (.80, .76, .62), .5); V_, F_ = [], []; w = .90
    S.box(V_, F_, (0, 0, .07), (w+.04, w+.04, .14)); S.box(V_, F_, (0, 0, 2.23), (w+.02, w+.02, .26)); S.box(V_, F_, (0, 0, 2.38), (w+.10, w+.10, .06))
    for r_, z in ((.44, 2.44), (.38, 2.50), (.28, 2.55), (.16, 2.58)): S.box(V_, F_, (0, 0, z), (2*r_, 2*r_, .06))
    for x in (-1, 1):
        for y in (-1, 1): S.box(V_, F_, (x*.41, y*.41, 1.15), (.09, .09, 2.1))
    for a in range(4):
        R = Matrix.Rotation(a*math.pi/2, 3, 'Z'); B = lambda c, s: S.box(V_, F_, tuple(R@Vector(c)), s, R); B((0, -.41, .27), (.76, .05, .30))
        for k in range(9): B((0, -.415, .42+.205*k), (.76, .035, .028))
        for x in (-.24, .24): B((x, -.415, 1.24), (.024, .035, 1.66))
    q = mesh("KioskFrame", V_, F_, red, smooth=False, bev=.006); q.parent = par; V_, F_ = [], []; S.box(V_, F_, (0, 0, 1.24), (.78, .78, 1.68)); q = mesh("KioskGlass", V_, F_, gl, smooth=False); q.parent = par; V_, F_ = [], []
    for a in range(4): R = Matrix.Rotation(a*math.pi/2, 3, 'Z'); S.box(V_, F_, tuple(R@Vector((0, -.462, 2.24))), (.66, .012, .13), R)
    q = mesh("KioskSign", V_, F_, cream, smooth=False); q.parent = par; return par
def church(loc, rot=0):
    """parish church, invented: square battlemented west tower, nave, lancet windows"""
    st = S.tex("cotswold_wall", "rustic_stone_wall_02", .38, (1.95, 1.62, 1.12), var=.45, bumpd=.05); tr = S.tex("dressed_stone", "sandstone_brick_wall_01", .05, (2.1, 1.85, 1.45), var=.25, bumpd=.005); rf = S.tex("stoneslate_c", "grey_roof_tiles_02", .5, (1.9, 1.62, 1.25), moss=.45, var=.2); dk = M.simple("churchglass", (.03, .035, .045), .1); par = S.link(bpy.data.objects.new("Church", None)); par.location = loc; par.rotation_euler[2] = rot
    def add(nm, V_, F_, m, b=0): q = mesh(nm, V_, F_, m, smooth=False, bev=b); q.parent = par
    V_, F_ = [], []; S.box(V_, F_, (0, 0, 7), (5.4, 5.4, 15)); S.box(V_, F_, (0, 9.4, 3), (7.0, 14, 7)); o = len(V_); V_ += [(-3.5, 16.4, 6.5), (3.5, 16.4, 6.5), (0, 16.4, 10.4)]; F_.append((o, o+1, o+2))
    for x in (-1, 1): [S.box(V_, F_, (x*2.75, y*2.75, 5), (.9, .9, 11)) for y in (-1, 1)]
    add("ChurchWall", V_, F_, st); V_, F_ = [], []
    for z in (5.2, 9.8, 14.4): S.box(V_, F_, (0, 0, z), (5.8, 5.8, .22))
    for a in range(4):
        R = Matrix.Rotation(a*math.pi/2, 3, 'Z')
        for k in range(5): S.box(V_, F_, tuple(R@Vector((-2.4+1.2*k, -2.5, 15.05))), (.68, .4, 1.1), R)
    for x in (-1, 1): [S.box(V_, F_, (x*2.5, y*2.5, 16), (.42, .42, 1.6)) for y in (-1, 1)]
    add("ChurchTrim", V_, F_, tr, .02); V_, F_ = [], []; o = 0
    for s in (-1, 1): k = len(V_); V_ += [(s*4.0, 2.4, 6.2), (s*4.0, 16.8, 6.2), (0, 16.8, 10.7), (0, 2.4, 10.7)]; F_.append((k, k+1, k+2, k+3))
    add("ChurchRoof", V_, F_, rf); V_, F_ = [], []
    def lancet(p, w, h, R):
        k = len(V_); pts = [(-w/2, 0), (w/2, 0), (w/2, h*.62), (w*.32, h*.82), (0, h), (-w*.32, h*.82), (-w/2, h*.62)]; V_.extend([tuple(R@Vector((x, 0, z))+Vector(p)) for x, z in pts]); F_.append(tuple(range(k, k+7)))
    for a in range(4):
        R = Matrix.Rotation(a*math.pi/2, 3, 'Z')
        for x in (-.55, .55): lancet(R@Vector((x, -2.72, 10.6)), .75, 2.8, R)
    lancet((0, -2.72, 5.9), 1.1, 3.0, Matrix.Identity(3)); lancet((0, -2.72, .0), 1.8, 3.6, Matrix.Identity(3))
    for s in (-1, 1): R = Matrix.Rotation(s*math.pi/2, 3, 'Z'); [lancet((s*3.52, 5.0+2.7*k, 2.2), .95, 3.0, R) for k in range(5)]
    add("ChurchGlass", V_, F_, dk); return par
def lamppost(loc):
    par = S.link(bpy.data.objects.new("Lamp", None)); par.location = loc; ir = M.simple("lampiron", (.025, .035, .03), .45, .4); gl = M.simple("lampglass", (.75, .70, .55), .1); V_, F_ = [], []; lathe(V_, F_, [(.13, 0), (.13, .30), (.08, .38), (.05, .55), (.04, 2.6), (.07, 2.65), (.04, 2.72), (.12, 2.80)], 16); lathe(V_, F_, [(.23, 3.24), (.16, 3.36), (.05, 3.44), (.03, 3.54), (.001, 3.56)], 4); tube(V_, F_, [(-.28, 0, 2.5), (.28, 0, 2.5)], .018)
    for i in range(4): a = i*math.pi/2; tube(V_, F_, [(.12*math.cos(a), .12*math.sin(a), 2.80), (.21*math.cos(a), .21*math.sin(a), 3.24)], .012)
    q = mesh("LampIron", V_, F_, ir); q.parent = par; V_, F_ = [], []; lathe(V_, F_, [(.11, 2.81), (.20, 3.24)], 4); q = mesh("LampGlass", V_, F_, gl, smooth=False); q.parent = par; return par
# ---------------------------------------------------------------- the balloon
def balloon():
    """origin at the basket floor; envelope in cream and sage gores with the mark on a cream band"""
    root = S.link(bpy.data.objects.new("Balloon", None)); G, SUB, K = 24, 36, 360; V_, F_, mi = [], [], []; prof = []
    for k in range(K+1): u = k/K; a = u*math.pi*.915; r = 8.4*math.sin(math.pi-a)**.92 if k else .02; z = 13.4+(8.6*math.cos(a) if a < math.pi/2 else 11.2*math.cos(a)); prof.append((max(r, .02), z))
    for r, z in prof:
        for i in range(G*SUB): t_ = i % SUB/SUB; a = 6.2832*i/(G*SUB); rr = r*(1+.022*math.sin(math.pi*t_)); V_.append((rr*math.cos(a), rr*math.sin(a), z+.0))
    n = G*SUB
    for k in range(K):
        for i in range(n): F_.append((k*n+i, (k+1)*n+i, (k+1)*n+(i+1) % n, k*n+(i+1) % n))
    # a daffodil seen from above, painted once for a sixth of the turn and repeated: apricot crown, white petals folding down over gold, a coral and plum skirt
    tw, th, ss = 2048, 4096, 2; q, v = np.meshgrid((np.arange(tw*ss, dtype=np.float32)+.5)/(tw*ss), (np.arange(th*ss, dtype=np.float32)+.5)/(th*ss)); c = np.abs(2*q-1)
    pt = .57*(1-c**2.4)+.035; pb = .52*(1-np.abs(2*((q+.5) % 1)-1)**2.4); w = v+.022*np.abs(2*((q*4) % 1)-1)
    ix = np.select([(v > .075) & (v < .088), v < .10, (v < pt) & (c <= .05) & (v <= pt-.10), v < pt, v < pt+.018, v < pb, w < .74, w < .80, w < .825], [3, 2, 5, 0, 3, 5, 1, 3, 0], 4).astype(np.uint8); del q, v, c, pt, pb, w
    pal = np.array([[int(h[j:j+2], 16) for j in (1, 3, 5)] for h in ("#fdf6e6", "#f7b526", "#ef7f1f", "#d9482f", "#5b2a4e", "#fbe08a")], np.uint8)
    from PIL import Image as PI; import tempfile, os
    fn = os.path.join(tempfile.mkdtemp(), "envelope.png"); PI.fromarray(pal[ix]).resize((tw, th), PI.BOX).transpose(PI.FLIP_TOP_BOTTOM).save(fn); img = bpy.data.images.load(fn); img.pack()
    m, nt, b = M.new("envelopecloth")
    if nt: L = nt.links; tx = M.N(nt, 'ShaderNodeTexImage'); tx.image = img; tx.extension = 'REPEAT'; tr = M.N(nt, 'ShaderNodeBsdfTranslucent'); mx = M.N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .55; b.inputs['Roughness'].default_value = .5; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); L.new(tx.outputs[0], b.inputs['Base Color']); L.new(tx.outputs[0], tr.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    e = mesh("Envelope", V_, F_, m); e.parent = root; uv = e.data.uv_layers.new(name="UVMap"); ii, kk = np.meshgrid(np.arange(n), np.arange(K)); ii, kk = ii.ravel(), kk.ravel()
    uv.data.foreach_set("uv", np.stack([np.stack([ii, ii, ii+1, ii+1], 1)*6/n, np.minimum(np.stack([kk, kk+1, kk+1, kk], 1)/K, .9998)], -1).astype(np.float32).ravel())
    wk, nt, b = M.new("wicker")
    if nt: tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0]); w = M.N(nt, 'ShaderNodeTexBrick'); w.inputs['Scale'].default_value = 26; w.inputs['Brick Width'].default_value = .62; w.inputs['Row Height'].default_value = .26; w.inputs['Mortar Size'].default_value = .045; w.inputs['Mortar Smooth'].default_value = 1; w.inputs['Color1'].default_value = (*M.srgb("#c49a5e")[:3], 1); w.inputs['Color2'].default_value = (*M.srgb("#b0844a")[:3], 1); w.inputs['Mortar'].default_value = (.17, .09, .035, 1); g = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], g.inputs[0]); ad = M.N(nt, 'ShaderNodeMath', operation='ADD'); nt.links.new(g.outputs[0], ad.inputs[0]); nt.links.new(g.outputs[1], ad.inputs[1]); cb = M.N(nt, 'ShaderNodeCombineXYZ'); nt.links.new(ad.outputs[0], cb.inputs[0]); nt.links.new(g.outputs[2], cb.inputs[1]); nt.links.new(cb.outputs[0], w.inputs[0]); nt.links.new(w.outputs[0], b.inputs['Base Color']); nt.links.new(M.bump(nt, w.outputs[0], .8, .015), b.inputs['Normal']); b.inputs['Roughness'].default_value = .7
    V_, F_ = [], []; X, Y = .74, .56
    for s in (-1, 1): S.box(V_, F_, (0, s*Y, .58), (2*X, .045, 1.10)); S.box(V_, F_, (s*X, 0, .58), (.045, 2*Y, 1.10))
    S.box(V_, F_, (0, 0, .06), (2*X, 2*Y, .06)); q = mesh("Basket", V_, F_, wk, smooth=False, bev=.015); q.parent = root; V_, F_ = [], []; pts = [(sx*(X-.05*(j % 2 == 0))*1.0, sy*Y, 1.145) for j, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)))]
    for a_, b_ in zip(pts[:-1], pts[1:]): tube(V_, F_, [a_, b_], .042, 12)
    q = mesh("Rim", V_, F_, M.leather("suede", "#5a3a22")); q.parent = root; V_, F_ = [], []
    for sx in (-1, 1):
        for sy in (-1, 1): tube(V_, F_, [(sx*X*.97, sy*Y*.97, 1.1), (sx*.34, sy*.28, 2.42)], .016); tube(V_, F_, [(sx*.34, sy*.28, 2.42), (sx*1.75, sy*1.75, 4.1)], .006)
    tube(V_, F_, [(-.34, -.28, 2.42), (.34, -.28, 2.42), (.34, .28, 2.42), (-.34, .28, 2.42), (-.34, -.28, 2.42)], .018); S.box(V_, F_, (0, 0, 2.42), (.62, .05, .04)); tube(V_, F_, [(.10, .02, 2.42), (.10, .02, 1.96)], .009); S.box(V_, F_, (.10, .02, 1.95), (.10, .022, .022))
    for x in (-.13, .13): lathe(V_, F_, [(.05, 2.36), (.11, 2.42), (.12, 2.62), (.10, 2.62), (.09, 2.42)], 20, (x, 0, 0))
    q = mesh("Burner", V_, F_, M.simple("steel", (.32, .31, .30), .35, .9)); q.parent = root; V_, F_ = [], []
    for x in (-.13, .13): lathe(V_, F_, [(.045, 0), (.085, .25), (.07, .7), (.03, 1.25), (.001, 1.6)], 16, (x, 0, 0))
    m, nt, b = M.new("flame"); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); em = M.N(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (1, .42, .10, 1); em.inputs[1].default_value = 3.2; tr = M.N(nt, 'ShaderNodeBsdfTransparent'); lw = M.N(nt, 'ShaderNodeLayerWeight'); mx = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); m["hz"] = 1
    fl = mesh("Flame", V_, F_, m); fl.parent = root; fl.location = (0, 0, 2.6); l = bpy.data.lights.new("BurnerLight", 'POINT'); l.color = (1, .55, .22); l.shadow_soft_size = .2; lo = S.link(bpy.data.objects.new("BurnerLight", l)); lo.parent = root; lo.location = (0, 0, 3.3)
    p = board("BasketPlate", .52, .27, .018, .42, ("#d8ccb0", "#efe6d0")); p.parent = root; p.rotation_euler[2] = math.pi/2; p.location = (X+.034, .0, .72); p2 = board("BasketPlate2", .52, .27, .018, .42, ("#d8ccb0", "#efe6d0")); p2.parent = root; p2.location = (0, -Y-.034, .72); return dict(root=root, flame=fl, light=lo)
