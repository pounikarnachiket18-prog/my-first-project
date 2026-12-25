"""Scene 4: the giants. usage: ending.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing import *; from isl.giants import *; from isl.masked import *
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
    rims = [area(tuple(p+sh.u*x+sh.v*y+V3(0, 0, z)), tuple(p+V3(0, 0, zz)), 16, e, '#ffc878') for x, y, z, zz, e in ((26, 0, 84, 50, 520000), (12, 44, 66, 40, 420000), (12, -44, 66, 40, 420000))]; ms = [Mist(tuple(sh.w(a_, b_, z_)), r_, o_, '#e9c795', .55) for a_, b_, z_, r_, o_ in ((25, -16, 7, 13, .34), (26, 4, 6, 14, .38), (25, 24, 7, 13, .34), (32, -6, 14, 12, .22), (32, 16, 14, 12, .22))]
    fl = area(sh.w(-6, 14, 16), sh.w(30, 0, 30), 22, 14000, '#a9cbd8'); f2 = area(sh.w(2, -3, 3.5), sh.w(5, .8, 1), 2.4, 110, '#ffdcae')
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t); [m_.at(t, i) for i, m_ in enumerate(ms)]; a.pose(vein=1.8, glow=2.2, torso=(17, 0, 0), head=(4, 0, 0), ual=(20, 16, 0), uar=(16, -16, 0), fal=(26, 0, 0), far=(30, 0, 0)); b.at(t, tuple(p+V3(0, 0, 62))); g = sh.g(5.2, .9); be.place(sh.w(5.2, .9, g+.045), sh.yaw(1, .05)); be.pose(hl=(-.42, .10, .62), hr=(.42, .06, .66), bob=-.05, lean=(-9, 0, 0), head=(-24, 0, 0)); act(be, 0, [(0, 'awe')])
        fly(c, sh.w(1.7, .55, sh.g(1.7, .5)+.42), sh.w(9.0, .95, 5.6), 19); focus(c, sh.w(12, .9, 3), 5.6)
    return f
def deep():   # B, out of the bay, over two sailors who have nowhere to go
    A, sea, h, sh, E = coast(el=30, az=112, power=5.5, key='#d9ecdf', warm='#bcd3c4', cool='#6d8a93', top='#2f5563', strength=.55, dist=300, glow=.7, hs=30, low=.3, cloud=.36); sa = Sand(sh, -5, 13, -9, 9, .07); litter(sh, 1.2, 9, -5, 5, 150); be = cast('sailor_ben'); jo = cast('sailor_joe'); p = sh.w(-40, 7, -9.5); a = Drowned(tuple(p), sh.yaw(1, -.12)); c = camera((0, 0, 3), (0, 1, 3), 20)
    f1 = area(tuple(sh.w(4, -26, 44)), tuple(p+V3(0, 0, 44)), 18, 60000, '#bfe0d8'); f3 = area(tuple(p-sh.u*26+sh.v*-30+V3(0, 0, 60)), tuple(p+V3(0, 0, 40)), 16, 170000, '#d6f0e4'); f2 = area(sh.w(9, 3, 3.5), sh.w(4, .4, 1), 2.4, 90, '#d6e6e3'); ms = [Mist(tuple(sh.w(-34+x, y, 2)), r_, .40, '#dbe8e2', .5) for x, y, r_ in ((0, -10, 9), (3, 2, 9), (2, 15, 10), (-6, 24, 10), (-4, -20, 9))]; r = np.random.RandomState(4).rand(500, 6); dr = Droplets(500, '#eaf6f4', .3, 5)
    def f(t):
        world(t, sea, h, E, (-40, 318)); sa.at(t); [m_.at(t, k) for k, m_ in enumerate(ms)]; a.pose(glow=3.2, jaw=17, torso=(30, 0, 6), head=(17, 0, 0), ual=(48, 26, 0), uar=(70, -30, 0), fal=(30, 0, 0), far=(26, 0, 0), har=(-26, 0, 0), curl=dict(l=.2, r=.12)); q = (t*.45+r[:, 0]) % 1; P = np.stack([p.x+(r[:, 1]-.5)*26, p.y+(r[:, 2]-.5)*34, 44*r[:, 3]-20*q**2*2.2], 1); dr.set(P, (.05+.12*r[:, 4]**2)*(P[:, 2] > 0), np.array([[0, 0, -9.]]*500), .05, 1.4)
        for o, x, y, e in ((be, 4.4, .55, 'terror'), (jo, 3.6, -1.0, 'scream')): g = sh.g(x, y); o.place(sh.w(x, y, g+.045), sh.yaw(-1, .1)); act(o, 0, [(0, e)])
        be.pose(hl=(-.40, -.22, 1.02), hr=(.40, -.20, 1.08), bob=-.10, lean=(-14, 0, 0), head=(-18, 0, 0)); jo.pose(hl=(-.34, -.30, 1.25), hr=(.36, -.05, .62), bob=-.07, lean=(-10, 6, 0), head=(-20, 0, 0)); fly(c, sh.w(8.1, .1, sh.g(8.1, 0)+.45), sh.w(0, .9, 6.4), 18.5); focus(c, sh.w(-6, .9, 3), 5.6)
    return f
def through():   # C comes through the falls as if through a curtain
    A, sea, h = isle(0, 300, el=52, az=150, power=6.5, key='#e8f0ea', warm='#d6dcc8', cool='#7fa0aa', top='#3a6577', strength=.55, dist=260, glow=1.3, hs=60, low=.4); p = V3(0, h.yf-13, 0); a = Masked(tuple(p), 0); a.shed(); a.root.scale = [1.12]*3; c = camera((0, 0, 3), (0, 1, 3), 20); k = area((-46, h.yf-92, 60), (0, h.yf-20, 66), 24, 240000, '#ffdca8'); L = Longboat(sea); ms = [Mist((x, h.yf-24+y, z), r_, o_, '#e6efec', .6) for x, y, z, r_, o_ in ((-26, 0, 6, 17, .5), (0, -5, 4, 18, .55), (26, 0, 6, 17, .5), (-17, 3, 22, 13, .35), (18, 3, 24, 13, .35), (0, -12, 2, 20, .5))]
    def f(t):
        sea.at(t, (0, 290)); h.at(t); h.fall.at(t); [m_.at(t, j) for j, m_ in enumerate(ms)]; L.at(t, lambda t: (4, h.yf-86), 95, row=0); a.pose(tilt=(9, 0, 0)); fly(c, (5.5, h.yf-101, 3.6), (0, h.yf-20, 44), 23); focus(c, (0, h.yf-24, 60), 5.6)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
