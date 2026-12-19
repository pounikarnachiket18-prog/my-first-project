"""The cab on the Konkan line, approaching the Jadhav house (present day).
  6.1  dawn (blue hour): Nilesh's POV from the driver's seat; the couple stand at the courtyard edge, small,
       the doorway glowing behind them.
  9.5  first light: Nilesh at the controls seen from behind his right shoulder, the low sun through the
       windscreen rims his cheek and ear (face stays turned away).
usage: python3 shot_cab_konkan.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core, sky, cab, people  # noqa: E402
import scene_konkan_house as K  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "6.1"
out = args[1] if len(args) > 1 else "/tmp/cabk.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()
hx, hy = K.HOUSE
S_CAB = {"6.1": 403.0, "9.5": 375.0}[shot]          # 6.1: drawing level with the house; 9.5: ~37 m before it
path = K.make_path()
cam_guess = tuple(path.at(S_CAB - 1.0)[0][:2])
S = K.build(time_of_day="blue" if shot == "6.1" else "gold", cam_xy=cam_guess, with_train=False, door_open=0.85,
            diya_lit=True, stone_range=(S_CAB - 20, S_CAB + 160))
C = cab.build_cab(rain=False, lit=(shot != "9.5"))   # 9.5: only the sunrise lights the cab
cab.place(C["root"], path, S_CAB)
R = C["root"]
FLOOR = cab.FLOOR
CAB_YAW = math.degrees(R.rotation_euler[2])
W = lambda v: tuple(R.matrix_world @ Vector(v))  # noqa: E731


def surface_z(x, y, top=50.0):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(12):
        hit, loc, nrm, idx, ob, _m = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            return 0.0
        if "fog" in ob.name.lower() or ob.display_type in ("BOUNDS", "WIRE") or ob.name.startswith(("cab", "CAB")):
            o = loc + Vector((0, 0, -0.001))
            continue
        return loc.z
    return 0.0


if shot == "6.1":
    # the couple at the edge of the courtyard, facing the line, waiting for the horns
    for who, dx, dy, yaw, spec, cane in (
            ("vatsalabai", 0.4, -12.6, -8, people.preset("stand", extra={"head": [("rot", "Z", 8)]}), False),
            ("ganpatrao", -0.42, -12.4, 6, people.preset("stoop"), True)):
        x, y = hx + dx, hy + dy
        people.person(who, loc=(x, y, surface_z(x, y)), yaw=yaw, pose_spec=spec, with_cane=cane)
    # Nilesh has leaned to the open side window: POV out of the left window, the cab wall framing it
    eye = Vector(W((8.5, 1.05, FLOOR + 1.36)))
    tgt = Vector((hx + 0.0, hy - 11.5, eye.z - 1.2))
    core.camera(loc=tuple(eye), target=tuple(tgt), lens=44, fstop=4.0)
    bpy.context.scene.camera.data.dof.focus_distance = (tgt - eye).length
    for g in [o for o in bpy.data.objects if o.name.startswith("cab_sideglass")]:
        g.hide_render = True          # window slid open
elif shot == "9.5":
    # sun low ahead and a little left of the line: first light comes in through the driver's windscreen
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        bpy.data.objects.remove(o)
    sky.gold(elev=11, azimuth=CAB_YAW + 28, sun_energy=3.6)
    sx, sy, sz = C["seats"]["driver"]
    ex = {"spine04": [("rot", "X", 8)], "spine02": [("rot", "X", 4)], "head": [("rot", "X", -6), ("rot", "Z", 10)]}
    spec = people.preset("sit_bench", curl_L=0.35, curl_R=0.45, extra=ex)
    horn = C["horn"]
    bpy.context.view_layer.update()
    hk = bpy.data.objects["horn_knob"].matrix_world.translation
    WD = lambda v: tuple(R.matrix_world.to_3x3() @ Vector(v))  # noqa: E731
    P = people.person("nilesh", loc=W((8.52, sy, 0)), yaw=CAB_YAW + 90, pose_spec=spec,
                      seat=R.matrix_world.translation.z + sz,
                      ik=[("L", tuple(hk + Vector((0, 0, 0.025))), WD((-0.4, 0.7, -0.5)), WD((0.5, 0.15, -0.85)),
                           {"palm": WD((0.0, 0.0, -1.0)), "palm_axis": (0, 0, -1)})])
    head = P["rig"].matrix_world @ P["rig"].pose.bones["head"].head
    cam = Vector(W((7.92, 0.05, FLOOR + 1.47)))
    tgt = Vector(W((9.9, 0.98, FLOOR + 1.3)))
    core.camera(loc=tuple(cam), target=tuple(tgt), lens=38, fstop=2.0)
    # warm sun spill through the left windscreen onto his cheek and ear
    ld = bpy.data.lights.new("sun_spill", "AREA")
    ld.energy, ld.size, ld.color = 14.0, 0.5, (1.0, 0.66, 0.38)
    lo = bpy.data.objects.new("sun_spill", ld)
    core.link(lo)
    lo.location = W((9.45, 1.0, FLOOR + 1.6))
    core.look_at(lo, tuple(head))
    bpy.context.scene.camera.data.dof.focus_distance = (head - cam).length
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
