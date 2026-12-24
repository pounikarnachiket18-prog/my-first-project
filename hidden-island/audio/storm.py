"""Cue sheet, storm: tornado 0-5.5 | over the shoulder 5.5-9.5 | captain 9.5-14.5 | panic on deck 14.5-19."""
from mixlib import *
A, B, C_ = 5.5, 9.5, 14.5
R1 = [22, 15, 3, -12, -19, -15, -2, 9]; R2 = [-14, -10, 3, 17, 23, 16, 1, -7]; t_ = np.arange(8)*.75; g = lambda r: .62+.38*np.abs(np.gradient(r))/14
wash = (np.concatenate([np.minimum(t_, A-.01), B+np.minimum(t_, 5)]), np.concatenate([g(R1), g(R2)]))
# wide from the water
cue('sea', 0, 38.5, 5.7, -21, .25, .25); cue('hull', 0, 134, 5.7, -20, .2, .25, .25, env=wash); cue('tornado', 0, 112, 5.7, -21, .3, .2, -.35, env=([0, 5.5, 6], [.6, 1.15, 1.])); cue('rain', 0, 145, 5.7, -30, .2, .2, hi=9000); cue('wind', 0, 29, 5.7, -28, .3, .2); cue('panic', .2, 1.0, 5.4, -35, .4, .3, .3, 250, 3200); cue('thunder', 2.15, 1.05, 8, -5, .02, 2.5, -.1, peak=True); cue('creak', 2.7, 66, 1.9, -22, .1, .5, .25, 90, peak=True)
# over the captain's shoulder: on deck, the funnel dead ahead
cue('tornado', A-.05, 118, 4.2, -18.5, .1, .2, env=([A, B], [.8, 1.2])); cue('wind', A-.05, 77, 4.2, -21, .08, .2); cue('rain', A-.05, 150, 4.2, -25, .05, .2, lo=250); cue('hull', A-.05, 186, 4.2, -25, .1, .2); cue('sea', A-.05, 20, 4.2, -26, .1, .2); cue('panic', A, 5.2, 4.1, -29, .1, .2, 0, 200, 4200); cue('thunder', A+1.35, 1.05, 6, -9, .02, 2.2, -.3, peak=True); cue('wheel', A+.4, .3, 1.5, -20, .05, .3, -.1, 150, peak=True); cue('creak', A+2.2, 50, 1.6, -21, .1, .4, .2, 90, peak=True)
# close on the captain
cue('hull', B-.05, 175.2, 5.2, -23, .1, .2, env=wash); cue('sea', B-.05, 5, 5.2, -25, .1, .2); cue('tornado', B-.05, 121, 5.2, -23, .1, .2); cue('rain', B-.05, 22, 5.2, -25, .05, .2, lo=250); cue('wind', B-.05, 36, 5.2, -24, .1, .2); cue('panic', B, 1.2, 5.1, -23, .05, .2, lo=180); cue('crash', B+.95, 71.3, 3.6, -6, .25, 1.4, .3, peak=True); cue('slosh', B+2.0, 0, 3., -18, .3, .8, .1, peak=True)
cue('wheel', B+.5, .3, 1.5, -21, .05, .3, 0, 150, peak=True); cue('wheel', B+3.0, 2.3, 1.6, -21, .05, .3, 0, 150, peak=True); cue('creak', B+2.6, 81.4, 1.9, -20, .1, .5, -.2, 90, peak=True); cue('thunder', B+3.6, 1.2, 5, -13, .02, 2.2, .2, peak=True)
# down in the crowd: screams on top of everything, a second sea comes aboard
cue('panic2', C_-.04, .4, 4.6, -17, .04, .5, lo=160); cue('panic', C_-.04, 3.0, 4.6, -21, .04, .5, -.3, 180); cue('crash', C_+.15, 81.3, 3.4, -6, .2, 1.2, .3, peak=True); cue('slosh', C_+1.2, 26.8, 2.2, -14, .2, .8, 0, peak=True); cue('hull', C_-.05, 134, 4.6, -25, .1, .5); cue('sea', C_-.05, 28, 4.6, -26, .1, .5); cue('rain', C_-.05, 25, 4.6, -26, .05, .5, lo=250); cue('wind', C_-.05, 30, 4.6, -26, .1, .5); cue('tornado', C_-.05, 76, 4.6, -24, .1, .5); cue('creak', C_+.4, 66, 1.9, -20, .1, .5, .2, 90, peak=True); cue('creak', C_+2.6, 54.4, 1.8, -21, .1, .5, -.2, 90, peak=True)
finish(loud=('thunder', 'crash'), beds=('sea', 'hull', 'tornado', 'rain', 'wind'))
