"""Shot order and length in seconds (70 s). Shots overlap by X seconds in a slow dissolve; every shot is rendered X/2 longer at each end."""
FPS = 24; X = .75
SEQ = [('hook', 6.), ('city', 8.), ('section', 8.), ('tbm', 8.), ('rings', 8.), ('track', 8.), ('inside', 7.), ('station', 8.), ('end', 9.)]
T0 = {}; _t = 0.
for k, d in SEQ: T0[k] = _t; _t += d
DUR = _t; LEN = dict(SEQ)
def nframes(k): return round((LEN[k] + X) * FPS)          # frame f shows second f / FPS - X / 2 of the shot
