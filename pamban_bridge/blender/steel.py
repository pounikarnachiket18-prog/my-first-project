"""Pamban film: shared kit. The track runs along x with the lift span centred on x = 0; ships pass along y; the sea is z = 0. Metres."""
import os, sys
TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, TOP + "/amazon_anaconda/blender")
import jungle
from jungle import *
PB = TOP + "/pamban_bridge"; PI = math.pi; V3 = lambda *a: Vector(a)
FOG.update(dist=7500., dens=0., h=20., col=(.56, .76, .92), low=(.8, .9, .95), maxi=.94)
def haze(k):
    m = k.math; d = k.node("CameraData").outputs["View Distance"]; f = m('MULTIPLY', m('SUBTRACT', 1., m('POWER', math.e, m('DIVIDE', d, -FOG['dist']))), m('MULTIPLY', FOG['maxi'], k.node("LightPath").outputs["Is Camera Ray"])); src = k.out.inputs[0].links[0].from_socket; mx = k.node("MixShader"); em = k.node("Emission", {"Color": (*FOG['col'], 1), "Strength": 1.}); k.link(f, mx.inputs[0]); k.link(src, mx.inputs[1]); k.link(em.outputs[0], mx.inputs[2]); k.link(mx.outputs[0], k.out.inputs[0]); k.m.cycles.emission_sampling = 'NONE'; return k
jungle.fog = haze
_m = {}
def paint(name, col, rough=.42, metal=0., dirt=.35, rust=0., spec=.4, sc=1.):
    """painted steel or plaster: soft blotches, streaks that run down, a little rust."""
    if name in _m: return _m[name]
    k = M(name, col, rough, metal, Specular_IOR_Level=spec); m = k.math; P = k.pos() if sc else k.coord(); st = k.scale(P, (1.6, 1.6, .14)); n = k.noise(.9, 5, st, .65); n2 = k.noise(.35, 4, P, .6); c = k.mix(m('MULTIPLY', mapr(k, n, .42, .72), dirt), (*col, 1), tuple(v * q for v, q in zip(col, (.50, .47, .42))) + (1,)); c = k.mix(m('MULTIPLY', mapr(k, n2, .4, .7), dirt * .5), c, tuple(v * .74 for v in col) + (1,))
    if rust: c = k.mix(m('MULTIPLY', mapr(k, k.noise(1.3, 7, st, .74), .60, .72), rust), c, (.20, .075, .025, 1))
    k.base(c); k.link(m('ADD', rough, m('MULTIPLY', n, .16)), k.b.inputs["Roughness"]); _m[name] = haze(k).m; return _m[name]
def concrete():
    if 'conc' in _m: return _m['conc']
    k = M("conc", rough=.9); P = k.pos(); m = k.math; z = k.node("SeparateXYZ", {0: P}).outputs[2]; n = k.noise(.8, 6, k.scale(P, (1.5, 1.5, .25)), .68); c = k.mix(mapr(k, n, .35, .7), (.46, .45, .42, 1), (.27, .26, .24, 1)); w = mapr(k, m('ADD', z, m('MULTIPLY', k.noise(1.7, 4, P), 1.1)), 1.9, .9); c = k.mix(w, c, (.055, .065, .045, 1)); k.base(c); k.link(m('SUBTRACT', .9, m('MULTIPLY', w, .5)), k.b.inputs["Roughness"]); k.bump(k.noise(6., 5, P, .7), .3, .03); _m['conc'] = haze(k).m; return _m['conc']
class Bt(Batch):
    """primitive batch with structural members: beam = rectangular bar between two points (w sideways, h upright)."""
    def __init__(s, name, mat, col, smooth=False, sharp=40): super().__init__(name, mat, col, smooth, sharp)
    def beam(s, a, b, w, h, side=(0, 1, 0), h2=None):
        a, b = V3(*a), V3(*b); d = (b - a).normalized(); y = Vector(side); y = (y - d * y.dot(d)).normalized(); z = d.cross(y); h2 = h if h2 is None else h2; q = lambda p, e: [p + y * (i * w / 2) + z * (j * e / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return s.add(q(a, h) + q(b, h2), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def ibeam(s, a, b, w, h, side=(0, 1, 0), tf=.05, tw=.04):
        a, b = V3(*a), V3(*b); d = (b - a).normalized(); y = Vector(side); y = (y - d * y.dot(d)).normalized(); z = d.cross(y); [s.beam(a + z * o, b + z * o, w, tf, side) for o in (h / 2 - tf / 2, tf / 2 - h / 2)]; return s.beam(a, b, tw, h, side)
    def rail(s, P, h=1.05, r=.025, post=1.9):
        """hand rail along a polyline of deck points"""
        for a, b in zip(P, P[1:]):
            a, b = V3(*a), V3(*b); n = max(1, round((b - a).length / post)); [s.tube(a + V3(0, 0, q), b + V3(0, 0, q), r, n=5) for q in (h, h * .55)]; [s.tube(a.lerp(b, i / n), a.lerp(b, i / n) + V3(0, 0, h), r, n=5) for i in range(n + 1)]
        return s
def parent(objs, name, C):
    e = bpy.data.objects.new(name, None); C.objects.link(e); [setattr(o, 'parent', e) for o in objs]; return e
