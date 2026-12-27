"""The trailer on paper: every cut, card and spoken line. Picture (make.py), music (../audio/blocks.py trailer) and mix (mix.py) all read their times here.
(id, kind, what, start in the shot, seconds, options)   options: fi/fo fade from/to black, flash white cut-in, shake, zoom a>b, over = big words over the picture"""
FPS = 30
CUT = [
('logo', 'logo', '', 0, 3.2, {}),
('calm', 'clip', 'calm', .6, 3.2, dict(fi=1.)), ('sunset', 'clip', 'sunset', 1., 3.0, dict(fi=.35, fo=.3, over='BEFORE THE STORM')), ('evening', 'clip', 'evening', .8, 2.4, dict(fi=.35)), ('golden', 'clip', 'golden', .4, 2.8, dict(fo=.5)),
('c_ship', 'card', 'ONE SHIP', 0, 2.2, {}),
('roughen', 'clip', 'roughen', 1.0, 3.0, {}), ('birth', 'clip', 'birth', 3.0, 2.6, dict(flash=1)), ('advance', 'clip', 'advance', .8, 2.6, dict(shake=3)),
('c_storm', 'card', 'ONE STORM', 0, 2.2, {}),
('ots', 'clip', 'ots', .6, 1.5, dict(shake=3)), ('fight', 'clip', 'fight', 1.0, 2.5, dict(shake=4)), ('cargo', 'clip', 'cargo', 1.2, 1., dict(shake=4)), ('cannon', 'clip', 'cannonrun', 1.3, 1., dict(shake=5)), ('pound', 'clip', 'pound', 2.7, 1.25, dict(shake=6)), ('drag', 'clip', 'drag', 2.0, 1., {}), ('climbs', 'clip', 'climbs', 1.8, 1.5, dict(shake=4)),
('faces', 'clip', 'faces', .6, 1.75, {}), ('rise', 'clip', 'tower', .6, 2.0, {}), ('lip', 'clip', 'lip', .8, 3.0, dict(zoom=(1, 1.06))), ('hit', 'clip', 'hit', .9, 1.2, dict(flash=1, shake=9)), ('snap', 'clip', 'snap', .9, 1.3, dict(shake=7)),
('dark', 'black', '', 0, 1.6, {}),
('drone', 'clip', 'drone', 1.5, 3.6, dict(fi=.9, fo=.4)), ('mark', 'clip', 'mark', .05, 2.0, dict(fi=.2)),
('c_isle', 'card', 'ONE ISLAND', 0, 2.2, {}),
('island', 'clip', 'island', 3.2, 2.7, dict(fi=.2)), ('bigisle', 'clip', 'bigisle', 1.6, 3.0, dict(fo=.3)), ('tracks', 'clip', 'tracks', .6, 1.6, dict(fi=.2)), ('prints', 'clip', 'prints', .9, 2.0, dict(fo=.3)),
('c_before', 'card', 'SOMEONE CAME|BEFORE THEM', 0, 2.5, {}),
('camp', 'clip', 'camp', 1., 2.4, dict(fi=.4)), ('eyes', 'clip', 'eyes', 2.7, 3.0, dict(over='IT IS WATCHING')), ('fallen', 'clip', 'fallen', .4, 2.7, dict(fi=.3)), ('rears', 'clip', 'rears', 1.5, 2.1, {}),
('strike', 'clip', 'strike', .9, .9, dict(shake=6)), ('w_run', 'card', 'RUN', 0, .7, dict(fast=1)), ('chase', 'clip', 'chase', .3, 1.5, dict(shake=5)), ('flood', 'clip', 'flood', 1.6, 1., {}), ('valley', 'clip', 'valley', 3., 1., {}), ('escape', 'clip', 'escape', 2.6, 1., {}), ('pitfall', 'clip', 'pitfall', .7, 1.5, dict(shake=4)), ('climbout', 'clip', 'climbout', .5, 1., {}), ('dash', 'clip', 'dash', .5, .75, dict(shake=3)), ('horror', 'clip', 'horror', 1.6, 1.25, {}), ('gone', 'clip', 'gone', .7, 1.5, dict(fo=.3)),
('c_back', 'card', 'NO WAY BACK', 0, 2.3, {}),
('whole', 'clip', 'wholeisle', 2.4, 3.2, dict(fi=.3)), ('slow', 'clip', 'slowwalk', .5, 3.2, {}), ('farhut', 'clip', 'farhut', .3, 1.6, {}), ('door', 'clip', 'atdoor', .2, 2.2, dict(fo=.35)),
('dark2', 'black', '', 0, .7, {}), ('found', 'clip', 'found', .8, 2.6, dict(fi=.7)), ('skull', 'clip', 'face', .5, .5, dict(flash=1, shake=7)), ('dark3', 'black', '', 0, 1.9, {}),
('title', 'title', '', 0, 6.6, {}),
('dark4', 'black', '', 0, .5, {}), ('passes', 'clip', 'passes', 1.0, 2.8, dict(fi=.5)), ('jump', 'clip', 'rears', 3.1, .55, dict(shake=10, zoom=(1.3, 1.9))), ('dark5', 'black', '', 0, .6, {}),
('end', 'end', '', 0, 4.4, {})]
AT = {}; LEN = {}; t = 0
for i, *_, d, o in CUT: d = round(d*FPS)/FPS; AT[i] = t; LEN[i] = d; t += d
END = t
def at(i, d=0.): return AT[i]+d
# who, from, to (seconds in the recording), laid at, louder/softer
SAY = [('narrator', 0, 1.96, at('calm', .9), 0), ('narrator', 2.5, 4.57, at('sunset', .5), 0), ('narrator', 16.8, 18.08, at('evening', .9), 0), ('narrator', 18.54, 21.3, at('golden', .05), 0),
('sailor', .08, 2.78, at('roughen', .2), 0), ('narrator', 31.93, 33.75, at('birth', .3), 0), ('narrator', 34.32, 36.16, at('advance', .2), 0),
('officer', .07, .64, at('ots', .1), 0), ('captain', 1.82, 4.16, at('fight', .05), 1), ('officer', 2.8, 4.02, at('pound', .1), 1), ('sailor', 5.64, 7.09, at('faces', .15), -1), ('captain', 4.54, 5.1, at('lip', 2.2), 1),
('narrator', 42.92, 44.81, at('dark', .5), 0), ('narrator', 45.27, 47.24, at('drone', 1.1), 0), ('officer', 12.84, 13.63, at('mark', .9), 0),
('narrator', 62.33, 64.07, at('island', .3), 0), ('narrator', 64.38, 66.9, at('bigisle', .1), 0), ('sailor', 10.16, 11.43, at('prints', .5), -1),
('narrator', 87.72, 89.35, at('camp', .5), 0), ('narrator', 89.86, 91.86, at('eyes', .6), 0), ('sailor', 13.81, 16.2, at('fallen', .15), 0), ('officer', 20.26, 21.7, at('rears', .05), -1),
('captain', 45.5, 46.79, at('w_run', -.05), 2), ('sailor', 20.6, 22.37, at('horror', -.1), 0),
('narrator', 111.21, 112.84, at('whole', .9), 0), ('narrator', 113.22, 115.2, at('slow', .4), 0), ('captain', 54.89, 56.31, at('door', .4), 0), ('captain', 56.67, 58.14, at('dark3', .25), -1),
('captain', 47.06, 47.66, at('passes', .9), -2), ('narrator', 125.13, 126.91, at('end', 1.5), 0)]
if __name__ == '__main__':
    for i, k, w, s, d, o in CUT: print(f'{AT[i]:6.2f} {i:9s}{k:6s}{w}')
    for (v, a, b, s, _), n in zip(SAY, SAY[1:]): s+b-a > n[3] and print('OVERLAP', v, a, n)
    print('total', END)
