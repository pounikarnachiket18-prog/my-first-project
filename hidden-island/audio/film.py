"""Effects for the widescreen film: every older cue sheet is laid where its shots now stand, and the new scenes get cues of their own. Timelines are in links.py.
usage: film.py <part1..part4>:<folder with the recording folders> <silent video> <out video>      (recordings: snd2 storm, snd3 dawn, snd4 landing, snd5 hut, snd6 journey)"""
import sys, os
part, root = sys.argv[1].split(':'); sys.argv[1] = root+'/snd2/dl'; HERE = os.path.dirname(os.path.abspath(__file__)); import mixlib as M, numpy as np
END = M.END; loud, beds = set(), set()
def sheet(name, folder, frm, end):
    M.src = f'{root}/{folder}/dl'; M.FROM = frm; M.END = end; g = {k: v for k, v in vars(M).items() if k[:2] != '__'}
    g['finish'] = lambda loud=(), beds=(), target=0: (globals()['loud'].update(loud), globals()['beds'].update(beds)); code = open(f'{HERE}/{name}.py').read().replace('from mixlib import *', ''); g['END'] = end; exec(compile(code, name, 'exec'), g); M.FROM = None; M.END = END
def c(k, *a, **q): f, n = k.split('/'); M.src = f'{root}/{f}/dl'; M.cue(n, *a, **q)
S, D, L, H, J = 'snd2/', 'snd3/', 'snd4/', 'snd5/', 'snd6/'
def part0():
    C, U, V, SU, EV, GO, Nn, GA, BR, FR, RO, E = 4.5, 8.0, 11.5, 15.5, 21.0, 25.5, 29.0, 32.2, 38.87, 44.37, 49.03, 53.7
    # a busy ship on a bright morning
    c(D+'lap', 0, 40, 4.7, -22, .6, .3); c(D+'gulls', 0, 0, 5.8, -24, .4, .8, .3); c(D+'gulls', 11.2, 14, 4., -25, .5, .6, -.3); c(D+'wind', 0, 20, 15.6, -33, .8, .5, hi=2200); c(D+'creak', 1.2, 1.7, 1.2, -27, .1, .4, .2, 90, 5000, peak=True); c('snd7/men', 0, 0, 4.6, -38, .8, .3, .2, 200, 1800)
    c(D+'lap', C-.1, 60, 11.2, -30, .3, .5); c('snd7/men', C-.1, 1, 3.7, -32, .2, .3, -.2, 180, 2600); c('snd7/men', U-.1, 13, 3.7, -27, .2, .3, .2, 180, 3500); c('snd7/men', V-.1, 20, 4.3, -33, .2, .5, .3, 180, 2600); c('snd7/sail', C, 20, 11., -34, .4, .6, .3, 70, 3500)
    c('snd7/pen', C+.3, 7., 2.4, -21, .03, .1, .1, 500, peak=True); c(H+'paper', C+2.75, 2., .6, -27, .05, .3, -.1, 300, peak=True)
    for i in range(5): c(L+'wood', U+.25+.6*i*1.21, (2.45, 4.05)[i % 2], .3, -20, .01, .2, .25, 60, 3500, peak=True)
    c('snd7/scrub', U, 2, 3.5, -26, .1, .2, -.4, 250); c(S+'wheel', U+.5, .3, 1.4, -24, .05, .3, .2, 150, peak=True); c(D+'creak', U+1.9, 8.3, 1.4, -23, .1, .4, .3, 90, peak=True); [c(L+'steps', U+.2+.5*i, (1.25, 1.85, 2.35)[i % 3]-.06, .4, -25, .01, .15, -.3+.1*i, 70, 6000, peak=True) for i in range(7)]
    c(J+'lantern', V+.15, 1.05, .4, -28, .02, .2, .1, 900, peak=True); [c(D+'creak', V+1.5+.8*i, (1.7, 3.6, 8.3)[i], .8, -24, .06, .3, .3, 120, peak=True) for i in range(3)]; c('snd7/sail', V+1.4, 46.6, 1.6, -19, .1, .5, .3, 60, peak=True)
    # nobody has anything to do for five minutes
    c(D+'lap', SU-.3, 90, 14., -25, 1., .8, 0, None, 3500); c(D+'gulls', SU+.4, 4, 5, -32, .8, 1.2, -.4, None, 3000); c(D+'wind', SU, 60, 13.6, -37, 1., .8, hi=1200); c(D+'creak', SU+3.1, 8.3, 1.5, -28, .1, .5, .2, 90, 3000, peak=True); c(D+'creak', EV+2.4, 1.7, 1.2, -26, .1, .4, -.3, 90, 4000, peak=True); c('snd7/men', EV, 27, 4.0, -38, .8, .8, -.4, 200, 1500); c(H+'breath', GO+1.2, 0, 1.0, -26, .1, .4, 0, 150, peak=True)
    # the next day. it comes a little at a time
    c(D+'lap', Nn, 40, 10., -25, .5, .6, env=([Nn, GA, BR], [1, 1, .6])); c(D+'gulls', Nn, 20, 4.6, -27, .4, 1.5, -.3); c(D+'creak', Nn+.8, 8.3, 1.5, -23, .1, .5, -.2, 90, 6000, peak=True); c('snd7/men', GA-.2, 1, 4., -37, .5, 1.5, .2, 200, 1500)
    c(D+'wind', Nn, 80, E-Nn, -27, 1., .1, 0, None, 3000, env=([Nn, GA, BR, FR, E], [.35, .5, 1.1, 1.6, 1.8])); c(S+'wind', GA+3, 20, E-GA-3, -23, 3., .1, 0, 60, env=([GA+3, BR, FR, RO, E], [.05, .3, .8, 1.15, 1.6])); c(S+'sea', GA+1, 14, E-GA-1, -22, 3., .1, 0, 35, env=([GA+1, BR, FR, RO, E], [.08, .28, .8, 1.2, 1.6]))
    c('snd7/sail', GA+2.2, 6.6, 1.8, -23, .1, .6, .2, 60, peak=True); c('snd7/sail', BR-.8, 46.6, 1.9, -18, .1, .6, .3, 60, peak=True); c(S+'thunder', GA+4.3, 1.2, 4, -28, .8, 1.6, .3, 26, 220, peak=True)
    c(S+'wheel', BR+.8, .3, 1.4, -23, .05, .3, 0, 150, peak=True); c(D+'gasp', BR+1.8, 5.52, .7, -26, .03, .3, -.3, 150, peak=True); c('snd7/drops', BR+3.5, 3, 2.3, -27, .8, .3, 0, 300); c(S+'thunder', BR+3.6, 1.2, 4, -20, .3, 1.6, -.3, 26, 500, peak=True); c('snd7/sail', BR+2.5, 22, 3., -24, .2, .5, .3, 60)
    c(S+'rain', FR-.1, 50, E-FR+.1, -25, .4, .1, 0, 120, env=([FR, RO, E], [.55, 1., 1.4])); c('snd7/sail', FR, 40, 5., -18, .1, .3, .2, 55); c(S+'creak', FR+2., 81.4, 1.6, -21, .1, .5, -.2, 80, peak=True); [c(S+'slosh', FR+a, 26.8, 2.0, -13, .05, .7, p, 60, peak=True) for a, p in ((.9, -.4), (3.3, -.3))]
    c(S+'hull', RO-.1, 140, 4.8, -23, .2, .1); c(S+'thunder', RO+3.35, 1.2, 1.3, -10, .02, .1, .3, peak=True); c(S+'slosh', RO+.6, 26.8, 2.2, -13, .1, .7, .3, 50, peak=True); c(S+'panic', RO+1.2, 3., 3.4, -31, .5, .1, -.2, 250); c(S+'creak', RO+1.9, 81.4, 1.6, -18, .1, .5, .2, 80, peak=True)
    loud.add('thunder')
def part1():
    sheet('storm', 'snd2', [(0, 19, 7.7)], 19.0); T_, G, W, R, F, H_, K, O = 26.7, 29.5, 34.5, 37.5, 41.5, 44.1, 46.7, 48.9
    # a fair morning
    c(D+'lap', 0, 40, 7.9, -23, .6, .3); c(D+'gulls', 0, 0, 5.8, -24, .4, .8, .3); c(D+'gulls', 4.2, 14, 3.2, -30, .5, .5, -.3); c(D+'wind', 0, 20, 7.9, -33, .8, .3, hi=2200); c(D+'creak', 1.2, 1.7, 1.2, -27, .1, .4, .2, 90, 5000, peak=True); c(D+'creak', 4.9, 8.3, 1.5, -22, .1, .5, -.2, 90, 6000, peak=True); c(S+'wheel', 5.7, .3, 1.4, -23, .05, .3, 0, 150, peak=True); c(S+'thunder', 6.5, 1.2, 1.3, -27, .5, .1, 0, 30, 300, peak=True)
    # one storm under all of it, nearer or further with the lens
    for a, b, sea, rain, wind, tor, hull in ((T_, G, -23, -23, -21, -22, -21), (G, W, -20, -28, -23, -17, -30), (W, R, -28, -24, -27, -30, -23), (R, F, -21, -28, -23, -30, -30), (F, H_, -29, -26, -28, -36, -25), (H_, K, -19, -28, -23, -34, -26), (K, O, -26, -25, -25, -34, -22)):
        for k, r, db in (('sea', 30, sea), ('rain', 60, rain), ('wind', 45, wind), ('tornado', 118, tor), ('hull', 140, hull)): c(S+k, a-.06, r+a*.7 % 17, b-a+.18, db, .08, .14)
    # the wheel is torn round
    for t, r in ((.05, .3), (.6, 2.3)): c(S+'wheel', T_+t, r, 1.0, -18, .04, .3, 0, 120, peak=True)
    c(S+'creak', T_+.5, 81.4, 1.0, -17, .1, .2, 0, 80, peak=True); c(S+'crash', T_+1.1, 81.3, 2.0, -9, .1, .7, .3, peak=True); c(L+'wood', T_+1.33, 2.45, .6, -9, .005, .3, 0, 50, peak=True); c(S+'wheel', T_+1.4, 2.3, 1.4, -12, .02, .2, 0, 150, peak=True); c(S+'panic2', T_+1.3, .4, 1.5, -18, .05, .2, lo=160)
    c(S+'thunder', G+.9, 1.2, 4, -12, .02, 1.5, -.3, peak=True); c(S+'panic', G, 3., 4.9, -29, .1, .3, -.2, 250); c(S+'crash', G+2.6, 81.3, 2.4, -16, .3, .9, -.2, peak=True); c(S+'hull', G+1.5, 175, 3.3, -22, .4, .3)
    c(S+'creak', W+.3, 81.4, 1.9, -20, .1, .5, -.2, 90, peak=True); [c(H+'book', W+.1+.245*i, .84, .10, -31, .003, .06, .1, 900, peak=True) for i in range(11)]
    # it comes up from under everything else
    c(S+'sea', R, 10, 4.1, -13, 2.0, .05, 0, 28, 500, env=([R, R+4], [.15, 1.6])); c(J+'river', R, 30, 4.1, -17, 1.5, .05, 0, 40, 1600, env=([R, R+4], [.1, 1.5])); c(J+'troll', R+2.4, .05, 1.8, -13, .3, .3, 0, 26, 160, peak=True)
    # faces: the noise goes away from them
    c(H+'breath', F+.15, 0, 1., -17, .05, .3, 0, 150, peak=True); c(S+'sea', F, 12, 2.7, -22, .3, .1, 0, 28, 260, env=([F, H_], [.6, 1.6])); c(J+'scream', F+1.0, .06, 1.2, -15, .03, .2, -.3, 150, peak=True); c(S+'panic2', F+1.25, .4, 1.4, -17, .1, .1, .1, 160)
    # it falls
    c(J+'river', H_, 32, 1.3, -12, .2, .02, 0, 40, 5000, env=([H_, H_+1.2], [.4, 1.6])); [c(S+'crash', H_+1.12+d, r, 3.4, db, .05, 1.4, p, peak=True) for d, r, db, p in ((0, 81.3, -3, 0), (.22, 81.6, -7, -.4), (.5, 81.3, -8, .4))]; c(S+'thunder', H_+1.22, 1.2, 4, -6, .003, 1.6, 0, 26, 400, peak=True); c(J+'tree', H_+1.3, 4.98, 1.6, -10, .01, .5, 0, 40, peak=True); c(J+'river', H_+1.25, 40, 3.6, -13, .02, 1.6)
    c(S+'slosh', K+.1, 26.8, 2.1, -10, .05, .5, 0, peak=True); c(H+'book', K+.53, .84, .2, -10, .003, .1, 0, 700, peak=True); c(L+'bamboo', K+.55, 12.2, .8, -17, .003, .4, .2, 1800, peak=True); c(J+'lantern', K+.56, .08, .5, -12, .003, .3, 0, 1200, peak=True)
    # out: heard from the bottom of a well
    c(S+'sea', O-.05, 33, 4.6, -23, .4, 1.2, 0, 28, 420); c(S+'rain', O-.05, 80, 4.6, -29, .3, 1.4, 0, 60, 900); c(S+'slosh', O+.5, 26.8, 2.2, -20, .3, .8, .2, 40, 900, peak=True); c(H+'heart', O+.2, .5, 4., -23, .4, 1., 0, None, 700); c(H+'breath', O+1.5, 1.2, .9, -21, .08, .3, 0, 100, 1800, peak=True); c(S+'creak', O+2.2, 81.4, 1.6, -26, .2, .6, -.2, 60, 900, peak=True)
def part2():
    c(D+'lap', 0, 20, 4.9, -25, 1.0, .3); c(D+'wind', 0, 60, 4.9, -35, .8, .4, hi=1400); c(H+'breath', .6, 0, 1.05, -19, .08, .3, 0, 150, peak=True); c(H+'breath', 2.0, 1.2, .9, -17, .03, .3, 0, 150, peak=True); c(D+'creak', 2.5, 8.3, 1.5, -24, .1, .5, .3, 90, 5000, peak=True); c(L+'steps', 3.1, 1.19, .45, -27, .02, .2, -.3, 70, 3000, peak=True); c(J+'lantern', .2, 1.05, .4, -33, .05, .2, -.3, 900, peak=True)
    sheet('dawn', 'snd3', [(0, 33.84, 4.6)], 33.84); sheet('landing', 'snd4', [(0, 29.21, 47.43)], 29.2); O, B, P = 38.43, 42.93, 76.63
    # the hole: the sea walking in and out of her
    c(D+'gasp', O+.25, 2.12, .9, -17, .02, .3, -.2, 150, peak=True); c(D+'gasp', O+.7, 5.52, .7, -21, .03, .3, .3, 150, peak=True); c(D+'lap', O-.1, 76, 4.7, -21, .2, .2); c(S+'slosh', O+1.4, 26.8, 2.2, -16, .3, .8, .1, 60, 3500, peak=True); c(J+'river', O+.9, 50, 3.7, -27, .8, .2, 0, 80, 2500); c(D+'creak', O+2.2, 1.7, 1.2, -20, .1, .4, -.2, 80, peak=True); c(L+'jungle', O-.1, 40, 4.7, -34, .3, .3, 0, 250); c(L+'gulls', O+2.6, 0, 2.2, -30, .5, .5, .4); c(L+'wood', O+3.2, 4.05, .8, -25, .02, .3, .3, 100, peak=True)
    # rope through the blocks, and the boat takes the water
    for i in range(7): c(S+'wheel', B+.05+i*.5, .3+.35*(i % 3), .42, -20, .03, .15, .1*(-1)**i, 200, 5000, peak=True)
    c(D+'creak', B+.3, 8.3, 1.5, -19, .1, .4, -.2, 90, peak=True); c(D+'creak', B+1.9, 3.6, 1.3, -20, .1, .4, .2, 90, peak=True); c(D+'lap', B-.1, 90, 4.7, -24, .2, .2); c(L+'jungle', B-.1, 90, 4.7, -34, .3, .3, 0, 250); c(L+'gulls', B, 20, 4.4, -31, .4, .5, -.3); c(S+'slosh', B+3.45, 26.8, 1.3, -11, .02, .4, 0, peak=True); c(L+'wood', B+3.5, 2.45, .5, -17, .005, .25, 0, 50, 2500, peak=True)
    # old prints, a new boot
    c(L+'shore', P-.1, 90, 5, -33, .3, .4, hi=2500); c(L+'palms', P-.1, 40, 5, -35, .3, .4); c(L+'drone', P+.2, 0, 4.6, -25, 1., .4, env=([P, P+3, P+4.8], [.4, 1.3, 1.5]))
    for i, t in enumerate(STEPS): c(L+'steps', P+t-.05, (1.25, 1.85, 2.35, 3.0, 3.5, 4.1, 4.65)[i % 7]-.06, .42, -13, .01, .16, 0, 60, peak=True)
    c(H+'breath', P+3.1, 1.2, .9, -16, .03, .3, 0, 150, peak=True)
def part3():
    sheet('journey', 'snd6', [(0, 59, 0), (59, 65.1, 10.5)], 65.0); G, L_ = 59., 64.
    c(L+'shore', G-.1, 44, 5.2, -24, .2, .4); c(J+'gust', G-.1, 100, 5.2, -31, .3, .4, hi=2500); c(H+'breath', G+.5, 0, 1.0, -19, .05, .3, -.2, 150, peak=True); c(D+'gasp', G+1.2, 2.12, .9, -17, .02, .3, 0, 150, peak=True); c(D+'gasp', G+1.7, 5.52, .7, -22, .03, .3, .4, 150, peak=True); c(L+'bamboo', G+2.6, 21.9, 2.2, -30, .02, .9, .5, peak=True)
    for i in range(6): c(L+'steps', G+.1+.21*i, (1.25, 1.85, 2.35)[i % 3]-.06, .4, -25, .01, .15, (-.4, .4, 0)[i % 3], 70, 6000, peak=True)
    c(J+'night', L_-.1, 70, 5.7, -33, .4, .3, 0, 900); c(J+'gust', L_-.1, 60, 5.7, -36, .3, .3, hi=1500); [c(J+'leaves', L_+t, r, .4, -26, .02, .2, p, 70, 5000, peak=True) for t, r, p in ((.1, 1., .2), (.45, 2., -.3), (.8, 3., .3), (1.15, 1.5, -.1))]; [c(J+'lantern', L_+t, r, .5, -20, .02, .25, .1, 300, peak=True) for t, r in ((.3, .08), (1.4, 1.05), (3.0, 1.95))]
    for i in range(5): c(J+'fire', L_+2.18+.36*i, 60+i, .7, -20+.5*i, .01, .5, (-.3, .3)[i % 2], 200, peak=True); c(J+'lantern', L_+2.2+.36*i, (.08, 1.05, 1.95, 3.45, 5.3)[i], .35, -24, .01, .2, (-.3, .3)[i % 2], 500, peak=True)
    for i in range(7): c(J+'growl', L_+3.3+.16*i, (1.35, 2.6, 5.0, 7.85)[i % 4], .28, -29+.4*i, .01, .12, (-.7, .6)[i % 2], 300, 5000, peak=True)
    c(J+'growl', L_+4.0, 4.6, 1.5, -21, .4, .4, 0, 40, 900, peak=True)
def part4(): sheet('hut', 'snd5', [(0, 99, 0)], 21.13)
STEPS = eval(os.environ.get('PRINTS', '[.35, .95, 1.55, 2.15, 2.75]')); globals()[part](); M.finish(loud=tuple(k for k in loud if k in M.ST), beds=tuple(k for k in beds if k in M.ST), target=dict(part0=-17, part1=-15, part2=-16.5, part3=-17, part4=-17)[part])
