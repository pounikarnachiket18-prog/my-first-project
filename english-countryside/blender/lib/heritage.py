"""Old England in working order: waterfall, packhorse bridge, viaduct, steam train, windmill. All invented, no real place."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, noise as mn
from lib import materials as M, sets as S, props as PR
def stone(name="heritage_stone", sc=.38, tint=(1.75, 1.48, 1.08), moss=.5): return S.tex(name, "rustic_stone_wall_02", sc, tint, var=.4, bumpd=.05, moss=moss)
def slab(name, outline, y0, y1, mat, bev=0):
    """side outline (x,z), counter-clockwise, extruded from y0 to y1"""
    k = len(outline); V_ = [(x, y0, z) for x, z in outline]+[(x, y1, z) for x, z in outline]; F_ = [tuple(range(k)), tuple(range(2*k-1, k-1, -1))]+[(i, i+k, (i+1) % k+k, (i+1) % k) for i in range(k)]
    return PR.mesh(name, V_, F_, mat, smooth=False, bev=bev)
def bridge(y, half=9.0, r=4.4, z0=2.5, rise=1.15, w=2.2):
    deck = lambda x: z0+rise*max(0, 1-(x/half)**2); st = stone(); xs = np.linspace(-half, half, 25); arch = [(r*math.cos(a), .0+3.05*math.sin(a)) for a in np.linspace(math.pi, 0, 25)]
    def side(top): return [(-half, 0), (-r, 0)]+arch[1:-1]+[(r, 0), (half, 0)]+[(x, deck(x)+top) for x in xs[::-1]]
    slab("BridgeBody", side(0), y-w, y+w, st); slab("BridgeS", side(.40), y-w-.36, y-w, st); slab("BridgeN", side(.40), y+w, y+w+.36, st)
    tr = S.tex("dressed_stone", "sandstone_brick_wall_01", .05, (2.1, 1.85, 1.45), var=.25, bumpd=.005); V_, F_ = [], []       # ring of arch stones and coping
    for i in range(23): a = math.pi*(i+.5)/23; S.box(V_, F_, ((r+.22)*math.cos(a), y-w-.40, (3.05+.22)*math.sin(a)), (.46, .14, .50), Matrix.Rotation(-(a-math.pi/2) if False else math.pi/2-a, 3, 'Y'))
    for s in (-1, 1):
        for i in range(40): x = -half+(i+.5)*2*half/40; S.box(V_, F_, (x, y+s*(w+.18), deck(x)+.48), (2*half/40*.96, .48, .16), Matrix.Rotation(math.atan(2*rise*x/half**2), 3, 'Y'))
    PR.mesh("BridgeTrim", V_, F_, tr, smooth=False, bev=.015); return deck
def viaduct(x0, n, y, top, bay=11., w=2.4):
    st = stone("viaduct_stone", .22, (1.6, 1.38, 1.05), .3); r = 4.1; sp = top-1.8-r
    for i in range(n):
        a = [(x0+bay*(i+.5)+r*math.cos(q), sp+r*math.sin(q)) for q in np.linspace(math.pi, 0, 17)]; L, R = x0+bay*i, x0+bay*(i+1); slab(f"Via{i}", [(L, -3), (a[0][0], -3)]+a+[(a[-1][0], -3), (R, -3), (R, top), (L, top)], y-w, y+w, st)
    slab("ViaTop", [(x0, top), (x0+bay*n, top), (x0+bay*n, top+.9), (x0, top+.9)], y-w-.3, y-w+.1, st); slab("ViaBand", [(x0, top-.5), (x0+bay*n, top-.5), (x0+bay*n, top-.05), (x0, top-.05)], y-w-.35, y+w+.35, st)
def train(col="#2f5d3a"):
    """small green tank engine and three cream-and-maroon coaches, nose toward -X"""
    root = S.link(bpy.data.objects.new("Train", None)); gr = M.simple("locogreen", M.srgb(col), .28); bk = M.simple("locoblack", (.02, .02, .022), .4); br = M.simple("locobrass", (.80, .55, .20), .2, 1.); mr = M.simple("coachmaroon", M.srgb("#6a1f1c"), .35); cr = M.simple("coachcream", M.srgb("#efe2c0"), .4); gl = M.simple("coachglass", (.04, .05, .06), .08); g, k, b, m, c, w = ([[], []] for _ in range(6))
    def cyl(L, x0, x1, z, r):
        o = len(L[0]); q = 20; L[0].extend([(x, r*math.cos(a), z+r*math.sin(a)) for x in (x0, x1) for a in np.linspace(0, 6.283, q, endpoint=False)]); L[1].extend([(o+i, o+(i+1) % q, o+q+(i+1) % q, o+q+i) for i in range(q)]+[tuple(range(o+q-1, o-1, -1)), tuple(range(o+q, o+2*q))])
    cyl(g, -4.2, .6, 2.15, .78); cyl(k, -4.9, -4.2, 2.15, .82); S.box(*g, (-.9, 0, 1.75), (4.0, 2.5, 1.3)); S.box(*g, (1.7, 0, 2.3), (2.2, 2.5, 2.5)); S.box(*k, (1.7, 0, 3.62), (2.6, 2.8, .14)); S.box(*k, (-1, 0, 1.02), (8.2, 2.4, .22)); S.box(*g, (3.2, 0, 1.8), (1.2, 2.5, 1.5))
    PR.lathe(*k, [(.24, 2.8), (.22, 3.6), (.32, 3.75), (.30, 3.95), (.20, 3.95)], 18, (-4.4, 0, 0)); PR.lathe(*b, [(.30, 2.8), (.32, 3.15), (.2, 3.4), (.001, 3.45)], 18, (-2.2, 0, 0))
    for x in (-3.6, -2.0, -.4, 2.6): [PR.tube(*k, [(x, y-.08, .62), (x, y+.08, .62)], .62, 20) for y in (-1.05, 1.05)]
    for i in range(3):
        x = 9.4+i*10.6; S.box(*m, (x, 0, 1.6), (9.8, 2.6, 1.1)); S.box(*c, (x, 0, 2.6), (9.8, 2.6, .95)); S.box(*k, (x, 0, 3.2), (9.9, 2.7, .30)); S.box(*k, (x, 0, .85), (9.4, 2.2, .3)); [S.box(*w, (x-4.1+1.18*j, 0, 2.62), (.78, 2.64, .62)) for j in range(8)]
        for q in (-3.4, -2.1, 2.1, 3.4): [PR.tube(*k, [(x+q, y-.07, .48), (x+q, y+.07, .48)], .46, 16) for y in (-1, 1)]
    for nm, L, mt in (("LocoG", g, gr), ("LocoK", k, bk), ("LocoB", b, br), ("CoachM", m, mr), ("CoachC", c, cr), ("CoachW", w, gl)): o = PR.mesh(nm, *L, mt, smooth=False, bev=.03); o.parent = root
    return root
def puffmat(name, col=(1, 1, 1), k=.85, soft=1.6):
    """soft-edged white: alpha falls off toward the rim, broken up by noise"""
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, b = M.new(name); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); lw = M.N(nt, 'ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; inv = M.N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1; nt.links.new(lw.outputs['Facing'], inv.inputs[1]); p = M.N(nt, 'ShaderNodeMath', operation='POWER'); nt.links.new(inv.outputs[0], p.inputs[0]); p.inputs[1].default_value = soft; tc = M.N(nt, 'ShaderNodeTexCoord'); n = M.noise(nt, 1.6, 4, tc.outputs['Object']); q = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(p.outputs[0], q.inputs[0]); nt.links.new(M.ramp(nt, n.outputs[0], [(.3, (.35,)*3), (.7, (1,)*3)]), q.inputs[1]); q2 = M.N(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(q.outputs[0], q2.inputs[0]); q2.inputs[1].default_value = k
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1; tr = M.N(nt, 'ShaderNodeBsdfTransparent'); em = M.N(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = .45; ad = M.N(nt, 'ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); mx = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(q2.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); m["hz"] = 1; return m
def puffs(name, n, F, path, mat):
    """n soft balls; path(i, t) -> (location, radius)"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); s = bpy.context.object; me = s.data; me.name = name; bpy.data.objects.remove(s)
    for v in me.vertices: v.co *= 1+.22*mn.noise(v.co*1.7)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(mat)
    for i in range(n):
        o = S.obj(f"{name}{i}", me); o.visible_shadow = False
        for f in range(1, F+1, 2): p, r = path(i, (f-1)/24); o.location = p; o.scale = (r, r, r*.9); o.rotation_euler = (i, i*2.1+f*.004, i*.7); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
def windmill(loc, rot, F, sc=1.):
    root = S.link(bpy.data.objects.new("Windmill", None)); root.location = loc; root.rotation_euler[2] = rot; root.scale = (sc,)*3; V_, F_ = [], []; PR.lathe(V_, F_, [(2.7, -1), (2.5, 1), (1.75, 8.2), (.01, 8.2)], 28); a = PR.mesh("MillTower", V_, F_, stone("mill_stone", .3, (2.0, 1.75, 1.35), .25)); a.parent = root
    V_, F_ = [], []; PR.lathe(V_, F_, [(1.95, 8.1), (1.85, 8.7), (1.3, 9.6), (.5, 10.2), (.01, 10.35)], 24); a = PR.mesh("MillCap", V_, F_, PR.wood("millcap", "#d9d2c0", "#f3eee0", (2, 14, 14))); a.parent = root; V_, F_ = [], []
    for x, z in ((0, 2.2), (0, 5.0)): S.box(V_, F_, (x, -2.2+.075*z*1.2, z), (.6, .3, .9))
    a = PR.mesh("MillWin", V_, F_, M.simple("millwin", (.05, .06, .07), .2), smooth=False); a.parent = root; V_, F_ = [], []
    for k in range(4):
        R = Matrix.Rotation(k*math.pi/2, 3, 'Y'); B = lambda c, s: S.box(V_, F_, tuple(R@Vector(c)), s, R); B((0, 0, 3.1), (.16, .16, 6.2)); [B((.42, .02, 1.3+.42*j), (.86, .04, .05)) for j in range(12)]; [B((x, .02, 3.65), (.05, .04, 4.7)) for x in (.03, .44, .85)]
    a = PR.mesh("Sails", V_, F_, PR.wood("sailwood", "#e6dfce", "#fbf7ec", (3, 20, 20)), smooth=False); a.parent = root; a.location = (0, -2.35, 9.0)
    for f in (1, F): a.rotation_euler = (.0, -.55*(f-1)/24+.4, 0); a.keyframe_insert("rotation_euler", frame=f)
    for l in a.animation_data.action.layers: [setattr(k, "interpolation", 'LINEAR') for st in l.strips for cb in st.channelbags for fc in cb.fcurves for k in fc.keyframe_points]
    V_, F_ = [], []; PR.tube(V_, F_, [(0, -1.2, 9.0), (0, -2.5, 9.0)], .17, 12); a = PR.mesh("Shaft", V_, F_, M.simple("millshaft", (.08, .07, .06), .6)); a.parent = root
def watermat(name, streak, F, speed, k=.95, col=(.93, .97, 1.)):
    """falling sheet: long bright streaks sliding down, gaps you can see through"""
    m, nt, b = M.new(name); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); nt.links.new(tc.outputs['UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = streak
    for f in (1, F): mp.inputs['Location'].default_value[1] = speed*(f-1)/24; mp.inputs['Location'].keyframe_insert("default_value", frame=f)
    for l in nt.animation_data.action.layers: [setattr(q, "interpolation", 'LINEAR') for st in l.strips for cb in st.channelbags for fc in cb.fcurves for q in fc.keyframe_points]
    n = M.noise(nt, 1., 5, mp.outputs[0]); a = M.ramp(nt, n.outputs[0], [(.44, (.03,)*3), (.60, (k,)*3)]); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .35; em = M.N(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = .30; ad = M.N(nt, 'ShaderNodeAddShader'); nt.links.new(b.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); tr = M.N(nt, 'ShaderNodeBsdfTransparent'); mx = M.N(nt, 'ShaderNodeMixShader'); nt.links.new(a, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
def grid(name, P, mat, uv=None, smooth=True):
    a, b = P.shape[:2]; i = np.arange(a*b).reshape(a, b); F_ = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], 2).reshape(-1, 4); me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], F_.tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", np.full(len(F_), smooth))
    if uv is not None: l = me.uv_layers.new(name="UV"); l.data.foreach_set("uv", uv.reshape(-1, 2)[F_.ravel()].ravel())
    return S.obj(name, me)
def waterfall(x, y, top, foot, w, F):
    """two veils and a broken edge, leaping from the lip then falling straight"""
    for k, (dw, dy, st, sp, kk) in enumerate(((1., 0, (9, 1.1, 1), 1.5, .92), (.80, -.28, (15, 1.5, 1), 1.9, .85), (1.22, .16, (7, .9, 1), 1.25, .7), (.55, -.5, (11, 2.2, 1), 2.4, .7))):
        u = np.linspace(-1, 1, 41); v = np.linspace(0, 1, 60); U, Vv = np.meshgrid(u, v); wx = w/2*dw*(1+.28*Vv)*U; r = np.array([[mn.noise(Vector((a*2.1, b*3, k*7.3))) for a in u] for b in v]); Y = y+dy-1.5*np.sqrt(Vv)+.22*r-.25*(1-U**2); P = np.stack([x+wx+.12*r, Y, top+(foot-top)*Vv], 2); grid(f"Fall{k}", P, watermat(f"fallwater{k}", st, F, sp, kk), np.stack([U*.5+.5, 1-Vv], 2))
def cliff(x0, x1, y, top, at=None, seed=0, slope=False):
    """bedded limestone: ledges in, ledges out; a notch where the water comes over"""
    xs = np.arange(x0, x1, .22); zs = np.arange(-.5, top+.01, .16); P = np.zeros((len(zs), len(xs), 3))
    for i, z in enumerate(zs):
        pass
        for j, x in enumerate(xs): zz = z+.9*mn.noise(Vector((x*.07, 2., seed))); bed = .55*mn.noise(Vector((x*.05, seed, zz*1.05)))+.30*(1 if mn.noise(Vector((x*.12, seed+9, zz*1.7))) > 0 else 0); n = 2.4*mn.noise(Vector((x*.13, seed, z*.05)))+.85*mn.noise(Vector((x*.55, z*.30, 4+seed)))+.35*mn.noise(Vector((x*1.7, z*1.5, 8))); q = min(1, max(0, (x+3.4)/10.4)) if slope else 0; q = q*q*(3-2*q); P[i, j] = (x, y+n+bed+.10*(z), z*(1-q)+(2.3+.9*mn.noise(Vector((x*.6, 1., 5.))))*q*z/top+.5*q*(1-q)*mn.noise(Vector((x*.9, z*.5, 2.)))*4)
        if at is not None: P[i, :, 1] += 1.1*np.exp(-((xs-at)/2.4)**2)
    return grid("Cliff", P, S.tex("limestone", "rustic_stone_wall_02", .11, (1.7, 1.5, 1.2), var=.4, bumpd=.10, moss=.7), smooth=False)
