"""Look prototypes. usage: proto.py <name> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from isl.storm import *; from isl.island import *; from isl.company import *; from isl.physics import *; from isl.speed import split_ink
def unhatch(s):   # clear gratings that would sit between lens and cast
    for o in s.root.children:
        if o.type == 'MESH' and o.data.vertices and not o.name.startswith(('sail', 'jib')):
            c = sum((Vector(q) for q in o.bound_box), Vector())/8+o.location
            if (2.4 < c.x < 5.4 or -3.7 < c.x < -1.7) and abs(c.y) < .95 and S.deckz(c.x)-.1 < c.z < S.deckz(c.x)+.6 and max(o.dimensions) < 3*BIG: o.hide_render = True
V3 = lambda *a: Vector(a)
def twister(p0, p1, T=6.):   # the funnel bears down on the ship
    return lambda t: tuple(a+(b-a)*max(-1.5, min(1.6, t/T)) for a, b in zip(p0, p1))
def storm_ship(path, yaw=80, speed=3.6, seed=0., T=9., **k):
    storm_sky(1.); sea = Sea(CROSS, (0, 0), 'storm'); s = Evergreen(sea, (0, 0), yaw); helm_station(s); furl(s); s.voy = Voyage(s, 0, 0, yaw, speed, tornado_wind(path, **k), T, seed=seed); sea.seed = seed; return sea, s
def seat(s, sp, path, t, cl=None):   # everything the storm moves, once per evaluated moment
    ride(s, t); sp.b = path(t); s.sea.extra[0] = sp.dimple(t); s.sea.at(t+s.sea.seed, s.p); sp.at(t)
    if cl: cl.at(t)
def tornado():   # she is caught broadside: heeled by the wind, dragged off her course, fighting back upright
    path = twister((64, 205), (44, 118)); sea, s = storm_ship(path, 76, seed=10.); sp = Spout(path(0)); cl = Clouds((42, 190)); sea.extra.append(None); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); co = Company(s, 'panic', clear=((-11.17, 0, .6),)); lo = Loose(s); ra = Rain(900, 7., op=.13); li = Lightning([1.9], (-10, 360, 215)); c = camera((0, 0, 10), (0, 1, 10), 30)
    def f(t):
        seat(s, sp, path, t, cl); steer(cp, s, t); co.at(t); lo.at(t); li.at(t); x, y = s.p; fly(c, (-60+.5*t+.35*x, -50+.45*y+1.0*t, 13+1.6*math.sin(t*.7)), (37+.45*x, 42+.45*y, 32), 17, 1.2*math.sin(t*.8)); ra.at(t, c)
    return f
def helm():   # the captain drives her: hands walking the wheel, the crew coming apart behind him
    path = twister((46, 150), (26, 92)); sea, s = storm_ship(path, 84, seed=7.); wet(); sp = Spout(path(0)); sea.extra.append(None); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); jo = crew(s, 'sailor_joe', -12.5, -.95, 75, 'shock'); el = crew(s, 'sailor_eli', -12.9, 1.2, 105, 'shock'); co = Company(s, 'panic', clear=((-11.17, 0, .8), (-12.5, -.95, .8), (-12.9, 1.2, .8), (-9.4, -.4, 1.1)), keep=lambda x, y: x < -11.4 and x != -18.4); dc = DeckCam(s, 24, .25); ra = Rain(650, 1., op=.30); li = Lightning([3.5], power=2.2); b = Burst(s, (-19, 4.4, D(-18)+.9), (-12, 4.8, D(-12)+.9), 1.5, 8.5, 4.6, 1100, 3)
    fill = area((-8.2, 0, D(-9)+2.6), (-11.5, 0, D(-11)+.7), 3, 170, '#bcd2dc'); fill.parent = s.root
    def f(t):
        seat(s, sp, path, t); steer(cp, s, t); act(cp, t, [(0, 'stern'), (1.45, 'strain'), (2.7, 'stern'), (4.2, 'strain')], look=((0, (0, .2)), (1.1, (-.7, .2)), (2.0, (0, .2))), blink=(1.65, 3.9), say=((2.75, 4.1),)); co.at(t); b.at(t, dc.c); li.at(t); rl = s.att[0]
        k = osc(t, 1, 5.4); jo.pose(hl=(-.30, -.14, 1.36), hr=(.30, -.14, 1.36), bob=-.06-.03*abs(k), lean=(5+5*osc(t, 2, 2.1), -rl*.8+3*k, 0), head=(-8+4*k, 0, 14*osc(t, 3, 2)), fl=(-.19, .05, .055), fr=(.19, -.04, .055)); act(jo, t, [(0, 'terror'), (.5, 'scream')], look=((0, (.6, .3)),), blink=(2.3,), say=((.4, 1.9), (2.5, 4.8)))
        w = s.voy.slide(t)*.8/BIG; m = osc(t, 4, 5.8); el.place((-12.9, max(.75, min(2.6, 1.15+w)), D(-12.9)), 100); el.pose(hl=(-.42-.06*m, -.14, 1.36+.08*osc(t, 5, 2)), hr=(.42+.06*m, -.14, 1.36-.08*osc(t, 5, 2)), bob=-.06+.03*m, lean=(-6, -rl*.7+4*m, 10*osc(t, 6, 2)), head=(-10, 0, 12*osc(t, 7, 2)), fl=(-.20, .05, .055+.05*max(0, m)), fr=(.20, -.05, .055+.05*max(0, -m))); act(el, t, [(0, 'scream')], look=((0, (-.5, .3)),), blink=(1.2, 3.6), say=((0, 1.4), (1.9, 3.6), (4., 6.)))
        dc.at((-8.95+.05*t, -.62, D(-9)+1.58), (-11.5, .10, D(-11.6)+.74), 24, .9+1.2*math.exp(-max(0, t-1.7)*1.6)*sm(t, 1.5, .3), t); ra.at(t, dc.c)
    return f
def ots():   # over the captain's shoulder at the wheel: the whole ship ahead of him, and the funnel beyond her bow
    path = twister((8, 190), (-12, 112)); sea, s = storm_ship(path, 86, seed=10.); wet(); sp = Spout(path(0)); cl = Clouds((0, 185)); sea.extra.append(None); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); co = Company(s, 'panic', clear=((-11.17, 0, .8),), keep=lambda x, y: x > -10.6); lo = Loose(s); dc = DeckCam(s, 22, .3); ra = Rain(650, 1., op=.30); r2 = Rain(500, 6., op=.10, seed=3); li = Lightning([1.3], (-40, 330, 160))
    fill = area((-15, 0, D(-15)+4), (-9, 0, D(-9)), 4, 260, '#bcd2dc'); fill.parent = s.root
    def f(t):
        seat(s, sp, path, t, cl); steer(cp, s, t); act(cp, t, [(0, 'stern')]); co.at(t); lo.at(t); li.at(t); dc.at((-13.55+.08*t, -.85, D(-13)+1.55), (-3, 1.35, D(-9)+1.25), 21, .8, t); ra.at(t, dc.c); r2.at(t, dc.c)
    return f
def deck():   # down in the waist: screaming, sliding, colliding as she rolls
    path = twister((46, 150), (26, 92)); sea, s = storm_ship(path, 84, seed=8.5); wet(); sp = Spout(path(0)); sea.extra.append(None); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); co = Company(s, 'panic', clear=((-11.17, 0, .6), (4.4, -.6, 1.25)), keep=lambda x, y: x < 3.3 and x != .4); lo = Loose(s); dc = DeckCam(s, 22, .2); ra = Rain(650, 1.2, op=.26); w = DeckWash(s, -7, 12, .6, 1, 3.8); b = Burst(s, (-8, 4.9, D(-7)+.9), (.5, 5.0, D(1)+.9), .5, 9.5, 5.2, 1200, 5); fill = area((5.6, 0, D(5)+3.6), (0, 0, D(1)), 4, 340, '#bcd2dc'); fill.parent = s.root
    def f(t):
        seat(s, sp, path, t); steer(cp, s, t); act(cp, t, [(0, 'stern')]); co.at(t); lo.at(t); w.at(t); b.at(t, dc.c); q = ease(t, 0, 5); dc.at(lerp((5.0, -.75, D(5)+1.62), (4.2, -.6, D(4)+1.50), q), (-4, .25, D(0)+.55), 22, .9, t); ra.at(t, dc.c)
    return f
def island_sky(): sky('#7ba6b8', '#dfe8df', .48, .95, '#f6f6ee', 7); sun(40, 30, 5.4, '#ffedc8', 1.); set_haze(720, '#cfe0dc', .95)
def reveal():
    island_sky(); sea = Sea(SWELL, (0, 120), 'bay', foam=.4); h = Hidden(); sea.extra.append(h.foamfn); s = Evergreen(sea, (-8, 92), 86); co = Company(s, 'alert'); c = camera((0, 0, 10), (0, 1, 10), 30); fg = FogBank([(-60, 205, 16, 260, 46, .75), (90, 190, 14, 240, 40, .7), (0, 160, 7, 300, 24, .7), (-10, 250, 20, 260, 44, .5), (-120, 300, 60, 260, 60, .5), (130, 330, 72, 260, 60, .5)])
    def f(t): s.sail(t, -31, 116+3*t, 88, .7, .6); sea.at(t, (0, 140)); h.at(t); co.at(t); q = ease(t, -1, 5); fg.at(t, 1-.45*q, 26*q); fly(c, lerp((-30, 4, 9), (-20, 18, 23), q), (-4, 262, 45), 33)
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
    sky('#3f86cc', '#bfe0ea', .55, 1., seed=3); sun(43, -52, 6.0, '#fff0cc', .6); set_haze(1150, '#a9d6e0'); sea = Sea(CALM, (0, 0), 'calm', foam=.3); s = Evergreen(sea, (0, 0), 84); b = Birds(9, (0, 0, 30), (18, 42), 1.3); c = camera((0, 0, 10), (0, 1, 10), 32); cp = crew(s, 'captain', -13.8, -.9, -60); co = Company(s, 'calm', clear=((-13.8, -.9, .7),))
    def f(t): y = 5.5*t; s.sail(t, .4*t, y, 84, 1., 1.); sea.at(t, (0, y)); b.at(t, (4, y+6, 27)); co.at(t); q = ease(t, -.6, 6); fly(c, lerp((58, -86, 52), (40, -52, 12), q)+V3(0, y, 0), (0, y+3, 9), 30)
    return f
def company():   # the size of her: along the waist from the forecastle, every man at work, sailors on every yard
    storm_sky(.8); sea = Sea(STORM, (0, 0), 'storm'); s = Evergreen(sea, (0, 0), 84); wet(.8); helm_station(s); c = camera((0, 0, 10), (0, 1, 10), 24); co = Company(s, 'storm'); cp = crew(s, 'captain', -9.35, 0, 90, 'stern'); ra = Rain(700, 2.2, op=.16)
    def f(t):
        s.sail(t, 0, 3.4*t, 84, 1.8, 2.2); sea.at(t, (0, 6)); co.at(t); k = swing(t, .7, .9); cp.pose(hl=(-.38, -.12, .80), hr=mixv((.36, -.10, .80), (.55, -.40, 1.36), k), bob=-.03+.01*math.sin(t*2), lean=(3, -s.att[0]*.6, 6*k)); act(cp, t, [(0, 'stern')], blink=(1.6,), say=((1., 3.),))
        q = ease(t, .5, 5.2); a = s.w(lerp((5.6, -5.6, 6.3), (24, -17, 12.5), q)); b_ = s.w(lerp((-5, 1.2, 4.2), (0, 0, 9.), q)); fly(c, a, b_, 23, .8*math.sin(t*.8)); ra.at(t, c)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (648, 1152, 4, 4))]
    import time; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); print('crew aboard', sum(type(p).__name__ == 'Person' for p in PERSONS)+sum(o.name.startswith('mate_root') for o in bpy.data.objects), 'objects', len(bpy.data.objects), flush=True); run(shot, out, range(a, b, st), w, h, spp, th)
