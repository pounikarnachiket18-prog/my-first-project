"""Trees and palms (carried over from this repo's konkan-railway film)."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from mesh import *
def tree(name, seed, H=8., W=6.5, mat=None, bark=None, nleaf=2300, lob=11, ls=.34, trunk=True):
    r = np.random.RandomState(seed); mb = MB(); V = []; F = []; sh = []
    top = H * .5; from mats import M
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

