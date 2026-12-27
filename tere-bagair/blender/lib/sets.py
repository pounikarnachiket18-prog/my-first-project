"""The seven locations. Each builder fills the open scene and returns handles used by the shots."""
import bpy, bmesh, math, random, numpy as np
from mathutils import noise as _n
from mathutils import Vector, Matrix
from . import materials as M
from .world import *
from . import world as W
GOLD = lambda: M.simple("goldleaf", srgb("#d9a441"), .28, .95)
noise_ = lambda v: _n.noise(v)
def curtain(name, w, h, col, nx=70, nz=30, alpha=.75):
    V = [(0, 0, 0)]*(nx*nz); F = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)]; m = leafy("curt"+col, col, col, .55, .8); o = mesh(name, V, F, m, True); o["w"], o["h"], o["nx"], o["nz"] = w, h, nx, nz; return o
def blow(o, t, wind=1., seed=0.):
    w, h, nx, nz = o["w"], o["h"], o["nx"], o["nz"]; u, v = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(0, 1, nz)); y = .045*np.sin(u*w*22+seed)*(1-.4*v)+wind*(v**1.6)*(.42*(1+.45*math.sin(1.3*t+seed))+.13*np.sin(3.1*t-v*4+u*5+seed)); x = u*w*(1-.10*v*wind)+.05*wind*v*np.sin(2.2*t+v*3+seed); z = -v*h+.22*wind*v**2; o.data.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel()); o.data.update()
def garland(P0, P1, sag, n, coll, seed=0):
    a, b = np.array(P0), np.array(P1); t = np.linspace(0, 1, n)[:, None]; p = a+(b-a)*t; p[:, 2] -= sag*4*(t*(1-t))[:, 0]; return p
def swing(y=0.):
    """jhoola: carved frame at the origin, seat along X. returns the empty that swings"""
    wd, g = stone("wood"), GOLD()
    for sx in (-1, 1): c = column(wd, 3.0, .10, "jpost"); c.location = (sx*1.35, y, 0); box("jbase", (sx*1.35, y, .05), (.42, .9, .10), wd, .02)
    b = box("jbeam", (0, y, 3.06), (3.15, .20, .20), wd, .03); arch = arch_pts(2.2, .42, .02, 9, .05); 
    piv = link(bpy.data.objects.new("pivot", None)); piv.location = (0, y, 2.96); O = [box("seat", (0, 0, -2.46), (1.75, .56, .07), wd, .02), box("seatpad", (0, 0, -2.405), (1.66, .50, .05), M.cloth("pad", "#e4d9c3", "plain"), .02)]
    for sx in (-1, 1):
        for sy in (-1, 1): O.append(lathe("chain", [(.011, 0), (.011, 2.44)], g, 8, (sx*.80, sy*.22, -2.44)))
        for k in range(12): O.append(lathe("bead", [(0, -.022), (.022, 0), (0, .022)], g, 10, (sx*.80, -.22, -2.3+k*.19)))
    for o in O: o.parent = piv
    return piv
# ------------------------------------------------------------------ 1. HAVELI COURT
def haveli(mood="bloom"):
    iv, pk = stone("ivory"), stone("pink" if mood == "bloom" else "plaster"); g = GOLD(); S = 14.4; H = 3.7
    lo = arcade(6, iv, pk, 2.4, H, name="lo", carved=.80); up = [panel("up", S, 2.7, [[(x+(i-2.5)*2.4, z+.35) for x, z in arch_pts(.95, 1.6, .95, 7)] for i in range(6)], pk, .35)]; up[0].location = (0, .1, H+.1)
    up += [box("para", (0, 0, H+2.9), (S+.6, .5, .16), iv, .03)]; js = jaali("jl", .95, .62, iv, .13, .022, .04); js.hide_render = True; js.location = (0, 0, -60)
    for i in range(6): up.append(inst(js, ((i-2.5)*2.4, -.05, H+.46)))
    up += [floral(1.75, (x, -.10, H+.55)) for x in (-4.8, -2.4, 0, 2.4, 4.8)]
    bk = [box("bkwall", (0, 2.6, H/2), (S+5, .2, H), pk, 0), box("bkroof", (0, 1.35, H+.02), (S+5, 2.7, .1), iv, 0)]; side = lo+up+bk
    for k in range(4):
        O = side if k == 0 else []
        if k:
            for o in side: q = o.copy(); link(q); O.append(q)
        a = math.pi/2*k; group(O, (math.sin(-a)*-S/2*-1 if False else S/2*math.sin(a)*-1*-1, S/2*math.cos(a), 0), -a)
    mesh("floor", [(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [(0, 1, 2, 3)], stone("marble"))
    red = M.simple("inlay_dk", srgb("#59606e" if mood != "bloom" else "#8a3b2c"), .3); 
    for r in (2.45, 2.9, 5.6): lathe("ring", [(r, .002), (r+.10, .004), (r+.10, 0)], red, 128)
    for i in range(16):
        a = 2*math.pi*i/16; r0, r1 = 3.05, 5.45; da = .075; mesh("ray", [(math.sin(a)*r0, math.cos(a)*r0, .003), (math.sin(a-da)*(r0+r1)/2, math.cos(a-da)*(r0+r1)/2, .003), (math.sin(a)*r1, math.cos(a)*r1, .003), (math.sin(a+da)*(r0+r1)/2, math.cos(a+da)*(r0+r1)/2, .003)], [(0, 1, 2, 3)], red)
    E = {"pivot": swing()}
    shrine("uma", 1.75, (0, S/2-1.05, 0), 0, iv, .85, .62, mood == "bloom", 20)          # Shiva and Parvati together watch over the swing
    for sx in (-1, 1): box("elb", (sx*2.4, S/2-1.15, .12), (1.0, 1.5, .24), iv, .03); sc("elephant", 1.45, (sx*2.4, S/2-1.15, .24), 90); shrine("ganesha" if sx < 0 else "parvati", 1.15, (sx*(S/2-.9), 0, 0), -90*sx*-1 if False else (90 if sx < 0 else -90), iv, .8, .45, mood == "bloom", 10)
    for sx in (-1, 1):
        for sy in (-1, 1): chhatri(iv, g, (sx*(S/2+.2), sy*(S/2+.2), H+3.0), .9, 1.6)
    if mood == "bloom":
        sky("citrus_orchard_puresky", .75, 120, "#ffeeda"); sun((40, 0, 128), 5.6, "#ffcb8e"); C = flower_protos(); r = np.random.default_rng(2); P = []; Lf = []
        for k in range(4):     # bougainvillea spilling from the parapets
            a = math.pi/2*k; R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
            for c in r.uniform(-6.4, 6.4, 5):
                n = 420; u = r.normal(size=n)*.8; dp = np.abs(r.normal(size=n))*.95*np.exp(-(u/.9)**2)+.02; q = np.c_[c+u, np.full(n, S/2-.38)-r.uniform(0, .22, n)-.10*dp, H+3.05-dp*1.5]; q[:, :2] = q[:, :2]@R; P.append(q); Lf.append(q[::3]-[0, 0, .03])
        P = np.concatenate(P); scatter("boug", P, C["red"], (1.3, 2.3), seed=1, tilt=1.); scatter("boug2", P[::4]+.04, C["pink"], (1.3, 2.2), seed=2, tilt=1.); scatter("bougl", np.concatenate(Lf), C["leaf"], (1.3, 2.4), seed=3, tilt=1.2)
        G = np.concatenate([garland((-1.3, -.11, 2.95), (0, -.11, 2.95), .28, 40, None), garland((0, -.11, 2.95), (1.3, -.11, 2.95), .28, 40, None)]); scatter("garl", G, C["gold"], (1.2, 1.5), tilt=1.5); 
        for sx in (-1, 1): scatter("garlv", [(sx*1.35, -.13, z) for z in np.linspace(.5, 2.95, 48)], C["gold"], (1.2, 1.6), tilt=1.5)
        t = np.linspace(0, 2*math.pi, 900)[:-1]; rr = 5.95+r.uniform(-.25, .25, len(t)); k = np.abs(np.sin(2*t)) > .35; bed("cb", np.c_[np.sin(t)*rr, np.cos(t)*rr][k], 0, kinds=("red", "gold", "white"), h=.22)
    else: sky("citrus_orchard_puresky", .62, 60, "#a3b6de", .30); sun((48, 0, 150), 1.8, "#c4d2f2", 9)
    return E
# ------------------------------------------------------------------ 2. LANES
def lane():
    pl = [stone("plaster"), stone("blue"), stone("pink"), stone("sand")]; iv, wd = stone("ivory"), stone("wood"); r = random.Random(4); dk = M.simple("dark", (.006, .007, .012), .8); mesh("floor", [(-2.4, -40, 0), (2.4, -40, 0), (2.4, 14, 0), (-2.4, 14, 0)], [(0, 1, 2, 3)], stone("cobble")); E = {"lamps": []}; warm = emis("winlit", "#ffb765", 3.2)
    for sx in (-1, 1):
        y = 12.
        while y > -38:
            w = r.uniform(3.2, 4.6); h = r.uniform(5.2, 8.0); m = r.choice(pl); hl = [[(x*1+dx, max(.02, z)) for x, z in arch_pts(1.15, 2.25, 1.45, 7)] for dx in (0,)]+[[(x+dx, z+3.3) for x, z in arch_pts(.72, 1.25, .75, 7)] for dx in (-w*.27, w*.27)]
            X = sx*(1.75+r.uniform(0, .22)); o = panel("house", w, h, hl, m, .3); O = [o, box("rec", (0, .35, h/2), (w, .1, h), dk, 0), box("corn", (0, -.06, 2.85), (w, .5, .12), iv, .02), box("cop", (0, 0, h+.06), (w+.1, .55, .14), iv, .02), box("door", (0, .16, 1.1), (1.2, .06, 2.3), wd, 0)]
            for dx in (-w*.27, w*.27):
                if r.random() < .55: O.append(box("lit", (dx, .2, 3.9), (.8, .03, 1.3), warm, 0))
                O.append(box("sill", (dx, -.26, 3.25), (.95, .34, .08), iv, .02))
            if len(E.setdefault("jh", [])) < 16 and r.random() < .7:      # carved balcony under a small dome, lit from inside
                dx = r.choice((-1, 1))*w*.27; E["jh"].append(1); jr = jaali("jr", 1.16, .5, iv, .15, .03, .05); jr.location = (dx, -.72, 3.18); dm = dome(iv, GOLD(), .56, "jd", (dx, -.38, 4.98)); cs = [column(iv, 1.75, .045, "jc") for _ in (0, 1)]
                for c, q in zip(cs, (-1, 1)): c.location = (dx+q*.52, -.68, 3.2)
                O += [box("jf", (dx, -.42, 3.10), (1.25, .72, .12), iv, .02), box("jb", (dx, -.34, 2.98), (.9, .5, .14), iv, .03), box("jt", (dx, -.40, 4.94), (1.36, .82, .07), iv, .02), jr, dm, *cs, box("lit", (dx, .19, 3.95), (.8, .03, 1.4), warm, 0), point((dx, -.35, 4.6), 6, "#ffab5c", .1, "jl")]
            O += [floral(1.65, (0, -.17, 3.45)), floral(.62, (0, -.17, 5.35), flat=True)]; group(O, (X, y-w/2, 0), -math.pi/2*sx); nh = len(E["lamps"])+(sx > 0)
            if y-w > -34:       # wall shrine on every house joint, lit by two oil lamps
                k = E.setdefault("ns", 0); E["ns"] += 1; fx = X-sx*.16; q = [box("sh", (0, -.14, 1.12), (.74, .40, .10), pl[3], .02), box("shb", (0, -.06, 1.02), (.5, .24, .12), pl[3], .03), sc(("ganesha", "uma", "ganesha", "shiva")[k % 4], .62, (0, -.13, 1.165)), box("sht", (0, -.12, 1.98), (.86, .42, .07), pl[3], .02)]+[column(pl[3], .78, .026, "shc") for _ in (0, 1)]
                for c, sx2 in zip(q[-2:], (-1, 1)): c.location = (sx2*.33, -.26, 1.17)
                for sx2 in (-1, 1): c, f_ = diya(); c.location = f_.location = (sx2*.21, -.27, 1.17); q += [c, f_]
                q.append(point((0, -.42, 1.38), 5, "#ff9a45", .05, "shl")); group(q, (fx, y-w, 0), -math.pi/2*sx); E.setdefault("niche", []).append((fx, y-w, sx))
            if r.random() < .75: E["lamps"].append((X-sx*.42, y-w/2-w*.42, 2.55))
            y -= w
    sc("temple1", 17, (0, -41, 0)); [area("tup", (x, -33.5, .3), (x*.4, -40, 9), 2.0, 900, "#ffab5c") for x in (-1.6, 1.6)]; L = model("Lantern_01"); g = GOLD(); fl = emis("lampglow", "#ff9f45", 30); E["pts"] = []
    for p in E["lamps"]:
        for o in L: q = o.copy(); link(q); q.location = Vector(p)+Vector((0, 0, -.18)); q.scale = (1.1,)*3
        s = lathe("flm", [(0, 0), (.022, .02), (.026, .05), (0, .12)], fl, 12, (p[0], p[1], p[2]-.02)); l = point((p[0]*.86, p[1], p[2]-.05), 15, "#ffa95e", .09, "lamp"); E["pts"].append((l, s, l.data.energy))
    bm_ = emis("bulb", "#ffcf87", 26); bm_.cycles.emission_sampling = 'NONE'; bp = protos("bulbs", [lathe("bulb", [(0, 0), (.016, .012), (.018, .03), (0, .05)], bm_, 8)]); C = flower_protos(); pp = protos("pl", [lantern(k=3.2)])
    for i, y in enumerate((9.5, 5.2, 1.0, -3.4, -8.2, -12.6, -17.2, -22, -27)):      # festival strings from wall to wall
        z = 4.75+.35*(i % 3); a_, b_ = (-1.8, y+.5*(-1)**i, z), (1.8, y-.5*(-1)**i, z+.2); s = scatter("str", garland(a_, b_, .62, 34, None), bp, (.9, 1.3), tilt=.1, seed=i); scatter("strm", garland(a_, b_, .50, 80, None)+np.random.default_rng(i).normal(size=(80, 3))*.02, C["gold"], (.9, 1.25), tilt=1.5, seed=i)
        if i % 2: scatter("strl", garland(a_, b_, .62, 7, None)[1:-1:2]-[0, 0, .30], pp, (.42, .55), tilt=.05, seed=i)
        l = point((0, y, z-.75), 9, "#ffb566", .3, "strp"); E["pts"].append((l, s, 9.))
    night("#030716", "#1c2f66", 1.0, True, "#3a335c"); sun((32, 0, 172), 1.1, "#8fb0ff", 2); E["luna"] = moon(); E["moon"] = area("skyf", (0, -10, 11), (0, -12, 0), 9, 420, "#6f93e6"); return E
# ------------------------------------------------------------------ 3. CHARBAGH
def cypress(mat): 
    r = np.random.default_rng(3); n = 900; z = r.beta(1.3, 1.6, n)*4.4+.25; rr = .52*np.sin(np.clip(z/4.8, 0, 1)*math.pi)**.55*r.uniform(.75, 1.05, n)*(1-.35*z/4.8); a = r.uniform(0, 6.283, n); bm = bmesh.new(); lf = petal("cl", mat, .34, .085, .3, .3, 3, 4)
    for i in range(n):
        m = Matrix.Translation((math.cos(a[i])*rr[i], math.sin(a[i])*rr[i], z[i]))@Matrix.Rotation(a[i]-math.pi/2, 4, 'Z')@Matrix.Rotation(math.radians(r.uniform(62, 85)), 4, 'X'); q = lf.data.copy(); q.transform(m); bm.from_mesh(q); bpy.data.meshes.remove(q)
    me = bpy.data.meshes.new("cyp"); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); bpy.data.objects.remove(lf); return link(bpy.data.objects.new("cypress", me))
def gateway(iv, pk, g, loc, rz=0, s=1.):
    O = [panel("gate", 9, 9.6, [[(x, max(.02, z)) for x, z in arch_pts(3.6, 7.0, 4.4, 11, .04)]]+[[(x+dx, z+zz) for x, z in arch_pts(1.3, 2.7, 1.7, 7)] for dx in (-3.15, 3.15) for zz in (.02, 4.2)], pk, 1.6, .03), box("gcor", (0, 0, 9.7), (9.5, 2.1, .28), iv, .05)]
    for a, b, c, d in ((-2.1, .06, 7.6, 0), (2.1, .06, 7.6, 0)): O.append(box("gfr", (a, -.86, c/2), (b*3, .10, c), iv, .02))
    O.append(box("gfr", (0, -.86, 7.65), (4.4, .10, .18), iv, .02)); O.append(dome(iv, g, 2.3, "gdome", (0, .0, 9.9)))
    O += [floral(1.45, ((i-2.5)*1.5, -.84, 8.62), flat=True) for i in range(6)]+[floral(1.12, (sx*2.17, -.83, .5+i*1.25)) for sx in (-1, 1) for i in range(5)]
    G = group(O, loc, rz)
    for dx in (-3.7, 3.7): 
        n0 = set(bpy.data.objects); chhatri(iv, g, (dx, 0, 9.85), .75, 1.5)
        for o in set(bpy.data.objects)-n0: o.parent = G
    G.scale = (s,)*3; return G
def garden():
    iv, pk, gr = stone("ivory"), stone("pink"), stone("grass"); g = GOLD(); mesh("lawn", [(-60, -60, -.02), (60, -60, -.02), (60, 60, -.02), (-60, 60, -.02)], [(0, 1, 2, 3)], gr); wt = water("chan", "#1a5a62", .5, 2.); st = stone("sand"); E = {}
    def strip(x, y, w, l, m, z): return box("strip", (x, y, z), (w, l, .06), m, .008)
    strip(0, 0, 1.3, 64, wt, .0); [strip(sx*1.65, 0, 2.0, 64, iv, .02) for sx in (-1, 1)]; [strip(sx*.70, 0, .12, 64, st, .05) for sx in (-1, 1)]
    for y in (-16, 16): strip(0, y, 60, 2.2, iv, .015)
    lathe("poolrim", [(3.6, .0), (3.6, .22), (4.1, .22), (4.1, 0)], iv, 96, (0, 16, 0)); lathe("poolw", [(0, .12), (3.62, .12)], wt, 64, (0, 16, 0)); r = np.random.default_rng(1); dkh = leafy("cyleaf", "#1f3f1c", "#3f6a2a", .2); cy = cypress(dkh); cc = protos("cypc", [cy]); P = [(sx*3.6, y, 0) for sx in (-1, 1) for y in np.arange(-29, 30, 3.2) if abs(abs(y)-16) > 1.6 and abs(y+5.6) > 5.6]; scatter("cyps", P, cc, (.85, 1.1), tilt=.01)
    def qd(cx, cy_, ang0):      # patterned flower carpets: eight-petal medallion on each lawn
        n = 5200; a = r.uniform(0, 6.283, n); R = 5.4*np.sqrt(r.random(n)); lobe = 3.6+1.5*np.abs(np.cos(4*a)); ring = (R < lobe) & (R > lobe-.55); core = R < 1.0; mid = (R > 1.3) & (R < 1.6+1.1*np.abs(np.cos(4*a+math.pi/8*0))); x, y = cx+np.cos(a)*R, cy_+np.sin(a)*R; return [np.c_[x, y][k] for k in (ring, core, mid)]
    B = [[], [], []]
    for sx in (-1, 1):
        for y in (-23.5, 8.0, 24): [B[i].append(p) for i, p in enumerate(qd(sx*11.2, y, 0))]
    bed("b0", np.concatenate(B[0]), 0, kinds=("red",)); bed("b1", np.concatenate(B[1]), 0, kinds=("gold",)); bed("b2", np.concatenate(B[2]), 0, kinds=("white", "pink"))
    yb = r.uniform(-30, 30, 2600); bed("edge", np.c_[np.sign(r.random(2600)-.5)*(2.85+r.uniform(0, .38, 2600)), yb][np.abs(np.abs(yb)-16) > 1.3], 0, kinds=("red", "white", "gold"), h=.24, seed=8)
    for sx in (-1, 1):          # जिंदगी planted in roses, one half of the lawn band y -11..-1; path runs through the middle
        pass
    pts = inside("ज़िंदगी", 6.4, .115, jit=.35); w0 = np.c_[pts[:, 0]*1.0, pts[:, 1]-5.6]; mesh("wordlawn", [(-10, -10.2, .07), (10, -10.2, .07), (10, -.9, .07), (-10, -.9, .07)], [(0, 1, 2, 3)], tex("palecourt", "marble_01", .5, "#efe6d6", .6, .5, .3)); E["word"] = [scatter("wl", np.c_[w0[::2], np.full(len(w0[::2]), .12)], flower_protos()["leaf"], (1.4, 2.0), seed=4), scatter("wr", np.c_[w0, .20+.05*r.random(len(w0))], flower_protos()["red"], (1.9, 2.7), seed=5, tilt=.3)]
    n = 2600; e = r.uniform(-1, 1, (n, 2)); k = r.random(n) < .5; e = np.where(k[:, None], np.c_[e[:, 0]*9.8, np.sign(e[:, 1])*4.45-5.55], np.c_[np.sign(e[:, 0])*9.8, e[:, 1]*4.45-5.55])+r.normal(size=(n, 2))*.09; scatter("wframe", np.c_[e, np.full(n, .11)], flower_protos()["gold"], (1.7, 2.3), seed=6)
    gateway(iv, pk, g, (0, 33, 0)); [group(arcade(6, iv, pk, 2.4, 4.4, 1.7, 3.4, 2.0), (sx*11.7, 33.4, 0)) for sx in (-1, 1)]; n = 5000; gx = np.c_[r.uniform(-9, 9, n), r.uniform(-32, 30, n)]
    [sc("elephant", 3.0, (sx*5.6, 29.6, .02), 90) for sx in (-1, 1)]; sc("temple0", 24, (-31, 50, 0)); sc("temple2", 21, (32, 50, 0)); [(sc("dancers", 1.35, (sx*3.15, y, 0), 40*y), sc("elephant", .62, (sx*3.15, y, 1.33), 90)) for sx in (-1, 1) for y in (-14.2, 14.2, .8)]
    sky("belfast_sunset_puresky", .50, 200, "#ffe9d6", 1.25); sun((58, 0, 35), 5.4, "#ffc588"); horizon(); return E
def horizon(r0=62):
    """soft ring of trees and hills so no lawn ends in a bare line"""
    rnd = np.random.default_rng(9); n = 340; a = rnd.uniform(0, 6.283, n); R = r0+rnd.uniform(0, 26, n); lf = leafy("farleaf", "#34502a", "#5c7a3a", .15); O = []
    for k in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); 
        for v in bm.verts: q = noise_(v.co*2.1+Vector((k*7, 0, 0)))*.30+noise_(v.co*5.3+Vector((0, k*5, 0)))*.16; v.co *= 1+q
        me = bpy.data.meshes.new("blob"); bm.to_mesh(me); bm.free(); me.materials.append(lf); me.polygons.foreach_set("use_smooth", [False]*len(me.polygons)); O.append(link(bpy.data.objects.new("blob", me)))
    scatter("farT", np.c_[np.cos(a)*R, np.sin(a)*R, rnd.uniform(1.5, 3.5, n)], protos("far", O), (3.2, 6.), tilt=.2)
    for i, (R, h, c) in enumerate(((150, 20, "#7d86a0"), (210, 36, "#a3a3b8"))):
        t = np.linspace(0, 2*math.pi, 160); z = h*(.5+.3*np.sin(t*9+i)+.2*np.sin(t*23+i*2)); mesh("hillr", [(math.cos(q)*R, math.sin(q)*R, -1) for q in t]+[(math.cos(q)*R, math.sin(q)*R, max(1, w)) for q, w in zip(t, z)], [(j, j+1, j+161, j+160) for j in range(159)], M.simple(f"hillr{i}", srgb(c), 1.))
# ------------------------------------------------------------------ 4. LAKE
def boat():
    wd = stone("wood"); g = GOLD(); n, k = 40, 11; V = []
    for i in range(n):
        u = 2*i/(n-1)-1; hw = .62*(1-abs(u)**2.6)**.7+.015; sheer = .34+.62*abs(u)**3.2; keel = -.16+.62*abs(u)**3.6
        for j in range(k): a = math.pi*j/(k-1); V.append((-math.cos(a)*hw, u*2.7, keel+(sheer-keel)*(1-math.sin(a)**.75)))
    F = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n-1) for j in range(k-1)]; h = mesh("hull", V, F, wd, True); s = h.modifiers.new("t", 'SOLIDIFY'); s.thickness = .035; O = [h]
    for sg in (-1, 1): O.append(mesh("rail", [(V[i*k+(0 if sg < 0 else k-1)][0]*(1+q*.05), V[i*k][1], V[i*k][2]+z) for i in range(n) for q, z in ((-1, -.02), (1, -.02), (1, .03), (-1, .03))], [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(n-1) for j in range(4)], g))
    O.append(box("deck", (0, 0, .04), (1.0, 3.6, .04), wd, .01)); O.append(box("cush", (0, .75, .17), (.95, .8, .22), M.cloth("cush", "#e9dcc0", "sprig", "#b3162f", scale=.6), .06)); O.append(box("bench", (0, -.75, .20), (1.0, .34, .28), wd, .02))
    for sx in (-1, 1):
        for y in (.30, 1.35): c = column(wd, 1.55, .028, "bcol"); c.location = (sx*.50, y, .05); O.append(c)
    cn = [];
    for i in range(13):
        a = math.pi*i/12
        for y in (.15, .5, .82, 1.15, 1.5): cn.append((-math.cos(a)*.60, y, 1.60+.30*math.sin(a)-(.03 if y in (.5, 1.15) else 0)))
    m = M.cloth("canopy", "#e8dcc4", "plain", rough=.8); c = mesh("canopy", cn, [(i*5+j, i*5+j+1, i*5+6+j, i*5+5+j) for i in range(12) for j in range(4)], m, True); s = c.modifiers.new("t", 'SOLIDIFY'); s.thickness = .012; s = c.modifiers.new("s", 'SUBSURF'); s.render_levels = 2; O.append(c); G = group(O, (0, 0, 0)); G.name = "boat"; C = flower_protos(); q = scatter("bgar", [(-math.cos(a)*.62, y, 1.60+.31*math.sin(a)) for y in (.13, 1.52) for a in np.linspace(0, math.pi, 34)], C["gold"], (.9, 1.2), tilt=1.5); q.parent = G; return G
def lake():
    iv, pk, sd = stone("ivory"), stone("pink"), stone("sand"); g = GOLD(); E = {"water": water("lakew", "#15505c", .55, .55, .02)}; mesh("lake", [(-620, -330, 0), (620, -330, 0), (620, 30, 0), (-620, 30, 0)], [(0, 1, 2, 3)], E["water"])
    for i in range(12): box("ghat", (0, .9+i*.42, -.28+i*.165), (46, .44, .30), sd, .015)     # steps climb towards +y
    mesh("top", [(-23, 5.7, 1.68), (23, 5.7, 1.68), (23, 30, 1.68), (-23, 30, 1.68)], [(0, 1, 2, 3)], sd); 
    for sx in (-1, 1): chhatri(iv, g, (sx*5.6, 7.0, 1.68), 1.25, 2.5); group(arcade(5, iv, pk, 2.4, 4.0, carved=.8), (sx*13.5, 9.0, 1.68), 0); shrine("nandi" if sx < 0 else "ganesha", 1.25, (sx*5.6, 7.0, 1.68), 0, iv, .7, .7, True, 40); sc("elephant", 2.3, (sx*4.55, 11.2, 1.68), 90); sc("temple0" if sx < 0 else "temple2", 19, (sx*30, -100, .4), 180); box("tb", (sx*30, -100, 0), (17, 17, 1.0), iv, .05)
    gateway(iv, pk, g, (0, 14, 1.68), 0, .8); r = np.random.default_rng(3)
    for k in range(3):        # water palace on the far shore
        w = [30, 18, 9][k]; O = arcade(int(w/2.4), iv, pk, 2.4, 4.2, 1.6, 3.2, 1.9, .6, "wp"); group(O, (0, -95+k*2.5, .6+k*4.2), math.pi)
    box("wpbase", (0, -98, .1), (34, 12, 1.2), iv, .05); dome(iv, g, 3.0, "wpd", (0, -98, 13.2)); [chhatri(iv, g, (sx*x, -97, z), 1.5, 2.6) for sx in (-1, 1) for x, z in ((14, 4.9), (8, 9.1))]
    hm = M.simple("hill", srgb("#6d6f8c"), 1.); 
    for i, (y, h, c) in enumerate(((-170, 24, "#58607c"), (-215, 44, "#7f83a3"), (-255, 60, "#a59db4"))):
        xs = np.linspace(-570, 570, 270); ys = y+np.clip((np.abs(xs)-190)/380, 0, 1)**1.5*190; z = h*(.45+.35*np.sin(xs*.021+i*2.1)+.20*np.sin(xs*.057+i)+.06*np.sin(xs*.16+i*3)); V = [(x, w, 0) for x, w in zip(xs, ys)]+[(x, w, max(1, q)) for x, w, q in zip(xs, ys, z)]; mesh("hill", V, [(j, j+1, j+271, j+270) for j in range(269)], M.simple(f"hill{i}", srgb(c), 1.))
    C = flower_protos(); P = np.c_[r.normal(size=60)*5+np.sign(r.random(60)-.5)*8, -r.uniform(1, 13, 60), np.full(60, .03)]; scatter("lot", P, C["lotus"], (.9, 1.4), tilt=.05); pad = M.simple("pad", srgb("#3f6a34"), .4); pd = protos("pads", [lathe("pad", [(0, .0), (.10, .001), (.24, .004), (.27, .018)], pad, 24)]); Q = P[r.integers(0, 60, 220)]+np.c_[r.normal(size=(220, 2))*.6, np.zeros(220)-.018]; scatter("pdz", Q, pd, (.7, 1.4), tilt=.0)
    E["boat"] = boat(); sky("belfast_sunset_puresky", .50, 20, "#ffdcc4", 1.3); sun((76, 0, 170), 4.6, "#ffa75e", 1.5); return E
# ------------------------------------------------------------------ 5. JACARANDA WALK
def forest():
    mesh("ground", [(-40, -60, 0), (40, -60, 0), (40, 30, 0), (-40, 30, 0)], [(0, 1, 2, 3)], stone("leaf")); T = [o for o in model("jacaranda_tree") if o.name.startswith("jacaranda_tree_LOD1")]; r = np.random.default_rng(6); E = {}
    for m in {m for o in T for m in o.data.materials if m and "leaves" in m.name}:       # blossom season: most leaflets turn lilac
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type in ('GROUP', 'BSDF_PRINCIPLED')); L = nt.links; k = next(i for i in b.inputs if i.type == 'RGBA' and i.is_linked); src = k.links[0].from_socket; bw = M.N(nt, 'ShaderNodeRGBToBW'); L.new(src, bw.inputs[0]); g = M.N(nt, 'ShaderNodeTexCoord'); n = M.noise(nt, .9, 2, g.outputs['Object']); c = M.mix(nt, srgb("#5d49a6"), srgb("#c3aef0"), M.ramp(nt, bw.outputs[0], [(.02, (0,)*3), (.22, (1,)*3)])); L.new(M.mix(nt, src, c, M.ramp(nt, n.outputs[0], [(.33, (0,)*3), (.44, (1,)*3)])), k)
    tc = bpy.data.collections.new("jac"); [tc.objects.link(o) for o in T]
    def tree(x, y, s): e = bpy.data.objects.new("jacI", None); link(e); e.instance_type = 'COLLECTION'; e.instance_collection = tc; e.location = (x, y, -.05); e.scale = (s, s, s); e.rotation_euler[2] = r.uniform(0, 6.28)
    for y in np.arange(-46, 12, 7.5): [tree(sx*r.uniform(3.6, 4.4), y+(0 if sx > 0 else 3.6), r.uniform(.44, .54)) for sx in (-1, 1)]
    for y in np.arange(-60, 14, 11.): [tree(sx*r.uniform(15, 22), y, r.uniform(.55, .7)) for sx in (-1, 1)]
    st = stone("sand"); sc("belur", 5.2, (-13.5, -9, -.3), 90); sc("temple2", 10, (-9.5, 5.5, -.1), 40); sc("temple0", 13, (-12, -30, -.1), 0); shrine("shiva", 2.1, (-6.3, -9.2, 0), 10, st, .7, .6, True, 40); shrine("uma", 1.7, (3.9, -22, 0), 0, st, .7, .6, True, 40)      # overgrown old temple precinct
    pm = leafy("pt_jac", "#7a63b8", "#b7a2e0", .4); pc = protos("fl_jac", [petal("jp", pm, .034, .016, .8, .4)]); n = 9000; x = r.normal(size=n)*2.6; scatter("carpet", np.c_[x, r.uniform(-46, 14, n), r.uniform(.01, .03, n)], pc, (.9, 1.5), tilt=.4); C = flower_protos(); E["pc"] = pc
    n = 1500; x = np.sign(r.random(n)-.5)*(1.9+np.abs(r.normal(size=n))*1.2); bed("verge", np.c_[x, r.uniform(-44, 12, n)], 0, kinds=("white", "pink"), h=.2, seed=3); sky("citrus_orchard_puresky", .9, 40, "#ffeede"); sun((60, 0, 62), 6.5, "#ffcf8c", .8); horizon(55); return E
# ------------------------------------------------------------------ 6. ROOFTOP
def palace_front(iv, pk, g):
    """the lamp-lit palace the roof terrace stands on, seen when the camera pulls back over the town: ledge, two arcaded storeys, stairs down the hill"""
    box("pblock", (0, -4.3, -6.7), (18.6, 8.6, 12.7), pk, .02); box("pledge", (0, -4.5, -.31), (19, 9.3, .10), stone("marble"), 0); glow = emis("pglow", "#ff8a30", .85); lamp = emis("plamp", "#ffb55e", 16); lamp.cycles.emission_sampling = 'NONE'
    for z in (-3.65, -6.95):
        group(arcade(7, iv, pk, 2.6, 3.2, 1.85, 2.75, 1.5, .4, name=f"pf{int(-z)}"), (0, -9.05, z), 0); mesh("pglow", [(-9.1, -8.64, z), (9.1, -8.64, z), (9.1, -8.64, z+3.1), (-9.1, -8.64, z+3.1)], [(0, 1, 2, 3)], glow); box("pcorn", (0, -9.15, z+3.24), (18.9, .62, .16), iv, .02); [box("pcap", ((i-3.5)*2.6, -9.27, z+1.56), (.46, .46, .10), iv, .015) for i in range(8)]
    O = [box("prail", (0, 0, .82), (18.8, .24, .10), iv, .02), jaali("pj", 18.8, .72, iv, .24, .04, .06)]; group(O, (0, -9.1, -.28), 0); P = [(x, -9.1, .72) for x in np.arange(-9, 9.1, 1.2)]
    for i in range(27): box("pstep", (0, -9.4-.31*i, -6.9-.38*i-1.), (4.2, .34, 2.), iv, 0)
    P += [(sx*2.3, -9.4-.31*i, -6.6-.38*i) for i in range(0, 27, 2) for sx in (-1, 1)]; scatter("plamps", P, protos("plp", [lathe("pl", [(0, -.13), (.13, 0), (0, .13)], lamp, 8)]), (.8, 1.1), tilt=0, seed=3)
def roof():
    iv, pk = stone("ivory"), stone("pink"); g = GOLD(); r = random.Random(8); nr = np.random.default_rng(8); E = {}; box("terr", (0, 0, -.1), (11, 11, .2), stone("marble"), 0)
    for k in range(4):
        a = math.pi/2*k; O = [box("rail", (0, 0, .92), (11, .30, .12), iv, .03), box("railb", (0, 0, .08), (11, .30, .16), iv, .02), jaali("rj", 11, .70, iv, .22, .035, .07)]; O[2].location = (0, 0, .16); group(O, (5.35*math.sin(a), 5.35*math.cos(a), 0), -a)
    chhatri(iv, g, (3.4, 3.4, 0), 1.25, 2.4); chhatri(iv, g, (-3.4, 3.4, 0), 1.25, 2.4)
    shrine("parvati", 1.45, (-3.4, 3.4, 0), 0, iv, .55, .42, True, 10); shrine("ganesha", 1.05, (3.4, 3.4, 0), 0, iv, .6, .48, True, 10)
    for i, (a, R) in enumerate(((78, 46), (108, 62), (95, 105), (55, 70), (135, 52), (165, 60), (20, 55), (-60, 60), (-110, 48), (-140, 85))):       # temple towers of the old town, floodlit
        x, y = math.cos(math.radians(a))*R, math.sin(math.radians(a))*R; sc(f"temple{i % 3}", 21+R*.05, (x, y, -17-R*.01), 37*i); k = Vector((x, y, 0)).normalized(); area("tfl", (x*(1-13/R), y*(1-13/R), -9), (x, y, -2), 3, 2600, "#ffb062")
    palace_front(iv, pk, g)
    [area("wallwash", (x, -19, -11), (x*.6, -6, -4), 3, 1500, "#ffb062") for x in (-7, 0, 7)]      # the palace wall under the terrace, floodlit
    wm = [emis(f"city{i}", c, k) for i, (c, k) in enumerate((("#ffb25a", 7), ("#ffd79a", 6), ("#ff8a3c", 7)))]; hs = [M.simple(f"cw{i}", srgb(c), .9) for i, c in enumerate(("#4a5078", "#7a5f70", "#8a7468"))]; V, F, mi = [], [], []; WV, WF, wmi = [], [], []
    RY, RX, RW = (12, 45, 62, 85, 104, 140, 195), (-2, -6, -4, 6, 12, 2, -4), (9, 11, 11, 12, 14, 18, 26); rv = lambda y: (float(np.interp(y, RY, RX)), float(np.interp(y, RY, RW)))      # the river
    tops = []
    for hm in hs:       # street lamps wash the lower walls with gold
        nt = hm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ge = M.N(nt, 'ShaderNodeNewGeometry'); s3 = M.N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Position'], s3.inputs[0]); mr = M.N(nt, 'ShaderNodeMapRange'); nt.links.new(s3.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -17.5; mr.inputs[2].default_value = -11.; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; pw = M.N(nt, 'ShaderNodeMath', operation='POWER'); nt.links.new(mr.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 2.; nt.links.new(pw.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*(np.array(srgb("#ff9446"))*.34), 1); hm.cycles.emission_sampling = 'NONE'
    for i in range(1700):       # old city around the hill: joined into two meshes
        a = r.uniform(0, 6.283); R = 16+150*r.random()**.8; x, y = math.cos(a)*R, math.sin(a)*R; w, d, h = r.uniform(2.5, 6), r.uniform(2.5, 6), r.uniform(3, 9)+(R*.02)
        if y > 8 and abs(x-rv(y)[0]) < rv(y)[1]/2+3.4: continue
        tops.append((x, y, -16-R*.02+h, min(w, d))); z0 = -16-R*.02; b = len(V); V += [(x+sx*w/2, y+sy*d/2, z0+sz*h) for sx in (-1, 1) for sy in (-1, 1) for sz in (0, 1)]; F += [tuple(b+q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3))]; mi += [r.randrange(3)]*5
        for q in range(r.randrange(2, 7)):
            sd = r.randrange(4); u = r.uniform(-.35, .35); zz = z0+r.uniform(.3, .92)*h; ww = r.uniform(.25, .45); hh = r.uniform(.4, .7); e = .03; b = len(WV)
            if sd < 2: yy = y+(1 if sd else -1)*(d/2+e); cx = x+u*w; WV += [(cx-ww, yy, zz-hh), (cx+ww, yy, zz-hh), (cx+ww, yy, zz+hh), (cx-ww, yy, zz+hh)]
            else: xx = x+(1 if sd == 2 else -1)*(w/2+e); cy = y+u*d; WV += [(xx, cy-ww, zz-hh), (xx, cy+ww, zz-hh), (xx, cy+ww, zz+hh), (xx, cy-ww, zz+hh)]
            WF.append((b, b+1, b+2, b+3)); wmi.append(r.randrange(3))
    gd = M.simple("cground", srgb("#15182a"), 1.); lathe("cgr", [(0, -15.8), (60, -17.0), (190, -19.6)], gd, 64); lathe("chill", [(0, -.35), (7.9, -.35), (8.6, -5), (11, -11), (17, -16.4)], M.simple("chillm", srgb("#2b2838"), 1.), 24)
    o = mesh("city", V, F); [o.data.materials.append(m) for m in hs]; o.data.polygons.foreach_set("material_index", mi); o = mesh("citylights", WV, WF); [o.data.materials.append(m) for m in wm]; o.data.polygons.foreach_set("material_index", wmi); E["city"] = o; E["wave"] = []
    for m in wm:       # her light can sweep outwards over the town: radius input lights every window inside it
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); g_ = M.N(nt, 'ShaderNodeNewGeometry'); ln = M.N(nt, 'ShaderNodeVectorMath', operation='LENGTH'); nt.links.new(g_.outputs['Position'], ln.inputs[0]); mr = M.N(nt, 'ShaderNodeMapRange'); nt.links.new(ln.outputs['Value'], mr.inputs[0]); mr.inputs[1].default_value = 480.; mr.inputs[2].default_value = 500.; mr.inputs[3].default_value = b.inputs['Emission Strength'].default_value; mr.inputs[4].default_value = .0; nt.links.new(mr.outputs[0], b.inputs['Emission Strength']); E["wave"].append(mr)
    ys = np.linspace(12, 195, 90); Vr = []; [Vr.extend([(rv(y)[0]-rv(y)[1]/2, y, -15.72-.02*y), (rv(y)[0]+rv(y)[1]/2, y, -15.72-.02*y)]) for y in ys]; mesh("river", Vr, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(89)], water("riverw", "#0b2340", .55, .6))
    dm = protos("cdome", [dome(stone(k), g, 1., "cd") for k in ("ivory", "pink", "sand")]); [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name.startswith("cd_fin")]]; T = [q for q in tops if q[3] > 3.2]; T = [T[i] for i in nr.permutation(len(T))[:230]]; E["tops"] = [q for q in tops if q not in T]; scatter("cdomes", [q[:3] for q in T], dm, np.array([q[3]*.36 for q in T]), tilt=0, seed=4)
    sm = emis("street", "#ffb55e", 16); sm.cycles.emission_sampling = 'NONE'; sp_ = protos("stl", [lathe("st", [(0, -.16), (.16, 0), (0, .16)], sm, 8)]); P = [(rv(y)[0]+s*(rv(y)[1]/2+.7), y, -14.3-.02*y) for y in np.arange(13, 190, 2.6) for s in (-1, 1)]
    for R in (30, 44, 60, 80, 104, 132): P += [(math.cos(a)*R, math.sin(a)*R, -14.0-.02*R+nr.uniform(-.2, .2)) for a in np.arange(0, 6.283, 2.9/R)]
    hz_ = lambda R: float(np.interp(R, (8.6, 11, 17), (-5, -11, -16.4))); a = nr.uniform(0, 6.283, 150); R = nr.uniform(8.8, 16.5, 150); P += [(math.cos(x)*q, math.sin(x)*q, hz_(q)+.9) for x, q in zip(a[:60], R[:60])]      # lamps and trees on the palace hill
    cy = protos("hcy", [cypress(leafy("hlf", "#1c3a2a", "#3d6b45", .2))]); scatter("hcys", [(math.cos(x)*q, math.sin(x)*q, hz_(q)-.2) for x, q in zip(a[60:], R[60:])], cy, (.55, .95), tilt=.03, seed=9)
    P += [(x+s1*w*.42, y+s2*w*.42, z+.45) for x, y, z, w in tops if x*x+y*y < 70**2 and (x*7+y*3) % 3 < 1.1 for s1 in (-1, 1) for s2 in (-1, 1)]      # lamps on the roof corners
    scatter("streets", P, sp_, (.8, 1.5), tilt=0, seed=2); y = nr.uniform(14, 150, 170); scatter("rdiya", [(rv(q)[0]+nr.uniform(-.44, .44)*rv(q)[1], q, -15.6-.02*q) for q in y], sp_, (.45, .8), tilt=0, seed=6)
    for x, y, s in ((27, 36, 1.45), (-31, 40, 1.6), (33, 82, 2.2), (-30, 96, 2.3)):       # lit palaces on the river
        gateway(iv, pk, g, (x, y, -16.2-.02*y), math.degrees(0)-math.atan2(x, y), s); q = Vector((x, y, 0)).normalized()*(11*s); area("pfl", (x-q.x, y-q.y, -14), (x, y, -8+s*2), 3, 2200*s, "#ffbf7c")
    lp = protos("sl", [lantern(k=7.)]); n = 260; a = nr.uniform(0, 6.283, n); R = 9+70*nr.random(n)**1.2; E["sky"] = np.c_[np.cos(a)*R, np.sin(a)*R, nr.uniform(-12, 42, n)]; E["lan"] = scatter("lans", E["sky"], lp, (1.2, 2.3), tilt=.06, seed=3); dp = protos("dy", list(diya())[:1]); fp = protos("df", [bpy.data.objects["diyaflame"]] if "diyaflame" in bpy.data.objects else []); 
    t = np.linspace(-5, 5, 26); D = np.concatenate([np.c_[t, np.full(26, s*5.35), np.full(26, .98)] for s in (-1, 1)]+[np.c_[np.full(26, s*5.35), t, np.full(26, .98)] for s in (-1, 1)]); scatter("dbowl", D, dp, (1.3, 1.3), tilt=0); scatter("dflame", D, fp, (1.3, 1.5), tilt=0); 
    for p in ((-4.6, -4.6, 1.3), (4.6, -4.6, 1.3), (-4.6, 4.2, 1.3), (4.6, 4.2, 1.3), (0, -5, 1.2), (0, 5, 1.2)): point(p, 26, "#ff9f4d", .25, "diyal")
    E["luna"] = moon(); C = flower_protos(); scatter("gar", np.concatenate([garland((x-1, 5.18, .9), (x+1, 5.18, .9), .28, 34, None) for x in range(-4, 5, 2)]), C["gold"], (1.1, 1.4), tilt=1.5); night("#040a22", "#24387c", 1.1, True, "#7a4a5c"); sun((50, 0, 200), .95, "#9db8ff", 1.5); return E
# ------------------------------------------------------------------ 7. COLONNADE
def colonnade():
    iv, pk = stone("ivory"), stone("pink"); E = {"cur": []}; n = 10
    mesh("floor", [(-3, -16, 0), (3, -16, 0), (3, 16, 0), (-3, 16, 0)], [(0, 1, 2, 3)], stone("marble")); mesh("lawn", [(3, -30, -.3), (50, -30, -.3), (50, 30, -.3), (3, 30, -.3)], [(0, 1, 2, 3)], stone("grass")); [group(arcade(n, iv, pk, 2.6, 4.2, 1.9, 3.4, 2.0, .45, carved=.85), (sx*2.1, 0, 0), math.pi/2*sx*-1) for sx in (-1, 1)]; box("ceil", (0, 0, 4.4), (5.4, 27, .2), iv, 0)
    for i in range(n): box("rib", (0, (i-(n-1)/2)*2.6-1.3, 4.2), (4.4, .22, .3), iv, .03)
    shrine("nataraja", 2.1, (0, 12.6, 0), 0, iv, .95, .75, True, 90); [floral(2.5, (-3.28, (i-(n-1)/2)*2.6, .75), 90) for i in range(n)]
    box("inner", (-3.4, 0, 2.2), (.2, 28, 4.6), pk, 0)
    for i in range(n): c = curtain("cur", 1.9, 2.9, "#f6eee0"); c.location = (1.80, (i-(n-1)/2)*2.6, 3.15); c.rotation_euler[2] = math.pi/2; E["cur"].append(c)
    r = np.random.default_rng(4); m = 2200; bed("cg", np.c_[r.uniform(3.2, 7, m), r.uniform(-14, 14, m)], -.3, kinds=("red", "white", "gold"), h=.3); cy = protos("cy2", [cypress(leafy("cyleaf", "#1f3f1c", "#3f6a2a", .2))]); scatter("cys", [(8.5, y, -.3) for y in np.arange(-14, 15, 2.4)], cy, (.8, 1.1), tilt=.01); sky("citrus_orchard_puresky", 1.5, 90); sun((57, 0, 74), 6., "#ffd295", .8); haze((5.2, 27, 4.2), (0, 0, 2.12), .035, "#ffedd0", .5); return E
SETS = dict(haveli=lambda: haveli("bloom"), haveli0=lambda: haveli("drained"), lane=lane, garden=garden, lake=lake, forest=forest, roof=roof, colonnade=colonnade)
