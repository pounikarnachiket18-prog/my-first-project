"""Cue sheet, the hut: the door 0 | the captain 5.6 | the note 9.3 | the diary 12.1, cover lifts 13.75, falls 15.45, candle out 17.45 | card 17.8 - 21.13.
Almost nothing at first: a door, wind in the boards. The low note only ever rises, and stops dead with the candle."""
from mixlib import *
F, D, C = 5.6, 12.1, 17.8
cue('wind', 0, 20, 17.75, -33, 1.0, .12, -.1); cue('drone', .8, 2, 16.8, -30, 1.5, .06, env=([0, F, D, 17.4], [.35, .9, 1.2, 2.1]))
cue('door', .05, 3.68, 3.2, -13, .02, .6, .15, 70, peak=True); cue('breath', 2.9, 0, 1.05, -22, .05, .3, 0, 150, peak=True); cue('breath', 4.45, 1.2, .9, -25, .08, .3, 0, 150, peak=True)
cue('sting', F-.05, 2.98, 5.0, -13, .005, 1.5, 0, 40, peak=True)
cue('paper', F+3.5, 4.6, 1.2, -26, .1, .4, .1, 200, peak=True); cue('heart', F+3.2, .5, 8.55, -25, .8, .05, 0, None, 900, env=([F+3, D, 17.3], [.5, .9, 1.6]))
cue('paper', D+.25, 5.6, .9, -33, .1, .3, .4, 200, peak=True); cue('door', D+1.62, .2, 1.5, -29, .2, .5, 0, 250, 3500, peak=True); cue('book', D+2.45, 0, 1.08, -15, .1, .1, 0, 50, peak=True); cue('breath', D+4.05, 1.15, .95, -23, .05, .25, .2, 150, peak=True)
cue('wind', D+5.25, 60, .5, -21, .12, .22, 0, 900, 6000)
for t, db in ((.35, -17), (.8, -19), (1.0, -19), (1.2, -19), (1.55, -15)): cue('book', C+t-.02, .84, .26, db, .005, .12, 0, 45, 1800, peak=True)
cue('sting', C+1.93, 2.98, 1.4, -11, .005, .4, 0, 35, peak=True)
finish(loud=('sting', 'door'), beds=('wind',), target=-17)
