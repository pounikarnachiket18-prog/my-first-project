"""Animated shots, rendered frame by frame and resumable. usage: film.py <outdir> <shots> w h spp step [first last]
step 1 = 30 fps, 2 = every second frame. A list "shot:frame,shot:frame" as <shots> renders single test frames."""
from base import *
import faulthandler; faulthandler.enable()
import time, world, yellow, smoke, detail, show, stills, choreo
from world import height, street, Kit, scatter
from stills import cam, fly, spray, z
sys.path.append(HERE)
from grade import grade
from PIL import Image
FPS = 30
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
DYE = [(.62, .17, .03), (.03, .06, .20), (.36, .03, .05), (.60, .52, .40), (.02, .20, .19), (.62, .33, .03), (.05, .05, .06), (.55, .08, .20), (.05, .15, .06), (.22, .24, .28), (.48, .04, .02), (.10, .22, .45), (.20, .05, .22), (.52, .12, .05)]   # saffron navy maroon cream teal mustard black pink green grey red blue plum rust
def vary(base):
    """Every copy in the crowd gets its own clothes colours (random per instance), and hair goes near-black."""
    done = set()
    for who, o in base.items():
        if who not in "M1 M2 M3 M4 M5 F1 F2 F3 F4 C1 C2 GM1 GF1".split(): continue
        for m in o.data.materials:
            k = m.name.split(".")[0].split("_", 1)[-1]; hair = k == "hair"
            if m.name in done or k not in "top cap capw band muf suit leh saf_m hair".split(): continue
            done.add(m.name); nt = m.node_tree; N = nt.nodes; L = nt.links; b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
            if not b: continue
            s = b.inputs["Base Color"]; h = N.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = s.default_value
            if s.is_linked: L.new(s.links[0].from_socket, h.inputs["Color"])
            L.new(h.outputs[0], s)
            if hair: h.inputs["Value"].default_value = .22; continue
            i = N.new("ShaderNodeObjectInfo")
            def rnd(f, add, lo, hi):
                a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = f; L.new(i.outputs["Random"], a.inputs[0])
                e = N.new("ShaderNodeMath"); e.operation = "MULTIPLY_ADD"; e.inputs[1].default_value = .618 + .07 * f; e.inputs[2].default_value = add; L.new(i.outputs["Object Index"], e.inputs[0]); L.new(e.outputs[0], a.inputs[2])
                c = N.new("ShaderNodeMath"); c.operation = "FRACT"; L.new(a.outputs[0], c.inputs[0]); r = N.new("ShaderNodeMapRange"); r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; L.new(c.outputs[0], r.inputs[0]); return r.outputs[0]
            j = len(done) * .377
            if k in ("suit", "band"): L.new(rnd(7.3, j, .46, .54), h.inputs["Hue"]); L.new(rnd(23.1, j, .6, 1.3), h.inputs["Value"]); continue
            # dye: the cloth's own light and dark, coloured from a winter palette
            im = next((n.image for n in N if n.type == "TEX_IMAGE" and n.image and n.image.colorspace_settings.name == "sRGB"), None); lum = .3
            if im:
                t = im.copy(); t.scale(32, 32); q = np.array(t.pixels[:]).reshape(-1, t.channels)[:, :3]; lum = float((q ** 2.2).mean()); bpy.data.images.remove(t)
            r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; E = r.color_ramp.elements
            while len(E) < len(DYE): E.new(.5)
            for n_, col in enumerate(DYE): E[n_].position = n_ / len(DYE); E[n_].color = (*col, 1)
            L.new(rnd(7.3, j, 0., .999), r.inputs[0]); h.inputs["Saturation"].default_value = .25; h.inputs["Value"].default_value = min(8., .85 / max(lum, .02))
            x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.clamp_result = True; x.inputs[0].default_value = 1.; L.new(h.outputs[0], x.inputs[6]); L.new(r.outputs[0], x.inputs[7]); L.new(x.outputs[2], s)
class Cast:
    """Instanced people whose shared meshes are rewritten each frame from baked motion clips."""
    def __init__(s): s.base = {}; s.clip = {}; s.live = []; s.n = 0
    def load(s):
        for p in (0, 1, 2, 3):
            with bpy.data.libraries.load(OUT + f"anim{p}.blend") as (a, b): b.objects = a.objects
            for o in b.objects: s.base[o.name.split(".")[0][2:]] = o
            f = np.load(OUT + f"anim{p}.npz"); s.clip.update({k: f[k] for k in f.files})
        vary(s.base)
    def put(s, who, clip, phase, rate, items, C, lift=0., loop=True, start=0., move=None):
        """items (x, y, heading, scale). rate: cycles per second, or for one-shot clips 1/duration from start."""
        s.n += 1; o = s.base[who]; me = o.data.copy(); t = bpy.data.objects.new("tmp", me); a = np.array(items, float); zz = height(a[:, 0], a[:, 1]) - .02 + lift
        q = scatter(f"L{s.n}_{who}", t, np.stack([a[:, 0], a[:, 1], zz], 1), a[:, 2], a[:, 3], C); bpy.data.objects.remove(t); q.children[0].pass_index = s.n; s.live.append(dict(me=me, A=s.clip[f"{who}_{clip}"], ph=phase, r=rate, loop=loop, st=start, a=a, o=q, mv=move, last=None, lift=lift))
    def update(s, t):
        for L in s.live:
            n = len(L["A"]); u = (L["ph"] + L["r"] * t) % 1 * n if L["loop"] else min(1., max(0., (t - L["st"]) * L["r"])) * (n - 1)
            if L["last"] is None or abs(u - L["last"]) > 1e-4: i = int(u) % n; j = (i + 1) % n if L["loop"] else min(n - 1, i + 1); f = u - int(u); L["me"].vertices.foreach_set("co", L["A"][i] * (1 - f) + L["A"][j] * f); L["me"].update(); L["last"] = u
            if L["mv"]:
                a = L["a"]; x, y, h = L["mv"](a, t); c, d = np.cos(h), np.sin(h); V = np.zeros((len(a), 4, 3)); zz = height(x, y) - .02 + L["lift"]
                for i, (p, q) in enumerate(((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))): V[:, i, 0] = x + a[:, 3] * (p * c - q * d); V[:, i, 1] = y + a[:, 3] * (p * d + q * c); V[:, i, 2] = zz
                L["o"].data.vertices.foreach_set("co", V.astype(np.float32).ravel()); L["o"].data.update()
def spread(cr, C, who, items, g, phases=3, **k):
    """Deals items out over (character, clip, rate) triples and phase offsets."""
    by = {}
    for it in items: w = who[int(g.integers(len(who)))]; by.setdefault((w, int(g.integers(phases))), []).append(it)
    for (w, p), v in by.items(): cr.put(w[0], w[1], p / phases + g.uniform(0, .2), w[2] * g.uniform(.92, 1.08), v, C, **k)
class Shot:
    """setup() builds what the shot needs in its own collection; at(t) poses everything for time t."""
def path(pts):
    T = np.array([p[0] for p in pts], float); P = np.array([p[1:] for p in pts], float); M_ = np.gradient(P, T, axis=0)
    def f(t):
        i = int(np.clip(np.searchsorted(T, t) - 1, 0, len(T) - 2)); h = T[i + 1] - T[i]; u = (t - T[i]) / h
        if u < 0: return P[0] + M_[0] * (t - T[0])
        if u > 1: return P[-1] + M_[-1] * (t - T[-1])
        return (2 * u ** 3 - 3 * u ** 2 + 1) * P[i] + (u ** 3 - 2 * u ** 2 + u) * h * M_[i] + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1] + (u ** 3 - u ** 2) * h * M_[i + 1]
    return f
def aim(pos, tgt, fov, focus=None, f=2.8, shake=0., t=0., roll=0.):
    s = bpy.context.scene; o = s.camera
    if o is None: cam((0, 0, 10), (0, 1, 10), 50); o = s.camera
    c = o.data; n = [sum(math.sin(t * w * (1 + .13 * i) + i * 2.1 + j) / (j + 1.4) for j, w in enumerate((7.3, 16.1, 31.7))) for i in range(5)]; p = Vector(pos) + Vector(n[:3]) * .035 * shake; d = Vector(tgt) - Vector(pos); L = d.length; d = d + Vector((n[3], n[4], n[2])) * .010 * shake * L
    o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y') @ Matrix.Rotation(roll + .006 * shake * n[1], 3, 'Z').to_quaternion(); c.angle = math.radians(fov); c.dof.use_dof = bool(focus)
    if focus: c.dof.focus_distance = max(.4, focus); c.dof.aperture_fstop = f
def clear(C):
    for o in list(C.objects): me = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(me) if isinstance(me, bpy.types.Mesh) and me.users == 0 else None)
class W:
    pass
# ------------------------------------------------------------------ shots
def s_show(w, C, g):
    """Inside the cheering crowd; the trio pulls up into the loop trailing the tricolour."""
    c0 = (1.2, -41.5); show.ground_props(C); P = []; cell = set(); it = []
    for _ in range(60000):
        y = -16 - 32 * g.random(); x = g.normal(0, 12)
        if math.hypot(x - c0[0], y - c0[1]) < 1.5 or (abs(x - c0[0]) < .50 * abs(y - c0[1]) and abs(y - c0[1]) < 2.6): continue
        q = (round(x / .62), round(y / .62)); 
        if q in cell: continue
        cell.add(q); it.append((q[0] * .62 + g.uniform(-.1, .1), q[1] * .62 + g.uniform(-.1, .1), math.pi - x * .006 + g.normal(0, .2), g.uniform(.95, 1.06)))
        if len(it) > 1050: break
    spread(w.cr, C, [("M1", "cheer", 1.1), ("M2", "cheer", 1.), ("M4", "cheer", 1.2), ("M5", "cheer", .95), ("F2", "clap", 2.), ("F3", "gaspm", .001), ("F4", "clap", 1.8), ("M3", "clap", 1.9), ("GM1", "clap", 1.7), ("F1", "clap", 2.1), ("C1", "cheer", 1.4), ("M2", "wave", .7), ("GF1", "clap", 1.9)], it, g, 2)
    mats = {q: smoke.mat(q) for q in smoke.COL}
    def at(t):
        T = coll("TRAILS") if "TRAILS" not in bpy.data.collections else bpy.data.collections["TRAILS"]; clear(T); tt = -.35 + t * .86; lp = np.array([0, 0, 0.])
        for nm, off, cc, tint in show.TRIO:
            f = show.member(off); p, v = show.frame(f, tt); a = show.lead(tt)[1]; show.orient(w.pl[nm], p, v, (0, -math.sin(a), math.cos(a))); lp += p / 3
            smoke.tube("tr_" + nm, lambda q, f=f: f(q) - show.frame(f, q)[1] * 4.6 - np.array([0, 0, .3]), tt, 6.5, cc, T, mats[cc], .04, .30, 3.0)
        lk = path([(0, .5, 0, z(0, 0) + 6.5), (1.2, .5, 0, z(0, 0) + 9), (3.6, .5, 0, z(0, 0) + 15)])(t); aim((c0[0], c0[1] + .25 * t, z(*c0) + 1.50 + .05 * t), lk, 56 - 3 * t, 5.5, 4., .7, t)
    return at
def _trio(w, t, P, life=5., t_on=-99., r1=2.2, drift=(1.2, .3, .25)):
    """P[name](t) -> (position, forward, up). Places the three planes and grows their smoke along the flown path."""
    T = bpy.data.collections["TRAILS"]; clear(T)
    for nm, off, cc, tint in show.TRIO:
        f = P[nm]; p, fw, up = f(t); show.orient(w.pl[nm], p, fw, up)
        def noz(q, f=f): a, b, c = f(q); return a - b * 4.6 - c * .3
        smoke.tube("tr_" + nm, noz, t, life, cc, T, smoke.mat(cc) if "smoke_" + cc not in bpy.data.materials else bpy.data.materials["smoke_" + cc], .035, .26, r1, drift, t_on=t_on)
def unit(v): return v / (np.linalg.norm(v) + 1e-9)
def s_form(w, C, g):
    """Air to air, wingtip to wingtip: line abreast tightens to a vic, then the whole formation rolls as one."""
    base = lambda t: np.array([0., -900 + 48. * t, 165 + 5 * math.sin(.7 * t)]); PATH = {}
    for nm, sd in (("YELLOW", 0), ("Y2", -1), ("Y3", 1)):
        def f(t, sd=sd, nm=nm):
            k = ss(.1, 1.5, t); r = 2 * math.pi * ss(1.65, 3.55, t); off = np.array([sd * (11.5 - 3.3 * k), -abs(sd) * (1.5 + 6.0 * k) , .35 * math.sin(2.1 * t + sd * 1.7) + abs(sd) * -.6]); c, s_ = math.cos(r), math.sin(r); q = lambda v: np.array([v[0] * c + v[2] * s_, v[1], -v[0] * s_ + v[2] * c])
            return base(t) + q(off), unit(np.array([.012 * math.sin(3 * t + sd), 1., .02 * math.cos(1.9 * t + sd * 2)])), q(unit(np.array([.05 * math.sin(2.3 * t + 2 * sd) - sd * .10 * math.sin(math.pi * min(1, max(0, t / 1.5))), 0, 1.])))
        PATH[nm] = f
    def at(t):
        _trio(w, t, PATH, 4.2, r1=2.0); b = base(t); a = -1.12 + .20 * t; R = 31 - .8 * t; aim(b + np.array([R * math.sin(a), R * math.cos(a) - 3, 7.5 - 2.6 * t]), b + np.array([0, -3.5, .2]), 56, None, 4, 1., t, .05 * math.sin(1.3 * t))
    return at
def s_cross(w, C, g):
    """Low pass straight over the crowd in a vic, then the break: left, right and straight up, three colours fanning out."""
    show.ground_props(C); z0 = z(0, 0); it = []; cell = set()
    for _ in range(40000):
        y = -16 - 26 * g.random(); x = g.normal(0, 13); q = (round(x / .64), round(y / .64))
        if q in cell or math.hypot(x - 1, y + 45) < 2.: continue
        cell.add(q); it.append((q[0] * .64 + g.uniform(-.1, .1), q[1] * .64 + g.uniform(-.1, .1), math.pi - x * .006 + g.normal(0, .2), g.uniform(.95, 1.06)))
        if len(it) > 760: break
    spread(w.cr, C, [("M1", "cheer", 1.1), ("M2", "cheer", 1.), ("M4", "cheer", 1.2), ("M5", "cheer", .95), ("F2", "clap", 2.), ("F4", "clap", 1.8), ("M3", "clap", 1.9), ("GM1", "clap", 1.7), ("C2", "cheer", 1.4), ("M2", "wave", .7)], it, g, 2); PATH = {}
    for nm, sd in (("YELLOW", 0), ("Y2", -1), ("Y3", 1)):
        def raw(t, sd=sd):
            tb = 1.15; u = max(0., t - tb); y = 104 - 50 * min(t, tb); R = 34.; 
            if sd == 0: a = 50 * u / R; a = min(a, 1.45); ex = max(0, 50 * u - R * 1.45); return np.array([0, y - R * math.sin(a) - ex * math.cos(1.45), z0 + 26 + R * (1 - math.cos(a)) + ex * math.sin(1.45)])
            a = 50 * u / 46.; a = min(a, 1.5); return np.array([sd * (10.5 + 46 * (1 - math.cos(a)) * .92), y + 7.0 - 46 * math.sin(a), z0 + 26 - .5 + 22 * (1 - math.cos(a)) + 3 * u])
        def f(t, sd=sd, raw=raw):
            p = raw(t); fw = unit(raw(t + .05) - raw(t - .05)); k = ss(.85, 1.35, t)
            if sd == 0: b = 2 * math.pi * ss(1.9, 3.3, t); up = np.array([0, 1., 1.]) if t > 1.2 else np.array([0, 0, 1.]); up = unit(np.cross(np.array([-1., 0, 0]), fw) * -1); up = up if up[2] > -.2 or t > 1.2 else -up; sdv = np.cross(fw, up); return p, fw, up * math.cos(b) + sdv * math.sin(b)
            return p, fw, unit(np.array([sd * math.sin(1.25 * k), 0, math.cos(1.25 * k)]))
        PATH[nm] = f
    def at(t):
        _trio(w, t, PATH, 5.5, r1=2.6); k = ss(.9, 2.2, t); aim((1.0, -45.0, z0 + 1.62), (0, 50 - 30 * k, z0 + 15 + 32 * k), 54 + 18 * k, None, 4, .5 + 1.1 * ss(.9, 1.3, t) * (1 - ss(1.8, 2.8, t)), t)
    return at
def s_spin(w, C, g):
    """Long lens from the ground: the middle plane snaps into a flat spin, spiral smoke unwinding above it."""
    sm = smoke.mat("white"); f = lambda t: show.spin_path(t) * np.array([.62, .62, 1.]) + np.array([0, 0, 26.])
    def at(t):
        T = bpy.data.collections["TRAILS"]; clear(T); tt = t + .7; p = f(tt); fw = (f(tt + .02) - f(tt - .02)); a = 3.7 * tt + .6 * tt * tt; h = np.array([math.cos(a), math.sin(a), -.42 + .16 * math.sin(5 * tt)]); b = .62 * math.sin(4.3 * tt) + .35; up = np.array([-math.sin(a) * math.sin(b), math.cos(a) * math.sin(b), math.cos(b)]); show.orient(w.pl["YELLOW"], p, h, up)
        smoke.tube("tr_s", lambda q: f(q) + np.array([0, 0, .5]), tt, 4.6, "white", T, sm, .035, .30, 2.6, (1.0, .3, 1.6), t_on=-3.4)
        lag = f(tt - .10); aim((14, -34, z(14, -34) + 1.7), lag + np.array([0, 0, 1.6]), 14.5 - 1.2 * t, None, 4, 1.6, t, .05 * math.sin(2 * t))
    return at
def s_chute(w, C, g):
    """The pilot hangs under a tricolour canopy, eyes on his plane falling away and levelling out below."""
    p0 = np.array([2., 1500., 210.]); K = Kit("CHUTE", C); n = 28; rows = 14; cols = (("saffron", (.95, .26, .02)), ("white", (.86, .87, .88)), ("green", (.02, .33, .07)))
    ms = {}
    for nm, c in cols: k = M("can_" + nm, c, .75, Sheen_Weight=.3); k.set("Emission Color", (*c, 1)); k.set("Emission Strength", .10); ms[nm] = k.m
    H = 6.3; R = 3.7; L = []
    for i in range(n):
        B = Batch(f"can{i}", ms[cols[i * 3 // n][0]] if False else ms[cols[(i // 2) % 3][0]], C); V = []; F = []
        for j in range(rows + 1):
            e = math.pi / 2 * (1 - j / rows * .93) ; 
            for q in range(7): u = q / 6; a = 2 * math.pi * (i + u) / n; bl = 1 + .045 * math.sin(math.pi * u) * (j / rows); r = R * math.cos(e) * bl; V.append((r * math.cos(a), r * math.sin(a), H + 2.3 * math.sin(e) * bl))
        for j in range(rows):
            for q in range(6): b = j * 7 + q; F.append((b, b + 7, b + 8, b + 1))
        B.add(V, F); L.append(B.done()); a = 2 * math.pi * i / n; e = math.pi / 2 * .07; s_ = 1 if math.cos(a) > 0 else -1; K["rope"].path([(R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), H + 2.3 * math.sin(e)), (s_ * .30, .02, 2.25)], .006, 4)
    for s_ in (1, -1): K["dark"].path([(s_ * .30, .02, 2.25), (s_ * .21, -.02, 1.95), (s_ * .15, -.03, 1.50)], .016, 5)
    o = K.finish(); root = empty("CH_root", C)
    for q in L + [x for x in C.objects if x.name.startswith("CHUTE")]: q.parent = root
    k = w.cr.base["P1"]; me = k.data.copy(); pil = bpy.data.objects.new("PILOT", me); C.objects.link(pil); pil.parent = root; A_ = w.cr.clip["P1_chute"]; pf = path([(-.5, 8, 1528, 191), (1.2, 9, 1553, 181), (2.4, 12, 1588, 177), (4, 17, 1648, 177)])
    def at(t):
        u = (t * .45) % 1 * len(A_); i = int(u); f = u - i; me.vertices.foreach_set("co", A_[i] * (1 - f) + A_[(i + 1) % len(A_)] * f); me.update()
        root.location = p0 + np.array([.5 * math.sin(1.3 * t), 0, -2.6 * t]); root.rotation_euler = (.10 * math.sin(1.5 * t + .6), .11 * math.sin(1.25 * t), math.pi + .22 * math.sin(.5 * t)); p = pf(t); v = pf(t + .02) - pf(t - .02); b = 1.15 * (1 - ss(.0, 1.7, t)); show.orient(w.pl["YELLOW"], p, v, (math.sin(b), 0, math.cos(b)))
        q = np.array(root.location); aim(q + np.array([-4.2 - .5 * t, -11.8 + .7 * t, 8.6 - .5 * t]), q + np.array([.9, 0, 4.1 - .5 * t]), 60, 13, 5.6, .8, t)
    return at
def s_roof(w, C, g):
    """Chasing the empty plane down over the rooftops into the valley."""
    pf = path([(0, 1, 2395, 26), (1, 3.5, 2433, 17.5), (2, 5.5, 2472, 13.5), (3, 3.5, 2512, 12.6), (4, 1, 2550, 13)])
    def at(t):
        p = pf(t); v = pf(t + .03) - pf(t - .03); b = .28 * math.sin(2.4 * t + .5); p = p + np.array([0, 0, z(p[0], p[1])]); show.orient(w.pl["YELLOW"], p, v, (math.sin(b), 0, math.cos(b)))
        q = pf(t - .33); aim((q[0] - 2.2 + .6 * math.sin(t), q[1] - 5.5, z(q[0], q[1]) + q[2] + 2.6), (p[0], p[1] + 14, p[2] - 3.2), 64, None, 4, 1.3, t, -.35 * b)
    return at
def s_bazaar(w, C, g):
    """Backing away in front of the fleeing crowd as the plane threads the street towards us."""
    cy = 2634; it = []; mv = lambda v: (lambda a, t: (lambda y: (street(y) + a[:, 0], y, a[:, 2] + 0 * y))(a[:, 1] + v * t))
    def lane(n, y0, L):
        P = []
        while len(P) < n:
            x, y = g.uniform(-2.9, 2.9), y0 - L * g.random() ** 1.1
            if all((x - a) ** 2 + ((y - b) * .8) ** 2 < 1 / .9 and False or (x - a) ** 2 + (y - b) ** 2 > .75 for a, b in P): P.append((x, y))
        return P
    for x, y in lane(58, cy - 4.2, 42): it.append((x, y, math.pi + g.normal(0, .10), g.uniform(.95, 1.05)))
    who = [("M1", "run"), ("F1", "run"), ("M2", "run"), ("M3", "panic"), ("F2", "run"), ("M4", "run"), ("F3", "run"), ("F4", "panic"), ("M5", "run"), ("C1", "run"), ("C2", "panic"), ("M4", "panic")]; by = {}
    for i, q in enumerate(it): by.setdefault((i % len(who), int(g.integers(2))), []).append(q)
    for (i, p), v in by.items(): r = g.uniform(1.45, 1.7); w.cr.put(who[i][0], who[i][1], g.random(), r, v, C, move=mv(r * 2.0))
    sd = [("C1", "ducks"), ("M2", "ducks"), ("C2", "ducks")]
    for i in range(12): yy = cy - 2 - i * 2.6; k = 1 if i % 2 else -1; w.cr.put(*sd[i % 3], 0, 1.4, [(float(street(yy)) + k * g.uniform(3.3, 3.9), yy, k * 1.2, 1.)], C, loop=False, start=.2 + .13 * i)
    pf = lambda t: 2596 + 21 * t
    def at(t):
        y = pf(t); x = float(street(y)); d = float(street(y + 2) - street(y - 2)) / 4; fly(w.pl["YELLOW"], (x * .8, y, z(x, y) + 10.2 - 1.2 * math.sin(1.2 * t)), 0, 1.5, -8 * math.sin(2 * t + .3)) if False else show.orient(w.pl["YELLOW"], (x * .8, y, z(x, y) + 9.6 - .8 * math.sin(1.1 * t)), (d * .8, 1, .02), (.22 * math.sin(2.1 * t + .4), 0, 1))
        c = cy + 3.1 * t; cx = float(street(c)); ty = c - 20; aim((cx + .35, c, z(cx, c) + 1.0), (float(street(ty)) * .8 + .2 * cx, ty, z(0, ty) + 3.3 + 1.6 * ss(.4, 2.2, t)), 54, 5., 3.4, 2.2, t)
    return at
def s_temple(w, C, g):
    """Orbiting the spire: a gust flips the plane onto one wing at the last instant."""
    pf = path([(0, 20.5, 2833, 14.5), (.8, 20, 2851, 14.6), (1.35, 16.3, 2863.5, 15.0), (1.9, 11.4, 2877, 16.0), (2.7, 6, 2897, 18)]); z0 = z(20, 2878)
    def at(t):
        p = pf(t); v = pf(t + .03) - pf(t - .03); b = -1.02 * ss(.6, 1.25, t) + .55 * ss(1.95, 2.8, t); show.orient(w.pl["YELLOW"], p + np.array([0, 0, z0]), v, (math.sin(b), 0, math.cos(b)))
        a = -2.02 - .20 * t; aim((22 + 41 * math.cos(a), 2878 + 47 * math.sin(a), z0 + 15.5 + .8 * t), (18.6 - .8 * t, 2876, z0 + 13.6), 44, None, 4, .9 + 1.2 * ss(1, 1.6, t) * (1 - ss(1.8, 2.7, t)), t)
    return at
def _wed(w, C, g):
    import wedding
    if not bpy.data.objects.get("WEDSET"): wedding.build(C, Kit)
    return wedding, wedding.Y0
def party(w, C, g, Y, st):
    """Stage guests react one after another; the ones on the snow keep their winter coats."""
    w.cr.put("PND", "pray", 0, 1.7, [(-1.75, Y + .95, .60, 1.)], C, .62, False, st); w.cr.put("GF1", "gaspm", 0, 2., [(1.75, Y + .85, -.70, 1.)], C, .62, False, st + .10); w.cr.put("M5", "gasp", 0, 2., [(2.45, Y + .25, -.95, 1.)], C, .62, False, st + .2); w.cr.put("F4", "gaspm", 0, 2., [(-2.45, Y + .3, .95, 1.)], C, .62, False, st + .18); w.cr.put("C1", "ducks", 0, 1.8, [(-1.45, Y - .75, 1.25, 1.)], C, .62, False, st + .3); w.cr.put("F1", "gaspm", 0, 1.8, [(2.65, Y + 1.35, -.6, 1.)], C, .62, False, st + .05); w.cr.put("GM1", "gaspc", 0, 1.8, [(-2.75, Y + 1.35, .6, 1.)], C, .62, False, st + .22)
    ks = [("F2", "gaspm"), ("F3", "gaspm"), ("M5", "gasp"), ("GM1", "gaspc"), ("GF1", "gaspm"), ("M2", "ducks"), ("F1", "gaspm"), ("F4", "gaspm")]; P = []; by = {}; n = 0
    while len(P) < 60 and n < 9000:
        n += 1; x = g.uniform(-9, 9); y = Y + g.uniform(-13, 8)
        if (abs(x) < 3.9 and y > Y - 4.2) or abs(x) < 1.6 or math.hypot(x + 7.4, y - Y - 3.6) < 2.1 or (7.1 < x < 9 and abs(y - Y + 2) < 3) or (1.8 < abs(x) < 4.2 and Y - 10.5 < y < Y - 5.6) or any((x - a) ** 2 + (y - b) ** 2 < .42 for a, b in P): continue
        P.append((x, y)); by.setdefault((int(g.integers(len(ks))), int(g.integers(2))), []).append((x, y, math.atan2(-x, y - Y + .001) + g.normal(0, .4), g.uniform(.96, 1.05)))
    for (i, p), v in by.items(): w.cr.put(*ks[i], 0, g.uniform(1.6, 2.3), v, C, 0., False, st + .28 * p + .1 * g.random())
def petals(C, Y, g, n=700):
    """Rose petals: rest on the stage until the wash hits, then burst up and swirl."""
    z0 = z(0, Y); V = np.array([(-.5, -.35, 0), (.5, -.35, .12), (.55, .35, 0), (-.45, .4, .14)]); S = []
    for i, m in enumerate(("rose", "pinkf", "marigold")):
        P = np.stack([g.normal(0, 1.9, n), Y + g.normal(.6, 1.6, n), z0 + .68 + 2.6 * g.random(n) ** 1.5], 1); vv = np.stack([g.normal(0, 1.5, n), 2.2 + g.normal(0, 1.4, n), 1.5 + 2.6 * g.random(n)], 1); w_ = g.normal(0, 5, (n, 3)); a = g.uniform(0, 6.3, (n, 3)); sz = g.uniform(.022, .038, n); me = bpy.data.meshes.new(f"PT{i}"); me.from_pydata([(0, 0, 0)] * (4 * n), [], np.arange(4 * n).reshape(-1, 4).tolist()); me.materials.append(world.mt(m)); o = bpy.data.objects.new(f"PT{i}", me); C.objects.link(o); S.append((P, vv, w_, a, sz, me))
    def at(t, hit):
        for P, vv, w_, a, sz, me in S:
            u = t - hit; q = max(0., u); D = (1 - math.exp(-1.6 * q)) / 1.6; p = P + vv * D - np.array([0, 0, .45]) * q * q * .5 + .10 * np.sin(a * 3 + 5 * t) * min(1., .3 + q) - np.array([0, 0, .5]) * min(u, 0); r = a + w_ * (t * .25 + D); c, s_ = np.cos(r), np.sin(r); X = V[None] * sz[:, None, None]
            y = X[..., 1] * c[:, :1] - X[..., 2] * s_[:, :1]; zz = X[..., 1] * s_[:, :1] + X[..., 2] * c[:, :1]; x = X[..., 0]; x, zz = x * c[:, 1:2] + zz * s_[:, 1:2], -x * s_[:, 1:2] + zz * c[:, 1:2]; x, y = x * c[:, 2:] - y * s_[:, 2:], x * s_[:, 2:] + y * c[:, 2:]
            me.vertices.foreach_set("co", (np.stack([x, y, zz], -1) + p[:, None]).astype(np.float32).ravel()); me.update()
    return at
def s_wedA(w, C, g):
    """Before: smiles and marigolds, the couple about to exchange garlands; a yellow speck grows in the sky behind."""
    wd, Y = _wed(w, C, g); w.cr.put("GRS", "give", 0, .55, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, .1); w.cr.put("BRS", "give", 0, .55, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, .3); party(w, C, g, Y, 9.); pt = petals(C, Y, g, 160)
    def at(t):
        pt(t, 9.); show.orient(w.pl["YELLOW"], (2.6, Y + 175 - 42 * t, z(0, Y) + 27 - 5 * t), (0, -1, -.1), (.15 * math.sin(3 * t), 0, 1)); aim((.42 - .22 * t, Y - 3.3 + .25 * t, z(0, Y) + 1.95), (0, Y + .3, z(0, Y) + 2.12), 45, 3.2, 3., .35, t)
    return at
def s_wedB(w, C, g):
    """The plane tears over the flower arch: garlands stop in mid-air, everybody looks up."""
    wd, Y = _wed(w, C, g); w.cr.put("GRM", "varm", 0, 2.2, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, .42); w.cr.put("BRD", "varm", 0, 2.4, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, .36); party(w, C, g, Y, .4); pt = petals(C, Y, g)
    def at(t):
        y = Y + 27 - 34 * t if False else Y - 19 + 25 * t; show.orient(w.pl["YELLOW"], (.5 + .3 * t, y, z(0, Y) + 9.0 + .25 * t), (.03, 1, .02), (-.18 + .30 * t, 0, 1)); pt(t, .72); k = ss(.25, .9, t); aim((.18, Y - 3.35, z(0, Y) + 1.20), (.04, Y + .4, z(0, Y) + 2.35 + 1.05 * k), 58 + 8 * k, 3.4, 3.2, .4 + 2.6 * ss(.5, .8, t) * (1 - ss(1., 2.1, t)), t)
    return at
def s_wedC(w, C, g):
    """Pandit ji and the guests: hands fall from prayer to cheeks as the shadow crosses."""
    wd, Y = _wed(w, C, g); w.cr.put("GRM", "varm", 0, 90, [(-.50, Y, math.pi / 2, 1.)], C, .62, False, -1); w.cr.put("BRD", "varm", 0, 90, [(.50, Y, -math.pi / 2, 1.06)], C, .62, False, -1); party(w, C, g, Y, .25); pt = petals(C, Y, g)
    def at(t): pt(t, -.15); show.orient(w.pl["YELLOW"], (.5, Y - 14 + 24 * t, z(0, Y) + 9.6), (0, 1, .02), (.1, 0, 1)); aim((-.55 - .15 * t, Y - 1.55 + .2 * t, z(0, Y) + 2.02), (-1.95, Y + 1.0, z(0, Y) + 2.10), 46, 2.9, 3.4, .7, t)
    return at
def s_school(w, C, g):
    """Child's-eye height: the plane sweeps over the playground and the children drop to the snow."""
    ks = [("C1", "ducks"), ("C2", "ducks"), ("M2", "ducks")]
    for i in range(15): x, y = 25 + g.uniform(-6, 5), 4000 + g.uniform(-8, 11); w.cr.put(*ks[i % 2], 0, 1.9, [(x, y, g.uniform(-.9, .9), g.uniform(.88, 1.08))], C, loop=False, start=.30 + .06 * (y - 3992) / 2)
    for i in range(9): x, y, h = 25 + g.uniform(-6, 5), 4000 + g.uniform(-6, 9), g.uniform(-1.2, 1.2) - math.pi / 2; r = g.uniform(1.5, 1.75); w.cr.put("C1" if i % 2 else "C2", "run" if i % 3 else "panic" if i % 2 == 0 else "run", g.random(), r, [(x, y, h, g.uniform(.88, 1.05))], C, move=(lambda v: lambda a, t: (a[:, 0] + np.sin(a[:, 2]) * v * t, a[:, 1] - np.cos(a[:, 2]) * v * t, a[:, 2]))(r * 1.7))
    w.cr.put("F1", "gaspm", 0, 2.2, [(22.4, 3993.4, 2.5, 1.)], C, loop=False, start=.35)
    def at(t): z0 = z(24, 4001); show.orient(w.pl["YELLOW"], (22.4 + 1.6 * t, 3974 + 24 * t, z0 + 8.9 + .5 * t), (.07, 1, .03), (.18 - .1 * t, 0, 1)); aim((19 - .1 * t, 3986.5, z0 + .95), (26.6, 4001, z0 + 3.0 + 1.9 * ss(.2, 1.4, t)), 60, 9, 2.8, .5 + 1.6 * ss(.4, .7, t) * (1 - ss(1., 2.2, t)), t)
    return at
def s_land(w, C, g):
    """Low in the snow: the empty plane touches down, slews and slides to a stop right in front of the lens."""
    k = M("spray2", (.93, .95, .98), 1., Specular_IOR_Level=0.); k.set("Emission Color", (.80, .88, 1, 1)); k.set("Emission Strength", .10); lw = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; q = k.noise(1.7, 6, k.pos(), .62); k.link(k.math('MULTIPLY', mapr(k, k.math('ADD', lw, k.math('MULTIPLY', k.math('SUBTRACT', q, .5), 1.3)), .85, .30), .26), k.b.inputs["Alpha"])
    B = Batch("puff2", k.m, C); B.ball((0, 0, 0), .5, 16, 10); b = B.done(); C.objects.unlink(b); n = 320; N = 2600; B = Batch("clod2", stills.mt_snow(), C); B.ball((0, 0, 0), .5, 6, 4); cl = B.done(); C.objects.unlink(cl); tb = np.sort(g.uniform(.45, 3.3, n)); tc = g.uniform(.45, 3.1, N); s1 = g.choice((-1, 1), n); s2 = g.choice((-1, 1), N); r1 = g.normal(0, 1, (n, 3)); r2 = g.normal(0, 1, (N, 3)); szc = g.uniform(.008, .042, N)
    T1 = 3.4; Y0, V = 4851.5, 25.
    def ypos(t): u = np.clip(np.asarray(t, float), None, T1); return Y0 + V * (u - np.where(u > .45, (u - .45) ** 2 / (2 * (T1 - .45)), 0)) + .0
    def speed(t): return V * np.clip(1 - (np.asarray(t, float) - .45) / (T1 - .45), 0, 1)
    end = float(ypos(T1)); w.stop = end
    kids = {}
    def at(t):
        y = float(ypos(t)); x = 1.3 - .4 * t / T1; zz = z(x, y); sp = float(speed(t)); hop = 1.6 * (1 - ss(-.3, .42, t)) + .28 * abs(math.sin(5.2 * (t - .45))) * math.exp(-2.6 * max(0, t - .45)) * (t > .45); yaw = 10 * ss(1.2, 3., t); fly(w.pl["YELLOW"], (x, y, zz + 1.22 + hop), yaw, 3.0 * (1 - ss(.4, 1.5, t)) + .8 * math.sin(9 * t) * sp / V, 3.5 * math.sin(3.4 * t) * sp / V)
        for nm in ("SPRAY2", "CLODS2"):
            for o in [o for o in C.objects if o.name.startswith(nm)]: me = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(me) if me.users == 0 else None)
        a = t - tb; m = (a > 0) & (a < 2.6)
        if m.any(): a_ = a[m]; vs = speed(tb[m]) / V; by = ypos(tb[m]); P = np.stack([1.2 + s1[m] * (.95 + (.5 + .5 * abs(r1[m, 0])) * vs * (1 - np.exp(-2 * a_)) * 1.6), by + 5 * vs * (1 - np.exp(-2.5 * a_)) + .15 * r1[m, 1], zz + .1 + vs * (1.5 * abs(r1[m, 2]) + .3) * (1 - np.exp(-3 * a_)) * np.clip(1.25 - .35 * a_, 0, 1)], 1); scatter("SPRAY2", b, P, r1[m, 0] * 3, (.3 + 1.7 * (1 - np.exp(-2.2 * a_))) * np.clip(1.5 * (2.6 - a_), 0, 1) * (.35 + .65 * vs), C)
        a = t - tc; vs = speed(tc) / V; h = (1.5 + 2.6 * abs(r2[:, 2])) * vs * a - 4.9 * a * a; m = (a > 0) & (h > 0)
        if m.any(): P = np.stack([1.2 + s2[m] * (.95 + a[m] * vs[m] * (1.2 + 1.6 * abs(r2[m, 0]))), ypos(tc[m]) + a[m] * vs[m] * (9 + 4 * r2[m, 1]), zz + h[m]], 1); scatter("CLODS2", cl, P, r2[m, 0] * 3, szc[m], C)
        c = (-2.2, end + 7.2, z(-2, end + 7.2) + .55); aim(c, (x * .8, y - .5, zz + 1.7 + .3 * hop), 30 + 22 * ss(.8, 3., t), math.dist(c[:2], (x, y)) - 1, 2.8, .3 + 1.4 * sp / V * ss(.4, .6, t), t)
    return at
# ------------------------------------------------------------------ action close-ups: cameras bolted to, or skimming past, the plane
def pose(w, p, fw, up, nm="YELLOW", spin=0.):
    show.orient(w.pl[nm], p, fw, up); pr = bpy.data.objects[nm + "_prop"]; pr.rotation_euler = (spin, 0, 0); return np.array(w.pl[nm].rotation_quaternion.to_matrix()), np.array(p, float)
def blurred(w, t, f, names=("YELLOW",), sh=.5, more=()):
    """Keys plane, propeller and camera one frame either side of t, so that Cycles streaks whatever really moves against the lens."""
    sc = bpy.context.scene; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = sh; _T[0] = t; obs = [w.pl[n] for n in names] + [bpy.data.objects[n + "_prop"] for n in names] + list(more)
    for k, dt in ((0, -1 / FPS), (2, 1 / FPS), (1, 0.)):
        f(t + dt, .62 * dt * FPS + 1.9 * t * FPS)
        for o in obs + [sc.camera]:
            q = "rotation_quaternion" if o.rotation_mode == 'QUATERNION' else "rotation_euler"
            if k and q == "rotation_quaternion" and o.name in last and last[o.name].dot(o.rotation_quaternion) < 0: o.rotation_quaternion.negate()
            if q == "rotation_quaternion" and k == 0: last[o.name] = o.rotation_quaternion.copy()
            o.keyframe_insert("location", frame=k); o.keyframe_insert(q, frame=k)
    sc.frame_set(1)
last = {}
def unblur(w):
    sc = bpy.context.scene; sc.render.use_motion_blur = False
    for o in [x for n in w.pl for x in (w.pl[n], bpy.data.objects[n + "_prop"])] + [sc.camera]: o and o.animation_data_clear()
_T = [0.]
def rig(R, p, c, tg, fov, foc=None, fs=5.6, sh=.6, t=0., roll=0., upm=1.):
    """Camera given in the plane's own frame; upm 1 = banks with the plane, 0 = level with the horizon."""
    a, b = p + R @ np.array(c, float), p + R @ np.array(tg, float); t = _T[0]; n = np.array([math.sin(t * 41 + i * 2) + .6 * math.sin(t * 67 + i) for i in range(3)]) * .007 * sh; aim(a + n, b + n * .3, fov, foc, fs, 0., t); o = bpy.context.scene.camera; d = Vector(b - a).normalized(); u = Vector(R[:, 2] * upm + np.array([0, 0, 1.]) * (1 - upm)); u = (u - d * u.dot(d)).normalized(); r = d.cross(u); o.rotation_quaternion = (Matrix((r, u, -d)).transposed().to_quaternion() @ Matrix.Rotation(roll, 3, 'Z').to_quaternion())
def trails(w, t, F, names, life=3.6, r1=1.8):
    T = bpy.data.collections["TRAILS"]; clear(T)
    for nm, off, cc, tint in show.TRIO:
        if nm in names: smoke.tube("tr_" + nm, (lambda f: lambda q: (lambda a: a[0] - unit(a[1]) * 4.9 - unit(a[2]) * .4)(f(q)))(F[nm]), t, life, cc, T, bpy.data.materials.get("smoke_" + cc) or smoke.mat(cc), .03, .20, r1)
def s_cwing(w, C, g):
    """On the lead plane's wing strut: the pilot at work, his wingman tucked in tight behind him."""
    F = {}
    for nm, off in (("YELLOW", (0, 0, 0)), ("Y2", (9.5, -7.5, -.6)), ("Y3", (-9.5, -8.5, .3))): F[nm] = lambda t, off=off, k=off[0]: (np.array([0, -860 + 48. * t, 168.]) + np.array(off) + np.array([.15 * math.sin(2.2 * t + k), 0, .3 * math.sin(1.7 * t + k)]), np.array([.01, 1., .015]), np.array([.10 * math.sin(1.9 * t + .3 * k) + .16, 0, 1.]))
    def at(t):
        trails(w, t, F, ("YELLOW", "Y2", "Y3"))
        def f(q, sp):
            for n in ("Y2", "Y3"): pose(w, *F[n](q), n, sp)
            R, p = pose(w, *F["YELLOW"](q), "YELLOW", sp); rig(R, p, (5.6 - .5 * q, 3.7 - .1 * q, .55), (.15, -.1, .05), 50, None, 5, .7, q, 0, .7)
        blurred(w, t, f, ("YELLOW", "Y2", "Y3"))
    return at
def s_cprop(w, C, g):
    """Nose to nose: the engine coughs black smoke, the propeller stutters, the whole airframe shudders."""
    k = lambda t: ss(.35, .6, t); base = lambda t: np.array([0, -40 + 40. * t, z(0, 0) + 120 - 6 * k(t) * t]); F = lambda t: (base(t), np.array([.05 * k(t) * math.sin(17 * t), 1., .05 - .14 * k(t)]), np.array([k(t) * (.10 * math.sin(23 * t) - .50 * ss(.7, 1.5, t)), 0, 1.])); ex = lambda s_: (lambda q: (lambda a: a[0] + unit(a[1]) * (1.45 if s_ < 0 else 1.2) + unit(a[2]) * (-.45 if s_ < 0 else .30) + np.array([s_ * .40 if s_ < 0 else -.1, 0, 0]))(F(q)))
    smoke.COL["dark"] = (.035, .033, .032)
    def at(t):
        T = bpy.data.collections["TRAILS"]; trails(w, t, {"YELLOW": F}, ("YELLOW",)); m = bpy.data.materials.get("smoke_dark") or smoke.mat("dark")
        if t > .42: [smoke.tube(f"dk{s_}", ex(s_), t, .7, "dark", T, m, .006, .11, 1.15, (-1.6 if s_ < 0 else -.3, .2, .5 if s_ < 0 else 2.4), t_on=.36) for s_ in (-1, 1)]
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp * (1 - .55 * k(q) * (.5 + .5 * math.sin(26 * q)))); rig(R, p, (5.6 - .6 * q, 2.6 - .2 * q, -.10), (1.15, .1, .0), 50, None, 5, 1. + 3 * k(q), q, 0, .6)
        blurred(w, t, f)
    return at
def s_cwhirl(w, C, g):
    """Bolted to the wingtip: the plane stays locked in frame while sky, peaks and airfield whirl round it."""
    def F(t): a = 2.6 * t + 1.1 * t * t; b = .75 + .25 * math.sin(3 * t); return np.array([4 * math.cos(a), 60 + 4 * math.sin(a), z(0, 60) + 120 - 20 * t]), np.array([math.cos(a), math.sin(a), -.55]), np.array([-math.sin(a) * math.sin(b), math.cos(a) * math.sin(b), math.cos(b)])
    def at(t):
        trails(w, t, {"YELLOW": F}, ("YELLOW",), 3., 1.5)
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); rig(R, p, (4.3, 4.6, 1.5), (.1, -.1, -.1), 56, None, 5, 2.2, q, .08 * math.sin(9 * q))
        blurred(w, t, f)
    return at
def s_cempty(w, C, g):
    """Slow push to the cockpit: harness gone, seat empty, and the plane still flying."""
    F = lambda t: (np.array([1., 2240 + 40. * t, z(1, 2260) + 58 - 2 * t]), np.array([.0, 1., -.04]), np.array([.16 * math.sin(1.7 * t), 0, 1.]))
    def at(t):
        clear(bpy.data.collections["TRAILS"])
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); rig(R, p, (1.75 - .35 * q, 3.3 - .75 * q, .42), (-.35, 0, .16), 42, None, 5, .5, q, 0, .75)
        blurred(w, t, f)
    return at
def s_cwheel(w, C, g):
    """Down beside the landing gear as the wheels all but brush the snowy ridges of the village."""
    px = path([(0, 9.5, 2528, 12.2), (.7, 9.8, 2557, 10.6), (1.4, 9.2, 2586, 11.4), (2.1, 8, 2615, 13)])
    def F(t): p = px(t); b = .20 * math.sin(3.2 * t); return np.array([p[0], p[1], z(9, 2550) + p[2]]), px(t + .03) - px(t - .03), np.array([math.sin(b), 0, math.cos(b)])
    def at(t):
        clear(bpy.data.collections["TRAILS"])
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); rig(R, p, (-3.7 + .3 * q, 2.7, -.55), (3.6, -.1, -1.25), 62, None, 5, 1.6, q, 0, .5)
        blurred(w, t, f)
    return at
def s_clens(w, C, g):
    """Head-on over the lane: it fills the frame and tears past the lens."""
    c0 = np.array([float(street(2700)) + .2, 2700., z(0, 2700) + 10.4])
    def F(t): b = -.42 + .62 * t; y = 2658 + 33. * t; return np.array([c0[0] - 1.0 + .5 * t, y, c0[2] + 1.2 + 1.9 * ss(.55, 1.2, t)]), np.array([.02, 1., -.02]), np.array([math.sin(b), 0, math.cos(b)])
    def at(t):
        clear(bpy.data.collections["TRAILS"])
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); k = ss(.75, 1.25, t); tg = p + np.array([0, 0, .1]); aim(c0 + np.array([0, 0, .15 * math.sin(20 * q) * k * .3]), tg, 21 + 41 * k, None, 5, .5 + 3 * k, t)
        blurred(w, t, f)
    return at
def snowpuff(C):
    """Soft powder ball, thin at the rim."""
    k = M("spray2", (.93, .95, .98), 1., Specular_IOR_Level=0.); k.set("Emission Color", (.80, .88, 1, 1)); k.set("Emission Strength", .10); lw = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; q = k.noise(1.7, 6, k.pos(), .62); k.link(k.math('MULTIPLY', mapr(k, k.math('ADD', lw, k.math('MULTIPLY', k.math('SUBTRACT', q, .5), 1.3)), .85, .30), .26), k.b.inputs["Alpha"])
    B = Batch("puff3", k.m, C); B.ball((0, 0, 0), .5, 16, 10); b = B.done(); C.objects.unlink(b); return b
def s_ctouch(w, C, g):
    """Ankle height beside the tyre: rubber slams into the snow and the powder explodes."""
    n = 2600; tc = g.uniform(.30, 1.5, n); r = g.normal(0, 1, (n, 3)); sz = g.uniform(.012, .075, n) ** 1.0 * (g.random(n) ** 1.5 + .25); pf = snowpuff(C); tp = np.sort(g.uniform(.30, 1.5, 260)); rp = g.normal(0, 1, (260, 3)); B = Batch("clod3", stills.mt_snow(), C); B.ball((0, 0, 0), .5, 6, 4); cl = B.done(); C.objects.unlink(cl); X0, V = 1.2, 24.; Y = lambda t: 4852 + V * t - 2.6 * np.clip(np.asarray(t) - .3, 0, None) ** 2
    def F(t): h = 1.05 * (1 - ss(-.4, .30, t)) + .16 * abs(math.sin(7 * (t - .3))) * math.exp(-3 * max(0, t - .3)) * (t > .3); y = float(Y(t)); return np.array([X0, y, z(X0, y) + 1.33 + h]), np.array([0, 1., .035]), np.array([.05 * math.sin(6 * t), 0, 1.])
    def at(t):
        clear(bpy.data.collections["TRAILS"]); [bpy.data.objects.remove(o) for o in list(C.objects) if o.name.startswith(("CLODS3", "PUFF3"))]; ap = t - tp; mp = (ap > 0) & (ap < 1.1)
        if mp.any(): q_ = ap[mp]; e_ = 1 - np.exp(-3.5 * q_); si = np.where(rp[mp, 0] > 0, 1, -1); scatter("PUFF3", pf, np.stack([X0 + si * (1.06 + e_ * (.5 + .7 * abs(rp[mp, 1]))), Y(tp[mp]) + .7 + q_ * 19 * np.exp(-.5 * q_), z(X0, 4860) + .1 + e_ * (.25 + .8 * abs(rp[mp, 2]))], 1), rp[mp, 0] * 3, .25 + 1.9 * e_, C)
        a = t - tc; sd = np.where(r[:, 0] > 0, 1, -1); h = (1.8 + 2.8 * abs(r[:, 2])) * a - 4.9 * a * a; m = (a > 0) & (h > 0)
        if m.any(): y = Y(tc[m]) + .9 + a[m] * (19 + 5 * r[m, 1]); scatter("CLODS3", cl, np.stack([X0 + sd[m] * (1.06 + a[m] * (.7 + 1.5 * abs(r[m, 0]))), y, z(X0, 4860) + h[m]], 1), r[m, 0] * 3, sz[m], C)
        def f(q, sp): R, p = pose(w, *F(q), "YELLOW", sp); c = np.array([X0 - 3.9, p[1] + 5.4 - .6 * q, z(X0 - 3.9, p[1]) + .50]); aim(c, p + np.array([-.2, .5, -.35]), 50, None, 5, .5 + 2.5 * math.exp(-6 * abs(t - .33)), t)
        blurred(w, t, f, sh=.10)
    return at
CLOSE = ("cwing", "cprop", "cwhirl", "cempty", "cwheel", "clens", "ctouch")
SHOTS = dict(form=(s_form, 3.8, .75), show=(s_show, 3.0, .75), cross=(s_cross, 3.4, .75), spin=(s_spin, 2.4, .70), chute=(s_chute, 2.6, .75), roof=(s_roof, 2.6, .85), bazaar=(s_bazaar, 2.8, 1.45), temple=(s_temple, 2.5, .72), wedA=(s_wedA, 1.6, .90), wedB=(s_wedB, 2.2, .85), wedC=(s_wedC, 1.7, .95), school=(s_school, 2.3, 1.0), land=(s_land, 4.2, .68),
    cwing=(s_cwing, 1.5, .8), cprop=(s_cprop, 1.5, .8), cwhirl=(s_cwhirl, 1.4, .8), cempty=(s_cempty, 1.6, .9), cwheel=(s_cwheel, 1.3, .85), clens=(s_clens, 1.4, .95), ctouch=(s_ctouch, 1.2, .75))
TRI = ("show", "form", "cross", "cwing", "radio")
BL = CLOSE + ("fight", "pov", "jump", "level", "radio", "spire", "field", "near", "nobody", "rise")      # shots that show real blades
def wings(flip):
    """The name under the wing reads upright from whichever side the shot sees it."""
    for n in "LR":
        for q in bpy.data.materials["YELLOW_w" + n].node_tree.nodes:
            if q.type == 'TEX_IMAGE' and q.image and os.path.basename(q.image.filepath) in (f"yel_wing_{n}.png", f"yel_wing_{n}_flip.png"): cs = q.image.colorspace_settings.name; q.image = bpy.data.images.load((OUT + f"yel_wing_{n}_flip.png") if flip else os.path.join(KON, "assets/gen", f"yel_wing_{n}.png"), check_existing=True); q.image.colorspace_settings.name = cs
def main():
    out, which = sys.argv[1:3]; Wd, H, N, step = [int(v) for v in sys.argv[3:7]]; t0 = time.time(); os.makedirs(out, exist_ok=True); jobs = {}
    if ":" in which:
        for q in which.split(","): a, b = q.split(":"); jobs.setdefault(a, []).append(int(b))
    else:
        for a in (CLOSE if which == "close" else SHOTS if which == "all" else which.split(",")): jobs[a] = list(range(0, int(SHOTS[a][1] * FPS + .5), step))
    todo = {a: [f for f in v if not os.path.exists(f"{out}/{a}_{f:04d}.png")] for a, v in jobs.items()}; todo = {a: v for a, v in todo.items() if v}
    if not todo: return
    reset(); world.build(); w = W(); w.cr = Cast(); w.cr.load(); w.pl = {}
    for nm, off, c, tint in show.TRIO: w.pl[nm] = yellow.build(nm)[1]; bpy.data.objects[nm + "_blades"].hide_render = True
    sm = w.cr.base["P1"].data.copy(); sm.vertices.foreach_set("co", w.cr.clip["P1_seat"][0]); sm.update(); w.seat = {}; SC = coll("SEATED")
    for nm in w.pl: o = bpy.data.objects.new("SEAT_" + nm, sm); SC.objects.link(o); o.parent = w.pl[nm]; o.rotation_euler = (0, 0, math.pi / 2); o.location = (-.22, 0, -.02 - float(w.cr.clip["P1_seatz"][0])); w.seat[nm] = o
    coll("TRAILS"); setup_render(Wd, H, N, .8, cpu=4); sky(0, 1, 33, 203, 5.0, hdr="kloofendal_48d_partly_cloudy_puresky_8k.hdr"); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 60; sc.render.image_settings.compression = 10; cy = sc.cycles
    if N <= 6: cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.texture_limit_render = "2048"      # preview quality
    print("built", round(time.time() - t0, 1), flush=True)
    for a, fr in todo.items():
        for nm in ("Y2", "Y3"):
            for o in list(bpy.data.collections[nm].all_objects): o.hide_render = a not in TRI or (o.name.endswith("_blades") and a not in BL)
            q = w.seat[nm]; q.hide_render = a not in TRI
        wings(a in ("wedB", "wedC", "school")); bpy.data.objects["YELLOW_blades"].hide_render = a not in BL; unblur(w) if sc.camera else None
        w.seat["YELLOW"].hide_render = a not in ("show", "form", "cross", "cwing", "spin", "cprop", "cwhirl"); clear(bpy.data.collections["TRAILS"]); w.cr.live = []; C = coll("SHOT_" + a); sc.view_settings.exposure = SHOTS[a][2]; at = SHOTS[a][0](w, C, np.random.default_rng(7))
        for f in fr:
            t1 = time.time(); t = f / FPS; w.cr.update(t); u_ = t * .5 % 1 * 6; i_ = int(u_); A_ = w.cr.clip['P1_seat']; sm.vertices.foreach_set('co', A_[i_] * (1 - u_ + i_) + A_[(i_ + 1) % 6] * (u_ - i_)); sm.update(); at(t); t2 = time.time(); p = f"{out}/{a}_{f:04d}.png"; still(out + "/_raw.png"); im = grade(Image.open(out + "/_raw.png"), f); im.save(p + ".tmp", "PNG", compress_level=2); os.replace(p + ".tmp", p); print(a, f, round(t2 - t1, 1), round(time.time() - t2, 1), flush=True)
        clear(C); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name == "CH_root"]; bpy.data.objects['YELLOW_prop'].rotation_euler = (0, 0, 0); bpy.data.collections.remove(C)
if __name__ == "__main__":
    sys.modules["film"] = sys.modules["__main__"]; import shots2; SHOTS.update(shots2.MORE); main()
