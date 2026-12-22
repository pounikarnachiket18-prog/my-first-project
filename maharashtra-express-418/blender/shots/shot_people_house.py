"""House set with the couple: 1.6 (doorway, diya), 4.6 (couple step out, night), 7.1 (day courtyard).
usage: python3 shot_people_house.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core, people  # noqa: E402
import scene_konkan_house as K  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "1.6"
out = args[1] if len(args) > 1 else "/tmp/ph.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
hx, hy = K.HOUSE

LOOK_UP = {"neck01": [("rot", "X", -6)], "head": [("rot", "X", -14), ("rot", "Z", -18)]}


def place(S, who, lx, ly, yaw, spec, cane=False, ik=None):
    gz = S["gz"] - 0.02 + S["house"]["plinth"]
    ikw = [(it[0], (hx + it[1][0], hy + it[1][1], gz + it[1][2])) + tuple(it[2:]) for it in (ik or [])]
    return people.person(who, loc=(hx + lx, hy + ly, gz), yaw=yaw, pose_spec=spec, with_cane=cane, ik=ikw)


def warm_point(name, loc, energy, color=(1.0, 0.55, 0.2), radius=0.02):
    import bpy
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = energy, color, radius
    o = bpy.data.objects.new(name, ld)
    core.link(o)
    o.location = loc
    return o


core.reset(res=res, samples=samples)
t0 = time.time()
if shot == "1.6":
    cxy = (hx + 0.55, hy - 4.1)
    S = K.build(time_of_day="night", cam_xy=cxy, with_train=False, door_open=0.85)
    ma = people.preset("stand", extra=LOOK_UP)
    ma["upperarm01.L"] = [("aim", (0.35, -0.15, -1))]
    ma["lowerarm01.L"] = [("aim", (0.3, -0.2, -1))]
    place(S, "vatsalabai", 0.08, -0.42, -68, ma)
    pa = people.preset("stoop", extra={"head": [("rot", "Z", -10)]})
    pa["upperarm01.R"] = [("aim", (-0.15, -0.35, -1))]
    pa["lowerarm01.R"] = [("aim", (-0.05, -0.9, -0.5))]
    place(S, "ganpatrao", -0.82, -0.62, -22, pa, cane=True)
    gz = S["gz"]
    core.camera(loc=(cxy[0], cxy[1], gz + 1.45), target=(hx - 0.4, hy - 0.4, gz + 1.72), lens=36, fstop=2.8)
    import bpy
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "interior_glow" in ob.name:
            ob.data.energy = 260
            ob.location.z -= 0.5
    fill = bpy.data.lights.new("moon_fill", "AREA")
    fill.energy, fill.size, fill.color = 45, 3.0, (0.55, 0.66, 1.0)
    fo = bpy.data.objects.new("moon_fill", fill)
    core.link(fo)
    fo.location = (hx - 3.5, hy - 6.0, gz + 4.5)
    core.look_at(fo, (hx - 0.3, hy - 0.5, gz + 1.5))
if shot == "1.7":
    cxy = (hx + 0.68, hy - 1.55)
    S = K.build(time_of_day="night", cam_xy=cxy, with_train=False, door_open=0.85, trees=False, grass=False)
    gz = S["gz"]
    PL = S["house"]["plinth"]
    hand_pt = (0.69, -0.16, 1.08)
    ma = people.preset("stand", curl_R=0.12, extra=LOOK_UP)
    place(S, "vatsalabai", 1.05, -0.45, -95, ma,
          ik=[("R", hand_pt, (0.4, 0.6, -1.0), (-0.15, 0.1, 1.0), {"palm": (0, 1, 0)})])
    pa = people.preset("stoop", curl_L=0.3)
    place(S, "ganpatrao", 0.3, -0.52, 75, pa, cane=False,
          ik=[("L", (hand_pt[0] - 0.005, hand_pt[1] - 0.032, hand_pt[2] + 0.015), (-0.4, 0.6, -1.0), (0.45, 0.1, 0.85),
               {"palm": (0, 1, 0), "palm_axis": (0, 0, -1)})])
    import bpy
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "interior_glow" in ob.name:
            ob.data.energy = 220
    warm_point("diya_near", (hx + 0.5, hy - 0.95, gz + PL + 0.8), 8.0)
    tgt = (hx + hand_pt[0], hy + hand_pt[1], gz + PL + hand_pt[2])
    core.camera(loc=(cxy[0], cxy[1], gz + PL + 1.0), target=tgt, lens=85, fstop=2.2)
if shot in ("4.6", "4.7"):
    # night: the door swings open and the old couple step out onto the verandah, silhouetted by the lamp inside
    import bpy
    from mathutils import Vector
    ax, ay = hx + 0.7, hy - 10.2                     # Aditya at the courtyard gate (4.7)
    cxy = (hx + 1.25, hy - 6.6) if shot == "4.6" else (ax + 0.98, ay - 1.25)
    S = K.build(time_of_day="night", cam_xy=cxy, with_train=False, door_open=1.0, diya_lit=True)
    gz, PL = S["gz"], S["house"]["plinth"]
    ma = people.preset("reach_hand", side="L", curl_L=0.15)
    place(S, "vatsalabai", 0.3, -1.15, -6, ma)
    pa = people.preset("cane_walk", phase=0.15)
    place(S, "ganpatrao", -0.42, -0.72, 8, pa, cane=True)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "interior_glow" in ob.name:
            ob.data.energy = 240
    couple = Vector((hx - 0.05, hy - 0.95, gz + PL + 1.15))
    if shot == "4.6":
        core.camera(loc=(cxy[0], cxy[1], gz + 1.5), target=(hx - 0.05, hy - 0.8, gz + PL + 1.05), lens=40, fstop=2.8)
        fill = bpy.data.lights.new("moon_fill", "AREA")
        fill.energy, fill.size, fill.color = 75, 3.0, (0.55, 0.66, 1.0)
        fo = bpy.data.objects.new("moon_fill", fill)
        core.link(fo)
        fo.location = (hx + 3.5, hy - 6.0, gz + 4.5)
        core.look_at(fo, tuple(couple))
    else:
        # torch beam: BEAM=a lands on the wall left of them, BEAM=b on the couple (cross-fade = the sweep)
        beam_on = {"a": Vector((hx - 2.3, hy - 0.2, gz + PL + 1.0)), "b": couple + Vector((0, 0, -0.2))}[os.environ.get("BEAM", "b")]
        az = people.person("aditya", loc=(ax, ay, gz), yaw=180, pose_spec=people.preset("stand", curl_R=0.7,
                                                                                       extra={"head": [("rot", "X", 4)]}))
        rig = az["rig"]
        bpy.context.view_layer.update()
        sh = rig.matrix_world @ rig.pose.bones["upperarm01.R"].head
        d = (beam_on - sh).normalized()
        spec = people.ik_arm(rig, people.preset("stand", curl_R=0.7, extra={"head": [("rot", "X", 4)]}), "R",
                             tuple(sh + d * 0.52), (0.6, 0.0, -1.0), tuple(d))
        people.pose(rig, spec)
        people.torch(rig, az["coll"], "R", on=True, energy=900.0)
        tb = bpy.data.lights["torch_beam"]
        tb.spot_size, tb.spot_blend = math.radians(13), 0.45      # a tight pool at nine metres
        cam = Vector((cxy[0], cxy[1], gz + 1.52))
        core.camera(loc=tuple(cam), target=tuple(couple + Vector((0.25, 0, -0.1))), lens=50, fstop=2.8)
        bpy.context.scene.camera.data.dof.focus_distance = (couple - cam).length
if os.environ.get("RAYCAST"):
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    c = bpy.context.scene.camera
    o = c.matrix_world.translation
    for dx in (-0.3, 0.0, 0.3):
        for dz in (-0.4, 0.0, 0.4):
            d = (c.matrix_world.to_3x3() @ Vector((dx * 0.2, dz * 0.2, -1))).normalized()
            hit, loc, nrm, idx, ob, _ = bpy.context.scene.ray_cast(dg, o, d)
            print("RAY", dx, dz, ob.name if hit else None, round((loc - o).length, 2) if hit else None)
    sys.exit(0)
if os.environ.get("DEBUG_CAM"):
    import bpy
    gz = S["gz"]
    c = bpy.context.scene.camera
    c.location = (hx + 2.4, hy - 4.6, gz + 1.5)
    core.look_at(c, (hx + 0.6, hy - 0.4, gz + 1.4))
    c.data.lens = 28
    c.data.dof.use_dof = False
if shot == "6.3":
    # dawn, from the open door of a passing coach: the couple at the courtyard edge, she raises her hand to the train
    import bpy
    from mathutils import Vector
    path = K.make_path()
    S_EYE = float(os.environ.get("S_EYE", "396.0"))
    S = K.build(time_of_day="blue", cam_xy=tuple(path.at(S_EYE)[0][:2]), with_train=False, door_open=0.85, diya_lit=True,
                stone_range=(S_EYE - 40, S_EYE + 60))

    def gzat(x, y):
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        o = Vector((x, y, 60.0))
        for _ in range(12):
            hit, loc, nrm, idx, ob, _m = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
            if not hit:
                return 0.0
            if "fog" in ob.name.lower() or ob.display_type in ("BOUNDS", "WIRE"):
                o = loc + Vector((0, 0, -0.001))
                continue
            return loc.z
        return 0.0

    mx, my = hx + 0.4, hy - 12.6
    mz = gzat(mx, my)
    wave = (mx - 0.36, my - 0.14, mz + 1.62)        # her right hand up beside her head, palm to the train
    people.person("vatsalabai", loc=(mx, my, mz), yaw=-8, ik=[("R", wave, (-0.6, 0.4, -0.5), (-0.15, -0.1, 1.0),
                  {"palm": people.palm_dir("R", (-0.15, -0.1, 1.0), (0.0, -1.0, 0.0))})],
                  pose_spec=people.preset("stand", curl_R=0.1, extra={"head": [("rot", "X", -6)]}))
    fx, fy = hx - 0.42, hy - 12.4
    people.person("ganpatrao", loc=(fx, fy, gzat(fx, fy)), yaw=6, pose_spec=people.preset("stoop"), with_cane=True)
    p, t, l = path.at(S_EYE)
    eye = Vector((p[0] + l[0] * 1.75, p[1] + l[1] * 1.75, p[2] + 3.0))   # coach door, house side of the line
    tgt = Vector(((mx + fx) / 2, (my + fy) / 2, mz + 0.9))
    c = core.camera(loc=tuple(eye), target=tuple(tgt), lens=float(os.environ.get("LENS", "75")), fstop=5.6)
    c.data.dof.focus_distance = (tgt - eye).length
    bpy.context.scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "1.3"))
    # lamplight from the open door behind them: a warm rim on their backs and shoulders
    warm_point("door_spill", (hx + 0.0, hy - 9.0, mz + 1.6), 60.0, radius=0.4)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
