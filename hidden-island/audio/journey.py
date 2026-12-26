"""Cue sheet, the journey: forest 0 | valley 6 | ridge 13 | camp 18 | the sound 25 | night walk 31 | gale 36, tree down 39.5 | flood 42, Ben slips 44.0, caught 45.2 | escape 48 | the same sign 53 | the hut 59 - 65.
The forest is loud with life by day; at 26.0 one voice silences it, and it never sounds friendly again. usage: as landing.py; footfalls are read from st_<shot>.json beside the recordings."""
from mixlib import *
import json
from scipy.signal import find_peaks
A = dict(trail=0, valley=6, ridge=13, camp=18, eyes=25, nightwalk=31, gale=36, flood=42, escape=48, again=53, hut=59); V, R, C, E_, W, G, F, X, S, H = [A[k] for k in list(A)[1:]]
def hits(k, gap):      # where each step stands in a recording
    a = (load(k)**2).mean(1); e = np.sqrt(a[:len(a)//480*480].reshape(-1, 480).mean(1)); p, _ = find_peaks(e, distance=int(gap*100), prominence=e.max()*.12); return p/100
def feet(shot, rec, db, gap=.28, n=5, ln=.42, end=99, hi=None):
    P = hits(rec, gap); q = 0
    for i, r in enumerate(json.load(open(f'{src}/../st_{shot}.json'))[:n]):
        for t in r:
            if t < end-.05: cue(rec, max(0, A[shot]+t-.05), max(0, P[(q*3+i) % len(P)]-.06), min(ln, end-t+.05), db-(0 if i == 0 else 5+1.5*i), .01, .18, (0, .3, -.3, .5, -.5)[i], 70, hi, peak=True); q += 1
# ---- the forest by day, and one eye
cue('day', 0, 12, 6.1, -25, .1, .3); cue('gust', 0, 30, 6, -40, .5, .4, hi=2500); feet('trail', 'leaves', -21, end=6); cue('growl', 1.75, 2.45, 1.5, -25, .15, .5, -.45, 60, 1800, peak=True); cue('growl', 2.6, 4.1, .8, -34, .1, .4, .5, 60, 1400, peak=True)
# ---- the valley: every footfall arrives late and from far below
cue('gust', V-.1, 60, 7.2, -33, .5, .4, hi=1800); cue('day', V-.1, 60, 7.2, -32, .5, .4, .2, 300)
TR = hits('troll', 5.)
for i, (t, db, pan) in enumerate(((.28, -15, .1), (1.88, -14, 0), (3.48, -13, .05), (5.08, -12, 0), (1.23, -26, -.6), (2.98, -25, -.6), (4.73, -25, -.5), (2.72, -28, .6), (4.52, -28, .6))): cue('troll', V+t, TR[i % len(TR)]-.12, min(2.6, 7-t), db, .03, .9, pan, 28, 420 if db > -20 else 220, peak=True)
cue('howl', V+3.6, .3, 3.3, -26, .6, 1., .2, 50, 420, peak=True)      # a call, half asleep, too low to be afraid of
# ---- the ridge
cue('gust', R-.1, 80, 5.2, -29, .4, .4, hi=3000); cue('day', R-.1, 90, 5.2, -36, .4, .4, 0, 400); feet('ridge', 'leaves', -27, end=5, hi=5000)
# ---- supper
cue('night', C-.2, 20, 8.2, -32, .5, .06, 0, 250); cue('fire', C-.1, 30, 8.15, -23, .3, .3); cue('stew', C-.05, 8, 7.9, -28, .3, .3, 0, 120)
# ---- the sound: the insects stop dead, the fire is pulled down
cue('howl', E_+.95, .32, 5.0, -9, .05, 1.2, 0, 35, peak=True); cue('thunder', E_+1.0, .08, 2.6, -21, .02, 1.6, 0, 30, 160, peak=True); cue('gust', E_+1.35, 45, 1.5, -21, .15, .9, 0, 120, peak=True); cue('fire', E_+1.1, 60, 4.9, -37, .4, .3, hi=2500)
import random; r = random.Random(12); r_ = [(r.uniform(.95, 1.45), r.uniform(0, .12))[1] for _ in range(16)]
for i in range(16): cue('growl', E_+2.6+.13*i+r_[i], (1.35, 2.6, 5.0, 7.85)[i % 4], .28, -31+.35*i, .01, .12, (-.7, .4, -.2, .6)[i % 4], 300, 5000, peak=True)      # lids, wet, one after another
cue('growl', E_+3.4, 4.6, 2.55, -17, .5, .2, 0, 40, 900, peak=True)
# ---- one lantern
cue('night', W-.1, 70, 5.1, -38, .4, .1, 0, 1200); feet('nightwalk', 'leaves', -21, end=5)
for t in json.load(open(f'{src}/../st_nightwalk.json'))[0]:
    if t < 4.6: cue('lantern', W+t+.05, (.08, 1.05, 1.95, 3.45, 5.3)[int(t*1.3) % 5], .42, -30, .02, .2, .15, 400, peak=True)
for i in range(8): cue('growl', W+1.+.35*i, (1.35, 2.6, 5.0, 7.85)[i % 4], .3, -33+.6*i, .01, .12, (-.7, .6, -.5, .7)[i % 4], 200, 4000, peak=True)
cue('growl', W+3.0, .3, 2.0, -24, .5, .1, -.6, 45, 900, peak=True)
# ---- rain and wind; the tree
cue('rain', G-.08, 20, 6.2, -20, .06, .3); cue('gust', G-.08, 5, 6.2, -20, .1, .3, 0, 60, env=([G, G+2.6, G+3.6, G+6], [.8, 1.3, .9, 1.])); feet('gale', 'mud', -25, end=3)
cue('thunder', G+.62, .05, 3., -12, .005, 1.2, -.3, peak=True); cue('thunder', G+2.8, .05, 3.2, -11, .005, 1.4, .2, peak=True)
cue('tree', G+2.45, 1.30, 1.15, -13, .1, .15, .3, 60, peak=True); cue('tree', G+3.40, 4.98, 2.6, -6, .02, 1.4, 0, 35, peak=True); cue('troll', G+3.48, TR[0]-.03, 1.9, -9, .005, 1., 0, 28, 300, peak=True); cue('scream', G+2.95, .05, .8, -19, .03, .25, .1, 150, peak=True); cue('scream', G+3.75, 3.0, 1.0, -23, .05, .3, -.3, 150, 5000, peak=True)
# ---- the river
cue('river', F-.1, 30, 6.2, -17, .1, .25, env=([F, F+2, F+2.5, F+6], [.8, 1., 1.4, 1.2])); cue('rain', F-.1, 60, 6.2, -25, .1, .25); cue('gust', F-.1, 14, 6.2, -26, .1, .25, .2); cue('thunder', F+.38, .05, 2.8, -15, .005, 1.2, .4, peak=True); cue('thunder', F+3.5, .05, 2.4, -14, .005, 1., -.4, peak=True)
cue('scream', F+1.98, .06, 1.25, -11, .02, .2, -.1, 120, peak=True); cue('thrash', F+2.05, .1, 2.6, -13, .03, .5, .1, 60, peak=True); cue('scream', F+2.45, 1.72, .75, -18, .03, .2, .5, 150, 5500, peak=True); cue('scream', F+3.0, 2.95, 1.05, -17, .04, .3, .2, 90, 3800, peak=True); cue('thrash', F+4.6, 4.2, 1.4, -21, .3, .4, 0, 60, peak=True)
# ---- they run
cue('rain', X-.08, 85, 5.15, -22, .08, .1); cue('gust', X-.08, 90, 5.15, -23, .1, .1, 0, 60); feet('escape', 'mud', -15, .2, 5, .3, 5); cue('thunder', X+.97, .05, 2.2, -13, .005, 1., .3, peak=True); cue('thunder', X+3.17, .05, 1.85, -11, .005, .2, -.2, peak=True)
cue('howl', X+2.3, .5, 2.7, -15, .5, .1, 0, 40, 1500, peak=True); cue('scream', X+3.3, .06, .9, -20, .03, .2, -.4, 150, 5000, peak=True); cue('growl', X+1.2, 4.5, 2.2, -19, .5, .5, .5, 50, 1500, peak=True)
# ---- and then only a small sea. breath. dust falling out of a cut
cue('shore', S-.02, 44, 6.2, -29, .02, .4); cue('gust', S, 100, 6, -41, .5, .4, hi=1200); feet('again', 'steps', -23, .4, 5, .4, 3)
for t, a, d, db in ((.35, 0, 1.0, -24), (1.55, 1.2, .9, -25), (2.75, 0, 1.0, -27), (4.6, 1.15, .95, -22)): cue('breath', S+t, a, d, db, .05, .3, .1*(-1)**int(t), 150, peak=True)
for i in range(7): cue('wood', S+3.3+.33*i, 2.5+.3*(i % 3), .10, -38, .005, .05, .1, 2200, peak=True)
# ---- the last morning
cue('gust', H-.2, 20, 6.2, -34, .6, .4, hi=1300); feet('hut', 'leaves', -25, end=5); cue('door', H+3.3, 3.75, 2.5, -24, .15, .6, .1, 90, 3500, peak=True); cue('drone', H, 4, 6, -35, 1.5, .4)
finish(loud=('thunder', 'howl', 'tree'), beds=('rain', 'gust', 'river'), target=-17)
