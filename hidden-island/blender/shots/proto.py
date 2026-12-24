"""Look prototypes. usage: proto.py <name> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from isl.storm import *; from isl.island import *; from isl.speed import split_ink
def unhatch(s):   # clear gratings that would sit between lens and cast
    for o in s.root.children:
        if o.type == 'MESH' and o.data.vertices and not o.name.startswith(('sail', 'jib')):
            c = sum((Vector(q) for q in o.bound_box), Vector())/8+o.location
            if (2.4 < c.x < 5.4 or -3.7 < c.x < -1.7) and abs(c.y) < .95 and S.deckz(c.x)-.1 < c.z < S.deckz(c.x)+.6 and max(o.dimensions) < 3: o.hide_render = True
D = S.deckz; V3 = lambda *a: Vector(a)
def tornado():   # extreme wide: the ship is a toy only in scale, never in weight
    storm_sky(1.); sea = Sea(STORM, (0, 40), 'storm'); s = Evergreen(sea, (0, 0), 80); sp = Spout((34, 205)); cl = Clouds((30, 215)); sea.extra.append(sp.dimple(0)); ra = Rain(900, 7., op=.13); li = Lightning([.75], (-70, 360, 215)); c = camera((0, 0, 10), (0, 1, 10), 30)
    def f(t):
        s.sail(t, -6+.5*t, 2+3.2*t, 74, 1.9, 2.4); sea.extra[0] = sp.dimple(t); sea.at(t, (0, 45)); sp.at(t); cl.at(t); li.at(t); fly(c, (-44+1.5*t, -112+2*t, 7+3.2*math.sin(t*.7)), (10, 60, 46), 24, 1.5*math.sin(t*.8)); ra.at(t, c)
    return f
def impact():   # looking aft: the wave breaks over the port rail behind the crew
    storm_sky(1.); sea = Sea(STORM, (0, 0), 'storm'); s = Evergreen(sea, (0, 0), 84); wet(); dc = DeckCam(s, 24); cp = crew(s, 'captain', 4.9, .1, 90, 'stern'); jo = crew(s, 'sailor_joe', 2.9, -1.75, 118, 'worry'); el = crew(s, 'sailor_eli', 3.1, 1.75, 60, 'shock'); b = Burst(s, (-5.5, 5, D(-4)+.9), (4.5, 5.0, D(4)+.9), .5, 9.5, 5.2, 1300, 3); b2 = Burst(s, (-3., 5, D(-3)+.6), (3., 4.8, D(3)+.7), .62, 6.5, 6.5, 700, 4, .2); w = DeckWash(s, -7, 12, .9, 1); ra = Rain(650, 1., op=.34); li = Lightning([1.6]); s.kick = lambda t: (-6*math.exp(-max(0, t-.55)*1.6)*(t > .55)*math.sin(max(0, t-.55)*3.2), 0, 0); unhatch(s); fill = area((9, 0, 9), (3, 0, 5), 4, 160, '#bcd2dc'); fill.parent = s.root
    def f(t):
        s.sail(t, 0, 3*t, 84, 2.2, 2.6); sea.at(t, (0, 6)); b.at(t, dc.c); b2.at(t, dc.c); w.at(t); li.at(t); k = ease(t, .5, .9); rl = s.att[0]
        cp.pose(hl=(-.42, -.18, .95+.2*k), hr=mixv(mixv((.40, -.15, .8), (.62, -.20, 1.42), k), (.66, -.42, .98), ease(t, 1.55, 1.95)), bob=-.05-.03*k, lean=(8*k-14*ease(t, 1.5, 1.9), -rl*.6, 16*ease(t, .8, 1.1)-34*ease(t, 1.5, 1.9)), head=(-6*k, 0, 14*ease(t, .7, .95)-30*ease(t, 1.4, 1.75)), fl=(-.19, .02, .055), fr=(.19, -.05, .055)); face(cp, 'stern' if t < .6 else 'shock' if t < 1.1 else 'talk' if (t*6.5) % 1.6 < .95 else 'stern', (0, 0), blinks(t, 2) or .72 < t < .9)
        jo.pose(hl=(-.05, -.42, 1.02), hr=(.12, -.46, 1.22), bob=-.10, lean=(-14-6*k, -rl*.6, 0), fl=(-.18, -.22, .055), fr=(.18, .12, .055)); face(jo, 'worry' if t < .6 else 'shock', (0, .2), blinks(t, 5)); el.pose(hl=(-.52, -.2, 1.15+.25*k), hr=(.50, .05, 1.0+.45*k), bob=-.06*k, lean=(-10*k, 16*k-rl*.6, 0), fl=(-.2, -.12, .055), fr=(.12, .16, .055+.12*k)); face(el, 'shock', (0, .1), False)
        dc.at((8.6, .15, D(8)+1.35), (4.0, .1, D(4)+1.45), 24, .6+2*k*math.exp(-max(0, t-.6)*2), t); ra.at(t, dc.c)
    return f
def ots():   # over the captain's shoulder: the funnel fills the sky ahead of the bow
    storm_sky(1.); sea = Sea(STORM, (0, 20), 'storm'); s = Evergreen(sea, (0, 0), 90); wet(); sp = Spout((2, 165)); cl = Clouds((2, 175)); sea.extra.append(sp.dimple(0)); dc = DeckCam(s, 24, .5); cp = crew(s, 'captain', 15.3, -1.2, 90, 'stern'); bn = crew(s, 'sailor_ben', 16.0, .15, 74, 'shock'); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('jib')]; ra = Rain(650, 1., op=.32); r2 = Rain(500, 6., op=.10, seed=3); li = Lightning([.9], (-50, 330, 160)); fill = area((8, 0, 13), (15, 0, 6), 4, 200, '#bcd2dc'); fill.parent = s.root
    def f(t):
        s.sail(t, 0, 3.2*t, 90, 2., 2.6); sea.extra[0] = sp.dimple(t); sea.at(t, (0, 30)); sp.at(t); cl.at(t); li.at(t); rl = s.att[0]; k = ease(t, 1.1, 1.5); cp.pose(hl=(-.40, -.12, .95), hr=mixv((.36, -.10, .80), (.60, -.30, 1.48), k), bob=-.05, lean=(5-3*k, rl*.6, 8*k), head=(-10, 0, 22*k), fl=(-.19, .03, .055), fr=(.19, -.05, .055))
        q = ease(t, .8, 1.25); bn.pose(hl=(-.34, -.22, 1.05+.1*q), hr=(.30, -.24, 1.0+.35*q), bob=-.05*q, lean=(-6*q, rl*.6, 0), head=(-12, 0, -50*q), fl=(-.15, .06, .055), fr=(.15, -.04, .055)); face(bn, 'shock' if t > .9 else 'worry', (-.5*q, .2), blinks(t, 2)); dc.at((11.9+.25*t, -1.35, D(14)+1.35+.03*t), (20, .75, D(14)+3.5), 22, .7, t); ra.at(t, dc.c); r2.at(t, dc.c)
    return f
def island_sky(): sky('#7ba6b8', '#dfe8df', .48, .95, '#f6f6ee', 7); sun(40, 30, 5.4, '#ffedc8', 1.); set_haze(720, '#cfe0dc', .95)
def reveal():
    island_sky(); sea = Sea(SWELL, (0, 120), 'bay', foam=.4); h = Hidden(); sea.extra.append(h.foamfn); s = Evergreen(sea, (-8, 92), 86); c = camera((0, 0, 10), (0, 1, 10), 30); fg = FogBank([(-60, 205, 16, 260, 46, .75), (90, 190, 14, 240, 40, .7), (0, 160, 7, 300, 24, .7), (-10, 250, 20, 260, 44, .5), (-120, 300, 60, 260, 60, .5), (130, 330, 72, 260, 60, .5)])
    def f(t): s.sail(t, 4, 112+3*t, 88, .7, .6); sea.at(t, (0, 140)); h.at(t); q = ease(t, -1, 5); fg.at(t, 1-.45*q, 26*q); fly(c, lerp((-30, 4, 9), (-20, 18, 23), q), (0, 262, 47), 37)
    return f
def falls():
    island_sky(); sea = Sea(CALM, (0, 330), 'bay', foam=0); h = Hidden(); sea.extra.append(h.foamfn); c = camera((0, 0, 10), (0, 1, 10), 34)
    def f(t): sea.at(t, (0, 340)); h.at(t, ease(t, 1.5, 2.1)*(1-ease(t, 2.4, 3.0))); q = ease(t, 0, 4); fly(c, lerp((-16, 262, 9), (-10, 292, 12), q), (0, h.yf, lerp((0, 0, 34), (0, 0, 22), q).z), 30)
    return f
def beach():
    island_sky(); sea = Sea(CALM, (-30, 260), 'bay', foam=0); h = Hidden(); sea.extra.append(h.foamfn); c = camera((0, 0, 10), (0, 1, 10), 30)
    def f(t): sea.at(t, (-35, 262)); h.at(t); fly(c, (-46+1.0*t, 268, 4.2), (-86, 299, 6.5), 27)
    return f
def sign():
    island_sky(); sea = Sea(CALM, (-30, 260), 'bay', foam=0); h = Hidden(); sea.extra.append(h.foamfn); c = camera((0, 0, 10), (0, 1, 10), 40)
    def f(t): sea.at(t, (-35, 262)); h.at(t); bpy.context.view_layer.update(); m = h.sg.matrix_world; fly(c, m@V3(.9-.2*t, -3.6, 1.35), m@V3(0, 0, .98), 34)
    return f
def calm():
    sky('#3f86cc', '#bfe0ea', .55, 1., seed=3); sun(43, -52, 6.0, '#fff0cc', .6); set_haze(1150, '#a9d6e0'); sea = Sea(CALM, (0, 0), 'calm', foam=.3); s = Evergreen(sea, (0, 0), 84); b = Birds(9, (0, 0, 30), (18, 42), 1.3); c = camera((0, 0, 10), (0, 1, 10), 32); cr = [crew(s, *a) for a in (('captain', -13.8, -.9, -60), ('sailor_mack', -3.5, -2.6, -20), ('sailor_joe', 5, -2.9, 20), ('sailor_sam', 12.5, -2, 0), ('sailor_gus', -6.2, 2.3, 60))]
    def f(t): y = 5.5*t; s.sail(t, .4*t, y, 84, 1., 1.); sea.at(t, (0, y)); b.at(t, (4, y+6, 27)); q = ease(t, -.6, 6); fly(c, lerp((58, -86, 52), (40, -52, 12), q)+V3(0, y, 0), (0, y+3, 9), 30)
    return f
what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (648, 1152, 4, 4))]
import time; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); run(shot, out, range(a, b, st), w, h, spp, th)
