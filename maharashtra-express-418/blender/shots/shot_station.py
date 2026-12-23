"""Station-set stills. usage: python3 shot_station.py -- <shot> <out.png> [w h samples]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from lib import core  # noqa: E402
import scene_station as ST  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "2.1"
out = args[1] if len(args) > 1 else "/tmp/st.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 48
# shot: (tod, cam xy, cam z above platform/ground, target key or xyz, target dz, lens, fstop)
SHOTS = {
    "2.1": ("night", (27.0, -6.5), 3.2, "board", 1.6, 30, 5.6),
    "2.3": ("night", (-142.0, 1.1), 1.3, "signal", 5.0, 85, 4.0),   # from the approach side: the signal faces -X
    "3.1": ("morning", (14.6, 4.1), 1.45, (9.0, 3.45, 0.84 + 1.05), 0.0, 50, 3.2),
    "1.1": ("night", None, 0.0, "clock", 0.0, 70, 2.8),
    "2.6": ("night", (25.9, 1.95), 1.74, (-70.0, 0.75, 1.6), 0.0, 38, 2.8),
    "5.2": ("morning", None, 0.0, "memorial", 0.0, 50, 2.0),
    "3.5": ("morning", (-14.0, 4.0), 1.3, (-20.0, 5.0, 2.0), 0.0, 35, 2.0),   # rain off the shelter eave (camera reset below)
    "2.5": ("night", (12.0, 0.0), 0.34, (-150.0, -3.6, 2.2), 0.0, 135, 2.8),   # rail level between the rails, down the line   # plaque macro, rack focus done in the edit (two focus renders)
}
tod, cxy, cz, key, tdz, lens, fstop = SHOTS[shot]
core.reset(res=res, samples=samples)
t0 = time.time()
S = ST.build(time_of_day=tod, cam_xy=cxy or (2.0, 3.0), trees=cxy is not None, grass=cxy is not None,
             aspect=os.environ.get("ASPECT", "green"))   # 2.3: render ASPECT=red and green, cross-fade in the edit
print("BUILD_S", round(time.time() - t0, 1), flush=True)
if shot == "5.2":  # macro on the plaque: camera out along the slab's face normal, a little to the side
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    Mm = bpy.data.objects["memorial"].matrix_world
    R3 = Mm.to_3x3()
    nrm = (R3 @ Vector((0, -1, -0.14))).normalized()
    side = (R3 @ Vector((1, 0, 0))).normalized()
    ctr = Mm @ Vector((0, -0.02, 1.05))
    camp = ctr + nrm * 0.95 + side * 0.62 + Vector((0, 0, 0.1))
    # warm low morning light raking across the face so the gilt letters catch
    ld = bpy.data.lights.new("plaque_rake", "AREA")
    ld.energy, ld.size, ld.color = 30, 0.5, (1.0, 0.78, 0.5)
    lo = bpy.data.objects.new("plaque_rake", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = ctr - side * 1.1 + nrm * 0.5 + Vector((0, 0, 0.5))
    core.look_at(lo, tuple(ctr))
    # a fresh marigold garland draped across the top of the slab
    mg = [core.simple("marigold_o", (0.85, 0.28, 0.02), rough=0.7), core.simple("marigold_y", (0.9, 0.55, 0.03), rough=0.7)]
    top = Mm @ Vector((0, 0.0, 1.05 + 0.34))
    import random
    rnd = random.Random(7)
    for m_ in mg:   # petal crinkle
        nt_ = m_.node_tree
        bp = nt_.nodes.new("ShaderNodeBump")
        nzz = nt_.nodes.new("ShaderNodeTexNoise")
        nzz.inputs["Scale"].default_value = 260.0
        bp.inputs["Strength"].default_value = 0.8
        nt_.links.new(nzz.outputs["Fac"], bp.inputs["Height"])
        nt_.links.new(bp.outputs["Normal"], core.bsdf_of(m_).inputs["Normal"])
    n_fl = 30
    for k in range(n_fl):
        u = k / (n_fl - 1)
        x = (u - 0.5) * 1.04
        sag = 0.07 * (1 - (2 * u - 1) ** 2)
        p_ = top + side * x + nrm * 0.05 + Vector((0, 0, 0.01 - sag))
        fl = core.prim("sphere", f"marigold{k}", loc=tuple(p_), scale=(0.021, 0.021, 0.018), mat=mg[(k // 2) % 2],
                       segments=16, ring_count=10)
        fl.rotation_euler = (rnd.uniform(0, 3.1), rnd.uniform(0, 3.1), 0)
        for pg in fl.data.polygons:
            pg.use_smooth = True
    cxy = (camp.x, camp.y)
    S["_cam_z"] = camp.z
    S["memorial"] = (ctr.x + side.x * float(os.environ.get("FOCUS_X", "0.08")), ctr.y + side.y * float(os.environ.get("FOCUS_X", "0.08")), ctr.z + 0.03)
elif shot == "2.5":
    S["_cam_z"] = 0.44          # rail top is ~0.18 above the path: a hand's height over the rails
elif cxy is None:  # macro: camera straight out from the clock dial
    import math
    cl = S["clock"]
    p, t, l = S["path"].at(ST.s_at_x(S["path"], cl[0]))
    cam = cl - l * 1.75 + t * 0.2
    cxy = (cam[0], cam[1])
    S["_cam_z"] = cl[2] - 0.05
tgt = key if isinstance(key, tuple) else (S[key][0] if key == "cabin" else S[key])
tgt = np.array([tgt[0], tgt[1], (tgt[2] if len(tgt) > 2 else 0) + tdz])
gz = core.ground_z(*cxy)
plat_z = 0.84
z = S["_cam_z"] if "_cam_z" in S else max(gz or 0, plat_z if 1.6 < cxy[1] < 7.3 and -70 < cxy[0] < 60 else -10) + cz
cam = core.camera(loc=(cxy[0], cxy[1], z), target=tuple(tgt), lens=lens, fstop=fstop)
if key == "clock":
    import bpy, math
    # warm practical from the nearest sodium lamp, plus a soft fill from the cabin window
    for nm, off, en, col, size in (("clock_key", (0.9, -0.7, 0.8), 25, (1.0, 0.55, 0.2), 0.4), ("clock_fill", (-0.8, -0.9, -0.5), 6, (0.75, 0.85, 1.0), 0.8)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.color, ld.size = en, col, size
        lo = bpy.data.objects.new(nm, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (tgt[0] + off[0], tgt[1] + off[1], tgt[2] + off[2])
        core.look_at(lo, tuple(tgt))
    mode = args[5] if len(args) > 5 else "full"
    hand_names = [o.name for o in bpy.data.objects if o.name.startswith("station_clock_") and any(k in o.name for k in ("hour", "minute", "second"))]
    if mode == "dial":
        for n_ in hand_names:
            bpy.data.objects[n_].hide_render = True
    elif mode in ("hour", "minute", "second"):
        # one hand at 12 o'clock on transparent film; everything else holds out
        bpy.context.scene.render.film_transparent = True
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name not in hand_names:
                o.is_holdout = True
            if o.name in hand_names and mode not in o.name:
                o.hide_render = True
        for k in ("hour", "minute", "second"):
            S["hands"][k].rotation_euler = (0, 0, 0)
if shot in ("2.6", "3.1"):
    import bpy, math
    from lib import people
    PZ = 0.84
    if shot == "2.6":
        spec = people.preset("stand", extra={"neck01": [("rot", "X", -5)], "head": [("rot", "X", -8)]})
        a = people.person("aditya", loc=(24.1, 2.28, PZ), yaw=-84, pose_spec=spec)
        # far headlight down the line: twin lamps + a long spot that lights the mist
        for k, dy in enumerate((-0.45, 0.45)):
            core.prim("sphere", f"hl{k}", loc=(-150.0, dy, 3.3), scale=(0.18, 0.18, 0.18),
                      mat=core.emission("headlamp_far", (1.0, 0.92, 0.75), 600.0))
        ld = bpy.data.lights.new("headlight_beam", "SPOT")
        ld.energy, ld.spot_size, ld.spot_blend, ld.color = 3.0e5, math.radians(14), 0.5, (1.0, 0.92, 0.78)
        lo = bpy.data.objects.new("headlight_beam", ld)
        core.link(lo)
        lo.location = (-149.0, 0.0, 3.3)
        core.look_at(lo, (0.0, 0.0, 1.5))
        cam.data.dof.focus_distance = 1.85  # Aditya's shoulder sharp, the light blooms in the mist
    if shot == "3.1":
        from lib import sky
        for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
            bpy.data.objects.remove(o)
        sky.gold(elev=17, azimuth=-40, sun_energy=3.0)
        bp = people.preset("stand", curl_R=0.8, curl_L=0.75,
                           extra={"upperarm01.R": [("aim", (-0.12, 0.02, -1))], "lowerarm01.R": [("aim", (-0.05, -0.12, -1))],
                                  "upperarm01.L": [("aim", (0.2, -0.05, -1))], "lowerarm01.L": [("aim", (0.1, -0.5, -0.85))],
                                  "spine04": [("rot", "X", 4)], "head": [("rot", "X", 6)]})
        b = people.person("bapurao", loc=(9.0, 4.15, PZ), yaw=-42, pose_spec=bp)
        people.lantern(b["rig"], b["coll"], "R", lit=False)
        people.flags(b["rig"], b["coll"], "L")
        ap = people.preset("stand", curl_R=0.55, extra={"upperarm01.R": [("aim", (-0.15, -0.25, -1))],
                                                         "lowerarm01.R": [("aim", (-0.15, -0.9, 0.45))],
                                                         "head": [("rot", "X", 5)]})
        a = people.person("aditya", loc=(8.6, 2.85, PZ), yaw=205, pose_spec=ap)
        people.chai_glass(a["rig"], a["coll"], "R")
if shot == "3.5":
    import bpy, math
    import random
    from mathutils import Vector
    from lib import sky
    rnd = random.Random(35)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if "fog" in o.name.lower()]:
        bpy.data.objects.remove(o)
    sky.monsoon()
    sky.fog_volume(density=0.02, color=(0.82, 0.84, 0.86), size=(400, 300, 30), loc=(0, 20, 8))
    bpy.context.view_layer.update()
    SHM = bpy.data.objects["shelter"].matrix_world
    L, D = 9.0, 3.2
    slope = math.atan2(0.5, D)
    ye, ze = -D / 2 - 0.5 + (D + 1) * math.cos(slope), 3.2 - (D + 1) * math.sin(slope)
    water = core.new_mat("rain_strand")[0]
    wb = core.bsdf_of(water)
    wb.inputs["Base Color"].default_value = (0.9, 0.93, 0.95, 1)
    wb.inputs["Transmission Weight"].default_value = 0.85
    wb.inputs["Roughness"].default_value = 0.12
    wb.inputs["IOR"].default_value = 1.33
    x = L / 2 + 0.3
    k = 0
    while x > -L / 2 - 0.3:
        top = SHM @ Vector((x, ye + 0.02, ze - 0.01))
        brk = rnd.uniform(0.45, 1.3)                       # where the strand breaks into drops
        ln = top.z - SHM.translation.z - brk
        r = rnd.uniform(0.004, 0.0075)
        st = core.prim("cyl", f"strand{k}", loc=(top.x, top.y, top.z - ln / 2), scale=(r, r, ln / 2), mat=water, vertices=10)
        st.rotation_euler = (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0)
        z = top.z - ln
        while z > SHM.translation.z + 0.03:
            dl = rnd.uniform(0.02, 0.06)
            core.prim("sphere", f"drop{k}_{z:.2f}", loc=(top.x + rnd.uniform(-0.01, 0.01), top.y + rnd.uniform(-0.01, 0.01), z),
                      scale=(r * 0.9, r * 0.9, dl), mat=water, segments=8, ring_count=6)
            z -= dl * 2 + rnd.uniform(0.03, 0.12)
        for j in range(3):                                 # splash crown at the foot
            a = rnd.uniform(0, 6.28)
            core.prim("sphere", f"spl{k}_{j}", loc=(top.x + math.cos(a) * 0.025, top.y + math.sin(a) * 0.025, SHM.translation.z + 0.012),
                      scale=(0.004, 0.004, 0.008), mat=water, segments=8, ring_count=6)
        x -= 0.135
        k += 1
    # the platform there is wet: a thin reflective sheet of water
    pud = core.new_mat("platform_wet")[0]
    pb = core.bsdf_of(pud)
    pb.inputs["Base Color"].default_value = (0.03, 0.03, 0.03, 1)
    pb.inputs["Roughness"].default_value = 0.04
    pb.inputs["Alpha"].default_value = 0.6
    wet = core.prim("plane", "wet_sheet", loc=tuple(SHM @ Vector((0, ye + 0.3, 0.004))), scale=(L / 2 + 1, 1.2, 1), mat=pud)
    wet.rotation_euler = (0, 0, bpy.data.objects["shelter"].rotation_euler[2])
    eye = SHM @ Vector((float(os.environ.get("EYE_X", "2.9")), ye - 0.42, 1.3))    # between the back posts and the eave
    tgt = SHM @ Vector((-3.5, ye + 0.25, 1.45))
    cam = core.camera(loc=tuple(eye), target=tuple(tgt), lens=35, fstop=2.8)
    cam.data.dof.focus_distance = (SHM @ Vector((1.2, ye, 1.4)) - eye).length
    bpy.context.scene.view_settings.exposure = 0.4
if shot == "2.5":
    import bpy, math
    # the headlight far down the line (HL_X sets how far: render -260 and -150 and cross-fade/zoom in the edit)
    hx = float(os.environ.get("HL_X", "-200"))
    p, t, l = S["path"].at(ST.s_at_x(S["path"], hx))
    for k, dy in enumerate((-0.45, 0.45)):
        q = p + l * dy
        core.prim("sphere", f"hl{k}", loc=(q[0], q[1], p[2] + 3.3), scale=(0.18, 0.18, 0.18),
                  mat=core.emission("headlamp_far", (1.0, 0.92, 0.75), 600.0))
    ld = bpy.data.lights.new("headlight_beam", "SPOT")
    ld.energy, ld.spot_size, ld.spot_blend, ld.color = 3.0e5, math.radians(14), 0.5, (1.0, 0.92, 0.78)
    lo = bpy.data.objects.new("headlight_beam", ld)
    core.link(lo)
    lo.location = (p[0] + t[0], p[1] + t[1], p[2] + 3.3)
    core.look_at(lo, (12.0, 0.0, 0.6))
    cam.data.dof.focus_distance = 40.0   # the near rails go soft; the lamps and the far rails hold
    core.look_at(cam, (p[0], p[1], p[2] + 2.6))        # lamps a little above centre
    bpy.context.scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "-1.3"))
t0 = time.time()
if shot == "1.1":   # where the clock's centre lands in the frame, for rotating the hand layers in the edit
    import bpy, json
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    sc_ = bpy.context.scene
    c_ = world_to_camera_view(sc_, sc_.camera, S["hands"]["hour"].matrix_world.translation)
    json.dump({"x": c_.x, "y": 1.0 - c_.y}, open(os.path.join(os.path.dirname(out), "clock_pivot.json"), "w"))
core.render(out)
print("RENDER_S", round(time.time() - t0, 1), flush=True)
