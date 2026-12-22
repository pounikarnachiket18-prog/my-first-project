"""The Jadhav courtyard and verandah by day: chapters 7, 8 and the 9.3/9.4 sunrise.
Faces stay hidden: backs, hands, shoulders, pallu, soft focus.
  7.1  monsoon day, wide: Aditya on a stool (back to us) with the couple on the verandah bench
  7.2  the mother, quiet: over her shoulder, rain on the courtyard beyond
  7.3  the father's hands on his walking stick
  8.1  (feet) four pairs of feet on the red-soil path, coming to the house
  8.2  the mother turns her head toward the footsteps (over her shoulder, the four soft at the gate)
  8.3  her hands on Nilesh's face (from behind his head)
  8.4  her hands closed round his hand
  8.5  Nilesh kneels before her (from behind him)
  8.6  the father's hand on Nilesh's bowed head
  8.7  Prakash's hand over the father's hand on the stick
  9.3  sunrise: the couple and Aditya at the courtyard edge facing the line (backs), wide
  9.4  the couple, his hand on her shoulder (backs), mid
House-local coordinates: front wall y = 0, verandah to y = -3.1, steps to -3.95; VZ = verandah top.
usage: python3 shot_courtyard.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core, konkan, people  # noqa: E402
import scene_konkan_house as K  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "7.1"
out = args[1] if len(args) > 1 else "/tmp/court.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()
hx, hy = K.HOUSE
tod = "monsoon" if shot.startswith("7") else "gold"
CAMS = {  # rough camera ground positions (house-local) for the scatter density
    "7.1": (-0.08, -0.3), "7.2": (0.13, -1.4), "7.3": (-0.02, -2.9), "8.1": (0.75, -7.2), "8.2": (0.13, -1.4),
    "8.3": (0.47, -3.2), "8.4": (0.7, -2.6), "8.5": (0.45, -3.75), "8.6": (-0.17, -1.5), "8.7": (-0.9, -2.5),
    "9.3": (-0.8, -4.6), "9.4": (0.05, -6.9), "6.5": (0.45, -2.75)}
cl = CAMS[shot]
S = K.build(time_of_day=tod, cam_xy=(hx + cl[0], hy + cl[1]), with_train=False, door_open=0.85, diya_lit=False,
            fog=shot.startswith("9"))
from lib import sky  # noqa: E402
if tod == "gold":   # re-aim the low sun for this set: across the courtyard for 8.x, ahead of them (toward the line) for 9.x
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        bpy.data.objects.remove(o)
    if shot.startswith("9"):
        sky.gold(elev=18, azimuth=266, sun_energy=3.4)
    else:
        sky.gold(elev=18, azimuth=258, sun_energy=3.6)   # scanned: the only low angle the palms leave clear
if tod == "monsoon":   # lighter rain haze than the flashback's: these are close, intimate shots
    sky.fog_volume(density=0.011, color=(0.85, 0.87, 0.9), size=(700, 620, 50), loc=(20, 20, 10))
    bpy.context.scene.view_settings.exposure = 0.35
gz, PL = S["gz"], S["house"]["plinth"]
VZ = gz - 0.02 + PL
H = lambda x, y, z: (hx + x, hy + y, z)            # house-local -> world  # noqa: E731
coll = core.collection("COURTYARD")


def ground(x, y):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((hx + x, hy + y, gz + 20))
    for _ in range(10):
        hit, loc, n, i, ob, m = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            return gz
        if "fog" in ob.name.lower() or ob.display_type in ("BOUNDS", "WIRE"):
            o = loc + Vector((0, 0, -0.001))
            continue
        return loc.z
    return gz


def cam(loc, tgt, lens, fstop, focus=None):
    c = core.camera(loc=loc, target=tgt, lens=lens, fstop=fstop)
    bpy.context.scene.camera.data.dof.focus_distance = focus or (Vector(tgt) - Vector(loc)).length
    return c


# ---- verandah bench (the couple's place)
wood = konkan.wood_mat("bench_teak", base=(0.1, 0.048, 0.02), dark=(0.04, 0.018, 0.008), grain_scale=(18.0, 1.0, 1.0))
BY, BH = -1.85, 0.44
seat = core.prim("cube", "bench_seat", loc=H(-0.05, BY, VZ + BH - 0.025), scale=(0.95, 0.2, 0.025), mat=wood, coll=coll)
core.bevel(seat, 0.006, 2, 40)
for sx in (-0.85, 0.75):
    for sy in (-0.15, 0.15):
        core.prim("cube", f"bench_leg{sx}{sy}", loc=H(sx, BY + sy, VZ + (BH - 0.05) / 2), scale=(0.03, 0.03, (BH - 0.05) / 2), mat=wood, coll=coll)
SEAT = VZ + BH


def soft(name, loc, target, energy, size, color):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, color
    lo = bpy.data.objects.new(name, ld)
    core.link(lo)
    lo.location = loc
    core.look_at(lo, tuple(target))
    return lo


# daylight bouncing in under the verandah roof from the wet courtyard (the roof blocks the sky)
if tod == "monsoon":
    soft("verandah_bounce", H(0.0, -4.6, VZ + 0.5), H(0.0, -1.5, VZ + 1.0), 45, 3.5, (0.78, 0.84, 0.92))
else:
    soft("verandah_bounce", H(0.0, -4.6, VZ + 0.5), H(0.0, -1.5, VZ + 1.0), 70, 3.5, (1.0, 0.8, 0.6))
    if shot in ("8.3", "8.4", "8.5", "8.6", "8.7", "6.5"):   # a low patch of morning sun reaching in under the roof
        soft("sun_patch", H(1.4, -4.4, VZ + 1.1), H(-0.05, -2.1, VZ + 0.75), 55 if shot == "8.5" else 110, 0.9, (1.0, 0.72, 0.45))
MA, PA = (0.33, BY + 0.02), (-0.45, BY + 0.02)       # mother / father seat positions


def mother(spec_extra=None, ik=None, curl=0.3):
    ex = {"spine04": [("rot", "X", 6)], "head": [("rot", "X", 10)]}
    ex.update(spec_extra or {})
    return people.person("vatsalabai", loc=H(MA[0], MA[1], 0), yaw=0, seat=SEAT,
                         pose_spec=people.preset("sit_bench", curl_L=curl, curl_R=curl, extra=ex), ik=ik)


def father(spec_extra=None, ik=None, stick=True, curl_R=0.75, curl_L=0.28):
    ex = {"spine04": [("rot", "X", 8)], "head": [("rot", "X", 6)]}
    ex.update(spec_extra or {})
    f = people.person("ganpatrao", loc=H(PA[0], PA[1], 0), yaw=0, seat=SEAT,
                      pose_spec=people.preset("sit_bench", curl_R=curl_R, curl_L=curl_L, extra=ex), ik=ik)
    if stick:
        # the stick stands on the verandah floor through his fist (a free prop: the hand-parented cane leans with the bone roll)
        top = Vector(STICK_HAND) + Vector((0.028, 0.0, 0.07))
        bot = Vector((top.x + 0.01, top.y - 0.07, VZ))
        mid, ln = (top + bot) / 2, (top - bot).length
        st = core.prim("cyl", "stick", loc=tuple(mid), scale=(0.012, 0.012, ln / 2), coll=coll, vertices=12,
                       mat=core.simple("cane_bamboo", (0.25, 0.16, 0.07), 0.55))
        for pg in st.data.polygons:
            pg.use_smooth = True
        st.rotation_mode = "QUATERNION"
        st.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(top - bot)
    return f


def bone_w(p, name, head=True):
    bpy.context.view_layer.update()
    r = p["rig"]
    b = r.pose.bones[name]
    return r.matrix_world @ (b.head if head else b.tail)


STICK_HAND = H(PA[0] - 0.1, BY - 0.4, VZ + 0.64)   # father's right hand on the stick top, in front of his knee
IK = lambda side, tgt, pole, d, want: (side, tuple(tgt), pole, d, {"palm": people.palm_dir(side, d, want)})  # noqa: E731
STICK_IK = IK("R", STICK_HAND, (-0.6, 0.4, -0.5), (0.15, -1.0, -0.08), (1.0, 0.0, 0.0))   # fist round the stick, thumb up
nilesh_kneel = lambda x, y, yaw=180, extra=None, ik=None: people.person(  # noqa: E731
    "nilesh", loc=H(x, y, 0), yaw=yaw, seat=VZ + 0.30, ik=ik,
    pose_spec=people.preset("kneel", curl_L=0.3, curl_R=0.3, extra=extra or {}))

if shot == "7.1":
    mother()
    father(ik=[STICK_IK])
    stool = core.prim("cyl", "stool", loc=H(-0.05, -2.75, VZ + 0.16), scale=(0.17, 0.17, 0.16), mat=wood, coll=coll, vertices=20)
    people.person("aditya", loc=H(-0.05, -2.78, 0), yaw=180, seat=VZ + 0.32,
                  pose_spec=people.preset("sit_bench", extra={"spine04": [("rot", "X", 12)], "head": [("rot", "X", 20)]}))
    cam(H(-0.08, -0.3, VZ + 1.42), H(-0.05, -3.2, VZ + 0.62), 24, 4.0)   # from the doorway side: three shapes against the rain
elif shot == "7.2":
    mother(spec_extra={"head": [("rot", "X", 14)]})
    father(ik=[STICK_IK])
    soft("rim", H(0.75, -2.9, VZ + 1.45), H(0.33, -1.8, VZ + 1.15), 9, 0.6, (0.8, 0.86, 0.95))
    cam(H(0.13, -1.4, VZ + 1.3), H(0.8, -6.5, VZ + 0.55), 28, 2.0, focus=0.5)
elif shot == "7.3":
    mother()
    father(ik=[STICK_IK, IK("L", Vector(STICK_HAND) + Vector((0.01, -0.01, 0.06)), (0.6, 0.3, -0.5), (-0.7, -0.7, -0.15), (0, 0, -1))])
    tgt = Vector(STICK_HAND) + Vector((0, 0, -0.02))
    cam(H(-0.02, -2.9, VZ + 0.72), tuple(tgt), 50, 2.8)
elif shot == "8.1":
    # four pairs of feet: Aditya and the three friends walking up the red-earth path toward the house (+Y)
    for k, (who, dx, dy, ph) in enumerate((("aditya", -0.45, -9.1, 0.1), ("nilesh", 0.35, -9.35, 0.6),
                                           ("prakash", -0.55, -10.1, 0.35), ("sameer", 0.4, -10.4, 0.85))):
        people.person(who, loc=H(dx, dy, ground(dx, dy)), yaw=180, pose_spec=people.preset("walk", phase=ph))
    g = ground(0.75, -7.2)
    cam(H(0.75, -7.2, g + 0.55), H(-0.05, -9.75, g + 0.05), 50, 3.2)   # looking down at the feet only
elif shot in ("8.2",):
    mother(spec_extra={"head": [("rot", "Z", 28), ("rot", "X", 4)], "neck01": [("rot", "Z", 10)]})
    father(ik=[STICK_IK])
    for k, (who, dx, dy, ph) in enumerate((("aditya", 0.9, -10.4, 0.1), ("nilesh", 1.5, -10.7, 0.6),
                                           ("prakash", 0.4, -11.2, 0.35), ("sameer", 1.1, -11.5, 0.85))):
        people.person(who, loc=H(dx, dy, ground(dx, dy)), yaw=175, pose_spec=people.preset("walk", phase=ph))
    soft("rim", H(0.75, -2.9, VZ + 1.45), H(0.33, -1.8, VZ + 1.15), 8, 0.6, (1.0, 0.78, 0.55))
    cam(H(0.13, -1.4, VZ + 1.3), H(0.9, -10.8, VZ + 0.3), 28, 2.0, focus=0.5)
elif shot in ("8.3", "8.4", "8.5"):
    n = nilesh_kneel(MA[0] + 0.02, -2.58, extra={"head": [("rot", "X", -4 if shot == "8.3" else 10)]},
                     ik=([IK("R", H(MA[0] + 0.05, -2.2, VZ + 0.72), (0.5, -0.4, -0.6), (0.0, 1.0, -0.2), (0, 0, -1))]
                         if shot == "8.4" else None))
    if shot == "8.3":
        hd = bone_w(n, "head")
        fwd = Vector((0, 1, 0))       # he faces +Y (toward her)
        cheeks = [hd + fwd * 0.07 + Vector((sx * 0.072, 0, 0.055)) for sx in (1, -1)]
        mother(spec_extra={"head": [("rot", "X", 18)]}, curl=0.15,
               ik=[IK("R", cheeks[1], (-0.6, 0.3, -0.6), (0.15, -0.3, 0.94), (1, 0, 0)),
                   IK("L", cheeks[0], (0.6, 0.3, -0.6), (-0.15, -0.3, 0.94), (-1, 0, 0))])
        father(ik=[STICK_IK])
        cam(tuple(hd + Vector((0.26, -0.95, -0.04))), tuple(hd + Vector((-0.03, 0.12, 0.03))), 50, 2.4)
    elif shot == "8.4":
        hp = bone_w(n, "finger3-1.R")
        mother(spec_extra={"head": [("rot", "X", 20)]}, curl=0.55,
               ik=[IK("R", hp + Vector((-0.04, 0.02, 0.03)), (-0.6, 0.3, -0.6), (0.5, -0.8, -0.2), (0, 0, -1)),
                   IK("L", hp + Vector((0.04, 0.0, -0.03)), (0.6, 0.3, -0.6), (-0.5, -0.8, 0.0), (0, 0, 1))])
        father(ik=[STICK_IK])
        cam(tuple(hp + Vector((0.36, -0.42, -0.03))), tuple(hp + Vector((0, 0.02, 0))), 60, 2.4)
    else:
        mother(spec_extra={"head": [("rot", "X", 16)]})
        father(ik=[STICK_IK])
        for who, x, y in (("prakash", -1.5, -2.9), ("sameer", 1.45, -3.0)):
            people.person(who, loc=H(x, y, VZ), yaw=180 + (20 if x < 0 else -20), pose_spec=people.preset("stand"))
        cam(H(MA[0] + 0.12, -3.75, VZ + 1.2), H(MA[0] - 0.02, -1.9, VZ + 0.95), 35, 2.8)   # straight behind his head: it covers her face
elif shot == "8.6":
    # Nilesh kneels before the father, head bowed; the old man's left hand rests on it (blessing)
    n = nilesh_kneel(PA[0] + 0.02, -2.62, extra={"head": [("rot", "X", 24)], "spine04": [("rot", "X", 16)]})
    hb, ht = bone_w(n, "head"), bone_w(n, "head", head=False)
    crown = ht + (ht - hb).normalized() * 0.035          # top of the hair on the bowed head
    mother()
    father(ik=[STICK_IK, IK("L", crown + Vector((0.0, 0.03, 0.015)), (0.6, 0.2, -0.5), (0.05, -1.0, -0.45), (0, 0.4, -1))],
           curl_R=0.75, curl_L=0.04, spec_extra={"head": [("rot", "X", 16)]})
    # from behind and above the old man's left shoulder: his face stays turned away, down to the boy
    cam(H(PA[0] + 0.28, -1.5, VZ + 1.58), tuple(crown + Vector((0, 0.04, 0.0))), 50, 2.4)
elif shot == "8.7":
    mother()
    father(ik=[STICK_IK])
    # Prakash kneels at the old man's right and lays his hand over the hand on the stick
    p = people.person("prakash", loc=H(PA[0] - 0.5, -2.42, 0), yaw=100, seat=VZ + 0.30, pose_spec=people.preset(
        "kneel", curl_R=0.2, extra={"spine04": [("rot", "X", 14)], "head": [("rot", "X", 14)]}),
        ik=[IK("R", Vector(STICK_HAND) + Vector((0.0, -0.005, 0.045)), (0.0, -0.6, -0.6), (1.0, 0.05, -0.25), (0, 0, -1))])
    cam(H(PA[0] + 0.3, -2.95, VZ + 0.82), tuple(Vector(STICK_HAND) + Vector((0, 0, 0.02))), 55, 2.2)
elif shot == "6.5":
    # the moment of hand-over: the form low over her lap, her hands finding its two sides by touch,
    # the postman's fingers just letting go of the near edge
    import math
    F = Vector(H(MA[0] + 0.01, -2.26, SEAT + 0.2))
    tilt = math.radians(32)
    mo = core.image_mat("money_order", os.path.join(core.ASSETS, "decals", "money_order.png"), rough=0.75, alpha=False)
    form = core.prim("plane", "money_order", loc=tuple(F), rot=(tilt, 0, 0), scale=(0.105, 0.07, 1), mat=mo, coll=coll)
    bend = form.modifiers.new("bend", "SIMPLE_DEFORM")   # a soft curl along the width
    bend.deform_method, bend.deform_axis, bend.angle = "BEND", "Y", math.radians(-14)
    sub = form.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 3
    sub.subdivision_type = "SIMPLE"
    fy, fz = Vector((0, math.cos(tilt), math.sin(tilt))), Vector((0, -math.sin(tilt), math.cos(tilt)))
    sides = [F + Vector((sx * 0.128, 0, 0)) + fy * 0.045 for sx in (-1, 1)]
    near = F - fy * 0.07 + Vector((-0.07, 0, 0))
    spec = people.preset("stand", curl_R=0.25, extra={"spine04": [("rot", "X", 34)], "spine02": [("rot", "X", 18)],
                                                       "head": [("rot", "X", 10)]})
    people.person("postman", loc=H(MA[0] - 0.24, -2.68, VZ), yaw=196, pose_spec=spec,
                  ik=None)   # stands just out of frame: the narration carries the hand-over
    mother(spec_extra={"head": [("rot", "X", 22)], "spine04": [("rot", "X", 12)]}, curl=0.3,
           ik=[IK("R", sides[0] - fz * 0.03, (-0.6, 0.3, -0.6), (0.05, -0.85, -0.5), (1, 0, 0.3)),
               IK("L", sides[1] - fz * 0.03, (0.6, 0.3, -0.6), (-0.05, -0.85, -0.5), (-1, 0, 0.3))])
    father(ik=[STICK_IK])
    soft("form_fill", tuple(F + Vector((0.6, -0.9, 0.9))), tuple(F), 14, 0.6, (1.0, 0.8, 0.6))
    cam(tuple(F + Vector((0.12, -0.5, 0.3))), tuple(F + Vector((-0.005, 0.0, 0.0))), 55, 3.5)
elif shot in ("9.3", "9.4"):
    # sunrise: they stand at the courtyard edge facing the line (backs to us); Aditya a step behind
    cy = -9.9   # just inside the gate, the line beyond
    m = people.person("vatsalabai", loc=H(0.32, cy, ground(0.32, cy)), yaw=-4, pose_spec=people.preset("stand", extra={"head": [("rot", "X", -6)]}))
    bpy.context.view_layer.update()
    msh = bone_w(m, "upperarm01.R") + Vector((0.02, 0.0, 0.05))
    people.person("ganpatrao", loc=H(-0.3, cy + 0.05, ground(-0.3, cy + 0.05)), yaw=6, with_cane=True,
                  pose_spec=people.preset("stoop", extra={"head": [("rot", "X", -10)], "upperarm01.R": [("aim", (-0.15, -0.45, -1))],
                                                          "lowerarm01.R": [("aim", (-0.05, -0.9, -0.6))]}),
                  ik=[IK("L", msh, (0.5, 0.3, -0.6), (0.2, -0.6, -0.6), (0, 0.3, -1))])
    if shot == "9.3":
        people.person("aditya", loc=H(-1.0, cy + 1.0, ground(-1.0, cy + 1.0)), yaw=10, pose_spec=people.preset("stand"))
        g = ground(-0.8, -4.6)
        cam(H(-0.8, -4.6, g + 1.5), H(0.5, -30.0, gz + 3.2), 32, 5.6)
    else:
        g = ground(0.0, cy + 3.0)
        cam(H(0.05, cy + 3.0, g + 1.45), H(0.02, cy, g + 1.25), 45, 2.8)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
