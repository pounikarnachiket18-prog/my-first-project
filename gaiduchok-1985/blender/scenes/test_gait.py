"""Checks the walk: slip of the planted foot, sole height, both-feet-in-air frames. Contact sheet to renders/tmp/gait.png"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, people as P, town as T, s05_street as S
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = S.collection('x'); b = T.Batch(c, 'g'); b.quad(T.flat((.3, .3, .3)), (-9, -9, 0), (19, -9, 0), (19, 9, 0), (-9, 9, 0)); b.flush()
for kw in (dict(kind='coat', top='dgrey', hat='fedora', bag=('R', 'case', 'dbrown')), dict(kind='girl', weight=-.5, top='brown', hair='short03'), dict(kind='boy', weight=-.5, top='navy', bottom='navy')):
    p = P.person(c, kw['kind'], **kw); sh = next(o for o in c.objects if o.name.startswith(kw['kind'] + '_shoes')); lo = []; pl = []; last = {}
    for i in range(48):
        ph = i / 24; p.walk(ph); p.arm.location = (0, -p.stride() * ph, 0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = sh.evaluated_get(dg); me = e.to_mesh(); co = np.array([(e.matrix_world @ v.co)[:] for v in me.vertices]); e.to_mesh_clear(); lo.append(co[:, 2].min())
        for sd, o in (('L', 0), ('R', .5)):
            u = (ph + o) % 1; a = p.arm.matrix_world @ p.arm.pose.bones['foot.' + sd].head
            if .1 <= u <= .36: 
                if sd in last: pl.append(abs(a.y - last[sd]))
                last[sd] = a.y
            else: last.pop(sd, None)
    print(kw['kind'], 'stride %.2f m' % p.stride(), 'slip/frame max %.4f m' % max(pl), 'lowest sole min %.3f max %.3f' % (min(lo), max(lo)))
    p.arm.location = (0, 0, 0); p.arm.hide_render = True
    if kw['kind'] == 'coat': P0 = p
    else: [setattr(o, 'hide_render', True) for o in c.objects if o.parent == p.arm]
import math; from PIL import Image
S.light(sc, 40, 130); sheet = Image.new('RGB', (1600, 400))
P0.arm.rotation_euler.z = math.radians(90)
for i in range(8): P0.walk(i / 8, hold='R'); S.camera(sc, (0, -6, 1), (0, 0, .92), 60, 6, 0); S.render(sc, 'renders/tmp/g.png', 100, 8, 200, 400); sheet.paste(Image.open('renders/tmp/g.png').convert('RGB'), (i * 200, 0))
sheet.save('renders/tmp/gait.png')
