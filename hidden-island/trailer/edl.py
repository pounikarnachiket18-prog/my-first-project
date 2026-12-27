"""The trailer on paper: every cut, card and spoken line. Picture (make.py), music (../audio/blocks.py trailer) and mix (mix.py) all read their times here.
(id, kind, what, start in the shot, seconds, options)   options: fi/fo fade from/to black, flash white cut-in, shake, zoom a>b, over = big words over the picture"""
FPS = 30
CUT = [      # a teaser: storm, jungle and night are shuffled on purpose. it asks; it never says what became of the ship, or what waits at the end
('dark0', 'black', '', 0, .8, {}), ('hush', 'clip', 'passes', .73, .75, dict(fi=.25)), ('dark1', 'black', '', 0, .55, {}),
('logo', 'logo', '', 0, 2.7, {}),
('isle', 'clip', 'bigisle', 1.2, 2.6, dict(fi=.4)), ('rain', 'clip', 'escape', .1, 2.4, dict(fo=.25)),
('c1', 'card', 'SOME PLACES', 0, 1.7, {}),
('eye', 'clip', 'trail', 1.5, 2.1, dict(fi=.15)), ('birth', 'clip', 'birth', 4.2, 2.2, dict(flash=1, shake=3)),
('c2', 'card', 'ARE ON NO MAP', 0, 1.8, {}),
('ridge', 'clip', 'ridge', 1.2, 2.1, dict(fi=.2)), ('valley', 'clip', 'valley', 3.2, 2.8, dict(fo=.2)),
('c3', 'card', 'FOR A REASON', 0, 1.8, {}),
('uneasy', 'clip', 'uneasy', .13, 1.5, {}), ('ots', 'clip', 'ots@l', 0, 1.9, dict(flash=1, shake=4)), ('cannon', 'clip', 'cannonrun', 1.7, .6, dict(shake=6)), ('strike0', 'clip', 'strike', 1.25, .55, dict(shake=7)), ('climbs', 'clip', 'climbs', 3.4, .85, dict(shake=4)), ('flood', 'clip', 'flood', 2.4, .7, {}), ('fight', 'clip', 'fight', 2.47, 1.5, dict(shake=4)), ('torn', 'clip', 'torn', 1.6, .8, dict(flash=1, shake=6)),
('gold', 'clip', 'golden', .4, 1.7, dict(fi=.2)), ('island', 'clip', 'island', 2.6, 1.9, {}), ('mist', 'clip', 'hush', 1.4, 1.9, dict(fo=.3)),
('w1', 'card', "DON'T SLEEP", 0, .95, dict(fast=1)), ('eyes', 'clip', 'eyes', 3.0, 2.5, {}),
('w2', 'card', "DON'T STOP", 0, .95, dict(fast=1)), ('gale', 'clip', 'gale', 3.6, 1.3, dict(shake=4)),
('w3', 'card', "DON'T LOOK BACK", 0, 1.1, dict(fast=1)), ('rears', 'clip', 'rears', 1.6, 1.4, {}),
('dark2', 'black', '', 0, .4, {}), ('w_run', 'card', 'RUN', 0, .6, dict(fast=1)), ('chase', 'clip', 'chase@l', 0, 1.4, dict(shake=5)),
('cargo', 'clip', 'cargo', 1.2, .6, dict(shake=6)), ('pit', 'clip', 'pitfall', .8, .75, dict(shake=4)), ('escape', 'clip', 'escape', 3.2, .6, {}), ('pound', 'clip', 'pound@l', 0, 1.3, dict(flash=1, shake=7)), ('climbout', 'clip', 'climbout', .5, .6, {}), ('walk', 'clip', 'nightwalk', 3.9, .7, {}), ('drag', 'clip', 'drag', 2.0, .6, dict(shake=4)), ('snap', 'clip', 'snap', .9, .7, dict(shake=8)), ('strike', 'clip', 'strike', 1.9, .6, dict(shake=7)), ('tower', 'clip', 'tower', 2.4, 1.2, dict(zoom=(1, 1.08))),
('lip', 'clip', 'lip', .7, 2.3, dict(zoom=(1, 1.10))), ('hit', 'clip', 'hit', 1.6, 1.4, dict(flash=1, shake=10)),
('dark3', 'black', '', 0, 1.1, {}),
('slow', 'clip', 'slowwalk', .4, 3.0, dict(fi=.7)), ('lights', 'clip', 'lights', 3.6, 1.8, dict(fo=.2)),
('s1', 'clip', 'rears', 2.9, .3, dict(shake=4)), ('s2', 'clip', 'climbs', 3.3, .3, dict(shake=5)), ('s3', 'clip', 'trail', 4.4, .3, {}), ('s4', 'clip', 'faces', 2.1, .3, dict(shake=4)), ('s5', 'clip', 'eyes', 5.2, .27, {}), ('s6', 'clip', 'tower', 3.6, .23, dict(shake=5)), ('s7', 'clip', 'chase', 2.6, .2, dict(shake=6)), ('s8', 'clip', 'hit', 3.2, .2, dict(shake=8)),
('title', 'title', '', 0, 6.0, {}),
('dark4', 'black', '', 0, .5, {}), ('last', 'clip', 'guard', 4.5, 1.4, dict(fi=.4)), ('jump', 'clip', 'rears', 3.05, .55, dict(shake=10, zoom=(1.3, 2.0))), ('dark5', 'black', '', 0, .5, {}),
('end', 'end', '', 0, 4.0, {})]
AT = {}; LEN = {}; t = 0
for i, *_, d, o in CUT: d = round(d*FPS)/FPS; AT[i] = t; LEN[i] = d; t += d
END = t
def at(i, d=0.): return AT[i]+d
# speaking shots, rendered with the mouth on the recording: name -> first film frame, and where film second 0 of that shot lies in the recording
BASE = {'ots@l': 34, 'chase@l': 2, 'pound@l': 100}; REC = {'passes': 47.01-.7, 'ots@l': .02-.5, 'uneasy': 33.13-.2, 'fight': 1.77-1.6, 'chase@l': 45.45-.1, 'pound@l': 2.75-3.42}
def heard(cut, who, a, b, g=0):      # a line laid exactly where the lips say it
    w, st = next((c[2], c[3]) for c in CUT if c[0] == cut); return (who, a, b, AT[cut]+a-REC[w]-BASE.get(w, 0)/30-st-.04, g)
# who, from, to (seconds in the recording), laid at, louder/softer
SAY = [heard('hush', 'captain', 47.06, 47.66, -2),
('narrator', 0, 1.96, at('isle', .35), 0), ('narrator', 2.5, 4.57, at('rain', .1), 0),
('narrator', 31.93, 33.75, at('eye', .2), 0), ('narrator', 34.32, 36.16, at('birth', .25), 0),
('narrator', 62.33, 64.07, at('ridge', .25), 0), ('narrator', 64.38, 66.9, at('valley', .1), 0),
heard('uneasy', 'captain', 33.18, 34.53), heard('ots', 'officer', .92, 2.53, 1), heard('fight', 'captain', 2.78, 4.16, 1),
('narrator', 71.71, 77.05, at('gold', .05), 0), ('narrator', 89.86, 91.86, at('eyes', .3), 0),
heard('chase', 'captain', 45.5, 46.79, 2), heard('pound', 'officer', 2.8, 4.02, 2),
('narrator', 101.29, 102.46, at('lip', .7), 0),
('narrator', 111.21, 112.84, at('slow', .8), 0), ('narrator', 113.22, 115.2, at('lights', -.35), 0),
('narrator', 125.13, 126.91, at('end', 1.4), 0)]
if __name__ == '__main__':
    for i, k, w, s, d, o in CUT: print(f'{AT[i]:6.2f} {i:9s}{k:6s}{w}')
    for (v, a, b, s, _), n in zip(SAY, SAY[1:]): s+b-a > n[3] and print('OVERLAP', v, a, n)
    print('total', END)
