"""The recut's scenes on the sets of the first film (blender/film.py, unchanged), with the unlettered plane.
usage: film2.py <outdir> <shots|all> <w> <h> <spp> <step> [threads]"""
import sys, os
R_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(R_) + "/blender", R_]
import film
from film import *
import cut as edit
O_ = V3(0, 0, 0); OLD = dict(SH); SH.clear(); PALE = (.78, .65, .50, 1)
class Plain(Bi):
    """the same plane without any lettering."""
    def __init__(s, clip="fly"):
        super().__init__(clip)
        for i in list(bpy.data.images):
            b = os.path.basename(i.filepath) or i.name; p = f"{R_}/textures/{b}"
            if b in ("side_L.png", "side_R.png", "wing_loL.png", "wing_loR.png", "badge.png") and "recut" not in i.filepath:
                q = bpy.data.images.load(p); q.colorspace_settings.name = i.colorspace_settings.name; i.user_remap(q)
film.Bi = Plain
def again(new, old, air=1.): o = OLD[old]; SH[new] = {**o, "L": edit.LEN[new]}; AIR[new] = air
def new(name, setup=SP, air=1., **k):
    def d(f): SH[name] = dict(f=f, L=edit.LEN[name], shutter=.5, **{**setup, **k}); AIR[name] = air; return f
    return d
# ------------------------------------------------------------------ hook: the monkey from the first picture on
TOP = lambda u: ((0, -140 + 10 * u, 200 - 10 * u), (0, -3 + 3 * u, 0), 56 - 3 * u)
new("ha_monkey", air=2.)(above("monkey", ("monkey",), lambda u, t: TOP(ez(u)), lambda u, t: (lerp(1.75, -1.5, u), lerp(-.72, -.80, u), 88), lambda u: PI + .06, lambda u: .16 + .10 * math.sin(3 * u)))
again("hb_town", "a_town", 2.6); again("hd_low", "f_low")
# ------------------------------------------------------------------ the whole plain
@new("he_wide", expo=.55)
def _(L):
    desert(tuple(n for n in glyphs.FIG if n not in ("mark", "astronaut"))); p = film.Bi()
    def mv(t):
        u = ez(t / L); c = (V3(20, -330 + 70 * u, 60 + 190 * u) + V3(0, pampa.OY, 0) + hand(t, 3), V3(-10, 90 - 30 * u, 0) + V3(0, pampa.OY, 0), 58); p.put(screen(c, lerp(-.95, -.42, u), lerp(-.35, .40, u), lerp(24, 60, u)), PI / 2 - .25 - .2 * u, .10, .18 * math.sin(3 * u), t); return dict(cam=c, plane=p)
    return mv
new("hf_monkey")(above("monkey", ("monkey",), lambda u, t: ((20, -112, 160), (0 + 3 * u, 0, 0), 60), lambda u, t: (lerp(-.95, .2, u), .74, 46), lambda u: .3, lambda u: .25))
new("hg_spider")(above("spider", ("spider",), lambda u, t: ((-13, -92 + 6 * u, 142 + 6 * u), (-14, 10, 0), 47), lambda u, t: (lerp(-.7, .5, u), .76, 50), lambda u: .10 + .10 * u, lambda u: .30))
new("hh_bird")(above("bird", ("bird",), lambda u, t: ((3, -138 + 8 * u, 150), (2, 12, 0), 52), lambda u, t: (lerp(.9, -.2, u), .76, 56), lambda u: PI - .2, lambda u: -.26))
@new("hi_lines")
def _(L):
    """along one of the straight lines, to the horizon."""
    desert(tuple(n for n in glyphs.FIG if n not in ("mark", "astronaut"))); p = film.Bi(); a, b = V3(-700, -1200 + pampa.OY, 0), V3(330, 1200 + pampa.OY, 0); d = (b - a).normalized()
    def mv(t): u = t / L; k = a + d * (640 + 60 * t); c = (k + V3(-3, 0, 62 + 6 * u) + hand(t, 2), k + d * 190 + V3(4, 0, 0), 56); p.put(screen(c, lerp(.5, .2, u), lerp(.30, .42, u), 40), math.atan2(d.y, d.x), .02, .12, t); return dict(cam=c, plane=p)
    return mv
new("hj_condor", air=2.)(above("condor", ("condor",), lambda u, t: ((10 - 12 * u, -112, 196 - 14 * u), (0, 12, 0), 62), lambda u, t: (lerp(-1.1, .85, u), .74 - .04 * u, 46), lambda u: .12, lambda u: .26))
again("hk_pilot", "h_shock"); again("hl_people", "m_past"); again("hm_above", "n_past")
# ------------------------------------------------------------------ changing the ground while the camera runs
class Veil:
    """lets a figure appear bit by bit: mask(nodes, x, y) gives 0..1 on the ground, `v` is a number the shot may change on every frame."""
    def __init__(s, name, mask):
        m = next(m for m in bpy.data.materials if m.name.startswith("pampa")); nt = s.nt = m.node_tree; v = nt.nodes.new("ShaderNodeValue"); s.v = v.outputs[0]; g = nt.nodes.new("ShaderNodeNewGeometry"); xy = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], xy.inputs[0]); k = mask(s, xy.outputs[0], xy.outputs[1])
        tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and os.path.basename(n.image.filepath) == f"fig_{name}.png"); sp = tx.outputs[0].links[0].to_node; r, h = sp.outputs[0], sp.outputs[1]; Lr, Lh = [l.to_socket for l in r.links], [l.to_socket for l in h.links]
        a = s.m('MULTIPLY', r, k); b = s.m('ADD', s.m('MULTIPLY', h, k), s.m('MULTIPLY', s.m('MULTIPLY', s.m('SUBTRACT', 1., k), .5), s.m('GREATER_THAN', h, .02))); [nt.links.new(a, q) for q in Lr]; [nt.links.new(b, q) for q in Lh]
    def m(s, op, a, b=0., c=None):
        n = s.nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, q in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: s.nt.links.new(q, n.inputs[i])
        return n.outputs[0]
    def soft(s, d, w): n = s.m('ADD', s.m('DIVIDE', d, w), .5); n.node.use_clamp = True; return n
    def noise(s, scale): n = s.nt.nodes.new("ShaderNodeTexNoise"); g = s.nt.nodes.new("ShaderNodeNewGeometry"); s.nt.links.new(g.outputs["Position"], n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 4.; return s.m('SUBTRACT', n.outputs[0], .5)
    def set(s, q): s.v.node.outputs[0].default_value = q
SPC = CEN["spider"]
@new("hn_clear", PAST)
def _(L):
    """dark stones come off, the pale ground under them shows: each pair of hands clears its own stretch of the line."""
    P = np.asarray(glyphs.FIG["spider"][0][0]) - glyphs.centre(glyphs.FIG["spider"][0]); lo, hi = float(LINE(40)[1]), float(LINE(-40)[1]); lo, hi = min(lo, hi), max(lo, hi); yl = lambda x, top: float(np.interp(x, *[q[np.argsort(q[:, 0])].T for q in [P[(P[:, 0] > 28) & (np.abs(P[:, 1] - (hi if top else lo)) < 1.6)]]][0]))
    STEP, X0 = 2.6, 33.; desert(("spider",)); near = (SPC.x + X0 + 6, SPC.y + lo); stones("spider", 6., 9000, near)
    v = Veil("spider", lambda s, x, y: s.soft(s.m('SUBTRACT', s.m('ADD', s.v, s.m('MULTIPLY', s.noise(2.2), .9)), s.m('PINGPONG', s.m('SUBTRACT', x, SPC.x + X0 - 50 * STEP), STEP / 2)), .16))
    C = [("N3" if i % 2 else "N1", "tidy" if i % 2 else "lay", SPC.x + X0 + STEP * i, SPC.y + yl(X0 + STEP * i, 0) + (.98 if i % 2 else -.98), 0 if i % 2 else PI, .13 * i % .6, 1. if i % 2 else .55) for i in range(1, 9)]
    C += [("N4", "carry", SPC.x + X0 + 9 + 3.2 * i, SPC.y + yl(X0 + 9, 1) + 1.3 + .5 * i, PI / 2 - .2 * i, .3 * i, 1.) for i in range(3)] + [("N2", "point", SPC.x + X0 + 12, SPC.y + hi - .9, -.6, .2, 1.)]; g = People(C); R = np.random.default_rng(4); src = rocks(film.W_, 6); S_ = []
    for top in (0, 1):
        for i in range(330):
            x = X0 + R.uniform(-1.5, 15); y = yl(x, top) + R.uniform(-.30, .30); s = min(max(float(R.lognormal(-2.75, .38)), .035), .14); o = bpy.data.objects.new("lift", src[i % 6].data); film.W_.objects.link(o); o.scale = (s, s, s * .8); d = abs((x - X0 + STEP / 2) % STEP - STEP / 2); sd = R.choice((-1, 1)); S_.append((o, x + SPC.x, y + SPC.y, sd * R.uniform(.45, .85), R.uniform(-.2, .2), s, d + R.uniform(-.12, .12), R.uniform(0, 6)))
    def mv(t):
        u = min(t / (L * .86), 1); r = -.35 + 2.35 * u; v.set(r); g.at(t)
        for o, x, y, dy, dx, s, d, a in S_: q = float(np.clip((r - d + .28) / .34, 0, 1)); e = q * q * (3 - 2 * q); X, Y = x + dx * e, y + dy * e; o.location = (X, Y, gz(X, Y) + s * .3 + .34 * math.sin(PI * e)); o.rotation_euler = (3 * e, 2 * e, a)
        e = ez(t / L); a = V3(X0 - .6 + 1.3 * e, yl(X0, 0) - .55 + .25 * e, 1.85 + .25 * e); b = V3(X0 + 5.2 + .8 * e, (lo + hi) / 2 * .35 + yl(X0 + 5, 0) * .65, .1); z = gz(SPC.x + X0, SPC.y + lo); return dict(cam=(SPC + a + V3(0, 0, z) + hand(t, .25), SPC + b + V3(0, 0, z), 52))
    return mv
def ribbon(name, P, w, col, C, lift):
    """a strip of colour lying on the ground along a path."""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2; V = np.empty((2 * len(P), 3)); V[0::2, :2], V[1::2, :2] = P + n, P - n; V[:, 2] = pampa.LAND(V[:, 0], V[:, 1]) + lift; k = M(name, rough=.95); k.base(k.mix(k.noise(3., 6, k.pos(), .7), tuple(c * .72 for c in col[:3]) + (1,), col)); m = fog(k).m
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]); me.materials.append(m); o = bpy.data.objects.new(name, me); C.objects.link(o); return o
@new("ho_rope", PAST, sun=(42, 235, 10.), expo=.15)
def _(L):
    """stakes and cord: every point of the small drawing is carried out along a straight cord to the same point of the big one."""
    desert(("spider",)); A = np.vstack(glyphs.FIG["spider"][0]) + [0, pampa.OY]; O = np.array([SPC.x - 17, SPC.y - 82.]); K = .24; sm_ = O + (A - O) * K; ribbon("smallbank", sm_[::3], .66, (.085, .064, .050, 1), film.W_, .05); ribbon("small", sm_[::3], .30, PALE, film.W_, .09)
    ang = np.arctan2(A[:, 0] - O[0], A[:, 1] - O[1]); rad = np.hypot(*(A - O).T); ends = []
    for q in np.linspace(ang.min() + .02, ang.max() - .22, 9): j = np.flatnonzero(np.abs(ang - q) < .035); ends.append(A[j[rad[j].argmax()]])
    wood = M("stake", (.20, .115, .055), .85).m; rope = M("cord", (.80, .66, .42), .9); rope = rope.m; W = Batch("stakes", wood, film.W_)
    P3 = lambda p, h=0.: V3(p[0], p[1], gz(p[0], p[1]) + h)
    for p in [O] + [O + (e - O) * K for e in ends] + ends: big = 1.25 if p is O else 1.; W.tube(P3(p, -.3), P3(p, 2.0 * big), .16 * big, .13 * big, 10); W.ball(P3(p, 2.0 * big), .17 * big, 10, 6)
    W.done(); cords = []
    for e in ends:
        B = Batch("cord", rope, film.W_); B.tube((0, 0, 0), (0, 0, 1), .06, None, 6); B.done(); o = [q for q in bpy.data.objects if q.name.startswith("cord")][-1]; o.rotation_mode = 'QUATERNION'; cords.append((o, P3(O, 2.2), P3(e, 1.7), math.atan2(e[0] - O[0], e[1] - O[1])))
    a0, a1 = ang.min() - .1, ang.max() + .1; v = Veil("spider", lambda s, x, y: s.soft(s.m('SUBTRACT', s.v, s.m('ARCTAN2', s.m('SUBTRACT', x, float(O[0])), s.m('SUBTRACT', y, float(O[1])))), .05)); R = np.random.default_rng(2); C = [("N2", "point", O[0] - 3, O[1] - 1, PI, .1, 1.), ("N3", "tidy", O[0] + 3.4, O[1] + 1.5, PI - .5, .4, 1.)]
    for i, e in enumerate(ends): d = (e - O) / np.hypot(*(e - O)); s = np.array([-d[1], d[0]]); q = e + s * 1.6 - d * 1.2; yaw = math.atan2(d[0], -d[1]); C.append((("N1", "N3", "N4", "N2")[i % 4], ("lay", "tidy", "lay", "point")[i % 4], *q, yaw + PI * (i % 2), .1 * i % .5, .5)); q = O + (e - O) * (.36 + .3 * ((i * .37) % 1)) + s * 1.3; C.append((("N4", "N1", "N3")[i % 3], "carry", *q, yaw, .23 * i % 1, 1.))
    g = People(C, 1.75)
    def mv(t):
        u = t / L; f = a0 + (a1 - a0) * min(u / .82, 1); v.set(f); g.at(t)
        for o, a, b, q in cords:
            e = float(ss(0, 1, (f - q + .20) / .22)); w = b - a; o.location = a; o.rotation_quaternion = w.to_track_quat('Z', 'Y'); o.scale = (1, 1, max(w.length * (K + (1 - K) * e), .01))
        e = ez(u); return dict(cam=(V3(O[0] + 9, O[1] - 36 + 4 * e, 46 + 24 * e) + hand(t), V3(SPC.x - 11, SPC.y - 36 + 8 * e, 0), 66))
    return mv
# ------------------------------------------------------------------ two thousand years of sun
@new("hp_sun")
def _(L):
    """the days run over the drawing, the drawing stays."""
    desert(("bird",)); c = CEN["bird"]; l = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN')
    def mv(t):
        u = t / L; d = (u * 2.0) % 1; az = math.radians(100 + 160 * d); el = math.radians(9 + 40 * math.sin(PI * d)); l.rotation_quaternion = V3(math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)).to_track_quat('Z', 'Y'); w = math.sin(PI * d) ** .6; l.data.energy = 10.5 * (.35 + .65 * w); l.data.color = (1, .70 + .24 * w, .45 + .39 * w); e = ez(u); return dict(cam=(c + V3(18 - 26 * e, -112 + 8 * e, 176 - 14 * e), c + V3(1, 10, 0), 54))
    return mv
again("hq_look", "e_pilot"); again("hs_water", "d_oasis")
new("hr_gods", sun=(9, 292, 9.), expo=.80)(above("condor", ("condor",), lambda u, t: ((-60 + 10 * u, -150, 118), (0, 0, 0), 54), lambda u, t: (lerp(-.8, .6, u), .70, 60), lambda u: .2, lambda u: .2))
new("ht_dog")(above("dog", ("dog",), lambda u, t: ((8 - 9 * u, -86, 124 + 5 * u), (-2, 11, 0), 62), lambda u, t: (lerp(1.15, -.8, u), .72 + .04 * u, 46), lambda u: PI - .12, lambda u: -.30))
@new("hu_end", air=2.)
def _(L):
    """back to the monkey: the last picture is the first one, so the reel closes on itself."""
    desert(("monkey",)); p = film.Bi(); c = CEN["monkey"]
    def mv(t):
        u = t / L; e = ez(u); a, b, f = TOP(0.); q = 1 - e; cm = (c + V3(*a) + V3(-16 * q, 26 * q, -62 * q) + hand(t, 3) * q + hand(0, 3) * e, c + V3(*b) + V3(0, -2 * q, 0), f); p.put(screen(cm, lerp(-1.0, 1.9, u * 1.25), lerp(-.78, -.84, u), 74), .15, .03, .28, t); return dict(cam=cm, plane=p)
    return mv
if __name__ == "__main__": film.main()
