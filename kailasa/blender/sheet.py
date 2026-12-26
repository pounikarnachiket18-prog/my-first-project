"""look-development sheet of the people: sheet.py out.png [close]"""
import sys, os, math, time; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'village-dam', 'blender')]; os.environ.setdefault('DAM_FLOW', '/x')
from mesh import *; from materials import M; import human as H, people, sculpt as K
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; people.mats(); t = time.time(); s = Sh('st'); M['stone'] = s.out(s.bsdf((.36, .25, .17), .85), haze=False); s = Sh('gold'); M['gold'] = s.out(s.bsdf((.80, .48, .12), .28, 1.), haze=False)
R9 = sys.argv[2] if len(sys.argv) > 2 else ''
J = [(H.ravana(), -1.57)] if R9 == 'r' else [(H.mason(3), -.9)] if R9 == 'm' else [(H.queen(), -2.6)] if R9 == 'q' else [(H.mason(3), -.9), (H.mason(0, 1), -.9), (H.mason(3, 2, True), -.9), (H.carrier(1, 3), -1.2), (H.carrier(7, 1), -.5), (H.queen(), -2.6), (H.queen(), 2.7), (H.deity(0), -1.4), (H.deity(3), -1.4), (H.deity(2), -1.4)]
for i, (P, a) in enumerate(J): o = bpy.data.objects.new(f'o{i}', people.mesh(f'm{i}', P)); o.location = ((i % 5) * 1.45, 0, -(i // 5) * 2.35); o.rotation_euler = (0, 0, a); sc.collection.objects.link(o)
print('built', time.time() - t); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.8; l.color = (1, .9, .75); o = bpy.data.objects.new('s', l); o.rotation_euler = (.8, -.6, 0); sc.collection.objects.link(o)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 7.4; o = bpy.data.objects.new('c', c); o.location = (2.9, -40, -.1); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
if len(sys.argv) > 2: c.ortho_scale = 9.2 if R9 == 'r' else 1.25; o.location = dict(m=(.0, -40, 1.5), q=(-.05, -40, 1.35), r=(0, -40, 2.7))[R9]
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = (1600, 1040) if not R9 else (900, 900); sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
