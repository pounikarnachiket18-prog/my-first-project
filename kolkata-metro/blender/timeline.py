"""Shot order and length in seconds (70 s). Shots overlap by X seconds in a slow dissolve; every shot is rendered X/2 longer at each end."""
FPS = 24; X = .75
SEQ = [('split', 6.), ('island', 8.), ('drop', 8.), ('burst', 8.), ('build', 8.), ('rush', 8.), ('glass', 8.), ('lift', 8.), ('close', 8.)]
T0 = {}; _t = 0.
for k, d in SEQ: T0[k] = _t; _t += d
DUR = _t; LEN = dict(SEQ)
def nframes(k): return round((LEN.get(k, 8.) + X) * FPS)          # frame f shows second f / FPS - X / 2 of the shot
