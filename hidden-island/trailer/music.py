"""The trailer's music, played by the film's own orchestra: score.py blk:trailer_ <seconds> <out>. Written cut by cut against edl.py: dread, then drums that never let go, one hole of silence, and everything at once"""
def play(g):
    import edl; globals().update({k: v for k, v in g.items() if k[:2] != '__'}); A = edl.at; o = Orch(); L = edl.LEN; ORDER = [c[0] for c in edl.CUT]; Z = lambda k: A(k)+L[k]
    def war(a, b, beat, w=1., roots=('D2',)):      # the battery: big drums, low brass, a pulse under everything
        n = max(1, int(round((b-a)/beat))); e = (b-a)/n
        for i in range(n):
            t = a+i*e; q = i % 8; r = roots[i*len(roots)//n]
            if q in (0, 3, 6): o('tk')(t, 36, 1.4, min(127, int(127*w))); o('tom')(t, 38, 1.2, min(127, int(124*w))); boom(t, -14+4*(w-1)*3+(3 if q == 0 else 0), 72, 32, .75)
            else: o('tk')(t, 47, .5, min(127, int((86+5*q)*w)))
            if i % 2: o('tom')(t+e/2, 50, .4, min(127, int(88*w)))
            o('bass')(t, P(r)-12, e*.8, min(127, int(114*w))); q in (0, 4) and o('br')(t, [P(r), P(r)+7, P(r)+12], e*3.4, min(127, int(122*w)))
    def blow(t, w=1.15, r='D1', ch='D3 A3 D4 F4', d=1.8): hit(o, t, w, r); boom(t, -5+4*(w-1), 60, 24, 1.6); o('ch')(t, n_(ch), d, 124); o('org')(t, n_(ch)[:3], d, 108); o('br')(t, n_(ch), d*.7, 124)
    braams = lambda t, d, r, db_=-9: (braam(t, d, r, db_, 1.), o('bass')(t, P(r)+12, d, 120))
    run = lambda t0, n, top: [o('vio')(t0+i*.06, P(top)-i, .08, 120) for i in range(n)]
    # a heart, a whisper, a blow
    heart(o, .1, A('dark1')+.1, .62, .45, 118); o('trem')(A('hush')-.2, ['A5', 'Bb5'], 1., 70); riser(A('hush')+.1, A('logo')-.03, -9); lo = A('logo'); blow(lo+.02, 1.25, 'D1', 'D3 A3 D4 A4', 2.4); o('bell')(lo+.05, 'D5', 3, 96); braams(lo+.02, 2.4, 'D1')
    # some places are on no map for a reason: slow braams, a clock, the tune alone
    a = A('isle'); hold(o, a, A('c1')-a, 'D3 A3 D4 F4', 88, ('low', 'pad', 'ch')); tune(o, 'solo', a+.2, .56, THEME, 112, -12); [o('gl')(a+i*.62, n, 1.6, 86) for i, n in enumerate(n_('D5 A5 F5 Ab5 D5 A5 Bb5 G#5'))]; war(A('isle'), A('c1')-.1, .62, .72); braams(A('isle'), 2.4, 'D1', -13); braams(A('rain'), 2.2, 'Eb1', -13); riser(A('rain')+1., A('c1')-.02, -10); roll(o, A('rain')+1.2, A('c1')-.03, 40, 122)
    for k, r, ch in (('c1', 'D1', 'D3 A3 D4 F4'), ('c2', 'Bb0', 'Bb2 F3 Bb3 D4'), ('c3', 'Eb1', 'Eb3 Bb3 Eb4 A4')): t = A(k); blow(t, 1.2, r, ch, L[k]); braams(t, L[k], r); riser(t+.7, Z(k)-.02, -11)
    e = A('eye'); creep(o, e, A('birth'), 108); war(e, A('birth'), .42, .78); hit(o, A('birth'), 1.1, 'Eb1'); war(A('birth'), A('c2')-.05, .27, .95, ('Eb2', 'F2')); o('ch')(A('birth'), n_('Eb4 Bb4 Eb5'), 2.1, 122); roll(o, A('birth')+.9, A('c2')-.03, 50, 125); riser(A('birth')+.8, A('c2')-.02, -9)
    r = A('ridge'); hold(o, r, 2.1, 'G2 D3 Bb3 D4 G4', 108, ('low', 'pad', 'ch')); hold(o, A('valley'), 2.8, 'Eb3 Bb3 Eb4 G4', 116, ('low', 'pad', 'ch')); tune(o, 'hn', r, .29, BRIGHT, 122); war(r, A('c3')-.05, .36, .88, ('G1', 'Eb2')); [boom(A('valley')+t, -7, 50, 22, 1.2) for t in (.1, 1.3)]; roll(o, A('valley')+1.5, A('c3')-.03, 44, 125); riser(A('valley')+1.4, A('c3')-.02, -9)
    # drums and nothing but
    u = A('uneasy'); o('trem')(u, ['A5', 'Bb5'], 1.5, 92); war(u, A('ots'), .25, .8); riser(u+.4, A('ots')-.02, -10); s = A('ots'); fit(o, s, A('gold')-.12, ['D2', 'Bb1', 'G1', 'A1', 'Bb1', 'Eb2'], .15, w=1.); war(s, A('gold')-.12, .19, 1., ('D2', 'Bb1', 'G1', 'A1')); q = (A('gold')-s)/18; tune(o, 'hn', s, q, THEME, 127); tune(o, 'tp', s, q, THEME, 124); [hit(o, A(k), .85, 'D1') for k in ('ots', 'cannon', 'climbs', 'fight', 'torn')]; [o('ch')(A(k), n_(c), 1.9, 124) for k, c in (('ots', 'D4 A4 D5'), ('climbs', 'Bb3 F4 D5'), ('fight', 'G3 D4 Bb4'))]; run(A('cannon'), 16, 'A6'); braams(A('torn'), .9, 'Eb1')
    # it lets you come. gold light, a voice, one wrong note
    w = A('gold'); hold(o, w, 1.7, 'Bb2 F3 D4 G4', 92, ('pad', 'ch')); hold(o, A('island'), 1.9, 'G2 D3 Bb3 D4', 98, ('low', 'pad', 'ch')); hold(o, A('mist'), 1.8, 'A2 E3 Bb3 C#4', 104, ('low', 'pad', 'ch')); o('vox')(w+.1, ['D5'], 2.4, 100); o('vox')(A('island')+.9, ['Bb4'], 2.4, 100); heart(o, w+.2, A('w1')-.3, .8, .5, 118); riser(A('mist')+.4, A('w1')-.02, -8); roll(o, A('mist')+.6, A('w1')-.03, 44, 126)
    # three rules
    for k, r_, ch, nx in (('w1', 'D1', 'D3 Ab3 D4 F4', 'eyes'), ('w2', 'Eb1', 'Eb3 A3 Eb4 Gb4', 'gale'), ('w3', 'F1', 'F3 B3 F4 Ab4', 'rears')): blow(A(k), 1.3, r_, ch, L[k]+.4); braams(A(k), L[k]+.5, r_, -7); hit(o, A(nx), .8, r_)
    creep(o, A('eyes'), A('w2'), 112); heart(o, A('eyes')+.2, A('w2')-.2, .7, .36, 122); war(A('eyes')+1.2, A('w2')-.05, .2, .8); riser(A('eyes')+1., A('w2')-.02, -9); war(A('gale'), A('w3')-.04, .18, .95, ('Eb2',)); run(A('gale')+.3, 14, 'F6'); re = A('rears'); [o('br')(re+k*.23, [P('D3')+k, P('Eb3')+k, P('A3')+k], .3, 104+4*k) for k in range(6)]; war(re, A('dark2')-.04, .175, 1., ('F2', 'Gb2')); riser(re+.2, A('dark2')-.02, -7); DRY.append((A('dark2')-.01, A('w_run')-.02, .015))
    # run, and it does not stop for anybody
    k = A('w_run'); blow(k, 1.4, 'C1', 'C3 G3 C4 Eb4', .7); braams(k, .8, 'C1', -6); c = A('chase'); f = A('tower'); fit(o, c, f, ['D2', 'Eb2', 'F2', 'Gb2', 'G2', 'Ab2', 'A2', 'Bb2'], .135, w=1.); war(c, f, .165, 1., ('D2', 'Eb2', 'F2', 'G2', 'A2')); q = (f-c)/17; tune(o, 'hn', c, q, THEME, 127); tune(o, 'tp', c, q, THEME, 126); tune(o, 'vio', c, q, THEME, 118, 12); [o('ch')(c+i*q*4, [P('D3')+2*i, P('A3')+2*i, P('D4')+2*i, P('F4')+2*i], q*4, 118+2*i) for i in range(4)]; [hit(o, A(x), .9, 'D1') for x in ('chase', 'cargo', 'escape', 'pound', 'walk', 'snap', 'strike')]; run(A('pit'), 12, 'D7'); run(A('drag'), 18, 'F6'); blow(f, 1.2, 'A0', 'A2 E3 Bb3 C#4', 1.2); riser(f, A('lip'), -7); roll(o, f, A('lip')-.05, 70, 127)
    # the wave hangs. a child's voice, a heart, and then no sound at all
    l = A('lip'); o('vox')(l+.05, ['D5', 'A5'], 2., 104); o('bass')(l, ['D1', 'D2'], 2.1, 100); heart(o, l+.15, A('hit')-.35, .75, .5, 120); riser(l+.8, A('hit')-.2, -7); DRY.append((A('hit')-.2, A('hit')-.02, .008)); h = A('hit'); blow(h, 1.5, 'D1', 'D3 Ab3 D4 F4 Ab4', 1.4); braams(h, 2.2, 'D1', -5); boom(h, 0, 66, 20, 2.4); hit(o, h+.7, 1., 'Bb0'); DRY.append((A('dark3')+.1, A('slow')-.05, .3))
    # we were not looking for the way: the hymn from nothing to everything
    w = A('slow'); T = (A('title')-w)/4
    for i, x in enumerate(('D3 A3 D4 F4', 'Bb2 F3 D4 F4', 'G2 D3 Bb3 G4', 'A2 E3 A3 C#4')): t = w+i*T; hold(o, t, T, x, 90+11*i, ('low', 'pad', 'ch')); o('br')(t, n_(x)[:3], T, 84+13*i); o('org')(t, n_(x), T, 78+14*i); [o('vio')(t+j*T/8, sorted(P(y)+12 for y in n_(x)[1:])[j % 3]+(12 if i > 1 else 0), T/8*.9, 84+12*i) for j in range(8)]
    tune(o, 'hn', w, T/4, THEME, 120); tune(o, 'tp', w+2*T, T/4, THEME[4:] if len(THEME) > 8 else THEME, 124); war(w+.1, A('lights'), .42, .84); war(A('lights'), A('s1'), .22, .97, ('G1', 'A1')); [(hit(o, A(f's{i}'), .75+.05*i, 'A0'), o('ch')(A(f's{i}'), [P('A3')+i, P('E4')+i, P('A4')+i], .3, 120)) for i in range(1, 9)]; riser(A('lights'), A('title')-.05, -6); roll(o, A('lights')+.8, A('title')-.05, 50, 127)
    # the name
    t = A('title'); hold(o, t, 1.9, 'D3 A3 D4 F4', 108, ('low', 'pad', 'ch')); blow(t, 1.1, 'D1'); roll(o, t+.6, t+1.86, 50, 127); riser(t+.5, t+1.88, -7); b = t+1.9; blow(b, 1.5, 'D1', 'D3 A3 D4 F4', 2.); braams(b, 3.4, 'D1', -6); m = (Z('title')-.1-b)/4
    for i, x in enumerate(('D3 A3 D4 F4', 'Bb2 F3 D4 Bb4', 'G2 D3 Bb3 G4', 'D3 A3 D4 F#4')): q = b+i*m; hold(o, q, m, x, 122, ('low', 'pad', 'ch')); o('br')(q, n_(x), m, 124); o('org')(q, n_(x), m, 112); [o('vio')(q+j*m/8, sorted(P(y)+12 for y in n_(x)[1:])[j % 3]+(12 if j > 3 else 0), m/8*.95, 110) for j in range(8)]
    tune(o, 'hn', b, m/4, THEME, 127); tune(o, 'tp', b, m/4, THEME, 126); war(b, Z('title')-.15, .24, 1., ('D2', 'Bb1', 'G1', 'D2')); o('cy')(b, 49, 4, 124); DRY.append((A('dark4')-.05, A('dark4')+.4, .2))
    # everyone is asleep. nearly everyone
    p = A('last'); o('trem')(p, ['A5', 'Bb5'], 1.2, 70); heart(o, p+.05, A('jump')-.4, .55, .5, 118); DRY.append((A('jump')-.3, A('jump')-.02, .008)); j = A('jump'); blow(j, 1.5, 'Eb1', 'Eb3 E3 Bb3 B3 F4', .5); braams(j, .55, 'Eb1', -5); DRY.append((A('dark5')+.02, A('dark5')+.45, .04)); e = A('end'); blow(e, 1.35, 'D1', 'D3 A3 D4 F4', 2.6); braams(e, 2.8, 'D1', -8); o('bell')(e+1., 'D5', 3, 92); war(e+.1, e+2.6, .32, .88)
