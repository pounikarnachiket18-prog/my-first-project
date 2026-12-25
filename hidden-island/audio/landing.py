"""Cue sheet, the landing: rowing away from the ship 0 | gliding in 5.0 | the boat takes the sand 10.0 | first boots 13.5 | up the beach 15.7 | the prints 20.2 | the sign 24.6 - 29.2.
Noise dies away as they go in: oars, then surf, then only feet, then not even the birds."""
from mixlib import *
G, P, B, A, K, C = 5.0, 10.0, 13.5, 15.7, 20.2, 24.6; TS = 2.3
FEET = dict(boot=(B, [.35, .98, 1.62]), captain=(A, []), ben=(K, []), sign=(C, []))
import json, os
for k, f, who in (('captain', 'ashore', 0), ('ben', 'tracks', 0), ('sign', 'carved', 0), ('boot', 'boot', 0)): FEET[k] = (FEET[k][0], json.load(open(f'{src}/../st_{f}.json'))[who][1])
rest = [(A+t, i) for i, r in enumerate(json.load(open(f'{src}/../st_ashore.json'))[1:]) for t in r[1]]+[(K+t, 3) for t in json.load(open(f'{src}/../st_tracks.json'))[1][1]]
# oars: every pull in the recording is cut out and laid on a pull in the picture
PULL = [1.75, 3.55, 5.55, 7.35, 9.25, 11.15, 13.0, 14.65, 16.45, 18.35]
n = 0
for t0, t1, db in ((0, G, -20), (G, P, -21), (P, P+.8, -22)):
    m = 0
    while t0+m*TS < t1:
        t = t0+m*TS; d = min(1.9, t1-t+.15); cue('oars', max(0, t-.08), PULL[n % 10], d, db, .06, .35, .1*(-1)**n, 90); n += 1; m += 1
# open water, gulls round the ship
cue('shore', 0, 12, 5.1, -35, .5, .3, hi=1500); cue('gulls', 0, 0, 5.3, -31, .5, .6, .3); cue('jungle', 2.5, 20, 2.7, -40, 1.5, .3, -.2, 300)
cue('shore', G-.1, 33, 5.2, -30, .4, .3, .2); cue('falls', G-.1, 20, 5.2, -35, .4, .3, .5, hi=2500); cue('jungle', G-.1, 30, 5.2, -28, .5, .3, 0, 250, env=([G, P], [.7, 1.3])); cue('gulls', G+.6, 20, 4, -36, .6, .8, -.4)
# the keel finds the sand at 1.87
cue('shore', P-.1, 9.4, 3.7, -25, .2, .3); cue('drag', P+1.80, 1.62, 1.35, -15, .05, .45, 0, 60, 3200, peak=True); cue('wood', P+1.84, 2.45, .55, -16, .01, .25, 0, 50, 2600, peak=True); cue('shore', P+1.7, 14.3, 1.9, -19, .15, .7, -.2, 200, peak=True); cue('jungle', P-.1, 60, 3.7, -31, .3, .3, 0, 250); cue('falls', P-.1, 40, 3.7, -36, .3, .3, -.5, hi=2500)
# feet
ON = [1.25, 1.85, 2.35, 3.0, 3.5, 4.1, 4.65, 5.25, 5.8, 6.4, 6.95, 7.55, 8.15, 8.7, 9.3, 9.85]
q = 0
for k, db, end in (('boot', -15, A), ('captain', -20, K), ('ben', -19, C), ('sign', -20, END)):
    t0, L_ = FEET[k]
    for t in L_:
        if t0+t < end-.05: cue('steps', max(0, t0+t-.05), ON[q % 16]-.06, min(.45, end-t0-t+.05), db, .01, .15, 0, 70, peak=True); q += 1
for t, i in rest:
    if t < (K if t < K else C)-.05: cue('steps', max(0, t-.05), ON[q % 16]-.06, .40, -27, .01, .15, (-.4, .4, -.2, -.6, .5, 0)[i % 6], 70, 6000, peak=True); q += 1
cue('shore', B-.1, 24.6, 2.4, -29, .2, .3); cue('jungle', B-.1, 66, 2.4, -31, .2, .3, 0, 250); cue('shore', A-.1, 44, 4.7, -31, .3, .3, .2); cue('jungle', A-.1, 100, 4.7, -28, .3, .3, 0, 250); cue('palms', A-.1, 30, 4.7, -34, .4, .4, -.2); cue('bamboo', A+1.6, 12.2, 2.8, -33, .02, .8, .5, peak=True)
# the prints: the birds thin out, then leave together
cue('shore', K-.1, 63, 4.6, -33, .3, .3); cue('jungle', K-.1, 130, 4.0, -29, .3, 1.2, 0, 250, env=([K, K+2.2, K+3.6], [1, .7, .05])); cue('gasp', K+2.22, .02, .4, -17, .01, .15, 0, 120, peak=True); cue('drone', K+1.9, 0, 7.2, -27, 1.8, .6, env=([K+2, C, C+4.6], [.4, .9, 1.7])); cue('wings', K+3.35, 1.0, 2.1, -20, .15, .7, .3, 150, peak=True)
# the sign: wind, a hollow knock from the empty hut, a hand on the wood
cue('palms', C-.1, 60, 4.8, -33, .3, .4, hi=5000); cue('shore', C-.1, 70, 4.8, -39, .3, .4, hi=1800); cue('bamboo', C+.7, 21.9, 2.2, -25, .02, .9, -.5, peak=True); cue('wood', C+2.95, 4.05, 1.0, -23, .03, .3, .1, 120, peak=True); cue('bamboo', C+3.6, 25.4, 1.1, -27, .02, .5, -.4, peak=True)
finish(loud=('drag', 'wood'), beds=('jungle',), target=-16.5)
