"""closing shot: the plane flies round the Just KnowIt mark in the desert. usage: orbit.py out_dir w h spp first last step [frames]"""
import sys
out = sys.argv[1]; w, h, spp, a, b, st = [int(v) for v in sys.argv[2:8]]; N = int(sys.argv[8]) if len(sys.argv) > 8 else 210
from land import *
from craft import softdisc
import pampa, glyphs
reset(); C = coll("W"); setup_render(w, h, spp, .50, 4); sky(40, 1., 27, 235, 11.); pampa.ONLY = ("mark",); pampa.build(C, None); sc = bpy.context.scene; sc.render.use_persistent_data = True
Cp, root = build(); bpy.data.objects["BI_blades"].hide_render = True; softdisc(bpy.data.objects["BI_disc"])
with bpy.data.libraries.load(NAZ + "/assets/gen/aviator.blend") as (f, t): t.collections = f.collections
col = t.collections[0]; Cp.children.link(col); man = next(o for o in col.objects if o.type == 'MESH' and o.name.startswith("AVIATOR")); man.parent = root; man.location = SEAT; man.rotation_euler = (0, 0, math.pi / 2); [setattr(o, 'hide_render', True) for o in col.objects if o.type == 'MESH' and o is not man]
c = Vector((*(glyphs.centre(glyphs.FIG["mark"][0]) + [0, pampa.OY]), 0)); SC = 2.6; root.scale = (SC,) * 3; root.rotation_mode = 'QUATERNION'
def path(u): th = math.radians(165 - 455 * u); return c + Vector((57 * math.cos(th), 78 * math.sin(th) + 4, 33 + 5 * math.sin(6.28 * u)))
def pose(f):
    u = f / (N - 1); root.location = path(u); v = path(u + .002) - path(u - .002); root.rotation_quaternion = (Matrix.Rotation(math.atan2(v.y, v.x), 3, 'Z') @ Matrix.Rotation(-math.atan2(v.z, v.xy.length), 3, 'Y') @ Matrix.Rotation(math.radians(35 + 2.5 * math.sin(9 * u)), 3, 'X')).to_quaternion()
    e = u * u * (3 - 2 * u); az = math.radians(-100 + 14 * e); el = math.radians(36 + 21 * e); d = 205 + 62 * e; look_cam(c + Vector((d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), d * math.sin(el))), c + Vector((0, 6 - 2 * e, 6)), 66)
os.makedirs(out, exist_ok=True)
for f in range(a, b, st): pose(f); still(f"{out}/{f:04d}.png")
