"""Hero props: vegetation, houses, machinery."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from mesh import *
from common import *

def tree(name, seed, H=8., W=6.5, mat=None, bark=None, nleaf=2300, lob=11, ls=.34, trunk=True):
    r = np.random.RandomState(seed); mb = MB(); V = []; F = []; sh = []
    top = H * .5; from materials import M
    if trunk:
        bend = r.uniform(-.4, .4, 2); P = [(0, 0, -.6), (bend[0] * .3, bend[1] * .3, H * .22), (bend[0], bend[1], top)]
        mb.tube(P, [.3 * H / 8, .22 * H / 8, .14 * H / 8], bark, 7)
    cen = []
    for i in range(lob):
        a = i * 2.4 + r.uniform(-.4, .4); rr = W * .5 * (.25 + .5 * r.rand()) * (1 if i < lob * .7 else .4); z = H * (.50 + .36 * r.rand()) if i < lob * .7 else H * r.uniform(.75, .86)
        c = np.array([rr * math.cos(a), rr * math.sin(a), z]); R = W * r.uniform(.17, .26); cen.append((c, R))
        if trunk: mb.tube([(0, 0, H * .3), c * .55 + np.array([0, 0, H * .16]), c], [.12 * H / 8, .08 * H / 8, .03], bark, 5)
    per = nleaf // lob
    for c, R in cen:
        d = r.normal(size=(per, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.where(d[:, 2] < -.35, -d[:, 2], d[:, 2])
        p = c + d * [R * 1.12, R * 1.12, R * .82] * (1.18 - .62 * r.rand(per, 1)**1.6)
        n = d + r.normal(size=(per, 3)) * .55; n /= np.linalg.norm(n, axis=1)[:, None]
        u = np.cross(n, r.normal(size=(per, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(n, u)
        L = ls * r.uniform(.7, 1.35, (per, 1)); q = np.stack([p - u * L * .5, p + w * L * .32 , p + u * L * .55 - n * L * .1, p - w * L * .32], 1)
        k = sum(len(x) for x in V); V.append(q.reshape(-1, 3)); F.append(np.arange(per * 4).reshape(-1, 4) + k)
        s = np.clip(.35 + .5 * d[:, 2] + r.uniform(-.25, .25, per) + .25 * (c[2] / H - .6), 0, 1); sh.append(np.repeat(s, 4))
    lo = raw_mesh(name + '_l', np.vstack(V), np.vstack(F), mat, False)
    # dark cores stop light leaking through the crown
    core = MB(); 
    for c, R in cen: core.lathe(c - [0, 0, R * .66], c + [0, 0, R], [(R * .66 * (1 - math.cos(x)), R * .56 * math.sin(x)) for x in np.linspace(.12, 3.0, 6)], M['leafcore'], 8, False, True)
    co = core.obj(name + '_c')
    objs = [lo, co]
    if trunk: objs.append(mb.obj(name + '_t'))
    return join(objs, name)

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        for m in list(o.modifiers):
            bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; return o

def palm(name, seed, M, H=9.):
    r = np.random.RandomState(seed); mb = MB(); lean = r.uniform(.5, 1.5); a = r.uniform(0, 6.28)
    P = [np.array([lean * math.cos(a) * u**1.7, lean * math.sin(a) * u**1.7, -.5 + (H + .5) * u]) for u in np.linspace(0, 1, 9)]
    mb.tube(P, np.linspace(.24, .13, 9), M['palmbark'], 8); top = P[-1]
    for i in range(6): 
        b = i * 1.05; c = top + [.24 * math.cos(b), .24 * math.sin(b), -.22]; mb.lathe(c - [0, 0, .15], c + [0, 0, .15], [(0, .02), (.08, .12), (.2, .13), (.3, .03)], M['clay'] if i % 2 else M['palmleaf'], 7, False)
    V = []; F = []; s = []
    for i in range(18):
        b = i * 2.399 + r.uniform(-.2, .2); el = 1.15 - 1.75 * (i / 18) + r.uniform(-.1, .1); L = 3.7 * r.uniform(.9, 1.1); dirh = np.array([math.cos(b), math.sin(b), 0]); side = np.array([-math.sin(b), math.cos(b), 0]); p = top.copy(); e = el; pts = []
        for j in range(15): pts.append((p.copy(), e)); p = p + (dirh * math.cos(e) + np.array([0, 0, math.sin(e)])) * L / 14; e -= .13
        for j in range(1, 14):
            q, e = pts[j]; f = math.sin(math.pi * (j / 14)**.8) * .85 + .12; tan = dirh * math.cos(e) + np.array([0, 0, math.sin(e)])
            for sg in (-1, 1):
                for h in (0, .5):
                    o = q + tan * L / 14 * h; tip = o + side * sg * f * .95 + tan * .35 * f - np.array([0, 0, .42 * f]); k = len(V)
                    V += [o - tan * .05, o + tan * .07, tip]; F.append((k, k + 1, k + 2)); s += [.75, .75, .35 + .3 * r.rand()]
        mb.tube([x[0] for x in pts], np.linspace(.035, .01, 15), M['palmleaf'], 4)
    t = mb.obj(name + 't')
    l = raw_mesh(name + 'l', V, np.array(F), M['palmleaf'], False); return join([t, l], name)

def banana(name, seed, M):
    r = np.random.RandomState(seed); V = []; F = []; s = []; mb = MB()
    for c in range(3):
        b0 = np.array([r.uniform(-.5, .5), r.uniform(-.5, .5), 0]); H = r.uniform(1.6, 2.4); mb.tube([b0 - [0, 0, .3], b0 + [0, 0, H]], [.16, .09], M['banleaf'], 7)
        for i in range(8):
            b = i * 2.4 + c; d = np.array([math.cos(b), math.sin(b), 0]); sd = np.array([-math.sin(b), math.cos(b), 0]); e = r.uniform(.6, 1.35); p = b0 + [0, 0, H * .95]; L = r.uniform(1.6, 2.2); k = len(V)
            for j in range(8):
                w = .34 * math.sin(math.pi * (j + .4) / 8.2)**.6; V += [p - sd * w + [0, 0, .10 * w], p.copy(), p + sd * w + [0, 0, .10 * w]]; s += [.8, .4, .8]
                p = p + (d * math.cos(e) + np.array([0, 0, math.sin(e)])) * L / 7; e -= .27
            for j in range(7): F += [(k + j * 3, k + j * 3 + 1, k + j * 3 + 4, k + j * 3 + 3), (k + j * 3 + 1, k + j * 3 + 2, k + j * 3 + 5, k + j * 3 + 4)]
    t = mb.obj(name + 't')
    l = raw_mesh(name + 'l', V, np.array(F), M['banleaf'], True); return join([t, l], name)

def house(name, M, wall='plaster_white', L=7.2, D=5.4, H=2.75, storey=1, seed=0):
    """Konkan / Desh village house: stone plinth, tiled hip-gable roof, front verandah (osari) with timber posts. Front = -y"""
    r = np.random.RandomState(seed); mb = MB(); win = MB(); pl = .5; HH = H * storey
    mb.box((0, 0, pl / 2 - .6), (L + .5, D + .5, pl + 1.2), M['laterite']); mb.box((0, -D / 2 - 1.0, pl / 2 - .6), (L + .5, 2.0, pl + 1.2), M['laterite'])
    mb.box((0, 0, pl + HH / 2), (L, D, HH), M[wall]); mb.box((0, 0, pl + .3), (L + .06, D + .06, .6), M['laterite'])
    def slab(a, b, c, d, th=.12):  # roof plane from 4 corners
        V = [np.array(x, float) for x in (a, b, c, d)]; n = np.cross(V[1] - V[0], V[3] - V[0]); n /= np.linalg.norm(n)
        mb.add(V + [v - n * th for v in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['roof'])
    e = .65; z0 = pl + HH; rz = z0 + (D / 2 + e) * .72; hip = 1.5
    X = L / 2 + e; Y = D / 2 + e; zz = z0 - .15
    slab((-X, -Y, zz), (X, -Y, zz), (X - hip, 0, rz), (-X + hip, 0, rz)); slab((X, Y, zz), (-X, Y, zz), (-X + hip, 0, rz), (X - hip, 0, rz))
    slab((X, -Y, zz), (X, Y, zz), (X - hip, .01, rz), (X - hip, -.01, rz)); slab((-X, Y, zz), (-X, -Y, zz), (-X + hip, -.01, rz), (-X + hip, .01, rz))
    mb.tube([(-X + hip, 0, rz + .05), (X - hip, 0, rz + .05)], .13, M['roof'], 7)
    for sx in (-1, 1):
        for sy in (-1, 1): mb.tube([(sx * X, sy * Y, zz + .05), (sx * (X - hip), 0, rz + .05)], .1, M['roof'], 6)
    vz = pl + H - .1; yo = -D / 2 - 2.35
    slab((-X + .2, yo, vz - .85), (X - .2, yo, vz - .85), (X - .2, -D / 2 - .1, vz), (-X + .2, -D / 2 - .1, vz), .1)
    for i in range(4):
        x = -L / 2 + .15 + i * (L - .3) / 3; mb.box((x, -D / 2 - 1.8, pl + (vz - .8 - pl) / 2), (.15, .15, vz - .8 - pl), M['wood_dark']); mb.box((x, -D / 2 - 1.8, pl + .1), (.26, .26, .2), M['laterite'])
    mb.box((0, -D / 2 - 1.8, vz - .8), (L, .12, .14), M['wood_dark'])
    # door + windows
    mb.box((0, -D / 2 - .03, pl + 1.0), (1.15, .1, 2.05), M['wood_dark']); win.box((0, -D / 2 - .075, pl + .98), (.85, .04, 1.8), M['window'])
    def wd(x, y, z, ax):
        d = (1.12, .1, 1.2) if ax == 0 else (.1, 1.12, 1.2); g = (.86, .05, .94) if ax == 0 else (.05, .86, .94); mb.box((x, y, z), d, M['wood_dark'])
        o = np.array([0, np.sign(y) * .05, 0]) if ax == 0 else np.array([np.sign(x) * .05, 0, 0]); win.box(np.array([x, y, z]) + o, g, M['window'])
        b = o * 1.65
        for k in (-.22, 0, .22): mb.box(np.array([x, y, z]) + b + (np.array([k, 0, 0]) if ax == 0 else np.array([0, k, 0])), (.035, .035, .94), M['wood_dark'])
        mb.box(np.array([x, y, z]) + b, (.86, .035, .05) if ax == 0 else (.035, .86, .05), M['wood_dark'])
    for f in range(storey):
        z = pl + 1.45 + f * H
        for x in (-L * .32, L * .32): wd(x, -D / 2 - .02, z, 0); wd(x, D / 2 + .02, z, 0)
        if f: wd(0, -D / 2 - .02, z, 0)
        for x in (-L / 2 - .02, L / 2 + .02): wd(x, -D * .27, z, 1); wd(x, D * .24, z, 1)
    for i in range(3): mb.box((0, -D / 2 - 2.15 - .28 * i, pl - .16 * (i + 1) - .3), (1.5, .3, .6), M['laterite'])
    toran(mb, -.75, .75, -D / 2 - .16, pl + 2.12, M); toran(mb, -L / 2 + .2, L / 2 - .2, -D / 2 - 1.9, vz - .84, M, .2)
    mb.box((0, -D / 2 - 4.35, -.42), (3.4, 2.7, .9), M['yard']); rangoli(mb, (0, -D / 2 - 4.35, .036), M, 1.05)
    a = mb.obj(name); b = win.obj(name + '_win'); return a, b

def temple(name, M):
    """Small Maharashtrian shrine: sabhamandap with tiled roof and tapering whitewashed shikhara, saffron flag"""
    mb = MB(); w = M['plaster_white']; mb.box((0, 0, .1), (4.6, 7.4, 1.2), M['laterite']); mb.box((0, 1.6, 2.1), (3.4, 3.4, 3.0), w)
    for i in range(4):
        for j in (0, 1): mb.box((-1.6 + 3.2 * j, -3.0 + i * .95, 1.9), (.24, .24, 2.5), M['wood_dark'])
    for sg in (-1, 1):
        mb.add([(0, -3.7, 4.35), (0, .1, 4.35), (sg * 2.35, .1, 3.0), (sg * 2.35, -3.7, 3.0), (0, -3.7, 4.22), (0, .1, 4.22), (sg * 2.35, .1, 2.88), (sg * 2.35, -3.7, 2.88)], [(0, 1, 2, 3) if sg > 0 else (3, 2, 1, 0), (4, 5, 6, 7), (0, 3, 7, 4), (2, 3, 7, 6)], M['roof'])
    prof = [(0, 2.35), (.35, 2.35), (.45, 2.1), (1.5, 1.95), (1.6, 2.1), (1.75, 1.85), (2.7, 1.55), (2.8, 1.7), (2.95, 1.42), (3.8, 1.02), (3.9, 1.16), (4.05, .9), (4.6, .5), (4.75, .62), (4.95, .5), (5.2, .12)]
    mb.lathe((0, 1.6, 3.6), (0, 1.6, 9), prof, w, 8, True, False)
    mb.lathe((0, 1.6, 8.75), (0, 1.6, 9.6), [(0, .1), (.12, .26), (.3, .3), (.5, .1), (.62, .16), (.85, .01)], M['bronze'], 12)
    for a in range(8):
        b = a * math.pi / 4; c = np.array([1.75 * math.cos(b), 1.6 + 1.75 * math.sin(b), 5.2]); mb.lathe(c, c + [0, 0, 1], [(0, .26), (.4, .24), (.75, .1), (.95, .02)], w, 8)
    mb.cyl((.0, 1.6, 9.3), (0, 1.6, 11.6), .035, M['wood_dark'], 6); mb.add([(0, 1.6, 11.5), (1.25, 1.6, 11.1), (.8, 1.6, 10.95), (1.2, 1.6, 10.6), (0, 1.6, 10.75)], [(0, 1, 2, 3, 4)], M['saffron'])
    toran(mb, -1.7, 1.7, -3.3, 2.95, M, .35); mb.box((0, -5.6, -.42), (5.5, 4., .9), M['yard']); rangoli(mb, (0, -5.6, .036), M, 1.5)
    win = MB(); win.box((0, -.13, 1.9), (1.2, .05, 2.0), M['window']); a = mb.obj(name); b = win.obj(name + '_win'); return a, b

def tulsi(name, M):
    mb = MB(); mb.box((0, 0, .1), (1.3, 1.3, .3), M['laterite']); mb.box((0, 0, .6), (.7, .7, .8), M['plaster_ochre']); mb.box((0, 0, 1.03), (.9, .9, .12), M['plaster_white']); a = mb.obj(name)
    l = tree(name + 'b', 5, 1.2, .9, M['bushleaf'], M['bark'], 160, 4, .12, False); l.location.z = .75; bpy.context.view_layer.update(); return a, l

def well(name, M):
    mb = MB(); mb.lathe((0, 0, -.5), (0, 0, 1), [(0, 1.5), (1.4, 1.5), (1.4, 1.15), (0, 1.15)], M['laterite'], 24, False, False); mb.cyl((0, 0, .3), (0, 0, .32), 1.16, M['bore'], 20)
    for s in (-1, 1): mb.box((s * 1.4, 0, 1.6), (.14, .14, 2.0), M['wood_dark'])
    mb.box((0, 0, 2.55), (3.1, .14, .14), M['wood_dark']); mb.lathe((0, -.06, 2.2), (0, .06, 2.2), [(0, .2), (.03, .2), (.06, .14), (.09, .2), (.12, .2)], M['steel_dark'], 14); return mb.obj(name)

def flange(mb, M, x, z, y, r, t=.11, nb=12, mat='steel', bolts=True):
    mb.lathe((x, y - t / 2, z), (x, y + t / 2, z), [(0, PIPE_R - .05), (0, r - .02), (.02, r), (t - .02, r), (t, r - .02), (t, PIPE_R - .05)], M[mat], 40, False)
    if bolts:
        for i in range(nb):
            a = 2 * math.pi * (i + .5) / nb; c = np.array([x + (r - .09) * math.cos(a), y, z + (r - .09) * math.sin(a)])
            mb.cyl(c - [0, t / 2 + .05, 0], c + [0, t / 2 + .05, 0], .036, M['bright'], 6, smooth=False)

def pipe_parts(M, cut=False):
    """Returns dict of machinery objects, modelled in place."""
    x, z, R = PIPE_X, PIPE_Z, PIPE_R; o = {}
    arc = (math.pi / 2, math.pi * 1.5) if cut else None
    mb = MB()
    if cut:   # half shell, open towards the cutaway camera (+x)
        # lathe local frame: find which half faces -x afterwards by filtering
        for rr in (R, R - .06):
            y = [1.75, -7.0]; A = np.linspace(math.pi / 2, math.pi * 1.5, 25); V = [(x + rr * math.cos(a), yy, z + rr * math.sin(a)) for yy in y for a in A]
            mb.add(V, [(j, j + 1, 26 + j, 25 + j) for j in range(24)], M['steel'], True)
        for s in (-1, 1): mb.add([(x + .02, 1.75, z + s * R), (x + .02, -7.0, z + s * R), (x + .02, -7.0, z + s * (R - .06)), (x + .02, 1.75, z + s * (R - .06))], [(0, 1, 2, 3)], M['bright'])
    else:
        mb.lathe((x, 1.75, z), (x, -7, z), [(0, R), (8.75, R)], M['paint_blue'], 40, False); mb.lathe((x, 1.75, z), (x, -7, z), [(0, R - .06), (8.75, R - .06)], M['bore'], 40, False)
        for yy in (-5.5, -6.2): mb.lathe((x, yy, z), (x, yy - 1, z), [(0, R + .012), (.05, R + .02), (.1, R + .012)], M['paint_blue'], 40, False)
    flange(mb, M, x, z, -6.94, R + .2); o['pipe'] = mb.obj('pipe')
    mb = MB(); mb.lathe((x, -5.0, z), (x, -5.42, z), [(0, R + .34), (.36, R + .34), (.42, R + .28), (.42, R + .01)], M['concrete'], 40, False, True); o['collar'] = mb.obj('collar')
    mb = MB(); mb.box((x, -6.25, .5), (1.0, .55, 1.4), M['concrete']); mb.box((x, -8.25, .5), (1.0, .4, 1.36), M['concrete']); o['saddle'] = mb.obj('saddle', .04)
    # gate valve
    mb = MB(); y = -7.55; B = M['paint_blue']; flange(mb, M, x, z, -7.06, R + .2, bolts=False); flange(mb, M, x, z, -8.04, R + .2, bolts=False)
    mb.lathe((x, -7.1, z), (x, -8.0, z), [(0, R + .02), (.18, R + .05), (.3, R + .16), (.6, R + .16), (.72, R + .05), (.9, R + .02)], B, 40, False)
    mb.box((x, y, z + .85), (1.12, .42, 1.25), B); 
    for zz in (z + .55, z + 1.0): mb.box((x, y, zz), (1.2, .5, .07), B)
    mb.box((x, y, z + 1.5), (1.4, .66, .1), M['steel']); mb.box((x, y, z + 1.61), (1.4, .66, .1), B)
    for i in range(5):
        for s in (-1, 1): mb.cyl((x - .56 + i * .28, y + s * .25, z + 1.42), (x - .56 + i * .28, y + s * .25, z + 1.71), .035, M['bright'], 6, smooth=False)
    for s in (-1, 1): mb.tube([(x + s * .34, y, z + 1.64), (x + s * .30, y, z + 2.25), (x + s * .16, y, z + 2.42)], .06, B, 10)
    mb.cyl((x, y, z + 1.64), (x, y, z + 1.86), .15, M['bronze'], 18); mb.cyl((x, y, z + 2.36), (x, y, z + 2.52), .19, M['bronze'], 18); o['valve'] = mb.obj('valve', .025)
    mb = MB(); zz = z + 2.6; mb.torus((x, y, zz), (0, 0, 1), .62, .05, M['paint_red'], 40, 10); mb.cyl((x, y, zz - .07), (x, y, zz + .09), .12, M['paint_red'], 16)
    for i in range(5):
        a = i * 2 * math.pi / 5; mb.tube([(x + .1 * math.cos(a), y + .1 * math.sin(a), zz), (x + .6 * math.cos(a), y + .6 * math.sin(a), zz)], .032, M['paint_red'], 8)
    mb.cyl((x + .62, y, zz), (x + .62, y, zz + .22), .035, M['black'], 10); o['wheel'] = mb.obj('handwheel', loc=(x, y, zz))
    mb = MB(); mb.cyl((x, y, z + 1.7), (x, y, z + 2.95), .055, M['bright'], 12)
    for i in range(22): mb.torus((x, y, z + 1.86 + i * .05), (0, 0, 1), .055, .012, M['bright'], 12, 4)
    o['stem'] = mb.obj('stem')
    mb = MB(); mb.lathe((x, -8.1, z), (x, NOZ_Y, z), [(0, R + .2), (.1, R + .2), (.1, R), (.35, R), (.8, .34), (.85, .37), (.85, .29), (.4, .4)], M['paint_blue'], 40, False); 
    for i in range(12):
        a = 2 * math.pi * (i + .5) / 12; c = np.array([x + (R + .11) * math.cos(a), 0, z + (R + .11) * math.sin(a)]); mb.cyl(c + [0, -6.98 - 1.02, 0], c + [0, -8.26, 0], .036, M['bright'], 6, smooth=False)
    o['nozzle'] = mb.obj('nozzle')
    return o

def turbine(M):
    """Open Pelton-type runner on a horizontal shaft, bearings, coupling, generator, control box."""
    X, Y, Z = WHEEL; o = {}; mb = MB(); c = np.array(WHEEL)
    # runner (rotating) about x axis
    ax = lambda t: (X + t, Y, Z)
    mb.lathe(ax(-.13), ax(.13), [(0, .30), (0, .80), (.05, .84), (.21, .84), (.26, .80), (.26, .30)], M['steel'], 48, False)
    mb.lathe(ax(-.24), ax(.24), [(0, .12), (0, .27), (.06, .30), (.42, .30), (.48, .27), (.48, .12)], M['paint_yellow'], 32, False)
    for i in range(8): 
        a = i * math.pi / 4; q = np.array([0, .52 * math.cos(a), .52 * math.sin(a)]); mb.cyl(c + q - [.137, 0, 0], c + q + [.137, 0, 0], .1, M['bore'], 16)
    nb = 18
    for i in range(nb):
        a = 2 * math.pi * i / nb; Rm = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'X'); 
        # bucket at -z (bottom), open towards +y (incoming jet travels -y)
        mb.box((0, 0, -.90), (.16, .10, .26), M['steel'], M=Rm)
        for s in (-1, 1):
            V = []; F = []; nu, nv = 8, 6
            for u in np.linspace(0, math.pi, nu):
                for v in np.linspace(0, math.pi, nv): V.append((s * (.155 + .15 * math.cos(u)) , .05 - .16 * math.sin(u) * math.sin(v)**.7, -WHEEL_R - .02 - .20 * math.cos(v)))
            for p in range(nu - 1):
                for q in range(nv - 1): k = p * nv + q; F.append((k, k + 1, k + nv + 1, k + nv))
            mb.add(V, F, M['bronze'], True, Rm)
        mb.box((0, .0, -WHEEL_R - .02), (.03, .1, .38), M['bronze'], M=Rm)
    mb.cyl(ax(-1.75), ax(1.75), .095, M['bright'], 20)
    mb.box(ax(1.0), (.3, .035, .24), M['paint_yellow'])   # key mark makes shaft rotation readable
    o['runner'] = mb.obj('runner', loc=WHEEL)
    mb = MB(); 
    for s in (-1, 1):
        xx = X + s * 1.45; mb.box((xx, Y, .82), (.8, 1.2, 2.1), M['concrete']); mb.box((xx, Y, 1.92), (.6, 1.0, .12), M['steel_dark']); mb.box((xx, Y, 2.1), (.34, .62, .34), M['paint_blue'])
        mb.lathe((xx - .17, Y, Z), (xx + .17, Y, Z), [(0, .1), (0, .25), (.03, .28), (.31, .28), (.34, .25), (.34, .1)], M['paint_blue'], 28, False)
        for q in (-.38, .38): mb.cyl((xx, Y + q, 1.95), (xx, Y + q, 2.08), .05, M['bright'], 6, smooth=False)
    o['bearings'] = mb.obj('bearings', .02)
    # coupling + shaft (rotating)
    gx = X + 1.75; mb = MB(); mb.cyl((gx - .02, Y, Z), (gx + .95, Y, Z), .095, M['bright'], 20); mb.lathe((gx + .12, Y, Z), (gx + .62, Y, Z), [(0, .1), (0, .24), (.2, .24), (.2, .20), (.24, .20), (.24, .27), (.46, .27), (.46, .1)], M['paint_yellow'], 24, False)
    for i in range(6): a = i * math.pi / 3; mb.cyl((gx + .28, Y + .2 * math.cos(a), Z + .2 * math.sin(a)), (gx + .64, Y + .2 * math.cos(a), Z + .2 * math.sin(a)), .03, M['bright'], 6)
    o['coupling'] = mb.obj('coupling', loc=(gx, Y, Z))
    # generator
    mb = MB(); g0 = gx + .85; L = 1.9; P = M['paint_green']
    mb.lathe((g0, Y, Z), (g0 + 1, Y, Z), [(0, .12), (0, .34), (.06, .5), (.18, .64), (.26, .68), (.26, .62), (L - .26, .62), (L - .26, .68), (L - .16, .66), (L, .5), (L, .02)], P, 40, False)
    for i in range(30):
        a = 2 * math.pi * i / 30
        if abs(a - 1.5 * math.pi) < .5: continue
        q = np.array([0, math.cos(a), math.sin(a)]); mb.box(np.array([g0 + L / 2, Y, Z]) + q * .66, (L - .54, .022, .10), P, M=Matrix.Translation((0, 0, 0)) if False else None) if False else mb.add([np.array([g0 + xx, Y, Z]) + q * rr + np.array([0, -math.sin(a), math.cos(a)]) * tt for xx in (.28, L - .28) for rr in (.6, .735) for tt in (-.012, .012)], [(0, 1, 3, 2), (4, 6, 7, 5), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], P)
    mb.lathe((g0 + L, Y, Z), (g0 + L + .3, Y, Z), [(0, .55), (.2, .55), (.28, .42), (.28, .05)], M['steel_dark'], 32, False)
    mb.box((g0 + L / 2, Y, 1.72), (1.5, 1.25, .2), P); mb.box((g0 + L / 2, Y, .78), (2.5, 1.7, 1.7), M['concrete']); mb.box((g0 + L / 2, Y, 3.2), (.62, .5, .38), P); mb.box((g0 + L / 2, Y, 3.40), (.68, .56, .04), M['steel_dark'])
    mb.box((g0 + L / 2, Y - .70, Z + .02), (.5, .03, .26), M['bright'])
    o['gen'] = mb.obj('generator', .018)
    gm = MB(); gc_ = np.array([g0 + L / 2, Y, Z])
    for xx in (.38, 1.42): garland(gm, [gc_ + [xx - L / 2, .80 * math.cos(a), .80 * math.sin(a)] for a in np.linspace(math.radians(20), math.radians(205), 22)], M, .062)
    garland(gm, [np.array([lerp(g0 + .38, g0 + 1.42, u), Y - .80 - .02 * math.sin(math.pi * u), Z + .25 - .34 * math.sin(math.pi * u)]) for u in np.linspace(0, 1, 12)], M, .062)
    gm.cyl((g0 + L / 2, Y - .26, 3.2), (g0 + L / 2, Y - .275, 3.2), .075, M['rang_r'], 16); gm.cyl((g0 + L / 2, Y - .27, 3.2), (g0 + L / 2, Y - .285, 3.2), .03, M['marigold_y'], 12); o['garland'] = gm.obj('garland')
    # control cabinet with dial and pilot lamp facing downstream (-y)
    cx = g0 + L + 1.0; mb = MB(); mb.box((cx, Y, .7), (1.0, .8, 1.9), M['concrete']); mb.box((cx, Y, 2.45), (.8, .42, 1.6), M['steel_dark']); mb.box((cx, Y - .22, 2.45), (.7, .02, 1.48), P)
    mb.cyl((cx, Y - .22, 2.82), (cx, Y - .27, 2.82), .24, M['bright'], 32); mb.cyl((cx, Y - .265, 2.82), (cx, Y - .275, 2.82), .21, M['white'], 32)
    for i in range(9): a = math.radians(210 - i * 30); q = np.array([math.cos(a), 0, math.sin(a)]); mb.tube([np.array([cx, Y - .28, 2.82]) + q * .15, np.array([cx, Y - .28, 2.82]) + q * .195], .007, M['black'], 4)
    mb.tube([(g0 + L / 2, Y, 3.4), (g0 + L / 2 + .15, Y, 3.6), (cx - .5, Y, 3.55), (cx, Y, 3.24)], .045, M['rubber'], 8); o['cab'] = mb.obj('cabinet', .012)
    mb = MB(); mb.box((cx, Y - .285, 2.89), (.018, .008, .17), M['paint_red']); mb.cyl((cx, Y - .275, 2.82), (cx, Y - .295, 2.82), .025, M['black'], 10); o['needle'] = mb.obj('needle', loc=(cx, Y - .285, 2.82))
    mb = MB(); mb.lathe((cx, Y - .23, 2.32), (cx, Y - .33, 2.32), [(0, .075), (.05, .07), (.09, .03), (.095, .001)], M['pilot'], 16, False); o['pilot'] = mb.obj('pilot')
    o['cx'] = cx; return o

def pole(name, M, lamp=True):
    mb = MB(); mb.cyl((0, 0, -.5), (0, 0, 6.6), .13, M['concrete'], 10, .09); mb.box((0, 0, 6.15), (1.7, .1, .12), M['steel_dark'])
    for q in (-.72, 0, .72): mb.lathe((q, 0, 6.2), (q, 0, 6.5), [(0, .03), (.05, .08), (.1, .05), (.16, .075), (.24, .03)], M['ceramic'], 10)
    o = [mb.obj(name)]
    if lamp:
        mb = MB(); mb.tube([(0, 0, 5.0), (-.5, 0, 5.35), (-1.0, 0, 5.3)], .035, M['steel_dark'], 6); mb.lathe((-1.0, 0, 5.32), (-1., 0, 5.1), [(0, .04), (.08, .2), (.12, .22)], M['steel_dark'], 14, False); o.append(mb.obj(name + 'arm'))
        mb = MB(); mb.lathe((-1.0, 0, 5.24), (-1., 0, 5.0), [(0, .09), (.08, .1), (.15, .04), (.16, .001)], M['bulb'], 10, False); o.append(mb.obj(name + 'bulb'))
    return o


# ------------------------------------------------------------------ Indian village life
def garland(mb, P, M, r=.05, step=.085):
    """marigold garland: alternating orange / yellow blooms strung along polyline P"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1] / step))
    for i, u in enumerate(np.linspace(0, L[-1], n)):
        c = np.array([np.interp(u, L, P[:, k]) for k in range(3)]); mb.lathe(c - [0, 0, r * .8], c + [0, 0, r], [(0, r * .35), (r * .5, r), (r * 1.1, r), (r * 1.6, r * .35)], M['marigold_o' if i % 5 else 'marigold_y'], 6, True, True)

def toran(mb, x0, x1, y, z, M, drop=.3):
    n = 5
    for i in range(n):
        a, b = lerp(x0, x1, i / n), lerp(x0, x1, (i + 1) / n); garland(mb, [(lerp(a, b, u), y, z - .13 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 7)], M, .05)
    for i in range(n + 1): x = lerp(x0, x1, i / n); garland(mb, [(x, y, z), (x, y, z - drop)], M, .05)

def rangoli(mb, c, M, R=.95):
    cols = ['rang_w', 'rang_r', 'rang_y', 'rang_m', 'rang_g']; x, y, z = c
    for k, (r, n, ln, wd) in enumerate(((.62, 8, .33, .15), (.38, 8, .26, .11), (.16, 8, .16, .07))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (k % 2)) / n; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); b = np.array([x, y, z + .004 * k]) + d * r * R
            mb.add([b, b + d * ln * R * .5 + s * wd * R, b + d * ln * R, b + d * ln * R * .5 - s * wd * R], [(0, 1, 2, 3)], M[cols[(k * 2 + i % 2) % 5]])
    for r in (.98, .6): mb.torus((x, y, z), (0, 0, 1), r * R, .016, M['rang_w'], 32, 4)

def deepstambh(name, M):
    """stone lamp tower of a Maharashtrian temple; lamps are emissive"""
    mb = MB(); H = 6.2; mb.lathe((0, 0, -.4), (0, 0, 9), [(0, 1.0), (.7, 1.0), (.7, .78), (1.0, .78), (1.0, .58), (H, .26), (H, .42), (H + .15, .42), (H + .15, .12), (H + .45, .02)], M['basalt'], 12, False, False)
    w = MB()
    for i in range(7):
        z = 1.1 + i * .68; r = .57 - .05 * i
        for k in range(8):
            a = k * math.pi / 4 + i * .39; d = np.array([math.cos(a), math.sin(a), 0]); mb.box(d * (r + .14) + [0, 0, z], (.30, .13, .07), M['basalt'], rz=a); w.lathe(d * (r + .23) + [0, 0, z + .04], d * (r + .23) + [0, 0, z + 1], [(0, .045), (.05, .055), (.13, .03), (.2, .002)], M['flame'], 6, False)
    return mb.obj(name), w.obj(name + '_win')

def cow(name, M, col='cow_w', horns=True):
    """zebu with hump and dewlap, head towards +x"""
    mb = MB(); c = M[col]; k = M['black']
    mb.lathe((-1.0, 0, 1.12), (1, 0, 1.16), [(0, .08), (.08, .30), (.3, .42), (.8, .47), (1.3, .46), (1.65, .40), (1.85, .28), (1.95, .1)], c, 14, True)
    mb.lathe((.52, 0, 1.42), (.46, 0, 2), [(0, .30), (.18, .24), (.32, .12), (.38, .02)], c, 10, True)
    mb.lathe((.75, 0, 1.22), (1.45, 0, 1.72), [(0, .32), (.35, .22), (.75, .17), (.86, .12)], c, 12, True); mb.lathe((1.28, 0, 1.76), (1.9, 0, 1.50), [(0, .10), (.1, .17), (.35, .13), (.55, .10), (.63, .05)], c, 10, True)
    mb.box((.98, 0, .98), (.55, .05, .42), c)
    for s in (-1, 1):
        for x in (-.72, .62): mb.tube([(x, s * .22, 1.0), (x + .03, s * .23, .55), (x, s * .23, .05)], [.15, .08, .06], c, 8); mb.cyl((x, s * .23, -.02), (x, s * .23, .08), .075, k, 8)
        mb.tube([(1.33, s * .12, 1.80), (1.30, s * .30, 1.76), (1.28, s * .42, 1.66)], [.05, .07, .01], c, 6)
        if horns: mb.tube([(1.34, s * .09, 1.86), (1.32, s * .24, 2.05), (1.42, s * .22, 2.30), (1.5, s * .15, 2.42)], [.05, .045, .03, .008], M['wood_dark'], 7)
    mb.tube([(-1.0, 0, 1.38), (-1.12, 0, 1.0), (-1.1, 0, .55)], [.045, .03, .02], c, 6); mb.cyl((-1.1, 0, .32), (-1.1, 0, .6), .05, k, 6)
    a = [(.98 + .0, .30 * math.cos(q) , 1.30 + .34 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 16)]; garland(mb, a, M, .045); return mb.obj(name)

def cart(name, M):
    """bullock cart (bailgaadi) loaded with sugarcane"""
    mb = MB(); w = M['wood']; d = M['wood_dark']; mb.box((0, 0, 1.0), (2.7, 1.35, .12), w)
    for s in (-1, 1):
        mb.box((0, s * .66, 1.32), (2.7, .06, .08), w)
        for x in np.linspace(-1.25, 1.25, 7): mb.box((x, s * .66, 1.18), (.06, .05, .34), d)
        c = np.array([-.15, s * .95, .78]); mb.torus(c, (0, 1, 0), .74, .05, d, 28, 6); mb.lathe(c - [0, .14, 0], c + [0, .14, 0], [(0, .10), (.08, .15), (.2, .15), (.28, .1)], w, 12)
        for i in range(10): a = i * math.pi / 5; mb.tube([c, c + np.array([math.cos(a), 0, math.sin(a)]) * .72], .03, w, 5)
        mb.tube([(1.2, s * .4, .98), (2.6, s * .15, 1.22), (3.7, s * .05, 1.38)], .05, w, 6)
    mb.cyl((-.15, -.95, .78), (-.15, .95, .78), .05, M['steel_dark'], 8); mb.cyl((3.6, -1.15, 1.45), (3.6, 1.15, 1.45), .055, w, 8)
    r = np.random.RandomState(3)
    for i in range(46): y = r.uniform(-.52, .52); z = 1.12 + r.rand() * .5 * (1 - abs(y)); mb.tube([(-1.7 + r.uniform(-.2, .2), y, z), (1.3 + r.uniform(-.2, .2), y + r.uniform(-.05, .05), z + .03)], .035, M['cane'], 5)
    return mb.obj(name)

def ghat(name, M, W=9., n=9, tread=.52, rise=.33):
    """basalt river steps descending towards -y; local z=0 is the top landing"""
    mb = MB()
    for i in range(n): mb.box((0, -tread * (i + .5), -rise * i - 1.0), (W, tread + .02, 2.0), M['basalt'])
    for s in (-1, 1): mb.box((s * (W / 2 + .3), -tread * n * .32, -.2), (.6, tread * n * .65, 1.3), M['basalt'])
    return mb.obj(name, .03)

def diya(mb, w, c, M, s=1.):
    c = np.array(c, float); mb.lathe(c, c + [0, 0, 1], [(0, .05 * s), (.03 * s, .10 * s), (.075 * s, .125 * s), (.06 * s, .09 * s), (.05 * s, .02 * s)], M['terracotta'], 10, False); w.lathe(c + [.05 * s, 0, .07 * s], c + [.05 * s, 0, 1], [(0, .022 * s), (.05 * s, .04 * s), (.13 * s, .018 * s), (.19 * s, .001)], M['flame'], 6, False)

def flag(name, M):
    """Indian tricolour on a mast; returns mast and cloth grid (animated in world.update)"""
    mb = MB(); mb.cyl((0, 0, 0), (0, 0, 5.6), .045, M['steel'], 10, .03); mb.lathe((0, 0, 5.6), (0, 0, 6), [(0, .03), (.05, .07), (.1, .03)], M['bronze'], 10); mb.cyl((0, 0, 0), (0, 0, .25), .16, M['concrete'], 12); return mb.obj(name)
