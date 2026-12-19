"""Running room (crew rest room) at the depot.
  6.4  top-down: Nilesh, Prakash and Sameer at a wooden table, right hands stacked in the middle.
       The fourth side is empty: a pushed-in chair and an untouched glass of chai (Madhav's place).
usage: python3 shot_room.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, konkan, people  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "6.4"
out = args[1] if len(args) > 1 else "/tmp/room.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()
coll = core.collection("ROOM")
TH = 0.76            # table top height
TX, TY = 0.8, 1.3    # table size


def box(name, c, s, mat, bevel=0.0):
    o = core.prim("cube", name, loc=c, scale=(s[0] / 2, s[1] / 2, s[2] / 2), mat=mat, coll=coll)
    if bevel:
        core.bevel(o, bevel, 2, 40)
    return o


# ---- room: red-oxide floor, lime-washed walls with a dado band
floor_m = core.simple("red_oxide_floor", (0.2, 0.055, 0.035), 0.42, coat=0.15)
wall_m = core.simple("limewash_wall", (0.55, 0.57, 0.52), 0.85)
dado_m = core.simple("dado_green", (0.08, 0.16, 0.12), 0.6)
box("floor", (0, 0, -0.02), (5.0, 6.0, 0.04), floor_m)
for sx, sy, w, d in ((2.5, 0, 0.1, 6.0), (-2.5, 0, 0.1, 6.0), (0, 3.0, 5.0, 0.1), (0, -3.0, 5.0, 0.1)):
    box(f"wall_{sx}_{sy}", (sx, sy, 1.5), (w, d, 3.0), wall_m)
    box(f"dado_{sx}_{sy}", (sx * 0.995, sy * 0.995, 0.6), (max(w, 0.02), max(d, 0.02), 1.2), dado_m)
box("ceiling", (0, 0, 3.02), (5.0, 6.0, 0.04), wall_m)

# ---- table and the empty chair
wood = konkan.wood_mat("table_teak", base=(0.12, 0.055, 0.022), dark=(0.045, 0.02, 0.01), grain_scale=(1.0, 18.0, 1.0))
box("table_top", (0, 0, TH - 0.018), (TX, TY, 0.036), wood, bevel=0.006)
for sx in (1, -1):
    for sy in (1, -1):
        box(f"table_leg{sx}{sy}", (sx * (TX / 2 - 0.05), sy * (TY / 2 - 0.05), (TH - 0.036) / 2), (0.05, 0.05, TH - 0.036), wood)
cy = TY / 2 + 0.12
box("chair_seat", (0, cy, 0.45), (0.42, 0.4, 0.035), wood, bevel=0.005)
box("chair_back", (0, cy + 0.19, 0.72), (0.4, 0.03, 0.5), wood, bevel=0.005)
for sx in (1, -1):
    for sy in (1, -1):
        box(f"chair_leg{sx}{sy}", (sx * 0.18, cy + sy * 0.17, 0.22), (0.035, 0.035, 0.44), wood)

# ---- things on the table: four cutting-chai glasses, a steel tiffin, the duty roster
glass_m = core.new_mat("chai_glass_tbl")[0]
gb = core.bsdf_of(glass_m)
gb.inputs["Transmission Weight"].default_value = 1.0
gb.inputs["Roughness"].default_value = 0.03
tea_m = core.simple("chai_tea_tbl", (0.22, 0.1, 0.03), 0.2)
steel = core.simple("steel_tiffin", (0.6, 0.6, 0.6), 0.22, metal=1.0)
paper = core.simple("roster_paper", (0.72, 0.7, 0.64), 0.85)


def glass(name, x, y, full=0.8):
    core.prim("cone", name, loc=(x, y, TH + 0.04), scale=(0.026, 0.026, 0.04), mat=glass_m, coll=coll,
              vertices=20, radius1=0.8, radius2=1.0, depth=2.0)
    core.prim("cone", name + "_tea", loc=(x, y, TH + 0.04 * full), scale=(0.023, 0.023, 0.04 * full), mat=tea_m,
              coll=coll, vertices=20, radius1=0.82, radius2=1.0, depth=2.0)


glass("glass_nilesh", 0.22, -0.48, 0.35)
glass("glass_prakash", -0.3, 0.12, 0.3)
glass("glass_sameer", 0.3, 0.2, 0.4)
glass("glass_madhav", 0.0, 0.5, 0.9)          # untouched, on the empty side
core.prim("cyl", "tiffin", loc=(-0.25, -0.42, TH + 0.07), scale=(0.07, 0.07, 0.07), mat=steel, coll=coll, vertices=32)
core.prim("cyl", "tiffin_lid", loc=(-0.25, -0.42, TH + 0.145), scale=(0.072, 0.072, 0.006), mat=steel, coll=coll, vertices=32)
ros = box("duty_roster", (0.18, 0.36, TH + 0.002), (0.21, 0.3, 0.002), paper)
ros.rotation_euler = (0, 0, math.radians(14))

# ---- the three friends, right hands stacked over the middle of the table
stack = Vector((0.0, -0.12, TH))
lean = {"spine04": [("rot", "X", 10)], "spine02": [("rot", "X", 6)], "neck01": [("rot", "X", 14)], "head": [("rot", "X", 12)]}
FR = [  # who, position, yaw (deg), palm height above the table, hand direction, elbow pole
    ("nilesh", (0.0, -0.84), 180, 0.10, (0.0, 1.0, -0.15), (0.7, -0.3, -0.6)),
    ("prakash", (-0.57, -0.02), 90, 0.145, (1.0, -0.35, -0.15), (-0.3, -0.7, -0.6)),
    ("sameer", (0.57, 0.02), -90, 0.19, (-1.0, -0.35, -0.12), (0.3, 0.7, -0.6)),
]
for k, (who, (x, y), yaw, h, hd, pole) in enumerate(FR):
    spec = people.preset("stand", curl_L=0.35, extra=dict(lean, **people.hand("R", 0.12, 0.15)))
    tgt = stack + Vector((0.025 * (k - 1), 0.02 * k, h))
    people.person(who, loc=(x, y, 0.0), yaw=yaw, pose_spec=spec,
                  ik=[("R", tuple(tgt), pole, hd, {"palm": (0.0, 0.0, -1.0)})])

# ---- light: one warm bulb on a flex off to the side, cold first light through a window
ld = bpy.data.lights.new("bulb", "POINT")
ld.energy, ld.shadow_soft_size, ld.color = 55.0, 0.04, (1.0, 0.72, 0.42)
lo = bpy.data.objects.new("bulb", ld)
core.link(lo, coll)
lo.location = (0.55, 0.75, 2.15)
core.prim("sphere", "bulb_glass", loc=(0.55, 0.75, 2.15), scale=(0.03, 0.03, 0.04),
          mat=core.emission("bulb_emit", (1.0, 0.75, 0.45), 40.0), coll=coll)
core.prim("cyl", "bulb_flex", loc=(0.55, 0.75, 2.6), scale=(0.004, 0.004, 0.42), mat=core.simple("flex", (0.02, 0.02, 0.02), 0.5), coll=coll)
wd = bpy.data.lights.new("window_dawn", "AREA")
wd.energy, wd.size, wd.color = 60.0, 1.4, (0.55, 0.68, 1.0)
wo = bpy.data.objects.new("window_dawn", wd)
core.link(wo, coll)
wo.location = (-2.4, 0.6, 1.8)
core.look_at(wo, (0, 0, 0.8))
bpy.context.scene.world.color = (0.01, 0.012, 0.016) if bpy.context.scene.world else None

if shot == "6.4":
    cam = core.camera(loc=(0.0, -0.02, 3.0), target=(0.0, -0.02, 0.0), lens=26, fstop=4.0)
    cam = bpy.context.scene.camera
    cam.rotation_euler = (0, 0, 0)       # straight down, image up = +Y (the empty chair at the top)
    cam.data.dof.focus_distance = 3.0 - (TH + 0.15)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
