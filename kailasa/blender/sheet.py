"""look-development sheet of the sculptures: sheet.py out.png"""
import sys, os, math; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'village-dam', 'blender')]; os.environ.setdefault('DAM_FLOW', '/x')
from mesh import *; import sculpt as K
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; s = Sh('p'); s.out(s.bsdf(s.attr('col', 'Color'), .7), haze=False)
J = [(K.elephant(), .05, 1.), (K.lion(), .03, 1.4), (K.nandi(), .035, 1.1), (K.deity(0), .015, 1.8), (K.deity(2), .015, 1.8), (K.deity(3), .015, 1.8), (K.ravana(), .035, .6), (K.mason(3), .012, 1.9), (K.mason(7, 1, True), .012, 1.9), (K.carrier(1), .012, 1.6), (K.carrier(7, 2), .012, 1.6), (K.queen(), .008, 1.9)]
for i, (c, h, k) in enumerate(J):
    V, F, C = c.mesh(h); a = -.75 if i < 11 else 2.5; R = K.rot('z', a - math.pi / 2 + .5 if i != 6 else -math.pi / 2 + .3); x, z = (i % 4) * 5.2, -(i // 4) * 4.2; raw_mesh(f'o{i}', (V * k) @ R.T + (x, 0, z), F, s.mat, True, {'col': (C, 'FLOAT_COLOR')})
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.5; o = bpy.data.objects.new('s', l); o.rotation_euler = (.8, -.5, 0); sc.collection.objects.link(o)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 21; o = bpy.data.objects.new('c', c); o.location = (7.8, -40, -2.2); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1500, 950; sc.cycles.samples = 12; sc.cycles.use_denoising = True; r.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
