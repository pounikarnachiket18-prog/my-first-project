"""The submarine that blew up a train: every shot is a function that returns f(t). usage: story.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
from kit import *
import lib.people as LP
LP.CAST['boy'] = {**LP.CAST['sailor_ben'], 'hat': 'knit', 'hatcol': '#2f6b62', 'cloth': '#c2542f', 'trim': '#f1ede2', 'scale': .70}
LP.CAST['boy'].pop('hattilt', None)
def night(k=2.6, az=20, el=40, **a): return moon(k, el, az, **{**dict(dist=300, warm='#3d5f80', cool='#22405e', top='#101f36', strength=1.05), **a})
def disc_moon(p, r=9.):      # the moon itself, with a soft halo; no haze on it
    m, t = newmat('moon'); q = t.node('ShaderNodeTexCoord').outputs['Object']; e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], t.ramp(t.noise(q, .22, 4, .5), [(.35, hx('#c9d6e6')), (.6, hx('#fffdf2'))])); e.inputs[1].default_value = 1.5; o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); return sphere(r, p, m, 32)
def grip(p, hl, hr, **k): p.pose(hl=hl, hr=hr, **k)
def kneel(p, hl, hr, t=0, low=.27, lean=16, **k): p.pose(hl=hl, hr=hr, fl=(-.13, -.24, .055), fr=(.14, .16, .055), bob=-low, lean=(lean, 0, k.get('sway', 0)), head=(k.get('nod', -4), 0, k.get('look', 0)))
def spade(l=.95): wd = mat('paddle', '#b98a55', .3, .55, scale=4); o = empty('spade'); ink(tube([(0, 0, 0), (0, 0, l)], .017, wd, 8, o), .006); ink(box((.17, .025, .25), (0, 0, l+.10), mat('blade', '#8d97a2', .2, .3, metal=.7), .02, parent=o), .006); ink(tube([(-.06, 0, 0), (.06, 0, 0)], .016, wd, 8, o), .005); return o
def point(o, a, b): a, b = Vector(a), Vector(b); o.location = a; o.rotation_euler = (b-a).to_track_quat('Z', 'Y').to_euler()
def crewon(sub, L):      # [(look index, expr, x, y, z, yaw)]
    r = []
    for i, e, x, y, z, yaw in L: m = sailor(i, e); m.root.parent = sub.root; m.place((x, y, z), yaw); r.append(m)
    return r
def coastnight(cars=6, clear=lambda x, y: False, **k): A = night(**k); land(); track(); forest(clear=clear); sea = Sea(CALM, (0, -45), 'storm'); return sea, Train(cars)
def rafts(sea): A = [cast('senior'), cast('sailor_ben'), cast('sailor_joe'), cast('sailor_eli')]; B = [sailor(i, e) for i, e in ((2, 'stern'), (0, 'worry'), (4, 'stern'), (7, 'worry'))]; return Raft(sea, A), Raft(sea, B), A, B
def key(p, q, pw=120, col='#bcd4f5', s=1.6): return area(p, q, s, pw, col)
# ---------------------------------------------------------------- 1 the hook
def hook():
    sea, tr = coastnight(6, k=2.4, az=-30); s = Sub(sea); b = Blast((-6, Y_T, Z_T), 2.0, 44); c = camera((0, -80, 6), (0, 0, 6), 34); L = crewon(s, [(2, 'worry', 4.7, -.5, s.FL, 90), (5, 'worry', 4.7, .55, s.FL, 90)]); cp = cast('captain'); aboard(cp, s, 3.6, 0, s.FL, 90)
    def f(t):
        u = t-.25; tr.at(lambda q: -3.+0*q, 0) if u <= 0 else b.toss(tr, -3, u); b.at(u, 9e4); s.at(t, -3.5, -36, 62, .8); sea.at(t, (0, -52)); [p.pose(lean=(6, 0, 0)) for p in L+[cp]]; act(cp, t, [(0, 'awe')]); fly(c, (6.5+.3*t, -78, 6.2), (-2.5, -10, 8.6+.4*sm(t, 0, 2.5)), 36+1.5*sm(t, 0, 2.7))
    return f
# ---------------------------------------------------------------- 2 the hunt
def hunt45():
    A = dawn(16, 60, 5., key='#ffd9a0', warm='#ffd7a4', cool='#a9c6d6', top='#4d86b4', dist=520, strength=.95); sea = Sea(SWELL, (0, 0), 'bay'); s = Sub(sea); cp = aboard(cast('captain'), s, 4.6, 0, s.FL, 90); L = crewon(s, [(2, 'calm', 2.7, -.75, s.FL, 40), (5, 'calm', 2.6, .75, s.FL, 140)]); g = [bino(p) for p in L]; c = camera((40, -10, 5), (0, 0, 4), 40)
    def f(t):
        s.at(t, 1.6*t, 0, 0, 4.5); x = 1.6*t; sea.at(t, (x, 0)); cp.pose(hl=(-.24, -.42, .98), hr=(.24, -.42, .98), lean=(5, 0, 0), head=(0, 0, 10*math.sin(t*.9))); act(cp, t, [(0, 'stern')]); [p.pose(hl=(-.10, -.40, 1.42), hr=(.10, -.40, 1.42), lean=(2, 0, 6*math.sin(t*.6+i))) for i, p in enumerate(L)]; fly(c, (x+38-1.2*t, -12.5, 4.2), (x+1.2, 0, 4.9), 42)
    return f
def bino(p):      # field glasses held up to the eyes
    d = mat('bino', '#23262d', .2, .4); g = empty('bino', (0, -.40, .30), p.head); [ink(lathe([(.045, 0), (.045, .06), (.06, .10), (.06, .17)], d, 16, g, (x, 0, 0)), .006) for x in (-.075, .075)]; g.rotation_euler = (R(90), 0, 0); return g
def room(red=True):      # the control room, round-walled, all pipes and dials
    w = bpy.data.worlds.new('in'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hx('#28323f'); w.node_tree.nodes['Background'].inputs[1].default_value = .55; set_haze(1e5); SUN[0] = Vector((0, 0, -1)); W = mat('wallin', '#8fa39a', .25, .55, scale=1.5); D = mat('indark', '#39434c', .25, .45, metal=.3); B = mat('brass', '#c99a3a', .2, .3, metal=.7); RD = mat('valve', '#b3261f', .2, .45); G = mat('dial', '#f3ecd2', emit=.5); K = mat('dialk', '#14161a', flat=True); r = random.Random(5)
    n = 24; P = [(-1.2*0+2.9*math.cos(a), 1.35+1.75*math.sin(a)) for a in np.linspace(-.42, math.pi*.64, n)]; V = [(x, y, z) for x in (-3.6, 3.6) for y, z in P]; mesh('wall', V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], W, smooth=True); box((7.2, 7, .1), (0, -.5, -.05), D)
    for x in (-3.2, -1.95, -.7, .55, 1.8, 3.0): ink(tube([(x, y*.985, z) for y, z in P], .07, W, 8), .008)
    for z, rr, m in ((2.62, .075, B), (2.84, .05, RD), (.85, .06, W), (.68, .045, B), (2.36, .04, W)):
        y = 2.9*math.sqrt(max(0, 1-((z-1.35)/1.75)**2))-.14; ink(tube([(-3.6, y, z), (3.6, y, z)], rr, m, 10), .007); [ink(tube([(x, y, z), (x+.09, y, z)], rr*1.5, m, 10), .006) for x in np.arange(-3.3, 3.4, .9)]
    for i in range(15):
        x = -3.2+(i % 5)*1.45+r.uniform(-.15, .15)+(.35 if i//5 == 1 else 0); z = 1.1+.42*(i//5); y = 2.9*math.sqrt(max(0, 1-((z-1.35)/1.75)**2))-.12; q = r.choice((.12, .16, .19)); x += .55*(abs(x) < .45); g = empty('dial', (x, y, z)); ink(tube([(0, 0, 0), (0, -.08, 0)], q, D, 22, g), .008); tube([(0, -.08, 0), (0, -.085, 0)], q*.84, G, 22, g); a = r.uniform(-2, 2); tube([(0, -.09, 0), (q*.7*math.sin(a), -.09, q*.7*math.cos(a))], .008, K, 5, g)
    for x, z, q in ((-2.5, 1.0, .30), (2.35, .95, .36), (1.35, 1.95, .20)):
        g = empty('wheel', (x, 2.45, z)); ink(tube([(q*math.cos(a), 0, q*math.sin(a)) for a in np.linspace(0, 6.283, 29)], .026, RD, 7, g), .007); [tube([(0, 0, 0), (q*math.cos(a), 0, q*math.sin(a))], .017, RD, 6, g) for a in (0, 1.57, 3.14, 4.71)]; tube([(0, 0, 0), (0, .4, 0)], .03, D, 8, g)
    lb = mat('bulb', '#ffe2a8', emit=7.)
    for x in (-1.6, 1.3): sphere(.07, (x, .9, 2.86), lb, 14); ink(lathe([(.03, .12), (.17, 0)], D, 18, None, (x, .9, 2.86)), .006)
    area((-1.6, .6, 2.7), (-.2, 0, 1), .5, 70, '#ffcf8a'); area((1.5, .4, 2.7), (.2, .4, 1), .5, 60, '#ffc47a'); area((-1.6, -3.4, 2.2), (0, 0, 1.2), 1.6, 62, '#cfe0ff'); area((3.2, 1.5, 1.6), (0, 0, 1.4), .8, 70, '#ff4a34' if red else '#ffd9a0')
def scope(x=0., y=0.):
    M = mat('scope', '#a7b1bb', .1, .25, metal=.7); D = mat('indark', '#39434c', .25, .45, metal=.3); g = empty('peri', (x, y, 0)); ink(tube([(0, 0, 1.15), (0, 0, 3.2)], .115, M, 22, g), .009); ink(box((.30, .30, .40), (0, 0, 1.50), D, .06, parent=g), .010); ink(tube([(-.14, 0, 1.52), (-.27, 0, 1.52)], .06, D, 16, g), .006)
    for s in (-1, 1): ink(tube([(0, s*.14, 1.30), (-.03, s*.42, 1.30)], .026, M, 10, g), .006); ink(tube([(-.02, s*.28, 1.30), (-.034, s*.45, 1.30)], .036, D, 10, g), .005)
    return g
# ---------------------------------------------------------------- 3 at the periscope
def peri():
    room(); g = scope(.16, 0); cp = cast('captain'); M = [sailor(8, 'calm'), sailor(1, 'worry')]; c = camera((0, -3.6, 1.5), (0, 0, 1.4), 40)
    def f(t):
        r_ = 14*math.sin(t*.5); g.rotation_euler = (0, 0, R(-14+r_)); cp.place((-.52, -.10, 0), 72+r_*.6); cp.pose(hl=(-.36, -.52, 1.16), hr=(.24, -.62, 1.18), lean=(5, 0, 0), head=(2, 0, 0)); act(cp, t, [(0, 'stern')]); M[0].place((1.25, 1.35, 0), 25); M[0].pose(hl=(-.2, -.34, .95), hr=(.2, -.34, .95), lean=(4, 0, 4*math.sin(t)), head=(0, 0, 20)); M[1].place((-1.55, 1.45, 0), -30); M[1].pose(lean=(2, 0, 3*math.sin(t*.8+1)), head=(0, 0, -14)); fly(c, (.55-.05*t, -3.9, 1.50), (-.13, 0, 1.36), 42); focus(c, (-.4, 0, 1.4), 3.2)
    return f
# ---------------------------------------------------------------- 4 what he sees
def glassview():
    A = dawn(30, 40, 5., key='#ffeccc', warm='#e6e2cf', cool='#b4d2e0', top='#5a9ac4', dist=700, strength=1.); land(); track(); forest(n=560); sea = Sea(CALM, (0, -60), 'bay'); tr = Train(6, 0); tr.beam.hide_render = True; c = camera((0, -110, 2), (0, Y_T, 6), 85); k = 1.; n = 96; m = mat('mask', '#04070a', flat=True); r = .098*50/70; Q = .6; V = [(q*math.cos(a), q*math.sin(a), -.5) for q in (r, Q) for a in np.linspace(0, 6.283, n, endpoint=False)]; o = mesh('mask', V, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], m, parent=c); H = [tube([a, b], .00026, m, 6, c) for a, b in (((-r, 0, -.5), (r, 0, -.5)), ((0, -r, -.5), (0, r, -.5)))]+[tube([(x, -.004, -.5), (x, .004, -.5)], .0003, m, 5, c) for x in np.arange(-.06, .061, .012)]+[tube([(-.003, x, -.5), (.003, x, -.5)], .0003, m, 5, c) for x in np.arange(-.06, .061, .012)]
    for q in [o]+H: q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    c.data.clip_start = .05
    def f(t): tr.at(lambda q: 9*q+1, t); sea.at(t, (0, -70)); fly(c, (0, -96, 2.2), (.5*math.sin(t), Y_T, 6.2), 70, 1.2*math.sin(t*.8))
    return f
# ---------------------------------------------------------------- 5 train it is
def trainhisahi():
    room(); g = scope(.62, .35); cp = cast('captain'); M = [cast('sailor_ben'), cast('senior')]; c = camera((0, -3, 1.5), (0, 0, 1.4), 40)
    def f(t):
        k = sm(t, .1, .6); a = swing(t, 1.1, .45); cp.place((.02, -.35, 0), 60*(1-k)); cp.pose(hl=(-.36, -.06, .68), hr=mixv((.34, -.10, .70), (.30, -.42, 1.36), a), lean=(3+3*a, 0, -4*a), head=(0, 0, 4*math.sin(t))); act(cp, t, [(0, 'stern'), (1.0, 'smirk')]); M[0].place((-1.02, .85, 0), 28); M[0].pose(lean=(4, 0, 0), head=(0, 0, 10)); act(M[0], t, [(0, 'awe')], look=((0, (.6, 0)),)); M[1].place((1.25, 1.15, 0), -22); M[1].pose(hl=(-.12, -.28, .92), hr=(.12, -.28, .92)); act(M[1], t, [(0, 'awe')], look=((0, (-.6, 0)),)); fly(c, (.05, -3.7+.06*t, 1.50), (.06, 0, 1.34), 44); focus(c, (0, -.4, 1.4), 3.)
    return f
# ---------------------------------------------------------------- 6 walnuts, long ago
def nut(p, r=.045):
    m = mat('walnut', '#a9743f', .45, .6, scale=30); o = ink(sphere(r, p, m, 18, (1, .88, .95)), .004); o.rotation_euler = (p[0]*9, p[1]*7, p[0]*5); tube([(r*1.0*math.cos(a), 0, r*.97*math.sin(a)) for a in np.linspace(0, 6.283, 25)], .004, mat('walnutd', '#6f4522', .3, .7), 5, o); return o
def walnuts():
    A = dawn(24, 150, 6.2, key='#ffd08a', warm='#ffdca6', cool='#e6d3a8', top='#c9b98f', dist=90, strength=1.05, glow=.8); land(near=(0, Y_T, 13)); track(); forest(clear=lambda x, y: y < 26 and x > -7); tr = Train(4, .0); tr.beam.hide_render = True; b = cast('boy'); z = Z_T-.02; N = [nut((x, Y_T-.80-.02*math.sin(x*9), z+.043)) for x in (.92, .78, .30, .16, -.32)]; h = nut((0, 0, 0)); c = camera((3, Y_T-1.7, Z_T+.6), (-.5, Y_T-.6, Z_T+.4), 34)
    def f(t):
        q = .5+.5*math.sin(t*1.6); tr.at(lambda v: -34+5*v, t); b.place((-.42, Y_T-1.38, z-.13), 118); hd = Vector((-.05, -.62, .20+.16*q)); kneel(b, (-.20, -.40, .40), hd[:], low=.27, lean=20, nod=4, look=-26); act(b, t, [(0, 'happy')], look=((0, (.2, -.7)),)); bpy.context.view_layer.update(); h.location = b.root.matrix_world@(hd+Vector((0, -.03, -.07))); fly(c, (2.05, Y_T-1.62, Z_T+.52), (-.62, Y_T-.86, Z_T+.42), 37); focus(c, (0, Y_T-1.0, Z_T+.3), 4.)
    return f
# ---------------------------------------------------------------- 7 not walnuts this time
def charge(parent=None, p=(0, 0, 0), k=1.):
    g = empty('charge', p, parent); g.scale = [k]*3; D = mat('tin', '#5d6b4c', .3, .45, metal=.3); Y = mat('band', '#e0b23c', .2, .5); [ink(tube([(-.24, y, .11), (.24, y, .11)], .105, D, 22, g), .007) for y in (-.11, .11)]; [ink(box((.05, .45, .24), (x, 0, .11), Y, .01, parent=g), .005) for x in (-.13, .13)]; ink(box((.16, .16, .08), (0, 0, .25), mat('sw', '#1f242b', .2, .4), .015, parent=g), .005); sphere(.022, (0, 0, .30), mat('bulbr', '#ff4a30', emit=6.), 10, parent=g); tube([(.05, 0, .28), (.12, .02, .36), (.22, .05, .30), (.25, .11, .16)], .010, mat('wirer', '#c02a22', .1, .5), 6, g); return g
def idea():
    room(False); cp = cast('captain'); b = cast('sailor_ben'); j = cast('sailor_joe'); h = nut((0, 0, 0), .06); c = camera((0, -3, 1.5), (0, 0, 1.4), 40); D = mat('indark', '#39434c'); T = planks('tabletop', '#8a5a34', .2, 2, .5); ink(box((2.0, .7, .07), (0, -.62, .86), T, .02, uvm=True), .01); ch = charge(None, (.42, -.62, .90), .95); [nut((x, y, .945), .045) for x, y in ((-.75, -.55), (-.62, -.72), (-.56, -.50))]
    def f(t):
        a = swing(t, .3, .5); b.place((-.18, .10, 0), 6); hd = Vector(mixv((-.30, -.35, 1.0), (-.34, -.40, 1.36), a)); b.pose(hl=hd[:], hr=mixv((.3, -.3, .98), (.42, -.42, 1.08), sm(t, 1.6, .5)), lean=(6, 0, 3*math.sin(t*2)), head=(0, 0, 6*math.sin(t*1.7))); act(b, t, [(0, 'happy')]); bpy.context.view_layer.update(); h.location = b.root.matrix_world@(hd+Vector((0, -.02, .12))); cp.place((-1.12, .62, 0), 34); cp.pose(hl=(-.2, -.2, .8), hr=(.12, -.38, 1.22), lean=(3, 0, 0)); act(cp, t, [(0, 'awe'), (2, 'smirk')], look=((0, (.7, 0)),)); j.place((1.0, .70, 0), -28); j.pose(lean=(5, 0, 0)); act(j, t, [(0, 'awe')], look=((0, (-.6, -.2)),)); fly(c, (.05, -3.7, 1.55), (-.05, 0, 1.24), 43); focus(c, (-.1, -.2, 1.4), 3.2)
    return f
# ---------------------------------------------------------------- 8 midnight, eight men
def rowin():
    night(3.0, -8, 30, warm='#4c7498'); disc_moon((26, -420, 118), 15); sea = Sea(CALM, (0, -30), 'storm'); s = Sub(sea); a, b, A, B = rafts(sea); key((4, 3, 5), (0, -7, .8), 420, s=3.); c = camera((0, 0, 2), (0, -10, 1), 34); crewon(s, [(2, 'calm', 4.6, 0, s.FL, 90)])
    def f(t):
        s.at(t, 1.5, -58, 28, 0); a.at(t, lambda q: (-.75, -7.2+1.1*q), 90, .7, [10, -14, 6, -6]); b.at(t+.4, lambda q: (2.3, -14.0+1.1*(q-.4)), 90, .7); sea.at(t, (0, -34)); act(A[0], t, [(0, 'stern')]); [act(p, t, [(0, e)]) for p, e in zip(A[1:], ('worry', 'stern', 'worry'))]; fly(c, (.30, 2.4, 2.4), (.26, -9, 2.3), 32)
    return f
# ---------------------------------------------------------------- 9 under the rails
def dig():
    sea, tr = coastnight(2, k=3.0, az=-25); tr.at(lambda q: -400, 0); o = sphere(.45, (-.05, Y_T-.05, Z_T-.16), mat('hole', '#1c130c', .3, 1.), 20, (1, .9, .25)); P = [cast('sailor_ben'), cast('sailor_joe')]; L = [sailor(2, 'stern'), sailor(0, 'worry')]; e = cast('senior'); sp = [spade(), spade()]; r = np.random.RandomState(4); st = mat('dirt', '#5b4733', .5, 1., scale=9); [sphere(r.uniform(.05, .13), (r.normal(-.45, .22), Y_T-1.2+r.normal(0, .15), Z_T-.10+r.uniform(0, .12)), st, 8) for _ in range(46)]; ch = charge(None, (.35, Y_T-1.55, Z_T-.14), 1.0); key((3.5, 12, 7), (0, Y_T, 3), 330, s=2.5); c = camera((3, 15, 4), (0, Y_T, 3), 34)
    def f(t):
        for i, (p, s_, pos, yaw) in enumerate(((P[0], sp[0], (-.66, Y_T+1.36), -14), (P[1], sp[1], (.55, Y_T+1.40), 16))):
            q = math.sin(t*3.2+i*1.9); p.place((*pos, Z_T-.16), yaw); a = Vector((.10, -.34, .86+.10*q)); b_ = Vector((-.06, -.92, .10+.16*q)); d = (b_-a).normalized(); kneel(p, (a+d*.45)[:], a[:], lean=22+6*q, nod=-2, look=-8*(-1)**i); s_.parent = p.root; point(s_, a, b_); act(p, t, [(0, 'strain')])
        L[0].place((-1.75, Y_T+1.75, Z_T-.16), -30); kneel(L[0], (-.2, -.45, .25+.1*math.sin(t*4)), (.2, -.45, .25-.1*math.sin(t*4)), lean=24); L[1].place((1.7, Y_T+2.0, Z_T-.16), 30); L[1].pose(lean=(3, 0, 0), head=(0, 0, 30*math.sin(t*1.1))); e.place((-1.55, Y_T-1.35, Z_T-.25), 58); e.pose(hr=(.28, -.36, .86), lean=(8, 0, 0), head=(6, 0, 14*math.sin(t*.9))); act(e, t, [(0, 'worry')], look=((0, (0, -.6)),)); fly(c, (1.1, Y_T-4.9, Z_T+1.35), (-.12, Y_T, Z_T+.92), 34)
    return f
# ---------------------------------------------------------------- 10 a light on the line
def hide():
    sea, tr = coastnight(5, k=2.6, az=-25); e = cast('senior'); L = [cast('sailor_ben'), sailor(2, 'terror')]; key((3.2, Y_T-4, 5.5), (0, Y_T-.9, 3.4), 120, '#c5dafa'); c = camera((3, 18, 4), (0, Y_T, 3), 34)
    def f(t):
        a = swing(t, .15, .4); tr.at(lambda q: -27+9*q, t); e.place((-.25, Y_T-.62, Z_T-.05), 68); e.pose(hl=mixv((-.34, -.1, .7), (-.56, .30, 1.20), a), hr=(.36, -.32, .95), lean=(8, 0, -8), head=(0, 0, 4)); act(e, t, [(0, 'shout')]); L[0].place((-1.7, Y_T-1.5, Z_T-.2), -140); L[0].pose(hl=(-.35, -.3, .9), hr=(.35, .1, .8), fl=(-.1, -.3, .08), fr=(.1, .3, .15), lean=(16, 0, 0), head=(0, 0, 60)); act(L[0], t, [(0, 'terror')]); L[1].place((-2.6, Y_T+1.6, Z_T-.2), 10); L[1].pose(hl=(-.3, -.35, 1.), hr=(.3, .1, .8), fl=(-.1, -.3, .06), fr=(.1, .3, .15), lean=(18, 0, 0)); fly(c, (2.45, Y_T-1.55, Z_T+1.35), (-1.3, Y_T-.42, Z_T+1.28), 33, 1.5*math.sin(t*3)); focus(c, (0, Y_T-.6, 4), 5.)
    return f
# ---------------------------------------------------------------- 11 it roars past
def pastus():
    sea, tr = coastnight(6, k=2.2, az=-10); P = [cast('sailor_ben'), cast('senior'), cast('sailor_eli')]; L = [sailor(4, 'terror'), sailor(0, 'terror')]; p_ = RF.Plant(9); r = p_.r; [p_.put((r.uniform(-3.4, 3.4), Y_T-6.35-r.uniform(0, .7), hz(0, Y_T-6.5)-.12), RF.BUSH if r.rand() < .5 else [RF.FERN], r.uniform(.28, .46)) for _ in range(26)]; p_.done(); key((1.5, Y_T-11, 4.5), (0, Y_T-5, 2.4), 95, s=2.); W = area((0, Y_T-1.6, 5.2), (0, Y_T-6, 2.2), 1.5, 420, '#ffb45a'); c = camera((0, 10, 2.6), (0, Y_T, 4), 30)
    def f(t):
        X = lambda q: 1.5+13*q; tr.at(X, t); W.location.x = X(t)-6.5; j = .035*math.sin(t*37)+.02*math.sin(t*61)
        for i, (p, x) in enumerate(zip(P+L, (-.05, 1.02, -1.10, 2.05, -2.05))):
            y = Y_T-5.35-.12*(i % 2); p.place((x, y, hz(x, y)-.18), (-8, 10, 6, -12, 14)[i]); sh = .012*math.sin(t*41+i*2); kneel(p, (-.24+sh, -.22, .98-.27), (.24+sh, -.22, .98-.27), low=.30, lean=10, nod=(-2, 4, 0, 2, -3)[i]); act(p, t, [(0, ('terror', 'worry', 'terror')[i])], look=((0, ((.5, .8), (-.5, .8), (.4, .8))[i]),)) if i < 3 else None
        fly(c, (.1+j, Y_T-9.9, 2.55+j), (0, Y_T-3, 4.15), 31)
    return f
# ---------------------------------------------------------------- 12 set, and go
def setit():
    sea, tr = coastnight(2, k=3.0, az=-25); tr.at(lambda q: -400, 0); sphere(.5, (0, Y_T-.02, Z_T-.15), mat('hole', '#1c130c', .3, 1.), 20, (1, .95, .25)); j = cast('sailor_joe'); b = cast('sailor_ben'); ch = charge(None, (0, 0, 0), 1.); key((2.6, Y_T-4, 5.6), (0, Y_T-.4, 2.9), 190, s=1.6); c = camera((2, 18, 4), (0, Y_T, 3), 34)
    def f(t):
        k = sm(t, .1, 1.0); ch.location = (0, Y_T+.10, Z_T+.36-.36*k); ch.rotation_euler = (0, 0, .08); j.place((-.02, Y_T+.98, Z_T-.16), 4); kneel(j, (-.24, -.80, .66-.26*k), (.24, -.80, .66-.26*k), lean=34, nod=-14); act(j, t, [(0, 'strain')], look=((0, (0, -.8)),)); b.place((-1.02, Y_T+.95, Z_T-.16), 22); kneel(b, (-.2, -.42, .45), (.24, -.44, .52), lean=18, nod=-2, look=14); act(b, t, [(0, 'worry')], look=((0, (.3, -.6)),)); fly(c, (1.05, Y_T-2.75, Z_T+1.05), (-.34, Y_T+.35, Z_T+.62), 34); focus(c, (0, Y_T, Z_T+.3), 5.)
    return f
# ---------------------------------------------------------------- 13 the second train
def second():
    sea, tr = coastnight(6, k=2.7, az=-30); a, b, A, B = rafts(sea); key((3, -27, 5), (0, -17, .8), 330, s=2.6); c = camera((0, -24, 2), (0, 0, 4), 34)
    def f(t):
        tr.at(lambda q: 3+8*q, t); a.at(t, lambda q: (-.15, -16.1-1.8*q), -90, 1.25, T=.85); b.at(t+.3, lambda q: (2.45, -9.0-1.8*(q-.3)), -90, 1.25, T=.85); sea.at(t, (0, -40)); [act(p, t, [(0, e)]) for p, e in zip(A, ('strain', 'terror', 'strain', 'terror'))]; fly(c, (.55, -23.2, 1.75), (.35, -8, 3.0), 30, .8*math.sin(t*2.2))
    return f
# ---------------------------------------------------------------- 14 row!
def row_():
    night(2.8, 35, 34); disc_moon((-420, 150, 150), 15); sea = Sea(CALM, (0, 0), 'storm'); s = Sub(sea); cp = aboard(cast('captain'), s, 4.75, -.05, s.FL, 90); L = crewon(s, [(2, 'scream', 3.7, -.75, s.FL, 80), (6, 'worry', 3.6, .72, s.FL, 100)]); key((11, -5, 8), (4.7, 0, 5.9), 260, s=2.); c = camera((9, -2, 6), (4, 0, 6), 40)
    def f(t):
        a = swing(t, .1, .4); s.at(t, 0, 0, 0, 0); sea.at(t, (0, 0)); q = math.sin(t*9); cp.pose(hl=mixv((-.3, -.3, 1.), (-.40, -.40, 1.17), a), hr=mixv((.3, -.3, 1.), (.52, -.30, 1.40+.10*q), a), lean=(14*a, 0, 2*q), head=(-6, 0, 0)); act(cp, t, [(0, 'shout')]); L[0].pose(hl=(-.36, -.2, 1.5+.06*q), hr=(.36, -.2, 1.5-.06*q), lean=(8, 0, 0)); L[1].pose(hl=(-.26, -.4, 1.), hr=(.26, -.4, 1.), lean=(8, 0, 0)); fly(c, (8.5, -1.25, 6.35), (4.2, .02, 5.98), 40); focus(c, s.w((4.7, 0, 6)), 5.)
    return f
# ---------------------------------------------------------------- 15 the bang
def bang():
    sea, tr = coastnight(6, k=2.2, az=-30); a, b, A, B = rafts(sea); X = Blast((-1, Y_T, Z_T), 1.75, 46); c = camera((0, -24, 2), (0, 0, 4), 34); key((-5, -33, 6), (0, -24, 1), 120, s=2.)
    def f(t):
        u = t-.35; x = lambda q: 8+6*min(q, .35); tr.at(x, t) if u <= 0 else X.toss(tr, x(9), u); X.at(u, 1.1e5); a.at(t, lambda q: (-1.75, -25-.8*q), -90, .4, row=1-sm(t, .3, .4)); b.at(t+.3, lambda q: (2.3, -21-.8*(q-.3)), -90, .4, row=1-sm(t, .3, .4)); sea.at(t, (0, -45)); [act(p, t, [(0, 'terror')]) for p in A]; fly(c, (.3, -37.5, 2.5), (0, -5, 9.4), 31, 1.2*math.exp(-max(0, u)*2)*math.sin(t*31))
    return f
# ---------------------------------------------------------------- 16 eight of eight
def dawnset(): return dawn(13, 200, 5.2, key='#ffb877', warm='#ffc79a', cool='#9db4cf', top='#5d7fae', dist=700, strength=1.0, glow=.9)
def home():
    dawnset(); sea = Sea(CALM, (0, 0), 'bay'); s = Sub(sea); cp = aboard(cast('captain'), s, -7.6, 0, 1.72, -90); N = [('senior', -7.9, -.86, -80), ('sailor_ben', -8.7, .52, -84), ('sailor_joe', -7.2, 1.12, -100), ('sailor_eli', -8.2, -1.75, -70)]; P = [aboard(cast(n), s, x, y, 1.72, yw) for n, x, y, yw in N]; L = crewon(s, [(2, 'happy', -6.0, -.70, 1.72, -88), (0, 'happy', -5.9, .55, 1.72, -95), (4, 'happy', -6.3, 1.75, 1.72, -104), (7, 'happy', -6.3, -1.72, 1.72, -76)]); W = crewon(s, [(5, 'happy', -2.6, -.6, 3.55, -90), (9, 'happy', -2.7, .7, 3.55, -90)]); key((-15, -3, 6), (-7, 0, 2.6), 480, '#ffe3c2', 3.); c = camera((-14, 0, 3), (-7, 0, 3), 34)
    def f(t):
        s.at(t, 0, 0, 0, 1.5); sea.at(t, (0, 0)); act(cp, t, [(0, 'happy')]); cp.pose(hl=(-.40, -.22, .98), hr=(.42, -.30, .98), lean=(0, 0, 3*math.sin(t*2)))
        for i, p in enumerate(P+L+W): q = abs(math.sin(t*4.2+i*1.3)); u = i in (1, 2, 4, 7, 8, 9); p.pose(hl=(-.42, -.12, 1.52+.10*q) if u else (-.36, -.12, .72), hr=(.40, -.12, 1.50+.12*q) if u and i != 4 else (.40, -.22, .98), bob=.0, fl=(-.10, 0, .055), fr=(.10, 0, .055), lean=(-3*u, 0, 5*math.sin(t*3+i)), head=(-4*u, 0, 6*math.sin(t*2+i*2))); (act(p, t, [(0, 'happy')]) if i < 4 else None)
        fly(c, s.w((-13.2, .25, 4.15)), s.w((-7, 0, 3.45)), 34)
    return f
# ---------------------------------------------------------------- 17 one train on the flag
def patch_():
    dawnset(); hn = nut((0, 0, 0), .062); sea = Sea(CALM, (0, 0), 'bay'); s = Sub(sea, flag=False); m = image_mat('battle', os.path.join(HERE, '..', 'textures', 'battle_flag.png'), .8); w, h = 1.72, 1.12; nx, ny = 44, 26; U = np.array([(i/nx, j/ny) for i in range(nx+1) for j in range(ny+1)]); o = mesh('battle', np.zeros((len(U), 3)), [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)], m, uv=U, smooth=True, parent=s.root); P = [aboard(cast('sailor_ben'), s, -7, -.98, 1.72, -90), aboard(cast('sailor_joe'), s, -7, .98, 1.72, -90), aboard(cast('captain'), s, -6.35, 0, 1.72, -90)]; L = crewon(s, [(2, 'happy', -5.6, -.8, 1.72, -88), (4, 'happy', -5.6, .85, 1.72, -92)]); key((-12, -2, 5), (-7, 0, 2.6), 260, '#ffe9cf', 2.4); c = camera((-11, 0, 3), (-7, 0, 3), 40)
    def f(t):
        s.at(t, 0, 0, 0, 1.5); sea.at(t, (0, 0)); X = -7.42; u, v = U[:, 0], U[:, 1]; top = 1.72+1.10; pin = 4*u*(1-u); dep = .06*np.sin(u*9+t*2.2)*(.3+pin)*(1.1-v)+.05*np.sin(u*15-t*3.1+v*4)*(1-v)-.10*pin; o.data.vertices.foreach_set('co', np.stack([X+dep, -(u-.5)*w*-1 if False else (.5-u)*w, top-.07*pin-(1-v)*h], -1).astype(np.float32).ravel()); o.data.update()
        for p, sd in ((P[0], 1), (P[1], -1)): p.place((-7.05, -sd*1.0, 1.72), -90); q = (sd*.14, -.36, 1.10); (p.pose(hr=q, hl=(-.34, -.05, .68)) if sd > 0 else p.pose(hl=q, hr=(.34, -.05, .68)))
        P[0].pose(hr=(.14, -.36, 1.10), hl=(-.30, -.34, 1.20)); bpy.context.view_layer.update(); hn.location = P[0].root.matrix_world@Vector((-.30, -.37, 1.33)); [act(p, t, [(0, 'happy')], look=((0, (k, -.5)),)) for p, k in zip(P, (.5, -.5, 0))]; P[2].pose(hl=(-.36, -.05, .7), hr=(.2, -.28, 1.5) if t < 0 else (.36, -.05, .7), lean=(6, 0, 0)); [p.pose(hl=(-.4, -.1, 1.5), hr=(.36, -.1, .7)) for p in L]; fly(c, s.w((-11.6+.3*sm(t, 0, 4), .1, 3.15)), s.w((-7, 0, 2.62)), 37)
    return f
# ---------------------------------------------------------------- the dramatic beats
def clang():      # the spade strikes the rail; nobody breathes
    sea, tr = coastnight(2, k=2.4, az=-60); tr.at(lambda q: -400, 0); b = cast('sailor_ben'); j = cast('sailor_joe'); e = cast('senior'); sp = spade(); key((-2.2, Y_T-2.2, Z_T+2.6), (0, Y_T+.9, Z_T+.8), 95, s=.8); Q = Droplets(46, '#ffd27a', 14., 3); q = np.random.RandomState(6).rand(46, 4); c = camera((0, 18, 3), (0, Y_T, 3), 34); hit = Vector((.34, Y_T+.58, Z_T+.10))
    def f(t):
        u = max(0, t-.3); k = sm(t, 0, .3); b.place((-.12, Y_T+1.42, Z_T-.16), 4); a = Vector((-.06, -.34, .62)); kneel(b, (.10, -.50, .44), a[:], lean=20, nod=0, look=0); bpy.context.view_layer.update(); w = b.root.matrix_world@a; point(sp, w, hit); act(b, t, [(0, 'strain'), (.35, 'terror')], look=((0, (0, -.6)), (.8, (.8, .3)))); j.place((.98, Y_T+1.75, Z_T-.16), 14); kneel(j, (-.2, -.4, .5), (.2, -.4, .5), look=-20*sm(t, .7, .5)); act(j, t, [(0, 'stern'), (.4, 'terror')], look=((0, (-.6, 0)),)); e.place((-1.15, Y_T+1.75, Z_T-.16), -8); e.pose(hl=(-.3, -.36, 1.02), hr=mixv((.3, -.1, .7), (.04, -.44, 1.33), sm(t, .5, .3)), lean=(8, 0, 0)); act(e, t, [(0, 'stern'), (.4, 'worry')], look=((0, (.6, 0)),))
        an = 6.283*q[:, 0]; v = 1.2+2.6*q[:, 1]; V = np.stack([np.cos(an)*v*.7, np.sin(an)*v*.5-.5, .6+2.*q[:, 2]], -1); Q.set(np.array(hit)+V*u+np.array([0, 0, -3.])*u*u, (.004+.010*q[:, 3])*max(0, 1-u*1.4)*(u > 0), V, .05, 5); fly(c, (.12, Y_T-2.05, Z_T+.42), (-.05, Y_T+1.2, Z_T+.80), 30); focus(c, (0, Y_T+1.3, Z_T+.9), 4.)
    return f
def driver():      # the driver leans out with a lamp. is something moving down there?
    sea, tr = coastnight(3, lambda x, y: y < 16 and abs(x) < 6, k=2.0, az=-20); tr.beam.hide_render = True; D = Person('driver', shape='square', hat='knit', hatcol='#22252c', outfit='worker', cloth='#6a6258', trim='#22252c', hair='#18141a', beard='tash', beardcol='#18141a', brow=1.5, tuft=False, blush=False); g = empty('lan'); ink(lathe([(.09, 0), (.09, .03), (.07, .05)], mat('lanm', '#2b2f36', .2, .4), 16, g), .006); sphere(.075, (0, 0, .13), mat('lang', '#ffdf9a', emit=16.), 16, (1, 1, 1.25), g); ink(lathe([(.08, .21), (.04, .28), (.01, .30)], mat('lanm', '#2b2f36'), 16, g), .006); L = bpy.data.lights.new('lanl', 'POINT'); L.color = hx('#ffb75a')[:3]; L.energy = 95; L.shadow_soft_size = .08; l = link(bpy.data.objects.new('lanl', L)); b = cast('sailor_ben'); p_ = RF.Plant(4); r = p_.r; [p_.put((r.uniform(-2.6, 2.6), Y_T-5.0-r.uniform(-.5, .5), hz(0, Y_T-5)-.1), RF.BUSH, r.uniform(.18, .30)) for _ in range(34)]; p_.done(); key((-3, Y_T-8, 3.6), (.5, Y_T-4.6, 2.6), 60, s=1.2); c = camera((0, 10, 3), (0, Y_T, 4), 34)
    def f(t):
        X = lambda q: 6.2+.9*q; tr.at(X, t); x = X(t)-6.25; sw = .16*math.sin(t*1.7); D.root.parent = None; D.place((x, Y_T-.62, Z_T+1.72), 8); D.pose(hl=(-.40, -.62, .80), hr=(.44, -.98, .92+.05*math.sin(t*2)), lean=(46, 0, 0), head=(-34, 0, -16*math.sin(t*1.1))); act(D, t, [(0, 'stern')], look=((0, (0, -.9)),)); bpy.context.view_layer.update(); h = D.root.matrix_world@Vector((.44, -1.0, .74+.05*math.sin(t*2))); g.location = h+Vector((0, 0, -.12)); g.rotation_euler = (sw, 0, 0); l.location = h+Vector((0, -.22, -.02)); b.place((-.62, Y_T-4.95, hz(.6, Y_T-5.1)-.30), 158); kneel(b, (-.2, -.2, .7), (.2, -.2, .7), low=.28, nod=8, look=-10); act(b, t, [(0, 'terror')]); fly(c, (-.35, Y_T-8.1, 2.35), (.18, Y_T-1.2, 4.55), 31)
    return f
def dash():      # down the beach to the boats, the forest black behind them
    sea, tr = coastnight(5, k=2.6, az=-25); tr.at(lambda q: -400, 0); P = [cast(n) for n in ('sailor_ben', 'senior', 'sailor_joe')]; L = [sailor(i, 'terror') for i in (2, 0, 4)]; a, b = Raft(sea, []), Raft(sea, []); key((2.5, -6, 6), (0, 3, 1.4), 330, s=2.4); c = camera((0, -8, 1.4), (0, 4, 1.5), 34)
    def f(t):
        for i, (p, (x, y0)) in enumerate(zip(P+L, ((-.72, 2.0), (.62, 3.3), (-1.75, 4.6), (1.75, 5.4), (-.3, 6.6), (.9, 7.8)))):
            y = y0-1.5-2.7*t; ph = t*2*math.pi*2.05+i*1.9; s_, k = math.sin(ph), math.cos(ph); z = float(hz(x, y)); p.place((x, y, max(z, -.12)+.05*abs(k)), (-3, 4, 6, -6, 2, -3)[i]); p.pose(hl=(-.30, -.28*s_-.1, .86+.16*s_), hr=(.30, .28*s_-.1, .86-.16*s_), fl=(-.09, .36*s_, .07+.22*max(0, k)), fr=(.09, -.36*s_, .07+.22*max(0, -k)), lean=(17, 4*s_, 0), head=(-9, 0, 0)); (act(p, t, [(0, ('terror', 'strain', 'terror')[i])]) if i < 3 else None)
        a.at(t, lambda q: (-2.1, -2.1), 82, row=0); b.at(t, lambda q: (2.3, -1.6), 98, row=0); sea.at(t, (0, -45)); fly(c, (.15, -5.6-.6*t, 1.15), (0, 3, 1.95), 27, 1.5*math.sin(t*9))
    return f
def wheel():      # rail height: the red lamp blinks, and the light fills everything
    sea, tr = coastnight(5, k=1.7, az=-40); L = bpy.data.lights.new('red', 'POINT'); L.color = hx('#ff3a20')[:3]; L.shadow_soft_size = .02; l = link(bpy.data.objects.new('red', L)); sphere(.5, (0, Y_T, Z_T-.16), mat('hole', '#1c130c', .3, 1.), 20, (1, .9, .25)); ch = charge(None, (0, Y_T, Z_T-.02), 1.05); ch.rotation_euler = (0, 0, 1.57); l.location = (.10, Y_T, Z_T+.42); c = camera((3, Y_T, 3), (0, Y_T, 3), 34)
    def f(t):
        X = lambda q: -17+7.5*q; tr.at(X, t); L.energy = 7*(.25+.75*(math.sin(t*12) > 0)); j = .010*math.sin(t*47); fly(c, (1.75, Y_T+.16, Z_T+.40+j), (-3, Y_T-.02, Z_T+.98+j), 27, .6*math.sin(t*31)); focus(c, (0, Y_T, Z_T+.2), 6.)
    return f
def glow():      # what the bang looks like on a face
    night(1.3, 35, 34); sea = Sea(CALM, (0, 0), 'storm'); s = Sub(sea); cp = aboard(cast('captain'), s, 4.75, -.05, s.FL, 90); L = crewon(s, [(2, 'scream', 3.7, -.80, s.FL, 84), (6, 'scream', 3.6, .78, s.FL, 96)]); f1 = area((13, -5, 7.5), (4.7, 0, 5.9), 2.5, 10, '#ff8a2e'); key((2, 4, 8), (4.7, 0, 6), 90, '#8fb4ff', 1.); D = Droplets(70, '#ffb040', 9., 4); q = np.random.RandomState(3).rand(70, 5); c = camera((9, -2, 6), (4, 0, 6), 40)
    def f(t):
        u = max(0, t-.3); s.at(t, 0, 0, 0, 0); sea.at(t, (0, 0)); f1.data.energy = 2600*(sm(t, .28, .12))*(.35+.65*math.exp(-u*.8))*(.9+.1*math.sin(t*23)); cp.pose(hl=(-.36, -.3, 1.), hr=(.36, -.3, 1.), lean=(6-8*sm(t, .3, .3), 0, 0)); act(cp, t, [(0, 'stern'), (.32, 'awe'), (2.0, 'smirk')]); [p.pose(hl=(-.40, -.2, 1.42), hr=(.40, -.2, 1.42), lean=(-3, 0, 0)) for p in L]; e = (q[:, 0]+t*(.12+.1*q[:, 1])) % 1; D.set(np.stack([5.2+2.4*q[:, 2], -1.6+3.2*q[:, 3]+.2*np.sin(t*3+q[:, 4]*9), 5.2+2.6*e], -1), (.004+.008*q[:, 1])*(u > .3), None); fly(c, (7.75-.12*t, -.95, 6.15), (4.4, -.02, 6.02), 42); focus(c, s.w((4.9, 0, 6)), 3.)
    return f
def sky_():      # wagons against the moon
    sea, tr = coastnight(6, k=2.4, az=-30); disc_moon((-66, 420, 172), 24); X = Blast((-1, Y_T, Z_T), 1.05, 40, 5); c = camera((0, -2, 2), (0, Y_T, 9), 34)
    def f(t):
        u = t+.05; X.toss(tr, 13, u, 1.05); X.at(u, 9e4); sea.at(t, (0, -50)); fly(c, (1.5, -14, 1.9), (-8.2, Y_T, 9.2), 34, 4+1.2*math.exp(-u*2)*math.sin(t*31))
    return f
# ---------------------------------------------------------------- version two: Ben's story
def alone():      # one sailor, one bomb, one light
    sea, tr = coastnight(5, k=2.0, az=-35); b = cast('sailor_ben'); sphere(.5, (0, Y_T, Z_T-.16), mat('hole', '#1c130c', .3, 1.), 20, (1, .9, .25)); ch = charge(None, (.12, Y_T+.05, Z_T+.02), 1.05); L = bpy.data.lights.new('red', 'POINT'); L.color = hx('#ff4a28')[:3]; L.shadow_soft_size = .03; l = link(bpy.data.objects.new('red', L)); l.location = (.35, Y_T-.05, Z_T+.52); key((3, Y_T-2.5, Z_T+3), (0, Y_T+.4, Z_T+.9), 60, s=1.2); c = camera((3, Y_T, 3), (0, Y_T, 3), 34)
    def f(t):
        tr.at(lambda q: -33+9*q, t); L.energy = 9*(.3+.7*(math.sin(t*8) > 0)); k = sm(t, .9, .35); sh = .012*math.sin(t*39); b.place((-.42, Y_T+.10, Z_T-.02), 82); kneel(b, (-.18+sh, -.44, .58), (.20, -.46+sh, .56), low=.25, lean=20, nod=-4, look=-30*k); act(b, t, [(0, 'strain'), (.95, 'terror')], look=((0, (0, -.8)), (.95, (-.8, .3)))); fly(c, (2.25-.15*t, Y_T-.72, Z_T+.72), (-.62, Y_T+.02, Z_T+.92), 31); focus(c, (-.3, Y_T, Z_T+.9), 5.)
    return f
def soldier(n, e): p = cast(n); return p
def cargo():      # what the trains were carrying
    A = dawn(20, 40, 5.2, key='#ffd9a0', warm='#f0d9b0', cool='#a9bfca', top='#5d88a8', dist=420, strength=.95); land(); track(); forest(clear=lambda x, y: y < 17 and abs(x) < 12); tr = Train(5, .0); tr.beam.hide_render = True; dk = planks('flatdk', '#6d4a30', .2, 3, .7); ir = mat('gunm', '#4b5a4a', .25, .45, metal=.3); dkr = mat('gund', '#2b322e', .2, .5); cr = mat('crate', '#8f6a3e', .35, .75); bn = mat('crateb', '#5a4128', .3, .8); G = []
    bpy.context.view_layer.update()
    for j in (2, 3):
        g = tr.U[j][0]
        for o in list(g.children_recursive):
            if o.type == 'MESH' and min((o.matrix_local@Vector(q)).z for q in o.bound_box) > 1.05: o.hide_render = True
        ink(box((6.4, 2.3, .16), (-3.2, 0, 1.22), dk, .02, parent=g, uvm=True), .012); G.append(g)
    g = G[0]; q = empty('field', (-3.4, 0, 1.3), g); [ink(tube([(.62*math.cos(a), y, .62+.62*math.sin(a)) for a in np.linspace(0, 6.283, 29)], .07, dkr, 8, q), .008) for y in (-.66, .66)]; [tube([(0, y, .62), (.6*math.cos(a), y, .62+.6*math.sin(a))], .035, ir, 6, q) for y in (-.66, .66) for a in np.arange(0, 6.2, .785)]; ink(tube([(0, -.66, .62), (0, .66, .62)], .07, dkr, 10, q), .006); ink(box((.08, 1.35, .95), (.32, 0, 1.0), ir, .03, parent=q), .012); ink(tube([(-.5, 0, .95), (.6, 0, 1.1), (2.6, 0, 1.42)], [.17, .13, .085], ir, 16, q), .012); [ink(tube([(-.2, y*.4, .6), (-2.2, y*1.4, .08)], .07, ir, 8, q), .008) for y in (-.4, .4)]
    r = random.Random(3)
    for x, y, z, k in ((-1.0, -.45, 1.3, .85), (-1.0, .5, 1.3, .8), (-1.05, -.2, 2.12, .7), (-5.3, -.4, 1.3, .85), (-5.2, .55, 1.3, .8), (-5.3, .0, 2.12, .72)):
        g = G[1]; ink(box((k*1.2, k, k*.95), (x, y, z+k*.475), cr, .02, parent=g), .01); [ink(box((.09, k+.03, k*.97), (x+s_*k*.42, y, z+k*.475), bn, .01, parent=g), .006) for s_ in (-1, 1)]
    M = []
    for n, g, x, y, yw in (('jp_officer', G[0], -.8, -.55, 8), ('jp_sailor', G[0], -5.6, -.45, -10), ('jp_scout', G[1], -2.6, -.6, 6), ('jp_sailor', G[1], -3.7, -.45, -12)): p = cast(n); p.root.parent = g; M.append((p, x, y, yw))
    fm = MATS['jpflag']; g = G[0]; ink(tube([(-6.25, -.6, 1.3), (-6.25, -.6, 4.3)], .03, bn, 8, g), .006); n = 14; U = np.array([(i/n, j) for i in range(n+1) for j in (0, 1)], float); FL = mesh('bigflag', np.zeros((len(U), 3)), [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], fm, uv=U, smooth=True, parent=g)
    for x, y, z, k in ((-1.0, -.45, 1.3, .85), (-5.3, -.4, 1.3, .85)): h_ = k*.62; zc = z+k*.475; mesh('mark', [(x-h_/2, y-k/2-.02, zc-h_/3), (x+h_/2, y-k/2-.02, zc-h_/3), (x+h_/2, y-k/2-.02, zc+h_/3), (x-h_/2, y-k/2-.02, zc+h_/3)], [(0, 1, 2, 3)], fm, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=G[1])
    c = camera((0, 8, 3.4), (0, Y_T, 4), 34)
    def f(t):
        X = lambda q: 14.6+3.2*q; tr.at(X, t)
        for i, (p, x, y, yw) in enumerate(M): p.place((x, y, 1.30), yw); p.pose(hl=(-.34, -.08, .72), hr=(.34, -.16, .80), lean=(0, 0, 1.6*math.sin(t*2.3+i)), head=(0, 0, 10*math.sin(t*.8+i*2))); act(p, t, [(0, 'stern')])
        u, v = U[:, 0], U[:, 1]; FL.data.vertices.foreach_set('co', np.stack([-6.28-1.45*u, -.6+.17*u*np.sin(u*7-t*8), 3.28+.97*v-.12*u*u], -1).astype(np.float32).ravel()); FL.data.update()
        x = X(t)-15.6; fly(c, (x+5.2+.2*t, Y_T-7.6, Z_T+2.7), (x-2.4, Y_T, Z_T+2.25), 33); focus(c, (x, Y_T-1, Z_T+2), 8)
    return f
def table(cx=0): T = planks('tabletop', '#8a5a34', .2, 2, .5); ink(box((2.0, .7, .07), (cx, -.62, .86), T, .02, uvm=True), .01)
def how():      # stop them. but how?
    room(); table(); cp = cast('captain'); M = [cast('senior'), cast('sailor_joe')]; m, t = newmat('chart'); im = t.node('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(ISL, '..', 'textures', 'war_chart.png')); b = t.node('ShaderNodeBsdfPrincipled'); t.l.new(im.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; finish(t, b.outputs[0]); mesh('chart', [(-.72, -.93, .90), (.72, -.93, .90), (.72, -.31, .90), (-.72, -.31, .90)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); c = camera((0, -3, 1.5), (0, 0, 1.4), 40)
    def f(t):
        a = swing(t, .2, .3); cp.place((0, -.06, 0), 0); cp.pose(hl=(-.32, -.36, .90), hr=mixv((.30, -.36, 1.12), (.26, -.40, .92), a), lean=(8, 0, 0), head=(0, 0, 5*math.sin(t*1.2))); act(cp, t, [(0, 'stern'), (.2, 'shout')]); M[0].place((-.98, .50, 0), 22); M[0].pose(lean=(5, 0, 0), head=(6, 0, 0)); act(M[0], t, [(0, 'worry')], look=((0, (.4, -.6)),)); M[1].place((1.0, .55, 0), -24); M[1].pose(hl=(-.1, -.3, .9), hr=(.08, -.34, 1.18), lean=(4, 0, 0)); act(M[1], t, [(0, 'worry')], look=((0, (-.4, -.6)),)); fly(c, (0, -3.7+.05*t, 1.72), (0, 0, 1.27), 43); focus(c, (0, -.2, 1.4), 3.4)
    return f
def nutdown():      # a small brown thing on the captain's table
    room(False); table(); b = cast('sailor_ben'); cp = cast('captain'); h = nut((0, 0, 0), .062); c = camera((0, -3, 1.1), (0, -.6, 1), 40); key((-1.2, -2.2, 2.4), (0, -.7, 1), 38, '#ffe2b4', .5)
    def f(t):
        k = sm(t, .1, .5); z = 1.12-.155*k; b.place((.10, .02, 0), 0); hd = Vector((-.12, -.60, (z+.02)/.96)); b.pose(hl=hd[:], hr=(.34, -.28, .92), lean=(10, 0, 0), head=(4, 0, 0)); act(b, t, [(0, 'stern'), (.7, 'smirk')], look=((0, (-.3, -.8)), (.9, (-.4, .3)))); h.location = (-.02, -.70, z); cp.place((-.95, .30, 0), 26); cp.pose(hl=(-.3, -.2, .8), hr=(.2, -.42, .98), lean=(9, 0, 0), head=(4, 0, 0)); act(cp, t, [(0, 'awe')], look=((0, (.6, -.8)),)); fly(c, (-.30, -2.55+.06*t, 1.42), (-.16, -.45, 1.13), 38); focus(c, (0, -.62, 1.0), 4.)
    return f
def warned():      # if they catch you, I cannot come for you
    night(2.8, 20, 34); disc_moon((-205, 370, 150), 15); sea = Sea(CALM, (0, 0), 'storm'); s = Sub(sea); cp = aboard(cast('captain'), s, 7.55, .42, 1.72, -36); b = aboard(cast('sailor_ben'), s, 8.45, -.05, 1.72, -118); L = crewon(s, [(2, 'worry', 6.8, 1.3, 1.72, 10), (7, 'worry', 9.6, 1.25, 1.72, -30)]); key((9.5, -4.5, 5.2), (8, 0, 2.9), 200, s=1.8); c = camera((8, -4, 3), (8, 0, 3), 34)
    def f(t):
        a = swing(t, .2, .5); s.at(t, 0, 0, 0, 0); sea.at(t, (0, 0)); cp.pose(hl=(-.34, -.06, .7), hr=mixv((.32, -.12, .74), (.28, -.46, 1.02), a), lean=(6, 0, 0), head=(3, 0, 26)); act(cp, t, [(0, 'worry')], look=((0, (.5, -.3)),)); b.pose(hl=(-.10, -.30, .80), hr=(.12, -.30, .78), lean=(1, 0, 0), head=(-4, 0, 66)); act(b, t, [(0, 'worry'), (1.6, 'stern')], look=((0, (-.5, .3)),)); [p.pose(lean=(5, 0, 2*math.sin(t+i))) for i, p in enumerate(L)]; fly(c, s.w((8.15+.05*t, -3.9, 3.15)), s.w((8.02, 0, 3.02)), 37); focus(c, s.w((8, 0, 3)), 4.)
    return f
def wire():      # just one wire. the others are already running
    sea, tr = coastnight(5, k=2.5, az=-35); tr.at(lambda q: -400, 0); b = cast('sailor_ben'); e = cast('senior'); L = [sailor(2, 'terror'), sailor(4, 'terror')]; ch = charge(None, (.12, Y_T-.95, Z_T-.02), 1.15); key((1.8, Y_T-4, 5), (0, Y_T-.6, 3.2), 130, s=1.2); w1 = mat('wirer', '#c02a22', .1, .5); W = tube([(0, 0, 0)]+[(i*.05, 0, 0) for i in range(1, 9)], .013, w1, 7); V0 = np.empty(len(W.data.vertices)*3); W.data.vertices.foreach_get('co', V0); V0 = V0.reshape(-1, 3); sp = Droplets(24, '#ffd27a', 14., 3); q = np.random.RandomState(6).rand(24, 4); c = camera((3, Y_T, 3), (0, Y_T, 3), 34)
    def f(t):
        sh = .010*math.sin(t*43); b.place((-.02, Y_T-.38, Z_T-.02), 2); k = sm(t, .5, .8); A = Vector((.20+.18*(1-k)+sh, -.50, .58+.10*(1-k))); kneel(b, (-.16, -.48, .50), A[:], low=.25, lean=22, nod=4); act(b, t, [(0, 'strain')], look=((0, (.2, -.9)),)); bpy.context.view_layer.update(); p0 = b.root.matrix_world@(A+Vector((0, -.03, .03))); p1 = Vector((.26, Y_T-.93, Z_T+.27)); u = np.clip(V0[:, 0]/.4, 0, 1)[:, None]; P = np.array(p0)*(1-u)+np.array(p1)*u+np.array([0, 0, .16])*np.sin(u*math.pi)+V0*np.array([0, 1, 1]); W.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); W.data.update()
        y = Y_T+1.35; e.place((-1.25-.1*t, Y_T+1.3, Z_T-.16), 30); ph = t*11; e.pose(hl=(-.30, -.2, 1.05), hr=(.50, -.30, 1.22+.08*math.sin(ph)), lean=(12, 0, 4), head=(0, 0, -6)); act(e, t, [(0, 'shout')], look=((0, (.6, -.2)),))
        for i, p in enumerate(L): s_ = math.sin(ph+i*2); p.place((1.15+.75*i+.0*t, Y_T+2.5+.5*i, Z_T-.2), 70); p.pose(hl=(-.3, -.28*s_-.1, .86), hr=(.3, .28*s_-.1, .86), fl=(-.09, .34*s_, .1), fr=(.09, -.34*s_, .1), lean=(16, 0, 0), head=(0, 0, -50))
        fly(c, (.22, Y_T-3.55, Z_T+1.0), (-.10, Y_T-.2, Z_T+.86), 33, .8*math.sin(t*5)); focus(c, (0, Y_T-.7, Z_T+.7), 4.)
    return f
def seven():      # five, six, seven. and then nobody
    dawnset(); sea = Sea(CALM, (0, 0), 'bay'); s = Sub(sea); cp = aboard(cast('captain'), s, -8.1, .15, 1.72, -76); P = [aboard(cast(n), s, x, y, 1.72, yw) for n, x, y, yw in (('sailor_eli', -7.0, 1.55, -96), ('sailor_joe', -6.6, .55, -92), ('senior', -7.1, -1.05, -70))]; L = crewon(s, [(2, 'worry', -5.8, -.35, 1.72, -84), (0, 'worry', -5.9, 1.2, 1.72, -98), (4, 'worry', -6.0, -1.75, 1.72, -70), (7, 'worry', -5.4, .45, 1.72, -92)]); key((-14, -2.5, 5.5), (-7.5, 0, 2.8), 330, '#ffe0bd', 2.4); c = camera((-13, 0, 3), (-7, 0, 3), 34)
    def f(t):
        a = swing(t, .3, .4); s.at(t, 0, 0, 0, .5); sea.at(t, (0, 0)); cp.pose(hl=(-.34, -.05, .72), hr=mixv((.3, -.2, .8), (.36, -.44, 1.24), a), lean=(4, 0, 0), head=(0, 0, -10)); act(cp, t, [(0, 'worry')], look=((0, (-.5, -.2)),)); [p.pose(lean=(3, 0, 1.5*math.sin(t*1.4+i)), head=(5, 0, -8)) for i, p in enumerate(P+L)]; [act(p, t, [(0, 'worry')], look=((0, (-.4, -.6)),)) for p in P]; fly(c, s.w((-12.0, .1, 3.75)), s.w((-7.4, .05, 3.0)), 34)
    return f
def eight():      # a hat comes over the edge of the deck
    dawnset(); sea = Sea(CALM, (0, 0), 'bay'); s = Sub(sea); b = aboard(cast('sailor_ben'), s, -8, -2.05, 1.0, -10); cp = aboard(cast('captain'), s, -7.15, -.95, 1.72, -30); j = aboard(cast('sailor_joe'), s, -9.05, -1.0, 1.72, 28); L = crewon(s, [(2, 'happy', -8.0, .6, 1.72, 0), (0, 'happy', -6.6, .7, 1.72, -10), (4, 'happy', -9.5, .55, 1.72, 10)]); r = Raft(sea, []); key((-8.5, -9, 5), (-8, -1.5, 2.6), 330, '#ffe0bd', 2.4); c = camera((-8, -8, 3), (-8, 0, 3), 34)
    def f(t):
        k = sm(t, .1, .8); s.at(t, 0, 0, 0, .2); r.at(t, lambda q: (-8.2, -4.2), 4, row=0); sea.at(t, (0, 0)); b.place((-8, -2.0+.15*k, 1.05+.62*k), -14); b.pose(hl=(-.42, -.14, 1.36+.08*math.sin(t*6)), hr=(.30, .05, 1.05), lean=(3, 0, 4*math.sin(t*3)), head=(-4, 0, 6)); act(b, t, [(0, 'happy')]); cp.pose(hl=(-.34, -.34, 1.02), hr=(.40, -.1, 1.30), lean=(8, 0, 0), head=(3, 0, 0)); act(cp, t, [(0, 'awe'), (.5, 'happy')], look=((0, (-.6, -.3)),)); j.pose(hl=(-.40, -.1, 1.5), hr=(.36, -.36, 1.1), lean=(6, 0, 0)); act(j, t, [(0, 'happy')], look=((0, (.6, -.2)),)); [p.pose(hl=(-.42, -.1, 1.5+.08*math.sin(t*7+i)), hr=(.42, -.1, 1.5-.08*math.sin(t*7+i))) for i, p in enumerate(L)]; fly(c, s.w((-8.0, -7.4, 3.0)), s.w((-8.02, 0, 2.85)), 37)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
