"""Henry in a South Indian home look: half-sleeve cotton shirt, bare feet, thick moustache, vibhuti lines with a kumkum dot.
The lungi is draped per pose by blender/henry_act.py."""
import numpy as np, math
from mathutils import Vector
from . import materials as M
from .characters import *
from .cast import ARTHUR, arthur_groom, _rco
def past_sleeve(C, J, armw, k=.60):
    out = np.zeros(len(C), bool)
    for s in 'lr': a, b = J[f'joint-{s}-shoulder'], J[f'joint-{s}-elbow']; L = np.linalg.norm(b - a); out |= ((C - a) @ ((b - a) / L) > L * k) & (armw > .5) & (np.sign(C[:, 0]) == np.sign(b[0]))
    return out
def hide(C, J, armw): z = C[:, 2]; return (z < J['joint-neck'][2] - .035) & ~past_sleeve(C, J, armw, .42) & (z > .52)
def wardrobe(ctx):
    J, C, N, armw, hipz, neck, sp = (ctx[k] for k in ('J', 'C', 'N', 'armw', 'hipz', 'neck', 'sp')); z = C[:, 2]; past = past_sleeve(C, J, armw); a, b = J['joint-l-shoulder'], J['joint-l-elbow']; ax = (b - a) / np.linalg.norm(b - a)
    sh = M.cloth(N + '_shirt', sp['c_shirt'], 'plain', rough=.85, sheen=.15); nt = sh.node_tree; L = nt.links; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(M.attr(nt, 'rco').outputs['Vector'], s.inputs[0])
    def m(op, a, b=0., c=None):
        n = M.N(nt, 'ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b) + ((c,) if c is not None else ())): L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    ax_ = m('ABSOLUTE', s.outputs[0]); fr = m('LESS_THAN', s.outputs[1], -.02); pl = m('MULTIPLY', m('LESS_THAN', ax_, .017), fr); dz = m('SUBTRACT', m('FRACT', m('MULTIPLY', s.outputs[2], 1 / .095)), .5); bd = m('SQRT', m('ADD', m('MULTIPLY', ax_, ax_), m('POWER', m('MULTIPLY', dz, .095), 2.))); bt = m('MULTIPLY', m('LESS_THAN', bd, .0065), fr)
    px = m('SUBTRACT', s.outputs[0], .098); pz = m('SUBTRACT', s.outputs[2], neck[2] - .235); pk = m('MULTIPLY', m('MULTIPLY', m('LESS_THAN', m('ABSOLUTE', px), .046), m('LESS_THAN', m('ABSOLUTE', pz), .052)), fr)
    old = bs.inputs['Base Color'].links[0].from_socket; L.new(M.mix(nt, old, M.srgb('#8a6b48'), bt), bs.inputs['Base Color']); hh = m('ADD', m('ADD', pl, pk), bt); L.new(M.bump(nt, hh, .9, .0035, bs.inputs['Normal'].links[0].from_socket), bs.inputs['Normal'])
    M.stitched_logo(sh, .098, neck[2] - .230, .080)      # white logo would vanish on white: print it red
    for n in nt.nodes:
        if n.type == 'MIX' and any(abs(n.inputs[7].default_value[0] - M.srgb('#f2ead6')[0]) < 1e-4 for _ in (0,)): n.inputs[7].default_value = (.55, .004, .010, 1)
    def nk(c): return (0, 0, 1) if c.z > neck[2] - .12 and abs(c.x) < .03 else None
    def hem(c): return (0, 0, -1) if c.z < hipz + .14 and abs(c.x) < .03 else None
    def cuff(c):
        if abs(c.x) < .15: return None
        d = Vector(ax); d.x *= math.copysign(1, c.x); return d
    def shape(c):
        c = c.copy(); w = np.exp(-((c[:, 2] - hipz - .19) / .05) ** 2) * (np.abs(c[:, 0]) < .3); c[:, 0] *= 1 + .07 * w; c[:, 1] = c[:, 1] * (1 + .09 * w)
        for q in (1, -1):      # roomy sleeves
            A = np.array(a) * [q, 1, 1]; d = ax * [q, 1, 1]; r = c - A; t = r @ d; m_ = (c[:, 0] * q > .16) & (t > .02); rad = r - t[:, None] * d; c[m_] += (rad * (.30 * smoothstep(.02, .16, t))[:, None])[m_]
        return c
    garment(ctx, 'shirt', (z > hipz + .03) & (z < neck[2] + .002) & ~past, .011, [sh, sh], smooth=7, fold=.0085, foldfreq=(6, 6, 13), seed=4, thick=.003, shape=shape, trims=[(nk, [(-.004, .008), (-.003, .016), (.005, .005), (.009, -.012), (.008, -.016)], 1), (hem, [(0, .010), (0, .008)], 1), (cuff, [(0, .008), (0, .008)], 1)])
    _rco(ctx)
def groom(ctx): arthur_groom(ctx)
SOUTH = {**ARTHUR, 'name': 'HenrySouth', 'macro': {**ARTHUR['macro'], 'age': .72}, 'skin': '#99623f', 'blush': '#8e4030', 'blush_amt': .55, 'lip': '#7c443a', 'iris': '#3a2212', 'scalp': '#2c1b12', 'hair': '#0d0a08', 'hair_tip': '#1d1511', 'beard': '#0d0a08', 'beard_tip': '#1a1310', 'grey': .05, 'beard_len': .42, 'mous': 2.0, 'tilak': 1,
    'c_shirt': '#f1ede2', 'hide': hide, 'wardrobe': wardrobe, 'groom': groom}
