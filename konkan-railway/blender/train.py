"""Indian broad-gauge rolling stock. Every vehicle faces +x, rail top at z = 0, centred on the origin."""
import math, numpy as np, bpy
from mesh import *
from materials import M
from machines import join
from konkan import picture, dup, TZ, HERE
LOGO = HERE + '/../assets/justknowit_badge_wide.png'
def paints():
    def p(n, c, r=.35, m=0., emit=None, es=0.): s = Sh(n); M[n] = s.out(s.bsdf(c, r, m, emit=emit, es=es))
    p('t_blue', (.012, .085, .33)); p('t_sky', (.22, .50, .72)); p('t_cream', (.80, .70, .46)); p('t_roof', (.36, .37, .38), .6); p('t_under', (.045, .043, .042), .7); p('t_glass', (.02, .03, .04), .08); p('t_red', (.55, .015, .02)); p('t_yel', (.86, .50, .03)); p('t_grey', (.42, .43, .44)); p('t_int', (.055, .045, .035), .25, emit=(1, .7, .35), es=.05); p('t_head', (1, .95, .8), .2, emit=(1, .93, .75), es=9.); p('t_frame', (.62, .64, .65), .35, .5)

def bogie(mb, x, n=2, r=.46, sp=2.6):
    for i in range(n):
        a = x + (i - (n - 1) / 2) * sp; mb.cyl((a, -.9, r), (a, .9, r), .09, M['t_under'], 8)
        for s in (-1, 1): mb.cyl((a, s * .82, r), (a, s * .95, r), r, M['t_frame'], 22); mb.box((a, s * 1.12, r + .02), (.36, .22, .34), M['t_under']); [mb.cyl((a + d, s * 1.12, r + .15), (a + d, s * 1.12, r + .52), .09, M['t_frame'], 8) for d in (-.36, .36)]
    L = (n - 1) * sp + 1.5
    for s in (-1, 1): mb.box((x, s * 1.12, r + .30), (L, .16, .26), M['t_under']); mb.box((x, s * 1.12, r - .02), (.8, .2, .45), M['t_under'])
def ends(mb, L):
    for s in (-1, 1):
        for y in (-.98, .98): mb.cyl((s * L / 2, y, 1.1), (s * (L / 2 + .42), y, 1.1), .09, M['t_under'], 10); mb.cyl((s * (L / 2 + .42), y, 1.1), (s * (L / 2 + .48), y, 1.1), .22, M['t_frame'], 16)
        mb.box((s * (L / 2 + .25), 0, 1.02), (.55, .22, .3), M['t_under'])
def shell(mb, L, P, mats):
    """extrude the half profile P (y, z) mirrored; mats per edge"""
    Q = P + [(-y, z) for y, z in P[::-1]]; n = len(Q); m = mats + [mats[-1]] + mats[::-1]
    for j in range(n - 1): (a, b), (c, d) = Q[j], Q[j + 1]; mb.add([(-L / 2, a, b), (L / 2, a, b), (L / 2, c, d), (-L / 2, c, d)], [(0, 1, 2, 3)], M[m[j]])
    for s in (-1, 1): V = [(s * L / 2, y, z) for y, z in Q]; mb.add(V, [tuple(range(n))[::s]], M[mats[1]])

def coach(body='t_blue', band='t_sky', line='t_cream', name=True):
    L = 21.3; mb = MB(); P = [(1.50, 1.12), (1.62, 1.30), (1.62, 1.98), (1.62, 2.06), (1.62, 2.98), (1.62, 3.05), (1.60, 3.32), (1.38, 3.70), (.85, 3.94), (.0001, 4.02)]
    shell(mb, L, P, [body, body, line, band, line, body, 't_roof', 't_roof', 't_roof']); mb.box((0, 0, 1.0), (L - .2, 2.6, .28), M['t_under'])
    for s in (-1, 1):
        for i in range(18):
            x = -7.65 + .9 * i; mb.box((x, s * 1.622, 2.52), (.72, .03, .88), M['t_int'] if i % 4 else M['t_glass']); mb.box((x, s * 1.63, 2.94), (.74, .05, .06), M['t_frame']); mb.box((x, s * 1.64, 2.10), (.74, .07, .05), M['t_frame'])
            for h in (2.27, 2.42, 2.57, 2.72): mb.box((x, s * 1.645, h), (.66, .02, .022), M['t_frame'])
        for d in (-1, 1):
            x = d * 9.35; mb.box((x, s * 1.622, 2.25), (.86, .03, 2.0), M['t_under']); [mb.cyl((x + e, s * 1.70, 1.35), (x + e, s * 1.70, 2.7), .022, M['t_yel'], 6) for e in (-.52, .52)]; [mb.box((x, s * 1.55, z), (.8, .3, .05), M['t_under']) for z in (.9, .6)]
            mb.box((d * 8.55, s * 1.625, 2.62), (.42, .03, .40), M['t_glass'])
    for i in range(9): mb.cyl((-8 + 2 * i, .45 * (-1)**i, 3.93), (-8 + 2 * i, .45 * (-1)**i, 4.13), .17, M['t_roof'], 10)
    for s in (-1, 1): mb.box((s * (L / 2 + .22), 0, 2.35), (.46, 1.3, 2.3), M['t_under']); mb.box((s * 2.4, .5 * s, .72), (2.6, 1.1, .5), M['t_under']); mb.cyl((s * 5., -.6, .72), (s * 6.6, -.6, .72), .28, M['t_under'], 12)
    for x in (-7.4, 7.4): bogie(mb, x)
    ends(mb, L + .3); O = [mb.obj('coach')]
    if name: O += [picture((0, s * 1.665, 3.19), (-s, 0, 0), (0, 0, 1), 3.3, 'coach', .15, True) for s in (-1, 1)]
    return join(O, 'coach')

def diesel(garland=False):
    """ALCO style hood unit, cab at the leading end behind a short nose"""
    mb = MB(); L = 17.1; B, Y, D = M['t_blue'], M['t_cream'], M['t_under']; mb.box((0, 0, 1.28), (L, 3.05, .34), Y); mb.box((0, 0, 1.02), (L - .3, 2.7, .28), D)
    def hood(x0, x1, w, z1, c=.32):
        a, b, z = x0, x1, 1.45; V = [(x, y, q) for x in (a, b) for y, q in ((-w, z), (w, z), (w, z1 - c), (w - c, z1), (-w + c, z1), (-w, z1 - c))]; mb.add(V, [(j, 6 + j, 6 + (j + 1) % 6, (j + 1) % 6) for j in range(6)] + [tuple(range(6)), tuple(range(11, 5, -1))], B)
        for s in (-1, 1): mb.box(((a + b) / 2, s * (w + .006), 2.12), (b - a - .02, .012, .34), Y); mb.box(((a + b) / 2, s * (w + .012), 2.12), (b - a - .02, .012, .12), M['t_red'])
        for x in (a - .006, b + .006): mb.box((x, 0, 2.12), (.012, 2 * w, .34), Y); mb.box((x, 0, 2.12), (.03, 2 * w, .12), M['t_red'])
    hood(-8.2, 3.6, .98, 3.65); hood(6.35, 8.15, .98, 3.35)
    # cab
    V = [(x, y, z) for x in (3.6, 6.35) for y, z in ((-1.5, 1.45), (1.5, 1.45), (1.5, 3.35), (1.05, 3.92), (-1.05, 3.92), (-1.5, 3.35))]; mb.add(V, [(j, 6 + j, 6 + (j + 1) % 6, (j + 1) % 6) for j in range(6)] + [tuple(range(6)), tuple(range(11, 5, -1))], B)
    mb.box((4.97, 0, 3.98), (2.95, 2.2, .1), M['t_roof'])
    for s in (-1, 1):
        for x in (4.35, 5.6): mb.box((x, s * 1.505, 2.98), (.95, .03, .66), M['t_glass']); mb.box((x, s * 1.51, 2.62), (1.05, .06, .05), M['t_frame']); mb.box((x, s * 1.51, 3.33), (1.05, .06, .05), M['t_frame'])
        mb.box((4.97, s * 1.506, 2.12), (2.74, .02, .34), Y); mb.box((4.97, s * 1.516, 2.12), (2.74, .02, .12), M['t_red']); mb.box((6.36, s * 1.24, 3.0), (.03, .42, .62), M['t_glass']); mb.box((3.59, s * 1.24, 3.0), (.03, .42, .62), M['t_glass']); mb.box((6.37, s * .42, 3.6), (.03, .62, .30), M['t_glass'])
        # doors and grilles of the long hood
        for i in range(11): x = -7.6 + i * 1.0; mb.box((x, s * .992, 2.85), (.82, .02, .78), M['t_blue']); [mb.box((x, s * 1.005, 2.55 + .085 * j), (.70, .025, .035), D) for j in range(8)] if i in (0, 1, 2, 6, 7) else mb.box((x + .32, s * 1.01, 2.85), (.05, .04, .2), M['t_frame'])
        # running board rails
        for x in list(np.arange(-8.3, 3.5, 1.45)) + [6.7, 8.3]: mb.cyl((x, s * 1.47, 1.45), (x, s * 1.47, 2.45), .02, M['t_yel'], 5)
        for z in (2.0, 2.45): mb.cyl((-8.3, s * 1.47, z), (3.5, s * 1.47, z), .02, M['t_yel'], 5); mb.cyl((6.5, s * 1.47, z), (8.3, s * 1.47, z), .02, M['t_yel'], 5)
        for x in (-8.4, 8.4): [mb.box((x, s * 1.32, z), (.36, .4, .05), D) for z in (.45, .75, 1.05)]
        mb.box((0, s * .95, .78), (4.2, .8, .62), D); mb.cyl((-1.6, s * 1.42, .8), (1.6, s * 1.42, .8), .16, M['t_frame'], 10)
        for y in (.3, .75): mb.box((8.17, s * y, 1.72), (.05, .2, .2), M['t_head'] if y > .5 else M['t_red'])
    for x in (-6.4, -5.0): mb.cyl((x, 0, 3.62), (x, 0, 3.80), .62, D, 20)
    mb.box((.2, 0, 3.75), (.9, .42, .32), D); [mb.cyl((5.3 + .35 * k, .5, 4.03), (5.9 + .35 * k, .5, 4.1), .07, M['t_yel'], 8, .11) for k in (0, 1)]
    for s in (-1, 1): x = 8.16 if s > 0 else -8.21; z = 3.05 if s > 0 else 3.3; mb.box((x, 0, z), (.12, .62, .36), D); [mb.cyl((x, y, z), (x + s * .09, y, z), .125, M['t_head'], 14) for y in (-.15, .15)]; V = [(s * 8.55, y, z) for y, z in ((-1.4, 1.0), (1.4, 1.0), (1.2, .28), (-1.2, .28))]; mb.add(V + [(s * 8.95, 0, .28), (s * 8.75, 0, 1.)], [(0, 3, 4, 5), (1, 5, 4, 2)], M['t_yel'])
    for x in (-5.6, 5.6): bogie(mb, x, 3, .50, 1.85)
    ends(mb, L); O = [mb.obj('diesel')] + [picture((4.97, s * 1.53, 1.78), (-s, 0, 0), (0, 0, 1), 1., LOGO, .15) for s in (-1, 1)] + [picture((-3., s * 1.03, 2.12), (-s, 0, 0), (0, 0, 1), 2., 'nose', .1, True) for s in (-1, 1)] + [picture((8.185, 0, 2.55), (0, 1, 0), (0, 0, 1), 1.35, LOGO, .15)]
    if garland:
        g = MB(); from props import garland as G
        P = lambda y0, y1, z, d, x: np.array([(x, y0 + (y1 - y0) * u, z - d * 4 * u * (1 - u)) for u in np.linspace(0, 1, 16)])
        G(g, P(-.95, .95, 3.2, .85, 8.3), M, .085, .12); G(g, P(-1.45, 1.45, 2.42, .55, 8.42), M, .085, .12); G(g, P(-1.45, 1.45, 3.85, .25, 6.5), M, .085, .12)
        for s in (-1, 1):
            for i in range(6): a, b = -8.2 + 1.95 * i, -8.2 + 1.95 * (i + 1); G(g, np.array([(a + (b - a) * u, s * 1.5, 2.45 - .5 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 12)]), M, .075, .12)
        O.append(g.obj('garl'))
    return join(O, 'diesel')

def electric():
    """box-cab electric in the red livery with yellow band, pantograph up"""
    mb = MB(); L = 20.2; W = 1.56; R_, Y, C, D = M['t_red'], M['t_yel'], M['t_cream'], M['t_under']; z0, z1 = 1.15, 3.95
    def sec(x, k): return [(x, y * k, z) for y, z in ((-W, z0), (W, z0), (W, 3.55), (W - .35, z1), (-W + .35, z1), (-W, 3.55))]
    X = L / 2; S_ = [sec(-X + .75, 1), sec(X - .75, 1)]; mb.add(S_[0] + S_[1], [(j, 6 + j, 6 + (j + 1) % 6, (j + 1) % 6) for j in range(6)], R_)
    for s in (-1, 1):       # raked nose: lower half slopes out, windscreen slopes back
        x = s * (X - .75); A = [(x, -W, z0), (x, W, z0), (x, W, 3.55), (x, W - .35, z1), (x, -W + .35, z1), (x, -W, 3.55)]; B = [(s * X, -W * .86, z0), (s * X, W * .86, z0), (s * (X + .05), W * .86, 2.45), (s * (X + .05), -W * .86, 2.45), (s * (X - .45), W * .84, 3.75), (s * (X - .45), -W * .84, 3.75)]
        mb.add(A + B, [(0, 1, 7, 6), (1, 2, 8, 7), (2, 3, 10, 8), (3, 4, 11, 10), (4, 5, 9, 11), (5, 0, 6, 9), (6, 7, 8, 9), (9, 8, 10, 11)], R_); f = lambda y, u: (s * (X + .065 - .5 * u), y, 2.45 + 1.3 * u)
        for t in (-1, 1): mb.add([f(t * .06, .14), f(t * 1.22, .14), f(t * 1.18, .82), f(t * .06, .82)], [(0, 1, 2, 3)], M['t_glass'])
        mb.box((s * (X + .055), 0, 1.98), (.03, 2.64, .40), Y); mb.box((s * (X + .06), 0, 1.72), (.03, 2.64, .06), C); mb.box((s * (X + .06), 0, 2.24), (.03, 2.64, .06), C)
        for t in (-1, 1): mb.box((s * (X + .05), t * .98, 1.45), (.06, .42, .2), M['t_head'])
        mb.box((s * (X - .52), 0, 3.9), (.3, .7, .24), D); mb.box((s * (X - .36), 0, 3.9), (.03, .55, .18), M['t_head']); mb.add([(s * (X + .1), -1.35, 1.), (s * (X + .1), 1.35, 1.), (s * (X + .1), 1.1, .25), (s * (X + .1), -1.1, .25), (s * (X + .5), 0, .25), (s * (X + .3), 0, 1.)], [(0, 3, 4, 5), (1, 5, 4, 2)], Y)
        for t in (-1, 1): mb.box((x - s * .55, t * (W + .005), 2.95), (.8, .03, .7), M['t_glass']); mb.box((x - s * 1.6, t * (W + .008), 2.4), (.75, .03, 1.95), M['t_red']); mb.cyl((x - s * 1.15, t * (W + .07), 1.4), (x - s * 1.15, t * (W + .07), 2.9), .02, M['t_frame'], 6)
    for t in (-1, 1):
        mb.box((0, t * (W + .004), 1.98), (L - 1.5, .02, .40), Y); [mb.box((0, t * (W + .006), z), (L - 1.5, .02, .06), C) for z in (1.72, 2.24)]
        for i in range(8): x = -5.6 + 1.6 * i; mb.box((x, t * (W + .008), 2.95), (1.25, .03, .72), D); [mb.box((x, t * (W + .03), 2.66 + .1 * j), (1.2, .03, .035), M['t_grey']) for j in range(7)]
    mb.box((0, 0, z1 + .04), (L - 2.4, 2.3, .1), M['t_roof']); mb.box((0, 0, .82), (4.6, 2.5, .6), D); mb.box((0, 0, 1.05), (L - .6, 2.7, .22), D)
    for x in (-3, 0, 3.): mb.box((x, 0, z1 + .25), (1.7, 1.5, .34), M['t_grey'])
    for x in (-5.2, 5.2): [mb.cyl((x + e, y, z1), (x + e, y, z1 + .42), .06, M['t_red'], 8) for e in (-.6, .6) for y in (-.5, .5)]; mb.box((x, 0, z1 + .44), (1.7, 1.2, .06), D)
    k = z1 + .47; e = 5.55 - k; x = -5.2          # rear pantograph raised to the wire
    for y in (-.4, .4): mb.cyl((x + .7, y * .8, k), (x - .6, y, k + e * .5), .03, D, 5); mb.cyl((x - .6, y, k + e * .5), (x + .5, y, k + e - .03), .022, D, 5)
    mb.box((x + .5, 0, k + e - .03), (.3, 1.8, .05), D); mb.box((5.2, 0, k + .08), (1.6, 1.6, .06), D)
    for x in (-6.4, 6.4): bogie(mb, x, 3, .54, 1.9)
    ends(mb, L); return join([mb.obj('electric')] + [picture((0, s * (W + .03), 1.44), (-s, 0, 0), (0, 0, 1), .95, LOGO, .15) for s in (-1, 1)] + [picture((X + .08, 0, 2.0), (0, 1, 0), (0, 0, 1), .8, LOGO, .15)], 'electric')

class Train:
    """head = x of the leading buffer; coaches follow behind"""
    def __init__(s, n=12, kind='diesel', garland=False):
        paints() if 't_blue' not in M or M.get('_scene') is not bpy.context.scene else None; M['_scene'] = bpy.context.scene
        s.L = diesel(garland) if kind == 'diesel' else electric(); a = 8.95 if kind == 'diesel' else 10.55; c = coach() if kind == 'diesel' else coach('t_red', 't_grey', 't_cream'); s.o = [(s.L, -a)]; x = -2 * a
        for i in range(n): s.o.append((c if i == 0 else dup(c), x - 11.15)); x -= 22.3
        s.len = -x
    def at(s, head, z=TZ, y=0.):
        for o, d in s.o: o.location = (head + d, y, z)
