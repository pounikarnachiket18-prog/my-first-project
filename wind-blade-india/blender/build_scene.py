"""Build the shared master scene (environment + rig + props) -> base.blend."""
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
import road as R, world as W, motion as Mo, vehicle as V, props as P, character as C
from common import coll, mat

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/base.blend"
t0 = time.time()
sc = bpy.context.scene
ENV = coll("ENV"); PROPS = coll("PROPS"); RIG = coll("RIG"); PROTO = coll("PROTOS")

# ---------------- layout: positions computed from the motion schedule
layout = {}
# 1) house the blade tip smashes in act 1 (tip position at SMASH_T)
f_smash = int(Mo.SMASH_T * 30)
st = Mo.state(f_smash)
_, Mtr = V.rig_matrices(st["s"])
tip = V.blade_point(Mtr, st["tilt"], 0, 60.0)
tip_prev = V.blade_point(Mtr, st["tilt"], 0, 60.0)
st2 = Mo.state(f_smash + 3)
_, Mtr2 = V.rig_matrices(st2["s"])
tip2 = V.blade_point(Mtr2, st2["tilt"], 0, 60.0)
vel = (tip2 - tip) / 0.1
side = vel.normalized()
# house centre a little ahead of the tip so the tip ploughs through it
hc = tip + side * 2.0
layout["smash_house"] = [hc.x, hc.y, math.atan2(vel.y, vel.x)]
# 2) H1 village under the raised blade
layout["h1_houses"] = [(148, -17, 0.1), (161, -21, -0.15), (174, -18, 0.05), (187, -14, 0.3), (139, -30, 0.2)]

# tree exclusions
EX = []
for f in range(0, 340, 3):
    s_ = Mo.state(f)
    _, M_ = V.rig_matrices(s_["s"])
    for d in range(0, 64, 5):
        p = V.blade_point(M_, s_["tilt"], 0, d)
        EX.append((p.x, p.y, 7.0))
for f in range(740, 800, 4):
    s_ = Mo.state(f)
    _, M_ = V.rig_matrices(s_["s"], roll=s_["roll"], roll_side=s_["roll_side"])
    for d in range(0, 64, 4):
        p = V.blade_point(M_, s_["tilt"], 0, d)
        if p.z < 14:
            EX.append((p.x, p.y, 8.0))
EX.append((hc.x, hc.y, 9.0))
for (x, y, r) in layout["h1_houses"]:
    EX.append((x, y, 9.0))
VILLAGE = [(-19, -160, 0.0, 1), (-24, -200, 0.1, 2), (-18, -245, -0.05, 3), (17, -110, 0.0, 4),
           (21, -150, 0.1, 0), (18, -195, -0.1, 2), (26, -235, 0.0, 1), (19, -290, 0.05, 3),
           (-20, -320, 0.0, 4), (-45, -180, 0.2, 0), (45, -170, -0.2, 3), (-30, -270, 0.1, 2)]
for (x, y, r, w) in VILLAGE:
    EX.append((x, y, 9.0))
for d in range(-14, 16, 4):   # keep the smash-house camera position clear
    EX.append((hc.x - side.x * 14 + d, hc.y - side.y * 14, 8.0))
CHAI = [(-11.5, -128, math.pi / 2), (209, 16, 0.0)]
for (x, y, r) in CHAI:
    EX.append((x, y, 6.0))
W.EXCLUDE.extend(EX)

# ---------------- environment
W.build_sky()
W.build_sun(ENV)
W.build_terrain(ENV)
W.build_road(ENV)
ntrees = W.build_vegetation(ENV, PROTO)
W.build_plateaus(ENV)
print("env", time.time() - t0, "trees", ntrees)

# ---------------- props
P.init()
for i, (x, y, r, w) in enumerate(VILLAGE):
    h = P.village_house(f"House{i}", PROPS, w=6 + (i % 3), d=5.5 + (i % 2), h=3.0 + 0.3 * (i % 2), wall=w)
    face = math.atan2(-y, -x) if False else (math.pi / 2 if x < 0 else -math.pi / 2)
    P.place(h, x, y, face + r)
for i, (x, y, r) in enumerate(layout["h1_houses"]):
    h = P.village_house(f"H1House{i}", PROPS, w=6.5 + (i % 2), d=6, h=3.1, wall=i + 1)
    P.place(h, x, y, r)
sh, chunks = P.smash_house("SmashHouse", PROPS)
P.place(sh, hc.x, hc.y, layout["smash_house"][2] + math.pi / 2)
layout["smash_chunks"] = [c.name for c in chunks]
for i, (x, y, r) in enumerate(CHAI):
    P.place(P.chai_stall(f"Chai{i}", PROPS), x, y, r)
# milestones on the left verge
for i, s in enumerate((120, 320, 700, 980, 1250, 1500, 1700)):
    p, h, n = R.at(s)
    q = p[:2] + n * (R.LANE_HALF + R.SHOULDER + 0.6)
    P.place(P.milestone(f"Milestone{i}", PROPS), q[0], q[1], h - math.pi / 2)
# JUST KNOW IT roadside hoardings along the closing stretch (seen in the last shots)
for i, (s_b, side_, yaw) in enumerate(((1550.0, 1, -0.75), (1598.0, -1, 0.75))):
    p, h, n = R.at(s_b)
    q = p[:2] + n * side_ * (R.LANE_HALF + R.SHOULDER + 4.0)
    P.place(P.logo_billboard(f"JKIBoard{i}", PROPS), q[0], q[1], h - math.pi / 2 + yaw)
# NH-48 green destination boards (left verge facing the truck; opposite-lane boards on the right)
for i, (s_b, side_, png, px, facing) in enumerate((
        (440.0, 1, "sign_pune.png", (1600, 950), -1),
        (1536.0, -1, "sign_mumbai.png", (1600, 720), 1),
        (1574.0, -1, "sign_mumbai2.png", (1600, 720), 1))):
    p, h, n = R.at(s_b)
    q = p[:2] + n * side_ * (R.LANE_HALF + R.SHOULDER + 1.4)
    rot = h - math.pi / 2 if facing < 0 else h + math.pi / 2
    P.place(P.direction_sign(f"NHSign{i}", PROPS, png, px, width=7.5, clear=2.4), q[0], q[1], rot + side_ * 0.12 * facing)
# hairpin warning signs + chevrons + parapets
for ci, left in ((1, False), (3, True), (5, False), (7, True), (9, False)):
    s0, centre, r = R.arc_s(ci)
    p, h, n = R.at(s0 - 45)
    q = p[:2] + n * (R.LANE_HALF + R.SHOULDER + 0.8)
    P.place(P.hairpin_sign(f"Hairpin{ci}", PROPS, left=left), q[0], q[1], h - math.pi / 2)
    arc_len = r * math.pi * (0.5 if ci in (1, 9) else 1.0)
    sgn = -1 if left else 1  # outer edge is opposite the turn direction
    outer = -sgn * 0 + (1 if not left else -1)
    for k, s in enumerate(np.arange(s0 + 4, s0 + arc_len - 2, 7.0)):
        p, h, n = R.at(s)
        o = (R.LANE_HALF + R.SHOULDER + 0.9) * (-1 if left else 1)
        q = p[:2] + n * o
        P.place(P.chevron(f"Chev{ci}_{k}", PROPS), q[0], q[1], h + (math.pi / 2 if left else -math.pi / 2))
    side_ = -1 if left else 1
    P.guardrail_along(f"Rail{ci}", PROPS, s0 - 10, s0 + arc_len + 10, side=side_)
# valley-side parapets on the climbing rows (downhill = south side)
for (a, b, side_) in ((560, 640, -1), (760, 940, 1), (1000, 1240, -1), (1380, 1530, 1)):
    P.guardrail_along(f"RowRail{a}", PROPS, a, b, side=side_)
# electricity poles along the village straight and near H1
P.electric_poles("PolesA", PROPS, [(9.5, y) for y in range(-480, -40, 42)])
P.electric_poles("PolesB", PROPS, [(x, -28) for x in range(120, 240, 40)])
# wind farm on the ridges (Satara-style)
rng = np.random.default_rng(4)
TURB = [(-420, 760), (-250, 820), (-80, 900), (90, 880), (260, 940), (430, 860), (620, 760),
        (900, 420), (1050, 200), (-700, 300), (-850, 520), (200, 1300), (-300, 1350), (500, 1250)]
for i, (x, y) in enumerate(TURB):
    P.wind_turbine(f"Turbine{i}", PROPS, x, y, scale=1.0, phase=rng.uniform(0, 6.28),
                   speed=0.05 + rng.uniform(0, 0.02), z=float(R.natural_height(x, y)) - 1, yaw=math.radians(200))

P.motorcycle("Bike0", PROPS, colour=(0.05, 0.12, 0.5), shirt=(0.9, 0.9, 0.85))
P.motorcycle("Bike1", PROPS, colour=(0.6, 0.02, 0.02), shirt=(0.95, 0.6, 0.2))
P.pilot_jeep("EscortJeep", PROPS)
P.mobile_crane("Crane", PROPS, mat("CraneYellow", (0.95, 0.66, 0.02), rough=0.4, coat=0.3))
bpy.data.objects["Crane"].location = (0, 0, -500)
bpy.data.objects["CraneHook"].location = (0, 0, -500)

# ---------------- rig
T, TR = V.build_rig(RIG)
D = C.build_driver(T, RIG)
sw = C.build_sandwich(bpy.data.objects["DRV_ELBOW1"], RIG, (-0.12, 0.10, -0.40))
sw.rotation_euler = (math.radians(70), 0, 0)
for ob in sw.children:
    pass
bpy.context.view_layer.layer_collection.children["PROTOS"].exclude = True
W.setup_render(sc, samples=8)
# remove leftover helper objects from wheel prototype build
for o in list(bpy.data.objects):
    if o.users_collection and o.users_collection[0] == sc.collection and o.type == "MESH":
        bpy.data.objects.remove(o)
json.dump(layout, open(os.path.join(os.path.dirname(OUT), "layout.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT, time.time() - t0)
