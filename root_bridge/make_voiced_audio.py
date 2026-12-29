"""Builds voiced_audio.py's score from film_audio.py, re-ordered for the voiceover cut, adds the new sounds, and mixes the voice on top.
usage: make_voiced_audio.py <voice 48k mono wav> <out.wav>"""
import sys, os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film_audio.py")).read()
def r(a, b, n=1): global s; assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
r("from cut import AT as S, END, EDL", "from voiced_cut import AT as S, END, EDL")
r('calm = "b_zinda e_tree f_teach g_over h_grow i_knit j_walk k_fifty m_age n_pull"', 'calm = "p_dive b_zinda e_tree v_tip f_teach g_over t_wait s_cal i_knit j_walk k_fifty m_age n_pull"')
r('every("b_zinda g_over k_fifty n_pull", (0, 1.))', 'every("p_dive b_zinda g_over k_fifty u_old n_pull", (0, 1.))'); r('every("e_tree f_teach j_walk m_age", (0, .5))', 'every("e_tree v_tip f_teach t_wait j_walk m_age", (0, .5))'); r('every("h_grow i_knit", (0, .7))', 'every("s_cal i_knit", (0, .6))')
r("S['h_grow'] - .15", "S['t_wait'] - .15"); r("S['i_knit'] + 2.0", "S['i_knit'] + 1.4"); s = s.replace("S['h_grow']", "S['s_cal']"); r("h = A['h_grow']", "h = A['s_cal']; u = A['u_old']; p_ = A['p_dive']; w_ = A['t_wait']")
# the dive opens it; the flood drums sit under the flood
r("strings((38, 45), 0, b, .050, 700, .1, .2); [tom(q, .55 if i % 4 == 0 else .3, (62, 88)[i % 4 == 3], (-.3, .3)[i % 2]) for i, q in enumerate(np.arange(0, b - .3, .29))]; riser(1.2, b, .30)",
  "strings((38, 45, 50), 0, b, .046, 1300, .1, .3); boom(0., .9); riser(0., 1.7, .22); boom(1.72, .8); pul(1.7, b - .1, 38, .10, .24, .25); [tom(q, .16 + .16 * (q > 3.4), (62, 88)[i % 4 == 3], (-.3, .3)[i % 2]) for i, q in enumerate(np.arange(1.75, b - .3, .375))]; riser(b * .63, b, .34); [tom(q, .55 if i % 4 == 0 else .3, (62, 88)[i % 4 == 3], (-.3, .3)[i % 2]) for i, q in enumerate(np.arange(a, e - .3, .29))]")
r("A['g_over'], h))]", "A['g_over'], w_), ((40, 47, 52), w_, h))]"); r("(69, 2), (67, 1), (69, 2)], e + .2", "(69, 2)], e + .2"); r("np.arange(e + .1, h - .1, .28)", "np.arange(e + .1, w_ - .1, .28)"); s = s.replace("h + x, h + x + 1.5", "h + x * 1.27, h + (x + 1.5) * 1.27"); r("riser(h + 3.5, j, .32)", "riser(h + 5.2, j, .32)")
r("A['k_fifty'] + 1.5, l))]", "A['k_fifty'] + 1.5, u))]"); r("shaker(j, l,", "shaker(j, u,"); r("np.arange(j, l - .05, .375)", "np.arange(j, u - .05, .375)")
r("# the flood comes back", """strings((40, 46, 52), u, l, .050, 900, .15, .3); horn((40, 46), u + .1, 2.2, .10, 900); boom(u + .05, .9); strings((76, 77), u + .4, l, .007, 5000, .8, .2, trem=.6)
# new sounds: wind in the dive, days passing, paper, tearing, concrete giving way
def gust(t0, d, g, lo=250, hi=1600, pk=.6): t = tt(d); q = t / d; e = np.where(q < pk, (q / pk) ** 2, ((1 - q) / (1 - pk)) ** 1.5); [place(sfx, norm(flt(noise(len(t)), lo, hi)) * e, t0, g, p) for p in (-.6, .6)]
gust(0., 1.9, .18, pk=.5); [gust(w_ + q, .75, .040, 300, 1200, .5) for q in (.0, .7, 1.35)]
def page(t0, g, p=0.):
    t = tt(.26); f = norm(flt(noise(len(t)), 1300, 11000)); place(sfx, f * (np.exp(-((t - .05) / .022) ** 2) + .55 * np.exp(-((t - .13) / .045) ** 2)) * (1 + .5 * np.sin(2 * np.pi * 47 * t)), t0 - .05, g, p)
from voiced_pages import LEAVE
[page(h + q, .085 if hold else .055, .5 * (-1) ** i) for i, (q, hold) in enumerate(LEAVE)]
for q, g in ((28.30, .5), (29.38, .6), (30.50, .75), (31.14, 1.)): boom(q, g); pluck(74, q, .10); pluck(81, q + .02, .07)
[place(mus, (lambda t: np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + .4 * np.sin(2 * np.pi * f * 2.6 * t) * np.exp(-t * 140))(tt(.08)), q, .050, .3) for i, q in enumerate(np.arange(w_, h + 5.0, .25)) for f in ((1900, 1500)[i % 2],)]
def stone(t0, g, p=0.): t = tt(.5); place(sfx, norm(flt(noise(len(t)), 90, 1500)) * np.exp(-t * 16) + .6 * norm(flt(noise(len(t)), 1500, 7000)) * np.exp(-t * 45), t0, g, p)
[stone(u + q, g, p) for q, g, p in ((.12, .10, -.3), (.42, .13, .3), (.75, .12, -.5), (.98, .20, 0), (1.3, .13, .5), (1.62, .20, -.2), (1.95, .13, .3), (2.2, .16, 0))]; creak(u + .5, 1.7, 30, .060); [gust(u + q, .35, .09, 400, 6000, .15) for q in (1.5, 1.95, 2.4)]
# the flood comes back""")
DRAMA = "drama" in sys.argv
if DRAMA: s = s.replace("def rev(x, d, g)", "exec(compile(open(os.path.join(HERE, 'drama_score.py')).read(), 'drama_score', 'exec'))\ndef rev(x, d, g)", 1).replace("[np.save(", "0 and [np.save("); r("mix = .95 * sfx + .95 * mus + .60 * hits", "mix = .60 * sfx + .95 * mus + 1.0 * hits; print('sfx/mus/hits rms', [round(float(np.sqrt((x ** 2).mean())), 3) for x in (sfx, mus, hits)])")
HERE = os.path.dirname(os.path.abspath(__file__))
cut = s.index("mix = np.tanh(mix / np.percentile"); s = s[:cut] + '''
voice = wavfile.read(sys.argv[1])[1].astype(np.float32); voice = voice / 32768 if np.abs(voice).max() > 2 else voice; voice = np.pad(voice[:N], (0, max(0, N - len(voice)))); voice = voice / np.sqrt((voice[np.abs(voice) > .02] ** 2).mean()) * .16
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
bed = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.05) * .8; talk = np.sqrt(np.maximum(gaussian_filter1d(voice ** 2, .03 * SR), 0)) > .02; talk = maximum_filter1d(talk.astype(np.float32), int(.34 * SR)); duck = gaussian_filter1d(talk, .07 * SR); soft = bed - .55 * np.stack([flt(c, 900, 4200, 1) for c in bed]) if DRAMA else bed; hi_, lo_ = (.76, .35) if DRAMA else (.60, .24); out = bed * hi_ * (1 - duck) + soft * lo_ * duck * (np.interp(T, [q - 79 / 30 for q in (45.9, 46.3, 49.8, 50.1)], (1, .68, .68, 1)) if DRAMA else 1) + voice; out = np.where(np.abs(out) > .8, np.sign(out) * (.8 + .15 * np.tanh((np.abs(out) - .8) / .15)), out); wavfile.write(sys.argv[2], SR, (out.T * 32767).astype(np.int16)); q = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("seconds", N / SR, "voice over bed while speaking, dB:", round(float(q(voice[duck > .95]) - q((soft.mean(0) * lo_)[duck > .95])), 1), "peak", round(float(np.abs(out).max()), 3)); lv = lambda x: [round(float(q(x[int(a * SR):int((a + 2) * SR)]))) for a in range(0, int(END), 2)]; print("bed", *lv(bed.mean(0))); print("mus", *lv(mus.mean(0))); print("sfx", *lv(sfx.mean(0)))
'''
exec(compile(s, "voiced_audio", "exec"))
