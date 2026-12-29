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
        Henry.last = s; s.mw = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(SC, 4); s.rig.matrix_world = s.mw; s.P = an.Pose(s.rig)
    def face(s, **k):
        for b in s.kb[1:]: b.value = 0
        for n, v in k.items():
            n = n.replace('_', '-')
            for q in ([n.replace('BOTH', 'left'), n.replace('BOTH', 'right')] if 'BOTH' in n else [n]): s.kb[q].value = v
    def done(s, f=1): s.P.key(f); bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); lungi(s)
    def w(s, p): return s.mw @ Vector(p)
    def r(s, p): return s.mw.inverted() @ Vector(p)
    def flush(s, amt, col=(.62, .05, .03)):
        """blood rushing to the face"""
        for m in s.body.data.materials:
            if m and 'skin' in m.name:
                for n in m.node_tree.nodes:
                    if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - .55) < .001 and any('blush' == getattr(l.from_node, 'attribute_name', '') for l in n.inputs[0].links): n.inputs[1].default_value = amt
                b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); old = b.inputs['Base Color'].links[0].from_socket; mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = min(.5, amt * .10); mx.inputs[7].default_value = (*col, 1); m.node_tree.links.new(old, mx.inputs[6]); m.node_tree.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30
    def skin_hits(s, pts, d=(0, 1, 0)):
        """rays in rig space on to his posed skin -> world point, normal"""
        dg = bpy.context.evaluated_depsgraph_get(); o = s.body.evaluated_get(dg); inv = o.matrix_world.inverted(); out = []
        for p in pts:
            a = inv @ s.w(p); v = (inv.to_3x3() @ (s.mw.to_3x3() @ Vector(d))).normalized(); ok, q, n, _ = o.ray_cast(a, v)
            if ok: out.append((o.matrix_world @ q, (o.matrix_world.to_3x3() @ n).normalized()))
        return out
def s_objs(h): return h.objs
def lungi(h, na=200, nz=64, bottom=.15):
    """checked cotton lungi draped round the posed legs: every ring is the hull of what it hangs from"""
    P = h.P; ball = []; H_ = lambda b: np.array(P.head(b)); hl, hr = H_('upperleg01.L'), H_('upperleg01.R'); hc = (hl + hr) / 2
    for S in 'LR':
        for a, b, r0, r1 in (('upperleg01.', 'lowerleg01.', .112, .082), ('lowerleg01.', 'foot.', .080, .062)): A, B = H_(a + S), H_(b + S); ball += [(*(A + (B - A) * t), r0 + (r1 - r0) * t) for t in np.linspace(0, 1, 22)]
    up = np.array(P.head('spine04')) - hc; up /= np.linalg.norm(up); so = next(o for o in s_objs(h) if o.name.endswith('_shirt')).evaluated_get(bpy.context.evaluated_depsgraph_get()); co = np.zeros(len(so.data.vertices) * 3); so.data.vertices.foreach_get('co', co); m = np.array(h.mw.inverted() @ so.matrix_world); sv = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; k = (sv - hc) @ up; sv = sv[(k < .17) & (k > -.12) & (np.abs(sv[:, 0] - hc[0]) < .24)]      # the shirt he tucks in
    ball = np.array(ball + [(*p, .005) for p in sv[::3]]); WH = .10; th = np.linspace(0, math.tau, na, endpoint=False); V = np.zeros((nz, na, 3)); sup = np.zeros((nz, na)); tt = np.linspace(0, 1, nz); c0 = hc + up * WH; bz = bottom / SC; FR = []; ez = np.array([0, 0, 1.])
    for i, t in enumerate(tt):      # the cut planes start square to his waist and end level with the floor
        q = min(1, t / .42); q = q * q * (3 - 2 * q); n = up * (1 - q) + ez * q; n /= np.linalg.norm(n); c = c0 + np.array([hc[0] - c0[0], hc[1] - c0[1], 0]) * min(1, t / .16) + np.array([0, 0, (bz - c0[2]) * t]); e1 = np.array([1., 0, 0]); e1 -= n * (e1 @ n); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); D = np.sin(th)[:, None] * e1 - np.cos(th)[:, None] * e2; T = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2; FR.append((c, D, T)); rel = ball[:, :3] - c; dz = rel @ n; Q = rel @ D.T; r = ball[:, 3]; ok = dz > -r
        rr = np.where(np.abs(dz) < r, np.sqrt(np.maximum(r * r - dz * dz, 0)), 0); rr = np.where(dz > 0, np.maximum(np.where(dz < r, rr, -9), r - (.10 + .9 * (1 - q)) * dz), rr); sup[i] = (Q + rr[:, None])[ok].max(0)
    for _ in range(5): sup[1:-1] = (sup[:-2] + 2 * sup[1:-1] + sup[2:]) / 4
    for _ in range(3): sup = (np.roll(sup, 1, 1) + 2 * sup + np.roll(sup, -1, 1)) / 4
    ds = (np.roll(sup, -1, 1) - np.roll(sup, 1, 1)) / (2 * math.tau / na); t = np.linspace(0, 1, nz)[:, None]
    fl = .004 + .008 * np.exp(-((t - .03) / .02) ** 2) + t ** 1.2 * (.012 * np.sin(th * 9 + 1.3 * np.sin(th * 2)) + .007 * np.sin(th * 17 + 2)) + .009 * np.where((th > .12) & (th < 2.2), 1, 0) * np.clip((2.2 - th) / 2, 0, 1); V = np.stack([FR[i][0] + (sup + fl)[i][:, None] * FR[i][1] + ds[i][:, None] * FR[i][2] for i in range(nz)]); V[..., 2] -= .012 * t * np.sin(th * 2 + .6)
    V = np.concatenate([V, V[:, :1]], 1); mw = np.array(h.mw); W = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; old = bpy.data.objects.get('lungi')
    if old: old.data.vertices.foreach_set('co', W.astype(np.float32).ravel()); old.data.update(); return old
    from mesh import Sh, raw_mesh, grid_faces, image
    s = Sh('lungi'); x = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}); x.image = image(HERE + '/../assets/art/lungi.png'); m = s.out(s.n('ShaderNodeBsdfPrincipled', {'Base Color': x.outputs[0], 'Roughness': .85, 'Sheen Weight': .2, 'Normal': s.bump(s.noise(s.objco(), 700, 2), .2, .001)}).outputs[0], haze=False)
    o = raw_mesh('lungi', W, grid_faces(nz, na + 1), m); li = np.zeros(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li); R_ = V.reshape(nz, na + 1, 3); sl = np.linalg.norm(np.diff(R_[..., :2], axis=1), axis=2); cu = np.concatenate([np.zeros((nz, 1)), np.cumsum(sl, 1)], 1); cu = cu / 1.9; g = np.stack([cu.ravel(), np.repeat(np.linspace(1, 0, nz), na + 1)], 1); o.data.uv_layers.new(name='uv').data.foreach_set('uv', g[li].astype(np.float32).ravel()); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .003; return o
def push(h, hands_y, zc=1.28, eff=1., s=0., step=0., lift=0., pitch=-18, yaw=-30, br=0.):
    """leaning hard into something at rig y = hands_y"""
    P = h.P; P.reset(); r = P.rest; P.move('root', (0, -.10 - s * .92, -.115 - .02 * br)); P.rot('root', x=14 + 2.5 * br)
    for n, w in (('spine05', .2), ('spine04', .25), ('spine03', .25), ('spine02', .2), ('spine01', .1)): P.rot(n, x=15 * w)
    for S, y, x, pt in (('L', -.26, .13, 0), ('R', .50, -.12, 34)):
        a = r['foot.' + S].to_translation(); P.ik('upperleg01.' + S, 'lowerleg01.' + S, 'foot.' + S, Vector((x, a.y + y - (step if pt else 0), a.z + (.075 + lift if pt else 0))), (x * .4, -1, .1)); P.orient('foot.' + S, Matrix.Rotation(math.radians(pt), 3, 'X').to_quaternion())
        if pt: [P.rot(f'toe{k}-1.{S}', x=-pt * .8) for k in range(1, 6)]
    for S in 'LR': sg = 1 if S == 'L' else -1; an.hand(P, S, (sg * .21, hands_y + .035 - s, zc), pole=(sg * 1., .25, -.75), point=(-sg * .12, -.08, 1), normal=(0, -1, 0), curl=6, thumb=4, shrug=9)
    an.head_look(P, pitch=pitch, yaw=yaw, roll=4 + 3 * br, eyes=(-6, 0)); h.done()
def worry(h, seat=.50, wipe=0., shake=0., br=0., nod=0.):
    """sat at the table: one hand on his forehead, the other holding out money"""
    P = h.P; P.reset(); an.sit(P, seat=seat, hands=False, lean=7, breath=br); an.head_look(P, pitch=-3 + nod, yaw=-3 + shake, roll=-6, eyes=(4 - shake, 9 - nod)); e = (P.head('eye.L') + P.head('eye.R')) / 2
    an.hand(P, 'R', e + Vector((-.185 + .045 * wipe, -.085 - .012 * wipe, -.035 + .012 * wipe)), pole=(-1, -.2, -.9), point=(.72, .05, .55), normal=(.25, 1, -.1), curl=16, thumb=10, shrug=10)
    an.hand(P, 'L', (.31, -.44, seat + .43), pole=(1, .5, -.6), point=(-.12, -.95, -.15), normal=(-.3, .1, -1), curl=34, thumb=26, shrug=4); h.done(); return e
