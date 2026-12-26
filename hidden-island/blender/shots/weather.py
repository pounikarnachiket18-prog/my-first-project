"""The opening. A sunset worth staying up for | then, the next day, the sky closes a little at a time: small clouds and small waves, a mild wind, a hard wind, a heavy sea. usage: as bridge.py
Weather.at(t, w): w 0 = the bright day, 1 = exactly the sky, light and sea of the tornado scene."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dawn import *; from wave import *
import isl.cinema as CN; import isl.chores as CH
def heaven(seed, sundir=None):
    """The painted sky of the film with its handles left out: colours, how much cloud, where the cloud has drifted to, and a sun low in it."""
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = NT(w.node_tree); d = t.node('ShaderNodeTexCoord').outputs['Generated']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], d); z = t.math('MAXIMUM', sp.outputs[2], 0); base = t.ramp(z, [(0, (1, 1, 1)), (.10, (1, 1, 1)), (.26, (1, 1, 1)), (.6, (1, 1, 1))]); q = t.math('ADD', z, .16); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('DIVIDE', sp.outputs[0], q)); t.set(cv.inputs[1], t.math('DIVIDE', sp.outputs[1], q)); cv.inputs[2].default_value = seed
    mp = t.node('ShaderNodeMapping'); t.set(mp.inputs['Vector'], cv.outputs[0]); n = t.noise(mp.outputs[0], 1.15, 7, .5, .58); th = t.node('ShaderNodeValue'); a = t.math('MULTIPLY', t.math('MULTIPLY', t.math('SUBTRACT', n, th.outputs[0]), 1/.13, True), t.step(z, .015, .12)); a = t.math('MULTIPLY', t.math('MULTIPLY', a, a), t.math('SUBTRACT', 3, t.math('MULTIPLY', a, 2))); sh = t.ramp(t.noise(mp.outputs[0], 3.2, 3, .3), [(.35, (1, 1, 1)), (.6, (1, 1, 1))]); col = t.mix(a, base, sh); H = dict(base=base.node.color_ramp.elements, cloud=sh.node.color_ramp.elements, th=th.outputs[0], drift=mp.inputs['Location'])
    if sundir:
        dt = t.node('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nz = t.node('ShaderNodeVectorMath', operation='NORMALIZE'); t.set(nz.inputs[0], d); t.set(dt.inputs[0], nz.outputs[0]); dt.inputs[1].default_value = sundir; c = t.math('MAXIMUM', dt.outputs['Value'], 0); H['sd'] = dt.inputs[1]
        for p, colr, k in ((6, '#ff7a3a', .30), (40, '#ffab4e', .55), (420, '#ffdf9a', .9)): col = t.mix(1., col, t.mix(t.math('MULTIPLY', t.math('POWER', c, p), k), (0, 0, 0, 1), hx(colr)), 'ADD')
        disc = t.step(c, .99935, .99955); col = t.mix(t.math('MULTIPLY', disc, 1), col, (6., 4.2, 2.0, 1))
    bg = t.node('ShaderNodeBackground'); t.set(bg.inputs[0], col); o = t.node('ShaderNodeOutputWorld'); t.l.new(bg.outputs[0], o.inputs[0]); H['k'] = bg.inputs[1]; return H
mixc = lambda a, b, k: tuple(p+(q-p)*k for p, q in zip(hx(a), hx(b)))
def key(T, w):      # value of a row of (w, value or colour) at w
    for (a, u), (b, v) in zip(T, T[1:]):
        if w <= b: k = min(1, max(0, (w-a)/(b-a))); return mixc(u, v, k) if isinstance(u, str) else u+(v-u)*k
    return hx(T[-1][1]) if isinstance(T[-1][1], str) else T[-1][1]
class Weather:
    TOP = [(0, '#3f86cc'), (.35, '#5b8dba'), (.65, '#6b8799'), (1, '#8b9f9c')]; HOR = [(0, '#bfe0ea'), (.35, '#c6dadf'), (.65, '#afc0c2'), (1, '#93a9a5')]; COV = [(0, .56), (.35, .50), (.65, .43), (1, .38)]; CL = [(0, '#ffffff'), (.35, '#dfe6e8'), (.65, '#a3b0b5'), (1, '#76888a')]; SE = [(0, 6.), (.35, 4.7), (.65, 3.1), (1, 2.4)]; SC = [(0, '#fff0cc'), (.5, '#f0ecdc'), (1, '#cfe0e6')]
    def __init__(s, seed=3, foam=.9):
        s.H = heaven(seed); s.sun = sun(43, -52, 6., '#fff0cc', .6); s.sea = Sea(CALM+CROSS, (0, 0), 'calm', foam=foam); s.W0 = list(s.sea.W); s.pal = [e for n in s.sea.o.data.materials[0].node_tree.nodes if n.bl_idname == 'ShaderNodeValToRGB' and len(n.color_ramp.elements) == 5 for e in n.color_ramp.elements]
    def at(s, t, w, wind=1.):
        H = s.H; h, tp = key(s.HOR, w), key(s.TOP, w); m = tuple((a+b)/2 for a, b in zip(h, tp)); cl = key(s.CL, w)
        for e, c in zip(H['base'], (h, tuple(a+(b-a)*.6 for a, b in zip(h, m)), m, tp)): e.color = c
        H['cloud'][0].color = (*[x*(.80-.10*w) for x in cl[:3]], 1); H['cloud'][1].color = cl; H['th'].default_value = key(s.COV, w); H['drift'].default_value = (-.018*t*wind, .045*t*wind, .010*t); H['k'].default_value = 1-.28*w
        s.sun.data.energy = key(s.SE, w); s.sun.data.color = key(s.SC, w)[:3]; s.sun.data.angle = R(.6+2.4*w); g = haze_group(); g.nodes['Dist'].outputs[0].default_value = 1150-150*w; g.nodes['Col'].inputs[0].default_value = key([(0, '#a9d6e0'), (.4, '#b3cfd4'), (1, '#93a9a5')], w); g.nodes['Col'].inputs[1].default_value = 1-.32*w
        n = len(CALM); a = w**1.5; s.sea.W = [(x, y, k, A*(1 if i < n else a), o, p) for i, (x, y, k, A, o, p) in enumerate(s.W0)]
        for e, a_, b_ in zip(s.pal, ('#1c5a8c', '#24809f', '#2f9fae', '#63c3bb', '#9adfce'), ('#0f2631', '#173a47', '#1f515b', '#33777a', '#6aa9a3')): e.color = mixc(a_, b_, min(1, w*1.05))
def under(we, mood, yaw=88, furled=False, clear=(), keep=lambda x, y: True, amp=.4):
    s = Evergreen(we.sea, (0, 0), yaw); helm_station(s); s.voy = Free(amp); furled and furl(s); return s, Company(s, mood, clear=clear, keep=keep)
def chart():      # the captain rules the course: due north
    we = Weather(); tx, ty = -14.9, .0; s, co = under(we, 'calm', clear=((tx, ty, 1.7), (tx+2.2, ty, 1.9)), keep=lambda x, y: x < -11.9, amp=.1); CH.table(s, tx, ty, 90); cp = crew(s, 'captain', tx-.62, ty+.05, 90, 'calm'); sn = crew(s, 'senior', tx-.30, ty+.98, 40, 'calm'); be = crew(s, 'sailor_ben', tx-.25, ty-.98, 140, 'happy'); g = empty('quill', parent=cp.root); tube([(0, 0, 0), (.02, .05, .13)], [.004, .006], mat('quills', '#f4efe2'), 5, g); mesh('vane', [(.015, .03, .09), (.055, .07, .16), (.075, .13, .29), (.045, .12, .33), (.0, .07, .22)], [(0, 1, 2, 3, 4)], mat('quills', '#f4efe2'), parent=g); dc = DeckCam(s, 34, .5); fill = area((tx+2.2, ty-1.2, D(tx)+2.4), (tx, ty, D(tx)+.6), 2, 90, '#fff0d8'); fill.parent = s.root
    def f(t):
        we.at(t, 0); s.sail(t, 0, 5.5*t, 88, 1., 1.); we.sea.at(t, (0, 5.5*t)); co.at(t); u = ease(t, .3, 2.6); tip = Vector((lerp((.16, 0, 0), (.0, 0, 0), u).x-.02+.004*math.sin(t*23), lerp((-.66, 0, 0), (-.98, 0, 0), u).x, .700)); g.location = tip; q = osc(t, 1, 1.4)
        cp.pose(hl=(-.30, -.56, .72), hr=tuple(tip+Vector((.03, .07, .10))), bob=-.05+.005*q, lean=(17+5*u, 0, 0), head=(12-20*sm(t, 2.6, .5), 0, 4*q), fl=(-.12, .10, .055), fr=(.12, .02, .055)); act(cp, t, [(0, 'calm'), (2.7, 'happy')], look=((0, (0, -.6)), (2.6, (.1, .1))), blink=(1.1, 2.55))
        k = sm(t, .9, .5); sn.pose(hl=(-.28, -.06, .64), hr=mixv((.28, -.05, .64), (.10, -.62, .78+.012*q), k), bob=-.02, lean=(8+8*k, 0, 0), head=(8, 0, -6+4*q), fl=(-.12, .06, .055), fr=(.12, -.05, .055)); act(sn, t, [(0, 'calm'), (1.6, 'happy')], look=((0, (0, -.6)), (2.4, (.5, 0))), blink=(.7, 2.2))
        b = osc(t, 3, 2.); be.pose(hl=(-.16, -.42, .74), hr=(.16, -.42, .74), bob=-.04+.012*b, lean=(15, 3*b, 0), head=(6-10*sm(t, 2.5, .4), 0, 6*b), fl=(-.12, .08, .055), fr=(.12, .0, .055)); act(be, t, [(0, 'awe'), (1.9, 'happy')], look=((0, (0, -.5)), (2.5, (-.5, .2))), blink=(1.5, 3.0))
        k = ease(t, -.3, 3.6); dc.at((tx+1.75-.25*k, ty-.75+.55*k, D(tx)+1.62-.10*k), (tx-.25, ty+.02, D(tx)+.66+.06*k), 32, .12, t)
    return f
def guns():      # every man has a job: ram, haul, carry, scrub
    Company.TRIM = True
    we = Weather(); gx = 6.2; gy = S.half(gx)*.9-1.35; s, co = under(we, 'calm', clear=((gx, gy, 1.75), (gx-1.4, gy-1.5, 1.5)), amp=.1); C = [(Mate(s, i, e), j, a) for i, e, j, a in ((3, 'stern', CH.sponge, (gx-.05, gy-2.06, 180)), (6, 'happy', CH.polish, (gx-.62, gy+.1, 270)), (1, 'stern', haul, (gx+.75, gy-.95, 170)), (8, 'smirk', haul, (gx-.80, gy-1.05, 190)), (5, 'happy', CH.carry, (gx-3.9, gy-1.75, 90)), (2, 'happy', CH.mop, (gx-2.35, gy-.35, 60)), (4, 'calm', CH.carry, (gx-5.2, gy-1.55, 90)))]; J = [j(p, *a, i*1.37) for i, (p, j, a) in enumerate(C)]; CH.shot_pile(s, gx+1.45, gy-1.25); rm = mat('falls', '#b58a55', .3, .9); [tube([(gx+sx*.30, gy-.15, D(gx)+.35), (gx+sx*.80, gy-1.35, D(gx)+.46)], .014, rm, 6, s.root) for sx in (-1, 1)]; dc = DeckCam(s, 30, .5); fill = area((gx-2, gy-4., D(gx)+2.8), (gx, gy-.8, D(gx)+.6), 2.5, 110, '#fff0d8'); fill.parent = s.root
    def f(t):
        we.at(t+4, 0); s.sail(t+4, 0, 5.5*t, 88, 1., 1.); we.sea.at(t+4, (0, 5.5*t)); co.at(t); [j(t, s.att[0]) for j in J]; k = ease(t, -.3, 3.6); dc.at((gx-3.1+1.5*k, gy-3.3+.2*k, D(gx)+1.45-.15*k), (gx-.45+.25*k, gy-.35, D(gx)+.62), 27, .15, t)
    return f
def glass_():      # Ben has the long glass; above him the shrouds are full of men
    we = Weather(); x0 = -3.3; yb = S.half(x0)-.80; s, co = under(we, 'calm', clear=((x0, yb, 1.3), (x0+.2, yb-1.6, 1.6), (x0+1.2, yb-.9, .9)), amp=.1); be = crew(s, 'sailor_ben', x0, yb, 105, 'calm'); jo = crew(s, 'sailor_joe', x0-.80, yb+.05, 105, 'happy'); g = CH.glass(be); K_ = [climb(Mate(s, i, 'happy'), 1, 1, h, i*1.7, v=.5) for i, h in ((2, .6), (5, 2.1), (9, 3.7), (0, 5.4), (7, 7.1))]; dc = DeckCam(s, 30, .5); fill = area((x0-1.6, yb-2.6, D(x0)+2.2), (x0, yb, D(x0)+1), 1.6, 70, '#fff0d8'); fill.parent = s.root
    def f(t):
        we.at(t+8, 0); s.sail(t+8, 0, 5.5*t, 88, 1., 1.); we.sea.at(t+8, (0, 5.5*t)); co.at(t); [k_(t, s.att[0]) for k_ in K_]; be.place((x0, yb, D(x0)+.10), 84); be.pose(**CH.scope_pose(be, g, t, 1.2, .05, 8)); act(be, t, [(0, 'calm'), (1.2, 'happy')], look=((0, (0, 0)),), blink=(2.,)); q = osc(t, 2, 1.6); up = sm(t, 1.4, .7); jo.place((x0-.80, yb+.05, D(x0)+.10), 105); jo.pose(hl=(-.24, -.34, .88), hr=mixv((.24, -.34, .88), (.42, -.26, 1.46+.04*q), up), bob=-.01+.008*q, lean=(6-8*up, 2*q, 0), head=(-4-18*up, 0, 10*up+3*q)); act(jo, t, [(0, 'happy')], look=((0, (.3, 0)), (1.4, (.2, .8))), blink=(.9, 2.7))
        k = ease(t, .7, 3.9); dc.at((x0+.95-1.2*k, yb-1.80-.30*k, D(x0)+1.02+.05*k), lerp((x0+.05, yb+.1, D(x0)+.96), (x0+1.55, yb+.3, D(x0)+3.6), k), 27, .15, t)
    return f
def gather():      # one long look at the sky: a few white clouds, then more than a few, then no blue left
    we = Weather(); s, co = under(we, 'calm'); b = Birds(11, (0, 0, 30), (16, 40), 1.3); c = camera((0, 0, 10), (0, 1, 10), 24)
    def f(t):
        w = .02+.50*sm(t, .5, 6.3); y = 5.5*t; we.at(t, w, 2.2); s.sail(t, 0, y, 88, 1+.35*w, 1.+w); we.sea.at(t, (0, y)); co.at(t); b.at(t, (-6-9*t, y+6-3*t, 27+1.2*t)); q = ease(t, -.5, 7.5); fly(c, lerp((-46, -52, 7), (-37, -56, 9.5), q)+V3(0, y, 0), lerp((4, 14, 20), (6, 16, 24), q)+V3(0, y, 0), 23, .5*math.sin(t*.7))
    return f
def breeze():      # the first cool breath of it. the captain's smile goes before the light does
    we = Weather(); cl = ((-11.17, 0, .9), (-12.55, -1.15, .7), (-12.75, 1.25, .7), (-9.4, -.4, 1.2)); s, co = under(we, 'calm', clear=cl, keep=lambda x, y: x < -13.4 and x != -18.4); cp = crew(s, 'captain', -11.17, 0, 90, 'calm'); be = crew(s, 'sailor_ben', -12.55, -1.15, 85, 'happy'); sn = crew(s, 'senior', -12.75, 1.25, 95, 'calm'); dc = DeckCam(s, 24, .4); fill = area((-8.2, -.4, D(-9)+2.4), (-11.5, 0, D(-11)+.7), 3, 120, '#ffeccc'); fill.parent = s.root; [setattr(o, 'hide_render', True) for o in s.root.children if o.type == 'MESH' and (o.location-Vector((-9.95, .95, S.deckz(-11)))).length < .05]; ra = Rain(160, .9, (6, -3), op=.22)
    def f(t):
        w = .50+.14*sm(t, 0, 5.4); we.at(t+7, w, 2.6); s.sail(t, 0, 5.5*t, 88, 1.35+.3*w, 1.6); we.sea.at(t, (0, 5.5*t)); steady(s, t, 0, 9*math.sin(t*.9)); steer(cp, s, t); lk = sm(t, 1.1, .7); g = .5+.5*math.sin(t*2.3)
        cp.pose(head=(-6-15*lk+8*sm(t, 4.0, .6), 0, 16*lk-16*sm(t, 4.0, .6)), hl=cp.p['hl'], hr=cp.p['hr'], lean=(6, 0, 0), fl=(-.23, .07, .055), fr=(.23, -.02, .055), bob=-.05) if hasattr(cp, 'p') else None; act(cp, t, [(0, 'calm'), (1.7, 'worry'), (4.0, 'stern')], look=((0, (0, .1)), (1.0, (.5, .9)), (2.7, (-.4, .8)), (4.0, (0, .1))), blink=(.6, 2.5, 4.3))
        pt = sm(t, 1.9, .5)*(1-sm(t, 4.2, .6)); q = osc(t, 2, 1.8); be.pose(hl=(-.31, -.05, .66), hr=mixv((.31, -.05, .66), (.44, -.36, 1.44+.02*q), pt), bob=-.01+.01*q, lean=(-3*pt, 3*q, 0), head=(-14*sm(t, 1.5, .5)*(1-.6*sm(t, 4.1, .5)), 0, -14*pt+4*q), fl=(-.12, .05, .055), fr=(.12, -.05, .055)); act(be, t, [(0, 'happy'), (1.7, 'awe'), (3.2, 'worry')], look=((0, (.5, 0)), (1.5, (.4, .9)), (3.3, (.7, .1))), blink=(1.2, 3.6))
        q = osc(t, 5, 1.5); hh = sm(t, 2.5, .5); sn.pose(hl=(-.31, -.05, .66), hr=mixv((.31, -.05, .66), (.20, -.20, 1.46), hh), bob=.008*q, lean=(2*q, 3*q, 0), head=(-10*hh, 0, 16*hh+4*q), fl=(-.12, .05, .055), fr=(.12, -.05, .055)); act(sn, t, [(0, 'calm'), (2.4, 'worry')], look=((0, (-.3, 0)), (2.4, (-.3, .8))), blink=(.9, 3.9))
        co.at(t); fill.data.energy = 120-55*sm(t, 0, 5); k = ease(t, 0, 5.5); dc.at((-8.55-.10*k, -.70+.12*k, D(-9)+1.52), (-11.5, .06, D(-11.6)+.92), 24, .25+.25*k, t); ra.at(t, dc.c); ra.o.hide_render = t < 3.6
    return f
def freshen():      # the wind leans on her and the sea gets up to meet it
    we = Weather(foam=1.); s, co = under(we, 'storm', amp=.8); ra = Rain(600, 6., op=.09); c = camera((0, 0, 10), (0, 1, 10), 26); Bu = [Burst(s, (15.2, S.half(15.2)*.8+.1, .5), (18.6, .5, .8), a, 7.5, -3.2, 420, 20+i) for i, a in enumerate((.9, 3.3))]
    def f(t):
        w = .66+.17*sm(t, 0, 5); y = 6.5*t; we.at(t+13, w, 3.4); s.heel = -4-2*math.sin(t*1.1); s.sail(t+3, .3*t, y, 86, 1.9, 2.); we.sea.at(t+3, (0, y)); co.at(t); q = ease(t, -.3, 5.3); fly(c, lerp((-47, 30, 5.5), (-42, 40, 8.), q)+V3(0, y, .8*math.sin(t*1.2)), lerp((0, 6, 11), (0, 4, 12), q)+V3(0, y, 0), 25, 1.2*math.sin(t*.9)); [b.at(t, c) for b in Bu]; ra.at(t, c)
    return f
def roughen():      # canvas off her, the last light going, and she has to climb for every length
    we = Weather(foam=1.); s, co = under(we, 'storm', 82, True, amp=1.1); ra = Rain(900, 7., op=.12); li = Lightning([3.1], (-90, 420, 215), power=6); c = camera((0, 0, 10), (0, 1, 10), 24)
    def f(t):
        w = .84+.16*sm(t, 0, 4.6); y = 5*t; we.at(t+19, w, 4.); s.sail(t+8, 0, y, 82, 2., 2.4); we.sea.at(t+8, (0, y)); co.at(t); li.w = [(we.H['k'].node, 1-.28*w)]; li.at(t); q = ease(t, -.3, 5.3); fly(c, lerp((-40, -58, 9), (-46, -50, 12), q)+V3(0, y, 1.3*math.sin(t*1.1)), (6, y+12, 17), 23, 1.3*math.sin(t*.8)); ra.at(t, c)
    return f
class Dusk:      # the sun goes down in the west: on our left when we face north
    def __init__(s, e0=7.2, e1=5.2, T=11., az=0.):
        s.e = (e0, e1, T); s.H = heaven(5, (-1, 0, .1)); H = s.H; s.sun = sun(6, 0, 5.2, '#ff9a4a', .9); s.az = az
        for e, c in zip(H['base'], ('#ffb066', '#f58a62', '#a8688e', '#3b4a86')): e.color = hx(c)
        H['cloud'][0].color = hx('#8a4a78'); H['cloud'][1].color = hx('#ffa07a'); H['th'].default_value = .50; H['k'].default_value = 1.; set_haze(900, '#f0a078', .9); s.sea = Sea(CALM, (0, 0), 'calm', foam=.25)
        for e, c in zip([e for n in s.sea.o.data.materials[0].node_tree.nodes if n.bl_idname == 'ShaderNodeValToRGB' and len(n.color_ramp.elements) == 5 for e in n.color_ramp.elements], ('#1b3560', '#264a74', '#3a6484', '#7a7a92', '#d09a86')): e.color = hx(c)
    def at(s, t):
        a, b, T = s.e; el = R(a+(b-a)*t/T); az = R(s.az); d = Vector((-math.cos(el)*math.cos(az), -math.cos(el)*math.sin(az), math.sin(el))); s.H['sd'].default_value = d; s.sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.H['drift'].default_value = (.012*t, .02*t, .003*t); CN.SUN[0] = d
def sunset():      # the ship crosses the sun
    du = Dusk(); s = Evergreen(du.sea, (0, 0), 90); helm_station(s); s.voy = Free(.1); co = Company(s, 'calm'); b = Birds(12, (0, 0, 30), (14, 38), 1.4); c = camera((0, 0, 10), (0, 1, 10), 30)
    def f(t): du.at(t); y = -20+5.6*t; s.sail(t, 0, y, 90, 1., 1.); du.sea.at(t, (40, 0)); co.at(t); b.at(t, (-8, y+4, 30)); q = ease(t, -.5, 6.6); fly(c, (lerp((100, 0, 0), (88, 0, 0), q).x, 1.5*t-3, 6.5+1.0*q), (0, 1.5*t-3, 15.5), 30, .25*math.sin(t*.6)); focus(c, (0, 0, 10), 8)
    return f
def evening():      # nobody has anything to do for five minutes
    du = Dusk(6.0, 4.6, 6., 6.); s = Evergreen(du.sea, (0, 0), 90); helm_station(s); s.voy = Free(.1); xs = (-12.2, -11.35, -10.5, -13.15, -14.0); N_ = ('captain', 'sailor_ben', 'senior', 'sailor_joe', 'sailor_eli'); C = [crew(s, n, x, S.half(x)-.95, 180, 'calm') for n, x in zip(N_, xs)]; co = Company(s, 'calm', clear=((-12, 2.4, 2.9), (-12, .2, 2.4)), keep=lambda x, y: x < -14.9 or x > -9.4); dc = DeckCam(s, 34, .6); b = Birds(7, (-60, 40, 22), (10, 26), 1.3); f1 = area((-12.0, S.half(-12)+1.4, D(-12)+1.7), (-12, 1.4, D(-12)+.9), 1.6, 80, '#ffab5e'); f2 = area((-12, -2.6, D(-12)+2.8), (-12, 2, D(-12)+.8), 2.5, 45, '#9a86c8'); [setattr(o, 'parent', s.root) for o in (f1, f2)]
    def f(t):
        du.at(t); s.sail(t, 0, 5*t, 90, 1., 1.); du.sea.at(t, (-30, 5*t)); co.at(t); b.at(t, (-60, 34+5*t, 20))
        for i, (p, x) in enumerate(zip(C, xs)):
            q = osc(t, i, 1.1); p.place((x, S.half(x)-.95, D(x)+.10), 180); hy = (0, -62, 34, 0, 0)[i]*sm(t, 2.0+.1*i, .7)*(1-(.0 if i else 1)); r = dict(hl=(-.26, -.32, .86), hr=(.26, -.32, .86), bob=-.012+.008*q, lean=(8+q, 1.5*q, 0), head=(-4, 2*q, hy+3*q), fl=(-.11, .05, .055), fr=(.11, -.06, .055))
            if i == 0: k = sm(t, 1.4, .7); r.update(hl=mixv((-.26, -.32, .86), (-.70, -.10, .98), k), head=(-3, 0, 48*sm(t, 1.9, .6)*(1-sm(t, 4.0, .7))+2*q))
            if i == 1: pt = sm(t, .5, .5)*(1-sm(t, 1.9, .5)); r.update(hr=mixv((.26, -.32, .86), (.24, -.62, 1.16), pt), head=(-6, 0, -46*sm(t, 2.1, .5)*(1-sm(t, 3.8, .7))+3*q))
            if i == 3: r.update(hl=(-.30, -.05, .66), lean=(3, 5+2*q, 0))
            p.pose(**r); act(p, t, [(0, 'calm'), (.7+.4*i, 'happy')], look=((0, (0, .2)),), blink=(1.0+.33*i, 3.2+.2*i))
        k = ease(t, -.3, 5.6); x0 = -11.9; dc.at((x0+.9-.8*k, .10+.15*k, D(-12)+1.42), (x0-.25, 4.2, D(-12)+1.12), 27, .12, t); focus(dc.c, s.w((x0, S.half(x0)-.95, D(x0)+.7)), 4.)
    return f
def golden():      # what it does to their faces
    du = Dusk(4.8, 4.2, 6., 14.); s = Evergreen(du.sea, (0, 0), 90); helm_station(s); s.voy = Free(.1); xs = (-12.0, -11.05, -13.05); C = [crew(s, n, x, S.half(x)-.95, 180, 'calm') for n, x in zip(('captain', 'sailor_ben', 'senior'), xs)]; co = Company(s, 'calm', clear=((-12, 2.4, 2.2),), keep=lambda x, y: y < 1.2); dc = DeckCam(s, 40, .6); ky = area((-13.4, S.half(-12)+2.6, D(-12)+1.9), (-12, 2.4, D(-12)+1.0), .9, 260, '#ff9d4a'); fl = area((-10.0, S.half(-12)+1.6, D(-12)+.6), (-12, 2.4, D(-12)+.8), 1.6, 40, '#b98ad0'); rm = area((-11, -1.2, D(-12)+3.), (-12, 2.4, D(-12)+1.2), 1.2, 90, '#ff7f8e'); [setattr(o, 'parent', s.root) for o in (ky, fl, rm)]
    def f(t):
        du.at(t+3); s.sail(t, 0, 5*t, 90, 1., 1.); du.sea.at(t, (20, 5*t)); co.at(t)
        for i, (p, x) in enumerate(zip(C, xs)):
            q = osc(t, i, 1.2); p.place((x, S.half(x)-.95, D(x)+.36), 180); p.pose(hl=(-.24, -.36, .88), hr=(.24, -.36, .88), bob=-.012+.012*q, lean=(8+1.5*q, 1.5*q, 0), head=(-5+2*q, 2*q, (sm(t, 1.9, .6)*-34, sm(t, .7, .5)*40*(1-sm(t, 2.7, .5)), 6*q)[i]+2*q), fl=(-.11, .05, .055), fr=(.11, -.06, .055)); act(p, t, [(0, 'calm'), ((1.6, .4, 1.0)[i], 'happy')], look=((0, (.1, .1)), ((1.8, .6, 9)[i], ((-.5, 0), (.5, .2), (0, 0))[i])), blink=((1.3, .35, 2.2)[i], 3.2))
        k = ease(t, -.3, 4.3); x0 = -12.0; yr = S.half(x0); dc.at((x0-.55+.5*k, yr+2.35-.25*k, D(-12)+1.50), (x0, yr-.95, D(-12)+1.16), 38, .12, t); focus(dc.c, s.w((x0, yr-.95, D(x0)+1.)), 2.8)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); (film if what in ('sunset', 'evening', 'golden') else run)(shot, out, range(a, b, st), w, h, spp, th)
