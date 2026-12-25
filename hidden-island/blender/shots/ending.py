"""Scene 4: the giants. usage: ending.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing import *; from isl.giants import *; from isl.masked import *; from isl.heavy import *
def turn():   # design view: the giant alone on a flat shore, Ben at its feet; one second is a third of a turn
    A = dawn(34, 40, 6.2, key='#ffd9a6', warm='#ffd9a0', dist=900); mesh('gnd', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], mat('gsand', '#cdb486', .4, .9)); a = Guardian(); be = cast('sailor_ben'); c = camera((0, -120, 20), (0, 0, 30), 35)
    def f(t):
        q = t*120; a.pose(); be.place((6, -22, 0), 180); act(be, 0, [(0, 'awe')])
        if t < 3: r = R(q-12); fly(c, (118*math.sin(r), -118*math.cos(r), 16), (0, 0, 29), 35)
        else: a.pose(jaw=0 if t < 4 else 24, eye=1); r = R(-22); fly(c, (36*math.sin(r), -7-36*math.cos(r), 45), (0, -9, 47.5), 40)
    return f
def turnb():
    A = dawn(30, 40, 4.4, key='#cfe6e6', warm='#c9d6c9', cool='#7f9aa6', dist=700, strength=.6); mesh('gnd', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], mat('gsand', '#a89a7c', .4, .5)); a = Drowned(); be = cast('sailor_ben'); c = camera((0, -120, 20), (0, 0, 30), 35)
    def f(t):
        be.place((6, -30, 0), 180); act(be, 0, [(0, 'terror')]); a.pose(drop=3.2, jaw=8 if t < 4 else 30)
        if t < 3: r = R(t*120-24); fly(c, (112*math.sin(r), -112*math.cos(r), 14), (0, -4, 27), 35)
        else: bpy.context.view_layer.update(); q = a.J['head'].matrix_world.translation; r = R(-30); fly(c, q+V3(30*math.sin(r), -30*math.cos(r), 2), q+V3(0, -3, .2), 38)
    return f
def turnc():
    A = dawn(24, 60, 3.6, key='#ffdcae', warm='#d9c39c', cool='#74858c', dist=600, strength=.5); mesh('gnd', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], mat('gsand', '#a89a7c', .4, .5)); a = Masked(); be = cast('sailor_ben'); c = camera((0, -120, 20), (0, 0, 30), 35); k1 = area((-60, -90, 90), (0, -10, 58), 30, 160000, '#ffe0b0')
    def f(t):
        be.place((6, -40, 0), 180); act(be, 0, [(0, 'terror')]); a.pose(open_=0 if t < 5 else 1.)
        if t < 3: fly(c, (-30, -128, 12), (0, 0, 40), 32)
        elif t < 5: fly(c, (-9, -78, 52), (0, -12, 61), 40)
        else: fly(c, (0, -62, 60), (0, -10, 61), 38)
    return f
def hero():   # Ben, and what stood up behind the village
    A, sea, h, sh, E = coast(el=54, az=-92, power=9., key='#ffcf86', warm='#ffce85', cool='#7f9fb0', top='#39677f', strength=.60, dist=300, glow=2.6, hs=30, low=.25); sa = Sand(sh, -5, 13, -9, 9, .07); litter(sh, 1.2, 9, -5, 5, 150); be = cast('sailor_ben'); p = sh.w(47, 5, 0); a = Guardian((p.x, p.y, 1.5), sh.yaw(-1, -.10)); c = camera((0, 0, 3), (0, 1, 3), 20); b = Birds(16, (0, 0, 0), (16, 40), 2.4, seed=5); W = sh.w(5.2, .9, 0)
    rims = [area(tuple(p+sh.u*x+sh.v*y+V3(0, 0, z)), tuple(p+V3(0, 0, zz)), 16, e, '#ffc878') for x, y, z, zz, e in ((26, 0, 84, 50, 520000), (12, 44, 66, 40, 420000), (12, -44, 66, 40, 420000))]; ms = [Mist(tuple(sh.w(a_, b_, z_)), r_, o_, '#e9c795', .55) for a_, b_, z_, r_, o_ in ((25, -16, 7, 13, .20), (26, 4, 6, 14, .22), (25, 24, 7, 13, .20), (32, -6, 14, 12, .14), (32, 16, 14, 12, .14))]
    fl = area(sh.w(-6, 14, 16), sh.w(30, 0, 30), 22, 14000, '#a9cbd8'); f2 = area(sh.w(2, -3, 3.5), sh.w(5, .8, 1), 2.4, 110, '#ffdcae')
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t); [m_.at(t, i) for i, m_ in enumerate(ms)]; a.pose(vein=1.8, glow=2.2, torso=(17, 0, 0), head=(4, 0, 0), ual=(20, 16, 0), uar=(16, -16, 0), fal=(26, 0, 0), far=(30, 0, 0)); b.at(t, tuple(p+V3(0, 0, 62))); g = sh.g(5.2, .9); be.place(sh.w(5.2, .9, g+.045), sh.yaw(1, .05)); be.pose(hl=(-.42, .10, .62), hr=(.42, .06, .66), bob=-.05, lean=(-9, 0, 0), head=(-24, 0, 0)); act(be, 0, [(0, 'awe')])
        fly(c, sh.w(1.7, .55, sh.g(1.7, .5)+.42), sh.w(9.0, .95, 5.6), 19); focus(c, sh.w(12, .9, 3), 5.6)
    return f
def deep():   # B, out of the bay, over two sailors who have nowhere to go
    A, sea, h, sh, E = coast(el=30, az=112, power=5.5, key='#d9ecdf', warm='#bcd3c4', cool='#6d8a93', top='#2f5563', strength=.55, dist=300, glow=.7, hs=30, low=.3, cloud=.36); sa = Sand(sh, -5, 13, -9, 9, .07); litter(sh, 1.2, 9, -5, 5, 150); be = cast('sailor_ben'); jo = cast('sailor_joe'); p = sh.w(-40, 7, -9.5); a = Drowned(tuple(p), sh.yaw(1, -.12)); c = camera((0, 0, 3), (0, 1, 3), 20)
    f1 = area(tuple(sh.w(4, -26, 44)), tuple(p+V3(0, 0, 44)), 18, 60000, '#bfe0d8'); f3 = area(tuple(p-sh.u*26+sh.v*-30+V3(0, 0, 60)), tuple(p+V3(0, 0, 40)), 16, 170000, '#d6f0e4'); f2 = area(sh.w(9, 3, 3.5), sh.w(4, .4, 1), 2.4, 90, '#d6e6e3'); ms = [Mist(tuple(sh.w(-34+x, y, 2)), r_, .40, '#dbe8e2', .5) for x, y, r_ in ((0, -10, 9), (3, 2, 9), (2, 15, 10), (-6, 24, 10), (-4, -20, 9))]; r = np.random.RandomState(4).rand(500, 6); dr = Droplets(500, '#eaf6f4', .3, 5)
    def f(t):
        world(t, sea, h, E, (-40, 318)); sa.at(t); [m_.at(t, k) for k, m_ in enumerate(ms)]; a.pose(glow=1.5, jaw=36, torso=(30, 0, 6), head=(22, 0, 8), ual=(48, 26, 0), uar=(70, -30, 0), fal=(30, 0, 0), far=(26, 0, 0), har=(-26, 0, 0), curl=dict(l=.2, r=.12)); q = (t*.45+r[:, 0]) % 1; P = np.stack([p.x+(r[:, 1]-.5)*26, p.y+(r[:, 2]-.5)*34, 44*r[:, 3]-20*q**2*2.2], 1); dr.set(P, (.05+.12*r[:, 4]**2)*(P[:, 2] > 0), np.array([[0, 0, -9.]]*500), .05, 1.4)
        for o, x, y, e in ((be, 4.4, .55, 'terror'), (jo, 3.6, -1.0, 'scream')): g = sh.g(x, y); o.place(sh.w(x, y, g+.045), sh.yaw(-1, .1)); act(o, 0, [(0, e)])
        be.pose(hl=(-.40, -.22, 1.02), hr=(.40, -.20, 1.08), bob=-.10, lean=(-14, 0, 0), head=(-18, 0, 0)); jo.pose(hl=(-.34, -.30, 1.25), hr=(.36, -.05, .62), bob=-.07, lean=(-10, 6, 0), head=(-20, 0, 0)); fly(c, sh.w(8.1, .1, sh.g(8.1, 0)+.45), sh.w(0, .9, 6.4), 18.5); focus(c, sh.w(-6, .9, 3), 5.6)
    return f
def through():   # C comes through the falls as if through a curtain
    A, sea, h = isle(0, 300, el=52, az=150, power=6.5, key='#e8f0ea', warm='#d6dcc8', cool='#7fa0aa', top='#3a6577', strength=.55, dist=260, glow=1.3, hs=60, low=.4); p = V3(0, h.yf-13, 0); a = Masked(tuple(p), 0); a.shed(); a.root.scale = [1.12]*3; c = camera((0, 0, 3), (0, 1, 3), 20); k = area((-46, h.yf-92, 60), (0, h.yf-20, 66), 24, 240000, '#ffdca8'); L = Longboat(sea); ms = [Mist((x, h.yf-24+y, z), r_, o_, '#e6efec', .6) for x, y, z, r_, o_ in ((-26, 0, 6, 17, .5), (0, -5, 4, 18, .55), (26, 0, 6, 17, .5), (-17, 3, 22, 13, .35), (18, 3, 24, 13, .35), (0, -12, 2, 20, .5))]
    def f(t):
        sea.at(t, (0, 290)); h.at(t); h.fall.at(t); [m_.at(t, j) for j, m_ in enumerate(ms)]; L.at(t, lambda t: (4, h.yf-86), 95, row=0); a.pose(tilt=(9, 0, 0)); fly(c, (5.5, h.yf-101, 3.6), (0, h.yf-20, 44), 23); focus(c, (0, h.yf-24, 60), 5.6)
    return f
DOWN = dict(squat=86, torso=(50, 0, 0), head=(-22, 0, 0), ual=(74, 22, 0), uar=(74, -22, 0), fal=(16, 0, 0), far=(16, 0, 0), hal=(-20, 0, 0), har=(-20, 0, 0), eye=0., jaw=0., glow=0., vein=0.)
import lib.people as _LP
def loosehat(P):   # hats that can leave their owners
    if getattr(P, '_lh', 0): return
    P._lh = 1; h0 = P.hat_dixie
    def hat(s): a = set(s.head.children); h0(s); s.hato = [o for o in s.head.children if o not in a]
    P.hat_dixie = hat
def mountain(view):   # the mountain wakes up: one performance, four cameras
    A, sea, h, sh, E = coast(el=54, az=-92, power=9., key='#ffcf86', warm='#ffce85', cool='#7f9fb0', top='#39677f', strength=.60, dist=300, glow=2.6, hs=30, low=.25); sa = Sand(sh, -5, 13, -9, 9, .07); litter(sh, 1.2, 9, -5, 5, 150); loosehat(type(cast('sailor_joe', hide=1)) if 0 else _LP.Person); be = cast('sailor_ben'); hp = empty('hatfly', (0, 0, 0), be.head); H0 = [(o, o.parent, o.matrix_local.copy()) for o in be.hato]; [setattr(o, 'parent', hp) for o in be.hato]; gr = Droplets(420, '#d9bf8d', .0, 9); gq = np.random.RandomState(4).rand(420, 6); p = sh.w(47, 5, 0); a = Guardian((p.x, p.y, 1.5), sh.yaw(-1, -.10)); c = camera((0, 0, 3), (0, 1, 3), 20); b = Birds(26, (0, 0, 0), (16, 44), 2.2, seed=5)
    mv = Mover(a, DOWN, [(.9, .8, dict(eye=1., glow=2.4)), (1.7, 1.3, dict(head=(-46, 0, 0))), (2.0, 1.2, dict(vein=2.)), (2.5, 3.2, dict(squat=12)), (2.7, 3.1, dict(torso=(16, 0, 0))), (3.6, 2.0, dict(head=(2, 0, 0))), (3.2, 2.7, dict(ual=(20, 18, 0), uar=(16, -18, 0), fal=(28, 0, 0), far=(32, 0, 0), hal=(4, 0, 0), har=(4, 0, 0))), (6.3, .6, dict(torso=(4, 0, 0), head=(-14, 0, 0))), (6.8, .7, dict(torso=(20, 0, 0), head=(-20, 0, 0), jaw=30, ual=(-14, 40, 0), uar=(-14, -40, 0), fal=(46, 0, 0), far=(50, 0, 0), shake=1.2, glow=3.4))])
    st = Shed(mv, 'torso', 1.9, 5.9, 420, ((-22, -8, 6), (22, 12, 24))); s2 = Shed(mv, 'torso', 2.2, 5.6, 260, ((-20, -9, 0), (20, 4, 20)), '#8a7a4a', .35, 7); bpy.context.view_layer.update(); mv.at(3.0); bpy.context.view_layer.update(); F0 = a.J['head'].matrix_world@V3(0, -4, 2); mv.at(7.4); bpy.context.view_layer.update(); F1 = a.J['head'].matrix_world@V3(0, -4, 1)
    rims = [area(tuple(p+sh.u*x+sh.v*y+V3(0, 0, z)), tuple(p+V3(0, 0, zz)), 16, e, '#ffc878') for x, y, z, zz, e in ((26, 0, 84, 50, 520000), (12, 44, 66, 40, 420000), (12, -44, 66, 40, 420000))]; ms = [Mist(tuple(sh.w(a_, b_, z_)), r_, o_, '#e9c795', .55) for a_, b_, z_, r_, o_ in ((25, -16, 7, 13, .22), (26, 4, 6, 14, .24), (25, 24, 7, 13, .22), (32, -6, 14, 12, .18), (32, 16, 14, 12, .18))]; fl = area(sh.w(-6, 14, 16), sh.w(30, 0, 30), 22, 14000, '#a9cbd8'); f2 = area(sh.w(2, -3, 3.5), sh.w(5, .8, 1), 2.4, 110, '#ffdcae'); r = np.random.RandomState(8).rand(26, 4)
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t); mv.at(t); st.at(t); s2.at(t); b.at(t, tuple(p+V3(0, 0, 58)))
        for i, m_ in enumerate(ms): m_.at(t, i); k = .35+.75*sm(t, 1.9, 2.6)*(1-.55*sm(t, 5.2, 2.2)); m_.o.scale = [q*k for q in m_.o.scale]; m_.o.location.z += 2*sm(t, 2, 5)
        for i, B_ in enumerate(b.B): g_ = B_[0]; k = sm(t, 1.9+1.5*r[i, 0], 2.4); o = p+sh.v*((r[i, 1]-.5)*44)+V3(0, 0, 22+8*r[i, 2]); g_.location = Vector(o).lerp(g_.location, k); g_.hide_render = bool(k <= 0); [setattr(o_, 'hide_render', bool(k <= 0)) for o_ in g_.children_recursive]
        g = sh.g(5.2, .9); back = .55*sm(t, 3.0, .7)+.45*sm(t, 4.1, .8); bx = 5.2-back; up = sm(t, 2.2, 3.4); be.place(sh.w(bx, .9, sh.g(bx, .9)+.045+.03*math.sin(math.pi*min(1, max(0, (t-3)/.7)))), sh.yaw(1, .05)); roar = sm(t, 7.0, .35); be.pose(hl=(-.42-.05*roar, .10-.25*roar, .62+.55*roar), hr=(.42+.05*roar, .06-.2*roar, .66+.52*roar), bob=-.05-.07*roar+.008*math.sin(t*9)*(t > 2), lean=(-3-9*up-8*roar, 0, 0), head=(-6-20*up, 0, 0)); act(be, t, [(0, 'awe'), (6.9, 'terror')]); fw = max(0, t-7.42); hp.location = (.25*fw, 2.4*fw+2.2*fw*fw, 2.9*fw-1.1*fw*fw+.10*math.sin(fw*9)*min(1, fw*3)); hp.rotation_euler = (-5.2*fw, 1.4*fw, 2.2*fw)
        wq = sm(t, 7.1, .3); u_ = (gq[:, 0]+(t-7.)*(.9+.7*gq[:, 1])) % 1; O = np.array(sh.w(9.5, .9, sh.g(5, .9))); D_ = -np.array(sh.u); V_ = np.array(sh.v); gr.set(O+np.outer(u_*11, D_)+np.outer((gq[:, 2]-.5)*7, V_)+np.outer(gq[:, 3]**1.6*2.4+.25*np.sin(u_*9+gq[:, 4]*6), [0, 0, 1.]), (.004+.016*gq[:, 5]**3)*wq*np.minimum(1, u_*6), np.tile(D_*9., (420, 1)), .035, 9.)
        q = quake(t, [(1.75, .05), (2.5, .06), (3.3, .06), (4.3, .05), (5.6, .07), (7.0, .09), (7.25, .07), (7.5, .06), (7.8, .05)])
        if view == 'rise': fly(c, sh.w(1.7, .55, sh.g(1.7, .5)+.42)+q*.6, Vector(sh.w(9.0, .95, 3.4)).lerp(sh.w(9., .95, 5.6), sm(t, 1.7, 3.6))+q, 19); focus(c, sh.w(12, .9, 3), 5.6)
        elif view == 'wake': m = a.J['head'].matrix_world@V3(0, -4, 2); w_ = sm(t, .2, 3.); fly(c, Vector(F0).lerp(m, .8)-sh.u*(27-5*w_)+sh.v*(5-2*w_)+V3(0, 0, -4.5)+q*2, Vector(m)+V3(0, 0, .8)+q*2, 30); focus(c, tuple(F0), 5.6)
        elif view == 'roar': fly(c, Vector(F1)-sh.u*(27-3*sm(t, 6.4, 1.6))+sh.v*(-9)+V3(0, 0, -15)+q*6, a.J['head'].matrix_world@V3(0, -3, 0)+V3(0, 0, -2)+q*6, 27); focus(c, tuple(F1), 5.6)
        else: hd = sh.w(4.2, .9, sh.g(4.2, .9)+.95); fly(c, Vector(hd)+sh.u*(2.7-.25*sm(t, 7.0, 1.6))+sh.v*.55+V3(0, 0, -.28)+q*.5, Vector(hd)+V3(0, 0, .12)+q*.4, 30); focus(c, tuple(hd), 3.2)
    return f
wake = lambda: mountain('wake'); rise = lambda: mountain('rise'); roar = lambda: mountain('roar'); gust = lambda: mountain('gust')
def clash():   # first blow, in the bay
    ev = [(.35, -52, 300, 9, 15, 900), (1.35, -34, 300, 9, 17, 1000), (2.95, -10, 299, 10, 26, 2600), (3.15, 32, 300, 10, 24, 2000), (4.9, 24, 300, 9, 18, 900), (5.6, -6, 300, 9, 17, 900)]
    A, sea, h = isle(0, 250, el=40, az=160, power=8.5, key='#ffe2b4', warm='#e6d3ab', cool='#7d9cab', top='#2f5b72', strength=.55, dist=360, glow=1.1, hs=45, low=.35, cloud=.38); a = Guardian((-60, 300, -8), 90); d = Drowned((31, 300, -9.5), -90); c = camera((0, 0, 3), (0, 1, 3), 20)
    ax = lambda t: -58+42*sm(t, -.5, 3.6)+10*sm(t, 4.9, 1.9); dx = lambda t: 31-4*sm(t, .3, 1.6)+13*sm(t, 2.95, 1.2)-16*sm(t, 3.75, 1.1)+9*sm(t, 5.0, 1.9)
    ma = Mover(a, dict(squat=26, torso=(5, 0, 0), head=(4, 0, 0), ual=(10, 20, 0), uar=(20, -20, 0), fal=(60, 0, 0), far=(60, 0, 0), hal=(4, 0, 0), har=(4, 0, 0), step=0., stride=26, eye=1., jaw=20, glow=2.6, vein=2., curl=.6), [(-.4, 3.3, dict(step=3.)), (1.2, 1.2, dict(ual=(-62, 26, 0), fal=(96, 0, 0), torso=(4, 0, -34), jaw=6, curl=1.)), (2.38, .72, dict(ual=(98, 10, 0), fal=(12, 0, 0), torso=(14, 0, 36), jaw=34)), (2.6, .7, dict(stride=6)), (3.4, 1.1, dict(torso=(6, 0, 0), ual=(70, 26, 0), uar=(74, -26, 0), fal=(38, 0, 0), far=(38, 0, 0), curl=.35, jaw=12)), (4.7, .8, dict(torso=(13, 0, 4), squat=38, shake=1.1, jaw=30, ual=(86, 16, 0), uar=(88, -16, 0), fal=(24, 0, 0), far=(22, 0, 0), stride=18)), (4.9, 1.9, dict(step=4.5))])
    md = Mover(d, dict(squat=30, torso=(30, 0, 0), head=(-26, 0, 0), ual=(40, 40, 0), uar=(40, -40, 0), fal=(56, 0, 0), far=(56, 0, 0), hal=(-20, 0, 0), har=(-20, 0, 0), step=0., stride=8, eye=1., jaw=34, glow=3., curl=.3), [(1.6, .9, dict(jaw=10, ual=(66, 44, 0), uar=(66, -44, 0))), (2.92, .55, dict(torso=(-24, 0, -20), head=(-40, 0, -26), ual=(10, 74, 0), uar=(16, -70, 0), fal=(26, 0, 0), far=(26, 0, 0), jaw=40)), (3.1, 1.2, dict(squat=40, step=1.)), (3.75, .95, dict(torso=(34, 0, 0), head=(-26, 0, 0), ual=(76, 24, 0), uar=(78, -24, 0), fal=(34, 0, 0), far=(34, 0, 0), jaw=30, curl=.5)), (4.8, .8, dict(torso=(14, 0, -4), head=(-14, 0, 0), shake=1.1, stride=16)), (4.9, 1.9, dict(step=3.))], L=(12.4, 12.1))
    st, fn = wake(lambda t: [(ax(t), 300, .9), (dx(t), 300, .9)], [(t0, x, y, .06*up) for t0, x, y, w, up, n in ev]); sea.extra.append(fn); sp = Splash(ev); k = area((-20, 215, 70), (0, 300, 30), 34, 110000, '#ffe6c2'); ms = [Mist((x, 300+y, 3), r_, .32, '#e2ece8', .5) for x, y, r_ in ((-30, 14, 16), (4, 16, 18), (36, 14, 16))]; hits = [(.35, .25), (1.35, .3), (2.98, .9), (4.75, .35), (5.6, .3)]
    def f(t):
        st[0] = t; a.root.location.x = ax(t); d.root.location.x = dx(t); ma.at(t); md.at(t); bpy.context.view_layer.update(); W_ = lambda g_, n, l: g_.J[n].matrix_world@Vector(l); k1 = sm(t, 2.40, .62)*(1-sm(t, 3.12, .5)); k2 = sm(t, 3.8, .75); e_ = [reach(a, 'l', W_(d, 'torso', (4, -7, 17)), k1, 21)] if k1 > 0 else []
        if k2 > 0: H_ = [(a, 'l', W_(d, 'torso', (9.5, -4.5, 21)), 21), (a, 'r', W_(d, 'torso', (-9.5, -4.5, 21)), 21), (d, 'l', W_(a, 'torso', (15, -9, 13)), 23), (d, 'r', W_(a, 'torso', (-15, -9, 13)), 23)]; e_ = [reach(g_, n, T, k2, L) for g_, n, T, L in H_]
        if e_: print('reach', round(t, 2), [round(x, 1) for x in e_ if x is not None])
        sp.at(t); sea.at(t, (0, 262)); h.at(t); h.fall.at(t); [m_.at(t, i) for i, m_ in enumerate(ms)]; q = quake(t, hits); m = .5*(ax(t)+dx(t))+3; k = sm(t, 2.3, 1.8); fly(c, V3(40-9*sm(t, 0, 6.5), 196+9*k, 4.5)+q, V3(m*.70-3, 300, 21)+q*1.4, 26+3*k); focus(c, (0, 300, 30), 5.6)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
