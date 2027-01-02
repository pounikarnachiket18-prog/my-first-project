"""The roadside: NH carriageways, stalls, village, fields, Sahyadri mesas, sky, and the traffic."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from mesh import *
import mats, veg, vehicles
from mats import M, ART
def quad(name, c, right, up, w, h, mat):
    """textured card with clean UVs; right x up points to the viewer"""
    c, r, u = Vector(c), Vector(right).normalized()*w/2, Vector(up).normalized()*h/2; me = bpy.data.meshes.new(name); me.from_pydata([c-r-u, c+r-u, c+r+u, c-r+u], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UV')
    for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def sign(png, c, right, w, h, glow=.0, frame='steel', up=(0, 0, 1)):
    n = Vector(right).cross(Vector(up)).normalized(); quad('sg_'+png, Vector(c)+n*.035, right, up, w, h, mats.pic_mat(png, glow=glow)); mb = MB(); a = math.atan2(right[1], right[0]); mb.box(c, (w+.08, .05, h+.08), M[frame], a); return mb.obj('sb_'+png)
def at(o, x, y, rz=0, s=1., z=0): o.location = (x, y, z); o.rotation_euler = (0, 0, rz); o.scale = (s,)*3; return o
def dup(o, x, y, rz=0, s=1., z=0): q = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(q); return at(q, x, y, rz, s, z)
ROAD = dict(a=(-16.2, -23.4), med=(-23.4, -25.8), b=(-25.8, -33.0))
def road():
    g = MB(); R = 700
    g.box((0, -24.6, -.02), (R, 19.6, .10), M['asphalt']); g.box((0, -24.6, .10), (R, 2.0, .30), M['ground']); g.obj('road')
    p = MB()
    for y in (-16.6, -23.1, -26.1, -32.6): p.box((0, y, .034), (R, .14, .01), M['roadpaint'])
    for y in (-19.85, -29.35):
        for x in np.arange(-150, 150, 9.): p.box((x, y, .034), (3., .13, .01), M['roadpaint'])
    p.obj('paint'); k = MB()
    for i, x in enumerate(np.arange(-90, 90, 1.)):
        for y in (-23.5, -25.7): k.box((x+.5, y, .16), (.985, .22, .34), M['kerb_y' if i % 2 else 'kerb_b'])
    for i, x in enumerate(np.arange(-90, 90, 2.4)): k.box((x, -15.1, .28), (.22, .22, .60), M['kerb_w']); k.box((x, -15.1, .46), (.225, .225, .12), M['kerb_b'])
    k.obj('kerbs'); r = np.random.default_rng(3); tr = veg.tree('medbush', 5, 1.5, 1.5, M['bushleaf'], M['bark'], 420, 5, .16, False); fl = veg.tree('bougain', 6, 1.45, 1.5, M['bougain'], M['bark'], 150, 5, .13, False); tr.hide_render = fl.hide_render = True
    for i, x in enumerate(np.arange(-88, 88, 2.9)):
        s = r.uniform(.7, 1.05); dup(tr, x, -24.6, r.uniform(0, 6), s, -.25); dup(fl, x, -24.6, r.uniform(0, 6), s*1.03, -.22) if i % 3 else None
def tarproof(mb, x0, x1, y0, y1, z0, z1, mat):
    n = 8; V = [(x0+(x1-x0)*i/n, y0+(y1-y0)*j/5, z0+(z1-z0)*j/5-.10*math.sin(math.pi*i/n)*math.sin(math.pi*j/5)) for j in range(6) for i in range(n+1)]; mb.add(V, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(5) for i in range(n)], mat, True)
def stalls():
    # tea stall (tapri), kirana, tyre shop, dhaba: all face the road (-Y)
    m = MB(); x, y = TAPRI
    m.box((x, y, .55), (3.4, 1.1, .9), M['sandook']); m.box((x, y-.05, 1.03), (3.6, 1.25, .06), M['bstl'])
    for dx in (-1.7, 1.7):
        for dy in (-.9, 1.5): m.cyl((x+dx, y+dy, 0), (x+dx, y+dy, 2.7+.14*dy), .035, M['bamboo'], 8)
    tarproof(m, x-2.2, x+2.2, y-1.9, y+1.9, 2.45, 3.0, M['tirpal']); m.box((x, y+1.5, 1.3), (3.4, .05, 2.4), M['tin'])
    m.lathe((x-.9, y, 1.06), (x-.9, y, 2), [(0, .17), (.02, .2), (.24, .22), (.26, .23)], M['bstl'], 20); m.lathe((x-.25, y, 1.06), (x-.25, y, 2), [(0, .13), (.16, .17), (.28, .10), (.34, .03)], M['bstl'], 20); m.cyl((x-.9, y, 1.04), (x-.9, y, 1.08), .2, M['black'])
    for i in range(6): m.lathe((x+.35+.13*i, y-.2, 1.06), (x+.35+.13*i, y-.2, 2), [(0, .025), (.09, .034)], M['clay'], 8)
    for i in range(4): m.lathe((x+.5+.28*i, y+.25, 1.06), (x+.5+.28*i, y+.25, 2), [(0, .10), (.24, .10), (.27, .07), (.30, .075), (.32, .075)], M[('plasticred', 'glassy', 'cream', 'plasticgreen')[i]], 14)
    for bx in (x-2.1, x+2.2): m.box((bx, y-2.3, .42), (1.7, .32, .05), M['teak']); [m.box((bx+d, y-2.3, .2), (.06, .28, .4), M['teak']) for d in (-.7, .7)]
    m.obj('tapri'); sign('chai', (x, y-1.95, 2.75), (1, 0, 0), 4.2, .90, .05); sign('menu', (x+2.35, y-1.2, 1.1), (1, 0, 0), .75, 1.05)
    def shop(x, y, w, d, h, wall, png, sw, shutter, inside=True):
        m = MB(); W = M[wall]; m.box((x, y+d/2, h/2), (w, .2, h), W); [m.box((x+s*w/2, y, h/2), (.2, d, h), W) for s in (-1, 1)]; m.box((x, y-.3, h+.08), (w+.7, d+1.3, .16), M['concrete']); m.box((x, y, .08), (w+.1, d+.5, .2), M['concrete']); m.box((x, y-d/2, h-.25), (w, .15, .5), W)
        for s in (-1, 1): m.box((x+s*(w/2-.1), y-d/2, h/2), (.35, .2, h), W)
        m.box((x, y-d/2+.5, .55), (w-.9, .5, .9), M['teak'])
        r = random.Random(int(x*7))
        if inside:
            for z in (1.0, 1.45, 1.9, 2.35): m.box((x, y+d/2-.3, z), (w-.4, .4, .04), M['teak']); [m.box((x-w/2+.35+.19*i, y+d/2-.32, z+.13), (.14, .2, .2+.06*r.random()), M[r.choice(('plasticred', 'plasticgreen', 'cream', 'fridge', 'marigold_y', 'white', 'fan'))]) for i in range(int((w-.6)/.19))]
        for i in range(7): m.box((x-w/2+.4+(w-.8)*i/6, y-d/2-.12, h-.75), (.10, .03, .38), M[('marigold_y', 'plasticred', 'plasticgreen', 'fridge', 'white')[i % 5]])
        m.obj('shop_'+png); sign(png, (x, y-d/2-.32, h+.35), (1, 0, 0), sw, sw*.214 if png != 'dhaba' else sw*.178, .05); quad('glow', (x, y-.1, h-.03), (1, 0, 0), (0, -1, 0), w*.5, .2, M['shopglow'])
    shop(-19, -9.2, 5.2, 4., 3.0, 'w_blue', 'kirana', 5.2, 1); shop(-26, -9.2, 4.6, 4., 2.9, 'w_yellow', 'tyre', 4.6, 1, False)
    m = MB(); r = random.Random(4)
    for i in range(7): [m.torus((-28.6+.02*r.random(), -11.9-.0*i, .12+.2*i), (0, 0, 1), .34, .11, M['rubber'], 20, 8)]; m.torus((-23.6, -11.6+.0*i, .36), (0, 1, .15), .30, .1, M['rubber'], 20, 8) if i == 0 else None
    m.obj('tyres'); shop(34, -8.4, 8.5, 5., 3.2, 'w_peach', 'dhaba', 7.6, 1); m = MB()
    for i in range(3):
        cx = 30+4.2*i; cy = -12.9        # charpai
        for a in (-.9, .9): [m.cyl((cx+a, cy+b, 0), (cx+a, cy+b, .5), .04, M['teak'], 8) for b in (-.45, .45)]; m.cyl((cx+a, cy-.45, .42), (cx+a, cy+.45, .42), .03, M['teak'], 8)
        for b in (-.45, .45): m.cyl((cx-.9, cy+b, .42), (cx+.9, cy+b, .42), .03, M['teak'], 8)
        m.box((cx, cy, .42), (1.75, .86, .02), M['rope'])
    m.obj('charpai')
def poles():
    m = MB(); wires = MB()
    P = [(x, 15.5) for x in np.arange(-154, 155, 28)]
    def pole(x, y, h=8.6, arm=(1, 0)):
        m.cyl((x, y, -.3), (x, y, h), .15, M['concrete'], 10, .10); b = (-arm[1], arm[0]); m.box((x, y, h-.35), (.1+abs(b[0])*1.7, .1+abs(b[1])*1.7, .1), M['steel']); [m.lathe((x+b[0]*d, y+b[1]*d, h-.3), (x+b[0]*d, y+b[1]*d, h), [(0, .03), (.05, .06), (.1, .05), (.16, .06), (.2, .02)], M['white'], 8) for d in (-.75, 0, .75)]
    for x, y in P: pole(x, y)
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        for d in (-.75, 0, .75): wires.tube([(x0+(x1-x0)*t, y0+d, 8.48-1.0*4*t*(1-t)) for t in np.linspace(0, 1, 12)], .018, M['wire'], 4)
    Q = [(38, 15.5), (43.5, -12.5), (44, -38)]; pole(43.5, -12.5, arm=(0, 1)); pole(44, -38, arm=(0, 1)); pole(38, 15.5, arm=(0, 1))
    for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
        for d in (-.75, 0, .75): wires.tube([(x0+(x1-x0)*t+d, y0+(y1-y0)*t, 8.48-.9*4*t*(1-t)) for t in np.linspace(0, 1, 12)], .018, M['wire'], 4)
    # transformer on a double pole, and street lights along the median
    for d in (-1, 1): m.cyl((-18+d, 13, 0), (-18+d, 13, 7), .13, M['concrete'], 10)
    m.box((-18, 13, 3.4), (2.6, .9, .12), M['steel']); m.box((-18, 13, 4.1), (1.1, .7, 1.2), M['steel']); [m.cyl((-18+d, 13, 4.7), (-18+d, 13, 5.1), .07, M['clay'], 8) for d in (-.3, 0, .3)]
    for x in np.arange(-112, 113, 32):
        m.cyl((x, -24.6, 0), (x, -24.6, 9.2), .11, M['steel'], 10, .07)
        for s in (-1, 1): m.cyl((x, -24.6, 9.1), (x, -24.6+s*1.9, 9.5), .045, M['steel'], 8); m.box((x, -24.6+s*2.1, 9.5), (.24, .6, .09), M['steel']); m.box((x, -24.6+s*2.1, 9.445), (.18, .5, .02), M['street'])
    m.obj('poles'); wires.obj('wires')
    sign('nh', (47, -14.2, 4.4), (.96, -.28, 0), 3.4, 2.15, .05); m = MB(); [m.cyl((47+d, -14.0-.28*d, 0), (47+d, -14.0-.28*d, 5.4), .07, M['steel'], 8) for d in (-1.2, 1.2)]; m.obj('nhposts')
def house(name, w, d, fl, wall, kind, seed):
    """Maharashtra village house: flat RCC with parapet and black tank, or Mangalore-tiled with a veranda"""
    r = random.Random(seed); m = MB(); W = M[wall]; h = 3.0*fl; m.box((0, 0, h/2), (w, d, h), W); m.box((0, 0, .2), (w+.2, d+.2, .5), M['geru'])
    for f in range(fl):
        z = 3.*f
        for s in (-1, 1):
            for x in np.linspace(-w/2+1.1, w/2-1.1, max(2, int(w/2.6))):
                if f == 0 and s < 0 and abs(x) < 1.2: continue
                m.box((x, s*(d/2+.01), z+1.65), (1.15, .06, 1.25), M['w_white']); m.box((x, s*(d/2+.03), z+1.65), (.95, .07, 1.05), M['winlit' if r.random() < .55 else 'window']); m.box((x, s*(d/2+.22), z+2.42), (1.45, .5, .08), W); [m.box((x+q, s*(d/2+.07), z+1.65), (.02, .02, 1.05), M['black']) for q in (-.3, -.1, .1, .3)]
        for s in (-1, 1): m.box((s*(w/2+.02), 0, z+1.65), (.07, 1.0, 1.05), M['window'])
    m.box((0, -d/2-.03, 1.1), (1.05, .08, 2.15), M['door'])
    if kind == 'flat':
        m.box((0, 0, h+.05), (w+.7, d+.9, .14), M['concrete'])
        for s in (-1, 1): m.box((0, s*(d/2), h+.5), (w, .12, .8), W); m.box((s*w/2, 0, h+.5), (.12, d, .8), W)
        m.lathe((w/4, d/5, h+.5), (w/4, d/5, h+2), [(0, .62), (.1, .66), (.55, .63), (.6, .66), (1.05, .62), (1.25, .30), (1.35, .28), (1.4, .05)], M['tankblack'], 18); m.box((w/4, d/5, h+.3), (1.5, 1.5, .5), M['concrete']); m.box((-w/4, d/5, h+1.1), (1.8, 1.8, 2.1), W)
        if fl > 1: m.box((0, -d/2-.6, 3.02), (w*.7, 1.2, .12), M['concrete']); m.box((0, -d/2-1.15, 3.5), (w*.7, .06, .85), M['w_white'])
    else:
        rh = d*.34; e = .7; V = [(-w/2-.5, -d/2-e-1.3, h-.55), (w/2+.5, -d/2-e-1.3, h-.55), (w/2+.5, 0, h+rh), (-w/2-.5, 0, h+rh), (-w/2-.5, d/2+e, h-.25), (w/2+.5, d/2+e, h-.25)]
        m.add(V, [(0, 1, 2, 3), (3, 2, 5, 4)], M['roof']); m.add([(-w/2, -d/2, h), (-w/2, d/2, h), (-w/2, 0, h+rh-.2), (w/2, -d/2, h), (w/2, d/2, h), (w/2, 0, h+rh-.2)], [(0, 2, 1), (3, 4, 5)], W); m.cyl((-w/2-.55, 0, h+rh+.02), (w/2+.55, 0, h+rh+.02), .13, M['roof'], 8)
        for x in np.linspace(-w/2, w/2, 4): m.cyl((x, -d/2-1.7, 0), (x, -d/2-1.7, h-.35), .08, M['teak'], 8)
    return m.obj(name)
def temple():
    m = MB(); m.box((0, 0, .4), (7, 9, .8), M['concrete']); m.box((0, 1, 2.4), (4.2, 4.2, 3.4), M['w_white']); m.box((0, -2.6, 3.9), (4.6, 3.6, .3), M['w_white']); [m.cyl((sx, y, .8), (sx, y, 3.8), .17, M['geru'], 10) for sx in (-1.9, 1.9) for y in (-4.1, -2.4)]
    for i in range(9): k = 1-(i/9)**1.5*.82; m.box((0, 1, 4.4+.55*i), (4.0*k, 4.0*k, .5), M['w_peach' if i % 2 else 'w_white'])
    m.lathe((0, 1, 9.1), (0, 1, 11), [(0, .35), (.2, .55), (.45, .3), (.6, .38), (.9, .04), (1.1, .02)], M['brass'], 14); m.cyl((0, 1, 9.5), (0, 1, 12.4), .04, M['teak'], 6); m.add([(0, 1, 12.35), (1.5, 1, 11.95), (1., 1, 11.8), (1.4, 1, 11.4), (0, 1, 11.5)], [(0, 1, 2, 3, 4)], M['saffron']); return m.obj('temple')
def village():
    r = random.Random(8); walls = ['w_white', 'w_yellow', 'w_pink', 'w_blue', 'w_green', 'w_peach']; H = [house(f'h{i}', r.uniform(7.5, 11), r.uniform(6, 8), 1+(i % 3 == 0)+(i % 5 == 0), walls[i % 6], 'flat' if i % 2 == 0 else 'tile', i) for i in range(8)]; [setattr(h, 'hide_render', True) for h in H]; k = 0
    for row, (y, n, sp) in enumerate(((44, 9, 17), (60, 11, 16), (78, 11, 17))):
        for i in range(n):
            x = (i-n/2+.5)*sp+r.uniform(-4, 4)+(5 if row % 2 else 0); dup(H[k % 8], x, y+r.uniform(-4, 4), r.uniform(-.25, .25)+(math.pi if r.random() < .2 else 0), r.uniform(.92, 1.08)); k += 1
    for i in range(16):        # homes along the far end of the road, seen through the open ends of the hoarding
        sx = -1 if i % 2 else 1; dup(H[k % 8], sx*(52+7.5*i+r.uniform(-3, 3)), r.choice((-5, 8, 20))+r.uniform(-3, 3), r.uniform(-.3, .3), 1.); k += 1
    at(temple(), 27, 50, 0, 1.15)
def hills():
    n = 260
    for k, (dist, h, seed, span) in enumerate(((330, 52, 1, 2.3), (520, 92, 5, 2.2), (760, 120, 9, 2.1))):      # flat-topped Deccan mesas
        rng = np.random.default_rng(seed); th = np.linspace(-span, span, n)+math.pi/2; base = sum(rng.uniform(.4, 1)*np.sin(th*f+rng.uniform(0, 6.28)) for f in (2.3, 4.1, 6.7, 9.4)); prof = np.clip(base*.55+.35, .0, 1.)**.7; prof = prof*(1+.05*np.sin(th*41)+.04*np.sin(th*73+1)); ks = np.array([0, .18, .38, .62, .80, .86, .97, 1.0]); zs = np.array([0, .10, .26, .50, .62, .92, 1.0, 1.0]); V = []
        for a, z in zip(ks, zs): rr = dist+a*h*1.3+6*np.sin(th*37+a*9)+4*np.sin(th*83); V.append(np.stack([rr*np.cos(th), rr*np.sin(th), z*h*prof-2], 1))
        o = raw_mesh(f'hill{k}', np.vstack(V), grid_faces(len(ks), n), M['hill'], True)
    V = [(-1500, -1500, 0), (1500, -1500, 0), (1500, 1500, 0), (-1500, 1500, 0)]; raw_mesh('ground', V, np.array([(0, 1, 2, 3)]), M['ground'], False)
def plants():
    r = random.Random(5); T = [veg.tree('neem', 1, 9, 8, M['leaf'], M['bark'], 5200, 15, .36), veg.tree('mango', 2, 7.5, 8, M['leaf2'], M['bark'], 5200, 15, .36), veg.tree('babul', 3, 6, 6, M['leaf2'], M['bark'], 3600, 11, .30)]; Pm = [veg.palm('palm0', 1, M, 9), veg.palm('palm1', 7, M, 11)]; B = [veg.tree('bush0', 11, 1.3, 1.5, M['bushleaf'], M['bark'], 1100, 6, .13, False), veg.tree('bush1', 12, 1.0, 1.7, M['leaf2'], M['bark'], 1000, 6, .12, False)]
    [setattr(o, 'hide_render', True) for o in T+Pm+B]; near = [(-16, 9), (-24, 20), (13, 21), (24, 12), (-9, 27), (31, 24), (-34, 6), (6, 34), (-31, 26), (46, -7), (33, 2), (-44, 24), (19, 30), (-18, 33), (-40, 28), (43, 30)]
    for i, (x, y) in enumerate(near): dup(T[i % 3], x, y, r.uniform(0, 6), r.uniform(.8, 1.15))
    for x, y in ((9, 27), (11, 29.5), (-28, 27), (36, 18), (-13, 38), (52, 6), (-52, 14), (26, 38), (-3, 41)): dup(r.choice(Pm), x, y, r.uniform(0, 6), r.uniform(.85, 1.1))
    for i in range(120): x, y = r.uniform(-130, 130), r.choice((r.uniform(36, 130), r.uniform(-120, -46))); dup(r.choice(T+Pm[:1]), x, y, r.uniform(0, 6), r.uniform(.75, 1.25))
    for i in range(46):
        x, y = r.uniform(-22, 24), r.uniform(-8, 22)
        if math.hypot(x, y) < 2.4 or abs(x-6.8) < 1.6 and abs(y) < 1.8 or (x > 5 and x < 15 and y < 3) or y < -6.5: continue
        dup(r.choice(B), x, y, r.uniform(0, 6), r.uniform(.55, 1.05))
    # grass blades, dense near the pole
    g = np.random.default_rng(2); V, F = [], []
    for i in range(26):
        a, d = g.uniform(0, 6.28), g.uniform(0, .11); x, y = d*math.cos(a), d*math.sin(a); h = g.uniform(.10, .26); b = g.uniform(0, 6.28); w = .010; l = g.uniform(.3, .8)*h; k = len(V); V += [(x-w*math.sin(b), y+w*math.cos(b), 0), (x+w*math.sin(b), y-w*math.cos(b), 0), (x+l*.4*math.cos(b)+w*.7*math.sin(b), y+l*.4*math.sin(b)-w*.7*math.cos(b), h*.65), (x+l*math.cos(b), y+l*math.sin(b), h)]; F += [(k, k+1, k+2), (k, k+2, k+3)]
    t = raw_mesh('tuft', V, np.array(F), M['grassblade'], False); t.hide_render = True; n = 42000; rr = 30*np.sqrt(g.random(n)); th = g.random(n)*6.283; P = np.stack([rr*np.cos(th)*1.25, rr*np.sin(th)*.9+2, np.zeros(n)], 1); keep = (P[:,1] > -9+1.2*np.sin(P[:,0]*.5)) & (np.sin(P[:,0]*.9+1.3*np.sin(P[:,1]*.5))+np.cos(P[:,1]*.8+.9*np.sin(P[:,0]*.6))+g.normal(0, .5, n) > -.9) & (np.hypot((P[:,0]-9.2)/6.2, (P[:,1]+1.2)/4.4) > 1+.12*np.sin(P[:,0]*3)+g.normal(0, .07, n)); P = P[keep]; m = len(P); instancer('grass', t, P, np.stack([np.zeros(m), np.zeros(m), g.random(m)*6.28], 1), g.uniform(.8, 1.9, m))
    # sugarcane block beyond the trees on the left
    V, F = [], []
    for i in range(60):
        a, d = g.uniform(0, 6.28), g.uniform(0, .5); x, y = d*math.cos(a), d*math.sin(a); z = g.uniform(.7, 2.0); b = g.uniform(0, 6.28); L = g.uniform(.6, 1.1); k = len(V); w = .025
        V += [(x, y, z-.3), (x+L*.5*math.cos(b)-w*math.sin(b), y+L*.5*math.sin(b)+w*math.cos(b), z+.45), (x+L*.5*math.cos(b)+w*math.sin(b), y+L*.5*math.sin(b)-w*math.cos(b), z+.45), (x+L*math.cos(b), y+L*math.sin(b), z+.1)]; F += [(k, k+1, k+2), (k+1, k+3, k+2)]
    c = raw_mesh('canetuft', V, np.array(F), M['cane'], False); c.hide_render = True; X, Y = np.meshgrid(np.arange(-75, -38, .75), np.arange(30, 44, 1.1)); m = X.size; instancer('cane', c, np.stack([X.ravel()+g.normal(0, .1, m), Y.ravel()+g.normal(0, .1, m), np.zeros(m)], 1), np.stack([np.zeros(m), np.zeros(m), g.random(m)*6.28], 1), g.uniform(.9, 1.3, m))
def sky(sc):
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    e = N('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(A+'/hdr/sky.exr'); tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(SKYROT)); L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], e.inputs[0])
    cl = N('ShaderNodeVectorMath'); cl.operation = 'MINIMUM'; cl.inputs[1].default_value = (1.6, 1.6, 1.6); L(e.outputs[0], cl.inputs[0])      # the sun itself is a lamp, so clip it out of the dome
    hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .88; hs.inputs['Value'].default_value = 1.25; L(cl.outputs[0], hs.inputs['Color'])
    nt = N('ShaderNodeVectorMath'); nt.operation = 'MULTIPLY'; nt.inputs[1].default_value = (.030, .056, .135); L(cl.outputs[0], nt.inputs[0])
    sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0]); v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 170; L(tc.outputs['Generated'], v.inputs['Vector']); st = N('ShaderNodeMapRange'); L(v.outputs['Distance'], st.inputs[0]); [setattr(st.inputs[i], 'default_value', q) for i, q in ((1, .035), (2, .10), (3, .8), (4, 0))]; hz = N('ShaderNodeMapRange'); L(sp.outputs[2], hz.inputs[0]); [setattr(hz.inputs[i], 'default_value', q) for i, q in ((1, .05), (2, .35))]; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(st.outputs[0], mu.inputs[0]); L(hz.outputs[0], mu.inputs[1]); ad = N('ShaderNodeVectorMath'); ad.operation = 'ADD'; L(nt.outputs[0], ad.inputs[0]); L(mu.outputs[0], ad.inputs[1])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'NIGHT'; mx.inputs[0].default_value = 0.; oc = N('ShaderNodeMix'); oc.data_type = 'RGBA'; oc.name = 'CLOUD'; oc.inputs[0].default_value = 0.; L(hs.outputs[0], oc.inputs[6]); bw = N('ShaderNodeRGBToBW'); L(hs.outputs[0], bw.inputs[0]); gm = N('ShaderNodeVectorMath'); gm.operation = 'MULTIPLY_ADD'; L(bw.outputs[0], gm.inputs[0]); gm.inputs[1].default_value = (.30, .33, .37); gm.inputs[2].default_value = (.20, .23, .27); L(gm.outputs[0], oc.inputs[7]); L(oc.outputs[2], mx.inputs[6]); L(ad.outputs[0], mx.inputs[7]); bg = N('ShaderNodeBackground'); bg.inputs[1].default_value = .95; L(mx.outputs[2], bg.inputs[0]); o = N('ShaderNodeOutputWorld'); L(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    l = bpy.data.lights.new('sun', 'SUN'); l.angle = .010; l.color = (1., .93, .82); so = bpy.data.objects.new('sun', l); sc.collection.objects.link(so); so.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); return mx.inputs[0], l, so
SUN = (.80, -.42, .95); SKYROT = 0.
TAPRI = (11.2, -3.2)
class Traffic:
    """left-hand traffic. Each entry: kind, lane y, direction, speed m/s, x at reference time t0"""
    LANE = {1: (-17.9, -21.5), -1: (-27.7, -31.2)}
    def __init__(s):
        vehicles.rand.__defaults__; V = vehicles.make('pune'); b = V['bus']; V['bus'] = b.done('bus', smooth=True) if hasattr(b, 'done') else b; s.V = V; [setattr(o, 'hide_render', True) for o in V.values()]
        for n, l in (('v_lamp', 'head'), ('v_tail', 'taillit')):
            m = bpy.data.materials.get(n)
            if m: 
                for o in V.values():
                    for i, q in enumerate(o.data.materials):
                        if q == m: o.data.materials[i] = M[l]
    def build(s, events, far=90):
        """events: (kind, dir, lane, speed, t_pass, x_pass). Objects run straight through the whole take."""
        out = []
        for i, (k, d, ln, v, tp, xp) in enumerate(events):
            o = bpy.data.objects.new(f'veh{i}_{k}', s.V[k].data); bpy.context.scene.collection.objects.link(o); o.rotation_euler[2] = 0 if d > 0 else math.pi; o.location = (0, s.LANE[d][ln], .03); out.append((o, lambda t, d=d, v=v, tp=tp, xp=xp: xp+d*v*(t-tp)))
        return out
def build(sc):
    road(); stalls(); poles(); village(); hills(); plants(); return sky(sc)
