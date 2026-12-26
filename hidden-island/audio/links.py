"""Music for the scenes added in the widescreen film, and where the older pieces lie on the new timelines. Used by score.py part1|part2|part3|part4.
part1 calm 0 | north 4.5 | the storm 7.7 | wheel torn 26.7 | dragged west 29.5 | card swings 34.5 | the wave rises 37.5 | faces 41.5 | it falls 44.1, hits 45.35 | compass 46.7 | out 48.9 - 53.4
part2 awake 0 | fog .. waterfall 4.6 | the hole 38.43 | the boat goes down 42.93 | rowing .. the sign 47.43 | the boot prints 76.63 - 81.43
part3 journey 0 | no ship 59 | the lantern 64 | the hut 69.5 - 75.5          part4 the hut"""
def drive(t0, e, bars, ev, full=True, db=0):      # seven beats, never eight
    C = {'D2': 'D4 F4 A4 D5', 'Eb2': 'Eb4 G4 Bb4 Eb5', 'Bb1': 'D4 F4 Bb4 D5', 'G1': 'D4 G4 Bb4 D5', 'A1': 'C#4 E4 A4 E5', 'C2': 'C4 Eb4 G4 C5'}; lw = Part(48, -17+db, -.1, hi=4200, env=ev); ce = Part(42, -18+db, .2, env=ev); ru = Part(48, -20+db, .3, lo=250, env=ev); dk = Part(116, -13+db, 0, env=ev, wet=.5); dl = Part(117, -16+db, -.2, env=ev, wet=.5); cs = Part(52, -16+db, 0, env=ev, wet=.7); hb = Part(61, -17+db, 0, env=ev, wet=.5)
    for b, r in enumerate(bars):
        t1 = t0+b*8*e; c = [P(x) for x in C[r].split()]
        for i, k in enumerate((0, 0, 7, 0, 3 if r in ('D2', 'G1', 'C2') else 4, 0, 7, 12)):
            a = i in (0, 3, 6); lw(t1+i*e, P(r)+12+k, e*.7, 118 if a else 84); ce(t1+i*e, [P(r)+k, P(r)+12+k], e*.6, 116 if a else 82); full and [ru(t1+(i+h/2)*e, c[(i+h) % 4]+12, e*.45, 104 if a else 86) for h in (0, 1)]
        for i in (0, 3, 6): dk(t1+i*e, 36, 1.2, 124 if i == 0 else 106); dl(t1+i*e, 42, .9, 112 if i == 0 else 94); cs(t1+i*e, c, e*1.8, 120 if i == 0 else 104); hb(t1+i*e, [x-12 for x in c[:3]], e*1.5, 114)
        braam(t1, 8*e, P(r)-12, -14.5+db, .6)
def part1():
    # the last fair morning: the tune as they remember it
    b = 7.45/16; st = Part(48, -18, 0, wet=.5, env=[(0, 0), (.5, .8), (4.5, 1.1), (6.6, .9), (7.62, .2), (7.7, 0), (END, 0)]); hn = Part(60, -16.5, -.2, wet=.5); vi = Part(49, -20, .2, wet=.5, env=st.env); fl = Part(73, -24, .25, wet=.5); hp = Part(46, -23, .35, wet=.5); tm = Part(47, -19, 0, wet=.5); bs = Part(43, -21, 0, env=st.env)
    for i, c in enumerate(('D3 A3 D4 F#4', 'G2 B3 D4 G4', 'E3 B3 E4 G4', 'A2 A3 C#4 E4')): c = c.split(); t = .1+i*4*b; st(t, c, 4*b, 100); bs(t, P(c[0])-12, 4*b, 100); tm(t, c[0], 1, 96); [hp(t+k*b/2, P(sorted(c, key=P)[k % 4])+12, 1.2, 80) for k in range(8)]
    hn.line(.1, b, BRIGHT, 112); vi.line(.1, b, BRIGHT, 108, tr=12); [fl(4.6+i*.2, p, .2, 78) for i, p in enumerate('A5 B5 D6 B5 A5'.split())]; [tm(6.75+i*.065, 'A2', .1, 40+5*i) for i in range(14)]; riser(6.4, 7.68, -20)
    # the wheel goes. the ship belongs to the storm
    ev = [(26.6, 0), (27.3, .7), (28.0, 1.0), (28.06, .3), (29.4, 1), (34.4, 1.35), (34.5, 0), (37.4, 0), (END, 0)]; tk = Part(116, -12.5, 0, wet=.5); lo = Part(117, -15, 0, wet=.5); cy = Part(0, -21, 0, drum=True, wet=.5); br = Part(61, -16, 0, wet=.5); org = Part(19, -19, 0, wet=.6); ch = Part(52, -16, 0, wet=.7); hn = Part(60, -15.5, -.2, wet=.5); tp = Part(56, -17.5, .2, wet=.5); bell = Part(14, -21, 0, wet=.8)
    drive(29.5-1.4, .175, ['A1'], ev, False); braam(28.05, 1.6, 'Eb1', -9, .9); boom(28.05, -7); br(28.05, ['Eb3', 'A3', 'D4'], .8, 120)
    drive(29.5, .1562, ['D2', 'Bb1', 'G1', 'A1'], ev); hn.line(29.5, .3124, THEME, 124); tp.line(32.0, .3124, [(b_-8, d, p) for b_, d, p in THEME if b_ >= 8], 122, tr=12); cy(29.5, 57, 4, 116); cy(32, 57, 3, 108); org(29.5, ['D2', 'D3', 'A3'], 2.5, 104); org(32, ['G1', 'G2', 'D3'], 2.5, 108)
    # the card turns from north to west. everything holds its breath to read it
    cl = Part(44, -20, 0, lo=300, wet=.5, env=swell(34.5, 37.45, .15, 1.3)+[(37.5, 0), (END, 0)]); wb = Part(115, -21, .2, wet=.5); dr = Part(43, -21, 0, env=swell(34.5, 37.5, .5, 1.1)+[(37.52, 0), (END, 0)]); [cl(34.5+i*.6, [P('A4')+i, P('Eb5')+i], .62, 104) for i in range(5)]; [wb(34.55+i*.245, 76 if i % 4 else 72, .15, 84+3*i) for i in range(12)]; dr(34.5, ['D2', 'Eb2'], 3, 95); bell(36.9, 'Ab3', 3, 100)
    # behind them the sea stands up
    ev = swell(37.5, 41.44, .25, 1.6, 1.6)+[(41.48, 0), (END, 0)]; s = Part(48, -15, 0, env=ev, wet=.5); c = Part(52, -14, 0, env=ev, wet=.7); o = Part(19, -18, 0, env=ev, wet=.6); [(s(37.5+i, x.split(), 1.02, 116), c(37.5+i, x.split(), 1.02, 118), o(37.5+i, [P(x.split()[0])-12, *x.split()], 1.02, 108)) for i, x in enumerate(('D3 A3 D4 F4', 'Eb3 Bb3 Eb4 G4', 'E3 B3 E4 G4 B4', 'F3 C4 F4 Ab4 D5'))]; [tk(37.5+t, 36, 1.2, v) or lo(37.5+t, 40, 1.2, v-10) for t, v in ((0, 96), (1, 104), (2, 112), (2.5, 106), (3, 120), (3.33, 112), (3.66, 120))]; [braam(37.5+i, 1.1, r, -17+2*i, .4+.15*i) for i, r in enumerate(('D1', 'Eb1', 'E1', 'F1'))]; riser(38.6, 41.46, -13)
    # their faces: a heart, one high thread. then the lip begins to fall
    DRY.append((41.48, 41.6, .02)); bt = Part(116, -17, 0, hi=600); [bt(t, 36, .8, v) or bt(t+.17, 38, .5, v-20) for t, v in ((41.65, 108), (42.35, 112), (43.0, 116), (43.55, 122))]; th = Part(44, -23, 0, lo=500, wet=.6, env=swell(41.6, 45.2, .2, 2.0)+[(45.24, 0), (END, 0)]); th(41.6, ['A5', 'Bb5'], 2.5, 104); th(44.1, ['A5', 'Bb5', 'D6', 'Eb6'], 1.15, 122); riser(43.2, 45.2, -9); DRY.append((45.2, 45.32, .012))
    braam(45.35, 4.2, 'D1', -4.5, 1.); boom(45.35, -2.5, 80, 22, 4); tk(45.35, 31, 3, 127); lo(45.35, 33, 3, 127); cy(45.35, 57, 5, 127); ch(45.35, ['D3', 'Ab3', 'D4', 'F4', 'B4'], 1.5, 127); org(45.35, ['D1', 'D2', 'Ab2', 'D3', 'F3'], 1.6, 122); br(45.35, ['D3', 'Eb3', 'Ab3', 'D4'], 1.4, 126); boom(46.1, -8, 60, 24, 2)
    # glass. the needle has no north any more
    gl = Part(8, -20, .2, wet=.8); gl(47.25, ['C#6', 'D6', 'G#6'], 2, 124); bell(47.25, 'C#4', 5, 118); braam(47.25, 1.8, 'C#1', -13, .5); boom(47.25, -11); [gl(47.4+i*.13, ('D6', 'G#5', 'C#6', 'F5', 'B5', 'E5', 'A#5', 'D5')[i], .5, 92-6*i) for i in range(8)]
    # out: a ringing in the ears, the tune in pieces, a heart going slowly
    ri = Part(44, -31, 0, lo=2000, wet=.6, env=[(48.6, 0), (49.2, 1), (52, .5), (53.3, 0), (END, 0)]); ri(48.7, ['E7'], 4.5, 90); vc = Part(42, -20, -.15, wet=.7); vc.line(49.3, .78, [(0, 1.5, 'D3'), (1.5, .5, 'F3'), (2, 2.6, 'A3')], 84); pd = Part(52, -25, 0, wet=.7, env=[(48.9, 0), (50, 1), (52.4, .8), (53.4, 0), (END, 0)]); pd(48.9, ['D3', 'F3', 'A3'], 4.4, 84); [bt(t, 36, .8, v) or bt(t+.24, 38, .5, v-24) for t, v in ((49.1, 100), (50.2, 92), (51.4, 82), (52.7, 70))]
def part2():
    # one eye, then the other
    pn = Part(0, -22, .1, wet=.7); [pn(t, p, 3, v) for t, p, v in ((.55, 'A4', 56), (1.3, 'D5', 60), (2.0, 'F5', 66), (3.1, 'E5', 58), (3.12, 'D2', 60))]; pd = Part(48, -27, 0, wet=.6, env=[(0, 0), (1.5, .5), (3.5, 1), (5.4, 0), (END, 0)]); pd(.2, ['D3', 'A3'], 4.8, 78); vc = Part(42, -22, -.15, wet=.6); vc.line(2.3, .6, [(0, 1.6, 'D3'), (1.6, .7, 'F3'), (2.3, 1.6, 'E3')], 84)
    # the hole: the smile falls off the tune
    t = 38.43; br = Part(61, -19, 0, wet=.5); br(t+.12, ['D3', 'Ab3', 'D4'], 1.0, 112); braam(t+.1, 3.0, 'D1', -15, .5); boom(t+.1, -13); st = Part(48, -20, 0, wet=.5, env=[(t, 0), (t+1, .6), (t+3, 1.1), (t+4.5, .8), (t+4.6, 0), (END, 0)]); st(t+.8, ['D3', 'F3', 'Bb3'], 1.8, 96); st(t+2.6, ['C#3', 'E3', 'A3'], 1.9, 98); bn = Part(70, -21, -.1, wet=.5); bn.line(t+1.0, .42, [(0, 1.4, 'D3'), (1.5, .5, 'C#3'), (2, 1.5, 'C3'), (3.6, .5, 'B2'), (4.1, 2.4, 'Bb2'), (6.5, 1.5, 'A2')], 92)
    # hands on ropes: wood is what they need, and there it stands
    t = 42.93; q = 4.5/16; pz = Part(45, -17, .1, wet=.45); cb = Part(42, -18, .15); hn = Part(60, -17, -.2, wet=.5); dk = Part(116, -16, 0, wet=.5); fi = Part(48, -21, .2, wet=.5, env=[(t, .7), (t+4.4, 1.2), (t+4.7, 0), (END, 0)])
    for i in range(16): r = ('D3', 'Bb2', 'G2', 'A2')[i//4]; pz(t+i*q, P(r)+(0, 12, 7, 12)[i % 4], .2, 108 if i % 4 == 0 else 84); cb(t+i*q, P(r)-(12 if P(r) > 45 else 0), q*.7, 104 if i % 4 == 0 else 78); i % 4 == 0 and (dk(t+i*q, 38, .8, 106), fi(t+i*q, {'D3': ['D4', 'F4', 'A4'], 'Bb2': ['D4', 'F4', 'Bb4'], 'G2': ['D4', 'G4', 'Bb4'], 'A2': ['C#4', 'E4', 'A4']}[r], 4*q, 92))
    hn.line(t, q, THEME, 110); boom(t+3.5, -14)
    # boots in boots
    t = 76.63; hp = Part(46, -20, .3, wet=.6); lp = Part(43, -23, 0, env=[(t-.2, 0), (t+.6, 1), (t+3, 1.3), (END, 0)]); lp(t, ['D2', 'Eb2'], 4.7, 86); pz2 = Part(45, -18, .1, wet=.5); [pz2(t+.2+i*.56, p, .3, 96-4*(i % 2)) for i, p in enumerate('D3 A3 F3 Bb3 D3'.split())]; cl = Part(44, -18, 0, lo=300, wet=.5, env=swell(t+1.8, t+3.0, .1, 1.5)+[(t+3.04, .8), (END-.1, 0), (END, 0)]); cl(t+1.8, ['D5', 'Eb5'], 1.2, 110); cl(t+3.02, ['Ab4', 'D5', 'Eb5', 'A5'], 1.7, 116); braam(t+3.02, 1.75, 'D1', -11, .7); boom(t+3.02, -9); tk = Part(116, -14, 0, wet=.5); tk(t+3.02, 34, 2, 122); bell = Part(14, -22, 0, wet=.8); bell(t+3.04, 'D3', 4, 104)
def part3():
    # an empty bay, and one cello
    t = 59.; pd = Part(48, -21, 0, wet=.6, env=[(t, 0), (t+1, .8), (t+3.6, 1.2), (t+5.3, 0), (END, 0)]); [pd(t+a, c.split(), 1.75, 92) for a, c in ((0, 'D3 A3 F4'), (1.7, 'Bb2 F3 D4'), (3.4, 'G2 D3 Bb3 C#4'))]; vc = Part(42, -16.5, -.15, wet=.6); vc.line(t+.2, .52, [(0, 2.6, 'D4'), (2.6, .8, 'F4'), (3.4, 2.4, 'E4'), (5.8, .9, 'D4'), (6.7, 3, 'C#4')], 108); hn = Part(60, -24, .3, wet=.8); hn.line(t+2.2, .5, [(0, 2, 'A3'), (2, 1, 'G3'), (3, 2.4, 'A3')], 84); boom(t+1.1, -14, 55, 26, 2); vo = Part(53, -24, 0, wet=.8, env=swell(t+.5, t+4.9, .2, 1.2)+[(t+5.4, 0), (END, 0)]); vo(t+.5, ['D4', 'F4'], 2.2, 88); vo(t+2.7, ['Bb3', 'D4'], 2.4, 92)
    # the lantern plays their tune back at them; then another answers, and another
    t = 64.; lp = Part(43, -23, 0, env=[(t-.2, 0), (t+.8, 1), (t+5.4, 1.2), (t+6.2, 0), (END, 0)]); lp(t, ['D2', 'Ab2'], 6, 88); mb = Part(10, -19, .15, wet=.8); mb.line(t+.25, .30, [(0, 2, 'D4'), (3, 1, 'F4'), (4, 2, 'A4'), (6, 1, 'G#4')], 100, tr=12); ce = Part(8, -17, -.2, wet=.8); vo = Part(52, -18, 0, wet=.7, env=swell(t+2, t+5.3, .15, 1.4)+[(t+5.5, 0), (END, 0)])
    for i, p in enumerate(('D5', 'F5', 'Ab5', 'B5', 'D6')): ce(t+2.2+.36*i, [p, P(p)-12], 1.6, 100+5*i); boom(t+2.2+.36*i, -19+i, 58, 34, .7)
    vo(t+2.2, ['D3', 'F3', 'Ab3'], 1.5, 104); vo(t+3.65, ['D3', 'Ab3', 'B3', 'F4'], 1.8, 114); cl = Part(44, -20, 0, lo=300, wet=.5, env=swell(t+3.3, t+5.3, .1, 1.4)+[(t+5.48, 0), (END, 0)]); cl(t+3.3, ['G#5', 'A5', 'D6'], 2.1, 112); riser(t+4.2, t+5.48, -20)
PARTS = dict(      # older piece, [(from, to, moved by)], its own length, new music, riding levels for the new scenes
    part1=('film', [(0, 19.3, 7.7)], 82., part1, [(0, -2), (6.8, -3), (26.62, -4), (28, -7), (29.5, -11.5), (34.4, -10.5), (34.6, -5), (37.5, -9), (41.4, -7), (41.6, -1), (44.1, -5), (45.3, -4), (47, -4), (49, 0), (53.4, 0)]),
    part2=('film', [(19.73, 52.75, -15.13), (52.75, 82.1, -5.37)], 82., part2, [(0, 0), (4.4, 0), (38.3, -5), (38.5, -2), (42.9, -3), (47.4, -4), (76.7, -2), (81.4, -2)]),
    part3=('journey', [(0, 59, 0), (59, 65.1, 10.5)], 65., part3, [(59.1, -5), (63.8, -5), (64.2, -4), (69, -4)]),
    part4=('hut', [(0, 99, 0)], 21.13, lambda: 0, []))
