"""JUST KNOW IT signs that stand inside the scene: a plaque on the generator block and a board on the village bridge."""
import os, bpy, numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from common import *; from mesh import *
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'justknowit_badge_wide.png'); AR = 1032 / 480

def sign(name, c, w, M, frame=.035, depth=.05, posts=0.):
    """board facing -y, centre of its front at c"""
    h = w / AR; x, y, z = c; mb = MB(); mb.box((x, y + depth / 2 + .004, z), (w + 2 * frame, depth, h + 2 * frame), M['steel_dark'])
    for s in (-1, 1):
        if posts: mb.box((x + s * w * .36, y + depth + .05, z - posts / 2), (.12, .1, h + posts), M['steel_dark'])
        else:
            for q in (-1, 1): mb.cyl((x + s * (w / 2 - .05), y + .01, z + q * (h / 2 - .05)), (x + s * (w / 2 - .05), y - .014, z + q * (h / 2 - .05)), .022, M['bright'], 10)
    fr = mb.obj(name + '_frame'); V = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
    b = raw_mesh(name, V, [(0, 1, 2, 3)], None, False); u = b.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    m = Sh(name); col = m.n('ShaderNodeTexImage', {'Vector': m.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}, extension='EXTEND'); col.image = image(LOGO); c_ = col.outputs[0]
    glow = m.math('MULTIPLY', m.n('ShaderNodeObjectInfo').outputs['Color'], .55) if posts else None          # the bridge board is lit once the village has power
    s = m.n('ShaderNodeBsdfPrincipled', {'Base Color': c_, 'Roughness': .42, 'Specular IOR Level': .4, 'Emission Color': c_, 'Emission Strength': glow if posts else 0.}).outputs[0]
    b.data.materials.append(m.out(s)); return b, fr

class Signs:
    def __init__(s, M):
        g0 = WHEEL[0] + 1.75 + .85; s.gen = sign('sign_gen', (g0 + .95, WHEEL[1] - .85 - .055, 1.10), 1.62, M)
        y = -52 - 1.25 - .11 - .16; xb = float(xc(-52)); W = float(hw(-52)) + 4.2
        zt = float(terrain(xb + W, -52)) + .15 + .75
        s.br = sign('sign_bridge', (xb, y, zt + .75 + 1.05), 5.4, M, .09, .10, .45)
    def update(s, t):
        k3 = float(ss(51.5, 52.5, t)); k = float(ss(59.0, 59.8, t))
        for o in s.gen: o.hide_render = not 51.5 < t < 59; o.location.z = 5. * (1 - k3)
        for o in s.br: o.hide_render = t < 56.5; o.color = (k, k, k, 1)
    def outlines(s, sc, cam):
        """screen-space points (0..1, y down) of each visible sign"""
        bpy.context.view_layer.update(); out = []
        for g in (s.gen, s.br):
            if g[0].hide_render: continue
            P = [world_to_camera_view(sc, cam, o.matrix_world @ Vector(v)) for o in g for v in o.bound_box]
            if min(p.z for p in P) < .3: continue
            q = np.array([(p.x, 1 - p.y) for p in P]); lo, hi = q.min(0), q.max(0)
            if hi[0] > 0 and lo[0] < 1 and hi[1] > 0 and lo[1] < 1 and (hi[0] - lo[0]) * 1080 > 6: out.append(q)
        return out
