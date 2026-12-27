"""After the wave. The compass | the flag | the run | wake up | every hand | under way | the mark on the map | land! | how big it is | the boat, and the six. usage: as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge import *; from isl.ruin import *; import isl.chores as CH; from isl.company import run_, flee, climb
GREY = dict(fog=62, power=1.6, top='#93adb6', cloud=.8, cool='#a3bac1')
def after(mood='alert', clear=(), keep=lambda x, y: False, x=0., y=-60., hole=False, dk=lambda x, y: True, **k):
    """The deck the morning after: grey light, broken ship, bows to the west."""
    Company.NOMAST = (2,); A, sea, h, s, co = deckset(y, 0, mood, clear, keep, broken=False, **{**GREY, **k}); Company.NOMAST = (); top = wreck(s, hole=hole, keep=dk); s.top = top; s.flags = [(o, o.rotation_euler.copy()) for o in s.root.children if o.name.startswith('flag')]; return A, sea, h, s, co
def west(s, sea, t, v=1.2, x0=0., y=-60, yaw=180, wind=.9): s.sail(t, x0-v*t, y, yaw, .5, .6); sea.at(t, (x0, y+0)); [setattr(o, 'rotation_euler', (0, 0, R(5*math.sin(t*1.9+i)))) for i, (o, e) in enumerate(s.flags)]; [setattr(m, 'strength', b*wind) for m, b in zip(s.mod, s.base)]
def ship_of(p, v): return Matrix.Translation(p.root.location)@p.root.rotation_euler.to_matrix().to_4x4()@Matrix.Scale(p.scale, 4)@Vector(v)
def sleepers(s, L=None, n=26, seed=0, x0=-20, x1=-9.6, avoid=lambda x, y: False):
    r = random.Random(seed); L = [] if L is None else L
    for i in range(400):
        x = r.uniform(x0, x1); w = S.half(x)*.86-.6; y = r.uniform(-w, w)
        if len(L) >= n: break
        if avoid(x, y) or any(math.hypot((x-a[1])*.8, y-a[2]) < .62 for a in L) or math.hypot(x+13, y) < .8 or math.hypot(x+10.9, y) < .6: continue
        L.append((Mate(s, i % 10, 'calm'), x, y, r.uniform(-25, 25), r.choice((-1, 1)), i))
    for p, x, y, yw, sd, i in L: act(p, 0, [(0, 'calm')], shut=1.) if hasattr(p, 'expr0') else None
    return L
def rest(L, t):
    for p, x, y, yw, sd, i in L: q = math.sin(t*1.5+i); WV.lying(p, x, y, yw, sd); p.pose(hl=(-.24, -.26-.05*(i % 3), .74+.10*(i % 2)), hr=(.24, -.18, .60+.12*(i % 3)), lean=(6+5*(i % 3)+1.2*q, 0, 0), head=(6, 0, 0), fl=(-.10, -.16*(i % 3), .10), fr=(.12, .06, .06))
def held(s, cp, r=.15): c = WV.Compass(s, 0, 0, r, .13, parent=cp.root); c.g.location = (0, -.36, .95); c.g.rotation_euler = (R(-30), 0, 0); c.g.scale = (1, 1, .5); c.crack(9); return c
HOLD = dict(hl=(-.17, -.34, .93), hr=(.17, -.34, .93))
def lamp3(s, a, b, k=(70, 90, 120)):      # key from the left, soft from the right, a cold edge from behind; a, b in ship units
    a, b = Vector(a), Vector(b); v = (b-a); v.z = 0; v.normalize(); w = Vector((-v.y, v.x, 0)); o = [area(b-v*1.6+w*1.5+Vector((0, 0, 1.2)), b, 1.2, k[0], '#ffd9ac'), area(b-v*1.5-w*1.8+Vector((0, 0, .8)), b, 2.4, k[1], '#a9c6d6'), area(b+v*1.8+w*.8+Vector((0, 0, 1.5)), b, .9, k[2], '#cfe4ee')]; [(setattr(q, 'parent', s.root), setattr(q, 'visible_glossy', False)) for q in o]; return o
# ---------------------------------------------------------------- the compass, the flag
def needle():      # over the captain's shoulder: the card swings, hangs, and settles on W. a knock on the glass; W again
    A, sea, h, s, co = after(); cp = crew(s, 'captain', -11.6, -.2, 0, 'stern'); cm = held(s, cp, .17); cm.g.location = (0, -.60, .92); cm.g.rotation_euler = (R(-2), 0, 0); L = sleepers(s, n=22, avoid=lambda x, y: math.hypot(x+11.6, y+.2) < 1.1); dc = DeckCam(s, 40, .8); lamp3(s, (-11.6, .8, D(-11)+1), (-11.6, -.45, D(-11)+.65), (26, 30, 0))
    def f(t):
        west(s, sea, t); rest(L, t); kn = bump_(t, 1.75, .12, .16)+bump_(t, 2.1, .12, .16); b = osc(t, 1, 1.6); cp.place((-11.6, -.2, D(-11.6)), 0); cp.pose(hl=(-.19, -.56, .90), hr=mixv((.19, -.56, .90), (.13, -.60, 1.04-.05*kn), sm(t, 1.35, .3)*(1-sm(t, 2.4, .35))), bob=-.02+.006*b, lean=(0, 0, 0), head=(-4, 0, 4*b), fl=(-.13, .05, .055), fr=(.13, -.04, .055)); cm.turn(180); z = cm.card.rotation_euler[2]
        cm.card.rotation_euler = (R(1.5*math.sin(t*4)), R(1.5*math.cos(t*3.3)), z+R(118*math.exp(-t*2.1)*math.cos(t*4.6)+15*math.exp(-max(0, t-1.8)*2.2)*math.sin(max(0, t-1.8)*10)*(t > 1.8))); q = ease(t, 0, 2.8); C_ = ship_of(cp, (0, -.60, .92)); dc.at(C_+Vector((-.05+.03*q, .03, .50-.09*q)), C_+Vector((0, 0, .0)), 40, .25, t); focus(dc.c, s.w(C_), 6.3)
    return f
def bump_(t, a, u, d): return sm(t, a, u)*(1-sm(t, a+u, d))
def cmpface():      # the eyes go from the glass, to nothing, to the masthead
    A, sea, h, s, co = after(); cp = crew(s, 'captain', -11.6, -.2, 0, 'stern'); cm = held(s, cp); L = sleepers(s, n=26, seed=4, avoid=lambda x, y: math.hypot(x+11.6, y+.2) < 1.0 or (y < -.2 and abs(x+11.6) < 1.6)); dc = DeckCam(s, 34, .8); lamp3(s, (-11.6, -2, D(-11)+1), (-11.6, -.2, D(-11)+.95))
    def f(t):
        west(s, sea, t+3); rest(L, t+3); b = osc(t, 1, 1.8); u = sm(t, 1.65, .5); j = swing(t, .75, .3); cp.place((-11.6, -.2, D(-11.6)), 0); cp.pose(hl=HOLD['hl'], hr=HOLD['hr'], bob=-.03+.02*j+.007*b, lean=(8-9*j, 0, 0), head=(16-12*j-20*u, 0, 3*b+14*u), fl=(-.13, .05, .055), fr=(.13, -.04+.05*j, .055)); cm.turn(180); act(cp, t, [(0, 'stern'), (.65, 'shock'), (1.7, 'awe')], look=((0, (0, -.75)), (1.55, (.35, .75))), blink=(.45, 1.5), say=((.9, 1.2),)); q = ease(t, 0, 2.6); dc.at((-11.75+.05*q, -1.72+.12*q, D(-11)+.98), (-11.6, -.2, D(-11)+.93), 34, .3, t); focus(dc.c, s.w((-11.6, -.35, D(-11)+1.)), 2.6)
    return f
def flagwest():      # the flag at the end of the gaff, streaming to the left of the picture, which is west; the captain's arm goes the same way
    A, sea, h, s, co = after(); cx = -18.2; cp = crew(s, 'captain', cx, 1.3, 0, 'shock'); L = sleepers(s, n=16, seed=2, avoid=lambda x, y: math.hypot(x-cx, y-1.3) < 1.0); dc = DeckCam(s, 30, .8); P = min((o for o, e in s.flags), key=lambda o: o.location.x); P.scale = [1.35]*3; P.location.z -= 5.4; P.location.x -= .3; Z = P.location.z; M_ = S.mats(); ink(tube([(-13.2, 0, D(-13)+6.2), (P.location.x-.15, 0, Z+.25)], [.13, .09], M_['spar'], 10, s.root), .02); tube([(P.location.x, 0, Z+.2), (P.location.x-.1, 0, D(-19)+.6)], .02, M_['ropel'], 6, s.root)
    def f(t):
        west(s, sea, t+6, wind=1.25); rest(L, t+6); b = osc(t, 1, 1.8); u = swing(t, .95, .5); cp.place((cx, 1.3, D(cx)), 12); cp.pose(hl=(-.27, -.07, .62), hr=mixv((.27, -.05, .62), (.66, -.16, 1.20+.01*b), u), bob=-.01+.006*b, lean=(-5, 0, 6*u), head=(-20, 0, 14*u+2*b), fl=(-.13, .05, .055), fr=(.13, -.04, .055)); q = ease(t, 0, 2.9); dc.at((cx+.9-.1*q, 4.9-.2*q, D(-18)+1.45), (cx+.9, 0, D(-18)+2.25+.25*q), 23, .3, t)
    return f
# ---------------------------------------------------------------- the assistant captain
SN = (-17.3, -.15)
def run_to():      # between the sleepers, as fast as the legs will go
    A, sea, h, s, co = after(); cp = crew(s, 'captain', -10, -.2, 270, 'shock'); sn = crew(s, 'senior', *SN, 0, 'calm'); L = sleepers(s, [(sn, SN[0], SN[1], 4, 1, 3)], 24, 6, avoid=lambda x, y: abs(y+.35) < .85 and x > -17.0 or (x < -17.7 and abs(y) < 1.3) or math.hypot(x-SN[0], y-SN[1]) < 1.0); dc = DeckCam(s, 27, .8); act(sn, 0, [(0, 'worry')], shut=1.); lamp3(s, (-19, -.3, D(-18)+1), (-15.5, -.3, D(-15)+.9), (90, 90, 160))
    def f(t):
        west(s, sea, t+9); rest(L, t+9); T = 2.05; v = 3.1; X0 = -11.6; u = min(t, T)
        walk(cp, u, (X0, -.42), 270, v, .92, carry=((-.34, -.10+.20*math.sin(u*10.6), .86), (.34, -.10-.20*math.sin(u*10.6), .86))); k = sm(t, T-.05, .35)
        if t > T-.05: X_ = cp.root.location.x; cp.place((X_-.12*k, -.42+.10*k, D(X_)-0), 270-70*k); cp.pose(hl=mixv((-.34, -.10, .86), (-.18, -.40, .52), k), hr=mixv((.34, -.10, .86), (.18, -.40, .52), k), bob=-.03-.30*k, lean=(10+18*k, 0, 0), head=(10*k, 0, 0), fl=(-.12, -.10*k, .055), fr=(.12, .28*k, .055))
        act(cp, t, [(0, 'shock'), (.9, 'shout')], look=((0, (0, -.2)), (T, (0, -.6))), blink=(1.3,), say=((.7, 1.6),)); q = ease(t, 0, 2.6); dc.at((-19.3-.1*q, -.75, D(-18)+.62+.10*q), (-15.6, -.35, D(-16)+.62-.10*q), 26, .7, t); focus(dc.c, s.w((lerp((-13.5, 0, 0), (-17, 0, 0), q).x, -.3, D(-15)+.5)), 4.5)
    return f
def shaken():      # wake up. wake up!  and at last the eyes open
    A, sea, h, s, co = after(); cp = crew(s, 'captain', -16.95, .62, 0, 'worry'); sn = crew(s, 'senior', *SN, 0, 'calm'); L = sleepers(s, n=18, seed=9, avoid=lambda x, y: math.hypot(x-SN[0], (y-.2)*1.0) < 1.35 or (y < -.6 and abs(x-SN[0]) < 1.6)); dc = DeckCam(s, 30, .8); lamp3(s, (-17.1, -2.4, D(-17)+1), (-17.0, .3, D(-17)+.5), (80, 80, 150))
    def f(t):
        west(s, sea, t+12); rest(L, t+12); b = osc(t, 1, 1.8); sh = (bump_(t, .15, .15, .95)+bump_(t, 1.75, .12, 1.0))*math.sin(t*17); up = sm(t, 3.35, .8); wk = sm(t, 3.05, .3); k = sn.scale
        sn.root.location = (SN[0]+.012*sh, SN[1], D(SN[0])+.17*k+.02*up); sn.root.rotation_euler = (Matrix.Rotation(R(4), 3, 'Z')@Matrix.Rotation(R(84-24*up+3.5*sh), 3, 'Y')).to_euler(); sn.pose(hl=lerp(V3(-.22, -.30, .78), V3(-.18, -.40, 1.0), up), hr=lerp(V3(.24, -.22, .62), V3(.34, -.24, .58), up), lean=(8+b, 0, 0), head=(8-10*up, 5*sh, 8*up), fl=(-.10, -.24, .14), fr=(.12, .05, .06)); act(sn, t, [(0, 'calm'), (3.0, 'worry'), (4.0, 'shock')], look=((0, (0, 0)), (3.4, (.4, .4))), blink=(3.75,), shut=1-wk)
        ck = sm(t, 1.15, .3)*(1-sm(t, 1.6, .2)); rl = sm(t, 3.3, .5); cp.place((-16.98, .52, D(-17)), -4); w1 = ship_of(sn, (.10, .05, .82)); w2 = ship_of(sn, (.12, .05, .60)); cp.pose(hl=grab(cp, w1)+V3(.0, 0, .08+.05*ck), hr=grab(cp, w2)+V3(0, 0, .08), bob=-.335+.01*b, lean=(26+3*sh-7*ck-5*rl, 0, 2*sh), head=(12-10*ck+4*rl, 0, -6+24*ck), fl=(-.13, -.12, .055), fr=(.14, .30, .055)); act(cp, t, [(0, 'worry'), (.2, 'shout'), (1.2, 'worry'), (1.8, 'shout'), (3.25, 'awe'), (3.9, 'happy')], look=((0, (.15, -.6)), (1.2, (.7, 0)), (1.65, (.15, -.6))), blink=(1.05, 3.2), say=((.2, 1.0), (1.8, 2.7), (4.0, 4.6))); q = ease(t, 0, 5); dc.at((-17.35+.12*q, -2.15+.22*q, D(-17)+.60), (-17.02, .2, D(-17)+.40), 30, .3, t); focus(dc.c, s.w((-17, .1, D(-17)+.4)), 3.2)
    return f
# ---------------------------------------------------------------- every hand to a place
def orders():      # from below, in the crowd: the captain at the rail of the quarterdeck, and the deck comes to life
    st = lambda x, y: (x < -9.5 and abs(y) > 1.1) or (x > -8 and x < -5.2 and abs(y) > 2.2); A, sea, h, s, co = after('storm', ((-9.35, 0, .7), (-9.4, 1.25, .5)), st, fog=80, power=2.6); HB = .46; ink(box((.62, .74, HB), (-9.42, -.05, D(-9)+HB/2), S.mats()['deck'], .02, parent=s.root), .015); [setattr(o, 'hide_render', True) for o in s.root.children if o.type == 'MESH' and -9.4 < o.location.x < -8 and .6 < o.dimensions.y < 4 and o.dimensions.z < 1.2 and abs(o.location.y) < .1 and 'nam' in o.name.lower()]; print('front', [(o.name, tuple(round(v, 2) for v in o.location), tuple(round(v, 2) for v in o.dimensions)) for o in s.root.children if o.type == 'MESH' and -9.3 < o.location.x < -8.2][:12]); cp = crew(s, 'captain', -9.35, -.05, 90, 'stern'); sn = crew(s, 'senior', -9.45, 1.25, 80, 'stern'); dc = DeckCam(s, 27, .8); lamp3(s, (-6.6, 0, D(-9)+1), (-9.35, 0, D(-9)+.9), (150, 120, 190)); r = random.Random(3); M = []
    for i, (x, y, a, yaw) in enumerate(((-6.7, -.95, .95, 40), (-6.5, .85, 1.2, 140), (-5.9, -.25, 1.6, 85), (-5.6, 1.35, 1.35, 120), (-5.7, -1.6, 1.0, 60), (-7.2, 1.75, 1.75, 100), (-7.2, -1.9, 1.5, 75), (-5.2, .45, 1.85, 95))): M.append((Mate(s, (i*3+1) % 10, ('stern', 'worry', 'shock')[i % 3]), x, y, a, yaw, i))
    def f(t):
        west(s, sea, t+20); co.at(t); b = osc(t, 1, 2); p1 = swing(t, .35, .35)*(1-sm(t, 1.35, .3)); p2 = swing(t, 1.5, .35)*(1-sm(t, 2.5, .3)); p3 = swing(t, 2.7, .4)
        cp.root.location.z = D(-9.35)+HB; cp.pose(hl=mixv(mixv((-.27, -.08, .64), (-.62, -.22, 1.24), p1), (-.36, -.24, .90), p3), hr=mixv(mixv((.27, -.08, .64), (.62, -.22, 1.24), p2), (.16, -.62, 1.36), p3), bob=-.01+.01*b+.03*(p1+p2+p3), lean=(6+5*p3, 0, 9*p2-9*p1), head=(4-4*p3, 0, 16*p2-16*p1), fl=(-.15, .05, .055), fr=(.15, -.10, .055)); act(cp, t, [(0, 'stern'), (.4, 'shout'), (1.4, 'shout'), (2.65, 'shout')], look=((0, (0, -.2)), (.4, (-.5, -.2)), (1.5, (.5, -.2)), (2.7, (0, .1))), blink=(.3, 1.4, 2.6), say=((.4, 1.25), (1.5, 2.4), (2.7, 3.7)))
        breathe(sn, t, 5, .2, hr=mixv((.27, -.05, .62), (.14, -.30, 1.40), swing(t, 2.95, .35))); act(sn, t, [(0, 'worry'), (1.5, 'stern')], look=((0, (.4, 0)), (1.6, (0, -.2))), blink=(1.0, 2.7))
        for p, x, y, a, yaw, i in M:
            j = swing(t, a-.35, .3)
            if t < a: p.place((x, y, D(x)), 270); p.pose(hl=(-.27, -.06, .62+.02*b), hr=mixv((.27, -.05, .62), (.12, -.28, 1.40), j), bob=-.02+.03*j, lean=(-2, 0, 3*osc(t, i, 1.5)), head=(-14, 0, 5*osc(t, i+1, 1.2)), fl=(-.12, .04, .055), fr=(.12, -.04, .055))
            else: u = t-a; tn = sm(t, a, .28); sd = 1 if i % 2 else -1; walk(p, u, (x, y), 270+sd*(100+20*(i % 3))*tn, 2.1, .72, phase=.2*i); 
        q = ease(t, 0, 4); dc.at((-4.6-.35*q, -.62+.25*q, D(-9)+.10+.04*q), (-9.4, .16, D(-9)+.62), 33, .5, t); focus(dc.c, s.w((-9.35, 0, D(-9)+.9)), 5.6)
    return f
def underway():      # one good sail and a half, and the men do the rest
    Company.NOMAST = (2,); A = dawn(16, 146, 3.4, dist=150, low=.55, hs=40, cap=.94, top='#8fb0bb', cloud=.7, cool='#a5bcc2'); sea = Sea(GLASS, (0, 0), 'grey', foam=.3); s = Evergreen(sea, (0, 0), 180); wet(.6); helm_station(s); furl(s); s.wk = .7; co = Company(s, 'storm'); Company.NOMAST = (); wreck(s, deck=True); s.flags = [(o, 0) for o in s.root.children if o.name.startswith('flag')]; c = camera((0, 0, 10), (0, 1, 10), 30); fg = FogBank([(-60, 60, 8, 180, 22, .7), (40, 90, 10, 200, 26, .7), (-20, 130, 16, 260, 40, .8)], '#d5dfe0'); b = Birds(4, (0, 0, 24), (12, 26), 1.3, seed=3); fill = area((-26, -34, 14), (0, 0, 5), 9, 2600, '#d8e6ea'); fill.visible_glossy = False
    def f(t):
        x = 10-3.6*t; west(s, sea, t, 3.6, 10, 0, 180, 1.1); s.sail(t, x, 0, 181+1.5*math.sin(t*.6), .8, .8); s.root.rotation_euler[0] += R(4); bpy.context.view_layer.update(); sea.at(t, (0, 0)); co.at(t); fg.at(t, 1, 3*t); b.at(t, (-6, 6, 24)); q = ease(t, -.5, 5); fly(c, lerp((-50, -38, 5.0), (-54, -31, 7.0), q), lerp((3, 0, 12.0), (-6, 0, 11.5), q), 23, .5*math.sin(t*.6)); fill.location = (x-24, -34, 14)
    return f
# ---------------------------------------------------------------- the map
TX, TY = -15.0, 0.
def maproom(n=1., clear=1.7):      # the chart table by the wheel; low light, one lantern
    A, sea, h, s, co = after('alert', ((TX, TY, clear), (TX+2.2, TY, 1.9)), lambda x, y: x < -10.5 and math.hypot(x-TX, y) < 6 and x < TX-1.5, dk=lambda x, y: math.hypot(x-TX, y) > 1.4, fog=34, power=.9, top='#5f7d88', cloud=.9, cool='#6f8d99'); g = CH.table(s, TX, TY, 90)
    for o in g.children_recursive:
        if o.name.startswith('chart'): m = o.data.materials[0]; nd = next(q for q in m.node_tree.nodes if q.bl_idname == 'ShaderNodeTexImage'); nd.image = bpy.data.images.load(os.path.join(CH.ART_, 'chart2.png'))
        if o.name.startswith('dividers') or (o.parent and o.parent.name.startswith('dividers')): o.hide_render = True
    for o in g.children_recursive:
        if o.name.startswith('chart'): o.location.z += .012
    lg = empty('lamp', (.46, -.22, .69), g); br = mat('gold', '#e6a92c', .2, .3, .55); ink(lathe([(.001, 0), (.065, 0), (.07, .02), (.05, .035), (.05, .04)], br, 20, lg), .005); lathe([(.045, .04), (.055, .10), (.04, .17)], mat('glassl', '#ffd98a', .1, .1, emit=1.2), 20, lg); ink(lathe([(.045, .17), (.05, .185), (.02, .22), (.001, .23)], br, 20, lg), .005); sphere(.022, (0, 0, .10), mat('flamel', '#ffd46a', .1, .3, emit=14), 12, (1, 1, 1.7), lg)
    l = link(bpy.data.objects.new('lanternl', bpy.data.lights.new('lanternl', 'POINT')), g); l.location = (.30, -.10, 1.02); l.data.color = hx('#ffb35c')[:3]; l.data.shadow_soft_size = .08; l.data.energy = 30; bpy.context.view_layer.update(); return A, sea, h, s, co, g, l
def onmap(g, px, py, z=.70):      # a pixel of the chart -> ship units
    M = Matrix.Translation(g.location)@g.rotation_euler.to_matrix().to_4x4()@Matrix.Diagonal(Vector((*g.scale, 1))); return M@Vector(((px/1500-.5)*1.12, (.5-py/1050)*.74, z))
def flick(l, t, e=30): l.data.energy = e*(1+.10*math.sin(t*11)+.07*math.sin(t*17.3+1)+.05*math.sin(t*29))
TRK = ((0, (660, 330)), (1.0, (600, 380)), (2.2, (470, 430)), (3.1, (425, 440)))
def fing(t, a=0.):
    K = TRK; t = t-a
    if t <= 0: return K[0][1]
    for (t0, p0), (t1, p1) in zip(K, K[1:]):
        if t < t1: k = sm(t, t0, t1-t0); return tuple(x+(y-x)*k for x, y in zip(p0, p1))
    return K[-1][1]
def navigator(el, g, t, a):      # bent over the chart, one finger feeling its way west
    tip = onmap(g, *fing(t, a)); q = osc(t, 3, 1.5); el.place((TX-.44, TY+.02, D(TX)), 90); h_ = grab(el, tip); el.pose(hl=grab(el, onmap(g, 1080, 70))+V3(0, 0, .05), hr=h_+V3(-.01, .05, .085), bob=-.06+.004*q, lean=(24, 0, 4), head=(12, 0, 6+3*q), fl=(-.12, .10, .055), fr=(.12, .02, .055))
def mapview():      # the captain: find me land. the navigator bends over the table
    A, sea, h, s, co, g, l = maproom(); el = crew(s, 'sailor_eli', TX-.6, TY, 90, 'worry'); cp = crew(s, 'captain', TX-.42, TY-1.05, 130, 'stern'); sn = crew(s, 'senior', TX-.35, TY+1.10, 45, 'worry'); dc = DeckCam(s, 32, .8); rim = area((TX-2.2, 1.2, D(TX)+2.2), (TX-.5, 0, D(TX)+.9), 1., 60, '#9fc6dc'); rim.parent = s.root; fr = area((TX+2.6, -1., D(TX)+1.8), (TX-.5, 0, D(TX)+.7), 2, 34, '#b5cbd4'); fr.parent = s.root
    def f(t):
        west(s, sea, t+30); co.at(t); flick(l, t); navigator(el, g, t, 1.5); act(el, t, [(0, 'worry'), (2.4, 'stern'), (3.6, 'worry')], look=((0, (0, -.6)),), blink=(.8, 2.1, 3.5)); b = osc(t, 1, 1.6); u = swing(t, .25, .4)*(1-sm(t, 1.7, .5)); cp.pose(hl=(-.26, -.12, .66), hr=mixv((.27, -.10, .66), (.10, -.62, .98), u), bob=-.02+.006*b, lean=(8+4*u, 0, 0), head=(9, 0, 3*b), fl=(-.12, .06, .055), fr=(.12, -.05, .055)); act(cp, t, [(0, 'stern')], look=((0, (-.2, -.4)),), blink=(1.0, 3.1), say=((.3, 1.7),)); breathe(sn, t, 6, .5, hl=(-.12, -.36, .80), lean=(12, 0, 0), head=(8, 0, 4*b)); act(sn, t, [(0, 'worry')], look=((0, (.1, -.6)),), blink=(1.7, 3.8))
        q = ease(t, -.3, 4.6); dc.at((TX+1.95-.45*q, TY-.62+.42*q, D(TX)+1.42-.06*q), (TX-.35, TY+.02, D(TX)+.62), 32, .2, t); focus(dc.c, s.w((TX-.5, 0, D(TX)+.8)), 4)
    return f
def mark():      # the finger crosses the empty sea. the light gets there first
    A, sea, h, s, co, g, l = maproom(); el = crew(s, 'sailor_eli', TX-.6, TY, 90, 'worry'); dc = DeckCam(s, 38, 1.); l.data.energy = 9
    def f(t):
        west(s, sea, t+34, .8); s.root.rotation_euler[0] *= .3; bpy.context.view_layer.update(); navigator(el, g, t, .1); u = sm(t, 1.6, 2.2); pl = onmap(g, 690-330*u, 330+110*u, .95); l.parent = s.root; l.location = pl; flick(l, t, 5.5+2.0*u)
        k = ease(t, .3, 3.4); z = ease(t, 2.6, 5.6); P = lerp(onmap(g, 640, 360), onmap(g, 300, 500), k); H_ = .46-.19*z; back = (onmap(g, 0, 1050)-onmap(g, 0, 0)).normalized(); dc.at(P+back*(.20-.03*z)+Vector((0, 0, H_)), P, 34, .06, t); focus(dc.c, s.w(P), 6.3)
    return f
def navface():      # nobody at the table wants to say the name aloud
    A, sea, h, s, co, g, l = maproom(); el = crew(s, 'sailor_eli', TX-.6, TY, 90, 'worry'); cp = crew(s, 'captain', TX-.72, TY-.82, 105, 'stern'); sn = crew(s, 'senior', TX-.75, TY+.86, 75, 'worry'); dc = DeckCam(s, 34, .8); rim = area((TX-2.4, .8, D(TX)+2.2), (TX-.5, 0, D(TX)+.9), .9, 80, '#9fc6dc'); rim.parent = s.root; l.location = (.10, .06, .98); l.data.energy = 34
    def f(t):
        west(s, sea, t+40); co.at(t); flick(l, t, 30); b = osc(t, 1, 1.5); u = sm(t, .55, .5); el.place((TX-.46, TY+.02, D(TX)), 90); el.pose(hl=grab(el, onmap(g, 1080, 70))+V3(0, 0, .05), hr=grab(el, onmap(g, 425, 400))+V3(0, .05, .085), bob=-.05, lean=(17-6*u, 0, 3), head=(12-15*u, 0, -26*u+2*b), fl=(-.12, .10, .055), fr=(.12, .02, .055)); act(el, t, [(0, 'shock'), (.7, 'worry')], look=((0, (.1, -.7)), (.6, (-.6, .15))), blink=(.5, 1.9), say=((1.0, 2.0),)); v = sm(t, 1.1, .6); cp.pose(hl=(-.26, -.10, .66), hr=(.20, -.34, .82), bob=-.03+.006*b, lean=(15+4*v, 0, 0), head=(10-6*v, 0, 5+3*b), fl=(-.12, .06, .055), fr=(.12, -.05, .055)); act(cp, t, [(0, 'stern'), (1.2, 'shock'), (2.1, 'stern')], look=((0, (.2, -.6)), (1.9, (0, .1))), blink=(.8, 2.0)); breathe(sn, t, 6, .5, hr=mixv((.27, -.05, .62), (.06, -.24, .98), sm(t, 1.0, .5)), lean=(13, 0, 0)); act(sn, t, [(0, 'worry'), (.9, 'terror')], look=((0, (-.1, -.6)),), blink=(1.4,))
        q = ease(t, 0, 2.9); dc.at((TX+1.16-.16*q, TY-.06, D(TX)+.92), (TX-.65, TY, D(TX)+.90), 32, .15, t); focus(dc.c, s.w((TX-.55, 0, D(TX)+.95)), 3.2)
    return f
# ---------------------------------------------------------------- land
def joy(p, x, y, yaw, sd, h=.20, both=True):
    T = .62+.10*(.5+.5*math.sin(sd*5)); r2 = 1 if both else .35
    def f(t):
        u = ((t/T)+sd*.37) % 1; a = max(0, math.sin(math.pi*min(1, u/.62))) if u < .62 else 0; c = bump_(u, .62, .10, .22)+(.6 if u > .93 else 0)*0; w = math.sin(t*9+sd*3); p.root.location = (x, y, D(x)+h*a/1.5); p.root.rotation_euler = (0, 0, R(yaw+7*osc(t, sd, 1.7))); p.pose(hl=(-.30-.05*w, -.10, 1.44+.07*a), hr=mixv((.29, -.12, .80), (.30+.05*w, -.10, 1.46+.07*a), r2), bob=-.02-.07*c+.03*a, lean=(-4, 0, 6*w*.5), head=(-8, 5*w, 6*osc(t, sd, 2)), fl=(-.12-.05*a, .02+.05*a, .055+.02*a), fr=(.12+.05*a, .02-.06*a, .055+.05*a))
    return f
def grip2(p, q, x, y, yaw, d, sd, tw=0.):      # two people and one long handshake
    c, s_ = math.sin(R(yaw)), -math.cos(R(yaw)); K = p.scale; H = Vector((x, y, 0))
    def f(t):
        w = math.sin(t*10.5+sd); b = osc(t, sd, 2); up = .84+.075*w
        for o, sg, m in ((p, -1, 0), (q, 1, 180)):
            X_, Y_ = x+sg*c*d/2, y+sg*s_*d/2; o.place((X_, Y_, D(X_)), yaw+m+sg*tw); hh = Vector((x, y, D(x)+up*K)); o.pose(hr=grab(o, hh)+V3(.0, .015, 0), hl=(-.30, -.30-.03*b, 1.10+.05*w) if sg > 0 else (-.34, -.12, .74+.04*w), bob=-.02+.018*w, lean=(7+2*w, 0, 5*b), head=(-4+3*w, 4*b, 3*b), fl=(-.13, .06, .055), fr=(.13, -.05, .055))
    return f
SUNNY = dict(island=True, fog=480, low=.3, hs=26, cap=.88, power=7.5, el=31, az=118, warm='#ffd08e', cool='#9dbfc4', top='#4f8fb4', cloud=.47)
def party(y, clear, keep, x0, x1, n, seed=3, yaw=90, face=lambda x, y: 90, **k):
    Company.NOMAST = (2,); A, sea, h, s, co = deckset(y, 0, 'alert', clear, keep, broken=False, **{**SUNNY, **k}); Company.NOMAST = (); wreck(s, keep=lambda x, y: x < x0-1 or x > x1+2); r = random.Random(seed); J = []; U = []; i = 0
    for _ in range(3000):
        if i >= n: break
        x = r.uniform(x0, x1); w = S.half(x)*.90-.55; q = r.uniform(-w, w)
        if any(math.hypot(x-a, q-b) < c for a, b, c in clear) or any(math.hypot(x-a, q-b) < .44 for a, b in U) or 12.8 < x < 14.1 or math.hypot(x-10.5, q) < .5 or hatch(x, q) > .1: continue
        U.append((x, q)); m = Mate(s, (i*7) % 10, ('cheer', 'happy', 'cheer')[i % 3]); J.append(joy(m, x, q, face(x, q)+r.uniform(-25, 25), i*1.37, r.uniform(.10, .30), i % 4 != 0)); i += 1
    print('party', i); return A, sea, h, s, co, J
def cheer():      # the whole waist of the ship, facing the island: arms, caps, noise
    A, sea, h, s, co, J = party(118, ((2.0, 0, 1.05), (.9, -1.75, .78), (1.0, 1.75, .78), (-1., 0, .6)), lambda x, y: x < -7.6 and abs(y) > 1, -6.6, 2.5, 60, face=lambda x, y: 90); cp = crew(s, 'captain', 2., -.40, 80, 'happy'); sn = crew(s, 'senior', 2., .45, 100, 'happy'); a1, a2 = crew(s, 'sailor_joe', 1, -1.4, 90, 'happy'), crew(s, 'sailor_gus', 1, -.9, 90, 'happy'); b1, b2 = crew(s, 'sailor_ben', 1, 1.1, 90, 'happy'), crew(s, 'sailor_mack', 1, 1.6, 90, 'happy'); G = [grip2(a1, a2, 1.0, -1.75, 0, .46, 1.), grip2(b1, b2, 1.1, 1.75, 180, .46, 3.)]; dc = DeckCam(s, 26, .85); lamp3(s, (5.5, 0, D(4)+1.4), (1.4, 0, D(2)+.9), (420, 200, 260)); jc, js = joy(cp, 2.0, -.42, 84, 1., .12, False), joy(sn, 2.05, .48, 96, 4.2, .16)
    def f(t):
        s.sail(t, 24, 124+2.2*t, 90, .4, .5); sea.at(t, (0, 200)); h.at(t); h.fall.at(t); co.at(t); [j(t) for j in J]; [q(t) for q in G]; jc(t); js(t); act(cp, t, [(0, 'happy')], blink=(1.2, 3.), say=((0, 5),)); act(sn, t, [(0, 'happy')], blink=(.8, 2.6), say=((.2, 5),)); [act(p, t, [(0, 'happy')], blink=(.7+.4*i,), say=((.3*i, 5),)) for i, p in enumerate((a1, a2, b1, b2))]; q = ease(t, 0, 4.4); dc.at(lerp((5.9, -1.15, D(4)+1.55), (5.3, .55, D(4)+1.85), q), (.6, 0, D(1)+.62), 24, .5, t)
    return f
def clasp():      # captain and first mate, and behind them everybody
    A, sea, h, s, co, J = party(118, ((2.0, 0, 1.0), (3.2, 0, 1.4)), lambda x, y: x < -7.6 and abs(y) > 1, -6.6, 1.6, 52, 8); cp = crew(s, 'captain', 2., -.4, 90, 'happy'); sn = crew(s, 'senior', 2., .4, 90, 'happy'); G = grip2(cp, sn, 2.0, 0, 180, .86, .5, 34); dc = DeckCam(s, 34, .85); lamp3(s, (4.4, 0, D(4)+1), (2., 0, D(2)+.9), (260, 130, 200))
    def f(t):
        s.sail(t, 24, 128+2.2*t, 90, .4, .5); sea.at(t, (0, 200)); h.at(t); h.fall.at(t); co.at(t); [j(t) for j in J]; G(t); act(cp, t, [(0, 'happy')], look=((0, (.4, .1)),), blink=(.8, 2.2), say=((.9, 1.9),)); act(sn, t, [(0, 'happy')], look=((0, (-.4, .1)),), blink=(1.2, 2.5), say=((0, 1.),)); q = ease(t, 0, 3); dc.at(lerp((4.35, -.45, D(3)+1.10), (4.0, .25, D(3)+1.02), q), (1.9, .0, D(2)+.74), 32, .35, t); focus(dc.c, s.w((2., 0, D(2)+.9)), 3.2)
    return f
def bigisle():      # past the masthead, up, and up; it does not end
    A = dawn(31, 80, 7.5, dist=1500, low=.30, hs=30, cap=.80, warm='#ffd08e', cool='#9dbfc4', top='#4f8fb4', cloud=.47); sea = Sea(GLASS, (0, 260), 'bay', foam=.4); h = Hidden(); fallfix(h); lip(h); bloom_mesh(h); h.fall = Fall(h); sea.extra.append(h.foamfn); Company.NOMAST = (2,); s = Evergreen(sea, (6, 150), 92); furl(s); s.wk = .5; co = Company(s, 'alert'); Company.NOMAST = (); wreck(s); A['sun'].data.specular_factor = .02; c = camera((0, 0, 10), (0, 1, 10), 26); b = Birds(12, (0, 0, 0), (16, 46), 1.7, seed=5); pr = Parrots(6, lambda t: (-10+9*t, 200+16*t, 62+7*t+2*math.sin(t)), 2.3, 4, (8, 6, 4.))
    def f(t):
        s.sail(t, 6, 118+2.6*t, 92, .6, .6); sea.at(t, (0, 260)); h.at(t); h.fall.at(t); co.at(t); q = ease(t, -.6, 8.0); b.at(t, (0, 230, 70+40*q)); pr.at(t); P = [V3(34, 58, 20), V3(58, 64, 70), V3(40, 20, 170), V3(-40, -30, 265)]; k = q; m = 1-k; pos = P[0]*m**3+P[1]*3*m*m*k+P[2]*3*m*k*k+P[3]*k**3; fly(c, pos, lerp((2, 250, 26), (0, 330, 18), q), 24-1.5*q, 2*math.sin(t*.5))
    return f
# ---------------------------------------------------------------- the spare boat, and the six
BX = -6.6
def order2():      # the captain turns from the rail: the boat. now
    A, sea, h, sh, E = coast(SHIP, crowd=False); wreck(E, keep=lambda x, y: math.hypot(x-GX, y-3) > 3); yb = S.half(GX)-1.1; Company.NOMAST = (2,); co = Company(E, 'alert', clear=((GX, yb, 1.35), (GX-1.6, yb-2.4, 2.2), (GX-2.2, yb, 1.0)), keep=lambda x, y: -6 < x < 11 and y > -3.5); Company.NOMAST = (); E.co = co; cp = crew(E, 'captain', GX, yb, 180, 'stern'); sn = crew(E, 'senior', GX+.95, yb-.05, 215, 'worry'); be = crew(E, 'sailor_ben', GX-1.0, yb+.05, 150, 'worry'); E.sail(0, *SHIP, .2, .3); dc = DeckCam(E, 30, .8); lamp3(E, (GX-1.2, yb-2.6, D(GX)+1), (GX, yb, D(GX)+.9), (130, 90, 120)); R_ = [(Mate(E, i*3 % 10, 'stern'), GX-1.7-.5*i, yb-1.5+.55*(i % 2), 1.0+.22*i, i) for i in range(4)]
    def f(t):
        world(t, sea, h, E, (24, 214)); b = osc(t, 1, 1.8); tn = sm(t, .15, .55); p1 = swing(t, .95, .4); cp.place((GX, yb, D(GX)), 180-218*tn); cp.pose(hl=(-.30, -.16, .72), hr=mixv((.28, -.10, .66), (.66, -.16, 1.22), p1), bob=-.02+.006*b+.02*p1, lean=(8-3*tn, 0, 10*p1), head=(14*(1-tn)-2, 0, 20*p1), fl=(-.14, .06*math.sin(math.pi*tn), .055+.05*math.sin(math.pi*tn)), fr=(.14, -.05, .055)); act(cp, t, [(0, 'worry'), (.7, 'stern'), (.95, 'shout'), (2.3, 'stern')], look=((0, (0, -.5)), (.6, (0, 0)), (1., (.4, 0)), (2.2, (0, 0))), blink=(.35, 2.2), say=((.95, 2.2),))
        breathe(sn, t, 4, .3, hr=mixv((.27, -.05, .62), (.12, -.30, 1.40), swing(t, 1.7, .35))); act(sn, t, [(0, 'worry'), (1.5, 'stern')], look=((0, (.3, -.2)),), blink=(1.1,)); breathe(be, t, 9, .1, bob=-.02+.03*swing(t, 1.6, .3)); act(be, t, [(0, 'worry'), (1.5, 'stern')], look=((0, (-.4, 0)),), blink=(1.4,))
        for p, x, y, a, i in R_: walk(p, max(0, t-a+.9), (x+3.4, yb+.50+.16*(i % 2)), 270, 1.9, .68, phase=.3*i)
        q = ease(t, 0, 3); dc.at((GX-1.75+.2*q, yb-2.0+.12*q, D(GX)+1.30), (GX-.12, yb, D(GX)+.78), 30, .35, t); focus(dc.c, E.w((GX, yb, D(GX)+.9)), 3.6)
    return f
def hands_off(L): [setattr(o, 'hide_render', True) for m, *_ in L.crew for o in m.root.children_recursive]
def falls(E, L, B, d, X, w0, hb):
    rm = mat('fallrope', '#8a6a42', .3, .9, scale=30); od = mat('davit', '#6b4426', .4, .6, scale=4, rnd=.2); fz = (D(BX)+.8)*BIG+2.6; [ink(tube([w0+d*(hb-1.2)+X*x+V3(0, 0, fz-2.6), w0+d*(hb-.6)+X*x+V3(0, 0, fz-.3), w0+d*(hb+2.0)+X*x+V3(0, 0, fz)], .13, od, 9), .014) for x in (-3.4, 3.4)]; ropes = [(tube([(0, 0, 0), (0, 0, 1)], .030, rm, 6), sd, k) for sd in (-1, 1) for k in (-.10, .10)]
    def at():
        for o, sd, k in ropes: b = w0+d*(hb+2.0)+X*(-sd*3.4)+V3(0, 0, fz); a = min((L.w((sd*3.2, k, .55)), L.w((-sd*3.2, k, .55))), key=lambda p: (p-b).length); v = b-a; o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, v.length)
    return at
def side(E): E.sail(0, *SHIP, .2, .3); w0 = E.w((BX, 0, 0)); d = (E.w((BX, 1, 0))-w0); d.z = 0; d.normalize(); X = Vector((d.y, -d.x, 0)); w0.z = 0; return w0, d, X, S.half(BX)*BIG
def lowered():      # the spare boat goes down the side of the big ship, empty; the men at the rail pay out the ropes
    A, sea, h, sh, E = coast(SHIP, crowd=False); wreck(E, keep=lambda x, y: False); E.co = Company(E, 'alert', clear=((BX+2.6, 3.3, .8), (BX-2.4, 3.3, 1.2), (BX+.2, 3.3, 1.2))); L = Longboat(sea); hands_off(L); w0, d, X, hb = side(E); B = w0+d*(hb+2.0); pos = lambda t: (B.x, B.y); fa = falls(E, L, B, d, X, w0, hb); T = 3.2; fill = area(B+d*9+X*6+V3(0, 0, 7), B+V3(0, 0, 3), 5, 1500, '#ffe2bd'); yb = S.half(BX)-.75; cp = crew(E, 'captain', BX+2.5, yb, 180, 'stern'); H = [(Mate(E, (i*3+2) % 10, 'stern'), BX+x, yb-.05-.10*(i % 2), i) for i, x in enumerate((-2.9, -2.35, -1.8, -.4, .2, .8))]; n = 420; q_ = np.random.RandomState(5).rand(n, 6); dr = Droplets(n, '#eef8f8', .3, 5); c = camera((0, 0, 3), (0, 1, 3), 30)
    def f(t):
        world(t, sea, h, E, (24, 214)); z = 5.6*(1-min(1, max(0, t+.5)/(T+.5))); dn = t-T; bb = -.18*math.exp(-max(0, dn)*1.6)*math.sin(max(0, dn)*5) if dn > 0 else 0; L.at(t, pos, SHIP[2], pitch=1.8*math.sin(t*1.7)*min(1, z), roll=1.8*math.sin(t*1.9)*min(1, z), lift=z+bb, row=0)
        if z > .25: L.pos = None
        sea.at(t, (24, 214)); fa(); b = osc(t, 1, 1.8); u = swing(t, .3, .4); cp.place((BX+2.5, yb, D(BX)+.10), 180); cp.pose(hl=(-.22, -.34, .88), hr=mixv((.24, -.34, .88), (.34, -.58, 1.02+.05*math.sin(t*5)), u), bob=-.01, lean=(15, 0, 0), head=(14, 0, 4*b)); act(cp, t, [(0, 'shout'), (3.4, 'happy')], look=((0, (.2, -.6)),), blink=(1.1, 2.8), say=((.3, 1.5), (2.0, 3.0)))
        for p, x, y, i in H: w = (t*1.5+.5*(i % 2)) % 1 if dn < 0 else .5; a = -.40+.18*w if i % 2 else -.24-.18*w; p.place((x, y, D(x)+.10), 180); p.pose(hl=(-.10, -.40, 1.04-.14*w), hr=(.10, -.36, .86+.14*w), bob=-.05, lean=(-5+7*w, 0, 4*osc(t, i, 2)), head=(12, 0, 0), fl=(-.15, .12, .055), fr=(.15, -.12, .055))
        v0 = np.maximum(0, dn-.12*q_[:, 0]); sd = np.where(q_[:, 1] < .5, -1, 1); x = (q_[:, 2]-.5)*7; Pn = np.array([(B+X*a+d*(b_*1.05))[:] for a, b_ in zip(x, sd)]); vv = np.outer(sd*(.8+2.2*q_[:, 3]), np.array(d))+np.stack([0*x, 0*x, 1.4+3.0*q_[:, 4]], 1); P = Pn+vv*v0[:, None]; P[:, 2] += .1-4.9*v0**2; dr.set(P, (.012+.045*q_[:, 5]**3)*(v0 > 0)*(P[:, 2] > -.1), vv+np.array([0, 0, -9.8])*v0[:, None], .05, 1.8); k = ease(t, 0, 4.2); fly(c, B+d*(13.5-1.5*k)+X*(5.6-1.8*k)+V3(0, 0, 3.4-1.2*k), B+X*(1.8-.6*k)-d*.6+V3(0, 0, 4.9-2.6*k), 28, .5*math.sin(t*.7)); focus(c, L.w((1, 0, 1)), 5.6)
    return f
def board():      # down the rope ladder, one by one: six, and the captain counting them
    A, sea, h, sh, E = coast(SHIP, crowd=False); wreck(E, keep=lambda x, y: False); w0, d, X, hb = side(E); LX = .2; E.co = Company(E, 'alert', clear=((BX+LX, 3.4, .75),)); L = Longboat(sea); B = w0+d*(hb+1.75); pos = lambda t: (B.x, B.y); fill = area(B+d*9+X*5+V3(0, 0, 6), B+V3(0, 0, 2), 5, 1300, '#ffe2bd'); c = camera((0, 0, 3), (0, 1, 3), 30); cp = aboard(cast('captain'), L, 2.95, 0, .02, 90); be = cast('sailor_ben'); sn = cast('senior'); zt = (S.rail(BX)+.05)*BIG; zb = .35; rm = mat('fallrope', '#8a6a42', .3, .9, scale=30); od = mat('rung', '#a8713f', .4, .6, scale=4, rnd=.2)
    pl = lambda z, o=0.: w0+X*(-LX*BIG)*(-1)*0+(E.w((BX+LX, 0, 0))-E.w((BX, 0, 0)))*1.+d*(S.hp(BX+LX, z/BIG)[1]*BIG+.13+o)+V3(0, 0, z)
    for sx in (-.24, .24): tube([pl(z)+X*sx for z in np.linspace(.1, zt, 16)], .022, rm, 6)
    for z in np.arange(.25, zt, .36): ink(tube([pl(z)+X*-.29, pl(z)+X*.29], .026, od, 7), .005)
    seats = {q[3]: (q[1], q[2]*.44) for q in L.crew}; P_ = [(sn, None)]+[(L.crew[k][0], k) for k in (2, 3, 0, 1)]+[(be, 'b')]; ZH = R(1); yawH = math.degrees(math.atan2(-d.x, d.y)); DT = 1.12; TD = 2.05
    def f(t):
        world(t, sea, h, E, (24, 214)); ROW = {}; [setattr(p, 'pose', (lambda p: lambda **k: ROW.__setitem__(p, k))(p)) for p, k in P_ if isinstance(k, int)]; L.at(t, pos, SHIP[2], pitch=.7*math.sin(t*1.3), roll=1.6*math.sin(t*1.9), row=0); [ROW.__setitem__(p, (ROW[p], p.root.location.copy(), p.root.rotation_euler.z)) or delattr(p, 'pose') for p, k in P_ if isinstance(k, int)]; sea.at(t, (24, 214)); bpy.context.view_layer.update(); MB = L.root.matrix_world; iM = MB.inverted(); b = osc(t, 1, 1.7); ix = max(0, min(5, int((t+1.0)/DT))); wv = math.sin(t*4.2); cp.pose(hl=(-.27, -.12, .64), hr=(.36, -.30, 1.06+.08*wv), fl=(-.13, .10, .055), fr=(.13, -.16, .12), bob=-.03, lean=(4, 0, 3*b), head=(-10, 0, 0)); cp.place((2.95, 0, .02), 90+150); act(cp, t, [(0, 'shout'), (3.0, 'stern'), (5.0, 'shout'), (7.0, 'happy')], look=((0, (0, .3)), (5.5, (0, -.1))), blink=(1.3, 3.1, 5.2, 7.), say=((.2, 1.4), (4.6, 6.2)))
        for i, (p, k) in enumerate(P_):
            a = -1.35+DT*i; u = (t-a)/TD; mate_ = isinstance(k, int); hid = t < a-.02; [setattr(o, 'hide_render', hid or (o.name.startswith('inkshell') and False)) for o in p.root.children_recursive] if mate_ or p in (be, sn) else None
            if hid: continue
            p.root.parent = L.root
            def go(t, p=p, k=k, a=a, i=i, mate_=mate_):
                t = max(t, a); u = (t-a)/TD
                sx, sy = seats[k] if mate_ else ((2.0, .36) if k == 'b' else (-3.0, 0)); land_ = V3(-.1, -.35 if B.dot(d) else 0, .0); lw = B+(-d)*.40+V3(0, 0, 0); ll = iM@(lw+V3(0, 0, .15)); ll.z = .02
                if u < 1:      # hand under hand down the ladder, face to the planks
                    e = u*u*(3-2*u)*.35+u*.65; z = zt-.35-(zt-.35-zb)*e; run_z = (zt-zb)*e; g_ = pl(z+.9, .30); w_ = pl(max(.2, z+.5), .33); q = (run_z/.72) % 1; zz = [.36*(abs(((q+o) % 1)*2-1)-.5) for o in (0, .5)]; wp = Vector((w_.x, w_.y, z)); ph = V3(0, 0, 0)
                    p.pose(hl=(-.20, -.27, 1.12+zz[0]), hr=(.20, -.27, 1.12+zz[1]), fl=(-.12, -.22, .16+zz[1]*.7), fr=(.12, -.22, .16+zz[0]*.7), bob=0, lean=(5, 0, 4*math.sin(q*6.28)), head=(14-20*(u < .25), 0, 14*osc(t, i, 1.1))); set_world(p, wp, yawH+180, L, iM, SHIP[2])
                else:
                    v = t-a-TD; hop = min(1, v/.34); w1 = min(1, max(0, (v-.34)/.80)); sit = sm(v, 1.12, .32); s0 = iM@Vector((pl(.6, .33).x, pl(.6, .33).y, zb)); x = lerp(lerp(s0, ll, hop), V3(sx, sy, .02), w1*w1*(3-2*w1)); x.z += .22*4*hop*(1-hop)*.6
                    if sit < 1: ang = -90 if mate_ else 90; bw = math.sin(v*13)*(0 < w1 < 1); p.pose(hl=(-.40, -.12, .90+.05*bw), hr=(.40, -.12, .90-.05*bw), fl=(-.12, -.12*bw, .055+.06*max(0, bw)), fr=(.12, .12*bw, .055+.06*max(0, -bw)), bob=-.08-.16*sit, lean=(12, 5*bw, 0), head=(2, 0, 0)); dr_ = math.degrees(math.atan2(sx-ll.x, -(sy-ll.y))) if w1 < 1 else ang; yy = dr_ if w1 < .9 else ang; p.place(x+V3(0, 0, (.30+.07-.60)*0), lerp((180, 0, 0), (yy, 0, 0), min(1, hop)).x if 0 else yy)
                    elif not mate_: seated(p, sx, sy, .30, 90, lean=(6, 0, 0), head=(-4, 0, 14*osc(t, i, 1.)))
                    else: p.pose(**ROW[p][0]); p.root.location = ROW[p][1]; p.root.rotation_euler.z = ROW[p][2]
            flow(p, go, t)
            if not mate_: act(p, t, [(0, 'worry' if u < 1 else 'happy')], blink=(a+2.8, a+4.4))
        k = ease(t, -.5, 8.6); fly(c, B+d*(9.6-1.4*k)+X*(4.6-2.6*k)+V3(0, 0, 3.0-.9*k), B+X*(.2+.2*k)-d*.7+V3(0, 0, 2.7-1.25*k), 28, .5*math.sin(t*.7)); focus(c, L.w((.2, 0, 1)), 5.6)
    return f
def flow(p, fn, t, w=.15, n=7):      # what the body does, taken together over a quarter of a second: no change of mind ever snaps
    A = []
    for q in np.linspace(-1, 1, n):
        p.pose = lambda **k: A.append(k); fn(t+q*w); del p.pose; A[-1] = (dict(A[-1]), p.root.location.copy(), p.root.rotation_euler.z, 1.05-abs(q))
    W = sum(a[3] for a in A); m = A[n//2]; k = dict(m[0]); av = lambda f: sum((f(a)*a[3] for a in A[1:]), f(A[0])*A[0][3])/W
    for j in ('hl', 'hr', 'fl', 'fr', 'lean', 'head'): k[j] = tuple(av(lambda a: V3(*a[0].get(j, (0, 0, 0)))))
    k['bob'] = av(lambda a: a[0].get('bob', 0.)); y = m[2]+av(lambda a: (a[2]-m[2]+math.pi) % (2*math.pi)-math.pi); p.place(av(lambda a: a[1]), math.degrees(y)); p.pose(**k)
def set_world(p, w, yaw, boat, iM, by):
    if boat is None: p.root.parent = None; p.place(w, yaw)
    else: p.place(iM@w, yaw-by)
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
