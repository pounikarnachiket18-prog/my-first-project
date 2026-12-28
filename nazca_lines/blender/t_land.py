"""still of a place. usage: t_land.py <place> <view> out.png w h spp"""
import sys, importlib
place, view, out = sys.argv[1:4]; w, h, spp = [int(v) for v in sys.argv[4:7]]
from land import *
from craft import softdisc
import jungle
T0 = time.time(); reset(); mod = importlib.import_module(place); V = mod.VIEWS[view]; C = coll("W"); setup_render(w, h, spp, V.get("expo", .55), 4); sky(math.radians(V.get("rot", 110)) if False else V.get("rot", 110), 1., *V["sun"]); mod.build(C, V["cam"]); print("built", round(time.time() - T0, 1), flush=True)
if V.get("plane"):
    p, yaw, pitch, bank = V["plane"]; Cp, root = build(); bpy.data.objects["BI_blades"].hide_render = True; softdisc(bpy.data.objects["BI_disc"]); root.location = p; root.rotation_quaternion = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-pitch, 3, 'Y') @ Matrix.Rotation(-bank, 3, 'X')).to_quaternion()
    with bpy.data.libraries.load(NAZ + "/assets/gen/aviator.blend") as (a, b): b.collections = a.collections
    col = b.collections[0]; Cp.children.link(col); man = next(o for o in col.objects if o.type == 'MESH' and o.name.startswith("AVIATOR")); man.parent = root; man.location = SEAT; man.rotation_euler = (0, 0, math.pi / 2); [setattr(o, 'hide_render', True) for o in col.objects if o.type == 'MESH' and o is not man]
look_cam(*V["cam"]); still(out); print("done", round(time.time() - T0, 1))
