"""Cue sheet, after the storm: ship in the fog 0 | captain feels the sun 4.00 | Ben sees it 8.33 | the island 11.83 | crew in wonder 18.33 | songbirds 23.33 | the waterfall 28.83 - 33.83.
The scene opens almost silent and fills with life. Chirps sit exactly on the beak movements: NOTES in blender/shots/dawn.py."""
from mixlib import *
H, L, I, W, B, F = 4.0, 8.333, 11.833, 18.333, 23.333, 28.833
NOTES = dict(a=[(.55, .13), (.74, .13), (.93, .26), (2.55, .13), (2.72, .13), (2.89, .13), (3.08, .32)], b=[(1.45, .12), (1.62, .12), (1.80, .30), (3.62, .14), (3.82, .38)])
# fog: water against the hull, one far bell, timber
cue('lap', 0, 40, 12.2, -27, .8, 1.0, env=([0, H, L, I], [1, .8, .7, .5])); cue('wind', 0, 20, 12, -38, .8, .8, hi=1400); cue('bell', .9, 0, 6.5, -24, .01, 2.5, -.25, peak=True, hi=5000); cue('creak', 1.8, 1.7, 1.2, -30, .1, .4, .2, 90, 4000, peak=True); cue('creak', H+.5, 8.3, 1.5, -28, .1, .5, -.2, 90, 5000, peak=True)
# sun on the captain's face: the first bird, somewhere out there
cue('gulls', H+2.4, 14, 3.4, -34, .7, .6, .3); cue('jungle', H+2.6, 60, 6.2, -40, 1.5, .8, .2, 300, env=([H+2.6, I+.5], [.5, 1.3])); cue('gasp', L+1.35, 2.12, .9, -21, .02, .3, 0, 150, peak=True); cue('creak', L+.3, 3.6, .9, -31, .05, .3, .3, 90, 5000, peak=True)
# the reveal: the water is heard before it is clear, then the whole island opens
cue('falls', I-.3, 20, 7.1, -25, 1.8, .3, .2, hi=3800, env=([I, I+3.5, W], [.45, 1.0, 1.1])); cue('jungle', I-.1, 80, 6.9, -29, 1.6, .3, .1, 250, env=([I, I+3.5], [.5, 1.1])); cue('lap', I-.1, 76, 6.9, -27, .5, .3, -.2); cue('gulls', I+.4, 0, 5.8, -30, .8, .6, -.3); cue('flock', I+3.1, 2.4, 3.4, -28, .6, .4, .3, 400)
# the crew at the rail
cue('falls', W-.1, 40, 5.3, -25, .2, .3, -.2, hi=5200); cue('jungle', W-.1, 100, 5.3, -28, .2, .3, 0, 250); cue('lap', W-.1, 90, 5.3, -29, .2, .3); cue('gasp', W+.35, 3.84, 1.0, -26, .03, .4, .25, 150, peak=True); cue('gasp', W+1.5, 5.52, .7, -29, .03, .3, -.3, 150, peak=True); cue('flock', W+.8, 5.2, 3.6, -26, .5, .7, -.1, 400); cue('wings', W+1.3, .55, .8, -27, .05, .2, -.2, 120, peak=True)
# the songbirds: red has one voice, green another, everything else steps back
cue('falls', B-.1, 60, 5.7, -34, .3, .3, 0, hi=2600); cue('jungle', B-.1, 130, 5.7, -33, .3, .3, 0, 250)
A_ = [(0., .16), (.82, .14), (1.60, .24), (0., .16), (.82, .14), (2.74, .14), (3.44, .16)]; Bb = [(8.16, .24), (8.58, .20), (.98, .30), (8.58, .20), (3.90, .38)]
for (t, d), (r, n) in zip(NOTES['a'], A_): cue('chirp', B+t, r, max(n, .12)+.03, -14.5, .006, .05, -.28, 500, peak=True)
for (t, d), (r, n) in zip(NOTES['b'], Bb): cue('macaw', B+t, r+.0, n+.03, -19.5, .015, .07, .30, 900, 7000, peak=True)
# under the fall: weight, then flowers and birds in front of it
cue('falls', F-.12, 74, 5.2, -17, .15, .6, env=([F, F+5], [.80, 1.12])); cue('jungle', F-.1, 150, 5.2, -29, .2, .7, .2, 700); cue('flock', F+.5, 13.2, 3.9, -24, .4, .7, -.2, 500); cue('wings', F+1.0, .55, .8, -24, .05, .2, -.1, 120, peak=True); cue('wings', F+2.0, 5.4, 1.0, -25, .05, .3, .15, 120, peak=True)
finish(loud=('chirp', 'macaw'), beds=(), target=-16)
