"""Five places used only in the last verse: stepwell, mirror palace, mustard field, snow valley, desert (sunset and night)."""
import math, random, bpy, bmesh, numpy as np
from mathutils import Vector, noise as mn
from . import materials as M, world as W
from .materials import srgb
from .world import *
GOLD = lambda: M.simple("goldleaf", srgb("#d9a441"), .28, .95)
def grid(name, x0, x1, y0, y1, n, f, mat):
    """smooth height field z = f(X, Y)"""
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n)); Z = f(X, Y); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; me = bpy.data.meshes.new(name); i = np.arange(n*n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F))*4).astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.materials.append(mat); return link(bpy.data.objects.new(name, me))
def rough_(X, Y, s, seed=0, octs=5, ridged=False):
    """a few octaves of noise on arrays"""
    out = np.zeros(X.shape); a = 1.
    for k in range(octs):
        q = np.array([mn.noise(Vector((x*s*2**k+seed*17.3, y*s*2**k+k*9.1, seed*3.7))) for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape); out += a*((1-np.abs(q)*2) if ridged else q); a *= .5
    return out
def disc_sun(az, el, deg, col="#ff9a3a", k=7., dist=420):
    """the visible sun: a clean glowing disc with a halo, low behind the scene"""
    a, b = math.radians(az), math.radians(el); d = Vector((math.sin(a)*math.cos(b), math.cos(a)*math.cos(b), math.sin(b))); r = dist*math.tan(math.radians(deg/2)); o = mesh("sund", [(math.cos(q)*r, math.sin(q)*r, 0) for q in np.linspace(0, math.tau, 65)[:-1]], [tuple(range(64))], W.emis("sund", col, k)); o.location = d*dist; o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); o.visible_shadow = o.visible_diffuse = False; return o
def pt_grad(top, mid, low, glow=None, k=1.):
    """painted dusk sky: three stops by height"""
    w = bpy.data.worlds.get("sky") or bpy.data.worlds.new("sky"); bpy.context.scene.world = w; nt = w.node_tree; nt.nodes.clear(); L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); s = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], s.inputs[0]); n = M.noise(nt, 2.2, 5, None); mp = M.N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 7); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); c = M.ramp(nt, s.outputs[2], [(0, srgb(low)), (.16, srgb(mid)), (.62, srgb(top))]); c = M.mix(nt, c, srgb(glow or low), M.ramp(nt, n.outputs[0], [(.50, (0,)*3), (.78, (.55,)*3)])); b = M.N(nt, 'ShaderNodeBackground'); b.inputs[1].default_value = k; L.new(c, b.inputs[0]); o = M.N(nt, 'ShaderNodeOutputWorld'); L.new(b.outputs[0], o.inputs[0])
# ------------------------------------------------------------------ stepwell
def baoli():
    """royal stepwell: three walls of zigzag stairs falling to green water, pavilion side behind the lens"""
    sd = tex("st_baoli", "clay_plaster", .30, "#e9c8a4", 1., .85, .6, val_=1.75, sat=.35); iv = stone("ivory"); g = GOLD(); E = {"water": water("bw", "#12382f", .22, .8, .02)}; mesh("bwater", [(-7, -9, 0), (7, -9, 0), (7, 7, 0), (-7, 7, 0)], [(0, 1, 2, 3)], E["water"]); H, D, N, ST = 1.30, 1.05, 9, 6; h = H/ST
    bm = bmesh.new()      # one flight: solid steps climbing towards +x, 1.5 m run, out from the wall at y=0 towards -y
    def bx(x0, x1, y0, y1, z0, z1): v = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]; [bm.faces.new([v[i] for i in f]) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    for s in (-1, 1):
        for i in range(ST): r = 1.44; x = s*(r-i*r/ST); bx(*sorted((x, s*.0)), -.46, 0, i*h, (i+1)*h)
    me = bpy.data.meshes.new("flight"); bm.to_mesh(me); bm.free(); me.materials.append(sd); fl = link(bpy.data.objects.new("flight", me)); pc = protos("flights", [fl]); ni = panel("bnich", .9, .98, [[(x, max(.02, z)) for x, z in arch_pts(.42, .74, .42)]], iv, .10, .01); nc = protos("bnichp", [ni]); dk = M.simple("bdark", srgb("#2a1a12"), .9)
    P, Ro, Q, Rn, L = [], [], [], [], []; r = np.random.default_rng(4)
    for k in range(N):
        d = 5.2+k*D; z = .16+k*H
        for side in range(3):
            a = (0, math.pi/2, -math.pi/2)[side]; ca, sa = math.cos(a), math.sin(a); tr = lambda x, y: (x*ca+y*sa, -x*sa+y*ca)      # wall normal: +y turned by a
            ln = d+D; c = tr(0, d+D/2); box("ledge", (*c, z-H/2-.02-.006*(side > 0)), (2*ln if side == 0 else 2*d, D, H+.04), sd, .02, -a)
            m = int((ln-.3)//3.1)
            for j in range(-m, m+1):
                x = j*3.1; 
                if abs(x)+1.5 > d+.2: continue
                q = tr(x, d+D); P.append((*q, z)); Ro.append((0, 0, -a)); u = tr(x+1.55, d+D-.06)
                if abs(x+1.55) < d-.4: Q.append((*u, z)); Rn.append((0, 0, -a)); 
                if k < 4 and abs(x+1.55) < d-.4: v = tr(x+1.55, d+D-.30); L.append((*v, z+.005))
    scatter("flightS", P, pc, np.full(len(P), 1.), Ro); scatter("nichS", Q, nc, np.full(len(Q), 1.), Rn); c, f = diya(); scatter("bdb", L, protos("bdbp", [c]), np.full(len(L), 2.), tilt=0); scatter("bdf", L, protos("bdfp", [f]), np.full(len(L), 2.6), tilt=0)
    zt = .16+N*H; dt = 5.2+N*D; [box("rim", p, s, sd, .03) for p, s in (((0, dt+6, zt-.6), (60, 12, 1.2)), ((dt+6, 0, zt-.6), (12, 60, 1.2)), ((-dt-6, 0, zt-.6), (12, 60, 1.2)))]
    for sx in (-1, 0, 1): chhatri(iv, g, (sx*8.5, dt+2.4, zt), 1.5, 2.8)
    group(arcade(9, iv, stone("pink"), 2.4, 4.2, carved=.8), (0, dt+5.5, zt), 0); [group(arcade(9, iv, stone("pink"), 2.4, 4.2), (sx*(dt+5.5), 0, zt), -sx*math.pi/2) for sx in (-1, 1)]
    box("plat", (0, -6.6, .0), (4.4, 3.2, .36), iv, .03); box("stem", (0, -11, .0), (3.0, 7, .30), sd, .02); [shrine(n, 1.1, (sx*1.85, -7.7, .18), 180 if False else 0, iv, .5, .4, True, 14) for sx, n in ((-1, "ganesha"), (1, "uma"))]
    C = flower_protos(); q = np.c_[r.uniform(-6, 6, 26), r.uniform(-4, 4.6, 26), np.full(26, .02)]; scatter("blot", q, C["lotus"], (.8, 1.3), tilt=.05); n = 500; scatter("bpet", np.c_[r.uniform(-6, 6, n), r.uniform(-8, 5, n), np.full(n, .012)], C["petal"], (1., 1.6), tilt=.08)
    sky("kloppenheim_06_puresky", .8, 110, "#ffe4c4"); sun((50, 0, -66), 6.2, "#ffcf96", .7); return E
# ------------------------------------------------------------------ mirror palace
def mirror(name, scale, tilt, tint="#fff1dc", gold="#c9923f"):
    """aina-kari: thousands of little mirrors, each set at its own angle in a gold bed"""
    m, nt, b = M.new(name)
    if not nt: return m
    L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); v = M.scaled(nt, tc.outputs['Object'], scale); vo = M.N(nt, 'ShaderNodeTexVoronoi'); L.new(v, vo.inputs['Vector']); vo.inputs['Randomness'].default_value = .55; e = M.N(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); L.new(v, e.inputs['Vector']); e.inputs['Randomness'].default_value = .55; line = M.ramp(nt, e.outputs['Distance'], [(.035, (1,)*3), (.055, (0,)*3)])
    g = M.N(nt, 'ShaderNodeNewGeometry'); s = M.N(nt, 'ShaderNodeVectorMath', operation='SUBTRACT'); L.new(vo.outputs['Color'], s.inputs[0]); s.inputs[1].default_value = (.5, .5, .5); s2 = M.scaled(nt, s.outputs[0], tilt); a = M.N(nt, 'ShaderNodeVectorMath', operation='ADD'); L.new(g.outputs['Normal'], a.inputs[0]); L.new(s2, a.inputs[1]); no = M.N(nt, 'ShaderNodeVectorMath', operation='NORMALIZE'); L.new(a.outputs[0], no.inputs[0]); L.new(no.outputs[0], b.inputs['Normal'])
    L.new(M.mix(nt, srgb(tint), srgb(gold), line), b.inputs['Base Color']); M.val(b, Metallic=1.); L.new(M.ramp(nt, e.outputs['Distance'], [(.035, (.45,)*3), (.055, (.07,)*3)]), b.inputs['Roughness']); return m
def sheesh():
    """mirror palace at night: only flames, and every flame repeated in the walls and ceiling"""
    iv = tex("shiv", "marble_01", .35, "#f3e2cf", .7, .3, .15, sat=.35, val_=1.2); g = GOLD(); mw, mc = mirror("mirrW", 7.5, .42), mirror("mirrC", 5.0, .55, "#ffe6c0"); E = {}; R = 6.2; h = 4.6
    fl = mesh("sfloor", [(-R, -R, 0), (R, -R, 0), (R, R, 0), (-R, R, 0)], [(0, 1, 2, 3)], tex("sfl", "marble_01", .22, "#8a5a52", .9, .06, .03, sat=.5, val_=.8, tiles=.8))
    for i in range(4):
        a = math.pi/2*i; O = [box("mw", (0, .35, h/2), (2*R, .1, h), mw, 0)]+arcade(5, iv, iv, 2.4, h, 1.75, 3.1, 1.8, .34, "sar", False); O += [box("fr1", (0, -.22, h-.55), (2*R, .10, .10), g, .02), box("fr2", (0, -.22, h-.15), (2*R, .14, .16), g, .02)]; group(O, (R*math.sin(a), R*math.cos(a), 0), -a)
    prof = [(R*1.45*math.cos(q), h-.05+2.6*math.sin(q)) for q in np.linspace(0, math.pi/2, 18)]; prof[-1] = (0, prof[-1][1]); lathe("sdome", prof, mc, 8, smooth=False); [lathe("srib", [(r_, z-.03), (r_+.05, z-.06), (r_+.05, z)], g, 64) for r_, z in ((2.2, h+2.42), (4.6, h+1.80))]
    r = np.random.default_rng(2); F = []
    for i in range(4):
        a = math.pi/2*i; ca, sa = math.cos(a), math.sin(a)
        for x in np.arange(-5.4, 5.5, .36): F.append((x*ca+(R-.62)*sa, -x*sa+(R-.62)*ca, 0))
        for j in range(5):
            for z, k in ((0, 3), ): [F.append(((x+(j-2)*2.4)*ca+(R+.12)*sa, -(x+(j-2)*2.4)*sa+(R+.12)*ca, .0)) for x in (-.5, -.17, .17, .5)]
    for k, rr in ((38, 1.95), (48, 2.55)): F += [(math.cos(q)*rr, math.sin(q)*rr, 0) for q in np.linspace(0, math.tau, k+1)[:-1]]
    F = np.array(F); c, f = diya(); scatter("sdb", F, protos("sdbp", [c]), np.full(len(F), 1.5), tilt=0); scatter("sdf", F, protos("sdfp", [f]), np.full(len(F), 2.2), tilt=0); gl = lathe("globe", [(0, -.09), (.06, -.07), (.09, 0), (.06, .07), (0, .09)], W.emis("globe", "#ffc988", 9.), 16); G = [(math.cos(q)*rr, math.sin(q)*rr, z+.18*math.sin(3*q)) for rr, z, n in ((3.6, 3.5, 14), (2.2, 4.3, 9), (.9, 5.0, 5)) for q in np.linspace(0, math.tau, n+1)[:-1]]; scatter("globes", G, protos("globep", [gl]), np.full(len(G), 1.), tilt=0)
    [cyl_(q, 7.2) for q in G]
    [point((sx*3.4, sy*3.4, 3.2), 70, "#ffcf9c", .3) for sx in (-1, 1) for sy in (-1, 1)]; point((0, 0, 4.2), 80, "#ffd9ae", .5); n = 900; q = r.uniform(0, 6.28, n); d = np.sqrt(r.uniform(2.10**2, 2.42**2, n)); scatter("spet", np.c_[np.cos(q)*d, np.sin(q)*d, np.full(n, .02)], flower_protos()["petal"], (1.2, 1.9), tilt=.4)
    pt_grad("#05060f", "#0a0d1e", "#141428", k=.3); return E
def cyl_(p, top):
    r_ = .004; mesh("cord", [(p[0]+r_*math.cos(a), p[1]+r_*math.sin(a), z) for z in (p[2]+.08, top) for a in (0, 2.1, 4.2)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], GOLD())
# ------------------------------------------------------------------ mustard field
def mustard():
    """sarson in flower to the horizon, one footpath through it"""
    E = {}; lf, yl = leafy("mstem", "#4d7a2c", "#88a83e", .35), leafy("mflow", "#f2b705", "#ffe03a", .45); r = np.random.default_rng(11); O = []
    for v in range(4):
        V, F, mi = [], [], []
        def quad(a, b, c, d, m): i = len(V); V.extend([a, b, c, d]); F.append((i, i+1, i+2, i+3)); mi.append(m)
        for s in range(4):
            a = r.uniform(0, 6.28); b = Vector((math.cos(a)*.03, math.sin(a)*.03, 0)); h = r.uniform(.72, 1.0); t = b+Vector((math.cos(a)*r.uniform(.05, .16), math.sin(a)*r.uniform(.05, .16), h)); w = Vector((-math.sin(a), math.cos(a), 0))*.005; quad(b-w, b+w, t+w, t-w, 0)
            for z in (.15, .32, .5, .66): q = b.lerp(t, z); aa = r.uniform(0, 6.28); d = Vector((math.cos(aa), math.sin(aa), .25)); s_ = Vector((-d.y, d.x, 0))*.028*(1.2-z); l = .15*(1.25-z); quad(q, q+d*l*.5+s_, q+d*l+Vector((0, 0, -.03)), q+d*l*.5-s_, 0)
            for i in range(17):
                z = r.uniform(.78, 1.05); q = b.lerp(t, z)+Vector((*r.normal(size=2)*.032, 0)); n = Vector(r.normal(size=3))+Vector((0, 0, 1.3)); n.normalize(); u = n.orthogonal().normalized(); w2 = n.cross(u); k = r.uniform(.011, .017); quad(q-u*k-w2*k*.4, q-w2*k*.4+u*k, q+w2*k*.4+u*k, q+w2*k*.4-u*k, 1); quad(q-w2*k-u*k*.4, q-w2*k+u*k*.4, q+w2*k+u*k*.4, q+w2*k-u*k*.4, 1)
        o = mesh("mplant", V, F, lf); o.data.materials.append(yl); o.data.polygons.foreach_set("material_index", mi); O.append(o)
    pc = protos("mplants", O); n = 30000; x = r.uniform(-15, 15, n); y = r.uniform(-34, 26, n); k = np.abs(x+.25*np.sin(y*.3)) > .66; k &= ~((np.hypot(x, y+12) < 2.6)); scatter("mfield", np.c_[x, y, np.zeros(n)][k], pc, (.85, 1.2), tilt=.07)
    n = 16000; a = r.uniform(0, 6.28, n); d = 15+45*r.random(n)**.8; X, Y = np.cos(a)*d, np.sin(a)*d*1.5; k = np.abs(X) > 14.5; k |= np.abs(Y+4) > 30; scatter("mfar", np.c_[X, Y, np.zeros(n)][k], pc, (1.5, 2.3), tilt=.1); mesh("mground", [(-90, -110, 0), (90, -110, 0), (90, 110, 0), (-90, 110, 0)], [(0, 1, 2, 3)], tex("msoil", "leafy_grass", .3, "#a08a4a", .9, .95, .6, val_=.9)); m, nt, b = M.new("mfarm")
    L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); q = M.noise(nt, 2.6, 5, g.outputs['Position']); L.new(M.ramp(nt, q.outputs[0], [(.38, srgb("#7e8f2c")), (.52, srgb("#e8bd18"))]), b.inputs['Base Color']); M.val(b, Roughness=.95); ring = np.linspace(0, math.tau, 65)[:-1]; mesh("mfarg", [(math.cos(q)*R_, math.sin(q)*R_, 1.05) for R_ in (52, 100) for q in ring], [(i, (i+1) % 64, 64+(i+1) % 64, 64+i) for i in range(64)], m)
    from .sets import horizon; horizon(74); hut = stone("plaster"); th = tex("thatch", "leafy_grass", .8, "#a8844a", 1., .95, .8, val_=1.)
    for x, y, a in ((-24, 34, 20), (-19, 38, -10), (26, 40, 15)): O = [box("hut", (0, 0, 1.3), (4.2, 3.4, 2.6), hut, .05), lathe("roof", [(3.3, 2.4), (3.2, 2.55), (0, 4.3)], th, 24)]; group(O, (x, y, 0), math.radians(a))
    pt_grad("#4f8fd8", "#bcd6ea", "#ffe2a6", "#fff6e2", 1.0); disc_sun(-9, 9, 5., "#ffdf8a", 14.); sun((80, 0, 172), 5.0, "#ffc27a", 1.0); return E
# ------------------------------------------------------------------ snow valley
def pine(name, s, seed):
    r = np.random.default_rng(seed); gr, sn = leafy("pineg", "#17352c", "#2c5140", .1, .8), M.simple("snowcap", srgb("#eef3fb"), .8); V, F, mi = [], [], []; n = 22; H = 7.5
    for k in range(12):
        z = .9+k*.56; R = 2.05*(1-k/12.6)**.85
        for i in range(n):
            a = math.tau*(i+r.uniform(-.25, .25))/n+k; l = R*r.uniform(.78, 1.12); w = .30*R/2+.07; dn = -.34*l; c, s_ = math.cos(a), math.sin(a); b = len(V)
            V += [(0, 0, z+.35), (c*l*.55-s_*w, s_*l*.55+c*w, z+.35+dn*.42), (c*l, s_*l, z+.35+dn), (c*l*.55+s_*w, s_*l*.55-c*w, z+.35+dn*.42), (0, 0, z+.41), (c*l*.55-s_*w*.75, s_*l*.55+c*w*.75, z+.40+dn*.40), (c*l*.93, s_*l*.93, z+.41+dn*.95), (c*l*.55+s_*w*.75, s_*l*.55-c*w*.75, z+.40+dn*.40)]; F += [(b, b+1, b+2, b+3)]; mi.append(0)
            if r.random() < .8: F.append((b+4, b+5, b+6, b+7)); mi.append(1)
    b = len(V); V += [(math.cos(q)*.16, math.sin(q)*.16, z) for z in (0, 1.6) for q in np.linspace(0, math.tau, 9)[:-1]]; F += [(b+i, b+(i+1) % 8, b+8+(i+1) % 8, b+8+i) for i in range(8)]; mi += [2]*8; o = mesh(name, V, F, gr); o.data.materials.append(sn); o.data.materials.append(stone("wood")); o.data.polygons.foreach_set("material_index", mi); return o
def snow():
    """Kashmir in winter: a white clearing, pines, a lit wooden house, mountains in the last pink light"""
    m, nt, b = M.new("snowm"); L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); a = M.noise(nt, 1.3, 5, g.outputs['Position']); c = M.noise(nt, 55, 3, g.outputs['Position']); n = M.bump(nt, a.outputs[0], .5, .12); L.new(M.bump(nt, c.outputs[0], .25, .006, n), b.inputs['Normal']); b.inputs['Base Color'].default_value = (*srgb("#eef2fa"), 1); M.val(b, Roughness=.7); b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Radius'].default_value = (.06, .08, .12)
    m2, nt, b = M.new("peakm"); L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); s = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], s.inputs[0]); q = M.noise(nt, .16, 6, g.outputs['Position'], .65); ad = M.N(nt, 'ShaderNodeMath', operation='ADD'); L.new(s.outputs[2], ad.inputs[0]); L.new(q.outputs[0], ad.inputs[1]); L.new(M.mix(nt, srgb("#5b6076"), srgb("#f3f4fb"), M.ramp(nt, ad.outputs[0], [(.92/2 if False else .98, (0,)*3), (1., (1,)*3)])), b.inputs['Base Color']); M.val(b, Roughness=.85); ad.inputs[1].default_value = 0
    flat = lambda X, Y: np.clip((np.hypot(X*1.25, (Y+4)*.55)-7)/16, 0, 1)
    f = lambda X, Y: flat(X, Y)**1.5*(3.2+4.5*np.clip(np.abs(X)/40, 0, 1)**1.3*3)+flat(X, Y)*rough_(X, Y, .06, 1, 3)*2.2+.0
    grid("snowg", -75, 75, -75, 75, 110, f, m); E = {}; r = np.random.default_rng(5); P = []
    while len(P) < 330:
        x, y = r.uniform(-60, 60), r.uniform(-60, 66)
        if np.hypot(x*1.2, (y+4)*.62) < 10.5 or (abs(x-(y-4)*.10) < 3.6 and y > 0 and r.random() < .92): continue
        P.append((x, y, float(f(np.array([[x]]), np.array([[y]]))[0, 0])-.15))
    scatter("pines", P, protos("pinep", [pine(f"pine{i}", 1, i) for i in range(3)]), (.75, 1.5), tilt=.03)
    def pk(R0, H, s, seed):
        X = lambda A, B: rough_(np.cos(A)*3, np.sin(A)*3+B*.02, s, seed, 5, True); n = 150; t = np.linspace(0, math.tau, n*2+1); w = np.linspace(0, 1, 34); A, B = np.meshgrid(t, w); q = X(A, B*40); Z = H*(1-np.abs(B-.45)/.55).clip(0)**.9*(.35+.42*q); Rr = R0+B*H*1.35+4*rough_(A*6, B*9, 1., seed+3, 3); V = np.c_[(np.cos(A)*Rr).ravel(), (np.sin(A)*Rr).ravel(), Z.ravel()-1]; W_ = n*2+1; F = [(j*W_+i, j*W_+i+1, (j+1)*W_+i+1, (j+1)*W_+i) for j in range(33) for i in range(W_-1)]; mesh("peaks", V, F, m2, True)
    pk(95, 62, 1.1, 3); pk(170, 120, 1.0, 8)
    wd = stone("wood"); hx, hy = 9.5, 15.5; hz = float(f(np.array([[hx]]), np.array([[hy]]))[0, 0])-.1; win = W.emis("winl", "#ffb352", 7.); O = [box("cab", (0, 0, 1.6), (5.6, 4.4, 3.2), wd, .03)]+[box("win", (x, -2.22, 1.6), (.8, .05, 1.0), win, 0) for x in (-1.7, 1.7)]+[box("door", (0, -2.22, 1.05), (.95, .06, 2.0), win if False else M.simple("cdoor", srgb("#5a2f1c"), .6), .01)]
    for sx in (-1, 1): q = box("rf", (sx*1.75, 0, 4.0), (4.4, 5.6, .16), wd, .02); q.rotation_euler[1] = sx*math.radians(34); s_ = box("rs", (sx*1.78, 0, 4.18), (4.4, 5.7, .26), M.simple("snowcap", srgb("#eef3fb"), .8), .1); s_.rotation_euler[1] = sx*math.radians(34); O += [q, s_]
    O.append(mesh("gab", [(-2.8, -2.15, 3.2), (2.8, -2.15, 3.2), (0, -2.15, 5.1)], [(0, 1, 2)], wd)); group(O, (hx, hy, hz), math.radians(-24)); q = Vector((hx, hy, hz)); point(q+Vector((-1.2, -3.4, 1.6)), 120, "#ffa850", .3)
    fk = lathe("flake", [(0, -.007), (.006, -.004), (.008, 0), (.006, .004), (0, .007)], W.emis("flk", "#f2f6ff", .55), 6); E["flakes"] = protos("flakep", [fk]); pt_grad("#6f86c4", "#d9a9b8", "#ffcdb0", "#fff0ea", 1.0); sun((64, 0, 38), 3.4, "#ffc4a4", 1.5); return E
# ------------------------------------------------------------------ desert
def dune(X, Y):
    q = np.clip((np.hypot(X*1.5, (Y+2)*.62)-5.5)/13, 0, 1); s = lambda p: np.where(np.mod(p, 1) < .72, np.mod(p, 1)/.72, (1-np.mod(p, 1))/.28); w = .35*np.sin(X*.055+1)+.25*np.sin(X*.021+Y*.01); a = s((Y*.034+w*.8)+.2); b = s(Y*.071+X*.018+w); ez = lambda k: k*k*(3-2*k); return q**1.6*(1-.72*np.exp(-(X/26)**2)*(Y > 0))*(7.5*ez(a)*(.6+.4*np.sin(X*.03+2))+1.5*ez(b))
def camels(z0, y, x0, n=5):
    """a caravan on the ridge, seen only as dark shapes against the sky"""
    P = [(-1.25, 1.55), (-1.45, 1.9), (-1.38, 2.05), (-1.05, 1.85), (-.75, 1.45), (-.55, 1.75), (-.2, 2.05), (0, 2.42), (.22, 2.42), (.45, 2.05), (.85, 1.8), (1.0, 1.4), (.95, .8), (.98, 0), (.84, 0), (.76, .85), (.62, 1.05), (.66, .8), (.60, 0), (.46, 0), (.42, 1.05), (-.35, 1.05), (-.40, 0), (-.54, 0), (-.56, .9), (-.64, 1.05), (-.72, .8), (-.74, 0), (-.88, 0), (-.82, 1.1), (-1.0, 1.2)]; m = M.simple("camelm", srgb("#3a2418"), .9); rd = [(-.12, 2.35), (.0, 2.9), (-.08, 3.05), (0, 3.22), (.13, 3.22), (.2, 3.05), (.14, 2.9), (.34, 2.35)]
    for i in range(n):
        x = x0+i*3.6; z = float(dune(np.array([[x]]), np.array([[y]]))[0, 0])
        for p, d in ((P, .5),)+(((rd, .3),) if i % 2 == 0 else ()): k = len(p); mesh("camel", [(u, s*d/2, w) for s in (-1, 1) for u, w in p], [tuple(range(k-1, -1, -1)), tuple(range(k, 2*k))]+[(j, (j+1) % k, k+(j+1) % k, k+j) for j in range(k)], m).location = (x, y, z-.06)
def desert(night_=False):
    m, nt, b = M.new("sandm"); L = nt.links; g = M.N(nt, 'ShaderNodeNewGeometry'); n = M.noise(nt, .5, 3, g.outputs['Position']); wv = M.N(nt, 'ShaderNodeTexWave', bands_direction='Y'); mp = M.N(nt, 'ShaderNodeMapping'); L.new(g.outputs['Position'], mp.inputs[0]); mp.inputs['Rotation'].default_value[2] = .25; L.new(mp.outputs[0], wv.inputs['Vector']); wv.inputs['Scale'].default_value = 2.6; wv.inputs['Distortion'].default_value = 5.; wv.inputs['Detail'].default_value = 2; wv.inputs['Detail Scale'].default_value = .6; f = M.noise(nt, 90, 2, g.outputs['Position']); q = M.bump(nt, wv.outputs[1], .55, .03); L.new(M.bump(nt, f.outputs[0], .15, .004, q), b.inputs['Normal']); L.new(M.mix(nt, srgb("#d08a4e"), srgb("#eab57c"), M.ramp(nt, n.outputs[0], [(.35, (0,)*3), (.65, (1,)*3)])), b.inputs['Base Color']); M.val(b, Roughness=.92)
    grid("dunes", -130, 130, -60, 200, 330, dune, m); E = {}; r = np.random.default_rng(3)
    if night_:
        E["luna"] = moon(); night("#060b20", "#1d2c5c", 1.1, True, "#5a4466"); sun((55, 0, 160), .35, "#9db8ff", 1.); cl = [M.simple(f"tent{i}", srgb(c), .85) for i, c in enumerate(("#8e1f2b", "#d9a14a", "#efe3cc"))]; F = []
        for i, (x, y, s) in enumerate(((-6.6, 8.5, 1.), (6.8, 9.5, 1.1), (-11.5, 1.5, .95), (11.2, 2.5, 1.))):
            z = float(dune(np.array([[x]]), np.array([[y]]))[0, 0])-.1; O = []; k = 16
            for j in range(k): a0, a1 = math.tau*j/k, math.tau*(j+1)/k; V = [(R_*math.cos(a), R_*math.sin(a), h_) for R_, h_ in ((2.1, 0), (2.2, 2.0), (1.1, 2.9), (.02, 4.0)) for a in (a0, a1)]; o_ = abs(((a0+a1)/2-math.atan2(-y-4, -x)+math.pi) % math.tau-math.pi) < .42; O.append(mesh("tentp", V, [(2, 3, 5, 4), (4, 5, 7, 6)]+([] if o_ else [(0, 1, 3, 2)]), cl[(j % 2)*(1+i % 2)]))
            [setattr(o, "scale", (s, s, s)) for o in O]; O.append(point((0, 0, 1.4), 90, "#ffa24e", .25)); group(O, (x, y, z))
        for q in np.linspace(0, math.tau, 27)[:-1]: F.append((math.cos(q)*3.3, .1+math.sin(q)*3.3, .0))
        lp = lathe("dlan", [(0, 0), (.09, 0), (.10, .03), (.085, .05), (.10, .16), (.085, .27), (.10, .30), (.04, .36), (0, .37)], W.emis("dlanm", "#ff9a3c", 2.6), 12); scatter("dlans", F, protos("dlanp", [lp]), np.full(len(F), 1.), tilt=.03); [point((math.cos(q)*3.0, math.sin(q)*3.0, .5), 9, "#ff9c48", .15) for q in np.linspace(0, math.tau, 7)[:-1]]
        w = random.Random(4); S = [(w.uniform(-50, 50), w.uniform(10, 90), w.uniform(9, 40)) for _ in range(90)]; scatter("dsky", S, protos("dskyp", [lantern(k=6.)]), np.full(len(S), 1.6), tilt=.05)
    else: disc_sun(4, 5.2, 13, "#ff8a35", 9.); pt_grad("#5c5a94", "#f0906a", "#ffb46a", "#ffcf9a", 1.05); sun((81, 0, 184), 5.5, "#ff9f58", 2.); camels(0, 46, -12)
    return E
PLACES = dict(baoli=baoli, sheesh=sheesh, mustard=mustard, snow=snow, desert=desert, camp=lambda: desert(True))
