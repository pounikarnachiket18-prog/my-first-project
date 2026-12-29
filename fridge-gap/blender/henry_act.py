"""Henry on set: load him, pose him, give him a face. Rig space: he faces -y, metres."""
import bpy, os, sys, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../henry')
from lib import anim as an
SC = .93
class Henry:
    def __init__(s, loc, rz=0.):
        with bpy.data.libraries.load(os.environ['DAM_ASSETS'] + '/henry.blend') as (a, b): b.collections = ['HENRY']
        c = b.collections[0]; bpy.context.scene.collection.children.link(c); s.objs = list(c.all_objects); s.rig = next(o for o in s.objs if o.type == 'ARMATURE'); s.body = next(o for o in s.objs if o.name.endswith('_body')); s.kb = s.body.data.shape_keys.key_blocks; s.rig.hide_render = True
        s.mw = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(SC, 4); s.rig.matrix_world = s.mw; s.P = an.Pose(s.rig)
    def face(s, **k):
        for b in s.kb[1:]: b.value = 0
        for n, v in k.items():
            n = n.replace('_', '-')
            for q in ([n.replace('BOTH', 'left'), n.replace('BOTH', 'right')] if 'BOTH' in n else [n]): s.kb[q].value = v
    def done(s, f=1): s.P.key(f); bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
    def w(s, p): return s.mw @ Vector(p)
    def r(s, p): return s.mw.inverted() @ Vector(p)
    def flush(s, amt, col=(.62, .05, .03)):
        """blood rushing to the face"""
        for m in s.body.data.materials:
            if m and 'skin' in m.name:
                for n in m.node_tree.nodes:
                    if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - .55) < .001 and any('blush' == getattr(l.from_node, 'attribute_name', '') for l in n.inputs[0].links): n.inputs[1].default_value = amt
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); old = b.inputs['Base Color'].links[0].from_socket; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = min(.5, amt * .22); mx.inputs[7].default_value = (*col, 1); m.node_tree.links.new(old, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30
    def skin_hits(s, pts, d=(0, 1, 0)):
        """rays in rig space on to his posed skin -> world point, normal"""
        dg = bpy.context.evaluated_depsgraph_get(); o = s.body.evaluated_get(dg); inv = o.matrix_world.inverted(); out = []
        for p in pts:
            a = inv @ s.w(p); v = (inv.to_3x3() @ (s.mw.to_3x3() @ Vector(d))).normalized(); ok, q, n, _ = o.ray_cast(a, v)
            if ok: out.append((o.matrix_world @ q, (o.matrix_world.to_3x3() @ n).normalized()))
        return out
def push(h, hands_y, zc=1.28, eff=1.):
    """leaning hard into something at rig y = hands_y"""
    P = h.P; P.reset(); r = P.rest; P.move('root', (0, -.10, -.115)); P.rot('root', x=14)
    for n, w in (('spine05', .2), ('spine04', .25), ('spine03', .25), ('spine02', .2), ('spine01', .1)): P.rot(n, x=15 * w)
    for S, y, x, pt in (('L', -.26, .13, 0), ('R', .50, -.12, 34)):
        a = r['foot.' + S].to_translation(); P.ik('upperleg01.' + S, 'lowerleg01.' + S, 'foot.' + S, Vector((x, a.y + y, a.z + (.075 if pt else 0))), (x * .4, -1, .1)); P.orient('foot.' + S, Matrix.Rotation(math.radians(pt), 3, 'X').to_quaternion())
        if pt: [P.rot(f'toe{k}-1.{S}', x=-pt * .8) for k in range(1, 6)]
    for S in 'LR': sg = 1 if S == 'L' else -1; an.hand(P, S, (sg * .21, hands_y + .035, zc), pole=(sg * 1., .25, -.75), point=(-sg * .12, -.08, 1), normal=(0, -1, 0), curl=6, thumb=4, shrug=9)
    an.head_look(P, pitch=-18, yaw=-30, roll=4, eyes=(-6, 0)); h.done()
def worry(h, seat=.50):
    """sat at the table: one hand on his forehead, the other holding out money"""
    P = h.P; P.reset(); an.sit(P, seat=seat, hands=False, lean=7); an.head_look(P, pitch=-3, yaw=-3, roll=-6, eyes=(4, 9)); e = (P.head('eye.L') + P.head('eye.R')) / 2
    an.hand(P, 'R', e + Vector((-.185, -.085, -.035)), pole=(-1, -.2, -.9), point=(.72, .05, .55), normal=(.25, 1, -.1), curl=16, thumb=10, shrug=10)
    an.hand(P, 'L', (.31, -.44, seat + .43), pole=(1, .5, -.6), point=(-.12, -.95, -.15), normal=(-.3, .1, -1), curl=34, thumb=26, shrug=4); h.done(); return e
