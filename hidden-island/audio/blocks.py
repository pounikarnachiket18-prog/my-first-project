"""New music for the long film, written shot by shot against reel.py; score.py blk:<name> <seconds> <out> plays one block. Same orchestra, same tune: the captain's theme is whole when they have hold of the ship, broken when they do not, major when there is land, and it never gets past its second bar while the snake is near."""
import math, reel
PARTS = None
MIN = {'D': 'D4 F4 A4', 'Eb': 'Eb4 G4 Bb4', 'E': 'E4 G4 B4', 'F': 'F4 A4 C5', 'G': 'D4 G4 Bb4', 'A': 'C#4 E4 A4', 'Bb': 'D4 F4 Bb4', 'C': 'C4 E4 G4', 'B': 'B3 D4 F4', 'Gb': 'Db4 Gb4 Bb4', 'Ab': 'C4 Eb4 Ab4'}
BL = dict(storm=('swell', 'out'), wreck=('drone', 'drone'), compass=('needle', 'navface'), joy=('cheer', 'bigisle'), boat=('order2', 'board'), prints_=('gasp', 'command'), green=('enter', 'lookround'), rest=('alert_', 'restup'), hurry=('hurry', 'hurry'), uneasy=('uneasy', 'uneasy'), dusk=('sundown', 'bonfire'), night=('watch_order', 'wakeup'), hunt=('fallen', 'pitfall'), pit=('passes', 'climbout'), lost=('dash', 'back'), mark_=('sign', 'wholeisle'), door_=('farhut', 'atdoor'))
TAIL = 1.4
def span(b): a, z = BL[b]; return reel.AT[a], reel.end(z)
def clock(b): t0 = reel.AT[BL[b][0]]; return lambda s, d=0.: reel.AT[s]-t0+d
def n_(s): return s.split()
class Orch:
    """Players made once per block and shared by every passage in it; loudness is written in the velocities and in w."""
    def __init__(s, env=None): s.env = env; s.p = {}
    def __call__(s, k):
        A = dict(low=(48, -17.5, -.1, dict(hi=4200)), cel=(42, -18, .2, {}), vio=(48, -19.5, .3, dict(lo=230)), trem=(44, -20, 0, dict(lo=250, wet=.5)), tk=(116, -13, 0, dict(wet=.5)), tom=(117, -15.5, -.2, dict(wet=.5)), tim=(47, -17, .1, dict(wet=.5)), br=(61, -16.5, 0, dict(wet=.5)), hn=(60, -15.5, -.25, dict(wet=.55)), tp=(56, -18, .2, dict(wet=.5)), ch=(52, -16.5, 0, dict(wet=.7)), org=(19, -20, 0, dict(wet=.6)), cy=(0, -20, 0, dict(drum=True, wet=.5)), bass=(43, -19, 0, {}), pz=(45, -21, .15, dict(wet=.5)), hp=(46, -23, .35, dict(wet=.6)), pn=(0, -23, .1, dict(wet=.7)), bell=(14, -25, 0, dict(wet=.8)), fl=(73, -21, .25, dict(wet=.5)), ob=(68, -22, -.2, dict(wet=.6)), solo=(42, -21, -.15, dict(wet=.6)), vox=(53, -21, 0, dict(wet=.8)), pad=(49, -21, .1, dict(wet=.5)), acc=(21, -23, .25, dict(wet=.4)), gt=(24, -20, -.2, dict(wet=.4)), gl=(9, -25, .3, dict(wet=.6)))
        if k not in s.p: g, db, pan, kw = A[k]; s.p[k] = Part(g, db, pan, env=s.env, **kw)
        return s.p[k]
def drive(o, t0, roots, e, w=1., full=True, br=True):      # the storm's seven beats and a half
    for b, r in enumerate(roots):
        t = t0+b*8*e; c = [P(x) for x in n_(MIN[r[:-1]])]; R0 = P(r); pat = [0, 0, 7, 0, 12-P(r)+P(r)-9+(0 if r[:-1] in 'DGE' else 1), 0, 7, 12]; v = lambda x: int(x*(.55+.45*w))
        for i, k in enumerate(pat):
            a = i in (0, 3, 6); o('low')(t+i*e, R0+12+k, e*.7, v(118 if a else 84)); o('cel')(t+i*e, [R0+k, R0+12+k], e*.6, v(118 if a else 82))
            if full: o('vio')(t+i*e, c[i % 3]+12, e*.45, v(106 if a else 84)); o('vio')(t+(i+.5)*e, c[(i+2) % 3]+12, e*.45, v(86))
        for i in (0, 3, 6): o('tk')(t+i*e, 36, 1.2, v(125 if i == 0 else 106)); o('tom')(t+i*e, 42, .9, v(114 if i == 0 else 94)); br and o('br')(t+i*e, [x-12 for x in c], e*1.5, v(116)); w > .8 and o('ch')(t+i*e, c, e*1.8, v(120 if i == 0 else 104))
        if full: [o('tk')(t+(i+.5)*e, 52, .3, v(76+3*i)) for i in range(8)]
        w > .6 and braam(t, 8*e, R0-12, -17+3.5*w, .55)
    return t0+len(roots)*8*e
def fit(o, a, b, roots, beat=.155, **k): n = max(1, round((b-a)/(8*beat))); return drive(o, a, [roots[i*len(roots)//n] for i in range(n)], (b-a)/n/8, **k)      # whole bars between two cuts
def hit(o, t, w=1., root='D1'): braam(t, 2.8*w+.6, root, -14+6*w, .6+.4*w); boom(t, -11+5*w, 76, 25, 2.8); o('tk')(t, 34, 2, 127); o('tom')(t, 34, 2, int(90+36*w)); o('cy')(t, 57 if w > .7 else 52, 4, int(80+35*w)); o('br')(t, ['D3', 'Eb3', 'Ab3', 'A3'], 1.3, int(90+36*w))
def roll(o, a, b, v0=40, v1=122): n = int((b-a)/.065); [o('tim')(a+i*(b-a)/n, 'A2', .1, int(v0+(v1-v0)*i/n)) for i in range(n)]
def hold(o, t, d, ch, v=90, voices=('low', 'pad')): c = n_(ch); [o(k)(t, c, d*1.04, v) for k in voices]; o('bass')(t, P(c[0])-12, d*1.04, v)
def heart(o, a, b, g0=1.1, g1=.5, v=100):
    t = a
    while t < b-.2: g = g0+(g1-g0)*(t-a)/(b-a); o('tk')(t, 36, .8, v); o('tk')(t+.19, 38, .5, v-22); t += g
def creep(o, a, b, v=90, top=True):      # two low notes that do not agree, a high shiver that climbs
    d = b-a; o('bass')(a, ['D2', 'Ab2'], d, v)
    if top: k = max(2, int(d/1.1)); [o('trem')(a+i*d/k, [P('D5')+i, P('Eb5')+i, P('A5')+i], d/k*1.03, int(v*.62+(v*.5)*i/k)) for i in range(k)]
def tune(o, k, t, beat, notes=None, v=112, tr=0): o(k).line(t, beat, notes or THEME, v, tr=tr)
def storm():
    o = Orch(); c = clock('storm'); S = lambda s, d=0.: c(s, d)
    # the swell: the sea takes a breath, one long low chord that never resolves
    hold(o, 0, 2.05, 'D3 A3 D4 F4', 84); hold(o, 2.0, 2.0, 'D3 Bb3 D4 G4', 98); [o('tk')(t, 35, 1.8, v) for t, v in ((.1, 80), (1.35, 92), (2.6, 104), (3.4, 112))]; braam(1.9, 2.6, 'D1', -17, .4); tune(o, 'solo', .3, .34, THEME[:4], 92, -12); riser(1.8, 3.98, -19)
    # it is born: the choir rises by half steps from nothing; the drums find each other
    b = S('birth'); o('bass')(b, ['D2', 'A2'], 6.7, 92)
    for i, x in enumerate(('D3 F3 A3', 'Eb3 G3 Bb3', 'E3 G3 B3', 'F3 Ab3 C4', 'Gb3 A3 C#4', 'G3 Bb3 D4')): o('ch')(b+.2+i*1.07, n_(x), 1.12, 62+11*i); o('trem')(b+.2+i*1.07, [P(y)+24 for y in n_(x)], 1.1, 56+11*i)
    [o('tk')(b+t, 36, 1.4, int(66+9*t)) for t in (0, 1.3, 2.4, 3.3, 4.1, 4.8, 5.35, 5.8, 6.1, 6.35)]; braam(b+3.05, 3.4, 'Eb1', -14, .55); boom(b+5.35, -9); roll(o, b+4.7, b+6.6); riser(b+4.4, b+6.64, -13)
    # it comes
    a = S('advance'); hit(o, a, .9); fit(o, a, S('ots'), ['D2', 'D2', 'Eb2', 'F2'], .175, w=.85); tune(o, 'br', a+.05, .30, [(0, 3, 'D3'), (3, 1, 'F3'), (4, 3, 'Ab3'), (7, 1, 'G3'), (8, 6, 'Eb3')], 120)
    fit(o, S('ots'), S('fight'), ['D2', 'Bb1', 'G1'], .165, w=.8)
    # the wheel: here the tune is whole. the captain has her
    f = S('fight'); fit(o, f, S('grip'), ['D2', 'Bb1', 'C2', 'A1'], .155, w=1.); q = (S('cargo')-f)/20; tune(o, 'hn', f, q, THEME+[(16, 4, 'D5')], 124); tune(o, 'tp', f, q, THEME+[(16, 4, 'D5')], 118); fit(o, S('grip'), S('cargo'), ['A1'], .15, w=1.); o('cy')(f, 49, 4, 112); roll(o, S('cargo')-.9, S('cargo')-.03)
    # everything loose: the strings fall down the stairs with it
    g = S('cargo'); fit(o, g, S('torn'), ['G1', 'Eb2', 'D2', 'Ab1', 'G1'], .148, w=.95); run = lambda t0, n, top: [o('vio')(t0+i*.075, P(top)-i, .08, 118) for i in range(n)]; run(g+1.1, 14, 'D6'); run(g+3.6, 14, 'F6'); run(S('cannonrun')+.4, 20, 'A6'); hit(o, S('cannonrun')+2.02, .8, 'Eb1')
    fit(o, S('torn'), S('pound'), ['Bb1', 'A1'], .15, w=.85); p = S('pound'); fit(o, p, S('climbs'), ['D2', 'Eb2', 'E2'], .15, w=1.); hit(o, p+1.05, .9); hit(o, p+3.05, 1., 'Eb1'); k = S('climbs'); fit(o, k, S('drag'), ['F2', 'Gb2', 'G2'], .14, w=1.); hit(o, k+2.72, .9, 'E1')
    fit(o, S('drag'), S('rise'), ['Bb1', 'A1', 'G1', 'Gb1'], .15, w=.95); q = .40; tune(o, 'hn', S('drag')+.2, q, [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'Ab4'), (7, 1, 'G4'), (8, 4, 'Eb4'), (12, 6, 'D4')], 118)
    # the wave stands up: the drums let go, only the choir climbs
    r = S('rise'); hit(o, r, .8, 'C1'); L = S('lip')-r; K = 9
    for i in range(K): t = r+i*L/K; x = P('D3')+i; o('ch')(t, [x, x+3, x+7, x+12], L/K*1.06, 74+6*i); o('org')(t, [x-12, x, x+7], L/K*1.05, 60+6*i); o('trem')(t, [x+24, x+27, x+30], L/K*1.05, 66+6*i)
    [o('tk')(r+t, 34, 2, 118) for t in np.arange(0, L-.5, 1.65)]; roll(o, r+L-2.6, r+L-.05, 36, 126); riser(r+L-3., r+L-.02, -10)
    # slow: one held chord, a child's voice, a heart. then
    l = S('lip'); o('vox')(l+.1, ['D5', 'A5'], 3.7, 96); o('bass')(l, ['D1', 'D2'], 4.9, 96); o('trem')(l+1, ['Eb6', 'D6'], 3.95, 74); [o('tk')(l+t, 34, 1.5, v) for t, v in ((.2, 96), (.55, 72), (1.7, 100), (2.05, 76), (3.2, 106), (3.55, 80), (4.35, 112), (4.6, 88))]; riser(l+2.4, S('hit')+.96, -12)
    h = S('hit')+1.; DRY.append((h-.16, h-.02, .012)); hit(o, h, 1.25, 'D1'); o('ch')(h, ['D3', 'Ab3', 'D4', 'F4', 'Ab4'], 3.2, 127); o('org')(h, ['D2', 'D3', 'Ab3', 'D4'], 3.2, 118); hit(o, h+.95, 1.05, 'C1'); tune(o, 'hn', h+1.3, .52, [(0, 1.5, 'D4'), (1.5, .5, 'F4'), (2, 3, 'Ab4')], 122)
    s = S('snap'); hit(o, s+.95, 1.15, 'Bb0'); o('ch')(s+.95, ['Bb2', 'F3', 'Db4', 'E4'], 2.6, 126); run(s+1.5, 16, 'D6'); hit(o, s+2.4, 1., 'A0'); roll(o, s+3.2, s+4.3); fit(o, S('crack'), S('out'), ['D2', 'Eb2'], .125, w=1.); riser(S('crack')+.3, S('out')-.02, -12)
    u = S('out'); hit(o, u, 1.2); tune(o, 'solo', u+1.2, .5, [(0, 2, 'D3'), (2, 1, 'F3'), (3, 3, 'Ab2')], 84); o('bass')(u+.5, ['D2'], 3.4, 80); o('trem')(u+.8, ['A5', 'Bb5'], 3., 58); DRY.append((END-TAIL-.12, END, .01))
def wreck():      # from the air: a hymn for a ship. slow, wide, minor; the tune complete and very tired
    o = Orch(env=[(0, 0), (.6, 1), (END-TAIL, 1), (END, 0)]); d = 1.62
    for i, x in enumerate(('D3 A3 D4 F4', 'Bb2 F3 D4 F4', 'G2 D3 Bb3 G4', 'A2 E3 C#4 E4')): hold(o, .1+i*d, d, x, 92+4*i, ('low', 'pad', 'ch')); o('org')(.1+i*d, n_(x)[:3], d, 74)
    tune(o, 'hn', .1, d/4, THEME, 104); tune(o, 'solo', .1, d/4, THEME, 96, -12); braam(.1, 3.4, 'D1', -15, .4); [o('tk')(.1+i*d, 34, 2, 92) for i in range(4)]; o('bell')(.2, 'D3', 5, 92); o('bell')(3.34, 'D3', 4, 80)
def compass():
    o = Orch(); S = clock('compass'); e = END-TAIL
    # the needle: one tick, a wrong bell
    [o('pz')(.05+i*.5, ('D4', 'A3', 'Eb4', 'A3')[i % 4], .3, 80) for i in range(5)]; creep(o, 0, S('flagwest'), 78); o('bell')(.6, 'Ab4', 3, 92); o('pn')(1.1, ['D1', 'Eb1'], 4, 80); k = S('cmpface'); hit(o, k+.55, .62); heart(o, k+1., S('flagwest'), .8, .6, 98)
    f = S('flagwest'); o('hn')(f+.1, ['D3', 'Ab3'], 1.5, 112); o('hn')(f+1.5, ['D3', 'Bb3', 'Eb4'], 1.5, 120); hold(o, f, 3., 'D3 Ab3 D4 Eb4', 92); [o('tim')(f+.1+i*.75, 'D2', .6, 90+7*i) for i in range(4)]
    r = S('run_to'); fit(o, r, S('shaken'), ['D2', 'Eb2'], .165, w=.55, full=True, br=False)
    # wake up. please wake up
    s = S('shaken'); hold(o, s, 2.5, 'D3 F3 A3 D4', 72); hold(o, s+2.5, 2.5, 'Bb2 F3 A3 D4', 80); tune(o, 'solo', s+.1, .40, THEME[:-1], 100); o('hp')(s+3.4, 'A4', 2, 84); o('hp')(s+3.75, 'D5', 2, 88); o('fl')(s+3.9, 'F5', 1.1, 84)
    # to your stations: she moves again
    b = .40; w = S('orders'); L = S('mapview')-w; R_ = n_('D3 Bb2 F3 C3 D3 Bb2 G2 A2'); q = L/(len(R_)*4)
    for i, x in enumerate(R_):
        t = w+i*4*q; c = [P(y) for y in n_(MIN[x[:-1]])]; o('low')(t, c, 4*q, 92+2*i); o('bass')(t, P(x)-12, 4*q, 104); o('tk')(t, 38, .8, 104+i); o('tk')(t+2.5*q, 45, .5, 90); o('tk')(t+3*q, 45, .5, 96); [o('pz')(t+k*q/2, P(x)+(12, 19, 24, 19)[k % 4], .1, 100 if k % 4 == 0 else 80) for k in range(8)]
    T_ = [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'A4'), (7, 1, 'G4'), (8, 3, 'C5'), (11, 1, 'Bb4'), (12, 4, 'A4'), (16, 3, 'D5'), (19, 1, 'C5'), (20, 3, 'Bb4'), (23, 1, 'A4'), (24, 2, 'G4'), (26, 2, 'Bb4'), (28, 4, 'A4')]; tune(o, 'hn', w, q, T_, 116); tune(o, 'tp', w+16*q, q, [(a-16, d, p) for a, d, p in T_ if a >= 16], 110); o('cy')(w, 49, 4, 92)
    # the map: a finger crosses the paper; something is written there
    m = S('mapview'); creep(o, m, S('mark')+1.7, 84); [o('pz')(m+i*.36, ('D3', 'F3', 'Ab3', 'F3', 'D3', 'Eb3', 'A3', 'Eb3')[i % 8], .3, 74+i) for i in range(12)]; o('ob')(m+.6, 'D5', 1.1, 82); o('ob')(m+1.8, 'Eb5', 1.0, 84); o('ob')(m+2.9, 'Ab4', 1.8, 86); [o('hp')(m+3.+i*.09, x, 1.4, 70+3*i) for i, x in enumerate(n_('D4 F4 Ab4 B4 D5 F5 Ab5 B5'))]
    k = S('mark'); heart(o, k, k+1.6, .7, .42, 104); riser(k+.1, k+1.72, -13); hit(o, k+1.75, 1.05); o('ch')(k+1.75, ['D3', 'Ab3', 'D4', 'F4', 'Ab4'], 2.0, 122); o('org')(k+1.75, ['D2', 'Ab2', 'D3'], 3.6, 104); o('bell')(k+1.8, 'D3', 5, 112); hit(o, k+3.75, .85, 'Bb0'); o('ch')(k+3.75, ['Bb2', 'F3', 'Db4', 'E4'], 2.2, 116); o('trem')(k+3.8, ['E5', 'F5', 'Bb5'], 4., 88)
    v = S('navface'); o('vox')(v+.1, ['D4', 'A4'], 2.3, 86); heart(o, v, e, .75, .95, 88); o('bass')(v, ['D2', 'Eb2'], e-v, 84)
JOY = [('D', 'D3 F#3 A3 D4 F#4'), ('G', 'G2 G3 B3 D4 G4'), ('Bm', 'B2 F#3 B3 D4 F#4'), ('A', 'A2 E3 A3 C#4 E4')]
def joy():      # land! a jig that nobody can keep still in; then the size of it
    o = Orch(); S = clock('joy'); g = S('bigisle'); n = 32; q = g/n
    for i in range(n//4):
        k, c = JOY[(0, 1, 0, 3, 2, 1, 0, 3)[i % 8]]; c = n_(c); t = i*4*q; o('bass')(t, P(c[0])-0, q*1.6, 108); o('bass')(t+2*q, P(c[0])-(5 if i % 2 else 0), q*1.5, 96); [o('gt')(t+(2*j+1)*q, c[1:4], q*.8, 92) for j in (0, 1)]; [o('acc')(t+(2*j+1)*q, c[2:], q*.7, 88) for j in (0, 1)]; o('low')(t, c[1:], 4*q, 88); o('br')(t, c[1:4], q*1.2, 96); [o('cy')(t+j*q, 54 if j % 2 else 36, .3, 92 if j % 2 else 104) for j in range(4)]; [o('cy')(t+(j+.5)*q, 54, .2, 64) for j in range(4)]; o('tk')(t, 45, .6, 96); [o('pz')(t+j*q/2, P(c[1+j % 4])+12, .1, 86) for j in range(8)]
    J = [(0, 1.5, 'D5'), (1.5, .5, 'F#5'), (2, 1.5, 'A5'), (3.5, .5, 'G5'), (4, 1, 'B5'), (5, .5, 'A5'), (5.5, .5, 'G5'), (6, 1, 'F#5'), (7, 1, 'D5'), (8, .5, 'D5'), (8.5, .5, 'E5'), (9, .5, 'F#5'), (9.5, .5, 'G5'), (10, 1, 'A5'), (11, 1, 'F#5'), (12, 1, 'E5'), (13, .5, 'F#5'), (13.5, .5, 'E5'), (14, 2, 'A4')]
    for r in (0, 16): tune(o, 'fl', r*q, q, J, 112); tune(o, 'vio', r*q, q, J, 104)
    tune(o, 'hn', 16*q, q, BRIGHT, 116); o('cy')(0, 49, 4, 100); [o('hp')(g-1.2+i*.07, x, 1.5, 70+3*i) for i, x in enumerate(n_('D4 E4 F#4 A4 B4 D5 E5 F#5 A5 B5 D6 E6 F#6 A6'))]; roll(o, g-1.1, g-.03, 40, 118); riser(g-1.6, g-.02, -15)
    # the island from the air: at first the whole sky; then the chord turns, because it is far too big and nobody has ever mapped it
    G = [(0, 1.45, 'D2 D3 A3 D4 F#4 A4'), (1.45, 1.45, 'G1 G2 B3 D4 G4 B4'), (2.9, 1.45, 'Bb1 Bb2 Bb3 D4 F4 Bb4'), (4.35, 1.2, 'C2 C3 G3 E4 G4 C5'), (5.55, 1.75, 'D2 D3 Ab3 D4 F4 Ab4')]
    for i, (t, d, c) in enumerate(G):
        t += g; c = n_(c); o('org')(t, c, d*1.03, 112); o('ch')(t, c[2:], d*1.04, 122); o('br')(t, c[1:4], d*1.02, 118); o('low')(t, c[2:], d, 110); o('tk')(t, 36, 1.6, 122); o('tom')(t, 41, 1.2, 112); boom(t, -13, 60, 30, 1.2); m = sorted(P(x)+12 for x in c[2:]); w = max(8, round(d/.156)); i < 4 and [o('vio')(t+j*d/w, m[j % 4]+(12 if j % 8 > 3 else 0), d/w*.95, 98) for j in range(w)]
    tune(o, 'hn', g, .3625, BRIGHT[:-1], 124); tune(o, 'tp', g, .3625, BRIGHT[:-1], 118); o('hn')(g+4.35, 'G4', 1.2, 124); o('hn')(g+5.55, ['D4', 'Ab4'], 1.7, 124); braam(g, 2.4, 'D1', -13, .8); braam(g+5.55, 2.6, 'D1', -10, .9); o('cy')(g, 57, 4, 118); o('bell')(g+5.6, 'Ab3', 3, 104)
def boat():      # many hands: a hauling song, heavy on the pull
    o = Orch(); S = clock('boat'); e = END-TAIL; q = S('lowered')/8; a = 0; hold(o, 0, 8*q, 'D3 A3 D4 F4', 84); tune(o, 'hn', 0, q/2, THEME, 108); [o('tk')(i*q, 40, .6, 100 if i % 2 == 0 else 78) for i in range(8)]
    L = e-S('lowered'); n = round(L/(4*.36)); q = L/(4*n); t0 = S('lowered'); R_ = ('D3', 'D3', 'C3', 'D3', 'F3', 'C3', 'Bb2', 'A2')
    for i in range(n):
        r = R_[i % 8] if i < n-1 else 'D3'; c = [P(x) for x in n_(MIN[r[:-1]])]; t = t0+i*4*q; v = 84+int(22*i/n); o('bass')(t, P(r)-12, q*1.8, v+12); o('bass')(t+2*q, P(r)-5, q*1.4, v); o('tk')(t, 38, .9, v+18); o('tk')(t+2*q, 45, .5, v); o('tom')(t, 40, .8, v); [o('acc')(t+j*q, c, q*.7, v-10) for j in (1, 3)]; [o('gt')(t+j*q, [x-12 for x in c], q*.7, v-6) for j in (1, 3)]; [o('pz')(t+j*q/2, P(r)+(12, 19, 24, 19)[j % 4], .1, v if j % 4 == 0 else v-16) for j in range(8)]; o('low')(t, c, 4*q, v-6)
    H = [(0, 1.5, 'D4'), (1.5, .5, 'E4'), (2, 1, 'F4'), (3, 1, 'A4'), (4, 1.5, 'G4'), (5.5, .5, 'F4'), (6, 2, 'D4'), (8, 1.5, 'E4'), (9.5, .5, 'F4'), (10, 1, 'G4'), (11, 1, 'E4'), (12, 3, 'D4'), (16, 1.5, 'A4'), (17.5, .5, 'A4'), (18, 1, 'C5'), (19, 1, 'A4'), (20, 1.5, 'G4'), (21.5, .5, 'E4'), (22, 2, 'C4'), (24, 1, 'D4'), (25, 1, 'F4'), (26, 1, 'G4'), (27, 1, 'F4'), (28, 1.5, 'E4'), (29.5, .5, 'C#4'), (30, 2, 'A3')]
    for k in range(math.ceil(n/8)): X = [(a+32*k, d, p) for a, d, p in H if a+32*k < 4*n-4]; tune(o, ('ob', 'hn')[k % 2], t0, q, X, 104); k and tune(o, 'vio', t0, q, X, 94, 12)
    o('hn')(e-1.4, ['D4', 'A4'], 1.4, 110)
def prints_():
    o = Orch(); S = clock('prints_'); creep(o, 0, S('command'), 86); [hit(o, t, w) if w > .6 else o('tk')(t, 36, 1.2, 100) for t, w in ((.5, .75), (1.15, .3))]; heart(o, 1.2, 2.45, .62, .5, 100); o('pn')(.55, ['D1', 'Eb1'], 4, 96)
    k = S('command'); e = END-TAIL; L = e-k; hold(o, k, L/2, 'D3 A3 D4', 86); hold(o, k+L/2, L/2, 'Bb2 F3 D4', 96); [o('tim')(k+i*L/8, 'D2' if i < 4 else 'Bb1', .5, 84+4*i) for i in range(8)]; tune(o, 'hn', k+.1, L/16, THEME, 112)
def green():      # the forest closes behind them
    o = Orch(); S = clock('green'); q = .333
    f = S('follow'); [o('pz')(i*q, ('D3', 'A3', 'F3', 'A3', 'D3', 'Bb3', 'F3', 'Bb3', 'C#3', 'A3', 'E3', 'A3')[i % 12], .3, 90 if i % 2 == 0 else 66) for i in range(int(S('creatures')/q))]; o('ch')(.1, ['D3', 'A3', 'F4'], 2., 86); o('ch')(2., ['Bb2', 'F3', 'D4'], 2., 90); o('fl')(.7, 'A5', .5, 84); o('fl')(1.25, 'D6', .9, 84); o('hp')(2.3, 'F5', 2, 80); o('hp')(2.6, 'A5', 2, 80)
    # they look at the pretty ones. the tune is almost happy; under it the bell is counting eyes
    c = S('creatures'); hold(o, c, 2., 'G2 D3 B3 D4', 78); hold(o, c+2., 2., 'D3 A3 D4 F4', 84); tune(o, 'fl', c+.15, .25, [(0, 1, 'D5'), (1, .5, 'F#5'), (1.5, 1.5, 'A5'), (3, 1, 'B5'), (4, 1.5, 'A5'), (6, 1, 'G5'), (7, 2, 'F5')], 96); [o('bell')(c+1.0+.48*i, x, 2.4, 78+7*i) for i, x in enumerate(('G#4', 'A4', 'D5', 'Eb5', 'G#5'))]; [o('hp')(c+.98+.48*i+j*.05, P('G#4')+3*j+i, .6, 72) for i in range(5) for j in range(3)]; o('trem')(c+1.6, ['D5', 'Eb5'], 2.4, 72)
    # on the track: every step the same length
    s = S('stops'); creep(o, f, s+2.6, 84, False); [o('tk')(t, 36, 1., 92+3*i) for i, t in enumerate(np.arange(f, s+2.4, .59))]; [o('pz')(t+.295, ('Ab3', 'A3')[i % 2], .2, 72) for i, t in enumerate(np.arange(f, s+2.4, .59))]; k = 9; [o('trem')(f+i*.62, [P('A4')+i, P('Bb4')+i], .64, 60+6*i) for i in range(k)]; tune(o, 'solo', f+.1, .55, [(0, 2, 'D3'), (2, 1, 'F3'), (3, 2, 'A3'), (5.4, 2, 'G#3'), (8, 1.6, 'A3')], 96)
    DRY.append((s+2.62, s+2.78, .02)); hit(o, s+2.8, .7); o('trem')(s+2.9, ['D6', 'Eb6'], 1.4, 84)
    # left. right. nothing. up?
    l = S('lookround'); o('bass')(l, ['D2', 'Ab2'], 5.6, 82); heart(o, l+.3, l+4.5, 1.0, .62, 90); o('ob')(l+.9, 'D5', .9, 80); o('ob')(l+1.5, 'G#4', .9, 80); o('trem')(l+2.2, ['A5', 'Bb5'], 1., 86); o('trem')(l+3.2, ['B5', 'C6'], 1.1, 96); o('vox')(l+3.9, ['Eb4', 'A4'], 1.7, 90); o('bell')(l+4.0, 'G#4', 3, 96); [o('hp')(l+3.88+i*.05, P('D4')+3*i, 1., 80) for i in range(6)]
def rest():
    o = Orch(); S = clock('rest'); r = S('restup'); e = END-TAIL; creep(o, 0, r, 82); [o('tim')(t, 'D2', .5, v) for t, v in ((.4, 92), (.8, 80), (1.6, 98), (2.0, 84), (2.9, 104))]; tune(o, 'hn', .5, .40, [(0, 1.5, 'D3'), (1.5, .5, 'F3'), (2, 3, 'Ab3'), (5.4, 2.4, 'G3')], 104)
    hold(o, r, 1.6, 'G2 D3 Bb3', 74); o('gt').line(r+.05, .22, [(0, 2, 'D4'), (2, 1, 'F4'), (3, 2, 'A4'), (5, 1, 'G4'), (6, 1, 'F4')], 92); [o('tk')(r+t, 33, 2, v) for t, v in ((1.65, 108), (2.45, 114), (3.25, 122))]; [boom(r+t, -11, 58, 25, 1.8) for t in (1.65, 2.45, 3.25)]; braam(r+2.45, 2.2, 'D1', -13, .5); o('trem')(r+1.8, ['D5', 'Eb5', 'A5'], .9, 84); o('trem')(r+2.7, ['E5', 'F5', 'Bb5'], 1.5, 100); o('ch')(r+2.45, ['D3', 'Ab3', 'D4'], 1.8, 104)
def hurry():
    o = Orch(); e = END-TAIL; fit(o, 0, e, ['D2', 'Bb1', 'A1'], .16, w=.5, br=False); tune(o, 'hn', .05, e/16, THEME, 112)
def uneasy():      # he says it quietly, because the forest has gone quiet too
    o = Orch(); e = END-TAIL; o('bass')(0, ['D2', 'A2'], 2.6, 74); o('solo').line(.1, .42, [(0, 2, 'D3'), (2, 1, 'F3'), (3, 2, 'E3')], 86); o('ob')(1.5, 'Bb4', 1., 74); DRY.append((2.56, 2.64, .1)); o('bass')(2.65, ['D2', 'Eb2'], e-2.65, 96); o('trem')(2.65, ['A5', 'Bb5', 'E6'], e-2.65, 92); [o('cel')(2.7+i*.11, P('D2')+(i % 7)//2+(i // 7), .12, 74+2*i) for i in range(16)]; o('tk')(2.65, 35, 2, 106); braam(2.7, 1.9, 'D1', -17, .35); heart(o, 3.0, e, .6, .5, 88)
def dusk():
    o = Orch(); S = clock('dusk'); b = S('bonfire'); e = END-TAIL; d = b/4
    for i, x in enumerate(('D3 A3 D4 F#4', 'Bb2 F3 D4 F4', 'G2 D3 Bb3 G4', 'A2 E3 A3 C#4')): hold(o, i*d, d, x, 90, ('low', 'pad', 'ch')); [o('hp')(i*d+j*d/6, P(n_(x)[j % 4])+12, 1.4, 78) for j in range(6)]
    tune(o, 'hn', 0, d/4, BRIGHT[:4]+THEME[4:], 104); o('bell')(b-.6, 'D4', 3, 70)
    o('bass')(b, ['D2', 'A2'], 2.4, 66); [o('pz')(b+.8+i*.16, 'D4', .1, 64+4*i) for i in (0, 2, 4, 5)]; L = 2.45; q = (e-b-L)/9; [o('gt')(b+L+j*3*q, r, 1., 92) for j, r in enumerate(('D3', 'G2', 'A2'))]; [o('gt')(b+L+(j*3+k)*q, n_(c), .5, 70) for j, c in enumerate(('A3 D4 F#4', 'B3 D4 G4', 'A3 C#4 E4')) for k in (1, 2)]; tune(o, 'gt', b+L, q, [(0, 2, 'D5'), (2, 1, 'F#5'), (3, 2, 'A5'), (5, 1, 'G5'), (6, 3, 'E5')], 102); hold(o, b+L, e-b-L, 'D3 A3 D4 F#4', 74, ('pad',))
def night():      # a lullaby with a clock in it. twice the clock moves on; the third time something else is awake
    o = Orch(); S = clock('night'); g = S('guard'); w = S('wakeup'); e = END-TAIL; hold(o, 0, g/2, 'D3 A3 F4', 70, ('pad',)); hold(o, g/2, g/2, 'G2 D3 Bb3', 74, ('pad',)); tune(o, 'gt', .1, .27, THEME, 92); o('bell')(1.45, 'D5', 2, 66); o('bell')(1.8, 'D5', 2, 66)
    for i, (x, r) in enumerate((('D3 A3 D4', 'D5'), ('Bb2 F3 D4', 'Bb4'), ('A2 E3 Bb3', 'G#4'))): t = g+2*i; hold(o, t, 2., x, 70, ('pad', 'low')); o('bell')(t+.02, r, 3, 92-6*i); [o('gl')(t+j*.5, ('A5', 'E5')[j % 2], .3, 70) for j in range(4)]; tune(o, 'gl', t+.1, .24, [(0, 2, 'D5'), (2, 1, 'F5'), (3, 3, 'A5')] if i < 2 else [(0, 2, 'D5'), (2, 1, 'F5'), (3, 1.5, 'G#5')], 82)
    [o('bell')(w-1.3+.18*i, P('G#4')+i, 1.6, 74+6*i) for i in range(3)]; o('trem')(w-1.3, ['D5', 'Eb5', 'A5'], 1.25, 92); DRY.append((w-.08, w-.01, .05))
    hold(o, w, 2., 'D3 A3 D4 F#4', 80); hold(o, w+2., 2., 'G2 D3 B3 G4', 90); tune(o, 'fl', w+.2, .24, BRIGHT[:-1], 98); [o('gl')(w+.3+i*.24, x, 1, 74) for i, x in enumerate(n_('D6 A5 F#6 D6 B5 D6 A6 F#6'))]; tune(o, 'hn', w+2.1, .46, [(0, 1.5, 'D4'), (1.5, .5, 'F#4'), (2, 2, 'A4')], 104)
def hunt():
    o = Orch(); S = clock('hunt'); q = .22; e = END-TAIL
    # a tree across the path
    [o('pz')(i*q, P(('D3', 'F3', 'A3', 'F3')[i % 4]), .2, 84) for i in range(int(1.4/q))]; o('bass')(1.4, ['D2', 'Eb2'], 1.1, 88); o('trem')(1.5, ['D5', 'Eb5'], .95, 76); [o('tk')(t, 34, 1.2, 96) for t in (1.55, 2.1)]; DRY.append((2.34, 2.44, .02)); hit(o, 2.5, .95); [o('cel')(2.55+i*.09, P('D2')+(i*5 % 7), .1, 108) for i in range(20)]; o('trem')(2.5, ['A5', 'Bb5', 'E6'], 1.8, 112)
    # it stands up: half steps, all of it going up
    r = S('rears'); L = 2.15; K = 8
    for i in range(K): t = r+i*L/K; x = P('D3')+i; o('ch')(t, [x, x+3, x+6, x+12], L/K*1.06, 84+5*i); o('br')(t, [x-12, x-6], L/K*1.05, 80+5*i); o('trem')(t, [x+24, x+30], L/K*1.05, 84+5*i)
    roll(o, r+.6, r+L-.03); riser(r+.3, r+L, -12); hit(o, r+L+.03, 1.1); o('ch')(r+L+.03, ['D3', 'Ab3', 'D4', 'F4', 'Ab4'], 1.3, 126)
    s = S('strike'); o('trem')(s, ['D6', 'Eb6', 'A6'], 1.4, 112); [o('tim')(s+i*.09, 'A2', .1, 70+3*i) for i in range(15)]; DRY.append((s+1.30, s+1.42, .01)); hit(o, s+1.45, 1.2)
    # run
    k = S('chase'); hit(o, k, .8); fit(o, k, S('pitfall')+.0, ['D2', 'Eb2', 'E2', 'F2', 'Gb2', 'G2'], .118, w=1.); tune(o, 'tp', k, .236, [(0, 3, 'D4'), (3, 1, 'F4'), (4, 2, 'Eb4'), (6, 2, 'G4'), (8, 2, 'E4'), (10, 2, 'G4'), (12, 2, 'Bb4'), (14, 2, 'A4'), (16, 3, 'C#5')], 124, 12); o('cy')(k+2.2, 57, 3, 112)
    p = S('pitfall'); drive(o, p, ['Ab2'], .098, w=1.); DRY.append((p+.78, p+.86, .02)); [o('vio')(p+.88+i*.055, P('D6')-i, .06, 118) for i in range(22)]; [o('low')(p+.88+i*.055, P('D5')-i, .06, 116) for i in range(22)]; hit(o, p+2.2, 1.); o('bass')(p+2.3, ['D2', 'Eb2'], 1.1, 90)
def pit():
    o = Orch(); S = clock('pit')      # do not breathe
    o('bass')(0, ['D1', 'Eb2'], 4.1, 92); o('trem')(.2, ['A5', 'Bb5'], 1.9, 74); o('trem')(2.1, ['G#5', 'A5'], 1.8, 64); heart(o, .3, 4.1, .72, .95, 104); [o('cel')(2.2+i*.12, P('D2')+(i % 5)//2, .13, 86-3*i) for i in range(14)]; o('vox')(.5, ['D4', 'Eb4'], 1.6, 80)
    # we leave. now
    k = S('pitorder'); L = 2.6; hold(o, k, L/2, 'D3 A3 D4 F4', 92); hold(o, k+L/2, L/2, 'Bb2 F3 D4 F4', 104); tune(o, 'hn', k+.1, L/8, THEME[:-1], 116); [o('tim')(k+i*L/8, 'D2', .4, 86+4*i) for i in range(8)]; hit(o, k+2.6, .9, 'Bb0'); o('low')(k+2.7, ['Bb2', 'F3', 'E4'], 2., 98)
    c = S('climbout'); e = END-TAIL; fit(o, c-.65*0, e, ['D2', 'Bb1', 'A1'], .165, w=.8); q = (e-c)/12; tune(o, 'hn', c, q, [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'A4'), (7, 1, 'G4'), (8, 2, 'Bb4'), (10, 2, 'A4')], 120)
def lost():      # they run at the major chord with their arms up, and it is not there
    o = Orch(); S = clock('lost'); g = S('gone'); q = .165; fit(o, 0, g-.1, ['D2', 'F2', 'G2', 'A2'], q, w=.6, br=False); tune(o, 'hn', .05, g/17, BRIGHT[:-1]+[(15, 2, 'F#4')], 118); tune(o, 'vio', .05, g/17, BRIGHT[:-1], 100, 12); riser(g-1.4, g-.05, -15)
    # the bay. everything stops; one low note, and the wind
    DRY.append((g-.03, g+.35, .3)); hit(o, g+1.25, .85, 'Bb0'); o('bass')(g+1.2, ['D2', 'Eb2'], 3.6, 90); o('trem')(g+1.4, ['A5', 'Bb5'], 3.4, 78); tune(o, 'solo', g+2.3, .5, [(0, 2, 'D4'), (2, 1, 'F4'), (3, 2, 'Eb4')], 94)
    # faces: a lament. the tune falls instead of rising
    h = S('horror'); L = S('console')-h; hit(o, h+.15, .6, 'G0')
    for i, x in enumerate(('G2 D3 Bb3 G4', 'Eb3 G3 Bb3 Eb4', 'C3 G3 Eb4 G4', 'A2 E3 A3 C#4')): hold(o, h+i*L/4, L/4, x, 88+4*i, ('low', 'pad', 'ch'))
    tune(o, 'solo', h+.2, L/16, [(0, 2, 'D5'), (2, 1, 'C5'), (3, 1, 'Bb4'), (4, 3, 'G4'), (7, 1, 'A4'), (8, 2, 'Bb4'), (10, 1, 'A4'), (11, 1, 'G4'), (12, 3.6, 'A4')], 112); tune(o, 'vio', h+.2, L/16, [(8, 2, 'D5'), (10, 1, 'C5'), (11, 1, 'Bb4'), (12, 3.6, 'C#5')], 92)
    # the captain: quiet; then the whole tune, warm, in major at the end of it
    c = S('console'); L = S('back')-c; hold(o, c, 1.7, 'D3 A3 D4', 68, ('pad',)); o('hp')(c+.6, 'A4', 2, 70); o('hp')(c+1.1, 'D5', 2, 72); k = c+1.7; q = (L-1.7)/16
    for i, x in enumerate(('D3 A3 D4 F4', 'Bb2 F3 D4 F4', 'F3 C4 F4 A4', 'D3 A3 D4 F#4')): hold(o, k+i*4*q, 4*q, x, 80+5*i, ('low', 'pad')); [o('gt')(k+(4*i+j)*q, P(n_(x)[1+j % 3]), q*.9, 74) for j in range(4)]
    tune(o, 'hn', k, q, THEME[:-1]+[(12, 4, 'F#4')], 104); tune(o, 'solo', k, q, THEME[:-1]+[(12, 4, 'F#4')], 92, -12)
    b = S('back'); e = END-TAIL; fit(o, b, e, ['D2', 'Bb1', 'C2'], .17, w=.5, br=False); tune(o, 'hn', b+.05, (e-b)/16, THEME, 116); [o('tk')(b+t, 37, 1, 112) for t in (0, 1.0, 1.75)]
def mark_():      # somebody wrote this for them; a crooked little waltz; then the sky, and everything under it is awake
    o = Orch(); S = clock('mark_'); p = S('puzzled'); w = S('wholeisle'); e = END-TAIL; creep(o, 0, p, 80); [o('bell')(t, x, 3, v) for t, x, v in ((.3, 'D4', 82), (1.25, 'Ab4', 88), (2.5, 'Eb4', 94))]; hit(o, 1.2, .55); o('ch')(1.25, ['D3', 'Ab3', 'D4'], 2.2, 88)
    n = 9; q = (w-p)/n; [o('pz')(p+i*q, ('D3', 'F4', 'Ab4', 'Bb2', 'E4', 'G4', 'A2', 'C#4', 'G4')[i], .25, 98 if i % 3 == 0 else 78) for i in range(n)]; tune(o, 'ob', p, q, [(0, 1, 'D5'), (1, .5, 'F5'), (1.5, 1, 'G#5'), (3, 1, 'E5'), (4, 1.6, 'Bb5'), (6, 1, 'A5'), (7, 1.4, 'C#5')], 96); riser(w-1.5, w-.02, -15); roll(o, w-1., w-.03, 40, 116)
    L = e-w; G = (('D2 D3 A3 D4 F4 A4', .22), ('Bb1 Bb2 F3 D4 F4 Bb4', .20), ('G1 G2 D3 Bb3 G4 Bb4', .20), ('Eb2 Eb3 Bb3 Eb4 G4 Bb4', .18), ('D2 D3 Ab3 D4 F4 Ab4', .20)); t = w
    for i, (c, f) in enumerate(G):
        d = L*f; c = n_(c); o('org')(t, c, d*1.03, 108); o('ch')(t, c[2:], d*1.04, 122); o('br')(t, c[1:4], d*1.02, 116); o('low')(t, c[2:], d, 108); [o('tk')(t+k*d/4, 36, 1.4, 122 if k == 0 else 98) for k in (0, 2, 3)]; o('tom')(t, 41, 1.2, 112); boom(t, -13, 60, 30, 1.2); m = sorted(P(x)+12 for x in c[2:]); k_ = max(8, round(d/.16)); [o('vio')(t+j*d/k_, m[j % 4]+(12 if j % 8 > 3 else 0), d/k_*.95, 96) for j in range(k_)]; t += d
    tune(o, 'hn', w, L*.84/18, THEME+[(16, 2, 'G4')], 124); tune(o, 'tp', w, L*.84/18, THEME+[(16, 2, 'G4')], 116); braam(w, 2.2, 'D1', -13, .7); braam(e-L*.2, 2.4, 'D1', -10, .9); o('cy')(w, 57, 4, 116)
def door_():      # it has their name on it, nearly. slow feet; a slow drum; a door
    o = Orch(); S = clock('door_'); s = S('slowwalk'); h = S('hut'); a = S('atdoor'); e = END-TAIL; o('bass')(0, ['D2', 'A2'], s, 80); o('trem')(.2, ['A5', 'Bb5'], 2., 70); hit(o, 1.75, .7); o('ch')(1.8, ['D3', 'Ab3', 'D4', 'F4'], 1.9, 104); [o('gl')(1.8+.2*i, x, 1.2, 84) for i, x in enumerate(n_('D6 G#5 D5 A5 Eb6'))]; riser(s-1.2, s-.02, -15)
    L = h-s; hit(o, s, .9)      # slow motion: every beat is a step
    for i, x in enumerate(('D3 A3 D4 F4', 'Bb2 F3 D4 F4', 'G2 D3 Bb3 G4', 'A2 E3 A3 C#4')): t = s+i*L/4; hold(o, t, L/4, x, 100+4*i, ('low', 'pad', 'ch')); o('br')(t, n_(x)[:3], L/4, 96+5*i); o('org')(t, n_(x)[:3], L/4, 84); o('tk')(t, 34, 2, 124); o('tom')(t, 40, 1.4, 110); o('tk')(t+L/8, 36, 1.2, 98)
    tune(o, 'hn', s, L/16, THEME, 122); tune(o, 'vio', s, L/16, THEME, 112, 12)
    # the fog, the roof
    L = a-h; creep(o, h, a, 86); hold(o, h, L/2, 'D3 F3 Ab3', 70, ('pad',)); hold(o, h+L/2, L/2, 'D3 F3 B3', 76, ('pad',)); o('vox')(h+.5, ['D4', 'Ab4'], 2.4, 84); [o('bell')(h+t, x, 3, 84) for t, x in ((.2, 'D4'), (2.6, 'Ab3'), (4.4, 'Eb4'))]; heart(o, h+2.4, a, 1.1, .85, 92)
    # in, or not in
    heart(o, a, a+2.6, .85, .6, 104); o('trem')(a+.2, ['A5', 'Bb5'], 2.3, 84); o('bass')(a, ['D2', 'Eb2'], 2.6, 88); o('pn')(a+1.4, ['D1', 'Eb1'], 4, 86); k = a+2.9; hold(o, k, 1.35, 'D3 A3 D4 F4', 96, ('low', 'pad')); tune(o, 'hn', k, .20, THEME[:-1], 114); DRY.append((k+1.6, k+1.75, .2)); riser(e-1.1, e-.03, -13); o('trem')(k+1.8, ['Eb6', 'E6'], e-k-1.85, 88); o('bass')(k+1.8, ['D1', 'D2'], e-k-1.85, 96)
def trailer_():      # ../trailer/music.py: the same orchestra plays the trailer
    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'trailer')); import music; music.play(globals())
