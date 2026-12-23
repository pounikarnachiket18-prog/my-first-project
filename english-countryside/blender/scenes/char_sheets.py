"""Character bible sheets. usage: char_sheets.py WHO out.png [samples]  -> one 1920x1080 sheet: 4 views + 4 expressions"""
import sys, os, bpy, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mathutils import Vector
from lib import cast, characters as ch, anim as an, sets as S, materials as M
who, out = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; A = ch.build(getattr(cast, who)); rig = A["rig"]; kb = A["body"].data.shape_keys.key_blocks; P = an.Pose(rig)
EXP = dict(calm={"mouth-corner-puller": .5}, joy={"mouth-corner-puller": 1., "mouth-part-later": .5, "eye-left-slit": .35, "eye-right-slit": .35, "eyebrows-left-up": .4, "eyebrows-right-up": .4}, grief={"eyebrows-left-inner-up": 1., "eyebrows-right-inner-up": 1., "mouth-depression": .8, "eyebrows-left-down": .25, "eyebrows-right-down": .25, "eye-left-slit": .3, "eye-right-slit": .3}, wonder={"eyebrows-left-up": 1., "eyebrows-right-up": 1., "eye-left-opened-up": .8, "eye-right-opened-up": .8, "mouth-open": .3})
def pose(yaw=0): P.reset(); P.move('root', (0, 0, -.006)); [an.rest_arm(P, x, fwd=.03, out=.07, bend=.18, curl=15) for x in "LR"]; [(P.ik("upperleg01."+x, "lowerleg01."+x, "foot."+x, Vector((P.rest["foot."+x].to_translation().x*.66, *P.rest["foot."+x].to_translation()[1:])), (0, -1, 0)), P.orient("foot."+x, __import__("mathutils").Quaternion((0, 0, 1), .10 if x == "L" else -.10))) for x in "LR"]; P.key(1); s.frame_set(1); rig.rotation_euler[2] = math.radians(yaw); bpy.context.view_layer.update()
for n, loc, sz, pw, col in (("key", (-2.4, -3.4, 3.2), 1.8, 260, (1, .90, .78)), ("fill", (3, -3, 1.6), 3, 70, (.82, .9, 1)), ("rim", (1.8, 2.6, 2.9), 1.2, 300, (1, .86, .66))):
    l = bpy.data.lights.new(n, 'AREA'); l.size = sz; l.energy = pw; l.color = col; o = S.link(bpy.data.objects.new(n, l)); o.location = loc; o.rotation_euler = (Vector((0, 0, 1.1))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=60); f = bpy.context.object; f.data.materials.append(M.simple("floor", M.srgb("#b9bfa6"), 1)); w = bpy.data.worlds.new("w"); s.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (*M.srgb("#cdd2bd"), 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
tmp = out[:-4]; tiles = []; ez = A["J"]["joint-l-eye"][2]
for k in kb[1:]: k.value = EXP['calm'].get(k.name, 0)
views = os.environ.get('VIEWS'); full = not views
for i, yaw in enumerate((0, 38, 90, 180)):
    pose(yaw); c = S.camera((0, -6.2, 1.02), (0, 0, .97), 104); S.render(330, 1080, spp, f"{tmp}_v{i}.png"); bpy.ops.render.render(write_still=True); tiles.append(f"{tmp}_v{i}.png")
for i, (n, e) in enumerate(EXP.items() if full else ()):
    for k in kb[1:]: k.value = e.get(k.name, 0)
    pose(24); c = S.camera((0, -1.75, ez+.01), (0, 0, ez-.015), 86); S.render(300, 540, spp, f"{tmp}_e{i}.png"); bpy.ops.render.render(write_still=True); tiles.append(f"{tmp}_e{i}.png")
import numpy as np
from PIL import Image
sh = Image.new("RGB", (1920, 1080), (205, 210, 189)); [sh.paste(Image.open(t).convert("RGB"), (i*330, 0)) for i, t in enumerate(tiles[:4])]; [sh.paste(Image.open(t).convert("RGB"), (1320+300*(i % 2), 540*(i//2))) for i, t in enumerate(tiles[4:])]; sh.save(out); [os.remove(t) for t in tiles]
