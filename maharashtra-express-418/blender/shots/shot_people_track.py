"""Track at night near milestone 418 with Aditya: 4.2 (walks the track in mist, torch, back view), 4.3 (torch POV on 418).
usage: python3 shot_people_track.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core, people  # noqa: E402
import scene_konkan_house as K  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "4.2"
out = args[1] if len(args) > 1 else "/tmp/tr.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)


def surface_z(x, y, top=50.0):
    """Highest surface under (x, y): ballast, sleepers, terrain."""
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(12):
        hit, loc, nrm, idx, ob, _m = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            break
        mats = [m for m in ob.data.materials] if getattr(ob, "data", None) is not None and hasattr(ob.data, "materials") else []
        volume = any(m and m.node_tree and any(n.type == "PRINCIPLED_VOLUME" or n.type == "VOLUME_SCATTER"
                                                 for n in m.node_tree.nodes) for m in mats)
        if volume or "fog" in ob.name.lower() or ob.display_type in ("BOUNDS", "WIRE"):
            o = loc + Vector((0, 0, -0.001))
            continue
        return loc.z
    return core.ground_z(x, y) or 0.0

t0 = time.time()
mx, my = K.milestone_xy()
if shot == "4.2":
    ax, ay = mx - 9.0, 2.05       # on the cess beside the ballast, walking toward the stone (+X)
    cxy = (ax - 2.6, ay + 0.45)
    S = K.build(time_of_day="night", cam_xy=cxy, with_train=False, diya_lit=True, door_open=0.0)
    gz = surface_z(ax, ay)
    a = people.person("aditya", loc=(ax, ay, gz), yaw=92, pose_spec=people.preset("walk", phase=0.2, torch=True))
    people.torch(a["rig"], a["coll"], "R", on=True, energy=160.0)
    cz = (core.ground_z(*cxy) or gz) + 1.55
    core.camera(loc=(cxy[0], cxy[1], cz), target=(ax + 6.0, ay - 0.6, gz + 0.9), lens=32, fstop=4.0)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
